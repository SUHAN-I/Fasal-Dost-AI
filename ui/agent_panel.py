"""Visible progress, provider feedback, and failover trace for Fasal Dost AI."""

from __future__ import annotations

import html

import streamlit as st

_STATUS = {
    "waiting": ("○", "Waiting", "Intezar", "fd-badge-neutral"),
    "done": ("✓", "Done", "Mukammal", "fd-badge-green"),
    "active": ("●", "In progress", "Jari hai", "fd-badge-green"),
    "skipped": ("–", "Skipped", "Skip hua", "fd-badge-neutral"),
    "fallback": ("↪", "Fallback used", "Backup chala", "fd-badge-amber"),
    "error": ("!", "Needs attention", "Masla aya", "fd-badge-red"),
}

_AGENT_ORDER = (
    "Vision Agent",
    "Weather Agent",
    "Treatment Agent",
)


def _tr(language: str, en: str, ur: str) -> str:
    return ur if language == "Roman Urdu" else en


def _safe_int(value) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return 0


def initial_steps() -> list[dict]:
    """Return a fresh 3-agent waiting state matching main.py."""
    return [
        {"agent": name, "status": "waiting", "provider": "", "detail": ""}
        for name in _AGENT_ORDER
    ]


def _step_html(step: dict) -> str:
    live_dot = (
        '<span class="fd-live-dot" aria-hidden="true"></span>'
        if step["status"] == "active"
        else ""
    )
    return (
        '<div style="display:flex;align-items:flex-start;gap:.7rem;'
        'padding:.65rem 0;border-bottom:1px solid #E7ECE5">'
        '<div style="width:1.65rem;height:1.65rem;flex:0 0 1.65rem;'
        'border-radius:50%;display:grid;place-items:center;background:#F0F5EF;'
        f'color:#245B46;font-weight:900">{step["icon"]}</div>'
        '<div style="flex:1;min-width:0">'
        '<div style="display:flex;align-items:center;gap:.45rem;flex-wrap:wrap">'
        f'<strong style="color:#21342B;font-size:.88rem">{live_dot}{step["agent"]}</strong>'
        f'<span class="fd-badge {step["badge_class"]}">{step["status_label"]}</span>'
        "</div>"
        f'<div style="font-size:.75rem;color:#65756C;margin-top:.18rem">'
        f'{step["provider_line"]}</div>'
        f'<div style="font-size:.79rem;color:#405449;margin-top:.22rem">'
        f'{step["detail"]}</div>'
        "</div></div>"
    )


