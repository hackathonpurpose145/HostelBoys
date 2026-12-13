import pandas as pd
import streamlit as st

from config import DEMO_LABEL
from modules.impact_analyzer import rank_recommendations

st.markdown(
    f'<div class="gs-page-title"><div><h1>Planting Recommendations</h1><p>Ranked, explainable synthetic intervention opportunities.</p></div></div>'
    f'<div class="gs-banner"><strong>{label}</strong><span>All cost and planting figures require local verification.</span></div>',
    unsafe_allow_html=True,
)

df = st.session_state.demo_df
mode = getattr(df, "attrs", {}).get("data_mode", st.session_state.get("data_mode", "DEMO"))
label = getattr(df, "attrs", {}).get("data_label", DEMO_LABEL)
filters = st.columns([1, 2])
tier = filters[0].selectbox("Priority tier", ["All", "Critical", "High", "Medium", "Low"])
area = filters[1].selectbox("Neighborhood or grid", ["All areas"] + sorted(df["demo_name"].unique().tolist()))

selected_df = df if tier == "All" else df[df["priority_tier"] == tier]
if area != "All areas":
    selected_df = selected_df[selected_df["demo_name"] == area]

items = rank_recommendations(selected_df, limit=8)
for rank, item in enumerate(items, start=1):
    with st.container(border=True):
        header = st.columns([0.55, 2.5, 1, 1])
        header[0].markdown(f"### {rank:02d}")
        header[1].markdown(f"**{item['demo_name']}**\n`{item['grid_id']}`")
        header[2].metric("Priority", f"{item['priority_score']:.2f}", item["priority_tier"])
        header[3].metric("Estimated cost", f"NPR {float(item['cost'])*1000 if mode == 'DEMO' else float(item['cost']):,.0f}")

        details = st.columns(4)
        details[0].markdown(f"**{max(1, round(item['estimated_benefit'] * 20))}**\n<small>Recommended trees</small>", unsafe_allow_html=True)
        reached = int(item.get("population_total", item.get("population_exposure", 0) * 1250))
        details[1].markdown(f"**{reached:,}**\n<small>Potential people reached</small>", unsafe_allow_html=True)
        details[2].markdown(f"**{item['vulnerability']:.2f}**\n<small>Vulnerability impact</small>", unsafe_allow_html=True)
        details[3].markdown(f"**{item['canopy_pct']:.0f}%**\n<small>Existing canopy</small>", unsafe_allow_html=True)

        strongest = max(item.get("priority_contributions", {}).items(), key=lambda value: value[1])[0]
        st.write(f"**Main justification:** {strongest.replace('_', ' ').title()}; heat exposure {item['heat_exposure']:.2f} and canopy deficit {item['green_deficit']:.2f}.")
        st.caption(f"Intervention: {item['recommended_intervention']}. Provisional feasibility; planting permission and available space must be verified in the field.")
