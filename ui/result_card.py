"""Accessible result, weather, care-step and trace components."""

from __future__ import annotations

import html
from collections.abc import Iterable

import streamlit as st


def _safe(value: object, fallback: str = "") -> str:
    if value is None:
        return fallback
    text = str(value).strip()
    return html.escape(text) if text else fallback


def _items(value: object) -> list[str]:
    if value is None:
        return []
    if isinstance(value, str):
        return [part.strip() for part in value.splitlines() if part.strip()]
    if isinstance(value, Iterable):
        result = []
        for item in value:
            if isinstance(item, dict):
                item = item.get("text") or item.get("step") or item.get("name") or str(item)
            text = str(item).strip()
            if text:
                result.append(text)
        return result
    return [str(value).strip()]


def _render_trace(result: dict) -> None:
    with st.expander("Provider & failover trace", expanded=False):
        col1, col2 = st.columns(2)
        with col1:
            st.caption("Vision provider")
            st.write(result.get("vision_provider") or "Not recorded")
        with col2:
            st.caption("Treatment provider")
            st.write(result.get("treatment_provider") or "Local treatment card / not recorded")
        logs = _items(result.get("failover_log"))
        if logs:
            st.caption("Fallback and skip events")
            for entry in logs:
                st.markdown(f"- {_safe(entry)}")
        else:
            st.caption("No failover events were recorded.")


def _render_disclaimer(result: dict, language: str) -> None:
    key = "disclaimer_ur" if language == "Roman Urdu" else "disclaimer_en"
    fallback = (
        "Yeh sirf rehnumai hai, final tashkhees nahin. Product label par amal karein "
        "aur local agriculture officer se tasdeeq karein."
        if language == "Roman Urdu"
        else "Advisory only, not a confirmed diagnosis. Follow the product label and confirm with a local agriculture officer."
    )
    disclaimer = _safe(result.get(key), fallback)
    st.markdown(f'<div class="fd-disclaimer">{disclaimer}</div>', unsafe_allow_html=True)


