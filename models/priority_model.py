"""Explainable weighted priority model for synthetic planning grids."""

from config import PRIORITY_WEIGHTS


def clamp(value, low=0.0, high=1.0):
    return max(low, min(high, float(value)))


def calculate_priority(row):
    score = sum(clamp(row.get(key, 0.0)) * weight
                for key, weight in PRIORITY_WEIGHTS.items())
    score = clamp(score)
    if score >= 0.75:
        tier = "Critical"
    elif score >= 0.55:
        tier = "High"
    elif score >= 0.35:
        tier = "Medium"
    else:
        tier = "Low"

    contributions = {
        key: round(clamp(row.get(key, 0.0)) * weight, 4)
        for key, weight in PRIORITY_WEIGHTS.items()
    }
    return round(score, 4), tier, contributions


def enrich_priority(rows):
    enriched = []
    for row in rows:
        item = dict(row)
        item["priority_score"], item["priority_tier"], item["priority_contributions"] = calculate_priority(item)
        enriched.append(item)
    return enriched
