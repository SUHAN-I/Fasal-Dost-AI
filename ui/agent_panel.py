"""Visible progress and provider feedback for the Fasal Dost workflow."""

from __future__ import annotations

import html

import streamlit as st


_STATUS = {
    "done": ("✓", "Done", "fd-badge-green"),
    "active": ("●", "In progress", "fd-badge-green"),
    "skipped": ("–", "Skipped", "fd-badge-neutral"),
    "fallback": ("↪", "Fallback used", "fd-badge-amber"),
    "error": ("!", "Needs attention", "fd-badge-red"),
}


def render_agent_panel(steps: list[dict], expanded: bool = False) -> None:
    """Render agent states in a single accessible Streamlit status panel."""
    if not steps:
        return

    clean_steps = []
    for item in steps:
        if not isinstance(item, dict):
            continue
        status = str(item.get("status", "skipped")).lower()
        if status not in _STATUS:
            status = "skipped"
        icon, label, badge_class = _STATUS[status]
        clean_steps.append(
            {
                "agent": html.escape(str(item.get("agent", "Agent"))),
                "status": status,
                "status_label": label,
                "icon": icon,
                "badge_class": badge_class,
                "provider": html.escape(str(item.get("provider") or "Not specified")),
                "detail": html.escape(str(item.get("detail") or "No additional details.")),
            }
        )

    if not clean_steps:
        return

    statuses = [step["status"] for step in clean_steps]
    if "error" in statuses:
        overall_state = "error"
        overall_label = "Some steps need attention"
    elif "active" in statuses:
        overall_state = "running"
        overall_label = "Fasal Dost is working through the analysis"
    else:
        overall_state = "complete"
        overall_label = "Analysis workflow update"

    status_box = st.status(
        overall_label,
        expanded=expanded,
        state=overall_state,
        width="stretch",
    )
    status_box.markdown(
        '<div class="fd-overline" style="margin-bottom:.65rem">Processing trail</div>',
        unsafe_allow_html=True,
    )

    for step in clean_steps:
        live_dot = '<span class="fd-live-dot" aria-hidden="true"></span>' if step["status"] == "active" else ""
        row = f"""
        <div style="display:flex;align-items:flex-start;gap:.7rem;padding:.65rem 0;border-bottom:1px solid #E7ECE5">
          <div style="width:1.65rem;height:1.65rem;flex:0 0 1.65rem;border-radius:50%;display:grid;place-items:center;background:#F0F5EF;color:#245B46;font-weight:900">{step['icon']}</div>
          <div style="flex:1;min-width:0">
            <div style="display:flex;align-items:center;gap:.45rem;flex-wrap:wrap">
              <strong style="color:#21342B;font-size:.88rem">{live_dot}{step['agent']}</strong>
              <span class="fd-badge {step['badge_class']}">{step['status_label']}</span>
            </div>
            <div style="font-size:.75rem;color:#65756C;margin-top:.18rem">Provider: {step['provider']}</div>
            <div style="font-size:.79rem;color:#405449;margin-top:.22rem">{step['detail']}</div>
          </div>
        </div>
        """
        status_box.markdown(row, unsafe_allow_html=True)