def render_agent_panel(
    steps: list[dict],
    language: str = "English",
    container=None,
    expanded: bool | None = None,
) -> None:
    """Render agent states inside an optional st.empty() placeholder."""
    if not steps:
        if container is not None:
            container.empty()
        return

    clean_steps = []
    for item in steps:
        if not isinstance(item, dict):
            continue
        status = str(item.get("status", "skipped")).lower()
        if status not in _STATUS:
            status = "skipped"
        icon, label_en, label_ur, badge_class = _STATUS[status]

        provider_raw = str(item.get("provider") or "").strip()
        if not provider_raw:
            provider_raw = _tr(language, "Not called yet", "Abhi call nahi hua")

        detail_raw = str(item.get("detail") or "").strip()
        if not detail_raw:
            if status == "waiting":
                detail_raw = _tr(language, "Waiting to start.", "Shuru honay ka intezar.")
            elif status == "active":
                detail_raw = _tr(language, "Working on this step...", "Is marhalay par kaam jari hai...")
            else:
                detail_raw = _tr(language, "No additional details.", "Izafi tafseel maujood nahi.")

        clean_steps.append(
            {
                "agent": html.escape(str(item.get("agent", "Agent"))),
                "status": status,
                "status_label": html.escape(_tr(language, label_en, label_ur)),
                "icon": icon,
                "badge_class": badge_class,
                "provider_line": html.escape(
                    f'{_tr(language, "Provider", "Zariya")}: {provider_raw}'
                ),
                "detail": html.escape(detail_raw),
            }
        )

    if not clean_steps:
        if container is not None:
            container.empty()
        return

    statuses = [step["status"] for step in clean_steps]
    all_waiting = all(status == "waiting" for status in statuses)

    slot = container.container() if container is not None else st.container()
    with slot:
        if all_waiting:
            box = st.container(border=True)
            box.markdown(
                f'<div class="fd-overline" style="margin-bottom:.45rem">'
                f'{html.escape(_tr(language, "Ready to analyze", "Jaanch ke liye tayyar"))}</div>',
                unsafe_allow_html=True,
            )
            for step in clean_steps:
                box.markdown(_step_html(step), unsafe_allow_html=True)
            return

        if "error" in statuses:
            overall_state = "error"
            overall_label = _tr(
                language,
                "Some steps need attention",
                "Kuch marahil mein masla aya",
            )
        elif "active" in statuses:
            overall_state = "running"
            overall_label = _tr(
                language,
                "Fasal Dost is working through the analysis",
                "Fasal Dost tajziya kar raha hai",
            )
        else:
            overall_state = "complete"
            overall_label = _tr(
                language,
                "Analysis workflow update",
                "Tajziyay ki pesh raft mukammal",
            )

        is_expanded = True if expanded is None else bool(expanded)
        # Do not use `with st.status(...)` so state="running" is preserved across updates.
        status_box = st.status(
            overall_label,
            expanded=is_expanded,
            state=overall_state,
            width="stretch",
        )
        status_box.markdown(
            f'<div class="fd-overline" style="margin-bottom:.65rem">'
            f'{html.escape(_tr(language, "Processing trail", "Kaam ki tarteeb"))}</div>',
            unsafe_allow_html=True,
        )
        for step in clean_steps:
            status_box.markdown(_step_html(step), unsafe_allow_html=True)


def render_technical_panel(
    result: dict | None,
    steps: list[dict],
    stats: dict,
    language: str = "English",
) -> None:
    """Render collapsible session API counters and provider failover trace."""
    safe_stats = stats if isinstance(stats, dict) else {}

    title = _tr(
        language,
        "Technical details & failover trace",
        "Technical tafseel aur failover trace",
    )
    with st.expander(title, expanded=False):
        c1, c2, c3, c4 = st.columns(4)
        c1.metric(_tr(language, "Roboflow calls", "Roboflow calls"), _safe_int(safe_stats.get("roboflow_calls")))
        c2.metric(_tr(language, "OpenRouter calls", "OpenRouter calls"), _safe_int(safe_stats.get("openrouter_calls")))
        c3.metric(_tr(language, "Groq calls", "Groq calls"), _safe_int(safe_stats.get("groq_calls")))
        c4.metric(_tr(language, "Cached / skipped", "Cached / skip"), _safe_int(safe_stats.get("cached_or_skipped")))

        if isinstance(result, dict):
            vision_provider = str(result.get("vision_provider") or _tr(language, "Not called", "Call nahi hua"))
            treatment_provider = str(result.get("treatment_provider") or _tr(language, "Not called", "Call nahi hua"))
            st.markdown(f"**{_tr(language, 'Vision provider', 'Vision zariya')}:** {vision_provider}")
            st.markdown(f"**{_tr(language, 'Treatment provider', 'Treatment zariya')}:** {treatment_provider}")

            failover_log = result.get("failover_log") or []
            st.markdown(f"**{_tr(language, 'Failover log', 'Failover record')}:**")
            if failover_log:
                for entry in failover_log:
                    st.markdown(f"- {entry}")
            else:
                st.caption(_tr(language, "No failover events recorded.", "Koi failover event nahi hua."))
        elif isinstance(steps, list) and steps:
            st.markdown(f"**{_tr(language, 'Step status', 'Marhalay')}:**")
            for step in steps:
                if not isinstance(step, dict):
                    continue
                agent = step.get("agent", "Agent")
                status = step.get("status", "skipped")
                provider = step.get("provider") or _tr(language, "Not called", "Call nahi hua")
                st.markdown(f"- **{agent}** (`{status}`) — {provider}")
        else:
            st.caption(
                _tr(
                    language,
                    "Run an analysis or demo case to inspect provider details.",
                    "Tafseel dekhnay ke liye tajziya ya demo chalayein.",
                )
            )
