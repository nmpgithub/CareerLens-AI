"""
CareerLens AI - shared design system.

One stylesheet and a small set of render helpers used by every page.
Colours, type and spacing match the theme in .streamlit/config.toml:
white ground, navy ink, one blue accent (#2563eb), Figtree, hairline
borders, tinted status pills and a navy app sidebar.

Pages call ``inject_css()`` once near the top (``inject_css("landing")``
on the public landing page, ``inject_css("auth")`` on sign-in) and
``sidebar_branding()`` to draw the brand and the app navigation.
"""

from html import escape as _escape
from urllib.parse import quote as _quote


# ============================================================
# ICONS
# One stroke icon set (24px grid, 1.75 stroke, round joins), drawn
# inline as SVG so it inherits the text colour it sits in.
# ============================================================

_ICON_PATHS = {
    "file-text": '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6"/><path d="M16 13H8"/><path d="M16 17H8"/><path d="M10 9H8"/>',
    "bar-chart": '<path d="M3 3v18h18"/><path d="M18 17V9"/><path d="M13 17V5"/><path d="M8 17v-3"/>',
    "target": '<circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/>',
    "pen": '<path d="M12 20h9"/><path d="M16.5 3.5a2.12 2.12 0 0 1 3 3L7 19l-4 1 1-4Z"/>',
    "map": '<path d="M14.1 5.55a2 2 0 0 0 1.8 0l3.65-1.83A1 1 0 0 1 21 4.62v12.76a1 1 0 0 1-.55.9l-4.56 2.27a2 2 0 0 1-1.78 0l-4.22-2.1a2 2 0 0 0-1.78 0l-3.66 1.83A1 1 0 0 1 3 19.38V6.62a1 1 0 0 1 .55-.9L8.1 3.45a2 2 0 0 1 1.8 0z"/><path d="M15 5.76v15"/><path d="M9 3.24v15"/>',
    "mic": '<path d="M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3Z"/><path d="M19 10v2a7 7 0 0 1-14 0v-2"/><path d="M12 19v3"/>',
    "message": '<path d="M7.9 20A9 9 0 1 0 4 16.1L2 22Z"/>',
    "activity": '<path d="M22 12h-4l-3 9L9 3l-3 9H2"/>',
    "upload": '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><path d="m17 8-5-5-5 5"/><path d="M12 3v12"/>',
    "search": '<circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/>',
    "wrench": '<path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z"/>',
    "check": '<path d="M20 6 9 17l-5-5"/>',
    "check-circle": '<circle cx="12" cy="12" r="10"/><path d="m9 12 2 2 4-4"/>',
    "x": '<path d="M18 6 6 18"/><path d="m6 6 12 12"/>',
    "x-circle": '<circle cx="12" cy="12" r="10"/><path d="m15 9-6 6"/><path d="m9 9 6 6"/>',
    "alert": '<path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3"/><path d="M12 9v4"/><path d="M12 17h.01"/>',
    "loader": '<path d="M21 12a9 9 0 1 1-6.22-8.56"/>',
    "inbox": '<path d="M22 12h-6l-2 3h-4l-2-3H2"/><path d="M5.45 5.11 2 12v6a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-6l-3.45-6.89A2 2 0 0 0 16.76 4H7.24a2 2 0 0 0-1.79 1.11z"/>',
    "arrow-right": '<path d="M5 12h14"/><path d="m12 5 7 7-7 7"/>',
    "bot": '<path d="M12 8V4H8"/><rect width="16" height="12" x="4" y="8" rx="2"/><path d="M2 14h2"/><path d="M20 14h2"/><path d="M15 13v2"/><path d="M9 13v2"/>',
    "shield": '<path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/><path d="m9 12 2 2 4-4"/>',
    "info": '<circle cx="12" cy="12" r="10"/><path d="M12 16v-4"/><path d="M12 8h.01"/>',
    "lock": '<rect width="18" height="11" x="3" y="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/>',
}


def _svg_uri(svg: str) -> str:
    return "data:image/svg+xml," + _quote(svg, safe="")


def _icon_uri(name: str) -> str:
    return _svg_uri(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" '
        'stroke="black" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">'
        + _ICON_PATHS[name]
        + "</svg>"
    )


def icon(name: str, size: int = 20, stroke: float = 1.75, label: str = "") -> str:
    """Return an icon from the CareerLens icon set as an inline span.

    Icons are drawn with CSS masks (see _ICON_CSS) because Streamlit's HTML
    sanitiser removes inline <svg>. The span takes the colour of its text.
    ``stroke`` is accepted for compatibility; the set uses one stroke weight.
    """
    if name not in _ICON_PATHS:
        name = "search"
    a11y = f'role="img" aria-label="{_escape(label)}"' if label else 'aria-hidden="true"'
    return (
        f'<span class="cl-icon cl-i-{name}" style="width:{size}px;height:{size}px" {a11y}></span>'
    )


# The CareerLens mark: a lens on a blue tile. Used in the sidebar brand,
# the landing nav and the sample product screen.
_LOGO_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32">'
    '<rect width="32" height="32" rx="8" fill="#2563eb"/>'
    '<circle cx="14.5" cy="14.5" r="6.25" fill="none" stroke="#fff" stroke-width="2.5"/>'
    '<path d="M19.2 19.2l4.6 4.6" stroke="#fff" stroke-width="2.5" stroke-linecap="round"/>'
    "</svg>"
)
LOGO_MARK = '<span class="cl-mark" aria-hidden="true"></span>'

_ICON_CSS = (
    ".cl-icon { display: inline-block; width: 20px; height: 20px; flex: none; vertical-align: -0.2em;"
    " background-color: currentColor;"
    " -webkit-mask: var(--cl-i) center / contain no-repeat; mask: var(--cl-i) center / contain no-repeat; }\n"
    + ".cl-mark { display: inline-block; width: 32px; height: 32px; flex: none;"
    + f' background: url("{_svg_uri(_LOGO_SVG)}") center / contain no-repeat; }}\n'
    + "\n".join(f'.cl-i-{n} {{ --cl-i: url("{_icon_uri(n)}"); }}' for n in _ICON_PATHS)
    + "\n"
)


# ============================================================
# STYLESHEET
# ============================================================

