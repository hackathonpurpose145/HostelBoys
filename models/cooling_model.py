"""Scenario-style cooling simulation. These are analytical bands, not predictions."""


def cooling_scenario(canopy_pct=0.0, shade_pct=0.0, evaporative_pct=0.0, heat_exposure=0.5):
    canopy_pct = max(0.0, min(100.0, float(canopy_pct)))
    shade_pct = max(0.0, min(100.0, float(shade_pct)))
    evaporative_pct = max(0.0, min(100.0, float(evaporative_pct)))
    heat_exposure = max(0.0, min(1.0, float(heat_exposure)))

    intervention = (
        canopy_pct * 0.012
        + shade_pct * 0.008
        + evaporative_pct * 0.006
    ) * (0.7 + 0.3 * heat_exposure)
    low = round(max(0.1, intervention * 0.65), 2)
    central = round(max(0.2, intervention), 2)
    high = round(max(0.3, intervention * 1.35), 2)
    return {"low_C_band": low, "central_C_band": central, "high_C_band": high}


def cooling_scenarios(rows):
    output = []
    for row in rows:
        result = dict(row)
        result["cooling"] = cooling_scenario(
            row.get("canopy_pct", 10),
            row.get("shade_pct", 10),
            row.get("evaporative_pct", 5),
            row.get("heat_exposure", 0.5),
        )
        output.append(result)
    return output
