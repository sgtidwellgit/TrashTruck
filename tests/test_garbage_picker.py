import numpy as np
import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from trashtruck import (
    Dumpster,
    GarbagePicker,
    GreedyKnapsack,
    KnapsackDumpster,
    Status,
    TerminationReason,
    compact,
    pick,
)


def test_result_fields(small_knapsack):
    result = pick(small_knapsack)
    assert result.algorithm == "Greedy Knapsack"
    assert result.status is Status.FEASIBLE  # never OPTIMAL, even when it happens to be
    assert result.evaluations is None and result.iterations is None and result.seed is None
    assert result.termination_reason is TerminationReason.COMPLETED
    assert result.best_solution == (1, 1, 1, 0) and result.best_objective == 60.0


def test_known_suboptimal_instance(textbook_knapsack):
    result = pick(textbook_knapsack)
    assert result.best_solution == (1, 1, 0) and result.best_objective == 160.0
    assert compact(textbook_knapsack).best_objective == 220.0


def test_best_single_item_beats_greedy_fill():
    # Greedy by ratio takes item 0 (ratio 2) and then item 1 no longer fits;
    # the single item 1 alone is worth more.
    dumpster = KnapsackDumpster(values=[2, 90], weights=[1, 100], capacity=100)
    result = pick(dumpster)
    assert result.best_solution == (0, 1) and result.best_objective == 90.0


def test_zero_capacity():
    result = pick(KnapsackDumpster(values=[5, 6], weights=[1, 2], capacity=0))
    assert result.best_solution == (0, 0) and result.best_objective == 0.0
    assert result.is_feasible and result.status is Status.FEASIBLE


def test_all_items_fit():
    result = pick(KnapsackDumpster(values=[1, 2, 3], weights=[1, 1, 1], capacity=10))
    assert result.best_solution == (1, 1, 1)


def test_no_items_fit():
    result = pick(KnapsackDumpster(values=[1, 2], weights=[5, 6], capacity=4))
    assert result.best_solution == (0, 0) and result.best_objective == 0.0


def test_duplicates_are_deterministic():
    dumpster = KnapsackDumpster(values=[5, 5, 5], weights=[2, 2, 2], capacity=4)
    assert pick(dumpster).best_solution == (1, 1, 0)  # equal ratios: lower index first


def test_zero_value_items_skipped():
    result = pick(KnapsackDumpster(values=[0, 3], weights=[1, 1], capacity=5))
    assert result.best_solution == (0, 1)


def test_requires_knapsack():
    with pytest.raises(TypeError, match="KnapsackDumpster"):
        pick(Dumpster(dimensions=2, objective=sum, direction="maximize"))


def test_themed_and_descriptive_share_implementation(textbook_knapsack):
    assert GreedyKnapsack is GarbagePicker
    assert GreedyKnapsack().solve(textbook_knapsack).best_solution == pick(textbook_knapsack).best_solution


@st.composite
def knapsacks(draw, max_items=12):
    n = draw(st.integers(1, max_items))
    values = draw(st.lists(st.integers(0, 100), min_size=n, max_size=n))
    weights = draw(st.lists(st.integers(1, 30), min_size=n, max_size=n))
    capacity = draw(st.integers(0, sum(weights) + 5))
    return KnapsackDumpster(values=values, weights=weights, capacity=capacity)


@settings(max_examples=150, deadline=None)
@given(knapsacks())
def test_feasible_and_at_least_half_optimal(dumpster):
    result = pick(dumpster)
    optimum = compact(dumpster).best_objective
    assert dumpster.is_feasible(result.best_solution)
    assert result.best_objective == dumpster.total_value(result.best_solution)
    assert result.best_objective <= optimum
    assert 2 * result.best_objective >= optimum  # the extended greedy 1/2 guarantee


def test_float_values():
    dumpster = KnapsackDumpster(values=np.array([1.5, 2.5, 0.5]), weights=[1, 2, 1], capacity=2)
    result = pick(dumpster)
    assert dumpster.is_feasible(result.best_solution)
