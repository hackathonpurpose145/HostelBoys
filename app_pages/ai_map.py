import os

import streamlit as st

from config import DEMO_LABEL
from modules.map_generator import build_folium_map

from modules.page_utils import active_data_context, display_name, population_total, tree_cover_pct, feasible_trees

df = st.session_state.demo_df
mode, label = active_data_context(df, st.session_state)

st.markdown(
    f'<div class="gs-page-title"><div><h1>AI Priority Map</h1><p>Spatial analysis of heat exposure and equitable planting potential.</p></div></div>'
    f'<div class="gs-banner"><strong>{label}</strong><span>Candidate markers are provisional and require field verification.</span></div>',
    unsafe_allow_html=True,
)
controls = st.container(horizontal=True, gap="small")
show_heat = controls.toggle("Heat", value=True)
show_population = controls.toggle("Population", value=True)
show_vulnerability = controls.toggle("Vulnerability", value=True)
show_trees = controls.toggle("Tree coverage", value=True)
show_priority = controls.toggle("AI priority", value=True)
show_candidates = controls.toggle("Candidates", value=True)

try:
    basemap_api_key = st.secrets["BASEMAP_API_KEY"]
except Exception:
    basemap_api_key = os.getenv("BASEMAP_API_KEY")

basemap = st.segmented_control("Base map", ["Light", "Satellite", "Dark"], default="Light", key="ai_map_basemap")

map_df = df.copy()
if not show_candidates:
    map_df["is_candidate"] = False

left, right = st.columns([2.35, 1], gap="medium")
with left:
    with st.container(border=True):
        try:
            from streamlit_folium import st_folium
            map_object = build_folium_map(
                map_df,
                center=(27.7172, 85.3240),
                zoom=12,
                layers={
                    "heat": show_heat,
                    "population": show_population,
                    "vulnerability": show_vulnerability,
                    "trees": show_trees,
                    "priority": show_priority,
                },
                basemap=basemap,
                basemap_api_key=basemap_api_key,
            )
            map_click = st_folium(map_object, height=620, returned_objects=["last_object_clicked"], key="priority_map")
        except Exception as exc:
            st.error(f"Interactive map unavailable: {exc}")

with right:
    selected = df.sort_values("priority_score", ascending=False).iloc[0]
    if "map_click" in locals() and map_click and map_click.get("last_object_clicked"):
        clicked = map_click["last_object_clicked"]
        matches = df[(df["lat"].sub(clicked["lat"]).abs() < 0.001) & (df["lon"].sub(clicked["lng"]).abs() < 0.001)]
        if not matches.empty:
            selected = matches.iloc[0]

    with st.container(border=True):
        st.markdown("**Selected area**")
        st.markdown(f"### {display_name(selected)}\n`{selected['grid_id']}`")
        st.markdown(f"<div class='area-score'>{selected['priority_score']:.2f}</div>", unsafe_allow_html=True)
        st.caption(f"{selected['priority_tier']} priority")
        st.markdown(
            f"<div class='score-row'><span>Heat intensity</span><strong>{selected['heat_exposure']:.2f}</strong></div>"
            f"<div class='score-row'><span>Vulnerability</span><strong>{selected['vulnerability']:.2f}</strong></div>"
            f"<div class='score-row'><span>Population density</span><strong>{selected['population_exposure']:.2f}</strong></div>"
            f"<div class='score-row'><span>Existing greenery</span><strong>{tree_cover_pct(selected):.1f}% canopy</strong></div>"
            f"<div class='score-row'><span>Feasibility</span><strong>{float(selected.get('planting_feasibility', selected.get('estimated_benefit', 0))):.2f}</strong></div>"
            f"<div class='score-row'><span>Recommended trees</span><strong>{feasible_trees(selected)}</strong></div>"
            f"<div class='score-row'><span>Potential beneficiaries</span><strong>{population_total(selected):,.0f}</strong></div>",
            unsafe_allow_html=True,
        )

        contributions = selected.get("priority_contributions", {})
        ranked = sorted(contributions.items(), key=lambda item: item[1], reverse=True)
        strongest = ranked[0][0].replace("_", " ") if ranked else "heat exposure"
        weakest = ranked[-1][0].replace("_", " ") if ranked else "data availability"
        st.markdown("**Why is this area prioritized?**")
        st.write(
            f"This synthetic area ranks {selected['priority_tier'].lower()} because {strongest} is its strongest computed factor. "
            f"It combines heat exposure of {selected['heat_exposure']:.2f}, vulnerability of {selected['vulnerability']:.2f}, "
            f"and {tree_cover_pct(selected):.1f}% existing canopy. The weakest factor is {weakest}."
        )
        st.caption("Map recommendation is not a confirmed planting permission or verified planting site.")
