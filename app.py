import streamlit as st
from utils.loader import render_league_selector

st.set_page_config(
    page_title="Football Data Analytics Dashboard",
    page_icon="⚽",
    layout="wide",
)

league_config = render_league_selector(location="sidebar")

# ── Landing page content ────────────────────────────────────────────────
st.title("⚽ Football Data Analytics Dashboard")
st.markdown(
    "### Welcome to Football Analytics Platform!"
)
selected_league = league_config["league_name"]
st.info(
    f"You are currently viewing the app with League: {selected_league} selected.\n\n"
    "Please change to your desired League on the left sidebar."
)

