"""Private base class for problems built from functions the developer supplies.

:class:`~trashtruck.Dumpster` (binary) and :class:`~trashtruck.SludgeTank`
(continuous) share everything except what a valid candidate looks like:
storing the objective, feasibility and repair functions, calling them
safely, and wrapping their failures in :class:`ObjectiveError`. That shared
part lives here once. Each subclass supplies :meth:`FunctionProblem.validate`.

This module is private. Algorithms still check for the public subclass they
support, so a binary algorithm never accepts a continuous problem by
accident.
"""

from __future__ import annotations

import math
import numbers
from collections.abc import Callable, Sequence
from typing import Any, Literal

import numpy as np
import numpy.typing as npt

from trashtruck.exceptions import ObjectiveError

Direction = Literal["minimize", "maximize"]
"""Optimization direction: ``"minimize"`` or ``"maximize"``."""

ObjectiveFunction = Callable[[np.ndarray], float]
FeasibilityFunction = Callable[[np.ndarray], bool]
RepairFunction = Callable[[np.ndarray], Any]

_DIRECTIONS = ("minimize", "maximize")


def read_only(candidate: np.ndarray) -> np.ndarray:
    """Return a read-only view so user functions cannot mutate the candidate in place."""
    view = candidate.view()
    view.flags.writeable = False
    return view


def finite_real(value: Any) -> float:
    """Return an objective value as a finite ``float`` or raise :class:`ObjectiveError`."""
    if isinstance(value, (bool, np.bool_)) or not isinstance(value, numbers.Real):
        raise ObjectiveError(f"The objective must return a real number, got {type(value).__name__}.")
    result = float(value)
    if not math.isfinite(result):
        raise ObjectiveError(f"The objective must return a finite number, got {result}.")
    return result


class FunctionProblem:
    """Shared machinery of a problem defined by user functions.

    Args:
        dimensions: Number of decision variables (at least 1).
        objective: ``objective(candidate) -> float``.
        direction: ``"minimize"`` or ``"maximize"``.
        feasibility: Optional ``feasibility(candidate) -> bool``.
        repair: Optional ``repair(candidate) -> candidate``.
    """

    def __init__(
        self,
        dimensions: int,
        objective: ObjectiveFunction,
        direction: Direction,
        feasibility: FeasibilityFunction | None = None,
        repair: RepairFunction | None = None,
    ) -> None:
        if isinstance(dimensions, bool) or not isinstance(dimensions, (int, np.integer)):
            raise TypeError(f"dimensions must be an integer, got {type(dimensions).__name__}.")
        if dimensions < 1:
            raise ValueError(f"dimensions must be at least 1, got {dimensions}.")
        if not callable(objective):
            raise TypeError("objective must be callable.")
        if direction not in _DIRECTIONS:
            raise ValueError(f"direction must be 'minimize' or 'maximize', got {direction!r}.")
        if feasibility is not None and not callable(feasibility):
            raise TypeError("feasibility must be callable or None.")
        if repair is not None and not callable(repair):
            raise TypeError("repair must be callable or None.")

        self._dimensions = int(dimensions)
        self._objective_function = objective
        self._direction: Direction = direction
        self._feasibility_function = feasibility
        self._repair_function = repair

    @property
    def dimensions(self) -> int:
        """Number of decision variables."""
        return self._dimensions

    @property
    def direction(self) -> Direction:
        """``"minimize"`` or ``"maximize"``."""
        return self._direction

    @property
    def has_repair(self) -> bool:
        """Whether this problem defines a repair function."""
        return self._repair_function is not None

    def validate(self, candidate: Sequence[Any] | npt.ArrayLike) -> np.ndarray:
        """Validate a candidate for this problem and return it as a NumPy array."""
        raise NotImplementedError  # every public subclass defines its representation

    def objective(self, candidate: Sequence[Any] | npt.ArrayLike) -> float:
        """Return the objective value of a candidate as a finite ``float``.

        Raises:
            ObjectiveError: If the objective function raises, or returns a
                value that is not a finite real number.
        """
        return self._objective_of(self.validate(candidate))

    def is_feasible(self, candidate: Sequence[Any] | npt.ArrayLike) -> bool:
        """Return whether a candidate satisfies the problem's constraints.

        Raises:
            ObjectiveError: If the feasibility function raises, or returns
                something other than a boolean.
        """
        return self._feasible_of(self.validate(candidate))

    def repair(self, candidate: Sequence[Any] | npt.ArrayLike) -> np.ndarray:
        """Return the repaired candidate, or a copy of it if no repair is defined.

        Raises:
            ObjectiveError: If the repair function raises or returns an
                invalid candidate.
        """
        return self._repair_of(self.validate(candidate))

    # The underscore methods below assume an already-validated candidate.
    # The sorting station uses them so each candidate is validated only once.

    def _objective_of(self, candidate: np.ndarray) -> float:
        try:
            value = self._objective_function(read_only(candidate))
        except Exception as error:
            raise ObjectiveError(f"The objective function raised {type(error).__name__}: {error}") from error
        return finite_real(value)

    def _feasible_of(self, candidate: np.ndarray) -> bool:
        if self._feasibility_function is None:
            return True
        try:
            verdict = self._feasibility_function(read_only(candidate))
        except Exception as error:
            raise ObjectiveError(f"The feasibility function raised {type(error).__name__}: {error}") from error
        if not isinstance(verdict, (bool, np.bool_)):
            raise ObjectiveError(f"The feasibility function must return a bool, got {type(verdict).__name__}.")
        return bool(verdict)

    def _repair_of(self, candidate: np.ndarray) -> np.ndarray:
        if self._repair_function is None:
            return candidate.copy()
        try:
            repaired = self._repair_function(read_only(candidate))
        except Exception as error:
            raise ObjectiveError(f"The repair function raised {type(error).__name__}: {error}") from error
        try:
            return self.validate(repaired)
        except (TypeError, ValueError) as error:
            raise ObjectiveError(f"The repair function returned an invalid candidate: {error}") from error

    def __repr__(self) -> str:
        return f"{type(self).__name__}(dimensions={self._dimensions}, direction={self._direction!r})"
