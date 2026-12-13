"""Pure filtering helpers for the planning-grid map."""

import pandas as pd


def numeric_value(row, column, default=0.0):
    value = row.get(column)
    if value is None:
        return float(default)
    try:
        return float(value)
    except (TypeError, ValueError):
        return float(default)


def filter_grid(df, priority="All areas", municipality="All municipalities",
                temp_range=None, canopy="All canopy levels", vulnerability=None,
                feasibility="All feasibility", data_mode="All modes"):
    result = df.copy()
    if result.empty:
        return result

    if municipality != "All municipalities" and "municipality" in result:
        result = result[result["municipality"].astype(str) == municipality]

    if priority != "All areas":
        result = result[result["priority_tier"].fillna("").astype(str).str.lower()
                       .str.contains(priority.lower().replace("critical", "critical")
                                     .replace("high", "high")
                                     .replace("medium", "medium")
                                     .replace("low", "low"), regex=False)]

    if temp_range and "lst_median_c" in result:
        temp = pd.to_numeric(result["lst_median_c"], errors="coerce")
        result = result[(temp >= temp_range[0]) & (temp <= temp_range[1])]

    if canopy != "All canopy levels" and ("tree_cover_pct" in result or "canopy_pct" in result):
        canopy_pct = pd.to_numeric(result["tree_cover_pct"], errors="coerce") if "tree_cover_pct" in result else pd.to_numeric(result["canopy_pct"], errors="coerce")
        ranges = {
            "Very low canopy": (0, 10),
            "Low canopy": (10, 20),
            "Moderate canopy": (20, 30),
            "High canopy": (30, 101),
        }
        low, high = ranges[canopy]
        result = result[(canopy_pct >= low) & (canopy_pct < high)]

    if vulnerability is not None and "vulnerability" in result:
        values = pd.to_numeric(result["vulnerability"], errors="coerce")
        result = result[(values >= vulnerability[0]) & (values <= vulnerability[1])]

    if feasibility != "All feasibility":
        values = pd.to_numeric(result.get("planting_feasibility", pd.Series(0.0, index=result.index)), errors="coerce").fillna(0.0)
        ranges = {
            "High feasibility": (0.55, 1.01),
            "Moderate feasibility": (0.35, 0.55),
            "Low feasibility": (0.0, 0.35),
        }
        if feasibility in ranges:
            low, high = ranges[feasibility]
            result = result[(values >= low) & (values < high)]
        elif feasibility == "Unverified":
            result = result[result["data_mode"].fillna("").astype(str).str.upper() != "REAL"]

    if data_mode != "All modes" and "data_mode" in result:
        result = result[result["data_mode"].fillna("").astype(str).str.upper() == data_mode.upper()]

    return result
