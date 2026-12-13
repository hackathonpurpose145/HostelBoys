"""GreenShield AI Streamlit entry point."""

import pandas as pd
import streamlit as st

from config import DEMO_LABEL
from models.priority_model import enrich_priority
from models.vulnerability_model import enrich_vulnerability
from modules.data_loader import load_demo_data

st.set_page_config(
    page_title="GreenShield AI - Urban Heat Equity Intelligence",
    page_icon="assets/greenshield-logo.svg",
    layout="wide",
)

with open("assets/styles.css", "r", encoding="utf-8") as handle:
    st.markdown(f"<style>{handle.read()}</style>", unsafe_allow_html=True)

if "demo_df" not in st.session_state:
    df = load_demo_data()
    df = enrich_vulnerability(df.to_dict("records"))
    df = enrich_priority(df)
    st.session_state.demo_df = pd.DataFrame(df)

st.logo("assets/greenshield-logo.svg", size="large", link=None)

pages = {
    "Overview": [
        st.Page("app_pages/dashboard.py", title="Dashboard", icon=":material/dashboard:", help="Executive view of heat, vulnerability, canopy, and priority areas."),
        st.Page("app_pages/ai_map.py", title="AI Priority Map", icon=":material/map:", help="Explore synthetic priority grids and planting candidates on an interactive map."),
        st.Page("app_pages/vulnerability.py", title="Vulnerability Analysis", icon=":material/groups:", help="Review population exposure and synthetic vulnerability patterns."),
    ],
    "Planning": [
        st.Page("app_pages/recommendations.py", title="Planting Recommendations", icon=":material/nature:", help="Rank candidate locations and review explainable intervention priorities."),
        st.Page("app_pages/simulator.py", title="Cooling Simulator", icon=":material/air:", help="Compare illustrative canopy and shade scenarios without guaranteed temperature claims."),
        st.Page("app_pages/optimizer.py", title="Budget Optimizer", icon=":material/account_balance_wallet:", help="Generate a synthetic budget-constrained planting allocation."),
    ],
    "Information": [
        st.Page("app_pages/methodology.py", title="Data Sources", icon=":material/database:", help="Review data sources, model methodology, assumptions, and limitations."),
        st.Page("app_pages/settings.py", title="Settings", icon=":material/settings:", help="Configure the demo planning view and display preferences."),
    ],
}

selected_page = st.navigation(pages, position="sidebar")

with st.sidebar:
    st.caption(DEMO_LABEL)
    st.markdown('<div class="sidebar-status"><span></span> Demo data available</div>', unsafe_allow_html=True)
    st.caption("Dataset update: 13 Dec 2026")

with st.container(horizontal=True, vertical_alignment="center", gap="medium"):
    st.selectbox("City", ["Kathmandu Valley"], key="top_city", width=220)
    st.badge("Demo data available", icon=":material/cloud_done:", color="green")
    st.caption("Dataset update: 13 Dec 2026")
    st.button("", icon=":material/notifications:", help="Notifications", key="top_notifications")
    st.button("", icon=":material/settings:", help="Open settings", key="top_settings")

selected_page.run()