GLOBAL_CSS = """
<style>
/* CareerLens AI design system: tokens, components and page building blocks. */
:root {
    --cl-ink: #0f172a;
    --cl-body: #334155;
    --cl-muted: #475569;
    --cl-subtle: #64748b;
    --cl-line: #e2e8f0;
    --cl-line-strong: #cbd5e1;
    --cl-bg: #ffffff;
    --cl-band: #f8fafc;
    --cl-soft: #f1f5f9;
    --cl-blue: #2563eb;
    --cl-blue-hover: #1d4ed8;
    --cl-blue-50: #eff6ff;
    --cl-blue-100: #dbeafe;
    --cl-blue-300: #93c5fd;
    --cl-blue-800: #1e40af;
    --cl-green-50: #f0fdf4;
    --cl-green-200: #bbf7d0;
    --cl-green-600: #16a34a;
    --cl-green-800: #166534;
    --cl-amber-50: #fffbeb;
    --cl-amber-200: #fde68a;
    --cl-amber-500: #d97706;
    --cl-amber-800: #92400e;
    --cl-red-50: #fef2f2;
    --cl-red-200: #fecaca;
    --cl-red-600: #dc2626;
    --cl-red-800: #991b1b;
    --cl-navy: #0f172a;
    --cl-navy-2: #1e293b;
    --cl-radius-sm: 8px;
    --cl-radius: 10px;
    --cl-radius-lg: 14px;
    --cl-shadow-sm: 0 1px 2px rgba(15, 23, 42, 0.06);
    --cl-shadow-shot: 0 2px 4px rgba(15, 23, 42, 0.06), 0 30px 60px rgba(15, 23, 42, 0.12);
    --cl-font: "Figtree", ui-sans-serif, system-ui, -apple-system, "Segoe UI", sans-serif;
    --cl-ease-out: cubic-bezier(0.16, 1, 0.3, 1);
}

/* Browser surfaces */
::selection { background: #bfdbfe; color: #0f172a; }
html { scrollbar-color: #cbd5e1 transparent; }
::-webkit-scrollbar { width: 10px; height: 10px; }
::-webkit-scrollbar-thumb { background: #cbd5e1; border-radius: 999px; border: 2px solid #ffffff; }
::-webkit-scrollbar-track { background: transparent; }
.stApp a { text-underline-offset: 3px; }
.stApp :focus-visible { outline: 2px solid var(--cl-blue); outline-offset: 2px; }
.stApp input, .stApp textarea { caret-color: var(--cl-blue); }

/* Layout */
.stMain .block-container,
[data-testid="stMainBlockContainer"] {
    max-width: 1200px;
    padding: 4.25rem 2rem 5rem;
}
@media (max-width: 640px) {
    .stMain .block-container,
    [data-testid="stMainBlockContainer"] { padding: 3.75rem 1rem 4rem; }
}
header[data-testid="stHeader"] { background: transparent; }

/* Streamlit chrome visitors never need */
#MainMenu, [data-testid="stMainMenu"], .stDeployButton,
[data-testid="stAppDeployButton"], footer { display: none !important; }

/* Type */
.stApp h1, .stApp h2, .stApp h3, .stApp h4 { color: var(--cl-ink); letter-spacing: -0.02em; }
.stApp h1 { font-weight: 800; letter-spacing: -0.03em; }
.stApp h2, .stApp h3 { font-weight: 700; }
[data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3, [data-testid="stSidebar"] h4 { color: #f8fafc; }
.stMain [data-testid="stMarkdownContainer"] p,
.stMain [data-testid="stMarkdownContainer"] li { line-height: 1.6; }
[data-testid="stCaptionContainer"] { color: var(--cl-subtle); opacity: 1; }
.stApp [data-testid="stMetricValue"],
.stApp table { font-variant-numeric: tabular-nums; }

/* Sidebar */
[data-testid="stSidebar"] { border-right: 1px solid var(--cl-navy-2); }
[data-testid="stSidebarUserContent"] { padding-top: 1rem; }
.cl-brand {
    display: flex; align-items: center; gap: 0.7rem;
    padding: 0 0.25rem 1rem; margin-bottom: 0.25rem;
    border-bottom: 1px solid var(--cl-navy-2);
    font-family: var(--cl-font);
}
.cl-brand .cl-mark { flex: none; }
.cl-brand-name { color: #f8fafc; font-weight: 700; font-size: 1.05rem; letter-spacing: -0.01em; line-height: 1.2; }
.cl-brand-sub { color: #94a3b8; font-size: 0.8rem; line-height: 1.3; }
.cl-nav-label {
    color: #94a3b8; font-size: 0.75rem; font-weight: 600;
    margin: 1rem 0.6rem 0.2rem; font-family: var(--cl-font);
}
[data-testid="stSidebar"] [data-testid="stPageLink-NavLink"] {
    border-radius: var(--cl-radius-sm);
    padding: 0.35rem 0.6rem;
    transition: background-color 0.15s ease;
}
[data-testid="stSidebar"] [data-testid="stPageLink-NavLink"]:hover { background: rgba(148, 163, 184, 0.12); }
[data-testid="stSidebar"] [data-testid="stPageLink-NavLink"] span { color: #cbd5e1; font-weight: 500; }
[data-testid="stSidebarNavLink"] { border-radius: var(--cl-radius-sm); }
/* Internal pages stay out of the automatic nav if it is ever re-enabled */
[data-testid="stSidebarNav"] li:has(a[href*="Payment"]),
[data-testid="stSidebarNav"] li:has(a[href*="Admin"]) { display: none !important; }

/* Buttons */
.stButton > button, .stDownloadButton > button,
.stFormSubmitButton > button, .stLinkButton > a {
    font-weight: 600;
    border-radius: var(--cl-radius);
    min-height: 2.75rem;
    padding: 0.5rem 1.1rem;
    transition: background-color 0.15s ease, border-color 0.15s ease, color 0.15s ease, box-shadow 0.15s ease;
}
.stApp button[kind="primary"], .stApp button[data-testid="stBaseButton-primary"],
.stApp button[data-testid="stBaseButton-primaryFormSubmit"] {
    background: var(--cl-blue);
    border: 1px solid var(--cl-blue);
    color: #ffffff;
    box-shadow: 0 1px 2px rgba(15, 23, 42, 0.08), 0 4px 12px rgba(37, 99, 235, 0.18);
}
.stApp button[kind="primary"]:hover, .stApp button[data-testid="stBaseButton-primary"]:hover,
.stApp button[data-testid="stBaseButton-primaryFormSubmit"]:hover {
    background: var(--cl-blue-hover);
    border-color: var(--cl-blue-hover);
    color: #ffffff;
}
.stMain button[kind="secondary"], .stMain button[data-testid="stBaseButton-secondary"],
.stMain button[data-testid="stBaseButton-secondaryFormSubmit"] {
    background: #ffffff;
    border: 1px solid var(--cl-line-strong);
    color: var(--cl-ink);
}
.stMain button[kind="secondary"]:hover, .stMain button[data-testid="stBaseButton-secondary"]:hover,
.stMain button[data-testid="stBaseButton-secondaryFormSubmit"]:hover {
    background: var(--cl-band);
    border-color: #94a3b8;
    color: var(--cl-ink);
}
.stApp button:disabled, .stApp button:disabled:hover { opacity: 0.5; cursor: not-allowed; box-shadow: none; }

/* Inputs: field colour comes from theme.secondaryBackgroundColor */
.stMain [data-testid="stWidgetLabel"] p { font-weight: 600; color: var(--cl-ink); }

/* File uploader */
.stApp [data-testid="stFileUploaderDropzone"] {
    border: 1.5px dashed var(--cl-blue-300);
    background: #f8fbff;
    border-radius: var(--cl-radius-lg);
    transition: border-color 0.15s ease, background-color 0.15s ease;
}
.stApp [data-testid="stFileUploaderDropzone"]:hover { border-color: var(--cl-blue); background: var(--cl-blue-50); }

/* Metrics */
.stMain [data-testid="stMetric"] {
    background: #ffffff;
    border: 1px solid var(--cl-line);
    border-radius: 12px;
    padding: 1rem 1.25rem;
}
.stMain [data-testid="stMetricLabel"] p { color: var(--cl-subtle); font-weight: 500; font-size: 0.875rem; }
.stMain [data-testid="stMetricValue"] { color: var(--cl-ink); font-weight: 700; letter-spacing: -0.02em; }

/* Expanders, tabs, alerts, tables */
.stApp [data-testid="stExpander"] details { border-color: var(--cl-line); border-radius: 12px; background: #ffffff; }
.stApp [data-testid="stExpander"] summary { font-weight: 600; }
.stApp [data-baseweb="tab"] { font-weight: 600; }
.stApp [data-testid="stAlert"] { border-radius: var(--cl-radius); }
.stApp [data-testid="stProgress"] [role="progressbar"] > div > div { border-radius: 999px; }

/* ============================================================
   COMPONENTS
   ============================================================ */

/* Page header (tool pages) */
.cl-page-head, .cl-hero {
    padding: 0 0 1.25rem;
    margin: 0 0 1.5rem;
    border-bottom: 1px solid var(--cl-line);
    font-family: var(--cl-font);
}
.cl-page-title, .cl-hero-title {
    font-size: clamp(1.75rem, 1.25rem + 1.5vw, 2.25rem);
    font-weight: 800;
    letter-spacing: -0.03em;
    line-height: 1.15;
    color: var(--cl-ink);
    margin: 0;
    text-wrap: balance;
}
.cl-hero-title span { color: inherit; background: none; -webkit-text-fill-color: currentColor; }
.cl-page-sub, .cl-hero-subtitle {
    margin: 0.5rem 0 0;
    color: var(--cl-muted);
    font-size: 1.0625rem;
    line-height: 1.6;
    max-width: 68ch;
}
/* Retired: labels above headings. Kept hidden for any page still emitting them. */
.cl-hero-badge, .cl-section-kicker { display: none !important; }

/* Section header */
.cl-section-head { margin: 0.5rem 0 1rem; font-family: var(--cl-font); }
.cl-section-title {
    font-size: 1.25rem; font-weight: 700; letter-spacing: -0.02em;
    color: var(--cl-ink); line-height: 1.3; margin: 0;
}
.cl-section-subtitle { color: var(--cl-muted); font-size: 0.95rem; line-height: 1.6; margin: 0.3rem 0 0; max-width: 72ch; }

/* Cards and tinted panels */
.cl-card {
    background: #ffffff;
    border: 1px solid var(--cl-line);
    border-radius: 12px;
    padding: 1.25rem 1.35rem;
    margin-bottom: 1rem;
    font-family: var(--cl-font);
    color: var(--cl-body);
}
.cl-card-accent { background: var(--cl-blue-50); border-color: var(--cl-blue-100); }
.cl-card-success { background: var(--cl-green-50); border-color: var(--cl-green-200); }
.cl-card-warning { background: var(--cl-amber-50); border-color: var(--cl-amber-200); }
.cl-card-danger { background: var(--cl-red-50); border-color: var(--cl-red-200); }
.cl-banner {
    background: var(--cl-blue-50);
    border: 1px solid var(--cl-blue-100);
    border-radius: 12px;
    padding: 1rem 1.25rem;
    margin-bottom: 1rem;
    color: var(--cl-body);
}

/* Pills and chips */
.cl-chip-container { display: flex; flex-wrap: wrap; gap: 0.5rem; margin: 0.75rem 0; }
.cl-chip, .cl-pill {
    display: inline-flex; align-items: center; gap: 0.35rem;
    padding: 0.3rem 0.75rem;
    background: var(--cl-blue-50); color: var(--cl-blue-800);
    border: 1px solid var(--cl-blue-100);
    border-radius: 999px;
    font-size: 0.85rem; font-weight: 600; line-height: 1.3;
    white-space: nowrap;
    font-family: var(--cl-font);
}
.cl-pill { font-size: 0.78rem; padding: 0.2rem 0.6rem; }
.cl-chip { max-width: 100%; white-space: normal; overflow-wrap: anywhere; }
.cl-chip-green, .cl-pill-green { background: var(--cl-green-50); color: var(--cl-green-800); border-color: var(--cl-green-200); }
.cl-chip-orange, .cl-pill-amber { background: var(--cl-amber-50); color: var(--cl-amber-800); border-color: var(--cl-amber-200); }
.cl-chip-red, .cl-pill-red { background: var(--cl-red-50); color: var(--cl-red-800); border-color: var(--cl-red-200); }
.cl-chip-gray, .cl-pill-gray { background: var(--cl-band); color: var(--cl-muted); border-color: var(--cl-line); }

/* Score */
.cl-score, .cl-score-container {
    display: flex; align-items: center; gap: 1.75rem;
    padding: 1.25rem 1.5rem;
    background: #ffffff;
    border: 1px solid var(--cl-line);
    border-radius: var(--cl-radius-lg);
    margin-bottom: 1.5rem;
    font-family: var(--cl-font);
}
.cl-score-figure { display: flex; flex-direction: column; min-width: 7.5rem; }
.cl-score-value {
    font-size: 3rem; font-weight: 800; letter-spacing: -0.04em; line-height: 1;
    color: var(--cl-ink); font-variant-numeric: tabular-nums;
}
.cl-score-caption { color: var(--cl-subtle); font-size: 0.85rem; font-weight: 500; margin-top: 0.35rem; }
.cl-score-body { flex: 1; min-width: 0; }
.cl-score-desc { color: var(--cl-muted); font-size: 0.95rem; line-height: 1.6; margin: 0.5rem 0 0.75rem; max-width: 64ch; }
.cl-meter { height: 8px; background: var(--cl-soft); border-radius: 999px; overflow: hidden; }
.cl-meter i { display: block; height: 100%; border-radius: 999px; background: var(--cl-blue); }
.cl-meter-green i { background: var(--cl-green-600); }
.cl-meter-amber i { background: var(--cl-amber-500); }
.cl-meter-red i { background: var(--cl-red-600); }
@media (max-width: 640px) {
    .cl-score, .cl-score-container { flex-direction: column; align-items: flex-start; gap: 0.75rem; }
}

/* Skill match cards */
.cl-match-card {
    background: #ffffff;
    border: 1px solid var(--cl-line);
    border-radius: 12px;
    padding: 0.9rem 1.1rem;
    margin-bottom: 0.6rem;
    font-family: var(--cl-font);
}
.cl-match-label { color: var(--cl-subtle); font-size: 0.8rem; font-weight: 500; margin-bottom: 0.15rem; }
.cl-match-skill { color: var(--cl-ink); font-size: 1rem; font-weight: 700; margin-bottom: 0.3rem; }
.cl-match-meta { color: var(--cl-muted); font-size: 0.875rem; }
.cl-demand-badge {
    display: inline-block; margin-left: 0.5rem;
    padding: 0.1rem 0.5rem; border-radius: 999px;
    font-size: 0.75rem; font-weight: 600; border: 1px solid transparent;
}
.cl-badge-high { background: var(--cl-red-50); color: var(--cl-red-800); border-color: var(--cl-red-200); }
.cl-badge-medium { background: var(--cl-amber-50); color: var(--cl-amber-800); border-color: var(--cl-amber-200); }
.cl-badge-low { background: var(--cl-green-50); color: var(--cl-green-800); border-color: var(--cl-green-200); }

/* Agent activity */
.cl-agent-step {
    display: flex; align-items: flex-start; gap: 0.75rem;
    padding: 0.8rem 0;
    border-bottom: 1px solid var(--cl-soft);
    font-family: var(--cl-font);
}
.cl-agent-step:last-child { border-bottom: none; }
.cl-agent-icon {
    width: 2rem; height: 2rem; border-radius: var(--cl-radius-sm);
    display: flex; align-items: center; justify-content: center; flex: none;
    background: var(--cl-blue-50); color: var(--cl-blue); border: 1px solid var(--cl-blue-100);
}
.cl-agent-icon-success { background: var(--cl-green-50); color: var(--cl-green-600); border-color: var(--cl-green-200); }
.cl-agent-icon-fail { background: var(--cl-red-50); color: var(--cl-red-600); border-color: var(--cl-red-200); }
.cl-agent-info { flex: 1; min-width: 0; }
.cl-agent-name { font-weight: 700; color: var(--cl-ink); font-size: 0.95rem; }
.cl-agent-action { color: var(--cl-muted); font-size: 0.875rem; margin-top: 0.1rem; }
.cl-agent-details { color: var(--cl-subtle); font-size: 0.8rem; margin-top: 0.2rem; }
.cl-agent-badges { display: flex; flex-wrap: wrap; gap: 0.35rem; justify-content: flex-end; }
/* On phones the status pills drop under the text instead of squeezing it. */
@media (max-width: 640px) {
    .cl-agent-step { flex-wrap: wrap; }
    .cl-agent-badges { flex-basis: 100%; justify-content: flex-start; padding-left: 2.75rem; }
}
.cl-agent-status {
    font-size: 0.75rem; padding: 0.15rem 0.6rem; border-radius: 999px;
    font-weight: 600; border: 1px solid transparent; white-space: nowrap;
}
.cl-status-completed { background: var(--cl-green-50); color: var(--cl-green-800); border-color: var(--cl-green-200); }
.cl-status-running { background: var(--cl-blue-50); color: var(--cl-blue-800); border-color: var(--cl-blue-100); }
.cl-status-failed { background: var(--cl-red-50); color: var(--cl-red-800); border-color: var(--cl-red-200); }

/* Template picker cards */
.cl-template-card {
    background: #ffffff;
    border: 1.5px solid var(--cl-line);
    border-radius: var(--cl-radius-lg);
    padding: 1.25rem;
    transition: border-color 0.15s ease, box-shadow 0.15s ease;
    text-align: center;
}
.cl-template-card:hover { border-color: var(--cl-blue-300); box-shadow: 0 4px 16px rgba(15, 23, 42, 0.06); }
.cl-template-card.selected { border-color: var(--cl-blue); background: var(--cl-blue-50); }
.cl-template-preview { width: 100%; aspect-ratio: 0.75; border-radius: var(--cl-radius-sm); margin-bottom: 1rem; overflow: hidden; }

/* Verification */
.cl-verify-passed, .cl-verify-failed, .cl-verify-warning {
    display: flex; gap: 0.75rem; align-items: flex-start;
    border: 1px solid; border-radius: 12px;
    padding: 0.9rem 1.1rem; margin-bottom: 0.75rem;
    font-family: var(--cl-font); color: var(--cl-body);
}
.cl-verify-passed { background: var(--cl-green-50); border-color: var(--cl-green-200); }
.cl-verify-passed .cl-icon { color: var(--cl-green-600); }
.cl-verify-failed { background: var(--cl-red-50); border-color: var(--cl-red-200); }
.cl-verify-failed .cl-icon { color: var(--cl-red-600); }
.cl-verify-warning { background: var(--cl-amber-50); border-color: var(--cl-amber-200); }
.cl-verify-warning .cl-icon { color: var(--cl-amber-500); }
.cl-verify-title { font-weight: 700; color: var(--cl-ink); }
.cl-verify-summary { font-size: 0.9rem; margin-top: 0.15rem; }
.cl-flag {
    display: flex; gap: 0.6rem; align-items: flex-start;
    margin: 0.4rem 0; padding: 0.6rem 0.8rem;
    background: var(--cl-band); border: 1px solid var(--cl-line); border-radius: var(--cl-radius-sm);
    font-size: 0.875rem; color: var(--cl-body); font-family: var(--cl-font);
}
.cl-flag .cl-icon { color: var(--cl-amber-500); margin-top: 0.1rem; }
.cl-flag-error .cl-icon { color: var(--cl-red-600); }
.cl-flag-suggestion { color: var(--cl-subtle); }

/* Loading, empty */
.cl-loading { display: flex; align-items: center; gap: 0.6rem; padding: 1rem; color: var(--cl-blue); font-weight: 600; }
.cl-empty {
    text-align: center; padding: 2.75rem 1.5rem;
    border: 1px dashed var(--cl-line-strong); border-radius: var(--cl-radius-lg);
    background: var(--cl-band); font-family: var(--cl-font);
}
.cl-empty-icon {
    width: 2.75rem; height: 2.75rem; margin: 0 auto 0.85rem;
    display: flex; align-items: center; justify-content: center;
    border-radius: 12px; background: #ffffff; border: 1px solid var(--cl-line); color: var(--cl-subtle);
}
.cl-empty-title { font-size: 1.05rem; font-weight: 700; color: var(--cl-ink); margin-bottom: 0.3rem; }
.cl-empty-desc { font-size: 0.925rem; color: var(--cl-muted); max-width: 48ch; margin: 0 auto; line-height: 1.55; }

.cl-divider { border: none; border-top: 1px solid var(--cl-line); margin: 1.5rem 0; }

/* Building blocks for page markup. Pages use these classes (and the
   --cl-* tokens) instead of inline colours. */
.cl-card-title { font-size: 1rem; font-weight: 700; color: var(--cl-ink); margin: 0 0 0.35rem; line-height: 1.4; }
.cl-card-body, .cl-text { color: var(--cl-body); font-size: 0.95rem; line-height: 1.65; }
.cl-muted { color: var(--cl-subtle); }
.cl-small { font-size: 0.85rem; }
.cl-row { display: flex; justify-content: space-between; align-items: flex-start; gap: 0.75rem; }
.cl-stack > * + * { margin-top: 0.5rem; }
.cl-stat {
    background: #ffffff; border: 1px solid var(--cl-line); border-radius: 12px;
    padding: 0.8rem 1rem; margin-bottom: 0.5rem; font-family: var(--cl-font);
}
.cl-stat-value { font-weight: 800; font-size: 1.5rem; color: var(--cl-ink); line-height: 1.15; letter-spacing: -0.02em; font-variant-numeric: tabular-nums; }
.cl-stat-label { font-size: 0.85rem; color: var(--cl-muted); font-weight: 500; margin-top: 0.15rem; }
.cl-tag {
    display: inline-block; margin: 0.15rem 0.3rem 0.15rem 0; padding: 0.1rem 0.55rem;
    background: var(--cl-soft); border-radius: 999px; font-size: 0.75rem; color: var(--cl-muted);
}
.cl-note {
    margin-top: 0.6rem; padding: 0.65rem 0.85rem;
    background: var(--cl-band); border: 1px solid var(--cl-line); border-radius: var(--cl-radius-sm);
    font-size: 0.875rem; color: var(--cl-body); line-height: 1.55;
}
.cl-note strong { color: var(--cl-ink); }
.cl-q-text { font-weight: 600; color: var(--cl-ink); font-size: 0.975rem; line-height: 1.5; margin: 0.5rem 0 0; }
.cl-tags { margin-top: 0.6rem; }

/* Requested by the page pass. */
.cl-auth-brand {
    display: flex; align-items: center; gap: 0.65rem; min-height: 2.75rem;
    font-family: var(--cl-font); font-weight: 800; font-size: 1.25rem;
    letter-spacing: -0.02em; line-height: 1.2; color: var(--cl-ink);
}
.cl-wrap { overflow-wrap: anywhere; min-width: 0; }
.cl-measure { max-width: 72ch; }
/* st.html's wrapper indents ul/ol; the CareerLens lists draw their own markers. */
[data-testid="stHtml"] ul.cl-list, [data-testid="stHtml"] ol.cl-list,
.stHtml ul.cl-list, .stHtml ol.cl-list { padding-left: 0; }
/* A blue pill on a blue-tinted card needs a white ground to read as a pill. */
.cl-card-accent .cl-pill:not(.cl-pill-green):not(.cl-pill-amber):not(.cl-pill-red):not(.cl-pill-gray) {
    background: var(--cl-bg); border-color: var(--cl-blue-300);
}
/* Headings inside chat replies stay below section-title size. */
.stApp [data-testid="stChatMessageContent"] h1,
.stApp [data-testid="stChatMessageContent"] h2,
.stApp [data-testid="stChatMessageContent"] h3 {
    font-size: 1.125rem; line-height: 1.35; letter-spacing: -0.01em;
    color: var(--cl-ink); margin: 1rem 0 0.4rem; padding: 0;
}
.stApp [data-testid="stChatMessageContent"] h4,
.stApp [data-testid="stChatMessageContent"] h5,
.stApp [data-testid="stChatMessageContent"] h6 {
    font-size: 1rem; line-height: 1.4; letter-spacing: 0;
    color: var(--cl-ink); margin: 0.85rem 0 0.3rem; padding: 0;
}
.stApp [data-testid="stChatMessageContent"] [data-testid="stMarkdownContainer"] > :first-child { margin-top: 0; }

/* rich_text(): escaped model text with its light Markdown kept. */
.cl-md { color: var(--cl-body); font-size: 0.95rem; line-height: 1.65; font-family: var(--cl-font); }
.cl-md p { margin: 0 0 0.6rem; }
.cl-md > :last-child { margin-bottom: 0; }
.cl-md strong { color: var(--cl-ink); font-weight: 650; }
.cl-md .cl-md-h { color: var(--cl-ink); font-weight: 700; margin: 0.9rem 0 0.35rem; }
.cl-md .cl-md-h:first-child { margin-top: 0; }
.cl-md ul, .cl-md ol { margin: 0.25rem 0 0.6rem; padding-left: 1.25rem; }
.cl-md li { margin: 0.15rem 0; }
.cl-md code { font-size: 0.875em; background: var(--cl-soft); border-radius: 4px; padding: 0.05rem 0.3rem; }
/* Streamlit sets p, ul, ol to 1rem inside st.html; rich_text blocks keep their container's size. */
.cl-md p, .cl-md ul, .cl-md ol, .cl-md li { font-size: inherit; }
/* rich_text inside smaller or tinted text keeps that text's size and colour. */
.cl-note .cl-md, .cl-verify-summary .cl-md,
.cl-agent-action .cl-md, .cl-agent-details .cl-md { font-size: inherit; color: inherit; line-height: 1.5; }
.cl-note .cl-md { line-height: inherit; }
.cl-agent-action .cl-md p, .cl-agent-details .cl-md p,
.cl-verify-summary .cl-md p { margin: 0 0 0.25rem; }
.cl-agent-action .cl-md :is(ul, ol), .cl-agent-details .cl-md :is(ul, ol) { margin: 0.15rem 0 0.25rem; }
/* A model-written list inside a check_list row keeps its own markers. */
.cl-list .cl-md li { display: list-item; gap: 0; }
.cl-list .cl-md ul { list-style: disc; }
.cl-list .cl-md ol { list-style: decimal; }
/* Long unbroken values (emails, URLs) wrap inside check_list rows. */
.cl-list li > span { min-width: 0; overflow-wrap: anywhere; }
/* Chat replies keep a readable line length. */
.stApp [data-testid="stChatMessageContent"] { max-width: 75ch; }
/* card_grid(): equal-height card rows that reflow by the width they get
   (sidebar open or not), not by the window. */
.cl-grid-wrap { container-type: inline-size; margin-bottom: 1rem; }
.cl-grid {
    display: grid; gap: 1rem; align-items: stretch;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    font-family: var(--cl-font);
}
.cl-grid-2 { grid-template-columns: repeat(2, minmax(0, 1fr)); }
.cl-grid-4 { grid-template-columns: repeat(4, minmax(0, 1fr)); }
.cl-grid-5 { grid-template-columns: repeat(5, minmax(0, 1fr)); }
.cl-grid > * { margin: 0; min-width: 0; box-sizing: border-box; }
.cl-grid > .cl-stack { display: flex; flex-direction: column; }
/* The title block takes the slack, so the figures below it line up across a row. */
.cl-grid > .cl-stack > :first-child { margin-bottom: auto; }
@container (max-width: 820px) {
    .cl-grid-5 { grid-template-columns: repeat(3, minmax(0, 1fr)); }
}
@container (max-width: 560px) {
    .cl-grid, .cl-grid-4, .cl-grid-5 { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 0.75rem; }
}
@container (max-width: 480px) {
    .cl-grid-2 { grid-template-columns: minmax(0, 1fr); }
}
.cl-score-desc .cl-md { color: inherit; font-size: inherit; line-height: inherit; }
.cl-q-num { color: var(--cl-subtle); font-size: 0.8rem; font-variant-numeric: tabular-nums; }
.cl-num {
    width: 1.6rem; height: 1.6rem; border-radius: 50%; flex: none;
    display: inline-flex; align-items: center; justify-content: center;
    background: var(--cl-blue-50); color: var(--cl-blue-800); border: 1px solid var(--cl-blue-100);
    font-size: 0.8rem; font-weight: 700; font-variant-numeric: tabular-nums;
}
.cl-list { list-style: none; margin: 0.5rem 0; padding: 0; display: grid; gap: 0.45rem; font-family: var(--cl-font); }
.cl-list li { display: flex; gap: 0.55rem; align-items: flex-start; color: var(--cl-body); font-size: 0.95rem; line-height: 1.5; }
.cl-list .cl-icon { color: var(--cl-blue); margin-top: 0.15rem; }
.cl-list-x .cl-icon { color: var(--cl-subtle); }
.cl-kv { width: 100%; border-collapse: collapse; font-size: 0.925rem; font-family: var(--cl-font); }
.cl-kv td { padding: 0.5rem 0; border-bottom: 1px solid var(--cl-soft); color: var(--cl-body); vertical-align: top; }
.cl-kv td:first-child { color: var(--cl-subtle); width: 40%; padding-right: 1rem; }
.cl-kv td:not(:first-child):not(:last-child) { padding-right: 0.75rem; }
.cl-kv tr:last-child td { border-bottom: 0; }

/* Notices: a tinted panel with an icon, title and one or two lines. */
.cl-notice {
    display: flex; gap: 0.75rem; align-items: flex-start;
    border: 1px solid var(--cl-blue-100); background: var(--cl-blue-50);
    border-radius: 12px; padding: 0.9rem 1.1rem; margin-bottom: 1rem;
    font-family: var(--cl-font); color: var(--cl-body); font-size: 0.95rem; line-height: 1.55;
}
.cl-notice .cl-icon { color: var(--cl-blue); margin-top: 0.1rem; }
.cl-notice-title { font-weight: 700; color: var(--cl-ink); }
.cl-notice-success { background: var(--cl-green-50); border-color: var(--cl-green-200); }
.cl-notice-success .cl-icon { color: var(--cl-green-600); }
.cl-notice-warning { background: var(--cl-amber-50); border-color: var(--cl-amber-200); }
.cl-notice-warning .cl-icon { color: var(--cl-amber-500); }
.cl-notice-danger { background: var(--cl-red-50); border-color: var(--cl-red-200); }
.cl-notice-danger .cl-icon { color: var(--cl-red-600); }

/* Roadmap timeline */
.cl-timeline { position: relative; padding-left: 2rem; }
.cl-timeline::before {
    content: ""; position: absolute; left: 10px; top: 0.25rem; bottom: 0.25rem;
    width: 2px; background: var(--cl-blue-100);
}
.cl-timeline-item { position: relative; margin-bottom: 1.5rem; }
.cl-timeline-dot {
    position: absolute; left: -1.6rem; top: 0.3rem;
    width: 12px; height: 12px; border-radius: 50%;
    background: var(--cl-blue); border: 2px solid #ffffff; box-shadow: 0 0 0 2px var(--cl-blue-100);
}

/* Interview questions */
.cl-question-card {
    background: #ffffff;
    border: 1px solid var(--cl-line);
    border-radius: 12px;
    padding: 1.1rem 1.25rem;
    margin-bottom: 0.6rem;
    transition: border-color 0.15s ease;
    font-family: var(--cl-font);
}
.cl-question-card:hover { border-color: var(--cl-blue-300); }
.cl-question-category {
    display: inline-block; padding: 0.15rem 0.6rem; border-radius: 999px;
    font-size: 0.75rem; font-weight: 600; margin-bottom: 0.5rem; border: 1px solid transparent;
}
.cl-cat-hr { background: var(--cl-blue-50); color: var(--cl-blue-800); border-color: var(--cl-blue-100); }
.cl-cat-technical { background: #f5f3ff; color: #5b21b6; border-color: #ddd6fe; }
.cl-cat-behavioral { background: var(--cl-green-50); color: var(--cl-green-800); border-color: var(--cl-green-200); }
.cl-cat-project { background: #ecfeff; color: #155e75; border-color: #a5f3fc; }
.cl-cat-scenario { background: var(--cl-amber-50); color: var(--cl-amber-800); border-color: var(--cl-amber-200); }
.cl-cat-weak-area { background: var(--cl-red-50); color: var(--cl-red-800); border-color: var(--cl-red-200); }
.cl-cat-general { background: var(--cl-band); color: var(--cl-muted); border-color: var(--cl-line); }

@media (prefers-reduced-motion: reduce) {
    .stApp *, .stApp *::before, .stApp *::after { animation: none !important; transition: none !important; }
}
""" + _ICON_CSS + "</style>\n"


