# Preliminary Architecture Considerations

> **Status:** Research only. **Nothing in this document is an approved architectural decision.** · **Date:** 2026-12-03

Labels: **[FINDING]** = conclusion from the research documents; **[OPTION]** = a design alternative; **[RECOMMENDATION]** = the option this research leans toward, pending approval; **[RISK]** = an architectural risk.

Code fragments are **illustrative pseudocode** to make the options concrete. They are not implementations, and their names are placeholders.

---

## 1. The central design tension

The algorithm research (`Optimization_Algorithm_Research.md` §4.2) identified three fundamentally different kinds of solver:

| Family | What the solver needs from the problem | Examples |
|---|---|---|
| **Black-box, vector or encoding based** | `evaluate(candidate) → objective (+ violation)`, a representation, and operators (sample, mutate, cross over, neighbour) | GA, PSO, ABC, FA, CS, GWO, BA, HS, CLONALG, SA |
| **Constructive** | Partial-solution semantics: feasible next steps, incremental cost, a heuristic desirability η | ACO, constructive BCO, greedy |
| **White-box / exact** | The **structure**: data arrays, constraint matrix, bounds | DP, B&B, IP, CP, brute force |

**[FINDING]** One mandatory abstract base class that every problem and solver must implement would force either:

- black-box solvers to depend on structure they do not use, or
- exact solvers to receive a black-box function they cannot exploit.

Both are "unnecessary abstraction". The interface must be **layered by capability**, not monolithic.

---

## 2. Capability-based problem definition

**[OPTION A — Recommended direction]** Use **structural typing** (`typing.Protocol`): a problem *declares* what it can do, and a solver *requires* the capabilities it needs. Compatibility is checked when the solver is set up, with a clear error.

```text
Problem capabilities (illustrative)
├── Evaluable            evaluate(x) -> Evaluation(objective, violation, feasible)
├── HasRepresentation    representation -> Binary(n) | Permutation(n) | RealBox(lo, hi) | IntegerBox | Grouping
├── Repairable           repair(x, rng) -> x'
├── IncrementallyEvaluable   delta(x, move) -> Δobjective      (for SA/Tabu efficiency)
├── Constructible        start(), feasible_steps(partial), extend(partial, step), heuristic(step)
└── Structured           e.g. KnapsackData(values, weights, capacity) — for exact solvers
```

A solver declares its requirements, for example:

- `GeneticAlgorithm` requires `Evaluable + HasRepresentation`
- `AntColony` requires `Constructible + Evaluable`
- `KnapsackDP` requires `Structured[KnapsackData]`

**[OPTION B]** Use a classical inheritance hierarchy (`Problem` → `BinaryProblem` → `KnapsackProblem`). It is simpler to read, but it hard-codes combinations and leads to diamond inheritance once mixed representations arrive.

**[OPTION C]** Pass everything as plain functions or dicts, as SciPy and Mealpy do. This has the lowest ceremony, but capability checking and the reporting of problem metadata become ad hoc.

**[FINDING]** pymoo (classes plus pluggable operators) and Nevergrad (parametrisation objects) are the nearest precedents (`Python_Optimization_Ecosystem.md`). Neither has an exact-solver path, which is GarbageTruck's distinguishing requirement.

---

## 3. Conceptual components

For each requested topic: its responsibility, the options, and the open questions.

