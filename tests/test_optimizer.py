from models.optimizer import greedy_optimize


def test_optimizer_respects_budget_and_limit():
    candidates = [
        {"grid_id": "A", "cost": 100, "priority_score": 0.9},
        {"grid_id": "B", "cost": 150, "priority_score": 0.8},
        {"grid_id": "C", "cost": 50, "priority_score": 0.7},
    ]
    selected, remaining, method = greedy_optimize(candidates, 200, 2)
    assert sum(item["cost"] for item in selected) <= 200
    assert len(selected) <= 2
    assert remaining >= 0
    assert method
