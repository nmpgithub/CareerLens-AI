"""
CareerLens AI - Shared UI Styles and Components
Professional SaaS-grade design system.
"""

GLOBAL_CSS = """
<style>
/* ═══════════════════════════════════════════════════
   CAREERLENS AI — DESIGN SYSTEM
   ═══════════════════════════════════════════════════ */

/* ── Base ─────────────────────────────────────────── */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

html, body, [class*="css"], .stApp {
    font-family: 'Inter', 'Segoe UI', system-ui, -apple-system, sans-serif !important;
}

.stApp {
    background: #f8fafc;
}

.block-container {
    max-width: 1280px;
    padding-top: 1.5rem;
    padding-bottom: 5rem;
    padding-left: 2rem;
    padding-right: 2rem;
}

/* ── Hide Streamlit chrome ──────────────────────────── */
#MainMenu { visibility: hidden; }
footer { visibility: hidden; }
header { visibility: hidden; }
.stDeployButton { display: none; }

/* ── Typography ─────────────────────────────────────── */
h1, h2, h3, h4 {
    color: #0f172a;
    letter-spacing: -0.02em;
    font-weight: 700;
}

/* ── Sidebar ─────────────────────────────────────────── */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0f172a 0%, #1e293b 100%) !important;
    border-right: 1px solid #334155;
}

[data-testid="stSidebar"] * {
    color: #cbd5e1 !important;
}

[data-testid="stSidebar"] .stSelectbox label,
[data-testid="stSidebar"] .stRadio label {
    color: #94a3b8 !important;
    font-size: 0.8rem;
    text-transform: uppercase;
    letter-spacing: 0.08em;
}

[data-testid="stSidebarNavLink"] {
    border-radius: 8px;
    margin-bottom: 2px;
    padding: 0.5rem 0.75rem;
    font-weight: 500;
    transition: all 0.15s;
}

[data-testid="stSidebarNavLink"]:hover {
    background: rgba(99, 102, 241, 0.15) !important;
    color: #a5b4fc !important;
}

[data-testid="stSidebarNavLink"][aria-selected="true"] {
    background: rgba(99, 102, 241, 0.25) !important;
    color: #a5b4fc !important;
    border-left: 3px solid #6366f1;
}
/* ── Hide internal-only pages from sidebar navigation ───── */

[data-testid="stSidebarNav"] li:has(
    a[href*="Payment"]
) {
    display: none !important;
}

[data-testid="stSidebarNav"] li:has(
    a[href*="Admin"]
) {
    display: none !important;
}
/* ── Buttons ─────────────────────────────────────────── */
.stButton > button {
    border: 0;
    border-radius: 10px;
    padding: 0.65rem 1.4rem;
    font-weight: 600;
    font-size: 0.9rem;
    background: linear-gradient(135deg, #4f46e5, #7c3aed);
    color: white !important;
    transition: all 0.2s ease;
    letter-spacing: 0.01em;
    box-shadow: 0 1px 3px rgba(79, 70, 229, 0.3);
}

.stButton > button:hover {
    transform: translateY(-1px);
    box-shadow: 0 8px 24px rgba(79, 70, 229, 0.3);
}

.stButton > button:active {
    transform: translateY(0);
}

/* ── Form controls ───────────────────────────────────── */
div[data-baseweb="select"] > div {
    border-radius: 10px;
    border: 1.5px solid #e2e8f0;
    background: white;
    font-size: 0.9rem;
    transition: border-color 0.15s;
}

div[data-baseweb="select"] > div:focus-within {
    border-color: #6366f1;
    box-shadow: 0 0 0 3px rgba(99, 102, 241, 0.1);
}

.stTextInput > div > div > input,
.stTextArea > div > div > textarea {
    border-radius: 10px;
    border: 1.5px solid #e2e8f0;
    font-size: 0.9rem;
    transition: border-color 0.15s;
}

.stTextInput > div > div > input:focus,
.stTextArea > div > div > textarea:focus {
    border-color: #6366f1;
    box-shadow: 0 0 0 3px rgba(99, 102, 241, 0.1);
}

/* ── File uploader ───────────────────────────────────── */
section[data-testid="stFileUploaderDropzone"] {
    border: 2px dashed #c7d2fe;
    background: linear-gradient(135deg, #faf5ff 0%, #eef2ff 100%);
    border-radius: 16px;
    padding: 1.5rem;
    transition: all 0.2s;
}

section[data-testid="stFileUploaderDropzone"]:hover {
    border-color: #818cf8;
    background: linear-gradient(135deg, #f5f3ff 0%, #e0e7ff 100%);
}

/* ── Metrics ─────────────────────────────────────────── */
div[data-testid="stMetric"] {
    background: white;
    border: 1px solid #e2e8f0;
    border-radius: 16px;
    padding: 1.25rem 1.5rem;
    box-shadow: 0 1px 8px rgba(15, 23, 42, 0.04);
    transition: all 0.2s;
}

div[data-testid="stMetric"]:hover {
    box-shadow: 0 4px 16px rgba(15, 23, 42, 0.08);
    transform: translateY(-1px);
}

div[data-testid="stMetricLabel"] {
    color: #64748b !important;
    font-weight: 600;
    font-size: 0.75rem;
    text-transform: uppercase;
    letter-spacing: 0.08em;
}

div[data-testid="stMetricValue"] {
    color: #0f172a !important;
    font-weight: 800;
    font-size: 2rem !important;
}

/* ── Progress bar ────────────────────────────────────── */
div[data-testid="stProgress"] > div > div > div {
    background: linear-gradient(90deg, #4f46e5, #7c3aed);
    border-radius: 999px;
}

div[data-testid="stProgress"] > div > div {
    background: #e2e8f0;
    border-radius: 999px;
}

/* ── Expander ────────────────────────────────────────── */
details[data-testid="stExpander"] {
    border: 1px solid #e2e8f0;
    border-radius: 12px;
    background: white;
    overflow: hidden;
}

details[data-testid="stExpander"] > summary {
    padding: 0.75rem 1rem;
    font-weight: 600;
    color: #374151;
}

/* ── Tabs ────────────────────────────────────────────── */
.stTabs [data-baseweb="tab-list"] {
    background: transparent;
    gap: 4px;
    border-bottom: 2px solid #e2e8f0;
    padding-bottom: 0;
}

.stTabs [data-baseweb="tab"] {
    border-radius: 8px 8px 0 0;
    padding: 0.5rem 1.25rem;
    font-weight: 600;
    color: #64748b;
    background: transparent;
    border-bottom: 2px solid transparent;
    margin-bottom: -2px;
    transition: all 0.15s;
}

.stTabs [aria-selected="true"] {
    color: #4f46e5 !important;
    border-bottom: 2px solid #4f46e5 !important;
    background: transparent !important;
}

/* ── Alerts ──────────────────────────────────────────── */
div[data-testid="stAlert"] {
    border-radius: 12px;
    border-left-width: 4px;
    padding: 1rem 1.25rem;
}

/* ── DataFrames ──────────────────────────────────────── */
div[data-testid="stDataFrame"] {
    border: 1px solid #e2e8f0;
    border-radius: 12px;
    overflow: hidden;
}

/* ════════════════════════════════════════════════════
   CUSTOM COMPONENTS
   ════════════════════════════════════════════════════ */

/* ── Hero Banner ─────────────────────────────────────── */
.cl-hero {
    background:
        radial-gradient(ellipse at 90% 10%, #ddd6fe 0%, transparent 30%),
        radial-gradient(ellipse at 10% 90%, #c7d2fe 0%, transparent 30%),
        linear-gradient(135deg, #eef2ff 0%, #faf5ff 55%, #ffffff 100%);
    border: 1px solid #e0e7ff;
    border-radius: 24px;
    padding: 3rem 3.5rem;
    margin-bottom: 2rem;
    box-shadow: 0 8px 40px rgba(79, 70, 229, 0.08);
    position: relative;
    overflow: hidden;
}

.cl-hero-badge {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: white;
    color: #4f46e5;
    border: 1px solid #c7d2fe;
    border-radius: 999px;
    padding: 0.35rem 0.9rem;
    font-size: 0.75rem;
    font-weight: 700;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    margin-bottom: 1.2rem;
}

.cl-hero-title {
    color: #0f172a;
    font-size: 3rem;
    line-height: 1.08;
    font-weight: 800;
    letter-spacing: -0.04em;
    margin-bottom: 1rem;
}

.cl-hero-title span {
    background: linear-gradient(135deg, #4f46e5, #7c3aed);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.cl-hero-subtitle {
    color: #475569;
    font-size: 1.1rem;
    line-height: 1.7;
    max-width: 680px;
    margin-bottom: 1.5rem;
}

/* ── Section Header ──────────────────────────────────── */
.cl-section-kicker {
    color: #6366f1;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    font-size: 0.72rem;
    font-weight: 700;
    margin-bottom: 0.4rem;
}

.cl-section-title {
    color: #0f172a;
    font-size: 1.5rem;
    font-weight: 700;
    letter-spacing: -0.02em;
    margin-bottom: 0.4rem;
}

.cl-section-subtitle {
    color: #64748b;
    font-size: 0.9rem;
    line-height: 1.6;
    margin-bottom: 1.5rem;
}

/* ── Cards ───────────────────────────────────────────── */
.cl-card {
    background: white;
    border: 1px solid #e2e8f0;
    border-radius: 16px;
    padding: 1.5rem;
    margin-bottom: 1rem;
    box-shadow: 0 1px 8px rgba(15, 23, 42, 0.04);
    transition: all 0.2s;
}

.cl-card:hover {
    box-shadow: 0 4px 20px rgba(15, 23, 42, 0.08);
    transform: translateY(-1px);
}

.cl-card-accent {
    border-left: 4px solid #4f46e5;
}

.cl-card-success {
    border-left: 4px solid #10b981;
    background: #f0fdf4;
}

.cl-card-warning {
    border-left: 4px solid #f59e0b;
    background: #fffbeb;
}

.cl-card-danger {
    border-left: 4px solid #ef4444;
    background: #fef2f2;
}

/* ── Skill Chips ──────────────────────────────────────── */
.cl-chip-container {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    margin: 0.75rem 0;
}

.cl-chip {
    display: inline-flex;
    align-items: center;
    padding: 6px 14px;
    background: #eef2ff;
    color: #4338ca;
    border: 1px solid #c7d2fe;
    border-radius: 999px;
    font-size: 0.82rem;
    font-weight: 600;
    white-space: nowrap;
}

.cl-chip-green {
    background: #f0fdf4;
    color: #166534;
    border-color: #bbf7d0;
}

.cl-chip-orange {
    background: #fff7ed;
    color: #9a3412;
    border-color: #fed7aa;
}

.cl-chip-gray {
    background: #f8fafc;
    color: #64748b;
    border-color: #e2e8f0;
}

/* ── Score Ring ──────────────────────────────────────── */
.cl-score-container {
    display: flex;
    align-items: center;
    gap: 2rem;
    padding: 1.5rem;
    background: white;
    border: 1px solid #e2e8f0;
    border-radius: 20px;
    margin-bottom: 1.5rem;
    box-shadow: 0 2px 12px rgba(15, 23, 42, 0.05);
}

.cl-score-ring {
    width: 100px;
    height: 100px;
    border-radius: 50%;
    background: conic-gradient(
        #4f46e5 var(--score-deg, 0deg),
        #e2e8f0 var(--score-deg, 0deg)
    );
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    box-shadow: 0 4px 16px rgba(79, 70, 229, 0.2);
}

.cl-score-inner {
    width: 76px;
    height: 76px;
    border-radius: 50%;
    background: white;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
}

.cl-score-value {
    font-size: 1.4rem;
    font-weight: 800;
    color: #0f172a;
    line-height: 1;
}

.cl-score-label {
    font-size: 0.6rem;
    color: #94a3b8;
    font-weight: 600;
    text-transform: uppercase;
}

.cl-score-info {
    flex: 1;
}

.cl-score-tier {
    font-size: 1.2rem;
    font-weight: 700;
    color: #0f172a;
    margin-bottom: 0.4rem;
}

.cl-score-desc {
    color: #64748b;
    font-size: 0.9rem;
    line-height: 1.6;
}

/* ── Match Cards ─────────────────────────────────────── */
.cl-match-card {
    background: white;
    border: 1px solid #e2e8f0;
    border-left: 4px solid #4f46e5;
    border-radius: 12px;
    padding: 1rem 1.25rem;
    margin-bottom: 10px;
    box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
}

.cl-match-label {
    color: #6366f1;
    font-size: 0.65rem;
    font-weight: 700;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    margin-bottom: 4px;
}

.cl-match-skill {
    color: #0f172a;
    font-size: 1rem;
    font-weight: 700;
    margin-bottom: 6px;
}

.cl-match-meta {
    color: #64748b;
    font-size: 0.84rem;
}

.cl-demand-badge {
    display: inline-block;
    margin-left: 8px;
    padding: 2px 8px;
    border-radius: 999px;
    font-size: 0.7rem;
    font-weight: 700;
}

.cl-badge-high { background: #fef2f2; color: #dc2626; }
.cl-badge-medium { background: #fff7ed; color: #d97706; }
.cl-badge-low { background: #f0fdf4; color: #16a34a; }

/* ── Agent Activity ───────────────────────────────────── */
.cl-agent-step {
    display: flex;
    align-items: flex-start;
    gap: 12px;
    padding: 12px 0;
    border-bottom: 1px solid #f1f5f9;
}

.cl-agent-step:last-child { border-bottom: none; }

.cl-agent-icon {
    width: 32px;
    height: 32px;
    border-radius: 8px;
    background: linear-gradient(135deg, #4f46e5, #7c3aed);
    display: flex;
    align-items: center;
    justify-content: center;
    color: white;
    font-size: 0.85rem;
    flex-shrink: 0;
}

.cl-agent-icon-success {
    background: linear-gradient(135deg, #10b981, #059669);
}

.cl-agent-icon-fail {
    background: linear-gradient(135deg, #ef4444, #dc2626);
}

.cl-agent-info {
    flex: 1;
}

.cl-agent-name {
    font-weight: 700;
    color: #0f172a;
    font-size: 0.9rem;
}

.cl-agent-action {
    color: #64748b;
    font-size: 0.82rem;
    margin-top: 2px;
}

.cl-agent-status {
    font-size: 0.75rem;
    padding: 2px 10px;
    border-radius: 999px;
    font-weight: 600;
}

.cl-status-completed { background: #dcfce7; color: #166534; }
.cl-status-running { background: #dbeafe; color: #1e40af; }
.cl-status-failed { background: #fee2e2; color: #991b1b; }

/* ── Template Cards ────────────────────────────────────── */
.cl-template-card {
    background: white;
    border: 2px solid #e2e8f0;
    border-radius: 16px;
    padding: 1.5rem;
    cursor: pointer;
    transition: all 0.2s;
    text-align: center;
}

.cl-template-card:hover {
    border-color: #818cf8;
    box-shadow: 0 4px 20px rgba(79, 70, 229, 0.12);
}

.cl-template-card.selected {
    border-color: #4f46e5;
    background: #eef2ff;
}

.cl-template-preview {
    width: 100%;
    aspect-ratio: 0.75;
    border-radius: 8px;
    margin-bottom: 1rem;
    overflow: hidden;
}

/* ── Verification Status ──────────────────────────────── */
.cl-verify-passed {
    background: #f0fdf4;
    border: 1px solid #bbf7d0;
    border-left: 4px solid #10b981;
    border-radius: 12px;
    padding: 1rem 1.25rem;
    margin-bottom: 1rem;
}

.cl-verify-failed {
    background: #fef2f2;
    border: 1px solid #fecaca;
    border-left: 4px solid #ef4444;
    border-radius: 12px;
    padding: 1rem 1.25rem;
    margin-bottom: 1rem;
}

.cl-verify-warning {
    background: #fffbeb;
    border: 1px solid #fde68a;
    border-left: 4px solid #f59e0b;
    border-radius: 12px;
    padding: 1rem 1.25rem;
    margin-bottom: 1rem;
}

/* ── Loading State ─────────────────────────────────────── */
.cl-loading {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 1rem;
    color: #4f46e5;
    font-weight: 600;
}

/* ── Empty State ───────────────────────────────────────── */
.cl-empty {
    text-align: center;
    padding: 3rem 2rem;
    color: #94a3b8;
}

.cl-empty-icon {
    font-size: 3rem;
    margin-bottom: 1rem;
}

.cl-empty-title {
    font-size: 1.1rem;
    font-weight: 600;
    color: #64748b;
    margin-bottom: 0.5rem;
}

.cl-empty-desc {
    font-size: 0.9rem;
    color: #94a3b8;
}

/* ── Divider ───────────────────────────────────────────── */
.cl-divider {
    border: none;
    border-top: 1px solid #f1f5f9;
    margin: 1.5rem 0;
}

/* ── Info Banner ───────────────────────────────────────── */
.cl-banner {
    background: linear-gradient(135deg, #eef2ff, #faf5ff);
    border: 1px solid #c7d2fe;
    border-radius: 12px;
    padding: 1rem 1.25rem;
    margin-bottom: 1rem;
}

/* ── Roadmap Timeline ──────────────────────────────────── */
.cl-timeline {
    position: relative;
    padding-left: 2rem;
}

.cl-timeline::before {
    content: '';
    position: absolute;
    left: 10px;
    top: 0;
    bottom: 0;
    width: 2px;
    background: linear-gradient(180deg, #4f46e5, #7c3aed);
    opacity: 0.3;
}

.cl-timeline-item {
    position: relative;
    margin-bottom: 1.5rem;
}

.cl-timeline-dot {
    position: absolute;
    left: -1.6rem;
    top: 4px;
    width: 12px;
    height: 12px;
    border-radius: 50%;
    background: #4f46e5;
    border: 2px solid white;
    box-shadow: 0 0 0 2px #4f46e5;
}

/* ── Question Card ─────────────────────────────────────── */
.cl-question-card {
    background: white;
    border: 1px solid #e2e8f0;
    border-radius: 12px;
    padding: 1.25rem;
    margin-bottom: 10px;
    transition: all 0.15s;
}

.cl-question-card:hover {
    border-color: #c7d2fe;
    box-shadow: 0 2px 12px rgba(79, 70, 229, 0.08);
}

.cl-question-category {
    display: inline-block;
    padding: 2px 10px;
    border-radius: 999px;
    font-size: 0.7rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    margin-bottom: 8px;
}

.cl-cat-hr { background: #dbeafe; color: #1d4ed8; }
.cl-cat-technical { background: #fce7f3; color: #9d174d; }
.cl-cat-behavioral { background: #d1fae5; color: #065f46; }
.cl-cat-project { background: #e0e7ff; color: #3730a3; }
.cl-cat-scenario { background: #fef3c7; color: #92400e; }
.cl-cat-weak-area { background: #fee2e2; color: #991b1b; }
.cl-cat-general { background: #f3f4f6; color: #374151; }

</style>
"""


