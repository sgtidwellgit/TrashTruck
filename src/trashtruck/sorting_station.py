"""Sorting Station — objective evaluation, counting, and budget enforcement.

The :class:`SortingStation` sits between an algorithm and a problem, binary
(:class:`~trashtruck.Dumpster`) or continuous
(:class:`~trashtruck.SludgeTank`). Every
candidate an algorithm wants scored goes through :meth:`SortingStation.evaluate`,
which:

1. validates the candidate,
2. applies the problem's repair function, if it has one,
3. checks feasibility,
4. calls the objective function and checks that the value is finite,
5. counts the call against the evaluation budget, and
6. remembers the best feasible candidate seen so far.

One call of ``evaluate`` is exactly one objective evaluation. The count is
kept here, by the framework, rather than estimated from generation counts.
The objective is called for infeasible candidates too, so every candidate an
algorithm proposes costs one evaluation; repair and feasibility checks are
not counted separately.
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any, NamedTuple

import numpy as np
import numpy.typing as npt

from trashtruck._problem import FunctionProblem
from trashtruck.dumpster import Dumpster
from trashtruck.exceptions import EvaluationBudgetExhausted
from trashtruck.sludge_tank import Sludge, SludgeTank
from trashtruck.trash_bag import TrashBag

__all__ = ["Evaluation", "SortingStation", "ObjectiveEvaluator"]


class Evaluation(NamedTuple):
    """The outcome of evaluating one candidate.

    Attributes:
        candidate: The candidate actually evaluated (after any repair): a
            :data:`~trashtruck.TrashBag` for a binary problem or a
            :data:`~trashtruck.Sludge` for a continuous one.
        objective: Its objective value.
        feasible: Whether it satisfies the problem's constraints.
    """

    candidate: TrashBag | Sludge
    objective: float
    feasible: bool


class SortingStation:
    """Evaluates candidates against a problem and enforces an evaluation budget.

    A new station is created for every optimization run, so counts and the
    best-so-far record never leak between runs.

    Args:
        problem: The :class:`~trashtruck.Dumpster` or
            :class:`~trashtruck.SludgeTank` to evaluate against.
        max_evaluations: Maximum number of objective evaluations, or ``None``
            for no limit.
        apply_repair: Whether to pass candidates through the problem's repair
            function before evaluation (has no effect if the problem defines
            no repair).
    """

    def __init__(self, problem: Dumpster | SludgeTank, max_evaluations: int | None = None, apply_repair: bool = True) -> None:
        if not isinstance(problem, FunctionProblem):
            raise TypeError(f"problem must be a Dumpster or SludgeTank, got {type(problem).__name__}.")
        if max_evaluations is not None:
            if isinstance(max_evaluations, bool) or not isinstance(max_evaluations, (int, np.integer)):
                raise TypeError("max_evaluations must be an integer or None.")
            if max_evaluations < 1:
                raise ValueError(f"max_evaluations must be at least 1, got {max_evaluations}.")
            max_evaluations = int(max_evaluations)
        self._problem = problem
        self._max_evaluations = max_evaluations
        self._apply_repair = apply_repair
        self._evaluations = 0
        self._best_solution: TrashBag | Sludge | None = None
        self._best_objective: float | None = None

    @property
    def problem(self) -> Dumpster | SludgeTank:
        """The problem being evaluated."""
        return self._problem

    @property
    def evaluations(self) -> int:
        """Objective evaluations performed so far."""
        return self._evaluations

    @property
    def max_evaluations(self) -> int | None:
        """The evaluation budget, or ``None`` if unlimited."""
        return self._max_evaluations

    @property
    def remaining(self) -> int | None:
        """Evaluations left in the budget, or ``None`` if unlimited."""
        if self._max_evaluations is None:
            return None
        return self._max_evaluations - self._evaluations

    @property
    def exhausted(self) -> bool:
        """Whether the evaluation budget has run out."""
        return self._max_evaluations is not None and self._evaluations >= self._max_evaluations

    @property
    def best_solution(self) -> TrashBag | Sludge | None:
        """Copy of the best feasible candidate evaluated so far, or ``None``."""
        return None if self._best_solution is None else self._best_solution.copy()

    @property
    def best_objective(self) -> float | None:
        """Objective value of :attr:`best_solution`, or ``None``."""
        return self._best_objective

    def is_better(self, first: float, second: float) -> bool:
        """Whether objective value ``first`` is strictly better than ``second``."""
        if self._problem.direction == "maximize":
            return first > second
        return first < second

    def evaluate(self, candidate: Sequence[Any] | npt.ArrayLike) -> Evaluation:
        """Evaluate one candidate and count it against the budget.

        Raises:
            EvaluationBudgetExhausted: If the budget has already run out.
            TypeError, ValueError: If the candidate is not valid for the problem.
            ObjectiveError: If a problem function fails.
        """
        if self.exhausted:
            raise EvaluationBudgetExhausted(f"The evaluation budget of {self._max_evaluations} is exhausted.")
        checked = self._problem.validate(candidate)
        if self._apply_repair and self._problem.has_repair:
            checked = self._problem._repair_of(checked)
        feasible = self._problem._feasible_of(checked)
        objective = self._problem._objective_of(checked)
        self._evaluations += 1
        if feasible and (self._best_objective is None or self.is_better(objective, self._best_objective)):
            self._best_solution = checked.copy()
            self._best_objective = objective
        return Evaluation(checked, objective, feasible)


ObjectiveEvaluator = SortingStation
"""Descriptive alias of :class:`SortingStation`."""
