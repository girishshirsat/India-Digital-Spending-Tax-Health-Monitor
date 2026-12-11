import streamlit as st

# All colours live here as CSS variables. Change them once, the whole page follows.
_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

:root {
    --navy: #1E293B;
    --navy-input: #0F172A;
    --navy-border: #334155;
    --navy-active: #334155;
    --bg: #FFFFFF;
    --border: #E5E7EB;
    --text: #1F2937;
    --text-2: #6B7280;
    --muted: #94A3B8;
    --blue: #2563EB;
    --green: #22C55E;
    --red: #EF4444;
    --amber: #F59E0B;
}

html, body, .stApp, [class*="css"] { font-family: 'Inter', Arial, sans-serif; }
.stApp { background: var(--bg); color: var(--text); }
header[data-testid="stHeader"] { height: 2.5rem; background: transparent; }
.block-container { padding-top: 2.75rem; padding-bottom: 0.75rem; max-width: 1600px; }
[data-testid="stVerticalBlock"] { gap: 0.6rem; }
#MainMenu, footer { visibility: hidden; }

/* ---------- Sidebar ---------- */
[data-testid="stSidebar"] { background: var(--navy); border-right: 1px solid var(--navy-border); }
[data-testid="stSidebar"] label p,
[data-testid="stSidebar"] label { color: #CBD5E1; font-size: 0.8rem; font-weight: 500; }
[data-testid="stSidebar"] hr { border-color: var(--navy-border); }

/* Sidebar close arrow: light on navy */
[data-testid="stSidebarCollapseButton"] button,
[data-testid="stSidebarCollapseButton"] svg,
[data-testid="stSidebarCollapseButton"] span,
[data-testid="stSidebarHeader"] button,
[data-testid="stSidebarHeader"] svg,
[data-testid="stSidebarHeader"] span { color: #E2E8F0 !important; fill: #E2E8F0 !important; }

[data-testid="stSidebar"] [data-baseweb="select"] > div {
    background: var(--navy-input);
    border: 1px solid var(--navy-border);
    border-radius: 8px;
    color: #E2E8F0;
}
[data-testid="stSidebar"] [data-baseweb="select"] svg { fill: var(--muted); }

/* Brand title above the navigation */
[data-testid="stSidebarNav"]::before {
    content: "UPI × GST Health Monitor";
    display: block;
    color: #FFFFFF;
    font-size: 1.05rem;
    font-weight: 700;
    padding: 0.25rem 1rem 0.9rem 1rem;
    border-bottom: 1px solid var(--navy-border);
    margin-bottom: 0.6rem;
}
[data-testid="stSidebar"] [data-testid="stSidebarNavLink"] { border-radius: 8px; }
[data-testid="stSidebar"] [data-testid="stSidebarNavLink"] span { color: var(--muted); font-size: 0.9rem; }
[data-testid="stSidebar"] [data-testid="stSidebarNavLink"][aria-current="page"] { background: var(--navy-active); }
[data-testid="stSidebar"] [data-testid="stSidebarNavLink"][aria-current="page"] span { color: #FFFFFF; font-weight: 600; }

/* ---------- Header ---------- */
.page-title { font-size: 26px; font-weight: 700; color: var(--text); margin: 0; line-height: 1.2; }
.page-sub { color: var(--text-2); font-size: 14px; margin: 0.25rem 0 0.5rem 0; }
.pill {
    display: inline-block; font-size: 12px; font-weight: 500; color: var(--text-2);
    border: 1px solid var(--border); border-radius: 999px; padding: 2px 12px; margin-right: 6px;
}
.pill .dot {
    display: inline-block; width: 7px; height: 7px; border-radius: 50%;
    background: var(--green); margin-right: 6px;
}
.header-wrap { margin-bottom: 0.25rem; }

/* ---------- Cards (st.container(border=True)) ---------- */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background: #FFFFFF;
    border: 1px solid var(--border);
    border-radius: 12px;
    box-shadow: 0 1px 2px rgba(16, 24, 40, 0.05);
}
[data-testid="stExpander"] { border: 1px solid var(--border); border-radius: 12px; }

/* ---------- Insight banner ---------- */
.insight {
    border: 1px solid var(--border); border-left: 4px solid var(--amber);
    border-radius: 12px; padding: 0.7rem 1rem; margin-bottom: 0.25rem;
    box-shadow: 0 1px 2px rgba(16, 24, 40, 0.05);
}
.insight-main { color: var(--text); font-size: 15px; font-weight: 600; line-height: 1.5; }
.insight-note { color: var(--text-2); font-size: 12px; margin-top: 0.35rem; line-height: 1.5; }

/* ---------- KPI card ---------- */
.kpi-label { color: var(--text-2); font-size: 13px; font-weight: 500; margin-bottom: 0.3rem; }
.kpi-value { color: var(--text); font-size: 26px; font-weight: 700; line-height: 1.15; white-space: nowrap; }
.kpi-value.alert { color: var(--amber); }
.kpi-value.empty { color: var(--muted); font-size: 20px; font-weight: 600; }
.kpi-unit { color: var(--text-2); font-size: 14px; font-weight: 500; margin-left: 0.35rem; }
.kpi-delta { font-size: 12px; font-weight: 500; margin-top: 0.3rem; min-height: 1.1rem; color: var(--muted); }
.kpi-delta.up { color: var(--green); }
.kpi-delta.down { color: var(--red); }
.kpi-delta .vs { color: var(--muted); font-weight: 400; }
.spark-gap { height: 40px; }

/* ---------- Section and chart titles ---------- */
.section-title { font-size: 22px; font-weight: 600; color: var(--text); margin: 1.5rem 0 0.75rem 0; }
.panel-title { font-size: 16px; font-weight: 600; color: var(--text); margin: 0; }
.panel-sub { font-size: 13px; color: var(--text-2); margin: 0.15rem 0 0.5rem 0; }
.note { font-size: 12px; color: var(--muted); margin: 0; }

@media (max-width: 900px) {
    .page-title { font-size: 24px; }
    .kpi-value { font-size: 24px; }
}
</style>
"""


def inject_css():
    st.markdown(_CSS, unsafe_allow_html=True)


def header(title, subtitle, period_text):
    st.markdown(
        f'<div class="header-wrap">'
        f'<p class="page-title">{title}</p>'
        f'<p class="page-sub">{subtitle}</p>'
        f'<span class="pill"><span class="dot"></span>{period_text}</span>'
        f'</div>',
        unsafe_allow_html=True,
    )


def insight(main_text, note):
    st.markdown(
        f'<div class="insight"><div class="insight-main">{main_text}</div>'
        f'<div class="insight-note">{note}</div></div>',
        unsafe_allow_html=True,
    )


def section_title(text):
    st.markdown(f'<p class="section-title">{text}</p>', unsafe_allow_html=True)


def panel_title(title, subtitle=""):
    st.markdown(
        f'<p class="panel-title">{title}</p><p class="panel-sub">{subtitle}</p>',
        unsafe_allow_html=True,
    )


def note(text):
    st.markdown(f'<p class="note">{text}</p>', unsafe_allow_html=True)