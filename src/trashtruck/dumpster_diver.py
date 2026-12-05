"""Dumpster Diver — Random Search for binary optimization.

The dumpster diver grabs candidates at random and keeps the best find.
Technically it is **pure Random Search**: every candidate is drawn
independently and uniformly at random from all ``2**n`` binary strings
(each bit is 1 with probability 0.5), evaluated, and the best feasible
candidate is kept. The run stops when the objective evaluation budget is
spent.

Random Search is a usable optimizer for small or unstructured problems and
the standard baseline: a metaheuristic that cannot beat it on the same
evaluation budget is not earning its complexity. It is a textbook method, so
no single primary publication is cited here.

If the problem defines a repair function, each sampled candidate is repaired
before evaluation (so the samples are no longer uniform over the feasible
set).

Supported representation: binary (:mod:`trashtruck.trash_bag`).

Limitations: Random Search is a heuristic. Results have status ``FEASIBLE``
(or ``NO_SOLUTION``), never ``OPTIMAL``.
"""

from __future__ import annotations

import logging
import time

import numpy as np

from trashtruck._checks import check_int, check_seed, resolve_seed, result_from_station
from trashtruck.dumpster import Dumpster
from trashtruck.sorting_station import SortingStation
from trashtruck.trash_bag import random_bag
from trashtruck.weigh_station import TerminationReason, WeighStation

__all__ = ["DumpsterDiver", "RandomSearch", "dive"]

logger = logging.getLogger(__name__)

ALGORITHM_NAME = "Random Search"


class DumpsterDiver:
    """Random Search for binary problems (``RandomSearch``).

    The instance holds configuration only; every :meth:`solve` call uses its
    own random generator.

    Args:
        max_evaluations: Number of candidates to sample and evaluate (at
            least 1). Required: Random Search has no other stopping rule.
        seed: Random seed (a non-negative integer) for a reproducible run.
            ``None`` draws a fresh seed, which is reported in the result.
    """

    def __init__(self, max_evaluations: int, *, seed: int | None = None) -> None:
        self.max_evaluations = check_int("max_evaluations", max_evaluations, 1)
        self.seed = check_seed(seed)

    def solve(self, problem: Dumpster) -> WeighStation:
        """Run Random Search on a binary problem and return the result."""
        if not isinstance(problem, Dumpster):
            raise TypeError(f"Random Search needs a Dumpster (binary problem), got {type(problem).__name__}.")
        start = time.perf_counter()
        seed = resolve_seed(self.seed)
        rng = np.random.default_rng(seed)
        station = SortingStation(problem, self.max_evaluations)
        while not station.exhausted:
            station.evaluate(random_bag(problem.dimensions, rng))
        logger.debug("Random Search spent its budget of %d evaluations.", self.max_evaluations)
        return result_from_station(
            ALGORITHM_NAME,
            station,
            None,
            time.perf_counter() - start,
            seed,
            TerminationReason.EVALUATION_BUDGET,
        )


RandomSearch = DumpsterDiver
"""Descriptive alias of :class:`DumpsterDiver`."""


def dive(problem: Dumpster, max_evaluations: int, *, seed: int | None = None) -> WeighStation:
    """Run Random Search (:class:`DumpsterDiver`) on a binary problem.

    Shorthand for ``DumpsterDiver(max_evaluations, seed=seed).solve(problem)``.
    """
    return DumpsterDiver(max_evaluations, seed=seed).solve(problem)
