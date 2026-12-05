"""Trash Bag — binary candidate representation.

A *trash bag* is a binary candidate solution: a one-dimensional NumPy array
of dtype ``int8`` holding only the values ``0`` and ``1``. Position ``j``
says whether decision variable ``j`` is switched on (``1``) or off (``0``).

I deliberately use a plain NumPy array rather than a wrapper class, so the
algorithms can generate and mutate whole populations without creating one
Python object per candidate. :data:`TrashBag` and :data:`BinaryCandidate`
are type aliases for that array type.
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any, TypeAlias

import numpy as np
import numpy.typing as npt

__all__ = [
    "TrashBag",
    "BinaryCandidate",
    "validate_bag",
    "empty_bag",
    "copy_bag",
    "random_bag",
    "random_population",
]

TrashBag: TypeAlias = npt.NDArray[np.int8]
"""A binary candidate: 1-D ``int8`` NumPy array of zeros and ones."""

BinaryCandidate: TypeAlias = TrashBag
"""Descriptive alias of :data:`TrashBag`."""

_DTYPE = np.int8


def _validate_length(length: int) -> int:
    if isinstance(length, bool) or not isinstance(length, (int, np.integer)):
        raise TypeError(f"Candidate length must be an integer, got {type(length).__name__}.")
    if length < 1:
        raise ValueError(f"Candidate length must be at least 1, got {length}.")
    return int(length)


def validate_bag(candidate: Sequence[Any] | npt.ArrayLike, length: int | None = None) -> TrashBag:
    """Validate a binary candidate and return it as a fresh ``int8`` array.

    Accepts any 1-D sequence or array whose entries are exactly 0 or 1
    (``bool`` and integer types are accepted; floats are accepted only when
    they equal 0.0 or 1.0).

    Args:
        candidate: The candidate to validate.
        length: The required number of decision variables, or ``None`` to
            accept any non-zero length.

    Returns:
        A new ``int8`` array; the input is never modified or aliased.

    Raises:
        TypeError: If the candidate cannot be read as a numeric array.
        ValueError: If it is not 1-D, is empty, has the wrong length, or
            contains a value other than 0 or 1.
    """
    try:
        array = np.asarray(candidate)
    except (TypeError, ValueError) as error:  # ragged nested sequences, for example
        raise TypeError("Candidate could not be converted to an array.") from error
    if array.dtype.kind not in "biuf":
        raise TypeError(f"Candidate must contain numbers, got dtype {array.dtype}.")
    if array.ndim != 1:
        raise ValueError(f"Candidate must be one-dimensional, got {array.ndim} dimensions.")
    if array.size == 0:
        raise ValueError("Candidate must not be empty.")
    if length is not None and array.size != _validate_length(length):
        raise ValueError(f"Candidate has length {array.size}, expected {length}.")
    if not np.all((array == 0) | (array == 1)):
        raise ValueError("Candidate must contain only the values 0 and 1.")
    return array.astype(_DTYPE, copy=True)


def empty_bag(length: int) -> TrashBag:
    """Return an all-zeros candidate (every decision variable switched off)."""
    return np.zeros(_validate_length(length), dtype=_DTYPE)


def copy_bag(candidate: TrashBag) -> TrashBag:
    """Return an independent copy of a binary candidate."""
    return np.array(candidate, dtype=_DTYPE, copy=True)


def random_bag(length: int, rng: np.random.Generator) -> TrashBag:
    """Return a uniformly random candidate: each bit is 1 with probability 0.5.

    Args:
        length: Number of decision variables.
        rng: The NumPy random generator to draw from. TrashTruck never uses
            NumPy's global random state.
    """
    return rng.integers(0, 2, size=_validate_length(length), dtype=_DTYPE)


def random_population(size: int, length: int, rng: np.random.Generator) -> npt.NDArray[np.int8]:
    """Return ``size`` uniformly random candidates as a ``(size, length)`` array."""
    if isinstance(size, bool) or not isinstance(size, (int, np.integer)) or size < 1:
        raise ValueError(f"Population size must be a positive integer, got {size!r}.")
    return rng.integers(0, 2, size=(int(size), _validate_length(length)), dtype=_DTYPE)
