import math

import numpy as np
import pytest

from trashtruck import Dumpster, ObjectiveEvaluator, SludgeTank, SortingStation
from trashtruck.exceptions import EvaluationBudgetExhausted, ObjectiveError


def make(direction="maximize", **kwargs):
    return Dumpster(dimensions=3, objective=lambda bag: int(bag.sum()), direction=direction, **kwargs)


class TestConstruction:
    def test_alias(self):
        assert ObjectiveEvaluator is SortingStation

    def test_rejects_non_problem(self):
        with pytest.raises(TypeError):
            SortingStation("not a problem")

    @pytest.mark.parametrize("budget", [0, -1])
    def test_rejects_non_positive_budget(self, budget):
        with pytest.raises(ValueError):
            SortingStation(make(), budget)

    @pytest.mark.parametrize("budget", [1.5, "3", True])
    def test_rejects_non_integer_budget(self, budget):
        with pytest.raises(TypeError):
            SortingStation(make(), budget)

    def test_initial_state(self):
        station = SortingStation(make(), 5)
        assert station.evaluations == 0
        assert station.remaining == 5
        assert station.max_evaluations == 5
        assert not station.exhausted
        assert station.best_solution is None and station.best_objective is None


class TestEvaluation:
    def test_objective_and_feasibility(self):
        station = SortingStation(make(feasibility=lambda bag: bag[0] == 0))
        evaluation = station.evaluate([1, 1, 0])
        assert evaluation.objective == 2.0
        assert evaluation.feasible is False
        assert evaluation.candidate.tolist() == [1, 1, 0]

    def test_counts_every_evaluation_including_infeasible(self):
        station = SortingStation(make(feasibility=lambda bag: False))
        for _ in range(4):
            station.evaluate([0, 1, 0])
        assert station.evaluations == 4
        assert station.remaining is None

    def test_budget_enforced(self):
        station = SortingStation(make(), 2)
        station.evaluate([0, 0, 1])
        station.evaluate([0, 1, 1])
        assert station.exhausted and station.remaining == 0
        with pytest.raises(EvaluationBudgetExhausted):
            station.evaluate([1, 1, 1])
        assert station.evaluations == 2

    def test_tracks_best_when_maximizing(self):
        station = SortingStation(make("maximize"))
        for candidate in ([0, 0, 1], [1, 1, 1], [1, 0, 0]):
            station.evaluate(candidate)
        assert station.best_objective == 3.0
        assert station.best_solution.tolist() == [1, 1, 1]

    def test_tracks_best_when_minimizing(self):
        station = SortingStation(make("minimize"))
        for candidate in ([0, 1, 1], [0, 0, 1], [1, 1, 1]):
            station.evaluate(candidate)
        assert station.best_objective == 1.0
        assert station.best_solution.tolist() == [0, 0, 1]

    def test_ties_keep_first_found(self):
        station = SortingStation(make())
        station.evaluate([1, 0, 0])
        station.evaluate([0, 1, 0])
        assert station.best_solution.tolist() == [1, 0, 0]

    def test_best_ignores_infeasible(self):
        station = SortingStation(make(feasibility=lambda bag: bag.sum() < 2))
        station.evaluate([1, 1, 1])
        assert station.best_solution is None
        station.evaluate([0, 1, 0])
        station.evaluate([1, 1, 0])
        assert station.best_objective == 1.0

    def test_best_solution_is_a_copy(self):
        station = SortingStation(make())
        station.evaluate([1, 0, 1])
        station.best_solution[0] = 0
        assert station.best_solution.tolist() == [1, 0, 1]

    def test_is_better(self):
        assert SortingStation(make("maximize")).is_better(2, 1)
        assert SortingStation(make("minimize")).is_better(1, 2)
        assert not SortingStation(make("minimize")).is_better(1, 1)


class TestRepair:
    def test_repair_applied_and_returned(self):
        station = SortingStation(make(repair=lambda bag: [0, 0, 0]))
        evaluation = station.evaluate([1, 1, 1])
        assert evaluation.candidate.tolist() == [0, 0, 0]
        assert evaluation.objective == 0.0
        assert station.evaluations == 1

    def test_repair_can_be_turned_off(self):
        station = SortingStation(make(repair=lambda bag: [0, 0, 0]), apply_repair=False)
        assert station.evaluate([1, 1, 1]).objective == 3.0

    def test_knapsack_repair_makes_candidates_feasible(self, small_knapsack):
        evaluation = SortingStation(small_knapsack).evaluate([1, 1, 1, 1])
        assert evaluation.feasible
        assert small_knapsack.total_weight(evaluation.candidate) <= small_knapsack.capacity


class TestFailures:
    @pytest.mark.parametrize("bad", [math.nan, math.inf])
    def test_non_finite_objective(self, bad):
        station = SortingStation(Dumpster(dimensions=2, objective=lambda bag: bad, direction="maximize"))
        with pytest.raises(ObjectiveError):
            station.evaluate([0, 1])
        assert station.evaluations == 0

    def test_objective_exception(self):
        def broken(bag):
            raise RuntimeError("nope")

        station = SortingStation(Dumpster(dimensions=2, objective=broken, direction="maximize"))
        with pytest.raises(ObjectiveError, match="nope"):
            station.evaluate([0, 1])

    def test_invalid_candidate(self):
        with pytest.raises(ValueError):
            SortingStation(make()).evaluate([0, 1])


class TestContinuousProblems:
    def tank(self, **kwargs):
        return SludgeTank([-1.0, -1.0], [1.0, 1.0], lambda x: float((x**2).sum()), "minimize", **kwargs)

    def test_evaluates_continuous_candidates(self):
        station = SortingStation(self.tank(), 3)
        evaluation = station.evaluate([0.5, -0.5])
        assert evaluation.candidate.dtype == np.float64
        assert evaluation.objective == 0.5 and evaluation.feasible
        station.evaluate([0.1, 0.0])
        station.evaluate([1.0, 1.0])
        assert station.best_objective == pytest.approx(0.01)
        assert station.best_solution.tolist() == [0.1, 0.0]
        assert station.exhausted

    def test_out_of_bounds_candidate_rejected_without_counting(self):
        station = SortingStation(self.tank())
        with pytest.raises(ValueError):
            station.evaluate([2.0, 0.0])
        assert station.evaluations == 0

    def test_continuous_repair_applied(self):
        station = SortingStation(self.tank(repair=lambda x: np.clip(x, 0.0, 1.0)))
        assert station.evaluate([-0.5, 0.5]).candidate.tolist() == [0.0, 0.5]
