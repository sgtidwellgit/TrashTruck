"""Landfill — Brute Force enumeration for the 0/1 Knapsack problem.

The landfill keeps everything and digs through all of it. Technically it is
**exhaustive enumeration**: every one of the ``2**n`` possible item
selections is evaluated, and the feasible selection with the highest total
value is returned. Because nothing is skipped, a completed run is a
**mathematical proof of optimality** and is reported with status
``OPTIMAL``. Exhaustive enumeration is the textbook definition of the
problem's optimum, so no primary publication is cited.

Selections are enumerated as the binary digits of ``0 .. 2**n - 1`` (bit
``j`` is item ``j``), processed in vectorized blocks. When several
selections share the optimal value, the first one in that order is returned.

Resource safety: the run takes ``2**n`` evaluations, so the solver refuses
problems with more than ``max_items`` items before starting. The default of
20 items is about one million selections. The hard ceiling is 62 items.

Supported problem: :class:`~trashtruck.KnapsackDumpster` only.

Limitations: exponential time; intended for small problems, teaching, and
checking other solvers. ``evaluations`` reports the ``2**n`` selections
evaluated; they are computed in vectorized form directly from the item
values and weights, not one call at a time.
"""

from __future__ import annotations

import time

import numpy as np

from trashtruck._checks import check_int, knapsack_result, require_knapsack
from trashtruck.dumpster import KnapsackDumpster
from trashtruck.exceptions import ProblemTooLarge
from trashtruck.weigh_station import Status, WeighStation

__all__ = ["Landfill", "BruteForceKnapsack", "haul", "DEFAULT_MAX_ITEMS", "MAX_ITEMS_CEILING"]

ALGORITHM_NAME = "Brute Force Knapsack"

DEFAULT_MAX_ITEMS = 20
"""Default largest problem accepted (2**20, about one million selections)."""

MAX_ITEMS_CEILING = 62
"""Hard upper bound for ``max_items``, so selection indices fit in 64-bit integers."""

_BLOCK_BITS = 16


class Landfill:
    """Exhaustive enumeration for 0/1 Knapsack (``BruteForceKnapsack``).

    Args:
        max_items: Largest number of items accepted (1 to 62). Problems with
            more items raise :class:`~trashtruck.exceptions.ProblemTooLarge`
            before enumeration begins.
    """

    def __init__(self, max_items: int = DEFAULT_MAX_ITEMS) -> None:
        self.max_items = check_int("max_items", max_items, 1)
        if self.max_items > MAX_ITEMS_CEILING:
            raise ValueError(f"max_items cannot exceed {MAX_ITEMS_CEILING}, got {self.max_items}.")

    def solve(self, problem: KnapsackDumpster) -> WeighStation:
        """Enumerate every selection and return the optimum (status ``OPTIMAL``).

        Raises:
            ProblemTooLarge: If the problem has more than ``max_items`` items.
        """
        require_knapsack(problem, ALGORITHM_NAME)
        n_items = problem.n_items
        if n_items > self.max_items:
            raise ProblemTooLarge(
                f"Brute force would evaluate 2**{n_items} selections; the limit is max_items={self.max_items}."
            )

        start = time.perf_counter()
        values, weights, capacity = problem.values, problem.weights, problem.capacity
        shifts = np.arange(n_items, dtype=np.int64)
        total = 1 << n_items
        block = 1 << min(_BLOCK_BITS, n_items)
        best_index, best_value = 0, values.dtype.type(0)  # the empty selection is always feasible
        for first in range(0, total, block):
            indices = np.arange(first, min(first + block, total), dtype=np.int64)
            bits = ((indices[:, None] >> shifts) & 1).astype(np.int8)
            feasible = bits @ weights <= capacity
            if not feasible.any():
                continue
            block_values = np.where(feasible, bits @ values, -1)
            winner = int(np.argmax(block_values))
            if block_values[winner] > best_value:
                best_index, best_value = int(indices[winner]), block_values[winner]

        selection = ((best_index >> shifts) & 1).astype(np.int8)
        return knapsack_result(
            ALGORITHM_NAME, problem, selection, Status.OPTIMAL, total, time.perf_counter() - start
        )


BruteForceKnapsack = Landfill
"""Descriptive alias of :class:`Landfill`."""


def haul(problem: KnapsackDumpster, max_items: int = DEFAULT_MAX_ITEMS) -> WeighStation:
    """Solve 0/1 Knapsack by exhaustive enumeration (:class:`Landfill`).

    Shorthand for ``Landfill(max_items).solve(problem)``.
    """
    return Landfill(max_items).solve(problem)
