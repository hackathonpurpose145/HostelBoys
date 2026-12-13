"""GreenShield AI Streamlit entry point."""

import streamlit as st

from config import DEMO_LABEL
from modules.data_loader import load_demo_data
from modules.validation import validate_dataframe
from models.vulnerability_model import enrich_vulnerability
from models.priority_model import enrich_priority

st.set_page_config(page_title="GreenShield AI", page_icon="GS", layout="wide")

with open("assets/styles.css", "r", encoding="utf-8") as handle:
    st.markdown(f"<style>{handle.read()}</style>", unsafe_allow_html=True)

if "demo_df" not in st.session_state:
    df = load_demo_data()
    df = enrich_vulnerability(df.to_dict("records"))
    df = enrich_priority(df)
    import pandas as pd
    st.session_state.demo_df = pd.DataFrame(df)

st.sidebar.markdown("### GS")
st.sidebar.title("GreenShield AI")
st.sidebar.caption(DEMO_LABEL)
page = st.sidebar.radio(
    "Navigate",
    ["Executive Dashboard", "AI Heat Map", "Recommendations", "Cooling Simulator", "Green Optimizer", "Methodology"],
)

issues = validate_dataframe(st.session_state.demo_df)
if issues:
    st.warning("Demo data validation: " + "; ".join(issues))

try:
    if page == "Executive Dashboard":
        from pages.dashboard import render
    elif page == "AI Heat Map":
        from pages.ai_map import render
    elif page == "Recommendations":
        from pages.recommendations import render
    elif page == "Cooling Simulator":
        from pages.simulator import render
    elif page == "Green Optimizer":
        from pages.optimizer import render
    else:
        from pages.methodology import render
    render(st.session_state.demo_df)
except Exception as exc:
    st.error(f"The page could not render: {exc}")
