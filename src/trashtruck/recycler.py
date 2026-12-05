"""Recycler — Genetic Algorithm for binary optimization.

The recycler melts down a population of candidate solutions and recasts the
best material into new ones. Technically it is a **generational Genetic
Algorithm (GA)** on binary strings, following the scheme described by
Holland (1975) and Goldberg (1989):

1. Generate ``population_size`` uniformly random binary candidates and
   evaluate them.
2. Repeat for ``generations`` generations:

   a. Copy the ``elitism`` best candidates unchanged into the next generation.
   b. Fill the rest of the next generation with children. Each pair of
      parents is chosen by **tournament selection**; with probability
      ``crossover_probability`` the pair is recombined by **single-point
      crossover**, otherwise the children are copies of the parents.
   c. Apply **bit-flip mutation** to each child: every gene is flipped
      independently with probability ``mutation_probability`` (the
      probability is **per gene**, not per chromosome).
   d. Evaluate the children.

3. Stop when the generation limit is reached or the objective evaluation
   budget runs out, whichever happens first.

Fitness comparison is feasibility-first: any feasible candidate beats any
infeasible one, feasible candidates are compared by objective value, and
infeasible candidates are all treated as equally bad. If the problem defines
a repair function, every new candidate is repaired before evaluation and the
repaired candidate replaces the original in the population.

References:
    J. H. Holland, *Adaptation in Natural and Artificial Systems*, University
    of Michigan Press, 1975 (MIT Press edition 1992,
    doi:10.7551/mitpress/1090.001.0001).

    D. E. Goldberg, *Genetic Algorithms in Search, Optimization, and Machine
    Learning*, Addison-Wesley, 1989.

Supported representation: binary (:mod:`trashtruck.trash_bag`).

Limitations: a GA is a heuristic. It gives no guarantee of finding the
optimum and never proves optimality, so its results have status
``FEASIBLE`` (or ``NO_SOLUTION``), never ``OPTIMAL``.
"""

from __future__ import annotations

import logging
import time

import numpy as np
import numpy.typing as npt

from trashtruck._checks import (
    check_int,
    check_optional_int,
    check_probability,
    check_seed,
    resolve_seed,
    result_from_station,
)
from trashtruck.dumpster import Dumpster
from trashtruck.sorting_station import SortingStation
from trashtruck.trash_bag import TrashBag, random_population
from trashtruck.weigh_station import TerminationReason, WeighStation

__all__ = [
    "Recycler",
    "GeneticAlgorithm",
    "recycle",
    "tournament_select",
    "single_point_crossover",
    "bit_flip_mutation",
]

logger = logging.getLogger(__name__)

ALGORITHM_NAME = "Genetic Algorithm"


def tournament_select(scores: npt.NDArray[np.float64], tournament_size: int, rng: np.random.Generator) -> int:
    """Tournament selection: return the index of the winner of one tournament.

    ``tournament_size`` contestants are drawn uniformly at random with
    replacement; the one with the highest score wins. On a tie the contestant
    drawn first wins.
    """
    contestants = rng.integers(0, scores.size, size=tournament_size)
    return int(contestants[np.argmax(scores[contestants])])


def single_point_crossover(
    first: TrashBag, second: TrashBag, rng: np.random.Generator
) -> tuple[TrashBag, TrashBag]:
    """Single-point crossover: swap the tails of two parents after a random cut.

    The cut point is drawn uniformly from ``1 .. n-1``, so each child gets at
    least one gene from each parent. Parents of length 1 cannot be cut; they
    are returned as copies.
    """
    length = first.size
    if length < 2:
        return first.copy(), second.copy()
    cut = int(rng.integers(1, length))
    child_one = np.concatenate((first[:cut], second[cut:]))
    child_two = np.concatenate((second[:cut], first[cut:]))
    return child_one, child_two


def bit_flip_mutation(candidate: TrashBag, probability: float, rng: np.random.Generator) -> TrashBag:
    """Bit-flip mutation: flip each gene independently with ``probability``.

    Returns a new array; the input is not modified.
    """
    flips = rng.random(candidate.size) < probability
    return np.where(flips, 1 - candidate, candidate).astype(np.int8)


