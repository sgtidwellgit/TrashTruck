"""Garbage Picker — Greedy algorithm for the 0/1 Knapsack problem.

The garbage picker grabs the most valuable pieces per kilogram first.
Technically it is the **extended greedy algorithm** for 0/1 Knapsack, built
on Dantzig's (1957) value-to-weight ordering:

1. Sort items by value-to-weight ratio, highest first (ties: lower index
   first).
2. Walk the sorted list and add every item that still fits in the remaining
   capacity. Items with zero value are skipped, since they cannot raise the
   total.
3. Compare that selection with the single most valuable item that fits on
   its own, and return whichever has the higher total value.

Step 3 is what makes the method "extended": the greedy fill alone can be
arbitrarily bad, but the better of the two is guaranteed to reach at least
half of the optimal value (Kellerer, Pferschy & Pisinger, 2004).

References:
    G. B. Dantzig, "Discrete-variable extremum problems," *Operations
    Research*, 5(2):266-288, 1957. doi:10.1287/opre.5.2.266

    H. Kellerer, U. Pferschy, D. Pisinger, *Knapsack Problems*, Springer,
    2004. doi:10.1007/978-3-540-24777-7

Supported problem: :class:`~trashtruck.KnapsackDumpster` only.

Limitations: the result is feasible but not necessarily optimal, so its
status is ``FEASIBLE``. Runs in ``O(n log n)`` time. It does not evaluate
the objective function, so ``evaluations`` is ``None``.
"""

from __future__ import annotations

import time

import numpy as np

from trashtruck._checks import knapsack_result, require_knapsack
from trashtruck.dumpster import KnapsackDumpster
from trashtruck.weigh_station import Status, WeighStation

__all__ = ["GarbagePicker", "GreedyKnapsack", "pick"]

ALGORITHM_NAME = "Greedy Knapsack"


class GarbagePicker:
    """Extended greedy algorithm for 0/1 Knapsack (``GreedyKnapsack``).

    Deterministic and configuration-free.
    """

    def solve(self, problem: KnapsackDumpster) -> WeighStation:
        """Run the greedy algorithm and return the result (status ``FEASIBLE``)."""
        require_knapsack(problem, ALGORITHM_NAME)
        start = time.perf_counter()
        values, weights, capacity = problem.values, problem.weights, problem.capacity
        indices = np.arange(problem.n_items)
        ratios = values / weights
        order = np.lexsort((indices, -ratios))

        greedy = np.zeros(problem.n_items, dtype=np.int8)
        remaining = capacity
        for item in order:
            if values[item] > 0 and weights[item] <= remaining:
                greedy[item] = 1
                remaining -= int(weights[item])

        selection = greedy
        fitting = np.flatnonzero(weights <= capacity)
        if fitting.size:
            best_single = int(fitting[np.argmax(values[fitting])])
            if values[best_single] > values @ greedy:
                selection = np.zeros(problem.n_items, dtype=np.int8)
                selection[best_single] = 1

        return knapsack_result(
            ALGORITHM_NAME, problem, selection, Status.FEASIBLE, None, time.perf_counter() - start
        )


GreedyKnapsack = GarbagePicker
"""Descriptive alias of :class:`GarbagePicker`."""


def pick(problem: KnapsackDumpster) -> WeighStation:
    """Run the greedy Knapsack algorithm (:class:`GarbagePicker`).

    Shorthand for ``GarbagePicker().solve(problem)``.
    """
    return GarbagePicker().solve(problem)
