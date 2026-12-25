
from pathlib import Path
import re

import streamlit as st
import streamlit.components.v1 as components


# --------------------------------------------------
# STREAMLIT CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="AI Interviewer",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)


# --------------------------------------------------
# FIND STATIC FOLDER AUTOMATICALLY
# --------------------------------------------------

APP_DIR = Path(__file__).resolve().parent
PROJECT_DIR = APP_DIR.parent

possible_static_dirs = [
    APP_DIR / "static",
    PROJECT_DIR / "static",
]

STATIC_DIR = next(
    (folder for folder in possible_static_dirs if folder.exists()),
    None,
)


# --------------------------------------------------
# AVAILABLE PAGES
# --------------------------------------------------

PAGES = {
    "Landing": "landing.html",
    "Interview App": "index.html",
    "Auth": "auth.html",
}


# --------------------------------------------------
# STREAMLIT STYLING
# --------------------------------------------------

st.markdown(
    """
    <style>
        header[data-testid="stHeader"] {
            display: none !important;
        }

        .block-container {
            padding-top: 0 !important;
            padding-bottom: 0 !important;
            max-width: 100% !important;
        }

        iframe {
            width: 100%;
            border: none;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


# --------------------------------------------------
# LOAD HTML PAGE
# --------------------------------------------------

def load_html(filename):

    if STATIC_DIR is None:
        raise FileNotFoundError(
            "Static folder not found. Expected either "
            "app/static or project-root/static."
        )

    html_path = STATIC_DIR / filename

    if not html_path.exists():
        raise FileNotFoundError(
            f"Missing HTML file: {html_path}"
        )

    html = html_path.read_text(encoding="utf-8")
    html = re.sub(
        r"</head\s*>",
        '<meta name="app-base-path" content="/backend">\n</head>',
        html,
        count=1,
        flags=re.IGNORECASE,
    )

    # Load CSS files directly into the HTML
    css_pattern = (
        r'<link[^>]+href=["\']'
        r'([^"\']+\.css(?:\?[^"\']*)?)'
        r'["\'][^>]*>'
    )

    def replace_css(match):
        css_url = match.group(1).split("?")[0]

        if css_url.startswith("/static/"):
            css_file = STATIC_DIR / css_url[len("/static/"):]

            if css_file.exists():
                css = css_file.read_text(encoding="utf-8")
                return f"<style>\n{css}\n</style>"

        return match.group(0)

    html = re.sub(
        css_pattern,
        replace_css,
        html,
        flags=re.IGNORECASE,
    )

    # Redirect static assets to the mounted FastAPI backend
    html = html.replace(
        'src="/static/',
        'src="/backend/static/',
    )

    html = html.replace(
        'href="/static/',
        'href="/backend/static/',
    )

    # Redirect existing application navigation to FastAPI routes
    for route in ["/login", "/signup", "/demo", "/dashboard"]:
        html = html.replace(
            f'href="{route}"',
            f'href="/backend{route}"',
        )

    return html


# --------------------------------------------------
# SIDEBAR NAVIGATION
# --------------------------------------------------

st.sidebar.title("AI Interviewer")

selected_page = st.sidebar.radio(
    "View",
    list(PAGES.keys()),
)


# --------------------------------------------------
# DISPLAY SELECTED PAGE
# --------------------------------------------------

try:

    selected_file = PAGES[selected_page]

    page_html = load_html(selected_file)

    components.html(
        page_html,
        height=1200 if selected_page == "Landing" else 1000,
        scrolling=True,
    )

except Exception as error:

    st.error("Unable to load the selected page.")

    st.exception(error)

