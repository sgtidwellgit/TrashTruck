import numpy as np
import pytest

from trashtruck import (
    Dumpster,
    GeneticAlgorithm,
    KnapsackDumpster,
    Recycler,
    Status,
    TerminationReason,
    compact,
    recycle,
)
from trashtruck.recycler import bit_flip_mutation, single_point_crossover, tournament_select


def count_ones(bag):
    return int(bag.sum())


class TestConfiguration:
    def test_defaults(self):
        recycler = Recycler()
        assert recycler.population_size == 50 and recycler.generations == 100
        assert recycler.mutation_probability is None and recycler.elitism == 1

    @pytest.mark.parametrize(
        "kwargs, error",
        [
            (dict(population_size=1), ValueError),
            (dict(population_size=2.5), TypeError),
            (dict(population_size=True), TypeError),
            (dict(generations=-1), ValueError),
            (dict(max_evaluations=0), ValueError),
            (dict(crossover_probability=1.5), ValueError),
            (dict(crossover_probability=-0.1), ValueError),
            (dict(crossover_probability="0.5"), TypeError),
            (dict(mutation_probability=2), ValueError),
            (dict(tournament_size=0), ValueError),
            (dict(elitism=-1), ValueError),
            (dict(population_size=4, elitism=4), ValueError),
            (dict(seed=-1), ValueError),
            (dict(seed=1.5), TypeError),
        ],
    )
    def test_invalid(self, kwargs, error):
        with pytest.raises(error):
            Recycler(**kwargs)

    def test_rejects_non_problem(self):
        with pytest.raises(TypeError, match="Dumpster"):
            Recycler(seed=1).solve([1, 2, 3])


class TestOperators:
    def test_tournament_picks_best_contestant(self):
        scores = np.array([1.0, 5.0, 3.0])
        rng = np.random.default_rng(0)
        # With tournament size far above the population, the best is always drawn.
        assert all(tournament_select(scores, 50, rng) == 1 for _ in range(20))

    def test_tournament_size_one_is_uniform(self):
        scores = np.array([0.0, 100.0])
        rng = np.random.default_rng(0)
        picks = [tournament_select(scores, 1, rng) for _ in range(400)]
        assert 0.35 < np.mean(picks) < 0.65

    def test_tournament_prefers_feasible(self):
        scores = np.array([-np.inf, -10.0])
        rng = np.random.default_rng(0)
        assert all(tournament_select(scores, 30, rng) == 1 for _ in range(10))

    def test_single_point_crossover_swaps_tails(self):
        first = np.zeros(8, dtype=np.int8)
        second = np.ones(8, dtype=np.int8)
        child_one, child_two = single_point_crossover(first, second, np.random.default_rng(3))
        cut = int(np.argmax(child_one))  # first position taken from the all-ones parent
        assert 1 <= cut <= 7
        assert child_one.tolist() == [0] * cut + [1] * (8 - cut)
        assert child_two.tolist() == [1] * cut + [0] * (8 - cut)

    def test_crossover_preserves_gene_counts(self):
        rng = np.random.default_rng(1)
        for _ in range(50):
            first, second = rng.integers(0, 2, 10).astype(np.int8), rng.integers(0, 2, 10).astype(np.int8)
            child_one, child_two = single_point_crossover(first, second, rng)
            assert np.array_equal(child_one + child_two, first + second)

    def test_crossover_single_gene_returns_copies(self):
        first, second = np.array([0], dtype=np.int8), np.array([1], dtype=np.int8)
        child_one, child_two = single_point_crossover(first, second, np.random.default_rng(0))
        assert child_one.tolist() == [0] and child_two.tolist() == [1]
        child_one[0] = 1
        assert first[0] == 0

    def test_mutation_probability_zero_and_one(self):
        bag = np.array([0, 1, 0, 1], dtype=np.int8)
        rng = np.random.default_rng(0)
        assert bit_flip_mutation(bag, 0.0, rng).tolist() == [0, 1, 0, 1]
        assert bit_flip_mutation(bag, 1.0, rng).tolist() == [1, 0, 1, 0]
        assert bag.tolist() == [0, 1, 0, 1]

    def test_mutation_is_per_gene(self):
        bag = np.zeros(20_000, dtype=np.int8)
        flipped = bit_flip_mutation(bag, 0.1, np.random.default_rng(0))
        assert flipped.dtype == np.int8
        assert 0.09 < flipped.mean() < 0.11