| Component | Responsibility | Considerations |
|---|---|---|
| **Problem definition** | Domain data plus capabilities (§2) | Immutable after construction; validated eagerly; sense (min/max) declared explicitly. |
| **Objective function** | Maps a candidate to a scalar (or a vector for multi-objective) | Always called **through a counting wrapper** owned by the framework. **[FINDING]** Self-reported evaluation counts are not trustworthy for fair benchmarking. |
| **Constraint definitions** | Feasibility test and violation magnitude | Three strategies must be pluggable: **repair**, **penalty**, **feasibility-preserving operators / decoders**. The choice must be recorded in the result. |
| **Candidate solution** | The encoded decision vector | Lightweight: a NumPy array or tuple. Avoid per-candidate Python objects in the hot loop **[RISK: performance]**. |
| **Solution representation** | Binary, Integer, RealBox, Permutation, Grouping (later), Mixed (later) | Representations own their **default operators** (sampling, mutation, crossover, neighbourhood), so algorithms stay representation-agnostic where possible. |
| **Fitness evaluator** | Single, batched (vectorised) and parallel evaluation | **[OPTION]** `evaluate_batch(X)` as an optional fast path, as in pymoo and PySwarms. Parallel executors are injected, never created implicitly. |
| **Optimization strategy** | The algorithm | **[OPTION]** an **ask/tell** core (`ask() → candidates`, `tell(candidates, evaluations)`) for population and trajectory methods, plus a convenience `run()` loop. Exact solvers expose only `solve()`. **[FINDING]** Ask/tell decouples the algorithm from evaluation (parallelism, external simulators, checkpointing); Nevergrad and pymoo both offer it. |
| **Algorithm configuration** | Hyperparameters | Immutable, validated, **serialisable** dataclasses; defaults cite their source (paper or convention). The configuration is copied into the result. |
| **Random number provider** | All randomness | Injected generator (`numpy.random.Generator` or stdlib `random.Random`); **no global state**; child streams via `SeedSequence.spawn`. See `Benchmarking_Strategy.md` §5. |
| **Termination criteria** | When to stop | Composable: `MaxEvaluations`, `MaxTime`, `TargetValue`, `Stagnation(k)`, `MaxIterations`, combined with any/all. **Evaluations are the canonical budget.** |
| **Optimization result** | Transparent outcome | Fields: best candidate, best objective, feasibility, **status** (`OPTIMAL` / `FEASIBLE_BOUNDED` / `FEASIBLE` / …), bound and gap if known, evaluation count, wall and CPU time, seed, configuration, versions, termination reason, history reference. Must be serialisable (JSON). Designed to extend to a **Pareto set** later without a breaking change. |
| **Convergence history** | Anytime trace | Records (evaluations, best-so-far, optional diversity) at a **configurable thinning interval**. Full per-evaluation logging is opt-in **[RISK: memory]**. |
| **Benchmark runner** | Experiments of algorithms × instances × seeds | Seeds derived deterministically; resumable (skip completed cells); results written incrementally to CSV/JSON; statistics in a separate module. |
| **Algorithm registry** | Discover algorithms by name | **[OPTION 1]** an explicit in-package registry dict. **[OPTION 2]** Python entry points (`importlib.metadata.entry_points(group=...)`) so third parties can add algorithms without forking. **[RECOMMENDATION]** an internal registry first; entry points only when there is demand. |
| **Telemetry and logging** | Observability | stdlib `logging` (a named logger with `NullHandler` by default; the library never configures logging); **callbacks / observers** (`on_iteration`, `on_improvement`, `on_finish`). No mandatory telemetry dependency, and **no network telemetry, ever**. |

---

## 4. A unifying flow (illustrative)

```text
                 ┌──────────────────────── Problem (capabilities) ────────────────────────┐
                 │                                                                          │
   Black-box path:  Strategy.ask() ──► candidates ──► CountingEvaluator ──► Strategy.tell()
                 │         ▲                                   │
                 │         └──────── Termination ◄────────────┘ (evaluations, time, target)
                 │
   Exact path:      ExactSolver.solve(problem.structure) ──► (solution, bound, status)
                 │
                 └──► Result (same schema for both paths) ──► BenchmarkRunner / user code
```

**[FINDING]** The **Result schema is the real unifying interface**, not the solver base class. If every solver family produces the same transparent result (with honest status and bound fields), they can be compared without forcing them through the same execution shape.

---

## 5. Dependency strategy

**[OPTION]** Core dependencies:

| Option | Core deps | Pros | Cons |
|---|---|---|---|
| **5a. stdlib only** | none | Maximum portability; the fleet-independence ideal | Population methods in pure Python are slow; RNG streams need care (`random.Random` per stream) |
| **5b. NumPy only** | numpy | Vectorised populations; `Generator` / `SeedSequence`; a de facto standard | One mandatory dependency; NumPy's RNG stream stability policy (NEP 19) |
| **5c. NumPy + SciPy** | numpy, scipy | Statistical tests, LP bounds | SciPy 1.18 requires Python ≥ 3.12 **[VERIFIED]** |

**[RECOMMENDATION]** **5b**: NumPy as the only mandatory dependency, with optional extras:

