"""Fasal Dost AI - Streamlit orchestrator (3-agent flow: Vision -> Weather -> Treatment).

Demo Mode loads from data/demo_cases.json (0 API calls).
Live results are stored in st.session_state["last_result"], so toggling
English <-> Roman Urdu never re-calls the Vision APIs.
"""

import copy

import streamlit as st

from agents.treatment_agent import REQUIRED_LABEL_SENTENCE_UR, get_card, get_treatment
from agents.vision_agent import analyze_image
from agents.weather_agent import get_weather_advice
from config import CITIES_PATH, DEMO_CASES_PATH, REQUIRED_LABEL_SENTENCE_EN
from ui.agent_panel import initial_steps, render_agent_panel, render_technical_panel
from ui.layout import render_controls, render_header, tr
from ui.result_card import render_footer, render_result_card
from ui.styles import inject_styles
from utils.json_utils import load_json_file

st.set_page_config(page_title="Fasal Dost AI", page_icon="🌾", layout="wide")

STAT_KEYS = ("roboflow_calls", "openrouter_calls", "groq_calls", "cached_or_skipped")
CALL_KEYS = ("roboflow_calls", "openrouter_calls", "groq_calls")
CROP_UR = {"Wheat": "gandum", "Tomato": "tamatar"}

_FALLBACK_CITIES = [
    {"name": "Multan", "lat": 30.1575, "lon": 71.5249},
    {"name": "Faisalabad", "lat": 31.4504, "lon": 73.1350},
    {"name": "Lahore", "lat": 31.5497, "lon": 74.3436},
    {"name": "Bahawalpur", "lat": 29.3956, "lon": 71.6836},
    {"name": "Sukkur", "lat": 27.7052, "lon": 68.8574},
]


# ---------------------------------------------------------------------------
# Data loading
# ---------------------------------------------------------------------------
@st.cache_data(show_spinner=False)
def load_cities() -> list:
    data = load_json_file(CITIES_PATH, None)
    if isinstance(data, list) and data:
        return data
    return _FALLBACK_CITIES


@st.cache_data(show_spinner=False)
def load_demo_cases() -> dict:
    data = load_json_file(DEMO_CASES_PATH, {})
    return data if isinstance(data, dict) else {}


# ---------------------------------------------------------------------------
# Session state
# ---------------------------------------------------------------------------
def init_state() -> None:
    if "last_result" not in st.session_state:
        st.session_state["last_result"] = None
    if "last_steps" not in st.session_state:
        st.session_state["last_steps"] = []
    if "last_context" not in st.session_state:
        st.session_state["last_context"] = None
    if "last_signature" not in st.session_state:
        st.session_state["last_signature"] = None
    if not isinstance(st.session_state.get("llm_cache"), dict):
        st.session_state["llm_cache"] = {}
    if not isinstance(st.session_state.get("groq_cooldown_until"), dict):
        st.session_state["groq_cooldown_until"] = {}
    if not isinstance(st.session_state.get("openrouter_cooldown_until"), dict):
        st.session_state["openrouter_cooldown_until"] = {}
    if not isinstance(st.session_state.get("stats"), dict):
        st.session_state["stats"] = {}
    for key in STAT_KEYS:
        st.session_state["stats"].setdefault(key, 0)


def add_calls(calls) -> None:
    if not isinstance(calls, dict):
        return
    stats = st.session_state["stats"]
    for key in CALL_KEYS:
        try:
            stats[key] += int(calls.get(key, 0))
        except Exception:
            pass


def add_skipped(count: int = 1) -> None:
    st.session_state["stats"]["cached_or_skipped"] += count


# ---------------------------------------------------------------------------
# Safety-gate helpers
# ---------------------------------------------------------------------------
def text_llm_skipped(vision: dict) -> bool:
    """Healthy, unclear, failed, or unknown diagnoses never reach a text LLM."""
    return bool(
        vision.get("is_healthy")
        or vision.get("needs_clearer_photo")
        or vision.get("api_failed")
        or vision.get("disease_key") == "unknown_disease"
    )


def weather_skipped(vision: dict) -> bool:
    """Weather spray advice is only for confident, non-healthy, known diseases."""
    return text_llm_skipped(vision)