# Public landing page (app.py). The sidebar is hidden there and the page
# carries its own nav, so the Streamlit header is hidden too.
LANDING_CSS = """
<style>
[data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"],
[data-testid="stExpandSidebarButton"], header[data-testid="stHeader"] { display: none !important; }
.stMain .block-container, [data-testid="stMainBlockContainer"] {
    max-width: 1200px;
    padding: 1.25rem 2rem 3rem;
}
@media (max-width: 640px) {
    .stMain .block-container, [data-testid="stMainBlockContainer"] { padding: 0.75rem 1rem 2.5rem; }
}

.lp, .lp * { box-sizing: border-box; }
.lp { font-family: var(--cl-font); color: var(--cl-ink); }
.lp :where(p) { margin: 0; }
.lp a { color: inherit; text-decoration: none; }

/* Nav */
.lp-brand { display: flex; align-items: center; gap: 0.65rem; min-height: 2.75rem; }
.lp-brand-name { font-weight: 800; font-size: 1.375rem; letter-spacing: -0.02em; }
.lp-links { display: flex; justify-content: flex-end; align-items: center; gap: 2rem; min-height: 2.75rem; }
.lp-links a { font-size: 1.0625rem; font-weight: 500; color: var(--cl-muted); transition: color 0.15s ease; }
.lp-links a:hover { color: var(--cl-ink); }
.st-key-lp_nav { padding-bottom: 0.75rem; }
.st-key-lp_plan_status p { margin: 0; }
@media (max-width: 760px) { .lp-links { display: none; } }
@media (max-width: 640px) {
    .st-key-lp_nav [data-testid="stHorizontalBlock"] { flex-wrap: nowrap !important; gap: 0.5rem !important; }
    .st-key-lp_nav [data-testid="stColumn"] { width: auto !important; min-width: 0 !important; flex: 0 0 auto !important; }
    .st-key-lp_nav [data-testid="stColumn"]:first-child { flex: 1 1 auto !important; }
    .st-key-lp_nav [data-testid="stColumn"]:nth-child(2) { display: none; }
    .st-key-lp_nav button { min-height: 2.5rem; padding: 0.4rem 0.85rem; }
    .st-key-lp_steps, .st-key-lp_tools, .st-key-lp_roles, .st-key-lp_plans, .st-key-lp_agents, .st-key-lp_final { margin-top: 3.5rem; }
    .st-key-lp_hero { padding-top: 1.25rem; }
}
@media (max-width: 420px) { .lp-brand-name { display: none; } }

/* Hero */
.st-key-lp_hero { padding: 2.5rem 0 1rem; }
.lp-h1 {
    font-size: clamp(2.5rem, 1.4rem + 3.6vw, 4rem);
    line-height: 1.04; font-weight: 800; letter-spacing: -0.035em;
    margin: 0; text-wrap: balance;
}
.lp-lede { margin-top: 1.25rem; font-size: 1.25rem; line-height: 1.55; color: var(--cl-muted); max-width: 46ch; }
.st-key-lp_start {
    margin-top: 0.75rem;
    border: 2px dashed var(--cl-blue-300);
    border-radius: var(--cl-radius-lg);
    background: #f8fbff;
    padding: 1.1rem 1.25rem 0.9rem;
}
.lp-fine { font-size: 0.95rem; color: var(--cl-muted); display: flex; align-items: center; gap: 0.4rem; }
.lp-fine .cl-icon { color: var(--cl-green-600); }

/* Product shot */
.lp-shot-fig { margin: 0; animation: lp-settle 0.45s var(--cl-ease-out) both; }
@keyframes lp-settle { from { opacity: 0; transform: translateY(12px); } to { opacity: 1; transform: none; } }
.lp-shot {
    border: 1px solid var(--cl-line); border-radius: 16px; overflow: hidden;
    background: #ffffff; box-shadow: var(--cl-shadow-shot);
}
.lp-shot-bar { height: 2.25rem; background: var(--cl-soft); border-bottom: 1px solid var(--cl-line); display: flex; align-items: center; gap: 0.45rem; padding: 0 0.9rem; }
.lp-shot-bar i { width: 10px; height: 10px; border-radius: 50%; background: #cbd5e1; }
.lp-shot-url { margin-left: 0.75rem; font-size: 0.75rem; color: var(--cl-subtle); background: #ffffff; border: 1px solid var(--cl-line); border-radius: 6px; padding: 0.1rem 0.6rem; }
.lp-app { display: grid; grid-template-columns: 9.5rem 1fr; min-height: 25rem; }
.lp-side { background: var(--cl-navy); padding: 0.9rem 0.6rem; display: flex; flex-direction: column; gap: 0.2rem; }
.lp-side-brand { display: flex; align-items: center; gap: 0.45rem; color: #f8fafc; font-weight: 700; font-size: 0.8rem; padding: 0 0.35rem 0.7rem; margin-bottom: 0.35rem; border-bottom: 1px solid var(--cl-navy-2); }
.lp-side-brand .cl-mark { width: 20px; height: 20px; }
.lp-footer-brand .cl-mark { width: 28px; height: 28px; }
.lp-side span { color: #94a3b8; font-size: 0.75rem; padding: 0.3rem 0.45rem; border-radius: 6px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.lp-side span.on { background: rgba(96, 165, 250, 0.16); color: #ffffff; font-weight: 600; }
.lp-pane { padding: 1.25rem 1.4rem; min-width: 0; }
.lp-pane-head { display: flex; align-items: baseline; justify-content: space-between; gap: 0.75rem; flex-wrap: wrap; }
.lp-pane-title { font-size: 1.25rem; font-weight: 800; letter-spacing: -0.02em; }
.lp-pane-role { font-size: 0.85rem; color: var(--cl-muted); border: 1px solid var(--cl-line); border-radius: 8px; padding: 0.15rem 0.55rem; }
.lp-fit { display: flex; gap: 1.1rem; align-items: center; margin-top: 1rem; padding: 0.9rem 1rem; border: 1px solid var(--cl-line); border-radius: 12px; }
.lp-fit-num { font-size: 2.75rem; font-weight: 800; letter-spacing: -0.04em; line-height: 1; font-variant-numeric: tabular-nums; }
.lp-fit-text { font-size: 0.9rem; color: var(--cl-muted); line-height: 1.45; }
.lp-fit-text b { display: block; color: var(--cl-green-800); font-weight: 700; margin-bottom: 0.1rem; }
.lp-sub { font-size: 0.8rem; font-weight: 600; color: var(--cl-subtle); margin: 1rem 0 0.45rem; }
.lp-pills { display: flex; flex-wrap: wrap; gap: 0.4rem; }
.lp-pills .cl-pill { font-size: 0.75rem; }
.lp-gaps { width: 100%; border-collapse: collapse; font-size: 0.85rem; }
.lp-shot-note { margin: 0.6rem 0 0; font-size: 0.75rem; color: var(--cl-subtle); }
.lp-gaps td { padding: 0.4rem 0; border-bottom: 1px solid var(--cl-soft); vertical-align: middle; }
.lp-gaps tr:last-child td { border-bottom: 0; }
.lp-gaps td.n { width: 3rem; text-align: right; color: var(--cl-muted); font-variant-numeric: tabular-nums; }
.lp-gaps td.b { width: 38%; padding-left: 0.75rem; }
.lp-bar { display: block; height: 6px; border-radius: 999px; background: var(--cl-soft); overflow: hidden; }
.lp-bar i { display: block; height: 100%; background: var(--cl-red-600); border-radius: 999px; opacity: 0.75; }
.lp-caption { margin-top: 0.75rem; text-align: right; font-size: 0.8rem; color: var(--cl-subtle); }
@media (max-width: 640px) {
    .lp-app { grid-template-columns: 1fr; min-height: 0; }
    .lp-side { display: none; }
}

/* Sections */
.lp-section-head { max-width: 44rem; margin-bottom: 2rem; }
.lp-h2 { font-size: clamp(1.75rem, 1.2rem + 1.6vw, 2.5rem); line-height: 1.12; font-weight: 800; letter-spacing: -0.03em; margin: 0; text-wrap: balance; }
.lp-section-sub { margin-top: 0.75rem; font-size: 1.125rem; line-height: 1.6; color: var(--cl-muted); }
.lp-anchor { scroll-margin-top: 1.5rem; }
.st-key-lp_steps, .st-key-lp_tools, .st-key-lp_roles, .st-key-lp_plans, .st-key-lp_agents { margin-top: 5rem; }

/* How it works */
.lp-band { background: var(--cl-band); border: 1px solid var(--cl-line); border-radius: 20px; padding: 2.5rem; }
.lp-steps { list-style: none; margin: 0; padding: 0; display: grid; grid-template-columns: repeat(4, 1fr); gap: 1.5rem; position: relative; }
.lp-steps::before { content: ""; position: absolute; top: 1.1rem; left: 1.125rem; right: calc(25% - 2.25rem); height: 2px; background: var(--cl-blue-100); }
.lp-step { position: relative; }
.lp-step-n {
    position: relative; z-index: 1;
    width: 2.25rem; height: 2.25rem; border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    background: #ffffff; border: 2px solid var(--cl-blue); color: var(--cl-blue);
    font-weight: 800; font-size: 0.95rem;
}
.lp-step h3 { font-size: 1.125rem; font-weight: 700; letter-spacing: -0.01em; margin: 1rem 0 0.35rem; color: var(--cl-ink); }
.lp-step p { font-size: 0.975rem; line-height: 1.55; color: var(--cl-muted); }
@media (max-width: 900px) {
    .lp-steps { grid-template-columns: 1fr 1fr; row-gap: 2rem; }
    .lp-steps::before { display: none; }
    .lp-band { padding: 1.75rem; }
}
@media (max-width: 520px) { .lp-steps { grid-template-columns: 1fr; } }

/* Tools */
.lp-tools { display: grid; grid-template-columns: 1fr 1fr; column-gap: 3rem; border-top: 1px solid var(--cl-line); }
.lp-tool { display: grid; grid-template-columns: 2.5rem 1fr auto; gap: 0 1rem; align-items: start; padding: 1.35rem 0; border-bottom: 1px solid var(--cl-line); }
.lp-tool-icon { width: 2.5rem; height: 2.5rem; border-radius: 10px; background: var(--cl-blue-50); color: var(--cl-blue); display: flex; align-items: center; justify-content: center; }
.lp-tool h3 { font-size: 1.0625rem; font-weight: 700; margin: 0.1rem 0 0.25rem; color: var(--cl-ink); letter-spacing: -0.01em; }
.lp-tool p { font-size: 0.95rem; line-height: 1.55; color: var(--cl-muted); }
.lp-tool-quota { display: block; margin-top: 0.35rem; font-size: 0.85rem; color: var(--cl-subtle); }
@media (max-width: 800px) { .lp-tools { grid-template-columns: 1fr; } }

/* Roles */
.lp-roles { display: grid; grid-template-columns: repeat(4, 1fr); gap: 1px; background: var(--cl-line); border: 1px solid var(--cl-line); border-radius: 14px; overflow: hidden; }
.lp-role { padding: 1.1rem 1.25rem; font-weight: 600; font-size: 1rem; display: flex; align-items: center; gap: 0.6rem; background: #ffffff; }
.lp-role .cl-icon { color: var(--cl-blue); }
@media (max-width: 900px) { .lp-roles { grid-template-columns: 1fr 1fr; } }

/* Plans */
.st-key-lp_plan_free, .st-key-lp_plan_pro { border-radius: 16px; padding: 1.75rem 1.75rem 1.5rem; height: 100%; }
.st-key-lp_plan_free { border: 1px solid var(--cl-line); background: #ffffff; }
.st-key-lp_plan_pro { border: 2px solid var(--cl-blue); background: #ffffff; box-shadow: 0 12px 32px rgba(37, 99, 235, 0.10); }
.lp-plan-name { font-size: 1.125rem; font-weight: 700; display: flex; align-items: center; gap: 0.6rem; }
.lp-price { margin-top: 0.75rem; font-size: 2.75rem; font-weight: 800; letter-spacing: -0.035em; line-height: 1; font-variant-numeric: tabular-nums; }
.lp-price small { font-size: 1rem; font-weight: 500; color: var(--cl-muted); letter-spacing: 0; margin-left: 0.35rem; }
.lp-plan-note { margin-top: 0.5rem; color: var(--cl-muted); font-size: 0.975rem; }
.lp-terms { display: flex; flex-wrap: wrap; gap: 0.5rem; margin-top: 1rem; }
.lp-term { border: 1px solid var(--cl-line); border-radius: 10px; padding: 0.4rem 0.75rem; font-size: 0.9rem; color: var(--cl-muted); }
.lp-term b { color: var(--cl-ink); font-weight: 700; font-variant-numeric: tabular-nums; }
.lp-list { list-style: none; margin: 1.25rem 0 1.25rem; padding: 1.25rem 0 0; border-top: 1px solid var(--cl-line); display: grid; gap: 0.6rem; }
.lp-list li { display: flex; gap: 0.6rem; align-items: flex-start; font-size: 0.975rem; color: var(--cl-body); line-height: 1.45; }
.lp-list .cl-icon { color: var(--cl-blue); margin-top: 0.1rem; }
.lp-pay-note { font-size: 0.875rem; color: var(--cl-subtle); margin-top: 0.75rem; }

/* Agents */
.lp-agents { display: grid; grid-template-columns: 1fr 1fr; column-gap: 2rem; border-top: 1px solid var(--cl-line); }
.lp-agent { display: flex; align-items: center; gap: 0.75rem; padding: 0.9rem 0; border-bottom: 1px solid var(--cl-line); font-weight: 600; font-size: 1rem; }
.lp-agent .cl-icon { color: var(--cl-blue); }
@media (max-width: 640px) { .lp-agents { grid-template-columns: 1fr; } }

/* Closing call to action */
.st-key-lp_final {
    margin-top: 5rem;
    background: var(--cl-navy);
    border-radius: 20px;
    padding: 3.5rem 2rem 3rem;
    text-align: center;
}
.stApp .lp-final-h { color: #ffffff; font-size: clamp(1.75rem, 1.2rem + 1.6vw, 2.5rem); font-weight: 800; letter-spacing: -0.03em; line-height: 1.12; margin: 0 auto; max-width: 22ch; text-wrap: balance; }
.lp-final-p { color: #cbd5e1; font-size: 1.125rem; line-height: 1.6; margin: 0.9rem auto 0; max-width: 50ch; }
.st-key-final_cta { align-self: center; margin-top: 0.75rem; }
.st-key-lp_final .stButton { width: auto; }
.st-key-lp_final .stButton > button { min-width: 18rem; }
.st-key-lp_final button[kind="primary"] { box-shadow: none; }

/* Footer */
.lp-footer { margin-top: 3.5rem; padding-top: 2rem; border-top: 1px solid var(--cl-line); display: grid; grid-template-columns: 1.6fr 1fr 1fr; gap: 2rem; }
.lp-footer-brand { display: flex; align-items: center; gap: 0.6rem; font-weight: 800; font-size: 1.125rem; }
.lp-footer-tag { color: var(--cl-muted); margin-top: 0.5rem; font-size: 0.95rem; }
.lp-footer h4 { font-size: 0.9rem; font-weight: 700; margin: 0 0 0.6rem; color: var(--cl-ink); letter-spacing: 0; }
.lp-footer ul { list-style: none; margin: 0; padding: 0; display: grid; gap: 0.4rem; }
.lp-footer li, .lp-footer li a { color: var(--cl-muted); font-size: 0.95rem; }
.lp-footer li a:hover { color: var(--cl-ink); }
.lp-disclaimer { margin-top: 2rem; padding-top: 1.25rem; border-top: 1px solid var(--cl-line); font-size: 0.85rem; color: var(--cl-subtle); line-height: 1.55; max-width: 90ch; }
@media (max-width: 640px) { .lp-footer { grid-template-columns: 1fr 1fr; } .lp-footer > div:first-child { grid-column: 1 / -1; } }
</style>
"""


