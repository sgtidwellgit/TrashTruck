import pytest

from trashtruck import (
    Dumpster,
    DumpsterDiver,
    RandomSearch,
    Status,
    TerminationReason,
    compact,
    dive,
)


def count_ones(bag):
    return int(bag.sum())


@pytest.mark.parametrize(
    "kwargs, error",
    [
        (dict(max_evaluations=0), ValueError),
        (dict(max_evaluations=2.5), TypeError),
        (dict(max_evaluations=None), TypeError),
        (dict(max_evaluations=10, seed=-3), ValueError),
    ],
)
def test_invalid_configuration(kwargs, error):
    with pytest.raises(error):
        DumpsterDiver(**kwargs)


def test_rejects_non_problem():
    with pytest.raises(TypeError):
        dive("nope", max_evaluations=5, seed=0)


def test_seeded_runs_are_identical(small_knapsack):
    first = dive(small_knapsack, max_evaluations=50, seed=13)
    second = dive(small_knapsack, max_evaluations=50, seed=13)
    assert first.best_solution == second.best_solution and first.seed == 13


def test_unseeded_run_reports_seed(one_max):
    first = dive(one_max, max_evaluations=30)
    assert dive(one_max, max_evaluations=30, seed=first.seed).best_solution == first.best_solution


def test_budget_enforced_exactly(one_max):
    result = dive(one_max, max_evaluations=37, seed=0)
    assert result.evaluations == 37
    assert result.iterations is None
    assert result.termination_reason is TerminationReason.EVALUATION_BUDGET
    assert result.algorithm == "Random Search"


def test_maximization_tracks_best(one_max):
    small = dive(one_max, max_evaluations=1, seed=4).best_objective
    large = dive(one_max, max_evaluations=500, seed=4).best_objective
    assert large >= small  # the first sample is shared, so more samples cannot be worse
    assert large == sum(dive(one_max, max_evaluations=500, seed=4).best_solution)


def test_minimization():
    dumpster = Dumpster(dimensions=8, objective=count_ones, direction="minimize")
    result = dive(dumpster, max_evaluations=300, seed=1)
    assert result.best_objective == sum(result.best_solution)
    assert result.best_objective <= dive(dumpster, max_evaluations=1, seed=1).best_objective


def test_feasibility_handling():
    dumpster = Dumpster(
        dimensions=10, objective=count_ones, direction="maximize", feasibility=lambda bag: bag.sum() <= 3
    )
    result = dive(dumpster, max_evaluations=200, seed=2)
    assert result.is_feasible and sum(result.best_solution) <= 3


def test_no_feasible_solution():
    dumpster = Dumpster(dimensions=4, objective=count_ones, direction="maximize", feasibility=lambda bag: False)
    result = dive(dumpster, max_evaluations=20, seed=0)
    assert result.status is Status.NO_SOLUTION and result.best_solution is None
    assert result.evaluations == 20


def test_knapsack_never_claims_optimal(small_knapsack):
    result = dive(small_knapsack, max_evaluations=500, seed=0)
    assert result.status is Status.FEASIBLE
    assert result.best_objective <= compact(small_knapsack).best_objective
    assert small_knapsack.is_feasible(result.best_solution)


def test_themed_and_descriptive_share_implementation(small_knapsack):
    assert RandomSearch is DumpsterDiver
    assert RandomSearch(60, seed=8).solve(small_knapsack).best_solution == dive(
        small_knapsack, 60, seed=8
    ).best_solution
