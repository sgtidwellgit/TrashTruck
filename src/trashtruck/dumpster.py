"""Dumpster — optimization problem definitions.

A *dumpster* holds an optimization problem: what a candidate solution looks
like, how good it is, and whether it is allowed.

* :class:`Dumpster` (alias :class:`BinaryOptimizationProblem`) is a general
  binary optimization problem built from functions the developer supplies.
* :class:`KnapsackDumpster` (alias :class:`KnapsackProblem`) is the classic
  0/1 Knapsack problem.

Both work with the black-box algorithms (:func:`trashtruck.recycle`,
:func:`trashtruck.dive`). The exact and greedy Knapsack solvers
(:func:`~trashtruck.pick`, :func:`~trashtruck.compact`,
:func:`~trashtruck.haul`) require a :class:`KnapsackDumpster`.
"""

from __future__ import annotations

import math
import numbers
from collections.abc import Callable, Sequence
from typing import Any, Literal

import numpy as np
import numpy.typing as npt

from trashtruck.exceptions import ObjectiveError
from trashtruck.trash_bag import TrashBag, validate_bag

__all__ = [
    "Direction",
    "Dumpster",
    "BinaryOptimizationProblem",
    "KnapsackDumpster",
    "KnapsackProblem",
]

Direction = Literal["minimize", "maximize"]
"""Optimization direction: ``"minimize"`` or ``"maximize"``."""

ObjectiveFunction = Callable[[TrashBag], float]
FeasibilityFunction = Callable[[TrashBag], bool]
RepairFunction = Callable[[TrashBag], Any]

_DIRECTIONS = ("minimize", "maximize")


def _read_only(candidate: TrashBag) -> TrashBag:
    """Return a read-only view so user functions cannot mutate the candidate in place."""
    view = candidate.view()
    view.flags.writeable = False
    return view