# ============================================================
# HELPERS
# ============================================================

def inject_css(page: str = "app"):
    """Inject the design system. page: "app" (default), "landing" or "auth"."""
    import streamlit as st

    css = GLOBAL_CSS
    if page == "landing":
        css += LANDING_CSS
    elif page == "auth":
        css += AUTH_CSS
    st.html(css)


# Sign-in page. The page draws its own two-column layout, so the sidebar
# and header are hidden.
AUTH_CSS = """
<style>
[data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"],
[data-testid="stExpandSidebarButton"] { display: none !important; }
.stMain .block-container, [data-testid="stMainBlockContainer"] { max-width: 1100px; padding-top: 3rem; }
</style>
"""


# App navigation: (section label, [(page path, label, material icon)]).
APP_NAV = [
    ("", [
        ("pages/0_Dashboard.py", "Dashboard", ":material/space_dashboard:"),
    ]),
    ("Analyse", [
        ("pages/1_Resume_Analyzer.py", "Resume Analyzer", ":material/description:"),
        ("pages/2_JD_Match.py", "JD Match", ":material/target:"),
        ("pages/4_Skill_Intelligence.py", "Skill Intelligence", ":material/insights:"),
    ]),
    ("Build", [
        ("pages/1_Build_Resume.py", "Build Resume", ":material/edit_document:"),
        ("pages/3_AI_Resume_Studio.py", "AI Resume Studio", ":material/edit_note:"),
    ]),
    ("Prepare", [
        ("pages/5_Career_Roadmap.py", "Career Roadmap", ":material/map:"),
        ("pages/6_Interview_Coach.py", "Interview Coach", ":material/mic:"),
        ("pages/7_AI_Career_Assistant.py", "AI Career Assistant", ":material/chat:"),
    ]),
    ("Account", [
        ("pages/8_Agent_Activity.py", "Agent Activity", ":material/monitoring:"),
        ("pages/9_Plans.py", "Plans", ":material/workspace_premium:"),
        ("app.py", "Home", ":material/home:"),
        # The Admin page asks for its own password before showing anything.
        ("pages/11_Admin.py", "Admin", ":material/admin_panel_settings:"),
    ]),
]


