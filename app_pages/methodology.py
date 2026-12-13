import streamlit as st

from config import DEMO_LABEL, PRIORITY_WEIGHTS

st.markdown(
    f'<div class="gs-page-title"><div><h1>Data Sources and Methodology</h1><p>Transparent inputs, limitations, and model assumptions.</p></div></div>'
    f'<div class="gs-banner"><strong>{DEMO_LABEL}</strong><span>Real-world integrations can replace this demo through the documented loader modules.</span></div>',
    unsafe_allow_html=True,
)

st.subheader("Data availability")
source_status = st.columns(4)
source_status[0].metric("Satellite heat", "Not configured", "demo surface index")
source_status[1].metric("Population", "Demo only", "synthetic exposure")
source_status[2].metric("Land cover", "Demo only", "synthetic canopy")
source_status[3].metric("Planting data", "Provisional", "field verification required")

left, right = st.columns(2, gap="medium")
with left:
    with st.container(border=True):
        st.markdown("**Priority model**")
        st.write("The score is a weighted, normalized, explainable index. Every input is bounded from 0 to 1.")
        for factor, weight in PRIORITY_WEIGHTS.items():
            st.progress(weight, text=f"{factor.replace('_', ' ').title()}: {weight:.0%}")

with right:
    with st.container(border=True):
        st.markdown("**Intended real data sources**")
        st.markdown("- Landsat 8/9 Collection 2 Level-2 surface temperature\n- WorldPop population estimates\n- ESA WorldCover land cover\n- OpenStreetMap and OSMnx geographic features\n- NASA POWER weather context")

st.subheader("Assumptions and limitations")
with st.expander("Satellite surface temperature", expanded=True):
    st.write("A real integration must preserve observation date and cloud quality, generate seasonal composites, and label the result as satellite surface temperature. It must not be presented as pedestrian air temperature.")
with st.expander("Population and vulnerability"):
    st.write("Municipal census totals must not be artificially assigned to individual grid cells. Synthetic exposure values are used only for demo planning workflows.")
with st.expander("Planting feasibility"):
    st.write("Mapped parks, roads, and open spaces do not prove planting permission or available soil. Candidate locations remain provisional until field verification.")
with st.expander("Cooling simulation"):
    st.warning("The simulator presents scenario bands and relative canopy or shade impact. It does not output validated temperature reductions.")
