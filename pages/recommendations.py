"""Explainable recommendations page."""

import streamlit as st
from config import DEMO_LABEL
from modules.impact_analyzer import rank_recommendations


def render(df):
    st.markdown(f'<div class="demo-banner"><b>{DEMO_LABEL}</b>: recommendations are synthetic planning suggestions</div>', unsafe_allow_html=True)
    st.title("Recommendations")

    tier = st.selectbox("Priority tier", ["All", "Critical", "High", "Medium", "Low"])
    selected_df = df if tier == "All" else df[df["priority_tier"] == tier]

    for item in rank_recommendations(selected_df, limit=8):
        with st.container(border=True):
            left, right = st.columns([3, 1])
            left.markdown(f"**{item['demo_name']}**")
            left.write(f"{item.get('recommended_intervention', 'Green infrastructure')} - priority {item['priority_score']:.2f}")
            right.metric("Synthetic cost", f"{float(item.get('cost', 0)):.0f}")

            contributions = item.get("priority_contributions", {})
            if contributions:
                labels = "  |  ".join(f"{key.replace('_', ' ')}: {value:.3f}" for key, value in contributions.items())
                st.caption(labels)
