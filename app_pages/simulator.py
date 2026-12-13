import pandas as pd
import streamlit as st

from config import DEMO_LABEL
from models.cooling_model import cooling_scenario

from modules.page_utils import active_data_context, display_name, population_total, tree_cover_pct

df = st.session_state.demo_df
mode, label = active_data_context(df, st.session_state)

df["display_name"] = df.apply(display_name, axis=1)
st.markdown(
    f'<div class="gs-page-title"><div><h1>Cooling Impact Simulator</h1><p>Compare illustrative shade and canopy scenarios for a selected area.</p></div></div>'
    f'<div class="gs-banner"><strong>{label}</strong><span>Outputs are comparative analytical bands, not temperature predictions.</span></div>',
    unsafe_allow_html=True,
)

names = ["Auto-select highest priority"] + df["display_name"].tolist()
choice = st.selectbox("Target area", names)
row = df.sort_values("priority_score", ascending=False).iloc[0].to_dict() if choice.startswith("Auto") else df[df["display_name"] == choice].iloc[0].to_dict()

left, right = st.columns([1, 2], gap="medium")
with left:
    with st.container(border=True):
        st.markdown("**Scenario inputs**")
        tree_quantity = st.number_input("Number of trees", min_value=0, max_value=500, value=25, step=5)
        tree_category = st.segmented_control("Tree category", ["Small", "Medium", "Large"], default="Small")
        maturity = st.segmented_control("Maturity", ["New", "5 years", "10 years", "Mature"], default="5 years")
        canopy_radius = st.slider("Canopy radius", 2.0, 12.0, 6.0, 0.5)
        shade_gain = st.slider("Shade coverage gain", 0, 50, 15)
        budget_used = tree_quantity * {"Small": 2800, "Medium": 4200, "Large": 6500}[tree_category]

        radius_factor = canopy_radius / 6.0
        maturity_factor = {"New": 0.35, "5 years": 0.58, "10 years": 0.82, "Mature": 1.0}[maturity]
        canopy_gain = min(100.0, tree_quantity * 3.2 * radius_factor * maturity_factor / 25)
        result = cooling_scenario(canopy_gain, shade_gain, 10, row["heat_exposure"])

with right:
    kpis = st.columns(2)
    kpis[0].metric("Additional canopy area", f"{tree_quantity * 3.14159 * canopy_radius**2 / 10000:.2f} ha", "scenario estimate")
    kpis[1].metric("Budget used", f"NPR {budget_used:,.0f}", "illustrative unit cost")

    kpis2 = st.columns(2)
    shade_coverage = min(100, 100 * shade_gain / 50)
    people_reached = int(tree_quantity * 45 * maturity_factor)
    vulnerable_reached = int(people_reached * row["vulnerability"])
    kpis2[0].metric("Estimated shade coverage", f"{shade_coverage:.0f}%", "projected scenario")
    kpis2[1].metric("Potential vulnerable residents", f"{vulnerable_reached:,}", "potential overlap")

    with st.container(border=True):
        st.markdown("**Before and after comparison**")
        chart_df = pd.DataFrame({
            "Scenario": ["Before", "After"],
            "Shade coverage": [0.0, shade_coverage],
            "Canopy coverage": [tree_cover_pct(row), min(100.0, tree_cover_pct(row) + canopy_gain)],
            "Potential people reached": [0.0, people_reached],
        })
        wide = st.columns(1)[0]
        wide.echarts_chart(
            {
                "tooltip": {"trigger": "axis"},
                "legend": {"bottom": 0},
                "dataset": {"source": chart_df},
                "xAxis": {"type": "category"},
                "yAxis": {"type": "value"},
                "series": [{"type": "bar", "encode": {"x": "Scenario", "y": "Shade coverage"}}, {"type": "bar", "encode": {"x": "Scenario", "y": "Canopy coverage"}}],
            },
            alt="Before and after projected shade and canopy coverage",
            height=260,
        )

    st.warning(
        f"Illustrative analytical band: {result['low_C_band']:.2f} to {result['high_C_band']:.2f} units. "
        "This is not a measured or guaranteed temperature reduction and does not account for local microclimate calibration."
    )
