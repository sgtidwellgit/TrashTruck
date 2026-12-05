# 🚛 TrashTruck

**Taking Out the Computational Trash.**

TrashTruck is a vendor-neutral Python optimization toolkit from the
**FoodTruck Python Tools** ecosystem. You describe an optimization problem,
choose an algorithm, and get back a standardized, transparent result. You
don't need to implement the algorithm or know the math behind it.

> Every optimization problem contains potential treasures and computational
> trash. TrashTruck helps developers find the treasures and take out the trash.

TrashTruck is an optimization toolkit first and a scientific experimentation
framework second. It is deliberately small so far: binary optimization with
a Genetic Algorithm, Random Search and three classic 0/1 Knapsack solvers,
plus continuous optimization with Particle Swarm Optimization.

---

## Installation

```bash
pip install trashtruck
```

- **Python:** 3.11 or newer (tested on 3.11, 3.12, 3.13 and 3.14)
- **Runtime dependency:** NumPy (≥ 1.24) only
- Runs on an ordinary CPU and fully offline, with no GPU, network access or telemetry.

---

## What's in the truck

Every themed name has a plain technical twin. Both names are **the same
object**, so use whichever reads better in your code.

### Problems and plumbing

| Themed | Descriptive | What it is |
|---|---|---|
| `Dumpster` | `BinaryOptimizationProblem` | Your own binary problem: objective function, direction, optional feasibility and repair functions |
| `KnapsackDumpster` | `KnapsackProblem` | The 0/1 Knapsack problem |
| `SludgeTank` | `ContinuousOptimizationProblem` | Your own continuous problem: lower and upper bounds, objective function, direction, optional feasibility and repair functions |
| `TrashBag` | `BinaryCandidate` | Type alias for a binary candidate: a 1-D `int8` NumPy array of 0s and 1s |
| `Sludge` | `ContinuousCandidate` | Type alias for a continuous candidate: a 1-D `float64` NumPy array within the bounds |
| `SortingStation` | `ObjectiveEvaluator` | Evaluates candidates, counts evaluations, enforces budgets |
| `WeighStation` | `OptimizationResult` | The standardized result every algorithm returns |

### Algorithms

| Themed module | Call | Class (themed / descriptive) | Algorithm | Works on | Proves optimality? |
|---|---|---|---|---|---|
| `recycler` | `recycle()` | `Recycler` / `GeneticAlgorithm` | Genetic Algorithm | Any `Dumpster` | No (heuristic) |
| `dumpster_diver` | `dive()` | `DumpsterDiver` / `RandomSearch` | Random Search | Any `Dumpster` | No (heuristic) |
| `garbage_picker` | `pick()` | `GarbagePicker` / `GreedyKnapsack` | Greedy Knapsack (value/weight ratio + best single item) | `KnapsackDumpster` | No, but it is guaranteed to reach at least ½ of the optimum |
| `trash_compactor` | `compact()` | `TrashCompactor` / `DynamicProgrammingKnapsack` | Dynamic Programming | `KnapsackDumpster` | **Yes** |
| `landfill` | `haul()` | `Landfill` / `BruteForceKnapsack` | Brute Force enumeration | `KnapsackDumpster` (≤ 20 items by default) | **Yes** |
| `trash_pandas` | `scavenge()` | `TrashPandas` / `ParticleSwarmOptimization` | Particle Swarm Optimization | Any `SludgeTank` | No (heuristic) |

**Supported problem types:** general binary optimization problems that you
define, the 0/1 Knapsack problem, and box-constrained continuous problems
that you define.

---

## Example: a Knapsack, five ways

```python
from trashtruck import KnapsackDumpster, compact, dive, haul, pick, recycle

dumpster = KnapsackDumpster(
    values=[60, 100, 120],
    weights=[10, 20, 30],
    capacity=50,
)

for result in (
    recycle(dumpster, population_size=50, generations=100, seed=42),  # Genetic Algorithm
    dive(dumpster, max_evaluations=1000, seed=42),                    # Random Search
    pick(dumpster),                                                   # Greedy
    compact(dumpster),                                                # Dynamic Programming
    haul(dumpster),                                                   # Brute Force
):
    print(f"{result.algorithm:<30} {result.best_objective:>6} {result.status} {result.best_solution}")
```

Output:

```text
Genetic Algorithm               220.0 FEASIBLE (0, 1, 1)
Random Search                   220.0 FEASIBLE (0, 1, 1)
Greedy Knapsack                 160.0 FEASIBLE (1, 1, 0)
Dynamic Programming Knapsack    220.0 OPTIMAL (0, 1, 1)
Brute Force Knapsack            220.0 OPTIMAL (0, 1, 1)
```

