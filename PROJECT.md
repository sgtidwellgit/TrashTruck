# TrashTruck — Project Charter

**Taking Out the Computational Trash.**

This document is the permanent, canonical charter for TrashTruck. If any
other record of the project's direction disagrees with it, this document
wins.

---

## 1. Project identity

| Property | Value |
|---|---|
| Project name | TrashTruck |
| PyPI distribution | `trashtruck` |
| Python import | `trashtruck` |
| GitHub repository | `sgtidwellgit/TrashTruck` |
| Initial version | `2026.12.3` |
| Versioning | Calendar Versioning, `YYYY.M.D` |
| License | MIT |
| Tagline | Taking Out the Computational Trash |
| Ecosystem | FoodTruck Python Tools |
| Language | Python |
| Minimum Python | 3.11 |
| Mandatory runtime dependencies | NumPy only |
| Naming theme | Waste collection, recycling, sorting, and disposal |

### History

The project began as **GarbageTruck**. That name is already registered on
PyPI by an unrelated project, so it was renamed **TrashTruck** before any
code was written. The preliminary research documents in `research/` keep
the GarbageTruck name as historical artifacts. They are not shipped in the
Python distribution.

### Versioning

TrashTruck uses calendar versioning in `YYYY.M.D` form, consistent with the
FoodTruck ecosystem. The first release is `2026.12.3`. Semantic versioning
(for example `0.1.0`) is not used. The version appears in `pyproject.toml`,
`trashtruck.__version__`, and `CHANGELOG.md`, and these must always agree.
Future release numbering follows the conventions set by the project owner.

---

## 2. Vision

TrashTruck is a standalone, vendor-neutral Python optimization toolkit that
provides reusable implementations of nature-inspired algorithms,
conventional optimization algorithms, metaheuristics, and combinatorial
optimization techniques.

- **Primary purpose:** let Python developers solve optimization problems
  without having to understand or independently implement the underlying
  mathematical algorithms.
- **Secondary purpose:** provide a scientifically rigorous framework for
  evaluating and comparing optimization strategies.

**Optimization toolkit first. Scientific experimentation framework second.**

The long-term goal is for a developer to:

1. Define an optimization problem.
2. Specify the objective function.
3. Define constraints.
4. Specify the solution representation.
5. Select one or more compatible optimization algorithms.
6. Execute the optimization process.
7. Receive a standardized, transparent optimization result.
8. Optionally compare algorithms using reproducible scientific measurements.

TrashTruck must stay useful to ordinary Python developers, researchers,
students, data scientists, AI engineers, software engineers, and enterprise
application developers. It is not meant to become a framework used only in
academic research.

> Every optimization problem contains potential treasures and computational
> trash. TrashTruck helps developers find the treasures and take out the trash.

Knapsack is the initial validation problem, not the identity or boundary of
the project. Continuous optimization is to be introduced early in subsequent
development.

---

## 3. Naming conventions

TrashTruck continues the FoodTruck tradition of creative, memorable names.
The theme is waste collection, recycling, garbage sorting, waste processing,
disposal, junkyards, scavenging, and recovering valuable materials.

Creative names must never cost technical clarity:

- Every themed module, class, and public function documents its recognized
  technical name in its docstring, type annotations, and examples.
- A developer who doesn't know the theme must still be able to tell which
  algorithm is running.
- Themed and descriptive APIs share **one** implementation. Descriptive
  names are aliases of the same object, never wrappers or copies.
- No class is created only to fill a naming slot when a function, type
  alias, or standard Python object fits better.
- No empty modules, classes, functions, or placeholders are created for
  future names.

### 3.1 Naming registry — implemented (2026.12.3)

