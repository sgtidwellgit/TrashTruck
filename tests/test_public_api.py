import importlib.metadata
import json
import logging

import pytest

import trashtruck

THEMED_TO_DESCRIPTIVE = {
    "Dumpster": "BinaryOptimizationProblem",
    "KnapsackDumpster": "KnapsackProblem",
    "SludgeTank": "ContinuousOptimizationProblem",
    "Sludge": "ContinuousCandidate",
    "TrashBag": "BinaryCandidate",
    "SortingStation": "ObjectiveEvaluator",
    "WeighStation": "OptimizationResult",
    "Recycler": "GeneticAlgorithm",
    "DumpsterDiver": "RandomSearch",
    "GarbagePicker": "GreedyKnapsack",
    "TrashCompactor": "DynamicProgrammingKnapsack",
    "Landfill": "BruteForceKnapsack",
    "TrashPandas": "ParticleSwarmOptimization",
}

CONVENIENCE = {
    "recycle": "recycler",
    "dive": "dumpster_diver",
    "pick": "garbage_picker",
    "compact": "trash_compactor",
    "haul": "landfill",
    "scavenge": "trash_pandas",
}


def test_themed_and_descriptive_names_are_identical_objects():
    for themed, descriptive in THEMED_TO_DESCRIPTIVE.items():
        assert getattr(trashtruck, themed) is getattr(trashtruck, descriptive), themed


def test_themed_imports():
    from trashtruck import (  # noqa: F401
        Dumpster,
        DumpsterDiver,
        GarbagePicker,
        KnapsackDumpster,
        Landfill,
        Recycler,
        Sludge,
        SludgeTank,
        SortingStation,
        TrashBag,
        TrashCompactor,
        TrashPandas,
        WeighStation,
        compact,
        dive,
        haul,
        pick,
        recycle,
        scavenge,
    )


def test_descriptive_imports():
    from trashtruck import (  # noqa: F401
        BinaryOptimizationProblem,
        BruteForceKnapsack,
        ContinuousCandidate,
        ContinuousOptimizationProblem,
        DynamicProgrammingKnapsack,
        GeneticAlgorithm,
        GreedyKnapsack,
        KnapsackProblem,
        OptimizationResult,
        ParticleSwarmOptimization,
        RandomSearch,
    )


def test_convenience_functions_live_in_their_themed_modules():
    for function, module in CONVENIENCE.items():
        assert getattr(trashtruck, function).__module__ == f"trashtruck.{module}"


def test_all_is_complete_and_importable():
    for name in trashtruck.__all__:
        assert hasattr(trashtruck, name), name
    for name in list(THEMED_TO_DESCRIPTIVE) + list(THEMED_TO_DESCRIPTIVE.values()) + list(CONVENIENCE):
        assert name in trashtruck.__all__, name


def test_version_matches_distribution_metadata():
    assert trashtruck.__version__ == "2026.12.3"
    assert importlib.metadata.version("trashtruck") == trashtruck.__version__


def test_library_does_not_configure_root_logging():
    assert logging.getLogger("trashtruck").handlers
    assert all(isinstance(handler, logging.NullHandler) for handler in logging.getLogger("trashtruck").handlers)


def test_readme_style_knapsack_workflow():
    dumpster = trashtruck.KnapsackDumpster(values=[10, 20, 30, 40], weights=[5, 10, 15, 20], capacity=30)
    results = [
        trashtruck.recycle(dumpster, population_size=50, generations=100, seed=42),
        trashtruck.dive(dumpster, max_evaluations=1000, seed=42),
        trashtruck.pick(dumpster),
        trashtruck.compact(dumpster),
        trashtruck.haul(dumpster),
    ]
    optimum = trashtruck.compact(dumpster).best_objective
    for result in results:
        assert result.is_feasible
        assert result.best_objective <= optimum
        json.dumps(result.to_dict())
    assert [result.status.value for result in results] == ["FEASIBLE", "FEASIBLE", "FEASIBLE", "OPTIMAL", "OPTIMAL"]


def test_descriptive_workflow_matches_themed():
    problem = trashtruck.KnapsackProblem(values=[10, 20, 30, 40], weights=[5, 10, 15, 20], capacity=30)
    genetic = trashtruck.GeneticAlgorithm(population_size=50, generations=100, seed=42).solve(problem)
    themed = trashtruck.recycle(problem, population_size=50, generations=100, seed=42)
    assert genetic.best_solution == themed.best_solution
    assert trashtruck.DynamicProgrammingKnapsack().solve(problem).best_objective == 60.0


def test_custom_binary_problem_workflow():
    dumpster = trashtruck.Dumpster(dimensions=20, objective=lambda bag: sum(bag), direction="maximize")
    result = trashtruck.recycle(dumpster, population_size=50, generations=100, seed=42)
    assert result.best_objective == sum(result.best_solution)
    assert len(result.best_solution) == 20


def test_continuous_workflow_themed_and_descriptive():
    tank = trashtruck.SludgeTank(
        lower=[-5.0, -5.0], upper=[5.0, 5.0], objective=lambda x: float((x**2).sum()), direction="minimize"
    )
    themed = trashtruck.scavenge(tank, swarm_size=20, iterations=50, seed=42)
    problem = trashtruck.ContinuousOptimizationProblem(
        lower=[-5.0, -5.0], upper=[5.0, 5.0], objective=lambda x: float((x**2).sum()), direction="minimize"
    )
    descriptive = trashtruck.ParticleSwarmOptimization(swarm_size=20, iterations=50, seed=42).solve(problem)
    assert themed.best_solution == descriptive.best_solution
    assert themed.status.value == "FEASIBLE"
    json.dumps(themed.to_dict())


def test_algorithms_reject_the_other_representation():
    tank = trashtruck.SludgeTank([0.0], [1.0], lambda x: float(x[0]), "maximize")
    binary = trashtruck.Dumpster(dimensions=3, objective=lambda bag: int(bag.sum()), direction="maximize")
    for run in (trashtruck.recycle, lambda p: trashtruck.dive(p, 10), trashtruck.pick, trashtruck.compact,
                trashtruck.haul):
        with pytest.raises(TypeError):
            run(tank)
    with pytest.raises(TypeError):
        trashtruck.scavenge(binary)