The greedy picker grabs the best value-per-weight first and misses the
optimum here. The Genetic Algorithm and Random Search found the optimal
*value*, but only the exact solvers can say `OPTIMAL`. See below.

The same thing with descriptive names:

```python
from trashtruck import KnapsackProblem, GeneticAlgorithm, DynamicProgrammingKnapsack

problem = KnapsackProblem(values=[60, 100, 120], weights=[10, 20, 30], capacity=50)

genetic_result = GeneticAlgorithm(population_size=50, generations=100, seed=42).solve(problem)
exact_result = DynamicProgrammingKnapsack().solve(problem)

print(genetic_result.best_objective, exact_result.best_objective)  # 220.0 220.0
```

Knapsack helpers: `dumpster.selected_items(solution)`,
`dumpster.total_value(solution)`, `dumpster.total_weight(solution)`.

## Example: your own binary problem

The Genetic Algorithm and Random Search work on any binary problem you can
write as a Python function. Each candidate arrives as a read-only NumPy
array of 0s and 1s.

```python
from trashtruck import Dumpster, dive, recycle

skills = [7, 3, 9, 4, 6, 8, 2, 5, 9, 1, 6, 7, 3, 8, 4, 5]
bad_pairs = [(0, 2), (2, 5), (5, 8), (8, 13), (1, 11), (4, 10), (0, 13)]

def team_score(team):
    skill = sum(score for score, chosen in zip(skills, team) if chosen)
    clashes = sum(1 for a, b in bad_pairs if team[a] and team[b])
    return skill - 10 * clashes

dumpster = Dumpster(
    dimensions=len(skills),
    objective=team_score,
    direction="maximize",                        # or "minimize"
    feasibility=lambda team: team.sum() <= 6,    # optional
)

genetic = recycle(dumpster, population_size=40, generations=60, seed=7)
random = dive(dumpster, max_evaluations=genetic.evaluations, seed=7)  # same budget

print(genetic.best_objective, genetic.best_solution)
print(random.best_objective, random.best_solution)
```

You can also pass `repair=` a function that turns any candidate into a
feasible one; the algorithms apply it before each evaluation.
`KnapsackDumpster` comes with a repair built in: it drops the
lowest value-per-weight items until the bag fits. Turn it off with
`repair=False`.

## Example: your own continuous problem

Particle Swarm Optimization works on any problem whose variables are real
numbers between a lower and an upper bound. Each candidate arrives as a
read-only `float64` NumPy array.

Here a recycling depot is placed on a 10 km × 10 km map so that the
neighborhoods' weekly waste is driven as few tonne-kilometres as possible,
and the depot stays out of a nature reserve:

```python
import numpy as np
from trashtruck import SludgeTank, scavenge

neighborhoods = np.array([[1.0, 2.0], [3.5, 8.0], [6.0, 5.5], [8.5, 1.5], [9.0, 9.0], [4.5, 4.0]])
tonnes_per_week = np.array([12.0, 30.0, 18.0, 9.0, 25.0, 15.0])

def tonne_kilometres(depot):
    return float(tonnes_per_week @ np.linalg.norm(neighborhoods - depot, axis=1))

tank = SludgeTank(
    lower=[0.0, 0.0],
    upper=[10.0, 10.0],
    objective=tonne_kilometres,
    direction="minimize",
    feasibility=lambda depot: np.linalg.norm(depot - [5.0, 5.0]) >= 1.5,  # optional
)

result = scavenge(tank, swarm_size=30, iterations=150, seed=7)
print(result.best_solution, result.best_objective)  # about (5.50, 6.41) and 370.8
```

The descriptive spelling is
`ParticleSwarmOptimization(swarm_size=30, iterations=150, seed=7).solve(problem)`
with a `ContinuousOptimizationProblem`.

The defaults are an inertia weight of about 0.7298 and cognitive and social
coefficients of about 1.4962, the standard constriction-coefficient setting.
Every velocity component is clamped to the width of its variable's range
(`velocity_clamp=1.0`), and a particle that would leave the box stops on its
boundary.

All three examples are in [`examples/`](examples/) and run as-is.

---

## Treasure or trash? Heuristic vs. proven optimal

Every result has a `status`:

| Status | Meaning |
|---|---|
| `OPTIMAL` | Mathematically proven optimal. Only the exact Knapsack solvers (`compact`, `haul`) report this, and only after finishing. |
| `FEASIBLE` | A valid solution with no optimality proof. Heuristics always report this, **even when they happen to hit the optimum**, because matching a value is not a proof. |
| `NO_SOLUTION` | No feasible candidate was found. `best_solution` and `best_objective` are `None`. |

## The result object

Every algorithm returns a `WeighStation` (`OptimizationResult`):

| Field | Meaning |
|---|---|
| `algorithm` | Technical name, e.g. `"Genetic Algorithm"` |
| `best_solution` | Best feasible candidate as a tuple of 0/1 integers (binary) or floats (continuous), or `None` |
| `best_objective` | Its objective value, or `None` |
| `is_feasible` | Whether a feasible solution was found |
| `status` | `OPTIMAL`, `FEASIBLE`, or `NO_SOLUTION` |
| `evaluations` | Objective evaluations, counted by the framework (`None` where they don't apply, e.g. dynamic programming) |
| `iterations` | Generations (GA) or iterations (PSO) completed (`None` where they don't apply) |
| `execution_time` | Wall-clock seconds |
| `seed` | Seed used (`None` for deterministic algorithms) |
| `termination_reason` | `COMPLETED`, `GENERATION_LIMIT`, `ITERATION_LIMIT`, or `EVALUATION_BUDGET` |

`result.to_dict()` gives a plain, JSON-ready dictionary.

---

## Reproducibility

- Pass `seed=` to `recycle()`, `dive()` or `scavenge()` for repeatable runs.
- With no seed, a fresh one is drawn and **reported in `result.seed`**, so
  you can always replay a run.
- Each run gets its own random generator. TrashTruck never touches NumPy's
  global random state, and reusing a solver instance leaks nothing between
  runs.
- Identical results are promised for identical inputs, configuration, seed,
  package versions and platform, run serially. They are **not** promised
  across platforms or future NumPy versions.

## Budgets and safety limits

- `recycle(..., max_evaluations=N)`, `dive(..., max_evaluations=N)` and
  `scavenge(..., max_evaluations=N)` stop at exactly `N` objective
  evaluations, even partway through a generation or iteration.
- `compact()` refuses problems whose table would exceed `max_cells`
  (default 50,000,000 cells, about 50 MB). It checks this **before** it
  allocates memory.
- `haul()` refuses problems with more than `max_items` items (default 20,
  about a million selections) before it starts.
- Both limits raise `trashtruck.exceptions.ProblemTooLarge`.

## Current limitations

- **Binary** and **box-constrained continuous** representations only.
  Integer, permutation and mixed representations are not available yet.
- Particle Swarm Optimization works on continuous problems only; there is no
  binary PSO. The binary algorithms do not accept continuous problems.
- Constraints beyond the bounds are handled feasibility-first: infeasible
  positions are all equally bad. If PSO never finds a feasible position, it
  has nothing to steer toward, so start it in a region where feasible points
  are common or supply a `repair=` function.
- The only built-in problem is **0/1 Knapsack**. The exact and greedy solvers
  work only on it. Continuous problems are defined by you.
- The Knapsack solvers need integer weights (≥ 1), an integer capacity
  (≥ 0) and non-negative values.
- The Genetic Algorithm has one configuration: tournament selection,
  single-point crossover, per-gene bit-flip mutation and elitism.
- Particle Swarm Optimization uses the global-best topology only.
- No benchmarking, statistics, plotting, parallel evaluation or
  multi-objective support yet.

## Roadmap

Planned direction only. None of the following is available today, and each
step needs separate approval:

- **Junkyard Dogs:** Grey Wolf Optimizer. **Dumpster Bats:** Bat Algorithm
- More Genetic Algorithm operators and selection strategies
- **Collection Route, Waste Audit, Recycling Report:** rigorous benchmarking and statistical comparison
- More problem types and representations, optional external solvers, and multi-objective optimization

See [`PROJECT.md`](PROJECT.md) for the full charter and naming registry, and
[`ARCHITECTURE.md`](ARCHITECTURE.md) for how the pieces fit.

## Development

```bash
python -m venv .venv
.venv/bin/pip install -e ".[dev]"     # Windows: .venv\Scripts\pip
.venv/bin/pytest
```

## License

MIT © 2026 Babble Baz. See [`LICENSE`](LICENSE).

Part of the FoodTruck Python Tools ecosystem. TrashTruck is independent of
the other trucks: it neither requires nor imports any of them.