| Module | Technical responsibility | Themed class | Descriptive alias | Public function |
|---|---|---|---|---|
| `dumpster` | Optimization problem definitions | `Dumpster` | `BinaryOptimizationProblem` | — |
| `dumpster` | 0/1 Knapsack problem | `KnapsackDumpster` | `KnapsackProblem` | — |
| `trash_bag` | Binary candidate representation | `TrashBag` (type alias) | `BinaryCandidate` | — |
| `sorting_station` | Objective/fitness evaluation and counting | `SortingStation` | `ObjectiveEvaluator` | — |
| `weigh_station` | Standardized optimization results | `WeighStation` | `OptimizationResult` | — |
| `recycler` | Genetic Algorithm | `Recycler` | `GeneticAlgorithm` | `recycle()` |
| `dumpster_diver` | Random Search | `DumpsterDiver` | `RandomSearch` | `dive()` |
| `garbage_picker` | Greedy Knapsack | `GarbagePicker` | `GreedyKnapsack` | `pick()` |
| `trash_compactor` | Dynamic Programming Knapsack | `TrashCompactor` | `DynamicProgrammingKnapsack` | `compact()` |
| `landfill` | Brute Force Knapsack enumeration | `Landfill` | `BruteForceKnapsack` | `haul()` |

Supporting, non-themed module: `exceptions` (`TrashTruckError`,
`ObjectiveError`, `EvaluationBudgetExhausted`, `ProblemTooLarge`).

### 3.1a Naming registry — implemented in Phase 2 (approved 2026-12-04, unreleased)

| Module | Technical responsibility | Themed class | Descriptive alias | Public function |
|---|---|---|---|---|
| `sludge_tank` | Box-constrained continuous problem definitions | `SludgeTank` | `ContinuousOptimizationProblem` | — |
| `sludge_tank` | Continuous candidate representation | `Sludge` (type alias) | `ContinuousCandidate` | — |
| `trash_pandas` | Particle Swarm Optimization | `TrashPandas` | `ParticleSwarmOptimization` | `scavenge()` |

`SludgeTank`/`Sludge` were chosen by the owner on 2026-12-04 (sludge flows
continuously, unlike discrete trash bags). `TerminationReason`
gained `ITERATION_LIMIT`.

### 3.2 Naming registry — reserved for future work

These names are **reserved assignments, not authorization to implement**.
Nothing exists for them in the code. Do not reuse them for unrelated
functionality.

| Future module | Technical responsibility | Proposed public function |
|---|---|---|
| `junkyard_dogs` | Grey Wolf Optimizer | `hunt()` |
| `dumpster_bats` | Bat Algorithm | `echolocate()` |
| `ant_infestation` | Ant Colony Optimization | `follow_trail()` |
| `bee_hive` | Artificial Bee Colony | `forage()` |
| `incinerator` | Simulated Annealing | `incinerate()` |
| `hazmat` | Tabu Search | `contain()` |
| `scrap_yard` | Differential Evolution | `salvage()` |
| `collection_route` | Benchmark execution | `collect()` |
| `waste_audit` | Statistical analysis | `audit()` |
| `recycling_report` | Algorithm comparison reporting | `compare()` |
| `quality_control` | Constraint handling | `inspect()` |
| `garbage_disposal` | Termination criteria | `dispose()` |

New themed names may be proposed as the project grows; add them here when
approved.

---

## 4. Long-term functional scope

These describe direction only. They are not commitments for any release.

### 4.1 Nature-inspired algorithms

Priority: **Genetic Algorithm (GA)**, **Particle Swarm Optimization (PSO)**,
**Grey Wolf Optimizer (GWO)**, **Bat Algorithm (BA)**.

Candidates: Ant Colony Optimization, Artificial Bee Colony, Bee Colony
Optimization, Artificial Immune Systems (CLONALG), Firefly Algorithm, Cuckoo
Search, Evolution Strategies, Differential Evolution, CMA-ES.

Each additional algorithm must be evaluated and approved individually.
Algorithm count is not a measure of success.

### 4.2 Other metaheuristics

Simulated Annealing, Tabu Search, Harmony Search, Variable Neighborhood
Search, Iterated Local Search.

### 4.3 Conventional methods

Random Search, greedy algorithms, brute force enumeration, dynamic
programming, branch and bound, integer programming, constraint programming.
TrashTruck implements manageable conventional algorithms but does not try to
recreate mature industrial solvers. External solver integrations may come
later as optional dependencies.

