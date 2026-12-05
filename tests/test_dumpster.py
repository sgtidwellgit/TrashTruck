import math

import numpy as np
import pytest

from trashtruck import BinaryOptimizationProblem, Dumpster, KnapsackDumpster, KnapsackProblem
from trashtruck.exceptions import ObjectiveError, TrashTruckError


def count_ones(bag):
    return int(bag.sum())


class TestDumpsterConstruction:
    def test_valid_problem(self):
        dumpster = Dumpster(dimensions=4, objective=count_ones, direction="minimize")
        assert dumpster.dimensions == 4
        assert dumpster.direction == "minimize"
        assert not dumpster.has_repair
        assert "dimensions=4" in repr(dumpster)

    def test_descriptive_alias_is_same_class(self):
        assert BinaryOptimizationProblem is Dumpster

    @pytest.mark.parametrize("dimensions", [0, -1])
    def test_rejects_non_positive_dimensions(self, dimensions):
        with pytest.raises(ValueError):
            Dumpster(dimensions=dimensions, objective=count_ones, direction="maximize")

    @pytest.mark.parametrize("dimensions", [2.0, "3", True, None])
    def test_rejects_non_integer_dimensions(self, dimensions):
        with pytest.raises(TypeError):
            Dumpster(dimensions=dimensions, objective=count_ones, direction="maximize")

    @pytest.mark.parametrize("direction", ["max", "MAXIMIZE", "", None])
    def test_rejects_bad_direction(self, direction):
        with pytest.raises(ValueError, match="direction"):
            Dumpster(dimensions=3, objective=count_ones, direction=direction)

    def test_rejects_non_callables(self):
        with pytest.raises(TypeError):
            Dumpster(dimensions=3, objective=42, direction="maximize")
        with pytest.raises(TypeError):
            Dumpster(dimensions=3, objective=count_ones, direction="maximize", feasibility=1)
        with pytest.raises(TypeError):
            Dumpster(dimensions=3, objective=count_ones, direction="maximize", repair="no")


class TestDumpsterEvaluation:
    def test_objective_minimize_and_maximize(self):
        for direction in ("minimize", "maximize"):
            dumpster = Dumpster(dimensions=3, objective=count_ones, direction=direction)
            assert dumpster.objective([1, 0, 1]) == 2.0

    def test_objective_receives_read_only_int8_array(self):
        seen = []

        def objective(bag):
            seen.append(bag)
            return 0

        Dumpster(dimensions=2, objective=objective, direction="maximize").objective([1, 0])
        assert seen[0].dtype == np.int8
        with pytest.raises(ValueError):
            seen[0][0] = 0

    def test_objective_exception_is_wrapped(self):
        def broken(bag):
            raise ZeroDivisionError("boom")

        dumpster = Dumpster(dimensions=2, objective=broken, direction="maximize")
        with pytest.raises(ObjectiveError, match="ZeroDivisionError") as caught:
            dumpster.objective([0, 1])
        assert isinstance(caught.value.__cause__, ZeroDivisionError)
        assert isinstance(caught.value, TrashTruckError)

    @pytest.mark.parametrize("bad", [math.nan, math.inf, -math.inf, np.float64("nan")])
    def test_non_finite_objective_rejected(self, bad):
        dumpster = Dumpster(dimensions=2, objective=lambda bag: bad, direction="maximize")
        with pytest.raises(ObjectiveError, match="finite"):
            dumpster.objective([0, 1])

    @pytest.mark.parametrize("bad", ["3", None, True, [1], 1 + 2j])
    def test_non_real_objective_rejected(self, bad):
        dumpster = Dumpster(dimensions=2, objective=lambda bag: bad, direction="maximize")
        with pytest.raises(ObjectiveError, match="real number"):
            dumpster.objective([0, 1])

    def test_numpy_scalar_objective_accepted(self):
        dumpster = Dumpster(dimensions=3, objective=lambda bag: np.int64(bag.sum()), direction="maximize")
        assert dumpster.objective([1, 1, 0]) == 2.0

    def test_invalid_candidate_rejected(self):
        dumpster = Dumpster(dimensions=3, objective=count_ones, direction="maximize")
        with pytest.raises(ValueError):
            dumpster.objective([1, 0])
        with pytest.raises(ValueError):
            dumpster.objective([1, 0, 2])

    def test_feasibility_defaults_to_true(self):
        assert Dumpster(dimensions=2, objective=count_ones, direction="maximize").is_feasible([1, 1])

    def test_feasibility_function(self):
        dumpster = Dumpster(
            dimensions=3, objective=count_ones, direction="maximize", feasibility=lambda bag: bag.sum() <= 1
        )
        assert dumpster.is_feasible([1, 0, 0])
        assert not dumpster.is_feasible([1, 1, 0])

    def test_feasibility_must_return_bool(self):
        dumpster = Dumpster(dimensions=2, objective=count_ones, direction="maximize", feasibility=lambda bag: 1)
        with pytest.raises(ObjectiveError, match="bool"):
            dumpster.is_feasible([1, 0])

    def test_feasibility_exception_is_wrapped(self):
        dumpster = Dumpster(
            dimensions=2, objective=count_ones, direction="maximize", feasibility=lambda bag: 1 / 0
        )
        with pytest.raises(ObjectiveError):
            dumpster.is_feasible([1, 0])

    def test_repair(self):
        dumpster = Dumpster(
            dimensions=3, objective=count_ones, direction="maximize", repair=lambda bag: [0, 0, bag[2]]
        )
        assert dumpster.has_repair
        assert dumpster.repair([1, 1, 1]).tolist() == [0, 0, 1]

    def test_repair_without_function_returns_copy(self):
        dumpster = Dumpster(dimensions=2, objective=count_ones, direction="maximize")
        assert dumpster.repair([1, 0]).tolist() == [1, 0]

    @pytest.mark.parametrize("bad", [lambda bag: [1, 0], lambda bag: [2, 0, 0], lambda bag: None])
    def test_invalid_repair_output_rejected(self, bad):
        dumpster = Dumpster(dimensions=3, objective=count_ones, direction="maximize", repair=bad)
        with pytest.raises(ObjectiveError, match="repair"):
            dumpster.repair([1, 1, 1])

    def test_repair_exception_is_wrapped(self):
        dumpster = Dumpster(dimensions=2, objective=count_ones, direction="maximize", repair=lambda bag: 1 / 0)
        with pytest.raises(ObjectiveError):
            dumpster.repair([1, 1])


