"""Visual design system for the Fasal Dost AI Streamlit interface."""

import streamlit as st


def inject_styles() -> None:
    """Apply a calm, accessible, mobile-first agricultural design system."""
    st.markdown(
        r"""
        <style>
        :root {
            --fd-forest: #173F32;
            --fd-forest-2: #245B46;
            --fd-leaf: #3D795B;
            --fd-sage: #EAF1E8;
            --fd-sage-2: #F4F7F1;
            --fd-paper: #FBFAF5;
            --fd-ink: #21342B;
            --fd-muted: #65756C;
            --fd-line: #DCE5DB;
            --fd-gold: #D9A441;
            --fd-amber-bg: #FFF4DA;
            --fd-amber-ink: #76500B;
            --fd-red-bg: #FCE9E7;
            --fd-red-ink: #8F3029;
            --fd-green-bg: #E5F2E8;
            --fd-green-ink: #225A3B;
            --fd-radius: 18px;
            --fd-shadow: 0 8px 24px rgba(23, 63, 50, .07);
        }

        .stApp {
            background:
                radial-gradient(circle at 92% 2%, rgba(217,164,65,.09), transparent 21rem),
                linear-gradient(180deg, #F7F8F3 0%, #F5F7F1 52%, #FBFAF5 100%);
            color: var(--fd-ink);
        }

        [data-testid="stHeader"] { background: transparent; }
        [data-testid="stAppViewContainer"] .main .block-container {
            max-width: 1080px;
            padding-top: 1.7rem;
            padding-bottom: 3rem;
        }
        [data-testid="stSidebar"] {
            background: #F0F4ED;
            border-right: 1px solid var(--fd-line);
        }

        h1, h2, h3, h4, p, label { color: var(--fd-ink); }
        h1, h2, h3 { letter-spacing: -.035em; }
        p, li, label, [data-testid="stMarkdownContainer"] {
            line-height: 1.55;
        }
        .fd-eyebrow {
            color: #E7C477;
            text-transform: uppercase;
            letter-spacing: .16em;
            font-size: .69rem;
            font-weight: 800;
        }
        .fd-hero {
            position: relative;
            overflow: hidden;
            padding: 1.55rem 1.65rem 1.45rem;
            border-radius: 24px;
            color: #F7FAF5;
            background: linear-gradient(118deg, #153D30 0%, #205640 60%, #2E684C 100%);
            box-shadow: 0 14px 34px rgba(23,63,50,.16);
            margin-bottom: 1.25rem;
        }
        .fd-hero:after {
            content: "";
            position: absolute;
            width: 250px;
            height: 250px;
            right: -84px;
            top: -125px;
            border: 1px solid rgba(255,255,255,.13);
            border-radius: 50%;
            box-shadow: 0 0 0 24px rgba(255,255,255,.035), 0 0 0 52px rgba(255,255,255,.025);
            pointer-events: none;
        }
        .fd-hero-top {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 1rem;
            position: relative;
            z-index: 1;
        }
        .fd-brand {
            display: flex;
            align-items: center;
            gap: .8rem;
        }
        .fd-brand-mark {
            width: 46px;
            height: 46px;
            display: grid;
            place-items: center;
            border-radius: 15px;
            color: #173F32;
            background: #F2D38F;
            font-size: 1.6rem;
            flex: 0 0 auto;
        }
        .fd-brand-name {
            color: #FFFFFF;
            font-size: clamp(1.45rem, 3vw, 2rem);
            font-weight: 850;
            letter-spacing: -.055em;
            line-height: 1.02;
        }
        .fd-brand-sub {
            color: rgba(247,250,245,.74);
            font-size: .78rem;
            margin-top: .28rem;
        }
        .fd-hero-copy {
            max-width: 650px;
            margin-top: 1.25rem;
            position: relative;
            z-index: 1;
        }
        .fd-hero-title {
            color: #FFFFFF;
            font-size: clamp(1.25rem, 2.8vw, 1.75rem);
            line-height: 1.18;
            letter-spacing: -.035em;
            font-weight: 750;
            margin: 0 0 .42rem;
        }
        .fd-hero-description {
            color: rgba(247,250,245,.82);
            font-size: .94rem;
            line-height: 1.55;
            margin: 0;
            max-width: 570px;
        }
        .fd-hero-pills { display:flex; flex-wrap:wrap; gap:.45rem; margin-top:1rem; position:relative; z-index:1; }
        .fd-hero-pill {
            border: 1px solid rgba(255,255,255,.22);
            background: rgba(255,255,255,.09);
            color: #F5F8F1;
            border-radius: 999px;
            padding: .32rem .68rem;
            font-size: .72rem;
            font-weight: 650;
        }

        .fd-section-kicker {
            color: var(--fd-leaf);
            font-size: .7rem;
            letter-spacing: .13em;
            text-transform: uppercase;
            font-weight: 850;
            margin: 0 0 .28rem;
        }
        .fd-section-title {
            color: var(--fd-ink);
            font-size: 1.38rem;
            line-height: 1.2;
            letter-spacing: -.04em;
            font-weight: 800;
            margin: 0;
        }
        .fd-section-copy { color: var(--fd-muted); font-size: .88rem; margin:.38rem 0 0; }
        .fd-panel {
            background: rgba(255,255,255,.88);
            border: 1px solid var(--fd-line);
            border-radius: var(--fd-radius);
            padding: 1.05rem 1.1rem;
            box-shadow: var(--fd-shadow);
        }
        .fd-upload-hint {
            color: var(--fd-muted);
            font-size: .78rem;
            line-height: 1.48;
            background: var(--fd-sage-2);
            border: 1px dashed #BFCFBE;
            border-radius: 13px;
            padding: .75rem .85rem;
            margin-top: .45rem;
        }
        .fd-mini-label {
            color: var(--fd-muted);
            font-size: .72rem;
            font-weight: 800;
            letter-spacing: .08em;
            text-transform: uppercase;
        }
        .fd-step-strip { display:flex; flex-wrap:wrap; gap:.42rem; margin:.4rem 0 1rem; }
        .fd-step-chip {
            display:inline-flex; align-items:center; gap:.4rem;
            color:#405B4A; background:#EDF3EA; border:1px solid #DCE7D9;
            border-radius:999px; padding:.38rem .62rem; font-size:.74rem; font-weight:700;
        }
        .fd-step-number {
            display:inline-grid; place-items:center; width:1.22rem; height:1.22rem;
            border-radius:50%; color:white; background:#3D795B; font-size:.67rem;
        }

        .stButton > button, .stDownloadButton > button {
            min-height: 2.85rem;
            border-radius: 12px;
            border: 1px solid #245B46;
            background: #245B46;
            color: #FFFFFF;
            font-weight: 780;
            letter-spacing: -.01em;
            box-shadow: 0 4px 12px rgba(36,91,70,.12);
            transition: transform .16s ease, box-shadow .16s ease, background .16s ease;
        }
        .stButton > button:hover, .stDownloadButton > button:hover {
            color: #FFFFFF;
            background: #173F32;
            border-color: #173F32;
            transform: translateY(-1px);
            box-shadow: 0 7px 16px rgba(23,63,50,.17);
        }
        .stButton > button:focus-visible, .stDownloadButton > button:focus-visible,
        input:focus-visible, button:focus-visible, [role="radiogroup"]:focus-visible {
            outline: 3px solid #D9A441 !important;
            outline-offset: 3px !important;
        }
        [data-testid="stFileUploader"] section {
            border: 1px dashed #B7CBB9;
            border-radius: 13px;
            background: #FBFCF9;
        }
        [data-testid="stFileUploader"] button { border-radius: 9px; }
        [data-testid="stMetric"] {
            background: rgba(255,255,255,.78);
            border: 1px solid var(--fd-line);
            border-radius: 12px;
            padding: .55rem .65rem;
        }
        [data-testid="stMetricLabel"] { color: var(--fd-muted); }
        [data-testid="stMetricValue"] { color: var(--fd-forest); font-weight: 800; }
        [data-testid="stExpander"] {
            border: 1px solid var(--fd-line);
            border-radius: 12px;
            background: rgba(255,255,255,.75);
        }
        [data-testid="stAlert"] { border-radius: 13px; }

        .fd-card {
            background: #FFFFFF;
            border: 1px solid var(--fd-line);
            border-radius: 19px;
            padding: 1.12rem 1.2rem;
            box-shadow: var(--fd-shadow);
            margin: .25rem 0 .85rem;
            animation: fd-rise .28s ease-out both;
        }
        .fd-card-soft { background: #F8FAF6; border:1px solid #E2EAE0; border-radius:14px; padding:.85rem .95rem; }
        .fd-result-top { display:flex; justify-content:space-between; align-items:center; gap:.7rem; flex-wrap:wrap; }
        .fd-overline { color:var(--fd-muted); font-size:.7rem; letter-spacing:.12em; text-transform:uppercase; font-weight:850; }
        .fd-title { color:var(--fd-ink); font-size:clamp(1.25rem,3vw,1.8rem); font-weight:850; line-height:1.12; letter-spacing:-.05em; margin:.3rem 0 .2rem; }
        .fd-meta { color:var(--fd-muted); font-size:.79rem; }
        .fd-badge { display:inline-flex; align-items:center; border-radius:999px; padding:.35rem .65rem; font-size:.72rem; font-weight:800; border:1px solid transparent; }
        .fd-badge-green { color:var(--fd-green-ink); background:var(--fd-green-bg); border-color:#CDE4D2; }
        .fd-badge-amber { color:var(--fd-amber-ink); background:var(--fd-amber-bg); border-color:#F0D99C; }
        .fd-badge-red { color:var(--fd-red-ink); background:var(--fd-red-bg); border-color:#F0C6C2; }
        .fd-badge-neutral { color:#53635A; background:#EEF1EC; border-color:#DCE3D9; }
        .fd-meter-label { display:flex; justify-content:space-between; align-items:baseline; gap:.6rem; color:var(--fd-muted); font-size:.78rem; font-weight:700; margin:.9rem 0 .35rem; }
        .fd-meter { height:8px; border-radius:999px; background:#E8EDE6; overflow:hidden; }
        .fd-meter-fill { height:100%; border-radius:999px; background:linear-gradient(90deg,#6EA17A,#245B46); }
        .fd-card-heading { color:var(--fd-ink); font-size:.96rem; font-weight:820; margin:0 0 .55rem; }
        .fd-symptoms { display:flex; flex-wrap:wrap; gap:.42rem; }
        .fd-symptom { color:#405B4A; background:#F0F5EF; border:1px solid #DDE9DC; border-radius:9px; padding:.34rem .58rem; font-size:.77rem; }
        .fd-weather { border-radius:14px; padding:.9rem 1rem; border:1px solid #DCE7D9; background:#F4F8F1; }
        .fd-weather-warn { background:#FFF7E5; border-color:#F0DDAF; }
        .fd-weather-title { color:var(--fd-ink); font-weight:830; margin-bottom:.4rem; }
        .fd-weather-stats { display:flex; flex-wrap:wrap; gap:.5rem 1rem; color:#53665A; font-size:.79rem; }
        .fd-care-list { margin:.1rem 0 0; padding-left:1.3rem; }
        .fd-care-list li { color:#34493D; margin:.5rem 0; padding-left:.2rem; line-height:1.48; }
        .fd-disclaimer { background:#F5F4EC; border:1px solid #E6E2CF; border-left:4px solid #D9A441; border-radius:10px; padding:.75rem .85rem; color:#5F573F; font-size:.79rem; line-height:1.5; }
        .fd-error { background:#FFF0EE; border:1px solid #F0CCC7; border-left:4px solid #BF5148; border-radius:13px; padding:.9rem 1rem; color:#762F2A; }
        .fd-success { background:#EFF7F0; border:1px solid #D0E6D3; border-left:4px solid #3D795B; border-radius:13px; padding:.9rem 1rem; color:#225A3B; }
        .fd-warning { background:#FFF7E5; border:1px solid #F1DDAF; border-left:4px solid #D59A2A; border-radius:13px; padding:.9rem 1rem; color:#76500B; }
        .fd-trace { color:var(--fd-muted); font-size:.79rem; line-height:1.5; }
        .fd-footer { text-align:center; color:#77857B; font-size:.72rem; line-height:1.5; padding:1rem .3rem .25rem; }
        .fd-sidebar-title { color:var(--fd-forest); font-size:1rem; font-weight:850; letter-spacing:-.02em; }
        .fd-sidebar-note { color:var(--fd-muted); font-size:.73rem; line-height:1.45; }

        @keyframes fd-rise { from { opacity:0; transform:translateY(7px); } to { opacity:1; transform:translateY(0); } }
        @keyframes fd-pulse { 0%,100% { opacity:1; box-shadow:0 0 0 0 rgba(61,121,91,.22); } 50% { opacity:.7; box-shadow:0 0 0 5px rgba(61,121,91,0); } }
        .fd-live-dot { display:inline-block; width:8px; height:8px; border-radius:50%; background:#54A66C; animation:fd-pulse 1.6s infinite; margin-right:.35rem; }
        @media (max-width: 640px) {
            [data-testid="stAppViewContainer"] .main .block-container { padding-left:1rem; padding-right:1rem; padding-top:1rem; }
            .fd-hero { padding:1.2rem 1.1rem; border-radius:19px; }
            .fd-hero-top { align-items:flex-start; }
            .fd-card { padding:.95rem; border-radius:15px; }
            .fd-brand-mark { width:40px; height:40px; border-radius:12px; }
        }
        @media (prefers-reduced-motion: reduce) {
            *, *::before, *::after { animation-duration:.01ms !important; animation-iteration-count:1 !important; scroll-behavior:auto !important; transition-duration:.01ms !important; }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
