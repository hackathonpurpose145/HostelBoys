"""Scenario-only canopy and shade estimates; no guaranteed temperature reduction."""


def canopy_area_m2(tree_count, canopy_radius_m):
    import math
    return max(0.0, float(tree_count)) * math.pi * max(0.0, float(canopy_radius_m)) ** 2


def mature_canopy_factor(maturity):
    return {"new": 0.35, "5_years": 0.58, "10_years": 0.82, "mature": 1.0}.get(maturity, 0.58)


def shade_scenario(tree_count=0, canopy_radius_m=6.0, maturity="5_years", overlap_factor=0.85,
                   population_total=None, vulnerability=None):
    tree_count = max(0, int(tree_count))
    maturity_factor = mature_canopy_factor(maturity)
    gross_canopy_m2 = canopy_area_m2(tree_count, canopy_radius_m) * maturity_factor
    net_shade_m2 = gross_canopy_m2 * max(0.0, min(1.0, float(overlap_factor)))
    population = max(0.0, float(population_total or 0.0))
    vulnerable_share = max(0.0, min(1.0, float(vulnerability or 0.0)))
    exposure_assumption = min(1.0, net_shade_m2 / 2500.0)
    people_reached = population * exposure_assumption
    return {
        "gross_canopy_m2": gross_canopy_m2,
        "net_shade_m2": net_shade_m2,
        "potential_people_reached": people_reached,
        "potential_vulnerable_reached": people_reached * vulnerable_share,
        "temperature_reduction_claim": None,
        "assumption": "Illustrative shade footprint and overlap estimate; not a microclimate measurement.",
    }


def cooling_scenario(canopy_pct=0.0, shade_pct=0.0, evaporative_pct=0.0, heat_exposure=0.5):
    # Kept for backward-compatible UI code, but it is explicitly a comparison band.
    canopy_pct = max(0.0, min(100.0, float(canopy_pct)))
    shade_pct = max(0.0, min(100.0, float(shade_pct)))
    intervention = canopy_pct * 0.012 + shade_pct * 0.008
    low = round(max(0.0, intervention * 0.65), 2)
    central = round(max(0.0, intervention), 2)
    high = round(max(0.0, intervention * 1.35), 2)
    return {"low_C_band": low, "central_C_band": central, "high_C_band": high,
            "temperature_reduction_claim": None}


def cooling_scenarios(rows):
    return [{**dict(row), "cooling": cooling_scenario(
        row.get("canopy_pct", 10), row.get("shade_pct", 10),
        row.get("evaporative_pct", 5), row.get("heat_exposure", 0.5))} for row in rows]
