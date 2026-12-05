import json
import math

import numpy as np
import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from trashtruck import (
    ParticleSwarmOptimization,
    SludgeTank,
    Status,
    TerminationReason,
    TrashPandas,
    scavenge,
)
from trashtruck.exceptions import ObjectiveError
from trashtruck.trash_pandas import DEFAULT_ACCELERATION, DEFAULT_INERTIA, _constriction_coefficient


def sphere(x):
    return float((x**2).sum())


def rastrigin(x):
    return float(10 * x.size + (x**2 - 10 * np.cos(2 * np.pi * x)).sum())


def sphere_tank(dimensions=5, bound=5.0, **kwargs):
    return SludgeTank([-bound] * dimensions, [bound] * dimensions, sphere, "minimize", **kwargs)


class TestConfiguration:
    def test_alias(self):
        assert ParticleSwarmOptimization is TrashPandas

    def test_defaults(self):
        swarm = TrashPandas()
        assert swarm.swarm_size == 30 and swarm.iterations == 100
        assert swarm.max_evaluations is None and swarm.seed is None
        assert swarm.inertia == DEFAULT_INERTIA and swarm.cognitive == swarm.social == DEFAULT_ACCELERATION
        assert swarm.velocity_clamp == 1.0

    def test_constriction_defaults(self):
        # Clerc and Kennedy's coefficient for phi = 4.1, in inertia-weight form.
        assert _constriction_coefficient(4.1) == pytest.approx(0.729843788)
        assert DEFAULT_INERTIA == pytest.approx(0.7298, abs=1e-4)
        assert DEFAULT_ACCELERATION == pytest.approx(1.4962, abs=1e-4)

    @pytest.mark.parametrize(
        "kwargs, error",
        [
            (dict(swarm_size=0), ValueError),
            (dict(swarm_size=2.0), TypeError),
            (dict(iterations=-1), ValueError),
            (dict(max_evaluations=0), ValueError),
            (dict(inertia=-0.1), ValueError),
            (dict(inertia=math.nan), ValueError),
            (dict(cognitive=-1), ValueError),
            (dict(social=math.inf), ValueError),
            (dict(social="2"), TypeError),
            (dict(velocity_clamp=0.0), ValueError),
            (dict(velocity_clamp=True), TypeError),
            (dict(seed=-1), ValueError),
        ],
    )
    def test_invalid_configuration(self, kwargs, error):
        with pytest.raises(error):
            TrashPandas(**kwargs)

    def test_rejects_binary_problem(self, one_max):
        with pytest.raises(TypeError, match="SludgeTank"):
            scavenge(one_max, seed=0)

    def test_rejects_non_problem(self):
        with pytest.raises(TypeError):
            TrashPandas().solve("tank")


class TestRuns:
    def test_minimizes_sphere(self):
        result = scavenge(sphere_tank(), iterations=200, seed=1)
        assert result.best_objective < 1e-6
        assert result.algorithm == "Particle Swarm Optimization"
        assert result.status is Status.FEASIBLE  # a heuristic never claims OPTIMAL
        assert result.best_objective == sphere(np.array(result.best_solution))

    def test_maximizes(self):
        tank = SludgeTank([-3.0, -3.0], [3.0, 3.0], lambda x: -float(((x - 1.0) ** 2).sum()), "maximize")
        result = scavenge(tank, iterations=150, seed=3)
        assert result.best_objective > -1e-6
        assert result.best_solution == pytest.approx((1.0, 1.0), abs=1e-3)

    def test_optimum_on_the_boundary(self):
        tank = SludgeTank([0.0, 0.0], [1.0, 1.0], lambda x: float(x.sum()), "maximize")
        result = scavenge(tank, iterations=50, seed=5)
        assert result.best_solution == (1.0, 1.0)

    def test_multimodal_rastrigin_improves_on_random_start(self):
        tank = SludgeTank([-5.12] * 4, [5.12] * 4, rastrigin, "minimize")
        start = scavenge(tank, iterations=0, seed=8).best_objective
        result = scavenge(tank, iterations=300, seed=8)
        assert result.best_objective < start
        assert result.best_objective < 10.0

    def test_counts_and_iterations(self):
        result = scavenge(sphere_tank(), swarm_size=10, iterations=7, seed=0)
        assert result.evaluations == 10 * (7 + 1)
        assert result.iterations == 7
        assert result.termination_reason is TerminationReason.ITERATION_LIMIT

    def test_zero_iterations_evaluates_initial_swarm_only(self):
        result = scavenge(sphere_tank(), swarm_size=6, iterations=0, seed=0)
        assert result.evaluations == 6 and result.iterations == 0
        assert result.termination_reason is TerminationReason.ITERATION_LIMIT

    def test_single_particle(self):
        result = scavenge(sphere_tank(), swarm_size=1, iterations=20, seed=0)
        assert result.evaluations == 21 and result.is_feasible

    def test_solution_is_a_tuple_of_floats_and_json_ready(self):
        result = scavenge(sphere_tank(dimensions=3), swarm_size=5, iterations=3, seed=2)
        assert len(result.best_solution) == 3
        assert all(type(value) is float for value in result.best_solution)
        data = json.loads(json.dumps(result.to_dict()))
        assert data["best_solution"] == list(result.best_solution)
        assert data["termination_reason"] == "ITERATION_LIMIT"


