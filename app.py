"""GreenShield AI Streamlit entry point."""

import pandas as pd
import streamlit as st

from config import DEMO_LABEL
from models.priority_model import enrich_priority
from models.vulnerability_model import enrich_vulnerability
from modules.data_loader import load_demo_data, load_planning_data

st.set_page_config(
    page_title="GreenShield AI - Urban Heat Equity Intelligence",
    page_icon="assets/greenshield-logo.svg",
    layout="wide",
)

with open("assets/styles.css", "r", encoding="utf-8") as handle:
    st.markdown(f"<style>{handle.read()}</style>", unsafe_allow_html=True)

if "data_mode" not in st.session_state:
    st.session_state.data_mode = "DEMO"

if "planning_gdf" not in st.session_state:
    planning_gdf = load_planning_data(mode=st.session_state.data_mode)
    if planning_gdf.empty:
        planning_gdf.attrs["data_mode"] = "PARTIAL"
        planning_gdf.attrs["data_label"] = "PARTIAL DATA - NO VERIFIED GRID LOADED"
    else:
        enriched = enrich_vulnerability(planning_gdf.to_dict("records"))
        enriched = enrich_priority(enriched)
        if hasattr(planning_gdf, "geometry"):
            values = pd.DataFrame(enriched)
            if "grid_id" in planning_gdf and "grid_id" in values:
                planning_gdf = planning_gdf.merge(
                    values[["grid_id", "children_share_estimate", "elderly_share_estimate", "vulnerability", "priority_score", "priority_tier", "priority_contributions"]].drop_duplicates("grid_id"),
                    on="grid_id",
                    how="left",
                    suffixes=("", "_model"),
                )
                planning_gdf.attrs["data_mode"] = planning_gdf.attrs.get("data_mode", st.session_state.data_mode)
                planning_gdf.attrs["data_label"] = planning_gdf.attrs.get("data_label", ("DEMO DATA - SYNTHETIC KATHMANDU VALLEY" if st.session_state.data_mode == "DEMO" else "PARTIAL DATA - INCOMPLETE SOURCE COVERAGE"))
    st.session_state.planning_gdf = planning_gdf
    st.session_state.demo_df = planning_gdf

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

planning_gdf = st.session_state.planning_gdf
active_label = planning_gdf.attrs.get("data_label") if hasattr(planning_gdf, "attrs") else None
active_label = active_label or (DEMO_LABEL if st.session_state.data_mode == "DEMO" else "PARTIAL DATA - NO VERIFIED GRID LOADED")
active_mode = planning_gdf.attrs.get("data_mode", st.session_state.data_mode) if hasattr(planning_gdf, "attrs") else st.session_state.data_mode

with st.sidebar:
    st.caption(active_label)
    status_color = "#B8DC69" if active_mode == "REAL" else "#F4A261" if active_mode == "PARTIAL" else "#E76F51"
    st.markdown(f'<div class="sidebar-status"><span style="background:{status_color}"></span> {active_mode} data available</div>', unsafe_allow_html=True)
    st.caption("Dataset metadata from local manifest")

with st.container(horizontal=True, vertical_alignment="center", gap="medium"):
    st.selectbox("City", ["Kathmandu Valley"], key="top_city", width=220)
    badge_color = "green" if active_mode == "REAL" else "orange" if active_mode == "PARTIAL" else "red"
    st.badge(f"{active_mode} data available", icon=":material/cloud_done:", color=badge_color)
    st.caption("Dataset update: local manifest")
    st.button("", icon=":material/notifications:", help="Notifications", key="top_notifications")
    st.button("", icon=":material/settings:", help="Open settings", key="top_settings")

selected_page.run()
