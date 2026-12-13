"""Budget-constrained green intervention optimizer page."""

import streamlit as st
import pandas as pd
from config import DEMO_LABEL
from modules.candidate_generator import generate_candidates
from models.optimizer import optimize
from modules.impact_analyzer import summarize_impact


def render(df):
    st.markdown(f'<div class="demo-banner"><b>{DEMO_LABEL}</b>: synthetic budget and candidate values</div>', unsafe_allow_html=True)
    st.title("Green Optimizer")

    budget = st.slider("Synthetic budget", 100, 700, 400, 10)
    max_sites = st.slider("Maximum demo sites", 1, 10, 5)
    candidates = generate_candidates(df)
    selected, remaining, method = optimize(candidates, budget, max_sites)
    summary = summarize_impact(selected)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Selected sites", summary["sites"])
    c2.metric("Synthetic cost", f"{summary['cost']:.1f}")
    c3.metric("Remaining", f"{remaining:.1f}")
    c4.metric("Method", method)

    if selected:
        table = pd.DataFrame(selected)[["demo_name", "grid_id", "priority_score", "cost", "recommended_intervention"]]
        st.dataframe(table.sort_values("priority_score", ascending=False), use_container_width=True, hide_index=True)
    else:
        st.info("No candidate fits the current synthetic budget.")