def _render_weather(result: dict, language: str) -> None:
    if result.get("weather_unavailable"):
        message = "Weather forecast is unavailable. Do not infer spray timing from missing data." if language == "English" else "Weather forecast dastiyab nahin. Is data ke baghair spray timing ka faisla na karein."
        st.markdown(
            f'<div class="fd-weather"><div class="fd-weather-title">Weather check</div><div style="font-size:.82rem;color:#53665A">{_safe(message)}</div></div>',
            unsafe_allow_html=True,
        )
        return

    probability = result.get("rain_probability")
    rainfall = result.get("rain_mm")
    try:
        probability_text = f"{float(probability):.0f}%" if probability is not None else "Not available"
    except (TypeError, ValueError):
        probability_text = "Not available"
    try:
        rainfall_text = f"{float(rainfall):.1f} mm" if rainfall is not None else "Not available"
    except (TypeError, ValueError):
        rainfall_text = "Not available"

    rain_flag = bool(result.get("rain_tomorrow"))
    advice_key = "spray_advice_ur" if language == "Roman Urdu" else "spray_advice_en"
    advice = _safe(result.get(advice_key), "Check the forecast and product label before planning any application.")
    title = "Rain risk flagged for tomorrow" if rain_flag else "Weather outlook"
    rain_label = "Rain chance" if language == "English" else "Barish ka imkaan"
    amount_label = "Expected rain" if language == "English" else "Mutawaqqa barish"
    if language == "Roman Urdu":
        title = "Kal barish ka imkaan" if rain_flag else "Mausam ki surat-e-haal"
    css_class = "fd-weather fd-weather-warn" if rain_flag else "fd-weather"
    st.markdown(
        f"""
        <div class="{css_class}">
          <div class="fd-weather-title">{_safe(title)}</div>
          <div class="fd-weather-stats">
            <span><strong>{_safe(rain_label)}:</strong> {probability_text}</span>
            <span><strong>{_safe(amount_label)}:</strong> {rainfall_text}</span>
          </div>
          <div style="font-size:.82rem;color:#405449;margin-top:.55rem">{advice}</div>
          <div style="font-size:.70rem;color:#77857B;margin-top:.45rem">Weather context only. Product-label requirements and local conditions still apply.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _render_error(result: dict, language: str) -> None:
    title = "Live analysis could not be completed" if language == "English" else "Live analysis mukammal nahin ho saka"
    fallback = "Please try again or explore a clearly labelled demo case. No new diagnosis has been generated."
    if language == "Roman Urdu":
        fallback = "Dobara koshish karein ya demo case dekhein. Nayi tashkhees generate nahin hui."
    message = _safe(result.get("error_message"), fallback)
    st.markdown(
        f'<div class="fd-error"><strong>{_safe(title)}</strong><div style="margin-top:.35rem">{message}</div></div>',
        unsafe_allow_html=True,
    )
    st.info("Demo cases are prepared examples, not live diagnoses." if language == "English" else "Demo cases tayyar shuda misaalein hain, live tashkhees nahin.")
    _render_trace(result)


def _render_uncertain(result: dict, language: str) -> None:
    if language == "Roman Urdu":
        title = "Tasveer mazeed wazeh honi chahiye"
        body = "Din ki roshni mein aik mutasir pattay ki qareebi aur saaf tasveer upload karein. Zaroorat par local agriculture officer se mashwara karein."
    else:
        title = "A clearer photograph is needed"
        body = "Upload a close, focused photograph of one affected leaf in daylight. Ask a local agriculture officer for help if the symptoms remain unclear."
    st.markdown(
        f'<div class="fd-warning"><strong>{_safe(title)}</strong><div style="margin-top:.35rem">{_safe(body)}</div></div>',
        unsafe_allow_html=True,
    )
    _render_trace(result)


def _render_healthy(result: dict, language: str) -> None:
    title = "Crop appears healthy" if language == "English" else "Fasal sehatmand nazar aa rahi hai"
    body = "No spray is recommended based on this assessment." if language == "English" else "Is assessment ki bunyaad par spray ki zaroorat nazar nahin aati."
    st.markdown(
        f'<div class="fd-card"><div class="fd-result-top"><span class="fd-badge fd-badge-green">HEALTHY · SEHATMAND</span><span class="fd-overline">{_safe(result.get("mode", "LIVE RESULT"))}</span></div><div class="fd-title">{_safe(title)}</div><p style="color:#53665A;margin:.35rem 0 .8rem">{_safe(body)}</p><div class="fd-success">Continue regular crop monitoring. A photo-based assessment cannot rule out every plant-health issue.</div></div>',
        unsafe_allow_html=True,
    )
    if not result.get("weather_unavailable") and result.get("rain_probability") is not None:
        _render_weather(result, language)
    _render_disclaimer(result, language)
    _render_trace(result)


def render_result_card(result: dict, language: str) -> None:
    """Render the result using the agreed backend dictionary contract."""
    result = result or {}
    is_ur = language == "Roman Urdu"

    if result.get("api_failed"):
        _render_error(result, language)
        return
    if result.get("needs_clearer_photo"):
        _render_uncertain(result, language)
        return
    if result.get("is_healthy"):
        _render_healthy(result, language)
        return

    disease_name = _safe(result.get("disease_name"), "Condition not specified")
    crop = _safe(result.get("crop"), "Crop not specified")
    city = _safe(result.get("city"), "Location not specified")
    mode_value = str(result.get("mode") or "LIVE RESULT").upper()
    mode = "DEMO CACHED" if "DEMO" in mode_value else "LIVE RESULT"
    confidence = result.get("confidence")
    try:
        confidence_value = max(0, min(100, int(float(confidence))))
        confidence_label = f"{confidence_value}/100"
        meter = f'<div class="fd-meter"><div class="fd-meter-fill" style="width:{confidence_value}%"></div></div>'
    except (TypeError, ValueError):
        confidence_label = "Not supplied"
        meter = '<div class="fd-meter"><div class="fd-meter-fill" style="width:0%"></div></div>'

    severity = str(result.get("severity") or "None").strip().lower()
    severity_map = {
        "low": ("Low / Halki", "fd-badge-green"),
        "medium": ("Medium / Darmiyani", "fd-badge-amber"),
        "high": ("High / Zyada", "fd-badge-red"),
        "none": ("Healthy / Sehatmand", "fd-badge-neutral"),
        "healthy": ("Healthy / Sehatmand", "fd-badge-neutral"),
    }
    severity_label, severity_class = severity_map.get(severity, ("Not assessed", "fd-badge-neutral"))

    condition_label = "Mumkinah tashkhees" if is_ur else "Possible condition"
    score_label = "Model ka report kiya gaya score" if is_ur else "Model-reported score"
    score_note = "Yeh score tashkhees ki tasdeeq-shuda probability nahin hai." if is_ur else "This score is not a calibrated probability of diagnostic correctness."
    severity_heading = "Shiddat ki category" if is_ur else "Severity category"
    st.markdown(
        f"""
        <div class="fd-card">
          <div class="fd-result-top">
            <span class="fd-badge fd-badge-green">{mode}</span>
            <span class="fd-meta">{crop} · {city}</span>
          </div>
          <div class="fd-overline" style="margin-top:.95rem">{_safe(condition_label)}</div>
          <div class="fd-title">{disease_name}</div>
          <div class="fd-meter-label"><span>{_safe(score_label)}</span><strong style="color:#21342B">{confidence_label}</strong></div>
          {meter}
          <div style="font-size:.70rem;color:#77857B;margin-top:.35rem">{_safe(score_note)}</div>
          <div style="display:flex;align-items:center;gap:.55rem;flex-wrap:wrap;margin-top:.85rem">
            <span class="fd-overline">{_safe(severity_heading)}</span>
            <span class="fd-badge {severity_class}">{_safe(severity_label)}</span>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    symptoms = _items(result.get("visible_symptoms"))
    if symptoms:
        symptom_heading = "Is halat se mutaliq aam alamat" if is_ur else "Symptoms associated with this condition"
        st.markdown(f'<div class="fd-card-heading">{_safe(symptom_heading)}</div>', unsafe_allow_html=True)
        chips = "".join(f'<span class="fd-symptom">{_safe(item)}</span>' for item in symptoms)
        st.markdown(f'<div class="fd-symptoms" style="margin:.4rem 0 1rem">{chips}</div>', unsafe_allow_html=True)

    weather_heading = "Maqami mausam ki maloomat" if is_ur else "Local weather context"
    st.markdown(f'<div class="fd-card-heading">{_safe(weather_heading)}</div>', unsafe_allow_html=True)
    _render_weather(result, language)

    steps_key = "steps_ur" if is_ur else "steps_en"
    steps = _items(result.get(steps_key))
    if steps:
        care_heading = "Amali aglay qadam" if is_ur else "Practical next steps"
        st.markdown(f'<div class="fd-card-heading" style="margin-top:1rem">{_safe(care_heading)}</div>', unsafe_allow_html=True)
        li_html = "".join(f"<li>{_safe(step)}</li>" for step in steps)
        st.markdown(f'<div class="fd-card"><ol class="fd-care-list">{li_html}</ol></div>', unsafe_allow_html=True)

    raw_cost = result.get("cost_range_pkr")
    cost = _safe(raw_cost)
    if cost and cost.lower() not in {"not available", "n/a", "none", "unknown"}:
        cost_heading = "Taqribi lagat per acre" if is_ur else "Estimated cost per acre"
        cost_note = "Yeh sirf andaza hai. Kharidari se pehle maqami qeemat ki tasdeeq karein." if is_ur else "Estimate only. Verify current local prices before making a purchase."
        st.markdown(
            f'<div class="fd-card-soft"><span class="fd-mini-label">{_safe(cost_heading)}</span><div style="font-size:1.05rem;font-weight:850;color:#21342B;margin-top:.2rem">PKR {cost}</div><div style="font-size:.70rem;color:#77857B;margin-top:.2rem">{_safe(cost_note)}</div></div>',
            unsafe_allow_html=True,
        )

    st.markdown('<div style="height:.65rem"></div>', unsafe_allow_html=True)
    _render_disclaimer(result, language)

    summary_key = "summary_text_ur" if is_ur else "summary_text_en"
    summary = result.get(summary_key)
    if summary:
        st.markdown('<div style="height:.35rem"></div>', unsafe_allow_html=True)
        summary_label = "Khulasa copy ya save karein" if is_ur else "Copy or save this summary"
        with st.expander(summary_label, expanded=False):
            st.code(str(summary), language=None)

    _render_trace(result)


def render_footer() -> None:
    """Render a restrained safety and data-attribution footer."""
    st.markdown(
        """
        <div class="fd-footer">
          Fasal Dost AI is an advisory tool, not a replacement for a qualified agriculture officer.<br>
          Weather data by Open-Meteo · CC BY 4.0. Always follow the applicable product label.
        </div>
        """,
        unsafe_allow_html=True,
    )
