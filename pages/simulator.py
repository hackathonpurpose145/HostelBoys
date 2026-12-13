"""Cooling scenario simulator with cautious language."""

import streamlit as st
from models.cooling_model import cooling_scenario
from config import DEMO_LABEL


def render(df):
    st.markdown(f'<div class="demo-banner"><b>{DEMO_LABEL}</b>: scenario bands are not forecasts or claims of actual temperature reduction</div>', unsafe_allow_html=True)
    st.title("Cooling Scenario Simulator")

    names = ["Auto-select highest synthetic priority"] + df["demo_name"].tolist()
    choice = st.selectbox("Demo grid", names)
    if choice.startswith("Auto"):
        row = df.sort_values("priority_score", ascending=False).iloc[0].to_dict()
    else:
        row = df[df["demo_name"] == choice].iloc[0].to_dict()

    c1, c2, c3 = st.columns(3)
    canopy = c1.slider("Canopy coverage change (%)", 0, 50, 20)
    shade = c2.slider("Additional shade coverage (%)", 0, 50, 15)
    evap = c3.slider("Evaporative surface share (%)", 0, 30, 10)

    result = cooling_scenario(canopy, shade, evap, row["heat_exposure"])

    k1, k2, k3 = st.columns(3)
    k1.metric("Low analytical band", f"{result['low_C_band']:.2f} C-band")
    k2.metric("Central analytical band", f"{result['central_C_band']:.2f} C-band")
    k3.metric("High analytical band", f"{result['high_C_band']:.2f} C-band")
    st.info("These values are scenario bands for comparing intervention mixes. They do not predict actual temperature reduction and require local measurement and validation.")
