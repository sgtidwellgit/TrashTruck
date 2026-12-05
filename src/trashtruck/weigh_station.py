"""Weigh Station — standardized optimization results.

Every TrashTruck algorithm returns a :class:`WeighStation` (alias
:class:`OptimizationResult`), so results from heuristic, greedy, and exact
solvers can be read and compared the same way.

A metric that does not apply to an algorithm is ``None``, never an invented
equivalent. For example, the dynamic programming solver reports
``evaluations=None`` because filling its table is not the same thing as
evaluating the objective function.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from enum import Enum
from typing import Any

__all__ = [
    "Status",
    "TerminationReason",
    "WeighStation",
    "OptimizationResult",
]


class Status(str, Enum):
    """What is known about the returned solution.

    * ``OPTIMAL`` — the solution is mathematically proven optimal. Only an
      exact solver that finished its computation reports this.
    * ``FEASIBLE`` — a feasible solution was found, with no proof that it is
      optimal. A heuristic reports this even if its answer happens to equal
      the optimum, because matching a value is not a proof.
    * ``NO_SOLUTION`` — no feasible solution was found.
    """

    OPTIMAL = "OPTIMAL"
    FEASIBLE = "FEASIBLE"
    NO_SOLUTION = "NO_SOLUTION"

    def __str__(self) -> str:
        return self.value


class TerminationReason(str, Enum):
    """Why an algorithm stopped.

    * ``COMPLETED`` — the algorithm ran to its natural end (an exact solver
      finished, or the greedy construction finished).
    * ``GENERATION_LIMIT`` — the configured number of generations ran
      (Genetic Algorithm).
    * ``ITERATION_LIMIT`` — the configured number of iterations ran
      (Particle Swarm Optimization).
    * ``EVALUATION_BUDGET`` — the objective evaluation budget ran out.
    """

    COMPLETED = "COMPLETED"
    GENERATION_LIMIT = "GENERATION_LIMIT"
    ITERATION_LIMIT = "ITERATION_LIMIT"
    EVALUATION_BUDGET = "EVALUATION_BUDGET"

    def __str__(self) -> str:
        return self.value


@dataclass(frozen=True)
class WeighStation:
    """The result of one optimization run (``OptimizationResult``).

    Attributes:
        algorithm: Technical name of the algorithm, e.g. ``"Genetic Algorithm"``.
        best_solution: The best feasible candidate found, or ``None`` if no
            feasible candidate was found. For a binary problem it is a tuple
            of 0/1 integers; for a continuous problem, a tuple of floats.
        best_objective: Objective value of ``best_solution``, or ``None``.
        is_feasible: Whether a feasible solution was found.
        status: A :class:`Status`.
        evaluations: Objective evaluations performed, or ``None`` where the
            algorithm does not evaluate the objective function.
        iterations: Generations or iterations completed, or ``None`` where not
            applicable.
        execution_time: Wall-clock time of the run in seconds.
        seed: The random seed used, or ``None`` for deterministic algorithms.
            When a stochastic algorithm was given no seed, this is the seed it
            drew, so the run can be repeated.
        termination_reason: A :class:`TerminationReason`.
    """

    algorithm: str
    best_solution: tuple[int, ...] | tuple[float, ...] | None
    best_objective: float | None
    is_feasible: bool
    status: Status
    evaluations: int | None
    iterations: int | None
    execution_time: float
    seed: int | None
    termination_reason: TerminationReason

    def __post_init__(self) -> None:
        if not isinstance(self.status, Status):
            raise TypeError("status must be a Status.")
        if not isinstance(self.termination_reason, TerminationReason):
            raise TypeError("termination_reason must be a TerminationReason.")
        has_solution = self.best_solution is not None
        if has_solution != (self.best_objective is not None):
            raise ValueError("best_solution and best_objective must both be set or both be None.")
        if has_solution != self.is_feasible:
            raise ValueError("is_feasible must be True exactly when a solution is present.")
        if (self.status is Status.NO_SOLUTION) == has_solution:
            raise ValueError("status must be NO_SOLUTION exactly when no solution is present.")
        if self.best_objective is not None and not math.isfinite(self.best_objective):
            raise ValueError("best_objective must be finite.")
        if self.execution_time < 0:
            raise ValueError("execution_time must be >= 0.")
        for name in ("evaluations", "iterations"):
            metric = getattr(self, name)
            if metric is not None and metric < 0:
                raise ValueError(f"{name} must be >= 0 or None.")

    def to_dict(self) -> dict[str, Any]:
        """Return the result as a dictionary of JSON-compatible values.

        Enums become their string values and the solution becomes a list of
        integers or floats (or ``None``). The output can be passed to ``json.dumps``.
        """
        return {
            "algorithm": self.algorithm,
            "best_solution": None if self.best_solution is None else list(self.best_solution),
            "best_objective": self.best_objective,
            "is_feasible": self.is_feasible,
            "status": self.status.value,
            "evaluations": self.evaluations,
            "iterations": self.iterations,
            "execution_time": self.execution_time,
            "seed": self.seed,
            "termination_reason": self.termination_reason.value,
        }


OptimizationResult = WeighStation
"""Descriptive alias of :class:`WeighStation`."""
