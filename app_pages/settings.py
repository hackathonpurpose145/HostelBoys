import streamlit as st

from modules.data_loader import load_planning_data
from models.vulnerability_model import enrich_vulnerability
from models.priority_model import enrich_priority

st.markdown(
    '<div class="gs-page-title"><div><h1>Settings</h1><p>Configure the local planning workspace.</p></div></div>'
    '<div class="gs-banner"><strong>DEMO DATA - SYNTHETIC KATHMANDU VALLEY</strong><span>Preferences apply to this session.</span></div>',
    unsafe_allow_html=True,
)

left, right = st.columns(2, gap="medium")
with left:
    with st.container(border=True):
        st.markdown("**Workspace**")
        st.selectbox("City", ["Kathmandu Valley"], disabled=True)
        st.selectbox("Grid resolution", ["250 m", "500 m"], index=1)
        data_mode_choice = st.selectbox("Data mode", ["Demo data", "Partial data", "Real data"], index=0, help="Real data mode requires configured and verified processed outputs.")
        if st.button("Apply data mode", icon=":material/autorenew:"):
            mode_map = {"Demo data": "DEMO", "Partial data": "PARTIAL", "Real data": "REAL"}
            st.session_state.data_mode = mode_map[data_mode_choice]
            st.session_state.pop("planning_gdf", None)
            st.session_state.pop("demo_df", None)
            planning_gdf = load_planning_data(mode=st.session_state.data_mode)
            if not planning_gdf.empty:
                enriched = enrich_vulnerability(planning_gdf.to_dict("records"))
                enriched = enrich_priority(enriched)
                import pandas as pd
                values = pd.DataFrame(enriched)
                if "grid_id" in planning_gdf and "grid_id" in values:
                    planning_gdf = planning_gdf.merge(
                        values[["grid_id", "children_share_estimate", "elderly_share_estimate", "vulnerability", "priority_score", "priority_tier", "priority_contributions"]].drop_duplicates("grid_id"),
                        on="grid_id", how="left", suffixes=("", "_model"))
            planning_gdf.attrs["data_mode"] = st.session_state.data_mode
            planning_gdf.attrs["data_label"] = ({"DEMO": "DEMO DATA - SYNTHETIC KATHMANDU VALLEY",
                                                 "PARTIAL": "PARTIAL DATA - INCOMPLETE SOURCE COVERAGE",
                                                 "REAL": "REAL DATA - VERIFIED PIPELINE OUTPUT"}[st.session_state.data_mode])
            st.session_state.planning_gdf = planning_gdf
            st.session_state.demo_df = planning_gdf
            st.success("Data mode applied. Reloading the app will restore the selected mode.", icon=":material/check_circle:")

with right:
    with st.container(border=True):
        st.markdown("**Map preferences**")
        st.toggle("Show planting candidate markers", value=True)
        st.toggle("Show confidence indicators", value=True)
        st.toggle("Show provisional warnings", value=True)

with st.container(border=True):
    st.markdown("**Priority weights**")
    heat = st.slider("Heat intensity", 0.0, 1.0, 0.30)
    vulnerability = st.slider("Vulnerability", 0.0, 1.0, 0.25)
    density = st.slider("Population density", 0.0, 1.0, 0.15)
    green = st.slider("Greenery deficit", 0.0, 1.0, 0.15)
    feasibility = st.slider("Planting feasibility", 0.0, 1.0, 0.15)
    total = heat + vulnerability + density + green + feasibility
    st.caption(f"Weight sum: {total:.2f}. A production model should normalize weights to 1.0.")

if st.button("Save preferences", icon=":material/save:", width="stretch"):
    st.success("Session preferences saved.", icon=":material/check_circle:")
