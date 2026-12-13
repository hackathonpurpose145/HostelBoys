"""Folium AI heat map page."""

import streamlit as st
from config import DEMO_LABEL, CENTER_LAT, CENTER_LON
from modules.map_generator import build_folium_map


def render(df):
    st.markdown(f'<div class="demo-banner"><b>{DEMO_LABEL}</b>: synthetic spatial planning view</div>', unsafe_allow_html=True)
    st.title("AI Heat Map")

    show_candidates = st.toggle("Show candidate markers", value=True)
    map_df = df.copy()
    if not show_candidates:
        map_df["is_candidate"] = False

    try:
        map_object = build_folium_map(map_df, center=(CENTER_LAT, CENTER_LON), zoom=12)
        try:
            from streamlit_folium import st_folium
            st_folium(map_object, width=None, height=560, returned_objects=[])
        except Exception:
            import streamlit.components.v1 as components
            components.html(map_object.get_root().render(), height=560, scrolling=True)
    except Exception as exc:
        st.error(f"Map renderer unavailable: {exc}")
