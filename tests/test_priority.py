from models.priority_model import calculate_priority


def test_priority_is_bounded_and_tiered():
    score, tier, contributions = calculate_priority({
        "heat_exposure": 0.8,
        "population_exposure": 0.7,
        "green_deficit": 0.9,
        "built_density": 0.6,
        "vulnerability": 0.8,
    })
    assert 0.0 <= score <= 1.0
    assert tier in {"Low", "Medium", "High", "Critical"}
    assert abs(sum(contributions.values()) - score) < 0.03


def test_priority_clamps_values():
    score, _, _ = calculate_priority({
        "heat_exposure": 2.0,
        "population_exposure": -1.0,
        "green_deficit": 0.5,
        "built_density": 0.5,
        "vulnerability": 0.5,
    })
    assert 0.0 <= score <= 1.0
