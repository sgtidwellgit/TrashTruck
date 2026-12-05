"""Trash Pandas — Particle Swarm Optimization for continuous problems.

A gang of raccoons (trash pandas) scavenges a neighborhood. Each one
remembers the best bin it has found, hears about the best bin any of them
has found, and keeps moving toward a mix of both. Technically this is
**Particle Swarm Optimization (PSO)**, introduced by Kennedy and Eberhart
(1995), in its *global-best* form with an *inertia weight* (Shi and
Eberhart, 1998):

1. Place ``swarm_size`` particles uniformly at random inside the bounds,
   give each a random initial velocity, and evaluate them. Each particle's
   starting position is its *personal best*; the best personal best is the
   swarm's *global best*.
2. Repeat for ``iterations`` iterations. For every particle ``i`` and
   variable ``j``, with fresh uniform random numbers ``r1, r2`` in [0, 1)::

       v[i, j] = w * v[i, j]
                 + c1 * r1 * (personal_best[i, j] - x[i, j])
                 + c2 * r2 * (global_best[j] - x[i, j])
       x[i, j] = x[i, j] + v[i, j]

   where ``w`` is ``inertia``, ``c1`` is ``cognitive`` and ``c2`` is
   ``social``. Then evaluate every particle and update the personal bests.
   The global best is updated once per iteration, after the whole swarm has
   moved (synchronous update).
3. Stop when the iteration limit is reached or the objective evaluation
   budget runs out, whichever happens first.

Implementation details I chose (recorded in ``PROJECT.md`` §10):

* **Defaults.** ``inertia ≈ 0.7298`` and ``cognitive = social ≈ 1.4962``.
  These come from Clerc and Kennedy's (2002) constriction coefficient
  ``χ = 2 / |2 - φ - sqrt(φ² - 4φ)|`` with the commonly used setting
  ``φ = 4.1`` (``c1 = c2 = 2.05``), written in inertia-weight form
  (``w = χ``, ``c1 = c2 = 2.05 χ``). They are a standard starting point,
  not values tuned for any problem.
* **Velocity clamp.** Each velocity component is limited to
  ``velocity_clamp`` times the width of that variable's range.
* **Initial velocity.** Half the difference between the particle's start
  and a second uniformly random point in the bounds, so no particle starts
  by flying out of the box.
* **Bounds.** A particle that would leave the box is placed on the
  boundary it crossed, and that velocity component is set to zero.
* **Constraints.** Comparison is feasibility-first, as in the Genetic
  Algorithm: any feasible position beats any infeasible one, feasible
  positions are compared by objective value, and infeasible positions are
  all equally bad. A personal best is replaced only by a strictly better
  position. If the problem defines a repair function, every new position is
  repaired before evaluation and the repaired position replaces it.

References:
    J. Kennedy and R. Eberhart, "Particle swarm optimization," *Proc.
    ICNN'95 — International Conference on Neural Networks*, vol. 4,
    pp. 1942–1948, 1995. doi:10.1109/ICNN.1995.488968

    Y. Shi and R. Eberhart, "A modified particle swarm optimizer," *1998
    IEEE International Conference on Evolutionary Computation*, pp. 69–73,
    1998. doi:10.1109/ICEC.1998.699146

    M. Clerc and J. Kennedy, "The particle swarm — explosion, stability, and
    convergence in a multidimensional complex space," *IEEE Transactions on
    Evolutionary Computation*, 6(1):58–73, 2002. doi:10.1109/4235.985692

Supported representation: continuous, box-constrained
(:class:`~trashtruck.SludgeTank`). Binary problems are not supported.

Limitations: PSO is a heuristic. It gives no guarantee of finding the
optimum and never proves optimality, so its results have status
``FEASIBLE`` (or ``NO_SOLUTION``), never ``OPTIMAL``. The global-best swarm
can converge prematurely on multimodal problems. If every particle is
infeasible, there is no feasible position to steer toward; a
constraint-violation measure for that case is future work
(``quality_control``).
"""

from __future__ import annotations

import logging
import math
import time

import numpy as np
import numpy.typing as npt

from trashtruck._checks import (
    check_int,
    check_optional_int,
    check_real,
    check_seed,
    resolve_seed,
    result_from_station,
)
from trashtruck.sludge_tank import SludgeTank
from trashtruck.sorting_station import SortingStation
from trashtruck.weigh_station import TerminationReason, WeighStation

__all__ = ["TrashPandas", "ParticleSwarmOptimization", "scavenge"]

logger = logging.getLogger(__name__)

ALGORITHM_NAME = "Particle Swarm Optimization"


def _constriction_coefficient(phi: float) -> float:
    """Clerc and Kennedy's constriction coefficient χ for ``phi = c1 + c2 > 4``."""
    return 2.0 / abs(2.0 - phi - math.sqrt(phi * phi - 4.0 * phi))


_CHI = _constriction_coefficient(4.1)
DEFAULT_INERTIA = _CHI
"""Default inertia weight, ``χ ≈ 0.7298``."""
DEFAULT_ACCELERATION = _CHI * 2.05
"""Default cognitive and social coefficient, ``2.05 χ ≈ 1.4962``."""


