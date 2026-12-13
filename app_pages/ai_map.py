import os

import pandas as pd
import streamlit as st

from config import MAP_PROVIDERS
from modules.map_exporter import dataframe_csv, geojson_bytes
from modules.map_filters import filter_grid
from modules.map_generator import build_folium_map
from modules.page_utils import active_data_context, display_name, population_total, tree_cover_pct, feasible_trees

df = st.session_state.demo_df
mode, label = active_data_context(df, st.session_state)

st.markdown(
    f'<div class="gs-page-title"><div><h1>AI Priority Map</h1><p>Urban heat, vulnerability, canopy, and planting intelligence.</p></div></div>'
    f'<div class="gs-banner"><strong>{label}</strong><span>Candidate locations require field verification and planting permission.</span></div>',
    unsafe_allow_html=True,
)

try:
    maptiler_api_key = st.secrets["MAPTILER_API_KEY"]
except Exception:
    maptiler_api_key = os.getenv("MAPTILER_API_KEY")

try:
    carto_api_key = st.secrets["CARTO_API_KEY"]
except Exception:
    try:
        carto_api_key = st.secrets["BASEMAP_API_KEY"]
    except Exception:
        carto_api_key = os.getenv("CARTO_API_KEY") or os.getenv("BASEMAP_API_KEY")

basemap = st.segmented_control(
    "Basemap",
    list(MAP_PROVIDERS.keys()),
    default="CARTO Positron",
    key="ai_map_basemap",
)

toolbar = st.container(horizontal=True, gap="small", vertical_alignment="bottom")
search_query = toolbar.text_input("Search", placeholder="Grid, municipality, or lat, lon", key="map_search")
search_nearest = toolbar.toggle("Nearest candidate", value=False, key="map_nearest")
reset_view = toolbar.button("Reset view", icon=":material/restart_alt:", key="map_reset")

municipalities = ["All municipalities"]
if "municipality" in df:
    municipalities.extend(sorted(df["municipality"].dropna().astype(str).unique().tolist()))

temp_values = pd.to_numeric(df["lst_median_c"], errors="coerce") if "lst_median_c" in df else pd.Series(dtype="float64")
valid_temps = temp_values.dropna()
if not valid_temps.empty:
    temp_range = (float(valid_temps.min()), float(valid_temps.max()))
else:
    temp_range = (0.0, 50.0)

filter_left, map_center, insight_right = st.columns([0.85, 2.7, 1.05], gap="medium")

with filter_left:
    with st.container(border=True):
        st.markdown("**Map filters**")
        priority = st.segmented_control("Priority", ["All areas", "Critical", "High", "Medium", "Low"], default="All areas", key="map_priority")
        municipality = st.selectbox("Municipality", municipalities, key="map_municipality")
        selected_temps = st.slider("Surface temperature (°C)", min_value=float(temp_range[0]), max_value=float(temp_range[1]), value=temp_range, key="map_temperature") if not valid_temps.empty else None
        canopy = st.selectbox("Tree coverage", ["All canopy levels", "Very low canopy", "Low canopy", "Moderate canopy", "High canopy"], key="map_canopy")
        vulnerability_range = st.slider("Vulnerability", 0.0, 1.0, (0.0, 1.0), 0.05, key="map_vulnerability")
        feasibility = st.selectbox("Planting feasibility", ["All feasibility", "High feasibility", "Moderate feasibility", "Low feasibility", "Unverified"], key="map_feasibility")
        data_mode_filter = st.selectbox("Data mode", ["All modes", "REAL", "PARTIAL", "DEMO"], key="map_data_mode")

        def clear_map_filters():
            st.session_state["map_priority"] = "All areas"
            st.session_state["map_municipality"] = "All municipalities"
            st.session_state["map_temperature"] = temp_range
            st.session_state["map_canopy"] = "All canopy levels"
            st.session_state["map_vulnerability"] = (0.0, 1.0)
            st.session_state["map_feasibility"] = "All feasibility"
            st.session_state["map_data_mode"] = "All modes"

        st.button("Clear all filters", icon=":material/filter_alt_off:", key="map_clear", on_click=clear_map_filters)

    with st.container(border=True):
        st.markdown("**Map layers**")
        show_priority = st.toggle("AI priority", value=True, key="layer_priority")
        show_heat = st.toggle("Surface temperature", value=True, key="layer_heat")
        show_hotspots = st.toggle("Heat hotspots", value=False, key="layer_hotspots")
        show_population = st.toggle("Population density", value=False, key="layer_population")
        show_vulnerability = st.toggle("Demographic vulnerability", value=False, key="layer_vulnerability")
        show_trees = st.toggle("Tree cover", value=True, key="layer_trees")
        show_deficit = st.toggle("Vegetation deficit", value=False, key="layer_deficit")
        show_ndvi = st.toggle("NDVI", value=False, key="layer_ndvi")
        show_built = st.toggle("Built-up land", value=False, key="layer_built")
        show_feasibility = st.toggle("Planting suitability", value=False, key="layer_feasibility")
        show_candidates = st.toggle("Recommended locations", value=True, key="layer_candidates")
        opacity = st.slider("Overlay opacity", 0.20, 1.0, 0.68, 0.05, key="map_opacity")

