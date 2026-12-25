
from pathlib import Path
import streamlit as st
import streamlit.components.v1 as components
import re

st.set_page_config(
    page_title="AI Interviewer",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Correct static directory
APP_DIR = Path(__file__).resolve().parent
STATIC_DIR = APP_DIR / "static"

PAGES = {
    "Landing": "landing.html",
    "Interview App": "index.html",
    "Auth": "auth.html",
}

# Remove Streamlit's default content spacing
st.markdown(
    """
    <style>
        .block-container {
            padding-top: 0;
            padding-bottom: 0;
            max-width: 100%;
        }
        iframe {
            width: 100%;
            border: none;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

choice = st.sidebar.radio(
    "AI Interviewer",
    list(PAGES.keys()),
)

html_path = STATIC_DIR / PAGES[choice]


def load_html(path: Path) -> str:
    if not path.exists():
        raise FileNotFoundError(f"Missing HTML file: {path}")

    html = path.read_text(encoding="utf-8")

    # Load local CSS directly into the HTML.
    def replace_css(match):
        css_url = match.group(1).split("?")[0]

        if css_url.startswith("/static/"):
            css_file = STATIC_DIR / css_url.removeprefix("/static/")

            if css_file.exists():
                css = css_file.read_text(encoding="utf-8")
                return f"<style>\n{css}\n</style>"

        return match.group(0)

    html = re.sub(
        r'<link[^>]+href=["\']([^"\']+\.css(?:\?[^"\']*)?)["\'][^>]*>',
        replace_css,
        html,
        flags=re.IGNORECASE,
    )

    # Rewrite static asset references.
    html = html.replace(
        'src="/static/',
        'src="https://ai-interviewer-evbc9bfx8vu2podyuju83x.streamlit.app/backend/static/',
    )

    html = html.replace(
        'href="/static/',
        'href="https://ai-interviewer-evbc9bfx8vu2podyuju83x.streamlit.app/backend/static/',
    )

    return html


try:
    page_html = load_html(html_path)

    components.html(
        page_html,
        height=1100,
        scrolling=True,
    )

except Exception as error:
    st.error("Unable to load the selected page.")
    st.exception(error)