class TestSolve:
    def test_seeded_runs_are_identical(self, small_knapsack):
        first = recycle(small_knapsack, population_size=20, generations=15, seed=7)
        second = recycle(small_knapsack, population_size=20, generations=15, seed=7)
        assert first.best_solution == second.best_solution
        assert first.best_objective == second.best_objective
        assert first.evaluations == second.evaluations and first.seed == 7

    def test_reused_instance_does_not_leak_state(self, one_max):
        recycler = Recycler(population_size=10, generations=5, seed=3)
        first = recycler.solve(one_max)
        second = recycler.solve(one_max)
        assert first.to_dict() | {"execution_time": 0} == second.to_dict() | {"execution_time": 0}

    def test_different_seeds_explore_differently(self):
        dumpster = Dumpster(dimensions=40, objective=count_ones, direction="maximize")
        results = {recycle(dumpster, population_size=6, generations=2, seed=seed).best_solution for seed in range(5)}
        assert len(results) > 1

    def test_unseeded_run_reports_its_seed_and_can_be_replayed(self, one_max):
        first = recycle(one_max, population_size=10, generations=5)
        assert isinstance(first.seed, int) and first.seed >= 0
        replay = recycle(one_max, population_size=10, generations=5, seed=first.seed)
        assert replay.best_solution == first.best_solution

    def test_result_fields(self, one_max):
        result = recycle(one_max, population_size=10, generations=4, seed=1)
        assert result.algorithm == "Genetic Algorithm"
        assert result.status is Status.FEASIBLE
        assert result.termination_reason is TerminationReason.GENERATION_LIMIT
        assert result.iterations == 4
        assert result.evaluations == 10 + 4 * 9  # initial population, then 9 children per generation
        assert result.execution_time >= 0
        assert result.best_objective == sum(result.best_solution)

    def test_never_claims_optimal(self, small_knapsack):
        result = recycle(small_knapsack, population_size=30, generations=50, seed=0)
        assert result.status is Status.FEASIBLE
        assert result.best_objective <= compact(small_knapsack).best_objective

    def test_one_max_improves_over_generations(self):
        dumpster = Dumpster(dimensions=30, objective=count_ones, direction="maximize")
        early = recycle(dumpster, population_size=20, generations=0, seed=11).best_objective
        late = recycle(dumpster, population_size=20, generations=60, seed=11).best_objective
        assert late >= early  # elitism keeps the best, so it cannot get worse
        assert late > early

    def test_minimization(self):
        dumpster = Dumpster(dimensions=10, objective=count_ones, direction="minimize")
        result = recycle(dumpster, population_size=20, generations=40, seed=2)
        early = recycle(dumpster, population_size=20, generations=0, seed=2)
        assert result.best_objective <= early.best_objective
        assert result.best_objective == sum(result.best_solution)

    def test_zero_generations_evaluates_initial_population_only(self, one_max):
        result = recycle(one_max, population_size=8, generations=0, seed=1)
        assert result.evaluations == 8 and result.iterations == 0
        assert result.termination_reason is TerminationReason.GENERATION_LIMIT

    def test_single_variable_problem(self):
        dumpster = Dumpster(dimensions=1, objective=count_ones, direction="maximize")
        result = recycle(dumpster, population_size=4, generations=10, seed=0)
        assert result.best_solution == (1,) and result.best_objective == 1.0

    @pytest.mark.parametrize("population_size, elitism", [(7, 1), (5, 0), (9, 2), (2, 1)])
    def test_odd_and_small_populations(self, one_max, population_size, elitism):
        result = recycle(one_max, population_size=population_size, generations=3, elitism=elitism, seed=4)
        assert result.evaluations == population_size + 3 * (population_size - elitism)

    def test_elitism_never_loses_the_best(self):
        dumpster = Dumpster(dimensions=25, objective=count_ones, direction="maximize")
        best = [
            recycle(dumpster, population_size=10, generations=g, elitism=1, mutation_probability=0.5, seed=9)
            .best_objective
            for g in range(0, 12)
        ]
        assert best == sorted(best)

    def test_elites_are_not_re_evaluated(self, one_max):
        no_elites = recycle(one_max, population_size=10, generations=3, elitism=0, seed=1)
        three_elites = recycle(one_max, population_size=10, generations=3, elitism=3, seed=1)
        assert no_elites.evaluations == 40 and three_elites.evaluations == 31