map_df = filter_grid(
    df,
    priority=priority,
    municipality=municipality,
    temp_range=selected_temps,
    canopy=canopy,
    vulnerability=vulnerability_range,
    feasibility=feasibility,
    data_mode=data_mode_filter,
)

if reset_view:
    st.session_state["map_center"] = (27.7172, 85.3240)
if not search_query:
    center = st.session_state.get("map_center", (27.7172, 85.3240))
else:
    center = st.session_state.get("map_center", (27.7172, 85.3240))
    query = search_query.strip()
    coordinate_parts = [part.strip() for part in query.replace(" ", "").split(",")]
    if len(coordinate_parts) == 2:
        try:
            center = (float(coordinate_parts[0]), float(coordinate_parts[1]))
            st.session_state["map_center"] = center
        except ValueError:
            pass
    elif not map_df.empty:
        text_columns = [column for column in ("municipality", "demo_name", "grid_id") if column in map_df]
        for column in text_columns:
            matches = map_df[map_df[column].astype(str).str.contains(query, case=False, na=False)]
            if not matches.empty:
                center = (float(matches.iloc[0].get("lat", 27.7172)), float(matches.iloc[0].get("lon", 85.3240)))
                st.session_state["map_center"] = center
                break

        if search_nearest:
            candidates = map_df[map_df["is_candidate"] == True] if "is_candidate" in map_df else map_df.iloc[0:0]
            if not candidates.empty:
                latitudes = pd.to_numeric(candidates["lat"], errors="coerce")
                longitudes = pd.to_numeric(candidates["lon"], errors="coerce")
                lat0, lon0 = center
                distance = (
                    (latitudes - lat0).pow(2) + (longitudes - lon0).pow(2)
                )
                nearest = candidates.loc[distance.idxmin()] if not distance.dropna().empty else candidates.iloc[0]
                center = (float(nearest["lat"]), float(nearest["lon"]))
                st.session_state["map_center"] = center

if map_df.empty:
    st.info("No planning grids match the selected filters.")

with map_center:
    try:
        from streamlit_folium import st_folium
        map_object = build_folium_map(
            map_df,
            center=center,
            zoom=12 if reset_view else 13,
            layers={
                "priority": show_priority,
                "heat": show_heat,
                "heat_hotspots": show_hotspots,
                "population": show_population,
                "vulnerability": show_vulnerability,
                "trees": show_trees,
                "vegetation_deficit": show_deficit,
                "ndvi": show_ndvi,
                "built_up": show_built,
                "feasibility": show_feasibility,
                "candidates": show_candidates,
            },
            basemap=basemap,
            maptiler_api_key=maptiler_api_key,
            basemap_api_key=carto_api_key,
            opacity=opacity,
        )
        map_click = st_folium(
            map_object,
            height=620,
            returned_objects=["last_object_clicked", "last_active_drawing"],
            key="priority_map",
        )
    except Exception as exc:
        st.error(f"Interactive map unavailable: {exc}")
        map_click = None

    if maptiler_api_key is None and basemap.startswith("MapTiler"):
        st.warning("MapTiler key is not configured. The map is using a CARTO Positron fallback.")

    active_name = "AI priority" if show_priority else "Surface temperature" if show_heat else "Vegetation deficit" if show_deficit else "Selected layers"
    st.markdown(
        f"<div class='legend'><strong>{active_name}</strong><span><i style='background:#CBE2C2'></i>0-20</span><span><i style='background:#B8DC69'></i>20-40</span><span><i style='background:#F4A261'></i>40-60</span><span><i style='background:#E76F51'></i>60-80</span><span><i style='background:#A63A38'></i>80-100</span></div>",
        unsafe_allow_html=True,
    )

selected = map_df.sort_values("priority_score", ascending=False).iloc[0] if not map_df.empty else df.sort_values("priority_score", ascending=False).iloc[0]
if map_click and map_click.get("last_object_clicked"):
    clicked = map_click["last_object_clicked"]
    source = map_df if not map_df.empty else df
    lat_match = pd.to_numeric(source["lat"], errors="coerce") if "lat" in source else pd.Series([27.7172] * len(source), index=source.index)
    lon_match = pd.to_numeric(source["lon"], errors="coerce") if "lon" in source else pd.Series([85.3240] * len(source), index=source.index)
    matches = source[(lat_match.sub(clicked["lat"]).abs() < 0.002) & (lon_match.sub(clicked["lng"]).abs() < 0.002)]
    if not matches.empty:
        selected = matches.iloc[0]