def inject_css():
    """Inject CSS into Streamlit app."""
    import streamlit as st
    st.markdown(GLOBAL_CSS, unsafe_allow_html=True)


def sidebar_branding():
    """Render the CareerLens sidebar brand header."""
    import streamlit as st
    st.sidebar.markdown("""
    <div style="padding: 1.5rem 0.5rem 1rem; border-bottom: 1px solid #334155; margin-bottom: 1rem;">
        <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 0.5rem;">
            <div style="width: 36px; height: 36px; border-radius: 10px; background: linear-gradient(135deg, #4f46e5, #7c3aed); display: flex; align-items: center; justify-content: center; color: white; font-weight: 800; font-size: 1rem;">CL</div>
            <div>
                <div style="color: white; font-weight: 700; font-size: 1rem; line-height: 1.1;">CareerLens AI</div>
                <div style="color: #94a3b8; font-size: 0.7rem; text-transform: uppercase; letter-spacing: 0.08em;">Career Intelligence</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)


def hero_banner(badge: str, title: str, title_highlight: str, subtitle: str):
    """Render the page hero banner."""
    import streamlit as st
    st.markdown(f"""
    <div class="cl-hero">
        <div class="cl-hero-badge">✦ {badge}</div>
        <div class="cl-hero-title">{title}<br><span>{title_highlight}</span></div>
        <div class="cl-hero-subtitle">{subtitle}</div>
    </div>
    """, unsafe_allow_html=True)


def section_header(kicker: str, title: str, subtitle: str = ""):
    """Render a section header."""
    import streamlit as st
    st.markdown(f"""
    <div class="cl-section-kicker">{kicker}</div>
    <div class="cl-section-title">{title}</div>
    {'<div class="cl-section-subtitle">' + subtitle + '</div>' if subtitle else ''}
    """, unsafe_allow_html=True)


def skill_chips(skills: list, variant: str = "default"):
    """Render skill chips."""
    import streamlit as st
    css_class = {
        "default": "cl-chip",
        "green": "cl-chip cl-chip-green",
        "orange": "cl-chip cl-chip-orange",
        "gray": "cl-chip cl-chip-gray",
    }.get(variant, "cl-chip")

    chips_html = "".join(
        f'<span class="{css_class}">{skill}</span>'
        for skill in skills
    )
    st.markdown(
        f'<div class="cl-chip-container">{chips_html}</div>',
        unsafe_allow_html=True,
    )


def score_display(score: float, tier: str, description: str):
    """Render an animated score display."""
    import streamlit as st
    score_deg = int(score / 100 * 360)
    color = "#10b981" if score >= 70 else "#f59e0b" if score >= 50 else "#ef4444"

    st.markdown(f"""
    <div class="cl-score-container">
        <div class="cl-score-ring" style="background: conic-gradient({color} {score_deg}deg, #e2e8f0 {score_deg}deg);">
            <div class="cl-score-inner">
                <div class="cl-score-value">{score:.0f}%</div>
                <div class="cl-score-label">Score</div>
            </div>
        </div>
        <div class="cl-score-info">
            <div class="cl-score-tier">{tier}</div>
            <div class="cl-score-desc">{description}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)