class TrashPandas:
    """Particle Swarm Optimization for continuous problems (``ParticleSwarmOptimization``).

    The instance holds configuration only. Every call to :meth:`solve` starts
    from fresh state with its own random generator, so one instance can be
    reused safely.

    Args:
        swarm_size: Number of particles (at least 1).
        iterations: Maximum number of iterations after the initial swarm is
            evaluated (at least 0).
        max_evaluations: Optional objective evaluation budget. The run stops
            as soon as it is spent, even partway through an iteration.
        inertia: Inertia weight ``w`` (at least 0).
        cognitive: Cognitive coefficient ``c1``, the pull toward each
            particle's own best position (at least 0).
        social: Social coefficient ``c2``, the pull toward the swarm's best
            position (at least 0).
        velocity_clamp: Largest velocity component, as a fraction of each
            variable's range (greater than 0).
        seed: Random seed (a non-negative integer) for a reproducible run.
            ``None`` draws a fresh seed, which is reported in the result.

    The defaults (30 particles, 100 iterations, constriction-equivalent
    coefficients, velocity clamp 1.0) are common starting points, not values
    tuned for any problem.
    """

    def __init__(
        self,
        swarm_size: int = 30,
        iterations: int = 100,
        *,
        max_evaluations: int | None = None,
        inertia: float = DEFAULT_INERTIA,
        cognitive: float = DEFAULT_ACCELERATION,
        social: float = DEFAULT_ACCELERATION,
        velocity_clamp: float = 1.0,
        seed: int | None = None,
    ) -> None:
        self.swarm_size = check_int("swarm_size", swarm_size, 1)
        self.iterations = check_int("iterations", iterations, 0)
        self.max_evaluations = check_optional_int("max_evaluations", max_evaluations, 1)
        self.inertia = check_real("inertia", inertia, 0.0)
        self.cognitive = check_real("cognitive", cognitive, 0.0)
        self.social = check_real("social", social, 0.0)
        self.velocity_clamp = check_real("velocity_clamp", velocity_clamp, 0.0, inclusive=False)
        self.seed = check_seed(seed)

    def solve(self, problem: SludgeTank) -> WeighStation:
        """Run Particle Swarm Optimization on a continuous problem and return the result."""
        if not isinstance(problem, SludgeTank):
            raise TypeError(
                "Particle Swarm Optimization needs a SludgeTank (continuous problem), "
                f"got {type(problem).__name__}."
            )
        start = time.perf_counter()
        seed = resolve_seed(self.seed)
        rng = np.random.default_rng(seed)
        station = SortingStation(problem, self.max_evaluations)
        lower, upper = problem.lower, problem.upper
        shape = (self.swarm_size, problem.dimensions)
        max_speed = self.velocity_clamp * (upper - lower)

        positions = rng.uniform(lower, upper, size=shape)
        velocities = np.clip((rng.uniform(lower, upper, size=shape) - positions) / 2.0, -max_speed, max_speed)
        scores = np.full(self.swarm_size, -np.inf)

        iteration = 0
        if not _evaluate_swarm(station, positions, scores):
            reason = TerminationReason.EVALUATION_BUDGET
        else:
            reason = TerminationReason.ITERATION_LIMIT
            best_positions = positions.copy()
            best_scores = scores.copy()
            while iteration < self.iterations:
                if station.exhausted:
                    reason = TerminationReason.EVALUATION_BUDGET
                    break
                leader = best_positions[int(np.argmax(best_scores))]  # first particle wins ties
                cognitive_pull = self.cognitive * rng.random(shape) * (best_positions - positions)
                social_pull = self.social * rng.random(shape) * (leader - positions)
                velocities = np.clip(
                    self.inertia * velocities + cognitive_pull + social_pull, -max_speed, max_speed
                )
                positions = positions + velocities
                outside = (positions < lower) | (positions > upper)
                positions = np.clip(positions, lower, upper)
                velocities[outside] = 0.0

                completed = _evaluate_swarm(station, positions, scores)
                improved = scores > best_scores
                best_positions[improved] = positions[improved]
                best_scores[improved] = scores[improved]
                if not completed:
                    reason = TerminationReason.EVALUATION_BUDGET
                    break
                iteration += 1

        logger.debug("Particle Swarm Optimization stopped (%s) after %d iterations.", reason.value, iteration)
        return result_from_station(ALGORITHM_NAME, station, iteration, time.perf_counter() - start, seed, reason)


ParticleSwarmOptimization = TrashPandas
"""Descriptive alias of :class:`TrashPandas`."""


def _evaluate_swarm(
    station: SortingStation,
    positions: npt.NDArray[np.float64],
    scores: npt.NDArray[np.float64],
) -> bool:
    """Evaluate every particle in place; return False if the budget ran out first.

    Each score is the objective turned into "larger is better" for feasible
    positions, and ``-inf`` for infeasible ones. Particles the budget did not
    reach get ``-inf``, so they cannot become personal bests.
    """
    maximize = station.problem.direction == "maximize"
    scores[:] = -np.inf
    for row in range(positions.shape[0]):
        if station.exhausted:
            return False
        evaluation = station.evaluate(positions[row])
        positions[row] = evaluation.candidate
        if evaluation.feasible:
            scores[row] = evaluation.objective if maximize else -evaluation.objective
    return True


def scavenge(
    problem: SludgeTank,
    swarm_size: int = 30,
    iterations: int = 100,
    *,
    max_evaluations: int | None = None,
    inertia: float = DEFAULT_INERTIA,
    cognitive: float = DEFAULT_ACCELERATION,
    social: float = DEFAULT_ACCELERATION,
    velocity_clamp: float = 1.0,
    seed: int | None = None,
) -> WeighStation:
    """Run Particle Swarm Optimization (:class:`TrashPandas`) on a continuous problem.

    Shorthand for ``TrashPandas(...).solve(problem)``; see
    :class:`TrashPandas` for the parameters.
    """
    return TrashPandas(
        swarm_size,
        iterations,
        max_evaluations=max_evaluations,
        inertia=inertia,
        cognitive=cognitive,
        social=social,
        velocity_clamp=velocity_clamp,
        seed=seed,
    ).solve(problem)
