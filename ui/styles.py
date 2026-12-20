"""Responsive, theme-aware glass surfaces for the native Streamlit application."""
import streamlit as st


def inject_styles() -> None:
    st.html("""
    <style>
    /* Native widgets retain their rendering and semantics. Glass is deliberately
       limited to quiet surfaces; all interactive labels keep native theme text. */
    :root {
        --fd-radius: 1.15rem;
        --fd-gap: 1rem;
        --fd-focus: #C48E2B;
        --fd-green: #226B42;
        --fd-sage: #79AA83;
        --fd-shadow: 0 10px 30px rgba(16, 40, 25, .07), 0 2px 6px rgba(16, 40, 25, .035);
    }
    [data-testid="stAppViewContainer"] {
        background-image:
            radial-gradient(ellipse at 4% 0%, rgba(115, 173, 133, .19) 0%, transparent 38%),
            radial-gradient(ellipse at 95% 12%, rgba(221, 185, 98, .10) 0%, transparent 34%);
    }
    [data-testid="stMainBlockContainer"] {
        max-width: 1190px;
        padding: 3.75rem 2.5rem 2rem;
    }
    [data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlock"] { gap: .95rem; }
    [data-testid="stHeader"] { background: transparent; }
    .st-key-fd_header [data-testid="stHorizontalBlock"] { gap: 1rem; }
    .fd-brand { display: flex; align-items: center; gap: .7rem; min-width: 0; }
    .fd-mark {
        display: grid; place-items: center; width: 2.65rem; height: 2.65rem; flex: none;
        border-radius: .85rem; background: linear-gradient(145deg,#2D7B4C,#12472B);
        border: 1px solid rgba(255,255,255,.30); box-shadow: 0 5px 15px rgba(17,74,43,.15);
        color: white; font-size: 1.35rem;
    }
    .fd-brand-name { font-size: 1.32rem; font-weight: 770; letter-spacing: -.045em; line-height: 1.2; }
    .st-key-fd_header .stRadio [data-testid="stWidgetLabel"] { margin-bottom: 0; }
    .st-key-fd_header [data-testid="stCaptionContainer"] p { font-size: .75rem; margin: 0; }

    .fd-hero {
        position: relative; isolation: isolate; overflow: hidden;
        padding: clamp(1.3rem, 3.2vw, 2.35rem);
        border-radius: 1.55rem;
        border: 1px solid rgba(255,255,255,.29);
        background:
            radial-gradient(ellipse at 92% 18%, rgba(162, 211, 142, .28), transparent 44%),
            linear-gradient(112deg, #123D2C 0%, #20563B 58%, #2D6549 100%);
        /* light-dark follows the app's actual native color-scheme, not just the OS setting.
           The preceding declarations are the fallback for older browsers. */
        background:
            radial-gradient(ellipse at 93% 18%, light-dark(rgba(114,173,115,.25),rgba(162,211,142,.25)), transparent 47%),
            linear-gradient(115deg,light-dark(#F4F8F0,#123D2C),light-dark(#E2EFE0,#20563B) 62%,light-dark(#D5E8D5,#2D6549));
        color: #F1F8F1;
        color: light-dark(#173F32,#F1F8F1);
        border-color: light-dark(rgba(89,143,100,.25),rgba(255,255,255,.29));
        box-shadow: 0 14px 36px rgba(14, 62, 36, .09), inset 0 1px 0 rgba(255,255,255,.45);
        display: grid; grid-template-columns: minmax(0, 1fr) minmax(175px, 245px);
        align-items: center; column-gap: clamp(1rem, 4vw, 3rem);
    }
    .fd-hero h1 {
        color: inherit; font-size: clamp(1.65rem, 3.5vw, 2.6rem); line-height: 1.12;
        letter-spacing: -.047em; margin: 0 0 .65rem; padding: 0; max-width: 23ch; font-weight: 760;
    }
    .fd-hero p { color: #E6F0E8; color: light-dark(#345946,#E6F0E8); margin: 0; font-size: 1rem; max-width: 55ch; line-height: 1.6; }
    .fd-hero-visual { position: relative; align-self: stretch; min-height: 125px; display: grid; place-items: center; }
    .fd-glass {
        width: min(100%, 205px); padding: 1.1rem 1rem; display: grid; gap: .45rem;
        border-radius: 1.15rem; border: 1px solid rgba(255,255,255,.35);
        background: linear-gradient(145deg,rgba(255,255,255,.20),rgba(255,255,255,.075));
        background: linear-gradient(145deg,light-dark(rgba(255,255,255,.78),rgba(255,255,255,.20)),light-dark(rgba(255,255,255,.39),rgba(255,255,255,.075)));
        border-color: light-dark(rgba(255,255,255,.9),rgba(255,255,255,.35));
        -webkit-backdrop-filter: blur(12px); backdrop-filter: blur(12px);
        box-shadow: 0 12px 26px rgba(10,40,24,.14), inset 0 1px 0 rgba(255,255,255,.14);
        color: #F1F8F1; color: light-dark(#173F32,#F1F8F1); position: relative; z-index: 1;
    }
    .fd-glass strong { font-size: 1rem; color: inherit; }
    .fd-glass small { font-size: .82rem; line-height: 1.5; color: #E7F3E9; color: light-dark(#345946,#E7F3E9); }
    .fd-hero-orb { position: absolute; border-radius: 50%; pointer-events: none; }
    .fd-hero-orb-a { width: 162px; height: 162px; top: -22px; right: -8px; background: rgba(187,222,148,.16); border: 1px solid rgba(255,255,255,.19); }
    .fd-hero-orb-b { width: 105px; height: 105px; bottom: -19px; left: 0; background: rgba(239,205,120,.13); border: 1px solid rgba(255,255,255,.15); }

    /* Keyed input cards and result tiles share one surface system. */
    .st-key-fd_photo_card, .st-key-fd_crop_card, .st-key-fd_demo_card, .fd-card {
        border: 1px solid color-mix(in srgb, currentColor 16%, transparent);
        border-radius: var(--fd-radius);
        background: linear-gradient(140deg,
            color-mix(in srgb, currentColor 4%, transparent),
            color-mix(in srgb, currentColor 1.5%, transparent));
        background: linear-gradient(140deg,
            light-dark(rgba(255,255,255,.77),rgba(38,58,46,.74)),
            light-dark(rgba(255,255,255,.49),rgba(26,43,34,.62)));
        border-color: light-dark(rgba(114,149,119,.25),rgba(192,221,198,.17));
        box-shadow: var(--fd-shadow), inset 0 1px 0 light-dark(rgba(255,255,255,.85),rgba(255,255,255,.07));
        -webkit-backdrop-filter: blur(9px); backdrop-filter: blur(9px);
        min-width: 0;
    }
    .st-key-fd_photo_card, .st-key-fd_crop_card, .st-key-fd_demo_card {
        padding: 1.15rem 1.25rem;
    }
    .st-key-fd_photo_card, .st-key-fd_crop_card { height: 100%; }
    .st-key-fd_photo_card [data-testid="stHeading"] h3,
    .st-key-fd_crop_card [data-testid="stHeading"] h3 {
        font-size: 1.13rem; font-weight: 740; letter-spacing: -.02em; padding-top: 0;
    }
    .st-key-fd_mode [data-testid="stHeading"] h2 {
        font-size: clamp(1.3rem, 2vw, 1.6rem); letter-spacing: -.035em; padding: 0;
    }
    .st-key-fd_photo_card [data-testid="stImage"] img {
        max-height: 260px; object-fit: contain; border-radius: .75rem;
    }
    .st-key-fd_crop [role="radiogroup"] {
        display: grid; grid-template-columns: repeat(2,minmax(0,1fr)); gap: .55rem; align-items: stretch;
    }
    .st-key-fd_crop [role="radiogroup"] label {
        min-width: 0; padding: .70rem .55rem; min-height: 3.2rem;
        border: 1px solid color-mix(in srgb,currentColor 22%,transparent);
        border-radius: .75rem; margin: 0; transition: background .18s, border-color .18s;
    }
    .st-key-fd_crop [role="radiogroup"] label:has(input:checked) {
        border-color: #4E9C6A;
        box-shadow: inset 0 0 0 1px #4E9C6A;
        background: rgba(95, 166, 111, .15);
    }
    [data-testid="stFileUploaderDropzone"] {
        min-height: 8rem; padding: 1.1rem;
        border: 1px dashed color-mix(in srgb, currentColor 34%, transparent);
        border-radius: 1rem; background: color-mix(in srgb,currentColor 3%,transparent);
    }
    [data-testid="stButton"] button, [data-testid="stDownloadButton"] button { min-height: 44px; border-radius: .8rem; }
    [data-testid="stBaseButton-primary"]:not(:disabled) {
        background: #166534; color: #FFFFFF; border-color: #166534;
        font-weight: 720; box-shadow: 0 5px 14px rgba(22,101,52,.18);
        transition: background .18s, box-shadow .18s;
    }
    [data-testid="stBaseButton-primary"]:not(:disabled):hover { background: #14532D; color: #FFFFFF; box-shadow: 0 7px 16px rgba(22,101,52,.20); }
    [data-testid="stBaseButton-primary"]:not(:disabled) p { color: inherit; }
    .st-key-fd_actions { margin-top: .15rem; }
    .st-key-fd_actions [data-testid="stButton"] button { min-height: 48px; }
    [data-testid="stExpander"] details { border-radius: .85rem; }

    .fd-grid { display: grid; grid-template-columns: repeat(12,minmax(0,1fr)); gap: var(--fd-gap); align-items: stretch; }
    .fd-card { grid-column: span 6; padding: 1.15rem 1.25rem; overflow-wrap: anywhere; }
    .fd-wide { grid-column: span 8; } .fd-compact { grid-column: span 4; } .fd-full { grid-column: 1/-1; }
    .fd-diagnosis {
        background:
            radial-gradient(ellipse at 100% 0%, rgba(112, 183, 130, .20), transparent 68%),
            linear-gradient(145deg, color-mix(in srgb,currentColor 4%,transparent), transparent);
        background:
            radial-gradient(ellipse at 100% 0%,rgba(112,183,130,.20),transparent 68%),
            linear-gradient(145deg,light-dark(rgba(255,255,255,.82),rgba(38,58,46,.74)),light-dark(rgba(255,255,255,.5),rgba(26,43,34,.62)));
        border-color: rgba(90, 157, 112, .45);
    }
    .fd-weather {
        background: radial-gradient(ellipse at 100% 0%,rgba(116,172,170,.13),transparent 76%),color-mix(in srgb,currentColor 2.5%,transparent);
        background: radial-gradient(ellipse at 100% 0%,rgba(116,172,170,.13),transparent 76%),light-dark(rgba(255,255,255,.65),rgba(30,49,40,.66));
    }
    .fd-card h3 { color: inherit; font-size: .88rem; letter-spacing: .005em; margin: 0 0 .8rem; padding: 0; font-weight: 700; line-height: 1.35; }
    .fd-title { font-size: clamp(1.45rem, 2.8vw, 2.1rem); line-height: 1.12; font-weight: 780; letter-spacing: -.045em; margin: .7rem 0 .4rem; }
    .fd-pill {
        display: inline-flex; align-items: center; gap: .35rem; max-width: 100%;
        padding: .3rem .6rem; border-radius: 99px; border: 1px solid currentColor;
        font-size: .76rem; font-weight: 700; line-height: 1.35;
    }
    .fd-green { background: #166534; color: #fff; border-color: #166534; }
    .fd-amber { background: #F0CF79; color: #3E2F0D; border-color: #D69A2E; }
    .fd-red { background: #991B1B; color: #fff; border-color: #991B1B; }
    .fd-score { font-weight: 790; font-size: clamp(1.6rem, 2.4vw, 2.1rem); letter-spacing: -.04em; font-variant-numeric: tabular-nums; line-height: 1.1; }
    .fd-meter { height: .56rem; border-radius: 99px; overflow: hidden; background: color-mix(in srgb,currentColor 14%,transparent); margin: .75rem 0; }
    .fd-meter span { display: block; height: 100%; background: linear-gradient(90deg,#28764B,#67B07C); border-radius: 99px; }
    .fd-values { display: grid; grid-template-columns: repeat(2,minmax(0,1fr)); gap: .65rem; margin: .85rem 0 0; }
    .fd-values > div { background: color-mix(in srgb,currentColor 4%,transparent); padding: .72rem; border: 1px solid color-mix(in srgb,currentColor 10%,transparent); border-radius: .75rem; }
    .fd-value { font-size: clamp(1.22rem,2.2vw,1.65rem); font-weight: 750; line-height: 1.12; letter-spacing: -.025em; font-variant-numeric: tabular-nums; }
    .fd-card .fd-note { font-size: .83rem; line-height: 1.52; margin: .5rem 0 0; }
    .fd-card ol,.fd-card ul { padding-left: 1.25rem; margin: .45rem 0 0; }
    .fd-card li { margin: .5rem 0; line-height: 1.55; color: inherit; }
    .fd-card ol li::marker { font-weight: 750; }
    .fd-card p { color: inherit; line-height: 1.58; margin: .4rem 0; }

    .fd-agent-grid { display: grid; grid-template-columns: repeat(3,minmax(0,1fr)); gap: .65rem; margin: .15rem 0; }
    .fd-agent {
        display: flex; align-items: center; gap: .7rem; min-width: 0; padding: .76rem .85rem;
        border: 1px solid color-mix(in srgb,currentColor 15%,transparent); border-radius: .85rem;
        background: color-mix(in srgb,currentColor 2.5%,transparent);
        background: light-dark(rgba(255,255,255,.62),rgba(30,49,40,.66));
        box-shadow: 0 4px 12px rgba(16,40,25,.035); overflow-wrap: anywhere;
    }
    .fd-agent-icon {
        display: grid; place-items: center; flex: none; width: 2rem; height: 2rem; border-radius: .65rem;
        background: color-mix(in srgb,currentColor 7%,transparent);
        border: 1px solid color-mix(in srgb,currentColor 14%,transparent);
        font-size: .95rem; font-weight: 750;
    }
    .fd-agent-content { display: flex; flex-direction: column; align-items: flex-start; gap: .3rem; min-width: 0; }
    .fd-agent strong { display: block; font-size: .88rem; line-height: 1.35; font-weight: 700; }
    .fd-agent .fd-pill { font-size: .71rem; padding: .2rem .5rem; }
    .fd-agent-active { border-color: #4E9C6A; }
    .fd-agent-active .fd-agent-icon { animation: fd-active 1.8s ease-in-out infinite; }
    @keyframes fd-active { 50% { box-shadow: 0 0 0 4px rgba(88,160,110,.16); } }
    .fd-footer { border-top: 1px solid color-mix(in srgb,currentColor 15%,transparent); font-size: .79rem; text-align: center; margin: .6rem 0 0; padding: 1.05rem 0 .1rem; line-height: 1.55; }
    .fd-footer a { color: inherit; text-decoration: underline; }

    button:focus-visible, input:focus-visible, [role="combobox"]:focus-visible { outline: 3px solid var(--fd-focus); outline-offset: 2px; }
    @media(max-width: 850px) {
        [data-testid="stMainBlockContainer"] { padding-left: 1.45rem; padding-right: 1.45rem; }
        .fd-wide,.fd-compact { grid-column: span 6; }
        .fd-agent { gap: .45rem; padding: .65rem; }
    }
    @media(max-width: 680px) {
        [data-testid="stMainBlockContainer"] { padding: 3.5rem .85rem 1.5rem; }
        .fd-hero { grid-template-columns: minmax(0,1fr); padding: 1.25rem; border-radius: 1.15rem; }
        .fd-hero-visual { display: none; }
        .st-key-fd_photo_card, .st-key-fd_crop_card, .st-key-fd_demo_card { padding: .9rem; height: auto; }
        .st-key-fd_photo_card [data-testid="stImage"] img { max-height: 230px; }
        .fd-grid { grid-template-columns: minmax(0,1fr); gap: .75rem; }
        .fd-card { grid-column: 1/-1; padding: 1rem; }
        .fd-agent-grid { grid-template-columns: minmax(0,1fr); gap: .45rem; }
        .fd-agent { padding: .62rem .75rem; }
        .fd-agent-content { flex: 1; flex-direction: row; align-items: center; justify-content: space-between; gap: .4rem; }
        .fd-agent strong { min-width: 0; }
        [data-testid="stFileUploaderDropzone"] { min-height: 6rem; padding: .75rem; }
    }
    @media (prefers-reduced-motion: reduce) {
        .fd-agent-active .fd-agent-icon, .st-key-fd_crop label, [data-testid="stBaseButton-primary"] { animation: none; transition: none; }
    }
    @media (prefers-reduced-transparency: reduce) {
        .fd-card,.fd-glass,.st-key-fd_photo_card,.st-key-fd_crop_card,.st-key-fd_demo_card { -webkit-backdrop-filter: none; backdrop-filter: none; }
    }
    </style>
    """)
