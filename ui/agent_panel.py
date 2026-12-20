"""Actual pipeline progress; technical provider traces are collapsed by default."""
import html
import streamlit as st
from ui.layout import tr

AGENTS = [("Vision Agent", "Tasveer ki jaanch"), ("Weather Agent", "Mausam ki jaanch"), ("Treatment Agent", "Mashwara")]
STATUS = {
    "waiting": ("Waiting", "Intezaar", ""),
    "active": ("Running", "Jari hai", "fd-green"),
    "done": ("Complete", "Mukammal", "fd-green"),
    "skipped": ("Skipped", "Zaroorat nahin", ""),
    "fallback": ("Fallback used", "Mutabadil istemal", "fd-amber"),
    "error": ("Error", "Masla", "fd-red"),
}


def initial_steps() -> list:
    return [{"agent": name, "status": "waiting", "provider": "", "detail": ""} for name, _ in AGENTS]


def render_agent_panel(steps: list[dict], language: str, target=None) -> None:
    steps = steps or initial_steps()
    t = lambda en, ur: tr(language, en, ur)
    parts = []
    for i, step in enumerate(steps[:3]):
        name = t(*AGENTS[i])
        en, ur, color = STATUS.get(step.get("status"), STATUS["waiting"])
        status = step.get("status", "waiting")
        symbol = {"waiting": "·", "active": "↻", "done": "✓", "skipped": "–", "fallback": "!", "error": "×"}.get(status, "·")
        active = " fd-agent-active" if status == "active" else ""
        parts.append(f'<div class="fd-agent{active}"><span class="fd-agent-icon" aria-hidden="true">{symbol}</span><div class="fd-agent-content"><strong>{html.escape(name)}</strong><span class="fd-pill {color}">{html.escape(t(en,ur))}</span></div></div>')
    (target if target is not None else st).html('<div class="fd-agent-grid" role="status" aria-live="polite">'+''.join(parts)+'</div>')


def render_technical_panel(result: dict | None, steps: list, stats: dict, language: str) -> None:
    with st.expander(tr(language, "Technical details & API activity", "Technical maloomat aur API activity")):
        st.caption(tr(language, "Session API attempts (weather may be cached separately).", "Session ki API calls (mausam ka cache alag ho sakta hai)."))
        columns = st.columns(4)
        for column, (label, key) in zip(columns, (
            ("Groq", "groq_calls"),
            ("Roboflow", "roboflow_calls"),
            ("OpenRouter", "openrouter_calls"),
            (tr(language, "Cached / skipped", "Cache / skip"), "cached_or_skipped"),
        )):
            column.metric(label, stats.get(key, 0))
        for step in steps:
            st.write(f"{step.get('agent','Agent')}: {step.get('provider','Not recorded') or 'Not recorded'} — {step.get('detail','')}")
        if result:
            logs = result.get("failover_log", [])
            if logs:
                st.code("\n".join(str(x) for x in logs), language=None, wrap_lines=True)
