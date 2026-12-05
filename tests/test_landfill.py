import numpy as np
import pytest

from trashtruck import (
    BruteForceKnapsack,
    Dumpster,
    KnapsackDumpster,
    Landfill,
    Status,
    TerminationReason,
    compact,
    haul,
)
from trashtruck.exceptions import ProblemTooLarge
from trashtruck.landfill import DEFAULT_MAX_ITEMS, MAX_ITEMS_CEILING

from conftest import random_knapsack


def test_result_fields(small_knapsack):
    result = haul(small_knapsack)
    assert result.algorithm == "Brute Force Knapsack"
    assert result.status is Status.OPTIMAL
    assert result.evaluations == 2**4
    assert result.iterations is None and result.seed is None
    assert result.termination_reason is TerminationReason.COMPLETED
    assert result.best_solution == (1, 1, 1, 0) and result.best_objective == 60.0


def test_known_optimum(textbook_knapsack):
    assert haul(textbook_knapsack).best_solution == (0, 1, 1)


def test_zero_capacity():
    result = haul(KnapsackDumpster(values=[3, 4], weights=[1, 2], capacity=0))
    assert result.best_solution == (0, 0) and result.status is Status.OPTIMAL


def test_all_items_fit():
    assert haul(KnapsackDumpster(values=[1, 2, 3], weights=[1, 1, 1], capacity=3)).best_solution == (1, 1, 1)


def test_no_items_fit():
    assert haul(KnapsackDumpster(values=[4, 5], weights=[9, 9], capacity=8)).best_solution == (0, 0)


def test_duplicates_return_first_in_enumeration_order():
    # Selections are enumerated as binary numbers with bit j = item j, so {0} (1) comes before {1} (2).
    assert haul(KnapsackDumpster(values=[7, 7], weights=[5, 5], capacity=5)).best_solution == (1, 0)


def test_float_values():
    assert haul(KnapsackDumpster(values=[0.5, 1.25, 2.0], weights=[1, 1, 2], capacity=2)).best_objective == 2.0


def test_spans_multiple_blocks():
    rng = np.random.default_rng(17)
    dumpster = random_knapsack(rng, 18)
    result = haul(dumpster)
    assert result.evaluations == 2**18
    assert result.best_objective == compact(dumpster).best_objective


def test_safety_limit_rejects_before_enumerating():
    dumpster = KnapsackDumpster(values=[1] * 25, weights=[1] * 25, capacity=10)
    with pytest.raises(ProblemTooLarge, match="max_items=20"):
        haul(dumpster)
    with pytest.raises(ProblemTooLarge):
        haul(dumpster, max_items=24)


def test_limit_is_configurable():
    dumpster = KnapsackDumpster(values=[1] * 5, weights=[1] * 5, capacity=3)
    assert haul(dumpster, max_items=5).best_objective == 3.0
    with pytest.raises(ProblemTooLarge):
        haul(dumpster, max_items=4)


def test_default_limit():
    assert Landfill().max_items == DEFAULT_MAX_ITEMS == 20


@pytest.mark.parametrize(
    "max_items, error", [(0, ValueError), (MAX_ITEMS_CEILING + 1, ValueError), (2.0, TypeError)]
)
def test_invalid_limit(max_items, error):
    with pytest.raises(error):
        Landfill(max_items)


def test_requires_knapsack():
    with pytest.raises(TypeError, match="KnapsackDumpster"):
        haul(Dumpster(dimensions=2, objective=sum, direction="maximize"))


def test_agreement_with_dynamic_programming_on_generated_problems():
    rng = np.random.default_rng(2026)
    for _ in range(100):
        dumpster = random_knapsack(rng, int(rng.integers(1, 13)))
        enumerated, exact = haul(dumpster), compact(dumpster)
        assert enumerated.best_objective == exact.best_objective
        assert dumpster.is_feasible(enumerated.best_solution)


def test_themed_and_descriptive_share_implementation(textbook_knapsack):
    assert BruteForceKnapsack is Landfill
    assert BruteForceKnapsack().solve(textbook_knapsack).best_solution == haul(textbook_knapsack).best_solution
