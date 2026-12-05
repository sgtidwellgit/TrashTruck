"""Shared fixtures and helpers for the TrashTruck test suite."""

from __future__ import annotations

import numpy as np
import pytest

from trashtruck import Dumpster, KnapsackDumpster


@pytest.fixture
def small_knapsack() -> KnapsackDumpster:
    """The README example: optimum is items 0, 1, 2 with value 60."""
    return KnapsackDumpster(values=[10, 20, 30, 40], weights=[5, 10, 15, 20], capacity=30)


@pytest.fixture
def textbook_knapsack() -> KnapsackDumpster:
    """A case where value-to-weight greedy is suboptimal.

    Ratios are 6, 5, 4, so greedy takes items 0 and 1 (value 160), while the
    optimum is items 1 and 2 (value 220).
    """
    return KnapsackDumpster(values=[60, 100, 120], weights=[10, 20, 30], capacity=50)


@pytest.fixture
def one_max() -> Dumpster:
    """Maximize the number of ones in a 12-bit string (optimum 12)."""
    return Dumpster(dimensions=12, objective=lambda bag: int(bag.sum()), direction="maximize")


def random_knapsack(rng: np.random.Generator, n_items: int, max_weight: int = 20) -> KnapsackDumpster:
    values = rng.integers(0, 50, size=n_items)
    weights = rng.integers(1, max_weight + 1, size=n_items)
    capacity = int(rng.integers(0, int(weights.sum()) + 1))
    return KnapsackDumpster(values=values, weights=weights, capacity=capacity)
