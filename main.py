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
from config import (
    CITIES_PATH,
    DEMO_CASES_PATH,
    OPEN_METEO_CREDIT,
    REQUIRED_LABEL_SENTENCE_EN,
)
from ui.agent_panel import render_agent_panel
from ui.layout import render_controls, render_header, render_sidebar_stats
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

    if result.get("api_failed"):
        en = (
            f"Analysis could not be completed for {crop} in {city}. "
            f"{result.get('error_message', '')} You can try Demo Mode."
        ).strip()
        ur = (
            f"{city} mein {crop_ur} ka tajziya mukammal nahi ho saka. "
            "Baad mein dobara koshish karein ya Demo Mode istemal karein."
        )
    elif result.get("needs_clearer_photo"):
        en = (
            f"{crop} in {city}: confidence is only {confidence}%. Please upload a clearer, "
            "close-up photo of one leaf in daylight. No treatment or spray advice is given "
            "for an unclear photo."
        )
        ur = (
            f"{city} mein {crop_ur}: yaqeen sirf {confidence}% hai. Din ki roshni mein ek "
            "patte ki ziyada saaf, qareeb se tasveer dein. Dhundli tasveer par ilaaj ya "
            "spray ka mashwara nahi diya jata."
        )
    elif result.get("is_healthy"):
        en = (
            f"{crop} in {city}: Healthy leaf ({confidence}% confidence). "
            f"No spray recommended. {REQUIRED_LABEL_SENTENCE_EN}"
        )
        ur = (
            f"{city} mein {crop_ur}: Patta sehatmand hai ({confidence}% yaqeen). "
            f"Spray ki zaroorat nahi. {REQUIRED_LABEL_SENTENCE_UR}"
        )
    else:
        name_ur = get_card(result.get("disease_key", "")).get(
            "disease_name_ur", result.get("disease_name", "")
        )
        en = (
            f"{crop} in {city}: {result.get('disease_name', '')} detected "
            f"({confidence}% confidence, {severity}). {result.get('spray_advice_en', '')}"
        )
        ur = (
            f"{city} mein {crop_ur}: {name_ur} mili ({confidence}% yaqeen, {severity}). "
            f"{result.get('spray_advice_ur', '')}"
        )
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
            "detail": f"{result.get('disease_name', '')} at {result.get('confidence', 0)}% (from demo_cases.json).",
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
            "status": "skipped" if skipped else "done",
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
        v_detail = f"{result.get('disease_name', '')} at {result.get('confidence', 0)}%."
        if had_trouble:
            v_detail += " An earlier model was skipped or failed."
        if result.get("needs_clearer_photo"):
            v_detail += " Confidence is below 60%: clearer photo needed."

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
        t_status, t_provider = "skipped", "Local treatment_cards.json"
        t_detail = "Text LLMs skipped for this diagnosis."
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
    refresh_summaries(result)
    st.session_state["last_result"] = result
    st.session_state["last_context"] = None
    st.session_state["last_steps"] = build_demo_steps(result)
    add_skipped(1)


# ---------------------------------------------------------------------------
# Live pipeline: Vision -> Weather -> Treatment
# ---------------------------------------------------------------------------
def find_city(cities: list, name: str) -> dict:
    for city in cities:
        if city.get("name") == name:
            return city
    return cities[0]