class Dumpster:
    """A general binary optimization problem (``BinaryOptimizationProblem``).

    The developer supplies the number of binary decision variables, an
    objective function, and the optimization direction. Feasibility and
    repair functions are optional.

    Each function receives a candidate as a read-only 1-D ``int8`` NumPy
    array of zeros and ones.

    Args:
        dimensions: Number of binary decision variables (at least 1).
        objective: ``objective(candidate) -> float``. It must return a finite
            real number for every candidate, feasible or not.
        direction: ``"minimize"`` or ``"maximize"``. Required, so the
            direction is never guessed.
        feasibility: Optional ``feasibility(candidate) -> bool``. When omitted,
            every candidate is feasible.
        repair: Optional ``repair(candidate) -> candidate``. When given, the
            algorithms pass every new candidate through it before evaluation
            and keep the repaired candidate. It must return a binary sequence
            of the same length.

    Raises:
        TypeError: If an argument has the wrong type.
        ValueError: If ``dimensions`` or ``direction`` is invalid.

    Example:
        >>> from trashtruck import Dumpster
        >>> dumpster = Dumpster(dimensions=5, objective=sum, direction="maximize")
        >>> dumpster.objective([1, 0, 1, 0, 1])
        3.0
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
        """Number of binary decision variables."""
        return self._dimensions

    @property
    def direction(self) -> Direction:
        """``"minimize"`` or ``"maximize"``."""
        return self._direction

    @property
    def has_repair(self) -> bool:
        """Whether this problem defines a repair function."""
        return self._repair_function is not None

    def validate(self, candidate: Sequence[Any] | npt.ArrayLike) -> TrashBag:
        """Validate a candidate for this problem and return it as an ``int8`` array."""
        return validate_bag(candidate, self._dimensions)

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

    def repair(self, candidate: Sequence[Any] | npt.ArrayLike) -> TrashBag:
        """Return the repaired candidate, or a copy of it if no repair is defined.

        Raises:
            ObjectiveError: If the repair function raises or returns an
                invalid candidate.
        """
        return self._repair_of(self.validate(candidate))

    # The underscore methods below assume an already-validated int8 candidate.
    # The sorting station uses them so each candidate is validated only once.

    def _objective_of(self, bag: TrashBag) -> float:
        try:
            value = self._objective_function(_read_only(bag))
        except Exception as error:
            raise ObjectiveError(f"The objective function raised {type(error).__name__}: {error}") from error
        return _finite_real(value)

    def _feasible_of(self, bag: TrashBag) -> bool:
        if self._feasibility_function is None:
            return True
        try:
            verdict = self._feasibility_function(_read_only(bag))
        except Exception as error:
            raise ObjectiveError(f"The feasibility function raised {type(error).__name__}: {error}") from error
        if not isinstance(verdict, (bool, np.bool_)):
            raise ObjectiveError(f"The feasibility function must return a bool, got {type(verdict).__name__}.")
        return bool(verdict)

    def _repair_of(self, bag: TrashBag) -> TrashBag:
        if self._repair_function is None:
            return bag.copy()
        try:
            repaired = self._repair_function(_read_only(bag))
        except Exception as error:
            raise ObjectiveError(f"The repair function raised {type(error).__name__}: {error}") from error
        try:
            return self.validate(repaired)
        except (TypeError, ValueError) as error:
            raise ObjectiveError(f"The repair function returned an invalid candidate: {error}") from error

    def __repr__(self) -> str:
        return f"{type(self).__name__}(dimensions={self._dimensions}, direction={self._direction!r})"


BinaryOptimizationProblem = Dumpster
"""Descriptive alias of :class:`Dumpster`."""


def _finite_real(value: Any) -> float:
    if isinstance(value, (bool, np.bool_)) or not isinstance(value, numbers.Real):
        raise ObjectiveError(f"The objective must return a real number, got {type(value).__name__}.")
    result = float(value)
    if not math.isfinite(result):
        raise ObjectiveError(f"The objective must return a finite number, got {result}.")
    return result


class KnapsackDumpster(Dumpster):
    """The 0/1 Knapsack problem (``KnapsackProblem``).

    Choose a subset of items that maximizes total value while the total
    weight stays at or below the capacity. Candidate position ``j`` is 1 when
    item ``j`` is selected.

    Input restrictions (checked on construction):

    * ``values``: at least one finite real number, each ``>= 0``.
    * ``weights``: integers, each ``>= 1``, same length as ``values``.
    * ``capacity``: an integer ``>= 0``.
    * The sum of all weights must be below ``2**62`` so that weight totals
      cannot overflow 64-bit integer arithmetic.

    Integer weights and capacity are what the exact dynamic programming
    solver (:func:`trashtruck.compact`) requires.

    Args:
        values: Value of each item.
        weights: Weight of each item.
        capacity: Maximum total weight.
        repair: When ``True`` (the default), :meth:`repair` turns an
            overweight candidate into a feasible one by dropping selected
            items in order of lowest value-to-weight ratio first. Set to
            ``False`` to let the black-box algorithms see infeasible
            candidates unrepaired.

    Raises:
        TypeError: If an argument has the wrong type.
        ValueError: If an argument violates the restrictions above.

    Example:
        >>> from trashtruck import KnapsackDumpster
        >>> dumpster = KnapsackDumpster(values=[10, 20, 30], weights=[1, 2, 3], capacity=4)
        >>> dumpster.total_value([1, 0, 1]), dumpster.total_weight([1, 0, 1])
        (40.0, 4)
    """

    def __init__(
        self,
        values: Sequence[float] | npt.ArrayLike,
        weights: Sequence[int] | npt.ArrayLike,
        capacity: int,
        *,
        repair: bool = True,
    ) -> None:
        value_array = _validate_values(values)
        weight_array = _validate_weights(weights)
        if value_array.size != weight_array.size:
            raise ValueError(
                f"values and weights must have the same length, got {value_array.size} and {weight_array.size}."
            )
        if isinstance(capacity, bool) or not isinstance(capacity, (int, np.integer)):
            raise TypeError(f"capacity must be an integer, got {type(capacity).__name__}.")
        if capacity < 0:
            raise ValueError(f"capacity must be >= 0, got {capacity}.")
        if not isinstance(repair, bool):
            raise TypeError("repair must be True or False.")

        value_array.flags.writeable = False
        weight_array.flags.writeable = False
        self._values = value_array
        self._weights = weight_array
        self._capacity = int(capacity)
        super().__init__(
            dimensions=value_array.size,
            objective=self._total_value_unchecked,
            direction="maximize",
            feasibility=self._is_feasible_unchecked,
            repair=self._drop_until_feasible if repair else None,
        )

    @property
    def values(self) -> npt.NDArray[Any]:
        """Item values (read-only; ``int64`` if all were integers, else ``float64``)."""
        return self._values

    @property
    def weights(self) -> npt.NDArray[np.int64]:
        """Item weights (read-only ``int64`` array)."""
        return self._weights

    @property
    def capacity(self) -> int:
        """Maximum total weight."""
        return self._capacity

    @property
    def n_items(self) -> int:
        """Number of items (same as :attr:`dimensions`)."""
        return self.dimensions

    def total_weight(self, candidate: Sequence[Any] | npt.ArrayLike) -> int:
        """Total weight of the selected items."""
        return int(self._weights @ self.validate(candidate))

    def total_value(self, candidate: Sequence[Any] | npt.ArrayLike) -> float:
        """Total value of the selected items."""
        return self._total_value_unchecked(self.validate(candidate))

    def selected_items(self, candidate: Sequence[Any] | npt.ArrayLike) -> tuple[int, ...]:
        """Zero-based indices of the selected items, in ascending order."""
        return tuple(int(index) for index in np.flatnonzero(self.validate(candidate)))

    def _total_value_unchecked(self, bag: TrashBag) -> float:
        return float(self._values @ bag)

    def _is_feasible_unchecked(self, bag: TrashBag) -> bool:
        return int(self._weights @ bag) <= self._capacity

    def _drop_until_feasible(self, bag: TrashBag) -> TrashBag:
        repaired = np.array(bag, dtype=np.int8, copy=True)
        excess = int(self._weights @ repaired) - self._capacity
        if excess <= 0:
            return repaired
        selected = np.flatnonzero(repaired)
        ratios = self._values[selected] / self._weights[selected]
        # Lowest ratio goes first; among equal ratios I drop the highest index first.
        order = np.lexsort((-selected, ratios))
        for index in selected[order]:
            repaired[index] = 0
            excess -= int(self._weights[index])
            if excess <= 0:
                break
        return repaired

    def __repr__(self) -> str:
        return f"{type(self).__name__}(n_items={self.n_items}, capacity={self._capacity})"


KnapsackProblem = KnapsackDumpster
"""Descriptive alias of :class:`KnapsackDumpster`."""


def _as_1d(data: Any, name: str) -> np.ndarray:
    if isinstance(data, (str, bytes)):
        raise TypeError(f"{name} must be a sequence of numbers, not a string.")
    try:
        array = np.asarray(data)
    except (TypeError, ValueError) as error:
        raise TypeError(f"{name} must be a sequence of numbers.") from error
    if array.ndim != 1:
        raise ValueError(f"{name} must be one-dimensional, got {array.ndim} dimensions.")
    if array.size == 0:
        raise ValueError(f"{name} must contain at least one item.")
    if array.dtype.kind == "b" or array.dtype.kind not in "iuf":
        raise TypeError(f"{name} must contain real numbers (not booleans), got dtype {array.dtype}.")
    return array


def _validate_values(values: Any) -> np.ndarray:
    array = _as_1d(values, "values")
    if array.dtype.kind == "f":
        if not np.all(np.isfinite(array)):
            raise ValueError("values must all be finite.")
        array = array.astype(np.float64)
    else:
        if array.dtype.kind == "u" and array.max() > np.iinfo(np.int64).max:
            raise ValueError("values are too large for 64-bit integers.")
        array = array.astype(np.int64)
    if np.any(array < 0):
        raise ValueError("values must all be >= 0.")
    if array.dtype.kind == "i" and sum(int(value) for value in array) >= 2**62:
        raise ValueError("The sum of all integer values must be below 2**62.")
    return array.copy()


def _validate_weights(weights: Any) -> np.ndarray:
    array = _as_1d(weights, "weights")
    if array.dtype.kind == "f":
        raise TypeError("weights must be integers.")
    if array.dtype.kind == "u" and array.max() > np.iinfo(np.int64).max:
        raise ValueError("weights are too large for 64-bit integers.")
    array = array.astype(np.int64)
    if np.any(array < 1):
        raise ValueError("weights must all be >= 1.")
    if sum(int(weight) for weight in array) >= 2**62:
        raise ValueError("The sum of all weights must be below 2**62.")
    return array.copy()
