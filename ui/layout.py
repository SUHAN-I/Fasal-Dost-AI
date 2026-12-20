"""Input and page-layout components for Fasal Dost AI."""

from __future__ import annotations

from collections.abc import Sequence

import streamlit as st


_DEMO_OPTIONS = {
    "Live photo analysis": None,
    "Demo · Wheat Yellow Rust": "wheat_yellow_rust",
    "Demo · Tomato Early Blight": "tomato_early_blight",
    "Demo · Healthy leaf": "healthy_leaf",
}


def render_header() -> None:
    """Render the product hero and concise orientation copy."""
    st.markdown(
        """
        <section class="fd-hero" aria-label="Fasal Dost AI introduction">
          <div class="fd-hero-top">
            <div class="fd-brand">
              <div class="fd-brand-mark" aria-hidden="true">🌾</div>
              <div>
                <div class="fd-brand-name">Fasal Dost AI</div>
                <div class="fd-brand-sub">A practical crop-health companion</div>
              </div>
            </div>
            <div class="fd-eyebrow">FIELD GUIDE · PAKISTAN</div>
          </div>
          <div class="fd-hero-copy">
            <h1 class="fd-hero-title">A clearer next step for healthier crops.</h1>
            <p class="fd-hero-description">
              Share a clear leaf photo. Fasal Dost checks the visible signs,
              looks at local weather, and brings together practical guidance.
            </p>
          </div>
          <div class="fd-hero-pills">
            <span class="fd-hero-pill">Wheat + Tomato</span>
            <span class="fd-hero-pill">3-step AI workflow</span>
            <span class="fd-hero-pill">English · Roman Urdu</span>
          </div>
        </section>
        """,
        unsafe_allow_html=True,
    )


def render_controls(cities: Sequence[str]) -> dict:
    """Render analysis inputs and return the agreed backend input contract.

    The returned dictionary intentionally keeps the exact keys expected by
    the team's main.py orchestrator.
    """
    st.markdown(
        """
        <div style="margin:.25rem 0 .85rem">
          <div class="fd-section-kicker">Start here</div>
          <div class="fd-section-title">Check a crop</div>
          <p class="fd-section-copy">One photo is enough to begin. For best results, photograph one leaf in daylight.</p>
        </div>
        <div class="fd-step-strip" aria-label="Analysis steps">
          <span class="fd-step-chip"><span class="fd-step-number">1</span> Photo</span>
          <span class="fd-step-chip"><span class="fd-step-number">2</span> Check</span>
          <span class="fd-step-chip"><span class="fd-step-number">3</span> Next steps</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    mode_label = st.selectbox(
        "Choose how to try Fasal Dost",
        options=list(_DEMO_OPTIONS.keys()),
        index=0,
        key="fd_mode_selector",
        help="Use Live photo analysis for a new image, or choose a prepared example to explore the interface.",
    )
    demo_case_id = _DEMO_OPTIONS[mode_label]

    uploaded_bytes = None
    if demo_case_id is None:
        left, right = st.columns([1.25, 0.75], gap="large")
        with left:
            uploaded_file = st.file_uploader(
                "Upload a crop leaf photo",
                type=["jpg", "jpeg", "png", "webp"],
                accept_multiple_files=False,
                key="fd_leaf_uploader",
                help="Use a close, well-lit photo. Avoid filters, screenshots and images with several leaves overlapping.",
                max_upload_size=12,
            )
            if uploaded_file is not None:
                uploaded_bytes = uploaded_file.getvalue()
                st.image(uploaded_bytes, caption="Photo selected · ready for review", use_container_width=True)
        with right:
            st.markdown(
                """
                <div class="fd-panel">
                  <div class="fd-mini-label">Photo guide</div>
                  <div style="font-weight:800;color:#21342B;margin:.45rem 0">Help the AI see the leaf clearly</div>
                  <ul style="padding-left:1.1rem;margin:.35rem 0;color:#65756C;font-size:.82rem;line-height:1.55">
                    <li>Use daylight or bright, even light.</li>
                    <li>Keep one affected leaf in focus.</li>
                    <li>Show the whole leaf, not just a tiny spot.</li>
                    <li>Avoid blur and heavy shadows.</li>
                  </ul>
                  <div class="fd-upload-hint">The result is an AI-assisted assessment, not a confirmed laboratory diagnosis.</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown('<div class="fd-mini-label" style="margin:.8rem 0 .4rem">Crop and preferences</div>', unsafe_allow_html=True)
    crop_col, city_col = st.columns([0.85, 1.15], gap="medium")
    with crop_col:
        crop = st.radio(
            "Crop",
            options=["Wheat", "Tomato"],
            horizontal=True,
            key="fd_crop",
            help="Choose the crop shown in the photograph.",
        )
    city_options = [str(city) for city in cities if str(city).strip()]
    with city_col:
        if city_options:
            city = st.selectbox(
                "Weather location",
                options=city_options,
                key="fd_city",
                help="The current backend contract uses the configured city list. The main application maps the selected city to coordinates.",
            )
        else:
            city = ""
            st.error("No configured locations were supplied by the application.")

    language_col, polish_col = st.columns([1, 1], gap="medium")
    with language_col:
        language = st.radio(
            "Display language",
            options=["English", "Roman Urdu"],
            horizontal=True,
            key="fd_language",
        )
    with polish_col:
        use_llm_polish = st.toggle(
            "Polish wording with AI",
            value=True,
            key="fd_llm_polish",
            help="Optional wording refinement. Turning this off keeps the locally prepared guidance.",
        )

    analyze_clicked = st.button(
        "Analyze leaf  ·  Jaanch karein",
        type="primary",
        use_container_width=True,
        key="fd_analyze_button",
        disabled=(not city_options),
    )

    if analyze_clicked and demo_case_id is None and not uploaded_bytes:
        st.warning("Please upload a leaf photograph before starting the analysis.")
        analyze_clicked = False

    if demo_case_id is not None:
        st.caption("Demo mode uses a prepared example. It does not perform a new live diagnosis.")

    return {
        "demo_case_id": demo_case_id,
        "uploaded_bytes": uploaded_bytes,
        "crop": crop,
        "city": city,
        "language": language,
        "use_llm_polish": use_llm_polish,
        "analyze_clicked": analyze_clicked,
    }


def render_sidebar_stats(stats: dict) -> None:
    """Display provider-call counters without assuming every key exists."""
    stats = stats or {}
    with st.sidebar:
        st.markdown('<div class="fd-sidebar-title">System activity</div>', unsafe_allow_html=True)
        st.caption("API activity for this session")
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Roboflow", int(stats.get("roboflow_calls", 0) or 0))
            st.metric("Groq", int(stats.get("groq_calls", 0) or 0))
        with col2:
            st.metric("OpenRouter", int(stats.get("openrouter_calls", 0) or 0))
            st.metric("Cached / skipped", int(stats.get("cached_or_skipped", 0) or 0))
        st.markdown(
            '<div class="fd-sidebar-note">Never share API keys, passwords or private configuration files in screenshots or public repositories.</div>',
            unsafe_allow_html=True,
        )