class TestKnapsackConstruction:
    def test_valid(self, small_knapsack):
        assert small_knapsack.n_items == small_knapsack.dimensions == 4
        assert small_knapsack.capacity == 30
        assert small_knapsack.direction == "maximize"
        assert small_knapsack.has_repair
        assert small_knapsack.values.dtype == np.int64
        assert "capacity=30" in repr(small_knapsack)

    def test_descriptive_alias_is_same_class(self):
        assert KnapsackProblem is KnapsackDumpster
        assert issubclass(KnapsackDumpster, Dumpster)

    def test_float_values_allowed(self):
        dumpster = KnapsackDumpster(values=[1.5, 2.25], weights=[1, 2], capacity=2)
        assert dumpster.values.dtype == np.float64

    def test_arrays_are_read_only_copies(self):
        values = np.array([1, 2, 3])
        dumpster = KnapsackDumpster(values=values, weights=[1, 1, 1], capacity=2)
        values[0] = 99
        assert dumpster.values[0] == 1
        with pytest.raises(ValueError):
            dumpster.values[0] = 5
        with pytest.raises(ValueError):
            dumpster.weights[0] = 5

    def test_mismatched_lengths(self):
        with pytest.raises(ValueError, match="same length"):
            KnapsackDumpster(values=[1, 2, 3], weights=[1, 2], capacity=3)

    @pytest.mark.parametrize("values, weights", [([], []), ([1], []), ([], [1])])
    def test_empty_inputs(self, values, weights):
        with pytest.raises(ValueError, match="at least one"):
            KnapsackDumpster(values=values, weights=weights, capacity=3)

    @pytest.mark.parametrize("values", [[-1, 2], [np.nan, 1], [np.inf, 1]])
    def test_invalid_values(self, values):
        with pytest.raises(ValueError):
            KnapsackDumpster(values=values, weights=[1, 1], capacity=1)

    @pytest.mark.parametrize("values", ["12", [True, False], ["a", "b"], [[1, 2]]])
    def test_malformed_values(self, values):
        with pytest.raises((TypeError, ValueError)):
            KnapsackDumpster(values=values, weights=[1, 1], capacity=1)

    @pytest.mark.parametrize("weights", [[0, 1], [-2, 1]])
    def test_non_positive_weights(self, weights):
        with pytest.raises(ValueError, match=">= 1"):
            KnapsackDumpster(values=[1, 1], weights=weights, capacity=1)

    @pytest.mark.parametrize("weights", [[1.5, 2], [1.0, 2.0], [True, True]])
    def test_non_integer_weights(self, weights):
        with pytest.raises(TypeError):
            KnapsackDumpster(values=[1, 1], weights=weights, capacity=1)

    def test_huge_weights_rejected(self):
        with pytest.raises(ValueError, match="2\\*\\*62"):
            KnapsackDumpster(values=[1, 1], weights=[2**61, 2**61], capacity=1)

    def test_huge_values_rejected(self):
        with pytest.raises(ValueError, match="2\\*\\*62"):
            KnapsackDumpster(values=[2**61, 2**61], weights=[1, 1], capacity=1)

    @pytest.mark.parametrize("capacity", [-1, -100])
    def test_negative_capacity(self, capacity):
        with pytest.raises(ValueError, match="capacity"):
            KnapsackDumpster(values=[1], weights=[1], capacity=capacity)

    @pytest.mark.parametrize("capacity", [1.5, 2.0, "3", None, True])
    def test_non_integer_capacity(self, capacity):
        with pytest.raises(TypeError, match="capacity"):
            KnapsackDumpster(values=[1], weights=[1], capacity=capacity)

    def test_zero_capacity_allowed(self):
        assert KnapsackDumpster(values=[1], weights=[1], capacity=0).capacity == 0

    def test_repair_flag_must_be_bool(self):
        with pytest.raises(TypeError):
            KnapsackDumpster(values=[1], weights=[1], capacity=1, repair="yes")


