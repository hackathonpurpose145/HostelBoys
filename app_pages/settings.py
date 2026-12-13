import streamlit as st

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
        st.selectbox("Data mode", ["Demo data", "Partial data", "Real data"], index=0, help="Real data mode requires configured and verified sources.")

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