class Recycler:
    """Genetic Algorithm for binary problems (``GeneticAlgorithm``).

    The instance holds configuration only. Every call to :meth:`solve` starts
    from fresh state with its own random generator, so one instance can be
    reused safely.

    Args:
        population_size: Number of candidates per generation (at least 2).
        generations: Maximum number of generations after the initial
            population (at least 0).
        max_evaluations: Optional objective evaluation budget. The run stops
            as soon as it is spent, even partway through a generation.
        crossover_probability: Probability that a selected pair of parents is
            recombined, in [0, 1].
        mutation_probability: Per-gene bit-flip probability, in [0, 1].
            ``None`` (the default) means ``1 / dimensions``.
        tournament_size: Contestants per tournament (at least 1).
        elitism: Number of best candidates copied unchanged into each new
            generation (0 to ``population_size - 1``).
        seed: Random seed (a non-negative integer) for a reproducible run.
            ``None`` draws a fresh seed, which is reported in the result.

    The defaults (population 50, 100 generations, crossover 0.9, per-gene
    mutation 1/n, binary tournament, one elite) are common textbook starting
    points, not values tuned for any problem.
    """

    def __init__(
        self,
        population_size: int = 50,
        generations: int = 100,
        *,
        max_evaluations: int | None = None,
        crossover_probability: float = 0.9,
        mutation_probability: float | None = None,
        tournament_size: int = 2,
        elitism: int = 1,
        seed: int | None = None,
    ) -> None:
        self.population_size = check_int("population_size", population_size, 2)
        self.generations = check_int("generations", generations, 0)
        self.max_evaluations = check_optional_int("max_evaluations", max_evaluations, 1)
        self.crossover_probability = check_probability("crossover_probability", crossover_probability)
        self.mutation_probability = (
            None if mutation_probability is None else check_probability("mutation_probability", mutation_probability)
        )
        self.tournament_size = check_int("tournament_size", tournament_size, 1)
        self.elitism = check_int("elitism", elitism, 0)
        if self.elitism >= self.population_size:
            raise ValueError(
                f"elitism must be smaller than population_size ({self.population_size}), got {self.elitism}."
            )
        self.seed = check_seed(seed)

    def solve(self, problem: Dumpster) -> WeighStation:
        """Run the Genetic Algorithm on a binary problem and return the result."""
        if not isinstance(problem, Dumpster):
            raise TypeError(f"The Genetic Algorithm needs a Dumpster (binary problem), got {type(problem).__name__}.")
        start = time.perf_counter()
        seed = resolve_seed(self.seed)
        rng = np.random.default_rng(seed)
        station = SortingStation(problem, self.max_evaluations)
        dimensions = problem.dimensions
        mutation = 1.0 / dimensions if self.mutation_probability is None else self.mutation_probability

        population = random_population(self.population_size, dimensions, rng)
        scores = np.full(self.population_size, -np.inf)
        generation = 0
        if not _evaluate_rows(station, population, scores, first_row=0):
            reason = TerminationReason.EVALUATION_BUDGET
        else:
            reason = TerminationReason.GENERATION_LIMIT
            while generation < self.generations:
                if station.exhausted:
                    reason = TerminationReason.EVALUATION_BUDGET
                    break
                population, scores = self._next_generation(population, scores, mutation, rng)
                if not _evaluate_rows(station, population, scores, first_row=self.elitism):
                    reason = TerminationReason.EVALUATION_BUDGET
                    break
                generation += 1

        logger.debug("Genetic Algorithm stopped (%s) after %d generations.", reason.value, generation)
        return result_from_station(
            ALGORITHM_NAME, station, generation, time.perf_counter() - start, seed, reason
        )

    def _next_generation(
        self,
        population: npt.NDArray[np.int8],
        scores: npt.NDArray[np.float64],
        mutation: float,
        rng: np.random.Generator,
    ) -> tuple[npt.NDArray[np.int8], npt.NDArray[np.float64]]:
        """Build the next population: elites first, then unevaluated children."""
        size, dimensions = population.shape
        elite_rows = np.argsort(-scores, kind="stable")[: self.elitism]
        next_population = np.empty((size, dimensions), dtype=np.int8)
        next_scores = np.full(size, -np.inf)
        next_population[: self.elitism] = population[elite_rows]
        next_scores[: self.elitism] = scores[elite_rows]

        row = self.elitism
        while row < size:
            first = population[tournament_select(scores, self.tournament_size, rng)]
            second = population[tournament_select(scores, self.tournament_size, rng)]
            if rng.random() < self.crossover_probability:
                children = single_point_crossover(first, second, rng)
            else:
                children = (first.copy(), second.copy())
            for child in children:
                if row < size:  # with an odd number of open slots the last second child is dropped
                    next_population[row] = bit_flip_mutation(child, mutation, rng)
                    row += 1
        return next_population, next_scores


GeneticAlgorithm = Recycler
"""Descriptive alias of :class:`Recycler`."""


def _evaluate_rows(
    station: SortingStation,
    population: npt.NDArray[np.int8],
    scores: npt.NDArray[np.float64],
    first_row: int,
) -> bool:
    """Evaluate rows ``first_row..`` in place; return False if the budget ran out first."""
    maximize = station.problem.direction == "maximize"
    for row in range(first_row, population.shape[0]):
        if station.exhausted:
            return False
        evaluation = station.evaluate(population[row])
        population[row] = evaluation.candidate
        if evaluation.feasible:
            scores[row] = evaluation.objective if maximize else -evaluation.objective
        else:
            scores[row] = -np.inf
    return True


def recycle(
    problem: Dumpster,
    population_size: int = 50,
    generations: int = 100,
    *,
    max_evaluations: int | None = None,
    crossover_probability: float = 0.9,
    mutation_probability: float | None = None,
    tournament_size: int = 2,
    elitism: int = 1,
    seed: int | None = None,
) -> WeighStation:
    """Run the Genetic Algorithm (:class:`Recycler`) on a binary problem.

    Shorthand for ``Recycler(...).solve(problem)``; see :class:`Recycler`
    for the parameters.
    """
    return Recycler(
        population_size,
        generations,
        max_evaluations=max_evaluations,
        crossover_probability=crossover_probability,
        mutation_probability=mutation_probability,
        tournament_size=tournament_size,
        elitism=elitism,
        seed=seed,
    ).solve(problem)
