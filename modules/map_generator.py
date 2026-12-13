"""Create a Folium map for the synthetic grid."""


def build_folium_map(df, center=(27.7172, 85.3240), zoom=12, layers=None):
    import folium
    from folium.plugins import LayerControl

    layers = layers or {"heat": True, "population": True, "vulnerability": True, "trees": True, "priority": True}
    map_object = folium.Map(location=list(center), zoom_start=zoom, tiles="CartoDB positron")

    priority_layer = folium.FeatureGroup(name="AI priority", show=layers.get("priority", True))
    heat_layer = folium.FeatureGroup(name="Heat intensity", show=layers.get("heat", True))
    population_layer = folium.FeatureGroup(name="Population exposure", show=layers.get("population", False))
    vulnerability_layer = folium.FeatureGroup(name="Vulnerability", show=layers.get("vulnerability", False))
    tree_layer = folium.FeatureGroup(name="Existing canopy", show=layers.get("trees", False))
    candidate_layer = folium.FeatureGroup(name="Planting candidates", show=True)

    for _, row in df.iterrows():
        lat, lon = float(row["lat"]), float(row["lon"])
        score = float(row.get("priority_score", 0))
        priority_color = "#2A9D8F" if score < 0.35 else "#B8DC69" if score < 0.55 else "#F4A261" if score < 0.75 else "#E76F51"
        heat_color = "#F4A261" if float(row.get("heat_exposure", 0)) >= 0.7 else "#F6D46A"

        popup = folium.Popup(
            f"<b>DEMO DATA</b><br><b>{row.get('demo_name', row.get('grid_id'))}</b><br>"
            f"Priority: {score:.2f} ({row.get('priority_tier', 'Unknown')})<br>"
            f"Heat: {float(row.get('heat_exposure', 0)):.2f} | Vulnerability: {float(row.get('vulnerability', 0)):.2f}<br>"
            f"Canopy: {float(row.get('canopy_pct', 0)):.0f}% | Population exposure: {float(row.get('population_exposure', 0)):.2f}",
            max_width=280,
        )

        folium.CircleMarker(location=[lat, lon], radius=10, color=priority_color, fill=True, fill_color=priority_color, fill_opacity=0.72, popup=popup).add_to(priority_layer)
        folium.CircleMarker(location=[lat, lon], radius=7, color=heat_color, fill=True, fill_color=heat_color, fill_opacity=0.50, popup=popup).add_to(heat_layer)
        folium.CircleMarker(location=[lat, lon], radius=5 + 10 * float(row.get("population_exposure", 0)), color="#315A78", fill=True, fill_color="#315A78", fill_opacity=0.38, popup=popup).add_to(population_layer)
        folium.CircleMarker(location=[lat, lon], radius=6 + 8 * float(row.get("vulnerability", 0)), color="#8B5D9B", fill=True, fill_color="#8B5D9B", fill_opacity=0.42, popup=popup).add_to(vulnerability_layer)
        canopy = max(4, 4 + float(row.get("canopy_pct", 0)) * 0.18)
        folium.CircleMarker(location=[lat, lon], radius=canopy, color="#43A66B", fill=True, fill_color="#43A66B", fill_opacity=0.42, popup=popup).add_to(tree_layer)

        if bool(row.get("is_candidate", False)):
            folium.Marker(
                location=[lat, lon],
                popup=folium.Popup(
                    f"<b>DEMO CANDIDATE</b><br>{row.get('demo_name')}<br>"
                    f"Intervention: {row.get('recommended_intervention')}<br>"
                    f"Cost: {float(row.get('cost', 0)):.1f} synthetic units",
                    max_width=260,
                ),
                icon=folium.Icon(color="green", icon="tree", prefix="fa"),
            ).add_to(candidate_layer)

    for layer in (priority_layer, heat_layer, population_layer, vulnerability_layer, tree_layer, candidate_layer):
        layer.add_to(map_object)
    LayerControl(collapsed=False).add_to(map_object)
    return map_object