class TestBudget:
    def test_budget_stops_mid_generation(self, one_max):
        result = recycle(one_max, population_size=10, generations=100, max_evaluations=25, seed=1)
        assert result.evaluations == 25
        assert result.termination_reason is TerminationReason.EVALUATION_BUDGET
        assert result.iterations == 1  # 10 initial + 9 in generation 1 = 19; generation 2 was cut short

    def test_budget_smaller_than_population(self, one_max):
        result = recycle(one_max, population_size=10, generations=5, max_evaluations=4, seed=1)
        assert result.evaluations == 4 and result.iterations == 0
        assert result.termination_reason is TerminationReason.EVALUATION_BUDGET

    def test_budget_exactly_at_generation_boundary(self, one_max):
        result = recycle(one_max, population_size=10, generations=5, max_evaluations=28, seed=1)
        assert result.evaluations == 28 and result.iterations == 2
        assert result.termination_reason is TerminationReason.EVALUATION_BUDGET

    def test_generation_limit_wins_when_reached_first(self, one_max):
        result = recycle(one_max, population_size=10, generations=2, max_evaluations=1000, seed=1)
        assert result.evaluations == 28
        assert result.termination_reason is TerminationReason.GENERATION_LIMIT


class TestFeasibility:
    def test_infeasible_candidates_never_reported(self):
        dumpster = Dumpster(
            dimensions=12, objective=count_ones, direction="maximize", feasibility=lambda bag: bag.sum() <= 4
        )
        result = recycle(dumpster, population_size=20, generations=20, seed=5)
        assert result.is_feasible
        assert sum(result.best_solution) <= 4
        assert dumpster.is_feasible(result.best_solution)

    def test_no_feasible_solution(self):
        dumpster = Dumpster(dimensions=5, objective=count_ones, direction="maximize", feasibility=lambda bag: False)
        result = recycle(dumpster, population_size=6, generations=3, seed=0)
        assert result.status is Status.NO_SOLUTION
        assert result.best_solution is None and result.best_objective is None
        assert not result.is_feasible

    def test_repair_keeps_knapsack_population_feasible(self, small_knapsack):
        result = recycle(small_knapsack, population_size=10, generations=5, seed=0)
        assert small_knapsack.is_feasible(result.best_solution)

    def test_without_repair_still_reports_only_feasible(self):
        dumpster = KnapsackDumpster(values=[5, 4, 3, 2], weights=[4, 3, 2, 1], capacity=5, repair=False)
        result = recycle(dumpster, population_size=12, generations=10, seed=3)
        if result.is_feasible:
            assert dumpster.is_feasible(result.best_solution)


def test_themed_and_descriptive_share_implementation(small_knapsack):
    assert GeneticAlgorithm is Recycler
    themed = recycle(small_knapsack, population_size=12, generations=6, seed=21)
    descriptive = GeneticAlgorithm(population_size=12, generations=6, seed=21).solve(small_knapsack)
    assert themed.best_solution == descriptive.best_solution
    assert themed.evaluations == descriptive.evaluations
