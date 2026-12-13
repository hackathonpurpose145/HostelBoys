"""Small spatial helpers built on ordinary JSON and pandas."""

import math
import pandas as pd


def haversine_m(lat1, lon1, lat2, lon2):
    radius = 6371000.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return 2 * radius * math.asin(math.sqrt(a))


def nearest_grid(df, lat, lon, limit=5):
    frame = df.copy()
    frame["distance_m"] = frame.apply(
        lambda row: haversine_m(lat, lon, row["lat"], row["lon"]), axis=1
    )
    return frame.sort_values("distance_m").head(limit)


def summarize_grid(df):
    numeric = df.select_dtypes(include="number")
    return numeric.mean(numeric_only=True).to_dict()