def agent_activity_panel(executions: list):
    """Render the AI Agent Activity monitor."""
    import streamlit as st

    if not executions:
        st.markdown("""
        <div class="cl-empty">
            <div class="cl-empty-icon">🤖</div>
            <div class="cl-empty-title">No agent activity yet</div>
            <div class="cl-empty-desc">Upload a resume and run an analysis to see agent execution.</div>
        </div>
        """, unsafe_allow_html=True)
        return

    for ex in executions:
        status_class = {
            "completed": "cl-agent-icon-success",
            "failed": "cl-agent-icon-fail",
        }.get(ex.get("status", ""), "")

        icon = "✓" if ex.get("status") == "completed" else "✗" if ex.get("status") == "failed" else "⟳"
        status_badge_class = {
            "completed": "cl-status-completed",
            "running": "cl-status-running",
            "failed": "cl-status-failed",
        }.get(ex.get("status", ""), "cl-status-running")

        verify = ex.get("verification_status", "")
        verify_html = ""
        if verify:
            vc = "cl-status-completed" if verify == "PASSED" else "cl-status-failed"
            verify_html = f'<span class="cl-agent-status {vc}" style="margin-left:6px;">Verify: {verify}</span>'

        st.markdown(f"""
        <div class="cl-agent-step">
            <div class="cl-agent-icon {status_class}">{icon}</div>
            <div class="cl-agent-info">
                <div class="cl-agent-name">{ex.get('agent', 'Agent')}</div>
                <div class="cl-agent-action">{ex.get('action', '')}</div>
                {'<div style="color:#94a3b8;font-size:0.75rem;margin-top:3px;">' + ex.get('details', '') + '</div>' if ex.get('details') else ''}
            </div>
            <div>
                <span class="cl-agent-status {status_badge_class}">{ex.get('status', '').title()}</span>
                {verify_html}
            </div>
        </div>
        """, unsafe_allow_html=True)