### 4.4 Representations

Binary, continuous, integer, permutation, grouping/partition, mixed-variable,
and multi-objective. Not every algorithm supports every representation;
compatibility must be explicitly defined and validated.

### 4.5 Problem types

0/1, fractional, multiple and multidimensional Knapsack; Traveling Salesman;
Vehicle Routing; Bin Packing; Job Shop Scheduling; Resource Allocation;
Linear and Quadratic Assignment; Graph Coloring; Set Cover; continuous
function optimization; multi-objective optimization. These serve as reusable
tools, teaching examples and benchmarks. Developers must always be able to
define their own problems.

---

## 5. Architectural principles

1. **Separation of responsibilities.** Over time, keep problem definitions,
   objectives, constraints, representations, candidate generation, fitness
   evaluation, strategies, operators, constraint handling, random number
   generation, termination, results, benchmarking and statistics separate.
   Build a component only when it has an immediate functional purpose.
2. **Problem/algorithm independence.** Problems are not coupled to
   algorithms. Algorithms declare or validate the problem capabilities they
   need. Exact, constructive and black-box algorithms are not forced into an
   artificial common execution model. A **shared result contract matters
   more than a shared solver class hierarchy**. Capability-based interfaces
   (Python protocols) are the preferred direction, introduced when they add
   practical value.
3. **FoodTruck independence.** TrashTruck is independently installable and
   usable. It never requires or imports ThaiTruck, RamenTruck, SushiTruck,
   BentoTruck, FishTruck, ChickenTruck, CurryTruck, or any future FoodTruck
   package. Integration happens only in the consuming application, through
   standard Python objects, NumPy arrays, dictionaries, files, or other
   generic formats.
4. **Dependencies.** NumPy is the only approved mandatory third-party runtime
   dependency; use the standard library wherever practical. Possible future
   *optional* dependencies: SciPy, Matplotlib, pandas, OR-Tools, other
   approved solvers. Development and test dependencies stay separate from
   runtime dependencies.
5. **Reproducibility.** Every stochastic algorithm supports deterministic
   seeding, uses a per-run isolated random generator, and never uses shared
   global random state. The contract covers identical inputs, configuration,
   seed, package versions, platform and serial execution, and nothing beyond
   that.
6. **Hardware.** Ordinary CPUs only. A GPU is never required for the core
   package.
7. **Logging and privacy.** Standard `logging` only; the library never
   configures the application's logging. No telemetry, network
   communication, external services or usage tracking. Fully offline.
8. **Style.** Clear type annotations, meaningful names, descriptive
   docstrings, small testable components, explicit input validation,
   consistent exceptions. Narrative comments are written in the first person
   singular; source comments avoid "we" and "our". Creative terminology
   belongs in the public API and documentation; mathematical definitions and
   internals stay precise.

---

## 6. Academic integrity

- Algorithms are implemented independently from their mathematical
  definitions, original publications and established literature. Code is
  never copied from existing optimization libraries; those may later be used
  only as external black-box comparisons.
- Each algorithm documents its origin, primary reference, procedure,
  supported representations, important parameters, known limitations, and
  whether it can prove optimality.
- Citations, benchmark results and performance claims are never invented. A
  verified DOI establishes that a reference exists; it does not validate
  every claim attributed to it. Consult the original publication when
  implementing its algorithm.
- Mathematical optimality is never confused with heuristic solution
  quality: only a completed exact method reports `OPTIMAL`.

---

## 7. Scientific benchmarking (future)

Future releases should support rigorous comparisons: multiple algorithms on
identical instances; framework-enforced evaluation budgets; repeated
independently seeded runs; fixed-budget and fixed-target experiments;
execution time, solution quality, constraint satisfaction, convergence
history, success rates, variance, optimality gaps, bounds and best-known
references; statistical significance and effect sizes (for example
Wilcoxon signed-rank, Friedman, Holm correction); reproducible experiment
configurations; CSV and JSON export; optional visualization.

