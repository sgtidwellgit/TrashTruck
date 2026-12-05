# TrashTruck Architecture

This describes the architecture **as implemented in 2026.12.3**. Future
direction is in [`PROJECT.md`](PROJECT.md) and is labeled as such in §6
below. Nothing in §6 exists in the code.

---

## 1. Layout

```text
src/trashtruck/
├── __init__.py          public API: themed names, descriptive aliases, __version__
├── py.typed             PEP 561 marker: the package ships type information
├── exceptions.py        TrashTruckError hierarchy
├── trash_bag.py         binary candidates (TrashBag type alias + helpers)
├── dumpster.py          problems: Dumpster, KnapsackDumpster
├── sorting_station.py   evaluation, counting, budgets, best-so-far
├── weigh_station.py     WeighStation result, Status, TerminationReason
├── recycler.py          Genetic Algorithm
├── dumpster_diver.py    Random Search
├── garbage_picker.py    Greedy Knapsack
├── trash_compactor.py   Dynamic Programming Knapsack
├── landfill.py          Brute Force Knapsack
└── _checks.py           private: argument validation, seed handling, result builders
```

The package is deliberately flat. Subpackages will be introduced once the
number of components justifies them.

## 2. Dependency graph

```text
exceptions   trash_bag   weigh_station
     \          |              |
      `---- dumpster           |
               |               |
        sorting_station        |
               \               |
                `------- _checks
                            |
     +-----------+----------+-----------+-------------+
  recycler  dumpster_diver  garbage_picker  trash_compactor  landfill
```

There are no import cycles. Algorithms depend on problems, evaluation and
results. Problems never depend on algorithms.

## 3. Core components

### Candidates: `trash_bag`

A candidate is a plain 1-D NumPy `int8` array of 0s and 1s. `TrashBag` and
`BinaryCandidate` are **type aliases** for it, not classes, so populations
are 2-D arrays and the inner loops create no per-candidate objects.
`validate_bag` is the single gatekeeper that turns user input into a
validated copy.

### Problems: `dumpster`

`Dumpster` (`BinaryOptimizationProblem`) holds `dimensions`, a `direction`,
and the developer's functions: objective (required), feasibility and repair
(optional). Its public methods (`objective`, `is_feasible`, `repair`)
validate the candidate and wrap any failure of a user function in
`ObjectiveError`. User functions receive a **read-only view**, so they
cannot corrupt a candidate in place. Private `_objective_of` /
`_feasible_of` / `_repair_of` skip re-validation for the sorting station's
hot path.

`KnapsackDumpster` (`KnapsackProblem`) is a `Dumpster` subclass whose
objective is total value, whose feasibility is total weight ≤ capacity, and
whose optional built-in repair drops the lowest value-per-weight items
first. It also exposes `values`, `weights`, `capacity` (read-only) and the
helpers `total_value`, `total_weight`, `selected_items`. Because it is a
`Dumpster`, the black-box algorithms run on it unchanged.

### Evaluation: `sorting_station`

`SortingStation` (`ObjectiveEvaluator`) is the only path black-box
algorithms use to score a candidate. Each `evaluate` call validates →
repairs (if defined) → checks feasibility → calls the objective → validates
the value is finite → counts **one** evaluation → updates the best feasible
record (strict improvement, so the first of equal candidates is kept).
Budgets are enforced here: evaluating past `max_evaluations` raises
`EvaluationBudgetExhausted`. Algorithms check `exhausted` before each
evaluation, so in practice they stop cleanly. A fresh station is created for
every run, so no state carries over between runs.

### Results: `weigh_station`

`WeighStation` (`OptimizationResult`) is a frozen dataclass and **the
shared contract** across all algorithms. `__post_init__` enforces
consistency: a solution is present exactly when `is_feasible` is true and
`status` is not `NO_SOLUTION`, objectives are finite, and counts are
non-negative. Metrics that don't apply are `None`. `to_dict()` returns
JSON-compatible values. `Status` and `TerminationReason` are `str` enums.

## 4. Algorithms

There is intentionally **no common solver base class**. Every algorithm
follows the same small shape:

- a class whose constructor takes and validates configuration only;
- `solve(problem) -> WeighStation`, which keeps all run state in local
  variables, so instances are reusable;
- a themed convenience function that is literally `Class(...).solve(problem)`.

Algorithms validate the capabilities they need at the start of `solve`:
`recycle` and `dive` accept any `Dumpster`; `pick`, `compact` and `haul`
require a `KnapsackDumpster` and raise `TypeError` otherwise.

| Algorithm | Evaluates via | `evaluations` | `iterations` | Status |
|---|---|---|---|---|
| Genetic Algorithm | `SortingStation` | counted | generations completed | `FEASIBLE` / `NO_SOLUTION` |
| Random Search | `SortingStation` | counted (= budget) | `None` | `FEASIBLE` / `NO_SOLUTION` |
| Greedy Knapsack | direct arithmetic | `None` | `None` | `FEASIBLE` |
| Dynamic Programming | DP table | `None` (table work is not an objective evaluation) | `None` | `OPTIMAL` |
| Brute Force | vectorized enumeration | `2**n` | `None` | `OPTIMAL` |

The three Knapsack solvers construct their result through
`_checks.knapsack_result`, which re-checks feasibility and recomputes the
reported value from the problem itself, so a reported objective always
matches the reported selection.

**Randomness.** Stochastic algorithms create `numpy.random.default_rng(seed)`
inside `solve`. If no seed is given, one is drawn from `secrets` and
reported. Global NumPy random state is never used.

**Safety limits.** `TrashCompactor` computes the table size
(`n_items × (min(capacity, total weight) + 1)`) and `Landfill` checks
`n_items` **before** allocating or enumerating, and raise `ProblemTooLarge`
if a limit is exceeded.

## 5. Themed and descriptive APIs

Each descriptive name is a module-level assignment to the themed object,
for example `GeneticAlgorithm = Recycler` and
`OptimizationResult = WeighStation`. They are the same object
(`GeneticAlgorithm is Recycler`), so there are no wrappers and no duplicated
logic, and `isinstance` checks work with either name. The convenience
functions (`recycle`, `dive`, `pick`, `compact`, `haul`) are thin calls
into the same classes. `tests/test_public_api.py` asserts all of this.

## 6. Future considerations (not implemented)

Kept here so present choices don't block them:

- **Capability protocols.** The `isinstance` checks above are the current
  capability test. When a second representation arrives (continuous, for
  PSO), problems and algorithms are expected to move to `typing.Protocol`
  capabilities. `WeighStation` is already representation-neutral apart from
  the binary tuple in `best_solution`, which will need generalizing.
- **Operators as components.** GA selection, crossover and mutation are
  module-level functions (`tournament_select`, `single_point_crossover`,
  `bit_flip_mutation`), so alternatives can be added later without
  restructuring `Recycler`.
- **Constraint handling** beyond feasibility-first plus repair (penalties,
  violation measures) is reserved for `quality_control`.
- **Termination criteria** beyond generation and evaluation limits are
  reserved for `garbage_disposal`.
- **Benchmarking and statistics** (`collection_route`, `waste_audit`,
  `recycling_report`) will build on `SortingStation` counts and
  `WeighStation.to_dict()`.
