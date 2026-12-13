"""Budget-constrained green intervention optimizer with PuLP and greedy fallbacks."""


def candidate_value(candidate):
    priority = float(candidate.get("priority_score", 0.0))
    vulnerability = float(candidate.get("vulnerability", 0.0))
    population_exposure = float(candidate.get("population_exposure", 0.0))
    feasibility = float(candidate.get("planting_feasibility", candidate.get("estimated_benefit", 0.0)))
    return (0.40 * priority) + (0.25 * vulnerability) + (0.20 * population_exposure) + (0.15 * feasibility)


def greedy_optimize(candidates, budget, max_sites=None):
    ranked = sorted(candidates, key=candidate_value, reverse=True)
    selected, remaining = [], float(budget)
    limit = len(ranked) if max_sites is None else int(max_sites)
    for candidate in ranked:
        if len(selected) >= limit:
            break
        cost = float(candidate.get("cost", 0))
        capacity = int(candidate.get("capacity_trees", 0))
        if cost <= remaining and (capacity >= 1 or cost == 0):
            selected.append(candidate)
            remaining -= cost
    return selected, remaining, "Greedy fallback"


def optimize(candidates, budget, max_sites=None):
    candidates = [dict(item) for item in candidates]
    try:
        import pulp
        prob = pulp.LpProblem("GreenShield_Selection", pulp.LpMaximize)
        variables = [pulp.LpVariable(f"site_{index}", cat="Binary") for index in range(len(candidates))]
        prob += pulp.lpSum(v * candidate_value(candidates[index]) for index, v in enumerate(variables))
        prob += pulp.lpSum(v * float(candidates[index].get("cost", 0)) for index, v in enumerate(variables)) <= float(budget)
        if max_sites is not None:
            prob += pulp.lpSum(variables) <= int(max_sites)
        prob.solve(pulp.PULP_CBC_CMD(msg=False))
        selected = [candidates[index] for index, variable in enumerate(variables)
                    if variable.value() is not None and variable.value() > 0.5]
        remaining = float(budget) - sum(float(item.get("cost", 0)) for item in selected)
        return selected, remaining, "PuLP optimization"
    except Exception:
        return greedy_optimize(candidates, budget, max_sites)