with insight_right:
    with st.container(border=True):
        st.markdown("**Selected area**")
        st.markdown(f"### {display_name(selected)}\n`{selected['grid_id']}`")
        score = float(selected.get("priority_score", 0.0))
        score100 = score * 100.0 if score <= 1 else score
        st.markdown(f"<div class='area-score'>{score100:.1f}</div>", unsafe_allow_html=True)
        st.caption(f"{selected.get('priority_tier', 'Unknown')} priority")

        lst = selected.get("lst_median_c")
        lst_text = f"{float(lst):.2f} °C" if pd.notna(lst) else "Not available"
        st.markdown(
            f"<div class='score-row'><span>Municipality</span><strong>{selected.get('municipality', 'Not available')}</strong></div>"
            f"<div class='score-row'><span>Coordinates</span><strong>{float(selected.get('lat', 0)):.5f}, {float(selected.get('lon', 0)):.5f}</strong></div>"
            f"<div class='score-row'><span>Surface temperature</span><strong>{lst_text}</strong></div>"
            f"<div class='score-row'><span>Population</span><strong>{population_total(selected):,.0f}</strong></div>"
            f"<div class='score-row'><span>Vulnerability</span><strong>{float(selected.get('vulnerability', 0)):.2f}</strong></div>"
            f"<div class='score-row'><span>Tree cover</span><strong>{tree_cover_pct(selected):.1f}%</strong></div>"
            f"<div class='score-row'><span>NDVI</span><strong>{float(selected.get('ndvi_median', 0)):.2f}</strong></div>"
            f"<div class='score-row'><span>Feasibility</span><strong>{float(selected.get('planting_feasibility', selected.get('estimated_benefit', 0))):.2f}</strong></div>"
            f"<div class='score-row'><span>Suggested trees</span><strong>{feasible_trees(selected)}</strong></div>",
            unsafe_allow_html=True,
        )

        contributions = selected.get("priority_contributions", {})
        if isinstance(contributions, dict) and contributions:
            st.markdown("**Model contribution**")
            for factor, contribution in sorted(contributions.items(), key=lambda item: item[1], reverse=True):
                points = float(contribution) * 100.0
                st.write(f"{factor.replace('_', ' ').title()}: {points:.1f} points")

        st.markdown("**Why does GreenShield recommend this location?**")
        strongest = "heat exposure"
        if isinstance(contributions, dict) and contributions:
            strongest = max(contributions, key=contributions.get).replace("_", " ")
        st.write(
            f"This area ranks {str(selected.get('priority_tier', 'low')).lower()} because {strongest} is the strongest computed factor. "
            f"It combines measured or available heat exposure, vulnerability, population exposure, and greenery deficit. "
            "The result is not a confirmed planting approval."
        )

    with st.container(border=True):
        st.markdown("**Map insights**")
        if map_df.empty:
            st.caption("No visible areas to summarize.")
        else:
            temp = pd.to_numeric(map_df["lst_median_c"], errors="coerce") if "lst_median_c" in map_df else pd.Series([None] * len(map_df), index=map_df.index)
            valid = map_df[temp.notna()] if "lst_median_c" in map_df else map_df.iloc[0:0]
            if not valid.empty:
                hottest = valid.loc[temp.loc[valid.index].idxmax()]
                st.markdown(f"**Hottest area**  ")
                st.caption(f"{display_name(hottest)} · {float(hottest['lst_median_c']):.2f} °C")
            if "vulnerability" in map_df:
                vulnerable = map_df.loc[pd.to_numeric(map_df["vulnerability"], errors="coerce").idxmax()] 
                st.markdown("**Highest vulnerability**")
                st.caption(f"{display_name(vulnerable)} · {float(vulnerable['vulnerability']):.2f}")
            canopy_col = "tree_cover_pct" if "tree_cover_pct" in map_df else "canopy_pct"
            if canopy_col in map_df:
                canopy_values = pd.to_numeric(map_df[canopy_col], errors="coerce")
                lowest = map_df.loc[canopy_values.idxmin()] if not canopy_values.dropna().empty else map_df.iloc[0]
                st.markdown("**Lowest tree cover**")
                st.caption(f"{display_name(lowest)} · {tree_cover_pct(lowest):.1f}%")

    with st.container(border=True):
        st.markdown("**Export**")
        export_df = map_df if not map_df.empty else df
        st.download_button("Selected grids CSV", dataframe_csv(export_df), "greenshield_grid.csv", "text/csv", width="stretch", key="export_grid_csv")
        st.download_button("Priority GeoJSON", geojson_bytes(export_df), "greenshield_priority.geojson", "application/geo+json", width="stretch", key="export_geojson")