def sidebar_branding():
    """Draw the CareerLens brand and the app navigation in the sidebar."""
    import streamlit as st

    st.sidebar.html(
        f"""
        <div class="cl-brand">
            {LOGO_MARK}
            <div>
                <div class="cl-brand-name">CareerLens AI</div>
                <div class="cl-brand-sub">Career intelligence</div>
            </div>
        </div>
        """
    )
    for section, links in APP_NAV:
        if section:
            st.sidebar.html(f'<div class="cl-nav-label">{section}</div>')
        for path, label, material in links:
            st.sidebar.page_link(path, label=label, icon=material)


def page_header(title: str, subtitle: str = ""):
    """Compact page header for tool pages: title and one line of context."""
    import streamlit as st

    sub = f'<p class="cl-page-sub">{subtitle}</p>' if subtitle else ""
    st.html(
        f'<div class="cl-page-head"><h1 class="cl-page-title">{title}</h1>{sub}</div>'
    )


def hero_banner(badge: str, title: str, title_highlight: str, subtitle: str):
    """Page header for tool pages. ``badge`` is accepted for compatibility and
    no longer drawn: the title carries the page on its own."""
    full_title = " ".join(part.strip() for part in (title, title_highlight) if part and part.strip())
    page_header(full_title, subtitle)