- `[exact]` — OR-Tools and/or HiGHS (via SciPy) or python-mip, for IP/CP baselines
- `[stats]` — SciPy for statistical tests
- `[plot]` — matplotlib for convergence and profile plots
- `[frame]` — pandas for DataFrame export of benchmark tables
- `[dev]` — pytest, pytest-cov, pytest-benchmark, hypothesis (property tests)

**Fleet rule check:** none of these extras is a fleet package. Exporting to a pandas DataFrame is generic data interchange; ThaiTruck, RamenTruck and the others are never imported (`feedback: fleet independence`).

---

## 6. Packaging and conventions inherited from the fleet

From the ThaiTruck reference repository (not decisions, just the house style to apply unless you decide otherwise):

- `src/` layout, hatchling build, `py.typed`, MIT license.
- One test file per module (`tests/test_<module>.py`); `testpaths = ["tests"]`; benchmarks in a separate `benchmarks/` directory, excluded from the default run.
- sdist **include allowlist**; version declared in exactly two places (`pyproject.toml` and `__init__.__version__`); CHANGELOG `[Unreleased]` section.
- CI matrix over supported Python versions plus Windows and macOS legs.
- Food-truck module naming. **[OPTION]** A waste-collection naming theme would fit "Taking Out the Computational Trash": e.g. `dumpster` (problem definitions), `compactor` (exact solvers), `recycling` (evolutionary methods), `landfill` (results archive), `route` (benchmark runner). This is purely a naming question, for you to decide. Descriptive aliases matter: the fleet's playful names should always map to plain-language names in the documentation.

---

## 7. Architectural risks

| # | Risk | Why it matters | Mitigation direction |
|---|---|---|---|
| R1 | **Over-abstraction** (one base class to rule them all) | Leaky interfaces; exact solvers bolted on awkwardly | Capability protocols + a shared Result schema (§2, §4) |
| R2 | **Python-loop performance** in population methods | Benchmarks would measure interpreter overhead, not algorithms | Vectorised batch evaluation; **evaluations** as the primary metric; time reported but secondary |
| R3 | **Adaptation choices dominate results** (binarisation, repair) | Unfair comparisons, misleading conclusions | Framework-level defaults held constant; ablation studies (Benchmarking §6.4) |
| R4 | **Reproducibility erosion** (global RNG, unordered sets, parallel reductions) | Results cannot be re-created | Injected RNG, deterministic tie-breaking, a reproducibility contract test |
| R5 | **Scope creep toward algorithm count** | Maintenance burden; low scientific value [Sorensen2015] | A curated algorithm list; inclusion criteria (§8) |
| R6 | **Duplicating mature tools** (MILP, CP, HPO, MOO) | Wasted effort | Wrap as optional baselines; interoperate, do not re-implement |
| R7 | **Multi-objective retrofitting** | Breaking change to the Result and metrics | Design the Result to generalise to a Pareto set now; implement later |
| R8 | **Dependency drift** (cf. Mealpy's numpy pin) | Install conflicts | One core dependency with a broad range; extras unpinned except for known breakages; CI against old and new NumPy |
| R9 | **Python version floor** | 3.9 and 3.10 are past end of life; key extras require ≥ 3.11/3.12 | Decide the floor up front (see the PyPI report §7) |
| R10 | **Name/import collision** with the 2016 `garbagetruck` package | Silent file clobbering in site-packages | Decide the distribution and import names before writing code (PyPI report §8) |

---

## 8. Suggested algorithm-inclusion criteria (for discussion)

An algorithm enters GarbageTruck when:

1. it has a peer-reviewed original publication (verified DOI or a canonical book or report);
2. it is implemented from that publication, with a docstring citation and parameter defaults traced to the source;
3. it has unit tests (determinism under a seed; correctness on small brute-forceable instances; budget respected);
4. it appears in at least one benchmark report; and
5. known critiques are linked in its documentation (e.g. GWO origin bias [Niu2019]).

---

## 9. Explicitly undecided (requires your approval)

- Capability protocols (Option A) vs. inheritance (B) vs. functional (C).
- Ask/tell as the core strategy interface.
- NumPy as the single mandatory dependency.
- Registry mechanism (internal vs. entry points).
- Naming theme and the module list.
- Python version floor.