Proven optima, bounds and best-known reference solutions must be kept
distinct. Black-box algorithms are compared on objective evaluation budgets;
exact solvers may need different measures. Continuous benchmark functions
should include shifted and rotated variants to reduce known biases.

This framework is explicitly outside the scope of `2026.12.3`.

---

## 8. Roadmap

Directional, not a commitment to versions or dates. **Every phase needs
separate approval**, and finishing one phase never starts the next
automatically.

| Release / phase | Focus |
|---|---|
| `2026.12.3` | Binary optimization foundation, Recycler, Dumpster Diver, conventional Knapsack solvers |
| Phase 2 | Continuous representations and Trash Pandas (Particle Swarm Optimization). **Implemented 2026-12-04, not yet released.** Continuous only: binary PSO was deferred by owner decision |
| Phase 3 | Junkyard Dogs (Grey Wolf Optimizer) and Dumpster Bats (Bat Algorithm) |
| Phase 4 | More Genetic Algorithm operators, selection and replacement strategies |
| Phase 5 | Collection Route, Waste Audit, Recycling Report (scientific benchmarking) |
| Phase 6 | More representations and combinatorial problems |
| Phase 7 | More approved algorithms |
| Phase 8 | Optional external solvers, parallel processing, advanced integrations |
| Future | Multi-objective optimization, optional hardware acceleration |

---

## 9. Development priorities and release approval

- Avoid scope creep, unnecessary abstractions, speculative modules and
  undocumented architectural decisions.
- Reproducibility, academic integrity, transparent results and
  comprehensive testing are permanent requirements. Every implementation
  module has a matching test file.
- **Publishing to PyPI, and creating or publishing the GitHub repository,
  require explicit owner approval.** No empty or placeholder package is ever
  published to reserve the name.
- Any decision that materially changes scope, dependency policy, public API
  philosophy, naming conventions or long-term architecture needs approval
  first. Routine implementation decisions may be made independently but are
  recorded (see §10).

### Release checklist

1. Re-verify `trashtruck` is available (or owned) on PyPI and the GitHub
   repository name.
2. Isolated virtual environment with only runtime and development
   dependencies.
3. Full test suite and every documented example pass.
4. Build the sdist and wheel; the sdist uses an explicit **include
   allowlist**.
5. Inspect both artifacts: no research documents, credentials, internal
   instructions, AI-tool references or stray development files.
6. `twine check` passes.
7. Install the wheel into a separate clean environment; import, run the
   examples, and check themed and descriptive imports.
8. CI passes. CI failures are reproduced locally (Docker matching the CI
   image) before a fix is claimed.
9. The version agrees in `pyproject.toml`, `trashtruck.__version__` and
   `CHANGELOG.md`.

---

## 10. Implementation decisions log

Routine decisions made without explicit owner guidance during `2026.12.3`:

| Decision | Rationale |
|---|---|
| `TrashBag` is a type alias for a 1-D `int8` NumPy array, not a class | The charter prefers simple types over classes created to fill a name, and an array avoids creating one object per candidate in hot loops |
| `Dumpster(direction=...)` has no default | Prevents silently optimizing in the wrong direction |
| The objective is called for every candidate, feasible or not, and each call counts as one evaluation | Gives an exact, framework-controlled count and guarantees budgets always terminate; objective functions must therefore accept infeasible candidates |
| Feasibility-first comparison; infeasible candidates are all equally bad | Simplest rule that never prefers an infeasible solution; room for penalty or violation-based handling later (`quality_control`) |
| Repair is Lamarckian: the repaired candidate replaces the original | Keeps the population feasible when a repair exists |
| `KnapsackDumpster` has a built-in repair (drop lowest value/weight first), on by default | Makes the black-box algorithms useful on Knapsack out of the box; `repair=False` turns it off |
| GA `generations` counts generations after the initial population; `0` is allowed | `iterations` then means "generations completed" exactly |
| GA defaults: population 50, 100 generations, crossover 0.9, per-gene mutation `1/n`, tournament size 2, elitism 1 | Common textbook starting points, documented as untuned |
| A partial generation cut off by the budget is not counted in `iterations` | `iterations` only counts finished generations |
| Unseeded runs draw a 63-bit seed from `secrets` and report it in `result.seed` | Every run is replayable; no global random state is touched |
| Greedy uses the extended greedy (best of ratio-greedy fill and best single item) and skips zero-value items | Gives the documented ½-approximation guarantee |
| DP caps the capacity at the total item weight; the default `max_cells` is 50,000,000 (about 50 MB) | Prevents huge allocations from large capacities that cannot change the answer |
| Brute force default `max_items` 20 (hard ceiling 62); `evaluations` reports `2**n` | Conservative runtime; the selections really are evaluated (vectorized) |
| Knapsack values must be non-negative; integer values and weights are summed in 64-bit with a `2**62` guard | Exact integer arithmetic and no silent overflow |
| `best_solution` in results is a tuple of ints | Immutable, hashable, JSON-friendly, prints cleanly |
| Exceptions subclass both `TrashTruckError` and the matching built-in (`ValueError`/`RuntimeError`) | Callers can catch either |
| Descriptive alias `ObjectiveEvaluator` added for `SortingStation`, and `BinaryCandidate` for `TrashBag` | Every themed public name has a descriptive twin |
| Python 3.11 floor; NumPy ≥ 1.24 | 1.24 is the oldest NumPy release with Python 3.11 wheels; CI tests it |

Routine decisions made without explicit owner guidance during Phase 2
(owner decisions: the `SludgeTank`/`Sludge` names, and continuous-only PSO):

| Decision | Rationale |
|---|---|
| A private base class `FunctionProblem` (`_problem.py`) now holds the function-handling shared by `Dumpster` and `SludgeTank`; subclasses only define `validate` | One implementation of calling, checking and wrapping user functions; `Dumpster`'s public API is unchanged |
| `SludgeTank` is not a `Dumpster` subclass | Binary algorithms must reject continuous problems through their existing `isinstance` checks |
| `SludgeTank` bounds must be finite with each lower strictly below its upper; bounds are inclusive; candidates outside them are rejected with `ValueError` | PSO samples inside the box, so the box must be finite; equal bounds would make a variable a constant |
| `SortingStation` accepts any `FunctionProblem` | One evaluation path for both representations |
| `best_solution` holds Python `float`s for continuous problems (built with `ndarray.tolist()`) | Same immutable, JSON-friendly tuple contract as binary results |
| New `TerminationReason.ITERATION_LIMIT` for PSO | "Generation" is GA terminology; reusing `GENERATION_LIMIT` would mislabel PSO runs |
| PSO is the global-best, synchronous, inertia-weight form | The standard form; local-best topologies can be added later as an option |
| PSO defaults: 30 particles, 100 iterations, `w = χ ≈ 0.7298`, `c1 = c2 = 2.05χ ≈ 1.4962` (constriction coefficient with `φ = 4.1`, computed from the formula rather than hard-coded) | Common, well-studied starting point; documented as untuned |
| Velocity clamp is `velocity_clamp × (upper − lower)` per variable, default 1.0 | Limits explosion without hiding the constriction behaviour |
| Initial velocity is half the difference between the start and a second uniform random point | Bounded by the box, so no particle starts by flying out |
| A particle that leaves the box is placed on the crossed boundary and that velocity component is set to 0 | Simple, keeps every evaluated position valid |
| Feasibility-first comparison, strict improvement for personal bests; the first particle wins ties for the global best | Same rule as the GA; deterministic |
| Repair is Lamarckian (the repaired position replaces the particle's position) | Same as the GA |
| A partial iteration cut off by the budget is not counted in `iterations`, but personal bests from it are kept | Same counting rule as the GA; the station's best record already includes those evaluations |
| `swarm_size` may be 1 and `iterations` may be 0 | Valid edge cases (a single particle still moves toward its own best; 0 evaluates the initial swarm) |
| Coefficients must be finite and ≥ 0; `velocity_clamp` must be > 0 | Negative coefficients are outside standard PSO |
