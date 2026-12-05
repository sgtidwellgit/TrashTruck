"""Exception hierarchy for TrashTruck.

Every TrashTruck exception derives from :class:`TrashTruckError`. Where an
error is also a well-known built-in category, the exception subclasses that
built-in type too, so callers can catch either.
"""

from __future__ import annotations

__all__ = [
    "TrashTruckError",
    "ObjectiveError",
    "EvaluationBudgetExhausted",
    "ProblemTooLarge",
]


class TrashTruckError(Exception):
    """Base class for every exception raised by TrashTruck."""


class ObjectiveError(TrashTruckError, ValueError):
    """An objective, feasibility, or repair function failed or misbehaved.

    Raised when a user-supplied function raises an exception, or returns a
    value that is not usable (for example a non-finite objective value). The
    original exception, if any, is chained as ``__cause__``.
    """


class EvaluationBudgetExhausted(TrashTruckError, RuntimeError):
    """An objective evaluation was requested after the budget ran out."""


class ProblemTooLarge(TrashTruckError, ValueError):
    """An exact solver refused a problem that exceeds its safety limit.

    Raised before any enumeration or memory allocation begins.
    """
