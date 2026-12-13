"""Generate candidate records from synthetic grid rows."""


def generate_candidates(df):
    candidates = []
    for _, row in df.iterrows():
        if not bool(row.get("is_candidate", False)):
            continue
        item = row.to_dict()
        intervention = str(row.get("recommended_intervention", "Urban canopy cluster"))
        item["recommended_intervention"] = intervention
        item["cost"] = float(row.get("cost", 100.0))
        item["estimated_benefit"] = float(row.get("estimated_benefit", row.get("priority_score", 0.5)))
        candidates.append(item)
    return candidates