def section_header(kicker: str, title: str, subtitle: str = ""):
    """Section heading with an optional line of context. ``kicker`` is
    accepted for compatibility and no longer drawn."""
    import streamlit as st

    sub = f'<p class="cl-section-subtitle">{subtitle}</p>' if subtitle else ""
    st.html(
        f'<div class="cl-section-head"><h2 class="cl-section-title">{title}</h2>{sub}</div>'
    )


def pill(text: str, tone: str = "blue") -> str:
    """Return a small status pill. tone: blue, green, amber, red or gray."""
    tone_class = {
        "green": "cl-pill-green",
        "amber": "cl-pill-amber",
        "red": "cl-pill-red",
        "gray": "cl-pill-gray",
    }.get(tone, "")
    return f'<span class="cl-pill {tone_class}">{_escape(str(text))}</span>'


def notice(title: str, body: str = "", tone: str = "info"):
    """Render a tinted notice with an icon. tone: info, success, warning or danger.
    ``title`` and ``body`` are trusted page copy and may contain inline HTML."""
    import streamlit as st

    tone_class, icon_name = {
        "success": ("cl-notice-success", "check-circle"),
        "warning": ("cl-notice-warning", "alert"),
        "danger": ("cl-notice-danger", "x-circle"),
    }.get(tone, ("", "info"))
    body_html = f"<div>{body}</div>" if body else ""
    st.html(
        f'<div class="cl-notice {tone_class}">{icon(icon_name, 20)}'
        f'<div><div class="cl-notice-title">{title}</div>{body_html}</div></div>'
    )


