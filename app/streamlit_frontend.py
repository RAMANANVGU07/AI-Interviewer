from pathlib import Path
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="AI Interviewer", layout="wide")

static_dir = Path(__file__).resolve().parent.parent / "static"
pages = {
    "Landing": static_dir / "landing.html",
    "Interview App": static_dir / "index.html",
    "Auth": static_dir / "auth.html",
}

choice = st.sidebar.radio("View", list(pages.keys()))
html_path = pages[choice]

if html_path.exists():
    html = html_path.read_text(encoding="utf-8")
    components.html(html, height=900, scrolling=True)
else:
    st.error(f"Missing template: {html_path}")

