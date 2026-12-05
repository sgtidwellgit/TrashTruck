"""Small private helpers shared by the algorithm modules."""

from __future__ import annotations

import math
import secrets
from typing import Any

import numpy as np

from trashtruck.dumpster import KnapsackDumpster
from trashtruck.sorting_station import SortingStation
from trashtruck.weigh_station import Status, TerminationReason, WeighStation


def check_int(name: str, value: Any, minimum: int) -> int:
    """Return ``value`` as an ``int`` after checking its type and lower bound."""
    if isinstance(value, bool) or not isinstance(value, (int, np.integer)):
        raise TypeError(f"{name} must be an integer, got {type(value).__name__}.")
    if value < minimum:
        raise ValueError(f"{name} must be at least {minimum}, got {value}.")
    return int(value)


def check_optional_int(name: str, value: Any, minimum: int) -> int | None:
    return None if value is None else check_int(name, value, minimum)


def check_probability(name: str, value: Any) -> float:
    """Return ``value`` as a ``float`` after checking it lies in [0, 1]."""
    if isinstance(value, bool) or not isinstance(value, (int, float, np.integer, np.floating)):
        raise TypeError(f"{name} must be a number, got {type(value).__name__}.")
    if not 0.0 <= float(value) <= 1.0:
        raise ValueError(f"{name} must be between 0 and 1, got {value}.")
    return float(value)


def check_real(name: str, value: Any, minimum: float, *, inclusive: bool = True) -> float:
    """Return ``value`` as a finite ``float`` after checking its type and lower bound.

    With ``inclusive=False`` the value must be strictly greater than ``minimum``.
    """
    if isinstance(value, bool) or not isinstance(value, (int, float, np.integer, np.floating)):
        raise TypeError(f"{name} must be a number, got {type(value).__name__}.")
    number = float(value)
    if not math.isfinite(number):
        raise ValueError(f"{name} must be finite, got {value}.")
    if number < minimum or (not inclusive and number == minimum):
        relation = "at least" if inclusive else "greater than"
        raise ValueError(f"{name} must be {relation} {minimum}, got {value}.")
    return number


def check_seed(seed: Any) -> int | None:
    if seed is None:
        return None
    return check_int("seed", seed, 0)


def resolve_seed(seed: int | None) -> int:
    """Return the seed to use: the given one, or a fresh one from the OS.

    A fresh seed is drawn with :mod:`secrets`, never from global random
    state, and is reported in the result so the run can be repeated.
    """
    return secrets.randbits(63) if seed is None else seed


def result_from_station(
    algorithm: str,
    station: SortingStation,
    iterations: int | None,
    execution_time: float,
    seed: int | None,
    termination_reason: TerminationReason,
) -> WeighStation:
    """Build a heuristic result (never ``OPTIMAL``) from a station's best record.

    ``tolist`` turns a binary candidate into Python ``int`` values and a
    continuous one into Python ``float`` values.
    """
    best = station.best_solution
    return WeighStation(
        algorithm=algorithm,
        best_solution=None if best is None else tuple(best.tolist()),
        best_objective=station.best_objective,
        is_feasible=best is not None,
        status=Status.NO_SOLUTION if best is None else Status.FEASIBLE,
        evaluations=station.evaluations,
        iterations=iterations,
        execution_time=execution_time,
        seed=seed,
        termination_reason=termination_reason,
    )


def require_knapsack(problem: Any, algorithm: str) -> None:
    """Raise ``TypeError`` unless ``problem`` is a 0/1 Knapsack problem."""
    if not isinstance(problem, KnapsackDumpster):
        raise TypeError(
            f"{algorithm} needs a KnapsackDumpster (0/1 Knapsack problem), got {type(problem).__name__}."
        )


def knapsack_result(
    algorithm: str,
    problem: KnapsackDumpster,
    selection: np.ndarray,
    status: Status,
    evaluations: int | None,
    execution_time: float,
) -> WeighStation:
    """Build a result for a deterministic Knapsack solver from its chosen selection."""
    bag = selection.astype(np.int8)
    if not problem.is_feasible(bag):  # a solver bug, never user error
        raise AssertionError(f"{algorithm} produced an overweight selection.")
    return WeighStation(
        algorithm=algorithm,
        best_solution=tuple(int(bit) for bit in bag),
        best_objective=problem.total_value(bag),
        is_feasible=True,
        status=status,
        evaluations=evaluations,
        iterations=None,
        execution_time=execution_time,
        seed=None,
        termination_reason=TerminationReason.COMPLETED,
    )