class TestKnapsackEvaluation:
    def test_totals_and_selection(self, small_knapsack):
        candidate = [1, 0, 1, 0]
        assert small_knapsack.total_weight(candidate) == 20
        assert small_knapsack.total_value(candidate) == 40.0
        assert small_knapsack.objective(candidate) == 40.0
        assert small_knapsack.selected_items(candidate) == (0, 2)

    def test_feasibility_boundary(self, small_knapsack):
        assert small_knapsack.is_feasible([1, 1, 1, 0])  # weight 30 == capacity
        assert not small_knapsack.is_feasible([1, 1, 1, 1])  # weight 50

    def test_objective_defined_for_infeasible(self, small_knapsack):
        assert small_knapsack.objective([1, 1, 1, 1]) == 100.0

    def test_invalid_candidate(self, small_knapsack):
        with pytest.raises(ValueError):
            small_knapsack.total_weight([1, 0])
        with pytest.raises(ValueError):
            small_knapsack.selected_items([1, 0, 3, 0])

    def test_repair_drops_lowest_ratio_until_feasible(self):
        # Ratios: 1.0, 3.0, 2.0. Capacity 4 with everything selected (weight 6):
        # drop item 0 (ratio 1) -> weight 5, still over; drop item 2 (ratio 2) -> weight 3.
        dumpster = KnapsackDumpster(values=[1, 6, 4], weights=[1, 2, 2], capacity=4)
        repaired = dumpster.repair([1, 1, 1])
        assert repaired.tolist() == [0, 1, 1]
        assert dumpster.is_feasible(repaired)

    def test_repair_leaves_feasible_candidates_alone(self, small_knapsack):
        assert small_knapsack.repair([0, 1, 0, 1]).tolist() == [0, 1, 0, 1]

    def test_repair_always_feasible(self):
        rng = np.random.default_rng(5)
        for _ in range(50):
            n = int(rng.integers(1, 12))
            dumpster = KnapsackDumpster(
                values=rng.integers(0, 20, n), weights=rng.integers(1, 10, n), capacity=int(rng.integers(0, 30))
            )
            assert dumpster.is_feasible(dumpster.repair(rng.integers(0, 2, n)))

    def test_repair_disabled(self, small_knapsack):
        dumpster = KnapsackDumpster(values=[1, 2], weights=[3, 3], capacity=3, repair=False)
        assert not dumpster.has_repair
        assert dumpster.repair([1, 1]).tolist() == [1, 1]
