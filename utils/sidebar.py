import streamlit as st
from utils.loader import get_configured_league

def render_sidebar_info():
    """
    Display active league branding in the sidebar.
    """
    league_config = get_configured_league()
    metadata = league_config.get("metadata", {})
    with st.sidebar:
        st.markdown(f"## {league_config.get('emoji', '⚽')} {metadata.get('display_name', league_config['league_name'])}")
        st.success(f"🏆 **League:** {league_config['league_name']}")
        st.divider()