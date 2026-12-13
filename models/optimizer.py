"""Budget-constrained green intervention optimizer with PuLP and greedy fallbacks."""


def greedy_optimize(candidates, budget, max_sites=None):
    ranked = sorted(candidates, key=lambda x: (
        x.get("priority_score", 0),
        x.get("estimated_benefit", 0),
    ), reverse=True)
    selected, remaining = [], float(budget)
    limit = len(ranked) if max_sites is None else int(max_sites)
    for candidate in ranked:
        if len(selected) >= limit:
            break
        cost = float(candidate.get("cost", 0))
        if cost <= remaining:
            selected.append(candidate)
            remaining -= cost
    return selected, remaining, "Greedy fallback"


def optimize(candidates, budget, max_sites=None):
    candidates = [dict(item) for item in candidates]
    try:
        import pulp
        prob = pulp.LpProblem("GreenShield_Selection", pulp.LpMaximize)
        variables = [pulp.LpVariable(f"site_{index}", cat="Binary") for index in range(len(candidates))]
        prob += pulp.lpSum(v * candidates[index].get("priority_score", 0) for index, v in enumerate(variables))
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