# ---------------------------------------------------------------------------
# Summaries
# ---------------------------------------------------------------------------
def build_summaries(result: dict) -> tuple:
    crop = result.get("crop", "")
    crop_ur = CROP_UR.get(crop, str(crop).lower())
    city = result.get("city", "")
    confidence = result.get("confidence", 0)
    severity = result.get("severity", "")
    is_demo = result.get("mode") == "demo"

    if result.get("api_failed"):
        en = (
            f"Analysis could not be completed for {crop} in {city}. "
            f"{result.get('error_message', '')} You can try Demo Mode."
        ).strip()
        ur = (
            f"{city} mein {crop_ur} ka tajziya mukammal nahi ho saka. "
            "Baad mein dobara koshish karein ya Demo Mode istemal karein."
        )
    elif result.get("needs_clearer_photo") or result.get("disease_key") == "unknown_disease":
        en = (
            f"{crop} in {city}: no reliable diagnosis (model score {confidence}/100). "
            "Please upload a clearer, close-up photo of one leaf in daylight. "
            "No treatment or spray advice is given for an unclear photo."
        )
        ur = (
            f"{city} mein {crop_ur}: model score {confidence}/100 hai; tashkhees bharosaymand nahi. "
            "Din ki roshni mein ek patte ki ziyada saaf, qareeb se tasveer dein. "
            "Dhundli tasveer par ilaaj ya spray ka mashwara nahi diya jata."
        )
    elif result.get("is_healthy"):
        en = (
            f"{crop} in {city}: Healthy leaf (model score {confidence}/100). "
            f"No spray recommended. {REQUIRED_LABEL_SENTENCE_EN}"
        )
        ur = (
            f"{city} mein {crop_ur}: Patta sehatmand hai (model score {confidence}/100). "
            f"Spray ki zaroorat nahi. {REQUIRED_LABEL_SENTENCE_UR}"
        )
    else:
        name_ur = get_card(result.get("disease_key", "")).get(
            "disease_name_ur", result.get("disease_name", "")
        )
        # Live severity is only a card default (not measured), so only demos mention it.
        sev_en = f", severity: {severity}" if is_demo else ""
        sev_ur = f", shiddat: {severity}" if is_demo else ""
        en = (
            f"{crop} in {city}: {result.get('disease_name', '')} detected "
            f"(model score {confidence}/100{sev_en}). {result.get('spray_advice_en', '')}"
        )
        ur = (
            f"{city} mein {crop_ur}: {name_ur} mili (model score {confidence}/100{sev_ur}). "
            f"{result.get('spray_advice_ur', '')}"
        )
    if is_demo:
        en = "Illustrative demo - not live. " + en
        ur = "Misaali demo - live nahin. " + ur
    return en.strip(), ur.strip()


def refresh_summaries(result: dict) -> None:
    result["summary_text_en"], result["summary_text_ur"] = build_summaries(result)


# ---------------------------------------------------------------------------
# Agent panel steps
# ---------------------------------------------------------------------------
def build_demo_steps(result: dict) -> list:
    skipped = bool(
        result.get("is_healthy") or result.get("needs_clearer_photo") or result.get("api_failed")
    )
    return [
        {
            "agent": "Vision Agent",
            "status": "done",
            "provider": "Demo data (0 API calls)",
            "detail": f"{result.get('disease_name', '')}, model score "
            f"{result.get('confidence', 0)}/100 (from demo_cases.json).",
        },
        {
            "agent": "Weather Agent",
            "status": "skipped" if skipped else "done",
            "provider": "Demo fixture",
            "detail": (
                "Skipped: no spray advice needed."
                if skipped
                else f"Fixed demo forecast: {result.get('rain_probability', 0)}% rain, "
                f"{result.get('rain_mm', 0.0)} mm. No live call."
            ),
        },
        {
            "agent": "Treatment Agent",
            "status": "done",
            "provider": "Local treatment_cards.json",
            "detail": "No text LLM calls in Demo Mode.",
        },
    ]


