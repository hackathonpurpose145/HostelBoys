"""Create a Folium map for the synthetic grid."""


def build_folium_map(df, center=(27.7172, 85.3240), zoom=12):
    import folium
    from folium.plugins import LayerControl

    map_object = folium.Map(location=list(center), zoom_start=zoom, tiles="CartoDB positron")
    priority_layer = folium.FeatureGroup(name="Priority grid", show=True)
    candidate_layer = folium.FeatureGroup(name="Candidate areas", show=True)

    for _, row in df.iterrows():
        score = float(row.get("priority_score", 0))
        color = "#2A9D8F" if score < 0.35 else "#E9C46A" if score < 0.55 else "#F4A261" if score < 0.75 else "#E76F51"
        popup = folium.Popup(
            f"<b>DEMO DATA</b><br>{row.get('demo_name', row.get('grid_id'))}<br>"
            f"Priority: {score:.2f} ({row.get('priority_tier', 'Unknown')})<br>"
            f"Heat exposure: {float(row.get('heat_exposure', 0)):.2f}",
            max_width=240,
        )
        folium.CircleMarker(
            location=[row["lat"], row["lon"]], radius=7 if bool(row.get("is_candidate", False)) else 5,
            color=color, fill=True, fill_color=color, fill_opacity=0.75,
            popup=popup,
        ).add_to(priority_layer)

        if bool(row.get("is_candidate", False)):
            folium.Marker(
                location=[row["lat"], row["lon"]],
                popup=folium.Popup(
                    f"<b>DEMO CANDIDATE</b><br>{row.get('demo_name')}<br>"
                    f"Intervention: {row.get('recommended_intervention')}<br>"
                    f"Cost: {float(row.get('cost', 0)):.1f} synthetic units",
                    max_width=260,
                ),
                icon=folium.Icon(color="green", icon="tree", prefix="fa"),
            ).add_to(candidate_layer)

    priority_layer.add_to(map_object)
    candidate_layer.add_to(map_object)
    LayerControl(collapsed=False).add_to(map_object)
    return map_object
