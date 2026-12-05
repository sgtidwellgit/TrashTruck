# Changelog

All notable changes to TrashTruck are documented here. Format loosely
follows [Keep a Changelog](https://keepachangelog.com/). TrashTruck uses
calendar versioning (`YYYY.M.D`).

## [Unreleased]

### Added

- `sludge_tank`: `SludgeTank` / `ContinuousOptimizationProblem`, a
  box-constrained continuous problem built from finite lower and upper
  bounds, a user objective, a direction, and optional feasibility and repair
  functions. `Sludge` / `ContinuousCandidate`, the `float64` candidate type
  alias.
- `trash_pandas`: `scavenge()` / `TrashPandas` / `ParticleSwarmOptimization`,
  global-best Particle Swarm Optimization with an inertia weight,
  constriction-equivalent default coefficients, velocity clamping, boundary
  handling, evaluation budgets and seeding. Continuous problems only.
- `TerminationReason.ITERATION_LIMIT`.
- `examples/continuous_example.py`.

### Changed

- `SortingStation` and `WeighStation` handle continuous problems;
  `best_solution` holds floats for them.
- The function handling shared by `Dumpster` and `SludgeTank` moved into a
  private base class. `Dumpster`'s public behaviour is unchanged.

- CI now tests Python 3.14 (Ubuntu, Windows, macOS) and uses Node 24 based
  GitHub Actions (`actions/checkout@v7`, `actions/setup-python@v7`).
- Added the Python 3.14 classifier.

## [2026.12.3] - 2026-12-03

First release. A small, working binary-optimization foundation.

### Added

- `dumpster`: `Dumpster` / `BinaryOptimizationProblem`, a general binary
  problem built from a user objective, a direction, and optional feasibility
  and repair functions. `KnapsackDumpster` / `KnapsackProblem`, the 0/1
  Knapsack problem with input validation, total value and weight, selected
  items, and a built-in greedy repair.
- `trash_bag`: `TrashBag` / `BinaryCandidate` type alias plus validation,
  creation, copying and seeded random generation of binary candidates.
- `sorting_station`: `SortingStation` / `ObjectiveEvaluator`, which runs
  objective and feasibility checks, applies repair, counts evaluations,
  enforces evaluation budgets, and tracks the best feasible candidate.
- `weigh_station`: `WeighStation` / `OptimizationResult`, the standardized
  result with `Status` (`OPTIMAL`, `FEASIBLE`, `NO_SOLUTION`),
  `TerminationReason`, and JSON-ready `to_dict()`.
- `recycler`: `recycle()` / `Recycler` / `GeneticAlgorithm`, a generational
  Genetic Algorithm with tournament selection, single-point crossover,
  per-gene bit-flip mutation, elitism, evaluation budgets and seeding.
- `dumpster_diver`: `dive()` / `DumpsterDiver` / `RandomSearch`, budgeted,
  seeded Random Search.
- `garbage_picker`: `pick()` / `GarbagePicker` / `GreedyKnapsack`, the
  extended greedy Knapsack algorithm (at least ½ of the optimum).
- `trash_compactor`: `compact()` / `TrashCompactor` /
  `DynamicProgrammingKnapsack`, exact dynamic programming with item
  reconstruction and a memory safety limit.
- `landfill`: `haul()` / `Landfill` / `BruteForceKnapsack`, exhaustive
  enumeration with a problem-size safety limit.
- `exceptions`: `TrashTruckError`, `ObjectiveError`,
  `EvaluationBudgetExhausted`, `ProblemTooLarge`.
- Runnable examples in `examples/`.
- Python 3.11+; NumPy is the only runtime dependency.