def rich_text(text) -> str:
    """Return model or user prose as safe HTML (wrapped in .cl-md).

    The text is escaped first, then its light Markdown is kept: blank-line
    paragraphs, line breaks, '#' heading lines, **bold**, *italic*, `code`,
    and '-', '*', '•' or '1.' list lines. Use it wherever such text used to
    go through st.write / st.markdown / st.info and now sits inside st.html."""
    import re

    body = _escape(str(text if text is not None else "")).replace("\r\n", "\n").strip()
    if not body:
        return ""

    def inline(t: str) -> str:
        t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
        t = re.sub(r"__(.+?)__", r"<strong>\1</strong>", t)
        t = re.sub(r"(?<![\w*])\*(?![\s*])(.+?)(?<![\s*])\*(?![\w*])", r"<em>\1</em>", t)
        t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
        return t

    bullet = re.compile(r"^\s*(?:[-*\u2022]|\d+[.)])\s+")
    heading = re.compile(r"^\s*#{1,6}\s+")
    out = []
    for block in re.split(r"\n\s*\n", body):
        lines = [ln.rstrip() for ln in block.split("\n") if ln.strip()]
        if not lines:
            continue
        para = []

        def flush():
            if para:
                out.append("<p>" + "<br>".join(inline(x) for x in para) + "</p>")
                para.clear()

        i = 0
        while i < len(lines):
            ln = lines[i]
            if heading.match(ln):
                flush()
                out.append(f'<p class="cl-md-h">{inline(heading.sub("", ln))}</p>')
                i += 1
            elif bullet.match(ln):
                flush()
                ordered = bool(re.match(r"^\s*\d+[.)]", ln))
                items = []
                while i < len(lines) and bullet.match(lines[i]):
                    items.append(f"<li>{inline(bullet.sub('', lines[i]))}</li>")
                    i += 1
                tag = "ol" if ordered else "ul"
                out.append(f"<{tag}>{''.join(items)}</{tag}>")
            else:
                para.append(ln)
                i += 1
        flush()
    return '<div class="cl-md">' + "".join(out) + "</div>"