def empty_state(icon: str, title: str, description: str):
    """Render an empty state."""
    import streamlit as st
    st.markdown(f"""
    <div class="cl-empty">
        <div class="cl-empty-icon">{icon}</div>
        <div class="cl-empty-title">{title}</div>
        <div class="cl-empty-desc">{description}</div>
    </div>
    """, unsafe_allow_html=True)


def verification_status(verification):
    """Render verification status card."""
    import streamlit as st
    if verification is None:
        return
    status = verification.status if hasattr(verification, 'status') else verification.get('status', 'PASSED')
    summary = verification.summary if hasattr(verification, 'summary') else verification.get('summary', '')
    flags = verification.flags if hasattr(verification, 'flags') else verification.get('flags', [])

    css = {
        "PASSED": "cl-verify-passed",
        "FAILED": "cl-verify-failed",
        "NEEDS_USER_CONFIRMATION": "cl-verify-warning",
    }.get(status, "cl-verify-warning")

    icon = {"PASSED": "✅", "FAILED": "❌", "NEEDS_USER_CONFIRMATION": "⚠️"}.get(status, "⚠️")

    st.markdown(f"""
    <div class="{css}">
        <strong>{icon} Verification: {status}</strong><br>
        <span style="font-size:0.88rem;color:#374151;">{summary}</span>
    </div>
    """, unsafe_allow_html=True)

    if flags:
        for flag in (flags if isinstance(flags[0], dict) else [f.model_dump() for f in flags]):
            severity_icon = "⚠️" if flag.get('severity') == 'warning' else "❌"
            st.markdown(f"""
            <div style="margin-top:6px;padding:8px 12px;background:#f8fafc;border-radius:8px;font-size:0.84rem;">
                {severity_icon} <strong>{flag.get('flag_type','').replace('_',' ').title()}</strong>: 
                {flag.get('claim','')} 
                <br><span style="color:#64748b;">{flag.get('suggestion','')}</span>
            </div>
            """, unsafe_allow_html=True)