class TestBudget:
    def test_budget_stops_mid_iteration(self):
        result = scavenge(sphere_tank(), swarm_size=10, iterations=100, max_evaluations=35, seed=0)
        assert result.evaluations == 35
        assert result.iterations == 2  # the third iteration was cut off and is not counted
        assert result.termination_reason is TerminationReason.EVALUATION_BUDGET

    def test_budget_stops_during_initial_swarm(self):
        result = scavenge(sphere_tank(), swarm_size=10, max_evaluations=4, seed=0)
        assert result.evaluations == 4 and result.iterations == 0
        assert result.termination_reason is TerminationReason.EVALUATION_BUDGET

    def test_budget_exactly_at_iteration_boundary(self):
        result = scavenge(sphere_tank(), swarm_size=10, iterations=100, max_evaluations=30, seed=0)
        assert result.evaluations == 30 and result.iterations == 2
        assert result.termination_reason is TerminationReason.EVALUATION_BUDGET

    def test_iteration_limit_wins_when_budget_is_larger(self):
        result = scavenge(sphere_tank(), swarm_size=10, iterations=3, max_evaluations=1000, seed=0)
        assert result.evaluations == 40
        assert result.termination_reason is TerminationReason.ITERATION_LIMIT


class TestReproducibility:
    def test_seeded_runs_are_identical(self):
        first = scavenge(sphere_tank(), iterations=20, seed=11)
        second = TrashPandas(iterations=20, seed=11).solve(sphere_tank())
        assert first.best_solution == second.best_solution and first.seed == 11

    def test_different_seeds_differ(self):
        assert (
            scavenge(sphere_tank(), iterations=5, seed=1).best_solution
            != scavenge(sphere_tank(), iterations=5, seed=2).best_solution
        )

    def test_unseeded_run_reports_replayable_seed(self):
        first = scavenge(sphere_tank(), iterations=5)
        assert first.seed is not None
        assert scavenge(sphere_tank(), iterations=5, seed=first.seed).best_solution == first.best_solution

    def test_instance_is_reusable(self):
        swarm = TrashPandas(iterations=10, seed=4)
        assert swarm.solve(sphere_tank()).best_solution == swarm.solve(sphere_tank()).best_solution

    def test_global_numpy_state_untouched(self):
        np.random.seed(123)
        expected = np.random.random()
        np.random.seed(123)
        scavenge(sphere_tank(), iterations=5, seed=0)
        assert np.random.random() == expected


class TestConstraints:
    def test_feasibility_respected(self):
        # Minimize the sphere subject to x0 + x1 >= 1; the optimum is (0.5, 0.5) with value 0.5.
        tank = SludgeTank([-2.0, -2.0], [2.0, 2.0], sphere, "minimize", feasibility=lambda x: x[0] + x[1] >= 1.0)
        result = scavenge(tank, swarm_size=40, iterations=200, seed=6)
        assert result.is_feasible
        assert sum(result.best_solution) >= 1.0
        assert result.best_objective == pytest.approx(0.5, abs=1e-3)

    def test_no_feasible_solution(self):
        tank = sphere_tank(dimensions=2, feasibility=lambda x: False)
        result = scavenge(tank, swarm_size=5, iterations=4, seed=0)
        assert result.status is Status.NO_SOLUTION
        assert result.best_solution is None and result.best_objective is None
        assert result.evaluations == 25

    def test_repair_is_lamarckian(self):
        # Repair projects onto x0 >= 0.5, so every evaluated candidate satisfies it.
        seen = []

        def objective(x):
            seen.append(float(x[0]))
            return sphere(x)

        tank = SludgeTank([-1.0, -1.0], [1.0, 1.0], objective, "minimize", repair=lambda x: [max(x[0], 0.5), x[1]])
        result = scavenge(tank, swarm_size=8, iterations=30, seed=9)
        assert min(seen) >= 0.5
        assert result.best_solution[0] == pytest.approx(0.5)

    def test_objective_errors_propagate(self):
        def broken(x):
            raise RuntimeError("raccoon got stuck")

        with pytest.raises(ObjectiveError, match="raccoon"):
            scavenge(SludgeTank([0.0], [1.0], broken, "minimize"), seed=0)


@settings(max_examples=40, deadline=None)
@given(
    seed=st.integers(0, 2**32),
    dimensions=st.integers(1, 4),
    swarm_size=st.integers(1, 8),
    inertia=st.floats(0.0, 1.5),
    velocity_clamp=st.floats(0.01, 3.0),
)
def test_every_evaluated_position_stays_within_bounds(seed, dimensions, swarm_size, inertia, velocity_clamp):
    lower = np.linspace(-3.0, 0.0, dimensions)
    upper = lower + np.linspace(0.5, 4.0, dimensions)
    positions = []

    def objective(x):
        positions.append(x.copy())
        return float(np.abs(x).sum())

    tank = SludgeTank(lower, upper, objective, "maximize")
    result = scavenge(
        tank, swarm_size=swarm_size, iterations=10, inertia=inertia, velocity_clamp=velocity_clamp, seed=seed
    )
    stacked = np.array(positions)
    assert np.all(stacked >= lower) and np.all(stacked <= upper)
    assert result.evaluations == len(positions) == swarm_size * 11
    assert result.best_objective == max(float(np.abs(p).sum()) for p in positions)