def build_live_steps(result: dict, ctx: dict) -> list:
    vision_log = ctx.get("vision_log", [])
    treatment_logs = ctx.get("treatment_logs", [])

    # Vision
    if result.get("api_failed"):
        v_status = "error"
        v_detail = result.get("error_message", "Vision analysis failed.")
    else:
        had_trouble = any(line.startswith(("Failed", "Skipped")) for line in vision_log)
        v_status = "fallback" if had_trouble else "done"
        v_detail = f"{result.get('disease_name', '')}, model score {result.get('confidence', 0)}/100."
        if had_trouble:
            v_detail += " An earlier model was skipped or failed."
        if result.get("needs_clearer_photo"):
            v_detail += " Score is below 60: clearer photo needed."

    # Weather
    if not ctx.get("weather_called"):
        w_status, w_provider = "skipped", "Not called"
        w_detail = "Skipped: healthy, unclear photo, failed, or unknown diagnosis."
    elif result.get("weather_unavailable"):
        w_status, w_provider = "fallback", "Open-Meteo (offline fallback)"
        w_detail = "Forecast unavailable. Generic spray advice used."
    else:
        w_status, w_provider = "done", "Open-Meteo (CC BY 4.0)"
        w_detail = (
            f"Tomorrow: {result.get('rain_probability', 0)}% rain chance, "
            f"{result.get('rain_mm', 0.0)} mm."
        )

    # Treatment
    if text_llm_skipped(result):
        t_status, t_provider = "done", "Local treatment_cards.json"
        t_detail = "Local safety guidance prepared; text LLMs skipped for this diagnosis."
    else:
        t_provider = result.get("treatment_provider", "Local treatment_cards.json")
        if str(t_provider).startswith("Local"):
            if ctx.get("polish_requested"):
                t_status = "fallback"
                t_detail = "LLM polish unavailable. Local cards used."
            else:
                t_status = "done"
                t_detail = "LLM polish is off. Local cards used."
        else:
            t_status = "done"
            t_detail = "Advice polished by the text model."
        if treatment_logs:
            t_detail += f" {treatment_logs[-1]}"

    return [
        {"agent": "Vision Agent", "status": v_status,
         "provider": result.get("vision_provider", ""), "detail": v_detail},
        {"agent": "Weather Agent", "status": w_status, "provider": w_provider, "detail": w_detail},
        {"agent": "Treatment Agent", "status": t_status, "provider": t_provider, "detail": t_detail},
    ]


def compose_failover_log(ctx: dict) -> list:
    log = [f"Vision: {line}" for line in ctx.get("vision_log", [])]
    log += [f"Weather: {line}" for line in ctx.get("weather_log", [])]
    log += list(ctx.get("treatment_logs", []))
    return log


# ---------------------------------------------------------------------------
# Demo mode (0 live API calls)
# ---------------------------------------------------------------------------
def load_demo(demo_id: str) -> None:
    case = load_demo_cases().get(demo_id)
    if not isinstance(case, dict):
        st.error("Demo case not found in data/demo_cases.json.")
        return
    result = copy.deepcopy(case)
    result["mode"] = "demo"
    # The result card only shows the (fixed) demo forecast when this is True.
    result["weather_called"] = not text_llm_skipped(result)
    refresh_summaries(result)
    st.session_state["last_result"] = result
    st.session_state["last_context"] = None
    st.session_state["last_steps"] = build_demo_steps(result)
    add_skipped(1)


