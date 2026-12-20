import streamlit as st
from utils.loader import get_configured_league
from utils.components import render_announcements

st.set_page_config(
    page_title="Football Analytics Dashboard",
    page_icon="⚽",
    layout="wide",
)

# ── Landing page content ────────────────────────────────────────────────
st.title("⚽ Football Data Analytics Dashboard")
st.markdown(
    "### Welcome to the Indian Super League Analytics Platform!"
)
st.info("Use the sidebar to navigate between pages. All data is for the Indian Super League (ISL).")
render_announcements(get_configured_league())

