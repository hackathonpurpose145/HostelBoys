import pandas as pd
import streamlit as st

from config import DEMO_LABEL
from modules.candidate_generator import generate_candidates
from models.optimizer import optimize
from modules.impact_analyzer import summarize_impact

from modules.page_utils import active_data_context, display_name

df = st.session_state.demo_df
mode, label = active_data_context(df, st.session_state)

st.markdown(
    f'<div class="gs-page-title"><div><h1>Budget Optimizer</h1><p>Allocate a limited tree budget across the highest-value candidates.</p></div></div>'
    f'<div class="gs-banner"><strong>{label}</strong><span>Optimization is explainable and requires field validation.</span></div>',
    unsafe_allow_html=True,
)
with st.form("optimizer_form"):
    controls = st.columns([1, 1, 1, 1])
    budget_choice = controls[0].segmented_control("Budget", ["NPR 100k", "NPR 500k", "NPR 1m", "Custom"], default="NPR 500k")
    preset = {"NPR 100k": 100000, "NPR 500k": 500000, "NPR 1m": 1000000, "Custom": 250000}[budget_choice]
    budget = controls[1].number_input("Custom budget (NPR)", min_value=25000, max_value=10000000, value=preset, step=25000)
    max_sites = controls[2].slider("Maximum sites", 1, 10, 5)
    strategy = controls[3].selectbox("Planting strategy", ["Highest priority", "Balanced equity", "Maximum canopy"])
    submitted = st.form_submit_button("Generate optimal planting plan", width="stretch", icon=":material/account_tree:")

if not submitted:
    budget_choice

candidates = generate_candidates(df)
if strategy == "Balanced equity":
    candidates = sorted(candidates, key=lambda item: 0.55 * item["priority_score"] + 0.45 * item["vulnerability"], reverse=True)

scaled_candidates = []
for item in candidates:
    scaled = dict(item)
    scaled["cost"] = float(item["cost"]) * 1000 if mode == "DEMO" else float(item["cost"])
    scaled["priority_score"] = float(item["priority_score"])
    scaled_candidates.append(scaled)

selected, remaining, method = optimize(scaled_candidates, budget, max_sites)
summary = summarize_impact(selected)

kpis = st.columns(4)
kpis[0].metric("Selected sites", summary["sites"])
kpis[1].metric("Estimated cost", f"NPR {summary['cost']:,.0f}")
kpis[2].metric("Remaining funds", f"NPR {remaining:,.0f}")
kpis[3].metric("Optimization method", method)

if selected:
    table = pd.DataFrame(selected)
    if "population_total" in table:
        table["Potential people reached"] = table["population_total"].fillna(0).round().astype(int)
    else:
        table["Potential people reached"] = table["population_exposure"].fillna(0).round().mul(1250).astype(int)
    table["Vulnerability impact"] = table["vulnerability"].round(2)
    table["Recommended trees"] = (table["estimated_benefit"] * 20).round().astype(int)
    table["Estimated cost"] = table["cost"].apply(lambda value: f"NPR {value:,.0f}")
    table["display_name"] = table.apply(display_name, axis=1)

    left, right = st.columns([2, 1], gap="medium")
    with left:
        with st.container(border=True):
            st.markdown("**Optimized planting allocation**")
            st.dataframe(
                table[["display_name", "grid_id", "priority_score", "Recommended trees", "Potential people reached", "Vulnerability impact", "Estimated cost"]].sort_values("priority_score", ascending=False),
                hide_index=True,
                height=320,
                alt="Optimized synthetic planting allocations by grid area",
            )
    with right:
        with st.container(border=True):
            st.markdown("**Plan distribution**")
            chart_df = table[["display_name", "priority_score"]].sort_values("priority_score", ascending=False)
            st.echarts_chart(
                {
                    "tooltip": {"trigger": "axis"},
                    "dataset": {"source": chart_df},
                    "xAxis": {"type": "value", "min": 0, "max": 1},
                    "yAxis": {"type": "category", "axisLabel": {"show": False}},
                    "series": [{"type": "bar", "encode": {"x": "priority_score", "y": "display_name"}}],
                },
                alt="Priority scores for selected synthetic planting sites",
                height=320,
            )
else:
    st.info("No candidate fits the current synthetic budget. Lower the budget threshold or verify additional sites.", icon=":material/info:")