def run_live_analysis(uploaded_bytes: bytes, crop: str, city: dict, language: str,
                      use_llm_polish: bool) -> None:
    with st.spinner("Vision Agent is analyzing your photo..."):
        vision = analyze_image(uploaded_bytes, crop)
    add_calls(vision.get("calls"))

    weather = {}
    weather_called = not weather_skipped(vision)
    weather_log = []
    if weather_called:
        with st.spinner("Weather Agent is checking tomorrow's forecast..."):
            weather = get_weather_advice(float(city["lat"]), float(city["lon"]))
        if weather.get("weather_unavailable"):
            weather_log.append("Open-Meteo unavailable: offline fallback advice used.")
        else:
            weather_log.append(
                f"Open-Meteo OK: {weather.get('rain_probability', 0)}% rain, "
                f"{weather.get('rain_mm', 0.0)} mm tomorrow."
            )
    else:
        weather_log.append("Skipped: no spray advice for healthy, unclear, failed, or unknown results.")
        add_skipped(1)

    with st.spinner("Treatment Agent is preparing advice..."):
        treatment = get_treatment(vision, weather, language, use_llm_polish)
    add_calls(treatment.get("calls"))
    if text_llm_skipped(vision) or treatment.get("cache_hit"):
        add_skipped(1)

    ctx = {
        "vision": vision,
        "weather": weather,
        "weather_called": weather_called,
        "vision_log": list(vision.get("failover_log", [])),
        "weather_log": weather_log,
        "treatment_logs": [
            f"Treatment ({language}): {line}" for line in treatment.get("failover_log", [])
        ],
        "attempted": {(language, bool(use_llm_polish))},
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


def refresh_language(language: str, use_llm_polish: bool) -> None:
    """Language/polish toggle on a live result. NEVER calls Vision or Weather.

    Only the active language's text may be polished (once per language/polish combo);
    the other language stays populated from the earlier result.
    """
    result = st.session_state.get("last_result")
    ctx = st.session_state.get("last_context")
    if not isinstance(result, dict) or not isinstance(ctx, dict) or result.get("mode") != "live":
        return

    key = (language, bool(use_llm_polish))
    if key in ctx["attempted"]:
        return
    ctx["attempted"].add(key)

    if text_llm_skipped(result):
        return

    with st.spinner("Treatment Agent is preparing advice..."):
        out = get_treatment(ctx["vision"], ctx["weather"], language, use_llm_polish)
    add_calls(out.get("calls"))
    if out.get("cache_hit"):
        add_skipped(1)

    if language == "Roman Urdu":
        result["steps_ur"] = list(out.get("steps_ur", result["steps_ur"]))
        result["spray_advice_ur"] = out.get("spray_advice_ur", result["spray_advice_ur"])
    else:
        result["steps_en"] = list(out.get("steps_en", result["steps_en"]))
        result["spray_advice_en"] = out.get("spray_advice_en", result["spray_advice_en"])

    result["treatment_provider"] = out.get("treatment_provider", result["treatment_provider"])
    ctx["polish_requested"] = bool(use_llm_polish)
    ctx["treatment_logs"] += [
        f"Treatment ({language}): {line}" for line in out.get("failover_log", [])
    ]
    result["failover_log"] = compose_failover_log(ctx)
    refresh_summaries(result)
    st.session_state["last_steps"] = build_live_steps(result, ctx)


# ---------------------------------------------------------------------------
# App
# ---------------------------------------------------------------------------
def main() -> None:
    inject_styles()
    init_state()
    render_header()

    cities = load_cities()
    controls = render_controls([c["name"] for c in cities])

    language = controls.get("language") or "English"
    use_llm_polish = bool(controls.get("use_llm_polish"))

    if controls.get("analyze_clicked"):
        demo_id = controls.get("demo_case_id")
        uploaded_bytes = controls.get("uploaded_bytes")
        if demo_id:
            load_demo(demo_id)
        elif uploaded_bytes:
            try:
                run_live_analysis(
                    uploaded_bytes,
                    controls.get("crop") or "Wheat",
                    find_city(cities, controls.get("city")),
                    language,
                    use_llm_polish,
                )
            except Exception:
                st.error(
                    "Something went wrong while analyzing the photo. "
                    "Please try again or use Demo Mode."
                )
        else:
            st.warning("Please upload a leaf photo or pick a demo case, then click Analyze.")

    result = st.session_state.get("last_result")
    if isinstance(result, dict):
        refresh_language(language, use_llm_polish)
        result = st.session_state["last_result"]
        render_agent_panel(
            st.session_state.get("last_steps", []),
            expanded=bool(result.get("api_failed")),
        )
        render_result_card(result, language)
        st.caption(f"{OPEN_METEO_CREDIT} - https://open-meteo.com/")
    else:
        st.info("Upload a leaf photo or choose a demo case, then click Analyze.")

    render_sidebar_stats(st.session_state["stats"])
    render_footer()


main()
