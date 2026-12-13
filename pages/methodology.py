"""Methodology and limitations page."""

import streamlit as st
from config import DEMO_LABEL, PRIORITY_WEIGHTS


def render(df):
    st.markdown(f'<div class="demo-banner"><b>{DEMO_LABEL}</b>: all values and place labels are illustrative</div>', unsafe_allow_html=True)
    st.title("Methodology")

    st.header("Priority model")
    st.write("The weighted priority score combines five normalized synthetic factors:")
    for factor, weight in PRIORITY_WEIGHTS.items():
        st.progress(weight, text=f"{factor.replace('_', ' ').title()} - {weight:.0%}")

    st.header("Vulnerability model")
    st.write("Vulnerability combines synthetic heat exposure, population exposure, green deficit, and built density.")

    st.header("Cooling simulator")
    st.warning("Scenario bands are comparative analytical values. They are not measured temperatures or validated claims of real-world temperature reduction.")

    st.header("Data and limitations")
    st.markdown("- Data are generated for demonstration and planning workflow testing.\n"
                "- Demo names are fictional labels and do not identify real neighborhoods or verified statistics.\n"
                "- Grid layers use 250 m and 500 m synthetic footprints around the Kathmandu Valley.\n"
                "- The optimizer uses priority score, cost, and an optional site limit.\n"
                "- PuLP is preferred when available; the app otherwise uses greedy optimization.")
