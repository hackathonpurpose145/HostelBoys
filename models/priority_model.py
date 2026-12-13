"""Explainable need-priority model with missing-factor weight adjustment."""

from config import PRIORITY_WEIGHTS


def clamp(value):
    return max(0.0, min(1.0, float(value)))


def calculate_priority(row):
    factors = {}
    for key in PRIORITY_WEIGHTS:
        value = row.get(key)
        if value is not None:
            factors[key] = clamp(value)

    if not factors:
        return 0.0, "Low", {}

    weight_total = sum(PRIORITY_WEIGHTS[key] for key in factors)
    score = sum(factors[key] * PRIORITY_WEIGHTS[key] for key in factors) / weight_total
    score = clamp(score)

    if score >= 0.75:
        tier = "Critical"
    elif score >= 0.55:
        tier = "Very High" if score >= 0.65 else "High"
    elif score >= 0.35:
        tier = "Medium"
    else:
        tier = "Low"

    contributions = {
        key: round(factors[key] * PRIORITY_WEIGHTS[key] / weight_total, 4)
        for key in factors
    }
    return round(score, 4), tier, contributions


def enrich_priority(rows):
    enriched = []
    for row in rows:
        item = dict(row)
        item["priority_score"], item["priority_tier"], item["priority_contributions"] = calculate_priority(item)
        enriched.append(item)
    return enriched
