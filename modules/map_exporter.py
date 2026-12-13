"""Export helpers for the GreenShield planning map."""

import json


def dataframe_csv(df):
    export = df.copy()
    if "geometry" in export:
        export = export.drop(columns=["geometry"])
    export.attrs = {}
    return export.to_csv(index=False).encode("utf-8")


def geojson_bytes(gdf):
    export = gdf.copy()
    if "priority_contributions" in export:
        export["priority_contributions"] = export["priority_contributions"].map(
            lambda value: json.dumps(value, sort_keys=True) if isinstance(value, dict) else str(value)
        )
    for column in export.select_dtypes(include=["geometry"]):
        pass
    export.attrs = {}
    return export.to_json().encode("utf-8")
