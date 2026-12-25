
from pathlib import Path
import sys

import streamlit as st
from starlette.routing import Mount

ROOT_DIR = Path(__file__).resolve().parent.parent

if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from app.main import app as fastapi_app

streamlit_app = st.App(
    Path(__file__).with_name("streamlit_frontend.py"),
    routes=[
        Mount("/backend", app=fastapi_app),
    ],
)
