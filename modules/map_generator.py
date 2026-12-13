"""Create Folium polygon choropleths for planning-grid data."""


def build_folium_map(df, center=(27.7172, 85.3240), zoom=12, layers=None, basemap="Light", basemap_api_key=None):
    import folium
    from folium.map import LayerControl

    layers = layers or {"heat": True, "population": True, "vulnerability": True, "trees": True, "priority": True}
    map_object = folium.Map(location=list(center), zoom_start=zoom, tiles=None)

    if basemap == "Satellite":
        folium.TileLayer(
            tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
            attr="Tiles © Esri — Source: Esri, Maxar, Earthstar Geographics",
            name="Satellite",
            overlay=False,
            control=True,
            max_zoom=20,
        ).add_to(map_object)
    elif basemap == "Dark":
        folium.TileLayer("CartoDB dark_matter", name="Dark", overlay=False, control=True).add_to(map_object)
    elif basemap_api_key:
        folium.TileLayer(
            tiles=f"https://maps.geoapify.com/v1/tile/osm-carto/{{z}}/{{x}}/{{y}}.png?apiKey={basemap_api_key}",
            attr="© Geoapify © OpenStreetMap contributors",
            name="Light",
            overlay=False,
            control=True,
            max_zoom=20,
        ).add_to(map_object)
    else:
        folium.TileLayer("CartoDB positron", name="Light", overlay=False, control=True).add_to(map_object)

    layer_specs = (
        ("AI priority", "priority_score", "priority", "priority_tier", None, ["#A6C9A6", "#B8DC69", "#F4A261", "#E76F51"]),
        ("Land surface temperature", "heat_exposure", "heat", "lst_median_c", "°C", ["#F6D46A", "#F4A261", "#E76F51", "#A63A38"]),
        ("Population density", "population_exposure", "population", "population_density_km2", "people/km²", ["#D7E6EF", "#A9C7D8", "#6F9DBA", "#315A78"]),
        ("Demographic vulnerability", "vulnerability", "vulnerability", "vulnerability", None, ["#E8D9EE", "#CFAED8", "#B17BBE", "#744087"]),
        ("Existing tree cover", "tree_cover_pct", "trees", "tree_cover_pct", "%", ["#EDF5E9", "#B8DC69", "#43A66B", "#123B2A"]),
        ("Planting feasibility", "planting_feasibility", "feasibility", "candidate_area_m2", "m²", ["#F1F3EF", "#D8E6C3", "#93C47D", "#43A66B"]),
    )

    def color_for(value, palette):
        value = float(value or 0.0)
        if value >= 0.75:
            return palette[3]
        if value >= 0.55:
            return palette[2]
        if value >= 0.35:
            return palette[1]
        return palette[0]

    for name, field, toggle, raw_field, unit, palette in layer_specs:
        feature_group = folium.FeatureGroup(name=name, show=layers.get(toggle, False if toggle != "priority" else True))
        for _, row in df.iterrows():
            lat = float(row.get("lat", row.get("centroid_lat", 27.7172)))
            lon = float(row.get("lon", row.get("centroid_lon", 85.3240)))
            raw_value = row.get(raw_field, row.get(field, 0))
            normalized = row.get(field, 0)
            if field == "tree_cover_pct":
                normalized = float(normalized or 0.0) / 100.0
            if field == "planting_feasibility":
                normalized = float(normalized or 0.0)

            popup_html = (
                f"<b>{row.get('data_mode', 'DEMO')} DATA</b><br>"
                f"<b>{row.get('demo_name', row.get('grid_id'))}</b><br>"
                f"Grid: {row.get('grid_id')}<br>Coordinates: {lat:.5f}, {lon:.5f}<br>"
                f"Priority: {float(row.get('priority_score', 0)):.2f} ({row.get('priority_tier', 'Unknown')})<br>"
                f"LAND SURFACE TEMPERATURE: {float(row.get('lst_median_c', row.get('heat_exposure', 0))):.2f} {unit or ''}<br>"
                f"Population density: {float(row.get('population_density_km2', row.get('population_exposure', 0))):,.1f}<br>"
                f"Population: {float(row.get('population_total', 0)):,.1f}<br>"
                f"Vulnerability: {float(row.get('vulnerability', 0)):.2f}<br>"
                f"Tree cover: {float(row.get('tree_cover_pct', row.get('canopy_pct', 0))):.1f}%<br>"
                f"Planting feasibility: {float(row.get('planting_feasibility', 0)):.2f}<br>"
                f"Data quality: {float(row.get('data_quality_score', 0)):.2f}"
            )

            geometry = row.get("geometry")
            if geometry is not None and getattr(geometry, "geom_type", None) in ("Polygon", "MultiPolygon"):
                folium.GeoJson(
                    geometry.__geo_interface__,
                    style_function=lambda feature, color=color_for(normalized, palette): {
                        "fillColor": color,
                        "color": "#FFFFFF",
                        "weight": 0.6,
                        "fillOpacity": 0.68,
                    },
                    tooltip=folium.Tooltip(popup_html, sticky=True),
                    popup=folium.Popup(popup_html, max_width=320),
                ).add_to(feature_group)
            else:
                folium.CircleMarker(
                    location=[lat, lon], radius=7,
                    color=color_for(normalized, palette), fill=True,
                    fill_color=color_for(normalized, palette), fill_opacity=0.72,
                    popup=folium.Popup(popup_html, max_width=320),
                ).add_to(feature_group)
        feature_group.add_to(map_object)

    candidate_layer = folium.FeatureGroup(name="Planting candidates", show=layers.get("candidates", True))
    for _, row in df.iterrows():
        if bool(row.get("is_candidate", row.get("candidate_count", 0) > 0)):
            lat = float(row.get("lat", row.get("centroid_lat", 27.7172)))
            lon = float(row.get("lon", row.get("centroid_lon", 85.3240)))
            folium.Marker(
                location=[lat, lon],
                popup=folium.Popup(
                    f"<b>PROVISIONAL CANDIDATE</b><br>{row.get('demo_name', row.get('grid_id'))}<br>"
                    "Requires field verification, permission, soil, and utility clearance.", max_width=260),
                icon=folium.Icon(color="green", icon="tree", prefix="fa"),
            ).add_to(candidate_layer)
    candidate_layer.add_to(map_object)

    LayerControl(collapsed=False).add_to(map_object)
    return map_object
