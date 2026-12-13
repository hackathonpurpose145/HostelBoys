"""Safe shared field access for Streamlit page modules."""

import pandas as pd

from config import DEMO_LABEL


def active_data_context(df, session_state=None):
    attrs = getattr(df, "attrs", {})
    mode = attrs.get("data_mode", getattr(session_state, "get", lambda _key, default: default)("data_mode", "DEMO"))
    label = attrs.get("data_label", DEMO_LABEL)
    return mode, label


def display_name(row):
    if row.get("demo_name"):
        return str(row["demo_name"])
    if row.get("municipal_name"):
        return str(row["municipal_name"])
    return str(row.get("grid_id", "Unknown grid"))


def population_total(row):
    value = pd.to_numeric(pd.Series([row.get("population_total", 0)]), errors="coerce").fillna(0).iloc[0]
    return int(float(value))


def tree_cover_pct(row):
    value = row.get("tree_cover_pct", row.get("canopy_pct", 0))
    return float(pd.to_numeric(pd.Series([value]), errors="coerce").fillna(0).iloc[0])


def feasible_trees(row):
    capacity = row.get("capacity_trees")
    if capacity is not None:
        return max(0, int(capacity))
    area = float(row.get("candidate_area_m2", 0) or 0)
    if area > 0:
        return max(1, int(area / 100.0))
    return max(1, int(float(row.get("estimated_benefit", row.get("recommendation_score", 0.5))) * 20))
