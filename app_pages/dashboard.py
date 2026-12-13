import os

import pandas as pd
import streamlit as st

from config import DEMO_LABEL
from modules.map_generator import build_folium_map
from modules.page_utils import active_data_context, display_name

df = st.session_state.demo_df
mode, label = active_data_context(df, st.session_state)

st.markdown(
    f'<div class="gs-page-title"><div><h1>Urban Heat Equity Intelligence</h1><p>Find where trees can make the greatest difference.</p></div></div>'
    f'<div class="gs-banner"><span>●</span><strong>{label}</strong><span>Population and impact values are derived from the active dataset mode.</span></div>',
    unsafe_allow_html=True,
)

if "population_total" in df:
    population = int(pd.to_numeric(df["population_total"], errors="coerce").fillna(0).sum())
    vulnerable_reached = int((pd.to_numeric(df["population_total"], errors="coerce").fillna(0) * pd.to_numeric(df["vulnerability"], errors="coerce").fillna(0)).sum())
else:
    population = int((df["population_exposure"] * 1250).sum())
    vulnerable_reached = int((df["population_exposure"] * df["vulnerability"] * 1250).sum())
critical = int((df["priority_tier"] == "Critical").sum())
candidates = int(df["is_candidate"].fillna(False).sum()) if "is_candidate" in df else int(df.get("candidate_count", 0).gt(0).sum())

with st.grid(4, row_height=140, gap="medium"):
    st.metric("Population analyzed", f"{population:,}", "WorldPop estimate" if mode != "DEMO" else "synthetic estimate", border=True, height="stretch")
    st.metric("High-priority heat zones", critical, "Critical priority", border=True, height="stretch")
    st.metric("Vulnerable residents reached", f"{vulnerable_reached:,}", "potential exposure", border=True, height="stretch")
    st.metric("Planting candidates", candidates, "provisional sites", border=True, height="stretch")

left, right = st.columns([2.2, 1], gap="medium")
with left:
    with st.container(border=True):
        st.markdown("**Kathmandu Valley priority map**")
        st.markdown("<div class='legend'><span><i style='background:#A6C9A6'></i>Low</span><span><i style='background:#B8DC69'></i>Medium</span><span><i style='background:#F4A261'></i>High</span><span><i style='background:#E76F51'></i>Critical</span></div>", unsafe_allow_html=True)
        try:
            from streamlit_folium import st_folium
            try:
                maptiler_api_key = st.secrets["MAPTILER_API_KEY"]
            except Exception:
                maptiler_api_key = os.getenv("MAPTILER_API_KEY")
            map_object = build_folium_map(df, center=(27.7172, 85.3240), zoom=11,
                                          basemap="MapTiler Streets", maptiler_api_key=maptiler_api_key)
            st_folium(map_object, height=430, returned_objects=["last_object_clicked"], key="dashboard_map")
        except Exception as exc:
            st.warning(f"Interactive map unavailable: {exc}")

with right:
    top = df.sort_values("priority_score", ascending=False).iloc[0]
    with st.container(border=True):
        st.markdown("**Priority location**")
        st.markdown(f"### {display_name(top)}\n**Grid {top['grid_id']}**")
        st.markdown(f"<div class='area-score'>{top['priority_score']:.2f}</div>", unsafe_allow_html=True)
        st.caption("AI priority score")
        st.markdown(
            f"<div class='score-row'><span>Heat intensity</span><strong>{top['heat_exposure']:.2f}</strong></div>"
            f"<div class='score-row'><span>Vulnerability</span><strong>{top['vulnerability']:.2f}</strong></div>"
            f"<div class='score-row'><span>Population exposure</span><strong>{top['population_exposure']:.2f}</strong></div>"
            f"<div class='score-row'><span>Existing canopy</span><strong>{float(top.get('tree_cover_pct', top.get('canopy_pct', 0))):.1f}%</strong></div>"
            f"<div class='score-row'><span>Feasibility</span><strong>{top['estimated_benefit']:.2f}</strong></div>",
            unsafe_allow_html=True,
        )
        strongest = max(top.get("priority_contributions", {}).items(), key=lambda item: item[1])[0]
        st.caption(f"Strongest factor: {strongest.replace('_', ' ')}")

charts = st.columns(2)
with charts[0]:
    with st.container(border=True):
        st.markdown("**Priority distribution**")
        distribution = df["priority_tier"].value_counts().rename_axis("Priority").reset_index(name="Areas")
        st.echarts_chart(
            {
                "tooltip": {"trigger": "item"},
                "legend": {"orient": "vertical", "right": "4%", "top": "middle"},
                "dataset": {"source": distribution},
                "series": [{"type": "pie", "radius": ["42%", "72%"], "encode": {"itemName": "Priority", "value": "Areas"}, "label": {"formatter": "{d}%"}}],
            },
            alt="Synthetic priority distribution across planning areas",
            height=260,
        )

with charts[1]:
    with st.container(border=True):
        st.markdown("**Heat and vulnerability**")
        chart_df = df.copy()
        chart_df["display_name"] = chart_df.apply(display_name, axis=1)
        chart_df = chart_df[["display_name", "heat_exposure", "vulnerability"]].sort_values("heat_exposure", ascending=False)
        st.echarts_chart(
            {
                "tooltip": {"trigger": "axis"},
                "legend": {"bottom": 0},
                "dataset": {"source": chart_df},
                "xAxis": {"type": "category", "axisLabel": {"show": False}},
                "yAxis": {"type": "value", "min": 0, "max": 1},
                "series": [{"type": "bar", "encode": {"x": "display_name", "y": "heat_exposure"}}, {"type": "bar", "encode": {"x": "display_name", "y": "vulnerability"}}],
            },
            alt="Synthetic heat exposure and vulnerability for each demo planning area",
            height=260,
        )
