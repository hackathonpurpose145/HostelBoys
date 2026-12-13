import pandas as pd
import streamlit as st

from config import DEMO_LABEL
from modules.impact_analyzer import rank_recommendations

from modules.page_utils import active_data_context, display_name, population_total, tree_cover_pct, feasible_trees

df = st.session_state.demo_df
mode, label = active_data_context(df, st.session_state)

st.markdown(
    f'<div class="gs-page-title"><div><h1>Planting Recommendations</h1><p>Ranked, explainable intervention opportunities.</p></div></div>'
    f'<div class="gs-banner"><strong>{label}</strong><span>All cost and planting figures require local verification.</span></div>',
    unsafe_allow_html=True,
)
filters = st.columns([1, 2])
tier = filters[0].selectbox("Priority tier", ["All", "Critical", "High", "Medium", "Low"])
df["display_name"] = df.apply(display_name, axis=1)
area = filters[1].selectbox("Neighborhood or grid", ["All areas"] + sorted(df["display_name"].dropna().unique().tolist()))

selected_df = df if tier == "All" else df[df["priority_tier"] == tier]
if area != "All areas":
    selected_df = selected_df[selected_df["display_name"] == area]

items = rank_recommendations(selected_df, limit=8)
for rank, item in enumerate(items, start=1):
    with st.container(border=True):
        header = st.columns([0.55, 2.5, 1, 1])
        header[0].markdown(f"### {rank:02d}")
        header[1].markdown(f"**{display_name(item)}**\n`{item['grid_id']}`")
        header[2].metric("Priority", f"{item['priority_score']:.2f}", item["priority_tier"])
        header[3].metric("Estimated cost", f"NPR {float(item['cost'])*1000 if mode == 'DEMO' else float(item['cost']):,.0f}")

        details = st.columns(4)
        details[0].markdown(f"**{feasible_trees(item)}**\n<small>Recommended trees</small>", unsafe_allow_html=True)
        reached = population_total(item)
        details[1].markdown(f"**{reached:,}**\n<small>Potential people reached</small>", unsafe_allow_html=True)
        details[2].markdown(f"**{item['vulnerability']:.2f}**\n<small>Vulnerability impact</small>", unsafe_allow_html=True)
        details[3].markdown(f"**{tree_cover_pct(item):.1f}%**\n<small>Existing canopy</small>", unsafe_allow_html=True)

        strongest = max(item.get("priority_contributions", {}).items(), key=lambda value: value[1])[0]
        heat_value = float(item.get("lst_median_c", item.get("heat_exposure", 0)))
        deficit_value = float(item.get("green_deficit", 1.0 - tree_cover_pct(item) / 100.0))
        st.write(f"**Main justification:** {strongest.replace('_', ' ').title()}; heat exposure {heat_value:.2f} and canopy deficit {deficit_value:.2f}.")
        st.caption(f"Intervention: {item['recommended_intervention']}. Provisional feasibility; planting permission and available space must be verified in the field.")
