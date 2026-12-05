import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from trashtruck import (
    Dumpster,
    DynamicProgrammingKnapsack,
    KnapsackDumpster,
    Status,
    TerminationReason,
    TrashCompactor,
    compact,
    haul,
)
from trashtruck.exceptions import ProblemTooLarge, TrashTruckError
from trashtruck.trash_compactor import DEFAULT_MAX_CELLS


def test_result_fields(small_knapsack):
    result = compact(small_knapsack)
    assert result.algorithm == "Dynamic Programming Knapsack"
    assert result.status is Status.OPTIMAL
    assert result.evaluations is None  # table operations are not objective evaluations
    assert result.iterations is None and result.seed is None
    assert result.termination_reason is TerminationReason.COMPLETED
    assert result.best_solution == (1, 1, 1, 0) and result.best_objective == 60.0


def test_known_optimum(textbook_knapsack):
    result = compact(textbook_knapsack)
    assert result.best_solution == (0, 1, 1) and result.best_objective == 220.0


def test_known_optimum_larger():
    # Ten items, capacity 165: optimum 309 from items 0, 1, 2, 3, 5 (weight exactly 165).
    # Brute force confirms the value independently below.
    dumpster = KnapsackDumpster(
        values=[92, 57, 49, 68, 60, 43, 67, 84, 87, 72],
        weights=[23, 31, 29, 44, 53, 38, 63, 85, 89, 82],
        capacity=165,
    )
    result = compact(dumpster)
    assert result.best_objective == 309.0
    assert dumpster.selected_items(result.best_solution) == (0, 1, 2, 3, 5)
    assert dumpster.total_weight(result.best_solution) <= 165
    assert haul(dumpster).best_objective == 309.0


def test_zero_capacity():
    result = compact(KnapsackDumpster(values=[3, 4], weights=[1, 2], capacity=0))
    assert result.best_solution == (0, 0) and result.best_objective == 0.0
    assert result.status is Status.OPTIMAL


def test_all_items_fit():
    result = compact(KnapsackDumpster(values=[1, 2, 3], weights=[2, 2, 2], capacity=100))
    assert result.best_solution == (1, 1, 1)


def test_no_items_fit():
    result = compact(KnapsackDumpster(values=[9, 9], weights=[5, 6], capacity=4))
    assert result.best_solution == (0, 0) and result.status is Status.OPTIMAL


def test_duplicates():
    result = compact(KnapsackDumpster(values=[5, 5, 5], weights=[3, 3, 3], capacity=6))
    assert result.best_objective == 10.0 and sum(result.best_solution) == 2


def test_float_values():
    dumpster = KnapsackDumpster(values=[0.5, 1.25, 2.0], weights=[1, 1, 2], capacity=2)
    assert compact(dumpster).best_objective == 2.0


def test_huge_capacity_is_capped_at_total_weight():
    dumpster = KnapsackDumpster(values=[1, 2], weights=[3, 4], capacity=10**15)
    assert compact(dumpster).best_solution == (1, 1)


def test_safety_limit_rejects_before_allocating():
    dumpster = KnapsackDumpster(values=[1, 2, 3], weights=[10**6, 10**6, 10**6], capacity=2 * 10**6)
    with pytest.raises(ProblemTooLarge, match="max_cells"):
        compact(dumpster, max_cells=1000)
    assert issubclass(ProblemTooLarge, TrashTruckError) and issubclass(ProblemTooLarge, ValueError)


def test_default_limit():
    assert TrashCompactor().max_cells == DEFAULT_MAX_CELLS == 50_000_000
    dumpster = KnapsackDumpster(values=[1] * 100, weights=[10**6] * 100, capacity=10**6)
    with pytest.raises(ProblemTooLarge):
        compact(dumpster)


def test_limit_boundary_is_inclusive():
    dumpster = KnapsackDumpster(values=[1, 1], weights=[2, 3], capacity=4)  # 2 x 5 cells
    assert compact(dumpster, max_cells=10).status is Status.OPTIMAL
    with pytest.raises(ProblemTooLarge):
        compact(dumpster, max_cells=9)


@pytest.mark.parametrize("max_cells, error", [(0, ValueError), (1.5, TypeError), (True, TypeError)])
def test_invalid_limit(max_cells, error):
    with pytest.raises(error):
        TrashCompactor(max_cells)


def test_requires_knapsack():
    with pytest.raises(TypeError, match="KnapsackDumpster"):
        compact(Dumpster(dimensions=2, objective=sum, direction="maximize"))


def test_themed_and_descriptive_share_implementation(textbook_knapsack):
    assert DynamicProgrammingKnapsack is TrashCompactor
    assert DynamicProgrammingKnapsack().solve(textbook_knapsack).best_solution == compact(
        textbook_knapsack
    ).best_solution


@st.composite
def knapsacks(draw):
    n = draw(st.integers(1, 12))
    values = draw(st.lists(st.integers(0, 60), min_size=n, max_size=n))
    weights = draw(st.lists(st.integers(1, 25), min_size=n, max_size=n))
    capacity = draw(st.integers(0, sum(weights) + 3))
    return KnapsackDumpster(values=values, weights=weights, capacity=capacity)


@settings(max_examples=200, deadline=None)
@given(knapsacks())
def test_agrees_with_brute_force(dumpster):
    exact = compact(dumpster)
    enumerated = haul(dumpster)
    assert exact.best_objective == enumerated.best_objective
    assert dumpster.is_feasible(exact.best_solution)
    assert exact.best_objective == dumpster.total_value(exact.best_solution)  # reconstruction matches value