# ---------------------------------------------------------------------------
# Live pipeline: Vision -> Weather -> Treatment
# ---------------------------------------------------------------------------
def run_live_analysis(uploaded_bytes: bytes, crop: str, city: dict, language: str,
                      use_llm_polish: bool, progress=None) -> None:
    steps = initial_steps()

    def update(index: int, status: str) -> None:
        steps[index]["status"] = status
        st.session_state["last_steps"] = copy.deepcopy(steps)
        if progress is not None:
            render_agent_panel(steps, language, progress)

    # 1) Vision
    update(0, "active")
    vision = analyze_image(uploaded_bytes, crop)
    had_trouble = any(
        str(line).startswith(("Failed", "Skipped")) for line in vision.get("failover_log", [])
    )
    update(0, "error" if vision.get("api_failed") else "fallback" if had_trouble else "done")
    add_calls(vision.get("calls"))

    # 2) Weather (only for confident, non-healthy, known diseases)
    weather = {}
    weather_called = not weather_skipped(vision)
    weather_log = []
    if weather_called:
        update(1, "active")
        weather = get_weather_advice(float(city["lat"]), float(city["lon"]))
        update(1, "fallback" if weather.get("weather_unavailable") else "done")
        if weather.get("weather_unavailable"):
            weather_log.append("Open-Meteo unavailable: offline fallback advice used.")
        else:
            weather_log.append(
                f"Open-Meteo OK: {weather.get('rain_probability', 0)}% rain, "
                f"{weather.get('rain_mm', 0.0)} mm tomorrow."
            )
    else:
        update(1, "skipped")
        weather_log.append("Skipped: no spray advice for healthy, unclear, failed, or unknown results.")
        add_skipped(1)

    # 3) Treatment
    update(2, "active")
    treatment = get_treatment(vision, weather, language, use_llm_polish)
    add_calls(treatment.get("calls"))
    if text_llm_skipped(vision) or treatment.get("cache_hit"):
        add_skipped(1)

    key = (language, bool(use_llm_polish))
    ctx = {
        "vision": vision,
        "weather": weather,
        "weather_called": weather_called,
        "vision_log": list(vision.get("failover_log", [])),
        "weather_log": weather_log,
        "treatment_logs": [
            f"Treatment ({language}): {line}" for line in treatment.get("failover_log", [])
        ],
        "outputs": {key: treatment},
        "active_output": key,
        "polish_requested": bool(use_llm_polish),
    }

    result = {
        "mode": "live",
        "crop": crop,
        "city": city["name"],
        "disease_key": vision.get("disease_key", "unknown_disease"),
        "disease_name": vision.get("disease_name", "Unrecognized Problem"),
        "confidence": int(vision.get("confidence", 0)),
        "severity": vision.get("severity", "Unknown"),
        "visible_symptoms": list(vision.get("visible_symptoms", [])),
        "is_healthy": bool(vision.get("is_healthy")),
        "needs_clearer_photo": bool(vision.get("needs_clearer_photo")),
        "api_failed": bool(vision.get("api_failed")),
        "error_message": vision.get("error_message", ""),
        "weather_called": weather_called,
        "rain_tomorrow": bool(weather.get("rain_tomorrow", False)),
        "rain_probability": int(weather.get("rain_probability", 0)),
        "rain_mm": float(weather.get("rain_mm", 0.0)),
        "weather_unavailable": bool(weather.get("weather_unavailable", False)),
        "spray_advice_en": treatment.get("spray_advice_en", ""),
        "spray_advice_ur": treatment.get("spray_advice_ur", ""),
        "steps_en": list(treatment.get("steps_en", [])),
        "steps_ur": list(treatment.get("steps_ur", [])),
        "cost_range_pkr": treatment.get("cost_range_pkr", ""),
        "disclaimer_en": treatment.get("disclaimer_en", ""),
        "disclaimer_ur": treatment.get("disclaimer_ur", ""),
        "vision_provider": vision.get("vision_provider", ""),
        "treatment_provider": treatment.get("treatment_provider", "Local treatment_cards.json"),
        "failover_log": compose_failover_log(ctx),
        "summary_text_en": "",
        "summary_text_ur": "",
    }
    refresh_summaries(result)

    st.session_state["last_result"] = result
    st.session_state["last_context"] = ctx
    st.session_state["last_steps"] = build_live_steps(result, ctx)
    if progress is not None:
        render_agent_panel(st.session_state["last_steps"], language, progress)


