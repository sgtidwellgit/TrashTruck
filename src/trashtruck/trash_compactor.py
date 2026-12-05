"""Trash Compactor — exact Dynamic Programming for the 0/1 Knapsack problem.

The trash compactor squeezes every possibility into one table. Technically it
is the classic **dynamic programming** algorithm for 0/1 Knapsack with
integer weights, based on Bellman's principle of optimality (Bellman, 1957;
see Kellerer, Pferschy & Pisinger, 2004, for the Knapsack formulation):

    ``best[i][c]`` = the highest value reachable with items ``0..i-1`` and
    capacity ``c``, and
    ``best[i+1][c] = max(best[i][c], best[i][c - w_i] + v_i)`` when
    ``w_i <= c``.

The solver keeps one row of values and a boolean "item taken" table, then
walks the table backwards to reconstruct the selected items. When an item
can be taken or left at the same value, it is left.

When the computation finishes, the result is **mathematically proven
optimal** and reported with status ``OPTIMAL``.

Resource safety: the table has ``n_items * (C + 1)`` cells, where ``C`` is
the capacity capped at the total weight of all items (more capacity than
that cannot change the answer). If that exceeds ``max_cells`` the solver
raises :class:`~trashtruck.exceptions.ProblemTooLarge` before allocating
anything. Memory use is about ``max_cells`` bytes for the table plus
``8 * (C + 1)`` bytes for the value row; the default ``max_cells`` of
50,000,000 therefore needs roughly 50 MB.

References:
    R. Bellman, *Dynamic Programming*, Princeton University Press, 1957.

    H. Kellerer, U. Pferschy, D. Pisinger, *Knapsack Problems*, Springer,
    2004. doi:10.1007/978-3-540-24777-7

Supported problem: :class:`~trashtruck.KnapsackDumpster` only (integer
weights and capacity, which that class enforces).

Limitations: time and memory grow with ``n_items * capacity``
(pseudo-polynomial), so very large capacities are refused. Filling the table
is not an objective evaluation, so ``evaluations`` is ``None``. With
non-integer values the arithmetic is floating point.
"""

from __future__ import annotations

import time

import numpy as np

from trashtruck._checks import check_int, knapsack_result, require_knapsack
from trashtruck.dumpster import KnapsackDumpster
from trashtruck.exceptions import ProblemTooLarge
from trashtruck.weigh_station import Status, WeighStation

__all__ = ["TrashCompactor", "DynamicProgrammingKnapsack", "compact", "DEFAULT_MAX_CELLS"]

ALGORITHM_NAME = "Dynamic Programming Knapsack"

DEFAULT_MAX_CELLS = 50_000_000
"""Default limit on ``n_items * (capacity + 1)`` table cells (about 50 MB)."""


class TrashCompactor:
    """Exact dynamic programming for 0/1 Knapsack (``DynamicProgrammingKnapsack``).

    Args:
        max_cells: Largest allowed table, as ``n_items * (capacity + 1)``
            cells, with capacity capped at the total item weight. Checked
            before any memory is allocated.
    """

    def __init__(self, max_cells: int = DEFAULT_MAX_CELLS) -> None:
        self.max_cells = check_int("max_cells", max_cells, 1)

    def solve(self, problem: KnapsackDumpster) -> WeighStation:
        """Solve the Knapsack problem exactly and return the result (status ``OPTIMAL``).

        Raises:
            ProblemTooLarge: If the table would exceed ``max_cells``.
        """
        require_knapsack(problem, ALGORITHM_NAME)
        values, weights = problem.values, problem.weights
        capacity = min(problem.capacity, int(weights.sum()))
        cells = problem.n_items * (capacity + 1)
        if cells > self.max_cells:
            raise ProblemTooLarge(
                f"Dynamic programming would need {cells:,} table cells "
                f"({problem.n_items} items x {capacity + 1} capacities), above max_cells={self.max_cells:,}."
            )

        start = time.perf_counter()
        best = np.zeros(capacity + 1, dtype=values.dtype)
        taken = np.zeros((problem.n_items, capacity + 1), dtype=bool)
        for item in range(problem.n_items):
            weight, value = int(weights[item]), values[item]
            if weight > capacity:
                continue
            with_item = best[: capacity + 1 - weight] + value
            improves = with_item > best[weight:]
            taken[item, weight:] = improves
            best[weight:] = np.where(improves, with_item, best[weight:])

        selection = np.zeros(problem.n_items, dtype=np.int8)
        remaining = capacity
        for item in range(problem.n_items - 1, -1, -1):
            if taken[item, remaining]:
                selection[item] = 1
                remaining -= int(weights[item])

        return knapsack_result(
            ALGORITHM_NAME, problem, selection, Status.OPTIMAL, None, time.perf_counter() - start
        )


DynamicProgrammingKnapsack = TrashCompactor
"""Descriptive alias of :class:`TrashCompactor`."""


def compact(problem: KnapsackDumpster, max_cells: int = DEFAULT_MAX_CELLS) -> WeighStation:
    """Solve 0/1 Knapsack exactly by dynamic programming (:class:`TrashCompactor`).

    Shorthand for ``TrashCompactor(max_cells).solve(problem)``.
    """
    return TrashCompactor(max_cells).solve(problem)
