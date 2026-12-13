"""Build the GreenShield Folium map with real grid measurements."""

import pandas as pd


def _carto_tile_url(url, api_key=None):
    if not api_key:
        return url
    separator = "&" if "?" in url else "?"
    return f"{url}{separator}api_key={api_key}"


def _valid_float(row, name, default=None):
    import pandas as pd
    value = row.get(name)
    if value is None:
        return default
    value = pd.to_numeric(pd.Series([value]), errors="coerce").iloc[0]
    return None if pd.isna(value) else float(value)


def _tier_palette(value, palette, raw=None, low=None, high=None):
    value = float(value or 0.0)
    if raw is not None and low is not None and high is not None:
        span = high - low
        if span > 0:
            value = max(0.0, min(1.0, (raw - low) / span))
    if value >= 0.75:
        return palette[3]
    if value >= 0.55:
        return palette[2]
    if value >= 0.35:
        return palette[1]
    return palette[0]


def build_folium_map(df, center=(27.7172, 85.3240), zoom=12, layers=None,
                     basemap="CARTO Positron", maptiler_api_key=None,
                     basemap_api_key=None, opacity=0.68):
    import folium
    from folium.plugins import Draw, HeatMap, MarkerCluster, MeasureControl

    layers = layers or {}
    map_object = folium.Map(location=list(center), zoom_start=zoom, tiles=None,
                            control_scale=True)

    basemap_key = basemap
    if basemap_key == "CARTO Voyager":
        folium.TileLayer(
            tiles=_carto_tile_url("https://a.basemaps.cartocdn.com/rastertiles/voyager/{z}/{x}/{y}{r}.png", basemap_api_key),
            attr="&copy; <a href='https://www.openstreetmap.org/copyright'>OpenStreetMap</a> &copy; <a href='https://carto.com/attributions'>CARTO</a>",
            name="CARTO Voyager", overlay=False, control=True, max_zoom=20,
        ).add_to(map_object)
    elif basemap_key == "CARTO Dark Matter":
        folium.TileLayer(
            tiles=_carto_tile_url("https://a.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png", basemap_api_key),
            attr="&copy; <a href='https://www.openstreetmap.org/copyright'>OpenStreetMap</a> &copy; <a href='https://carto.com/attributions'>CARTO</a>",
            name="CARTO Dark Matter", overlay=False, control=True, max_zoom=20,
        ).add_to(map_object)
    elif basemap_key in ("MapTiler Streets", "MapTiler Satellite"):
        if maptiler_api_key:
            style = "streets-v2" if basemap_key.endswith("Streets") else "satellite"
            folium.TileLayer(
                tiles=f"https://api.maptiler.com/maps/{style}/256/{{z}}/{{x}}/{{y}}.png?key={maptiler_api_key}",
                attr="© MapTiler © OpenStreetMap contributors",
                name=basemap_key, overlay=False, control=True, max_zoom=22,
            ).add_to(map_object)
        else:
            folium.TileLayer(
                tiles=_carto_tile_url("https://a.basemaps.cartocdn.com/light_all/{z}/{x}/{y}{r}.png", basemap_api_key),
                attr="&copy; <a href='https://www.openstreetmap.org/copyright'>OpenStreetMap</a> &copy; <a href='https://carto.com/attributions'>CARTO</a>",
                name="CARTO Positron fallback", overlay=False, control=True, max_zoom=20,
            ).add_to(map_object)
    else:
        folium.TileLayer(
            tiles=_carto_tile_url("https://a.basemaps.cartocdn.com/light_all/{z}/{x}/{y}{r}.png", basemap_api_key),
            attr="&copy; <a href='https://www.openstreetmap.org/copyright'>OpenStreetMap</a> &copy; <a href='https://carto.com/attributions'>CARTO</a>",
            name="CARTO Positron", overlay=False, control=True, max_zoom=20,
        ).add_to(map_object)

    Draw(export=False, position="topleft").add_to(map_object)
    MeasureControl(primary_length_unit="meters", secondary_length_unit="kilometers",
                   primary_area_unit="sqmeters", position="topleft").add_to(map_object)

    layer_specs = (
        ("AI priority", "priority_score", "priority", None, ["#CBE2C2", "#B8DC69", "#F4A261", "#E76F51"]),
        ("Land surface temperature", "lst_median_c", "heat", None, ["#2D91C2", "#F6D365", "#F4A261", "#E76F51"]),
        ("Population density", "population_density_km2", "population", None, ["#FFF2A6", "#FDBF58", "#E76F51", "#8C1D18"]),
        ("Demographic vulnerability", "vulnerability", "vulnerability", None, ["#E8D9EE", "#CFAED8", "#A96DAF", "#744087"]),
        ("Vegetation deficit", "green_deficit", "vegetation_deficit", None, ["#123B2A", "#43A66B", "#F4A261", "#E76F51"]),
        ("NDVI", "ndvi_median", "ndvi", None, ["#E9C46A", "#A7C957", "#43A66B", "#123B2A"]),
        ("Existing tree cover", "tree_cover_pct", "trees", None, ["#EDF5E9", "#B8DC69", "#43A66B", "#123B2A"]),
        ("Built-up land", "built_up_pct", "built_up", None, ["#F2F2F0", "#C7C7C2", "#8D8D86", "#4A4A45"]),
        ("Planting suitability", "planting_feasibility", "feasibility", None, ["#EEF4EA", "#D8E6C3", "#93C47D", "#43A66B"]),
    )

    for name, field, toggle, _unit, palette in layer_specs:
        if toggle not in ("population", "vulnerability", "trees", "priority") and not layers.get(toggle, False):
            continue
        feature_group = folium.FeatureGroup(name=name, show=bool(layers.get(toggle, toggle == "priority")))
        for _, row in df.iterrows():
            lat = _valid_float(row, "lat", _valid_float(row, "centroid_lat", 27.7172))
            lon = _valid_float(row, "lon", _valid_float(row, "centroid_lon", 85.3240))
            value = _valid_float(row, field)

            if field == "priority_score":
                normalized = (value or 0.0) / 100.0 if value and value > 1 else (value or 0.0)
            elif field in ("lst_median_c", "population_density_km2", "ndvi_median"):
                normalized = row.get(field + "_normalized")
                normalized = float(normalized) if normalized is not None else 0.5
            elif field == "tree_cover_pct" or field == "built_up_pct":
                normalized = (value or 0.0) / 100.0
            else:
                normalized = value or 0.0

            normalized = max(0.0, min(1.0, float(normalized)))
            color = _tier_palette(normalized, palette)
            mode = str(row.get("data_mode", "DEMO"))
            lst = _valid_float(row, "lst_median_c")
            lst_text = f"{lst:.2f} °C" if lst is not None else "Not available"
            popup_html = (
                f"<b>{mode} DATA</b><br><b>{row.get('demo_name', row.get('grid_id'))}</b><br>"
                f"Grid: {row.get('grid_id')}<br>Coordinates: {lat:.5f}, {lon:.5f}<br>"
                f"Priority: {_valid_float(row, 'priority_score', 0):.2f}<br>"
                f"Surface temperature: {lst_text}<br>"
                f"Population: {_valid_float(row, 'population_total', 0):,.0f}<br>"
                f"Vulnerability: {_valid_float(row, 'vulnerability', 0):.2f}<br>"
                f"Tree cover: {_valid_float(row, 'tree_cover_pct', _valid_float(row, 'canopy_pct', 0)):.1f}%<br>"
                f"Data quality: {_valid_float(row, 'data_quality_score', 0):.2f}"
            )

            geometry = row.get("geometry")
            if geometry is not None and getattr(geometry, "geom_type", None) in ("Polygon", "MultiPolygon"):
                folium.GeoJson(
                    geometry.__geo_interface__,
                    style_function=lambda _feature, color=color, fill=opacity: {
                        "fillColor": color, "color": "#FFFFFF", "weight": 0.6,
                        "fillOpacity": fill,
                    },
                    tooltip=folium.Tooltip(popup_html, sticky=True),
                    popup=folium.Popup(popup_html, max_width=320),
                ).add_to(feature_group)
            else:
                folium.CircleMarker(location=[lat, lon], radius=7, color="#FFFFFF",
                                    weight=1, fill=True, fill_color=color,
                                    fill_opacity=opacity,
                                    popup=folium.Popup(popup_html, max_width=320),
                                    tooltip=row.get("grid_id")).add_to(feature_group)
        feature_group.add_to(map_object)

    if layers.get("heat_hotspots", False):
        heat_points = []
        lst_values = pd.to_numeric(df["lst_median_c"], errors="coerce") if "lst_median_c" in df else None
        valid_lst = lst_values.dropna() if lst_values is not None else None
        lst_low = float(valid_lst.min()) if valid_lst is not None and not valid_lst.empty else None
        lst_high = float(valid_lst.max()) if valid_lst is not None and not valid_lst.empty else None
        for _, row in df.iterrows():
            lat = _valid_float(row, "lat", _valid_float(row, "centroid_lat"))
            lon = _valid_float(row, "lon", _valid_float(row, "centroid_lon"))
            lst = _valid_float(row, "lst_median_c")
            if lst is not None and lst_low is not None and lst_high is not None and lst_high > lst_low:
                weight = (lst - lst_low) / (lst_high - lst_low)
            elif lst is not None:
                weight = 0.5
            else:
                weight = _valid_float(row, "heat_exposure", 0.0)
            if lat is not None and lon is not None:
                heat_points.append([lat, lon, max(0.0, min(1.0, float(weight)))])
        if heat_points:
            HeatMap(heat_points, name="Heat hotspots", radius=24, blur=18,
                    min_opacity=0.25, max_zoom=18).add_to(map_object)

    candidate_layer = folium.FeatureGroup(name="Recommended planting locations", show=layers.get("candidates", True))
    cluster = MarkerCluster(name="Planting candidate cluster").add_to(candidate_layer)
    for _, row in df.iterrows():
        if not bool(row.get("is_candidate", row.get("candidate_count", 0) > 0)):
            continue
        lat = _valid_float(row, "lat", _valid_float(row, "centroid_lat", 27.7172))
        lon = _valid_float(row, "lon", _valid_float(row, "centroid_lon", 85.3240))
        score = _valid_float(row, "priority_score", 0.0)
        feasibility = _valid_float(row, "planting_feasibility", _valid_float(row, "estimated_benefit", 0.5))
        quality = str(row.get("data_mode", "DEMO")).upper()
        marker_color = "green" if feasibility >= 0.55 and quality == "REAL" else "orange" if feasibility >= 0.55 else "gray"
        area = _valid_float(row, "candidate_area_m2", 0.0)
        trees = max(1, int(area / 100.0)) if area and area > 0 else max(1, int(20 * (feasibility or 0.5)))
        popup_html = (
            f"<b>{'PROVISIONAL' if quality != 'REAL' else 'CANDIDATE'} LOCATION</b><br>"
            f"{row.get('demo_name', row.get('grid_id'))}<br>Grid: {row.get('grid_id')}<br>"
            f"Coordinates: {lat:.5f}, {lon:.5f}<br>Priority: {score:.2f}<br>"
            f"Feasibility: {feasibility:.2f}<br>Suggested trees: {trees}<br>"
            "Requires field verification, permissions, soil and utility clearance."
        )
        folium.Marker(location=[lat, lon], popup=folium.Popup(popup_html, max_width=320),
                      icon=folium.Icon(color=marker_color, icon="tree", prefix="fa")).add_to(cluster)
    candidate_layer.add_to(map_object)

    folium.LayerControl(collapsed=True).add_to(map_object)
    folium.plugins.Fullscreen(position="topright").add_to(map_object)
    return map_object
