"""Basic validation for demo data and model outputs."""

import math


def validate_dataframe(df):
    issues = []
    if df is None or df.empty:
        return ["Dataframe is empty"]
    if "lat" not in df or "lon" not in df:
        issues.append("Missing latitude or longitude")
    for field in ("heat_exposure", "population_exposure", "green_deficit", "built_density"):
        if field not in df:
            issues.append(f"Missing {field}")
    for _, row in df.iterrows():
        for field in ("lat", "lon"):
            value = float(row.get(field, 0))
            if not math.isfinite(value):
                issues.append(f"Invalid {field} at {row.get('grid_id')}")
    return issues


def validate_score(score):
    return 0.0 <= float(score) <= 1.0
