"""Sludge Tank — continuous optimization problem definitions.

Trash bags are discrete; sludge flows. A *sludge tank* holds a **continuous
optimization problem**: every decision variable is a real number between a
lower and an upper bound (a *box-constrained* problem), and the developer
supplies the objective function and direction. Further constraints can be
added with an optional feasibility function, and an optional repair
function can move candidates back into the feasible region.

* :class:`SludgeTank` (alias :class:`ContinuousOptimizationProblem`) is the
  problem.
* :data:`Sludge` (alias :data:`ContinuousCandidate`) is a candidate: a plain
  1-D ``float64`` NumPy array, not a wrapper class, so whole swarms are just
  2-D arrays.

Continuous problems work with :func:`trashtruck.scavenge` (Particle Swarm
Optimization). The binary algorithms (:func:`~trashtruck.recycle`,
:func:`~trashtruck.dive`) and the Knapsack solvers do not accept them.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from typing import Any, TypeAlias

import numpy as np
import numpy.typing as npt

from trashtruck._problem import Direction, FunctionProblem

__all__ = [
    "Sludge",
    "ContinuousCandidate",
    "SludgeTank",
    "ContinuousOptimizationProblem",
]

Sludge: TypeAlias = npt.NDArray[np.float64]
"""A continuous candidate: 1-D ``float64`` NumPy array within the problem's bounds."""

ContinuousCandidate: TypeAlias = Sludge
"""Descriptive alias of :data:`Sludge`."""

ObjectiveFunction = Callable[[Sludge], float]
FeasibilityFunction = Callable[[Sludge], bool]
RepairFunction = Callable[[Sludge], Any]


class SludgeTank(FunctionProblem):
    """A box-constrained continuous optimization problem (``ContinuousOptimizationProblem``).

    Variable ``j`` may take any real value in ``[lower[j], upper[j]]``. The
    number of variables is the length of the bounds.

    Each user function receives a candidate as a read-only 1-D ``float64``
    NumPy array.

    Args:
        lower: Lower bound of each variable (finite real numbers).
        upper: Upper bound of each variable (finite, each strictly greater
            than the matching lower bound).
        objective: ``objective(candidate) -> float``. It must return a finite
            real number for every candidate within the bounds, feasible or not.
        direction: ``"minimize"`` or ``"maximize"``. Required, so the
            direction is never guessed.
        feasibility: Optional ``feasibility(candidate) -> bool`` for
            constraints beyond the bounds. When omitted, every candidate
            within the bounds is feasible.
        repair: Optional ``repair(candidate) -> candidate``. When given, the
            algorithms pass every new candidate through it before evaluation
            and keep the repaired candidate. It must return a sequence of the
            same length within the bounds.

    Raises:
        TypeError: If an argument has the wrong type.
        ValueError: If the bounds or ``direction`` are invalid.

    Example:
        >>> from trashtruck import SludgeTank
        >>> tank = SludgeTank(lower=[-5, -5], upper=[5, 5],
        ...                   objective=lambda x: float((x ** 2).sum()), direction="minimize")
        >>> tank.objective([1.0, 2.0])
        5.0
    """

    def __init__(
        self,
        lower: Sequence[float] | npt.ArrayLike,
        upper: Sequence[float] | npt.ArrayLike,
        objective: ObjectiveFunction,
        direction: Direction,
        feasibility: FeasibilityFunction | None = None,
        repair: RepairFunction | None = None,
    ) -> None:
        lower_array = _real_vector(lower, "lower")
        upper_array = _real_vector(upper, "upper")
        if lower_array.size != upper_array.size:
            raise ValueError(
                f"lower and upper must have the same length, got {lower_array.size} and {upper_array.size}."
            )
        if lower_array.size == 0:
            raise ValueError("lower and upper must contain at least one bound.")
        if not (np.all(np.isfinite(lower_array)) and np.all(np.isfinite(upper_array))):
            raise ValueError("lower and upper must all be finite.")
        if np.any(lower_array >= upper_array):
            raise ValueError("Each lower bound must be strictly smaller than its upper bound.")
        with np.errstate(over="ignore"):
            width = upper_array - lower_array
        if not np.all(np.isfinite(width)):
            raise ValueError("The distance between each pair of bounds must be a finite number.")

        lower_array.flags.writeable = False
        upper_array.flags.writeable = False
        self._lower = lower_array
        self._upper = upper_array
        super().__init__(lower_array.size, objective, direction, feasibility, repair)

    @property
    def lower(self) -> Sludge:
        """Lower bounds (read-only ``float64`` array)."""
        return self._lower

    @property
    def upper(self) -> Sludge:
        """Upper bounds (read-only ``float64`` array)."""
        return self._upper

    def validate(self, candidate: Sequence[Any] | npt.ArrayLike) -> Sludge:
        """Validate a candidate and return it as a new ``float64`` array.

        Raises:
            TypeError: If the candidate is not a sequence of real numbers.
            ValueError: If it has the wrong length, a non-finite value, or a
                value outside the bounds.
        """
        array = _real_vector(candidate, "candidate")
        if array.size != self._dimensions:
            raise ValueError(f"candidate must have length {self._dimensions}, got {array.size}.")
        if not np.all(np.isfinite(array)):
            raise ValueError("candidate values must all be finite.")
        if np.any(array < self._lower) or np.any(array > self._upper):
            raise ValueError("candidate values must lie within the problem's lower and upper bounds.")
        return array


ContinuousOptimizationProblem = SludgeTank
"""Descriptive alias of :class:`SludgeTank`."""


def _real_vector(data: Any, name: str) -> Sludge:
    """Return ``data`` as a new 1-D ``float64`` array of real numbers (not booleans)."""
    if isinstance(data, (str, bytes)):
        raise TypeError(f"{name} must be a sequence of numbers, not a string.")
    try:
        array = np.asarray(data)
    except (TypeError, ValueError) as error:
        raise TypeError(f"{name} must be a sequence of numbers.") from error
    if array.dtype.kind not in "iuf":
        raise TypeError(f"{name} must contain real numbers (not booleans), got dtype {array.dtype}.")
    if array.ndim != 1:
        raise ValueError(f"{name} must be one-dimensional, got {array.ndim} dimensions.")
    return array.astype(np.float64, copy=True)
