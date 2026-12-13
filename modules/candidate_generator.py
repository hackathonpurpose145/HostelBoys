"""Generate provisional planting candidates from real or demo grid fields."""


def generate_candidates(df):
    candidates = []
    for _, row in df.iterrows():
        is_candidate = bool(row.get("is_candidate", row.get("candidate_count", 0) > 0))
        if not is_candidate:
            continue

        item = row.to_dict()
        area_m2 = float(row.get("candidate_area_m2", row.get("area_m2", 0.0)))
        feasibility = float(row.get("planting_feasibility", row.get("estimated_benefit", 0.5)))
        item["candidate_area_m2"] = area_m2
        item["planting_feasibility"] = feasibility
        item["capacity_trees"] = max(1, int(area_m2 / 100.0)) if area_m2 > 0 else max(1, int(20 * feasibility))
        item["recommended_intervention"] = str(row.get("recommended_intervention", "Provisional urban canopy cluster"))
        item["cost"] = float(row.get("cost", 6500.0 * item["capacity_trees"]))
        item["estimated_benefit"] = float(row.get("estimated_benefit", row.get("recommendation_score", row.get("priority_score", 0.5))))
        item["provisional"] = True
        candidates.append(item)
    return candidates