def check_list(items: list, icon_name: str = "check") -> str:
    """Return a list with a leading icon per item (HTML string). Items are escaped."""
    rows = "".join(
        f"<li>{icon(icon_name, 18)}<span>{_escape(str(item))}</span></li>" for item in items
    )
    extra = " cl-list-x" if icon_name in ("x", "lock") else ""
    return f'<ul class="cl-list{extra}">{rows}</ul>'


# Chart colours for Plotly figures (Plotly needs literal values, so pages use
# these names instead of their own hex codes). Status colours carry meaning:
# green = strength / on track, amber = partial, red = gap / missing.
CHART = {
    "ink": "#0f172a",
    "muted": "#64748b",
    "line": "#e2e8f0",
    "blue": "#2563eb",
    "blue_soft": "#93c5fd",
    "green": "#16a34a",
    "amber": "#d97706",
    "red": "#dc2626",
    "gray": "#94a3b8",
    "font": "Figtree, system-ui, sans-serif",
}
CHART_SEQUENCE = ["#2563eb", "#93c5fd", "#1e40af", "#64748b", "#cbd5e1"]


def style_chart(fig, height=None):
    """Apply the CareerLens chart look to a Plotly figure and return it:
    transparent ground, Figtree, slate axes, hairline grid, blue series."""
    layout = dict(
        font=dict(family=CHART["font"], color=CHART["ink"], size=13),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        colorway=CHART_SEQUENCE,
        margin=dict(l=8, r=8, t=32, b=8),
        hoverlabel=dict(bgcolor="#ffffff", bordercolor=CHART["line"],
                        font=dict(family=CHART["font"], color=CHART["ink"])),
        legend=dict(font=dict(color=CHART["muted"])),
        title_font=dict(size=15, color=CHART["ink"]),
    )
    if height:
        layout["height"] = height
    fig.update_layout(**layout)
    axis = dict(gridcolor=CHART["line"], zerolinecolor=CHART["line"], linecolor=CHART["line"],
                tickfont=dict(color=CHART["muted"]), title_font=dict(color=CHART["muted"]))
    fig.update_xaxes(**axis)
    fig.update_yaxes(**axis)
    return fig


def card_grid(cards: list, cols: int = None) -> str:
    """Return card HTML strings (.cl-card or .cl-stat blocks) laid out as one
    equal-height grid with no orphan row: 5 cards sit 5 across, 4 or 8 sit
    4 across, 2 sit 2 across, anything else 3 across; medium widths drop to 3
    and phones to 2. ``cols`` (2, 3, 4 or 5) fixes the column count; 2 drops
    to one column on phones, which keeps a ranked list in order.
    Use it for display-only card rows instead of st.columns."""
    n = cols or len(cards)
    cols = {5: "cl-grid-5", 4: "cl-grid-4", 8: "cl-grid-4", 2: "cl-grid-2"}.get(n, "")
    return (
        f'<div class="cl-grid-wrap"><div class="cl-grid {cols}">'
        + "".join(cards)
        + "</div></div>"
    )


def skill_chips(skills: list, variant: str = "default"):
    """Render skill chips. variant: default, green, orange, red or gray."""
    import streamlit as st

    css_class = {
        "default": "cl-chip",
        "green": "cl-chip cl-chip-green",
        "orange": "cl-chip cl-chip-orange",
        "red": "cl-chip cl-chip-red",
        "gray": "cl-chip cl-chip-gray",
    }.get(variant, "cl-chip")

    chips_html = "".join(
        f'<span class="{css_class}">{_escape(str(skill))}</span>'
        for skill in skills
    )
    st.html(f'<div class="cl-chip-container">{chips_html}</div>')


def score_display(score: float, tier: str, description: str,
                  caption: str = "Market fit", decimals: int = 0):
    """Render a 0-100 score: the number, its tier pill and a meter.
    ``caption`` names the score (e.g. "JD match"); ``decimals`` sets precision."""
    import streamlit as st

    try:
        value = max(0.0, min(100.0, float(score)))
    except (TypeError, ValueError):
        value = 0.0
    tone = "green" if value >= 70 else "amber" if value >= 50 else "red"

    st.html(
        f"""
        <div class="cl-score">
            <div class="cl-score-figure">
                <span class="cl-score-value">{value:.{decimals}f}%</span>
                <span class="cl-score-caption">{_escape(caption)}</span>
            </div>
            <div class="cl-score-body">
                {pill(tier, tone)}
                <div class="cl-score-desc cl-wrap">{rich_text(description)}</div>
                <div class="cl-meter cl-meter-{tone}" role="meter" aria-valuemin="0"
                     aria-valuemax="100" aria-valuenow="{value:.0f}" aria-label="{_escape(caption)}">
                    <i style="width:{value:.0f}%"></i>
                </div>
            </div>
        </div>
        """
    )


def agent_activity_panel(executions: list):
    """Render the agent activity log."""
    import streamlit as st

    if not executions:
        empty_state(
            "",
            "No agent activity yet",
            "Upload a resume and run an analysis to see each agent's work here.",
        )
        return

    rows = []
    for ex in executions:
        status = str(ex.get("status", "")).lower()
        icon_class, icon_name = {
            "completed": ("cl-agent-icon-success", "check"),
            "failed": ("cl-agent-icon-fail", "x"),
        }.get(status, ("", "loader"))
        status_class = {
            "completed": "cl-status-completed",
            "running": "cl-status-running",
            "failed": "cl-status-failed",
        }.get(status, "cl-status-running")

        verify = ex.get("verification_status", "")
        verify_html = ""
        if verify:
            vc = "cl-status-completed" if verify == "PASSED" else "cl-status-failed"
            verify_html = f'<span class="cl-agent-status {vc}">Verified: {_escape(str(verify).title())}</span>'

        details = ex.get("details")
        details_html = (
            f'<div class="cl-agent-details">{rich_text(details)}</div>' if details else ""
        )
        rows.append(
            f"""
            <div class="cl-agent-step">
                <div class="cl-agent-icon {icon_class}">{icon(icon_name, 16, 2)}</div>
                <div class="cl-agent-info">
                    <div class="cl-agent-name">{_escape(str(ex.get('agent', 'Agent')))}</div>
                    <div class="cl-agent-action">{rich_text(ex.get('action', ''))}</div>
                    {details_html}
                </div>
                <div class="cl-agent-badges">
                    <span class="cl-agent-status {status_class}">{_escape(status.title() or 'Running')}</span>
                    {verify_html}
                </div>
            </div>
            """
        )
    st.html("".join(rows))


def empty_state(icon_name: str, title: str, description: str):
    """Render an empty state. ``icon_name`` picks an icon from the CareerLens
    set (for example "mic" or "file-text"); anything else falls back to inbox."""
    import streamlit as st

    drawn = icon_name if icon_name in _ICON_PATHS else "inbox"
    st.html(
        f"""
        <div class="cl-empty">
            <div class="cl-empty-icon">{icon(drawn, 22)}</div>
            <div class="cl-empty-title">{title}</div>
            <div class="cl-empty-desc">{description}</div>
        </div>
        """
    )


def verification_status(verification):
    """Render the verification result and any flags it raised."""
    import streamlit as st

    if verification is None:
        return
    status = verification.status if hasattr(verification, "status") else verification.get("status", "PASSED")
    summary = verification.summary if hasattr(verification, "summary") else verification.get("summary", "")
    flags = verification.flags if hasattr(verification, "flags") else verification.get("flags", [])

    css, icon_name, label = {
        "PASSED": ("cl-verify-passed", "check-circle", "Verification passed"),
        "FAILED": ("cl-verify-failed", "x-circle", "Verification failed"),
        "NEEDS_USER_CONFIRMATION": ("cl-verify-warning", "alert", "Needs your confirmation"),
    }.get(status, ("cl-verify-warning", "alert", f"Verification: {status}"))

    st.html(
        f"""
        <div class="{css}">
            {icon(icon_name, 20)}
            <div>
                <div class="cl-verify-title">{label}</div>
                <div class="cl-verify-summary">{rich_text(summary)}</div>
            </div>
        </div>
        """
    )

    if flags:
        flag_rows = []
        for flag in (flags if isinstance(flags[0], dict) else [f.model_dump() for f in flags]):
            is_warning = flag.get("severity") == "warning"
            flag_rows.append(
                f"""
                <div class="cl-flag {'' if is_warning else 'cl-flag-error'}">
                    {icon('alert' if is_warning else 'x-circle', 16)}
                    <div>
                        <strong>{_escape(str(flag.get('flag_type', '')).replace('_', ' ').title())}</strong>:
                        {_escape(str(flag.get('claim', '')))}
                        <div class="cl-flag-suggestion">{_escape(str(flag.get('suggestion', '')))}</div>
                    </div>
                </div>
                """
            )
        st.html("".join(flag_rows))
