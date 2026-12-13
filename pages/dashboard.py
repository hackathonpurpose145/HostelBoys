"""Executive dashboard page."""

import streamlit as st
import plotly.express as px
from config import DEMO_LABEL


def render(df):
    st.markdown(f'<div class="demo-banner"><b>{DEMO_LABEL}</b>: executive planning view</div>', unsafe_allow_html=True)
    st.title("Executive Dashboard")

    critical = int((df["priority_tier"] == "Critical").sum())
    candidates = int(df["is_candidate"].fillna(False).sum())
    avg_priority = float(df["priority_score"].mean())
    avg_heat = float(df["heat_exposure"].mean())

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Critical demo grids", critical)
    c2.metric("Candidate areas", candidates)
    c3.metric("Average priority", f"{avg_priority:.2f}")
    c4.metric("Synthetic heat index", f"{avg_heat:.2f}")

    left, right = st.columns(2)
    with left:
        fig = px.histogram(df, x="priority_score", nbins=8, color="priority_tier",
                           title="Demo priority distribution", color_discrete_sequence=["#247a56", "#d4aa32", "#f4a261", "#e76f51"])
        st.plotly_chart(fig, use_container_width=True)
    with right:
        fig = px.scatter(df, x="heat_exposure", y="vulnerability", size="population_exposure",
                         color="priority_score", hover_name="demo_name",
                         title="Synthetic heat and vulnerability", color_continuous_scale="RdYlGn_r")
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Planning grid snapshot")
    st.dataframe(df[["grid_id", "demo_name", "grid_size_m", "priority_score", "priority_tier",
                     "vulnerability", "heat_exposure", "is_candidate"]].sort_values("priority_score", ascending=False),
                 use_container_width=True, hide_index=True)