def refresh_language(language: str, use_llm_polish: bool) -> None:
    """Language/polish toggle on a live result. NEVER calls Vision or Weather.

    Only the active language's text may be polished (once per language/polish combo);
    the other language stays populated from the earlier result. Re-selecting a combo
    that was already produced re-applies it with zero new calls.
    """
    result = st.session_state.get("last_result")
    ctx = st.session_state.get("last_context")
    if not isinstance(result, dict) or not isinstance(ctx, dict) or result.get("mode") != "live":
        return

    key = (language, bool(use_llm_polish))
    if key == ctx.get("active_output") or text_llm_skipped(result):
        return

    outputs = ctx.setdefault("outputs", {})
    if key in outputs:
        out = outputs[key]
        add_skipped(1)
    else:
        with st.spinner(tr(language, "Preparing advice wording...", "Mashwaray ke alfaaz tayyar ho rahay hain...")):
            out = get_treatment(ctx["vision"], ctx["weather"], language, use_llm_polish)
        outputs[key] = out
        add_calls(out.get("calls"))
        if out.get("cache_hit"):
            add_skipped(1)
        ctx["treatment_logs"] += [
            f"Treatment ({language}): {line}" for line in out.get("failover_log", [])
        ]
    ctx["active_output"] = key

    if language == "Roman Urdu":
        result["steps_ur"] = list(out.get("steps_ur", result["steps_ur"]))
        result["spray_advice_ur"] = out.get("spray_advice_ur", result["spray_advice_ur"])
    else:
        result["steps_en"] = list(out.get("steps_en", result["steps_en"]))
        result["spray_advice_en"] = out.get("spray_advice_en", result["spray_advice_en"])

    result["treatment_provider"] = out.get("treatment_provider", result["treatment_provider"])
    ctx["polish_requested"] = bool(use_llm_polish)
    result["failover_log"] = compose_failover_log(ctx)
    refresh_summaries(result)
    st.session_state["last_steps"] = build_live_steps(result, ctx)


# ---------------------------------------------------------------------------
# App
# ---------------------------------------------------------------------------
def main() -> None:
    inject_styles()
    init_state()
    language = render_header()
    controls = render_controls(load_cities(), language)

    polish = bool(controls.get("use_llm_polish"))
    city = controls.get("city_data") or {}
    demo_id = controls.get("demo_case_id")
    # Language and polish are NOT part of the signature, so toggling them never hides
    # the report or triggers Vision/Weather again.
    signature = (demo_id,) if demo_id else (
        controls.get("fingerprint"), controls.get("crop"),
        city.get("name"), city.get("lat"), city.get("lon"),
    )

    st.subheader(tr(language, "Analysis progress", "Jaanch ki pesh raft"))
    progress = st.empty()

    if controls.get("analyze_clicked"):
        # Never show a previous result as if it belonged to the new input.
        st.session_state["last_result"] = None
        st.session_state["last_context"] = None
        st.session_state["last_steps"] = initial_steps()
        st.session_state["last_signature"] = signature
        try:
            if demo_id:
                load_demo(demo_id)
            elif controls.get("uploaded_bytes") and city:
                run_live_analysis(
                    controls["uploaded_bytes"], controls.get("crop") or "Wheat",
                    city, language, polish, progress,
                )
            else:
                st.warning(tr(
                    language,
                    "Please upload a leaf photo or pick a demo, then click Analyze.",
                    "Pehle patte ki tasveer upload karein ya demo chunein, phir check karein.",
                ))
        except Exception:
            steps = st.session_state.get("last_steps") or initial_steps()
            for step in steps:
                if step.get("status") == "active":
                    step["status"] = "error"
                elif step.get("status") == "waiting":
                    step["status"] = "skipped"
            st.session_state["last_steps"] = steps
            st.error(tr(
                language,
                "Analysis failed. Please try again or use Demo Mode.",
                "Jaanch nakam hui. Dobara koshish karein ya Demo Mode istemal karein.",
            ))

    result = st.session_state.get("last_result")
    stale = st.session_state.get("last_signature") != signature

    if isinstance(result, dict) and stale:
        render_agent_panel(initial_steps(), language, progress)
        st.info(tr(
            language,
            "Inputs changed. Analyze again to see a report for the new selection.",
            "Inputs badal gaye hain. Nayi report ke liye dobara jaanch karein.",
        ))
    elif isinstance(result, dict):
        refresh_language(language, polish)
        render_agent_panel(st.session_state.get("last_steps", []), language, progress)
        render_result_card(st.session_state["last_result"], language)
    else:
        render_agent_panel(
            st.session_state.get("last_steps", []) if not stale else initial_steps(),
            language, progress,
        )
        if not controls.get("analyze_clicked"):
            st.info(tr(
                language,
                "Upload a leaf photo or choose a demo to start.",
                "Patte ki tasveer upload karein ya demo chunein.",
            ))

    render_technical_panel(
        result if not stale else None,
        st.session_state.get("last_steps", []) if not stale else [],
        st.session_state["stats"],
        language,
    )
    render_footer(language)


if __name__ == "__main__":
    main()
