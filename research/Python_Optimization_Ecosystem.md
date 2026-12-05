# Python Optimization Ecosystem

> **Status:** Preliminary research · **Date:** 2026-12-03 · Citation keys refer to `Academic_References.md`.

## Method and evidence labels

- **[VERIFIED]** facts come from live queries on 2026-12-03: PyPI JSON API (latest version, release date, first release, `requires-python`, core dependencies) and GitHub API (stars, last push, archived flag, license, open issues), plus each project's README.
- **[ESTABLISHED]** is general knowledge of the library's API and features, not re-verified line by line in this pass.
- **[ASSESSMENT]** is a qualitative judgement (e.g. documentation quality). It is labelled as opinion and would need hands-on evaluation to confirm.
- **No code was copied, installed or executed.** Licenses are noted only to keep the clean-room position explicit: GarbageTruck **must not copy implementations** from any of these projects (see §11).

---

## 1. Snapshot table [VERIFIED 2026-12-03]

| Library | Latest (date) | First release | Python | License (GitHub SPDX) | Core deps (non-optional) | GitHub stars / last push | Maintenance signal |
|---|---|---|---|---|---|---|---|
| SciPy (`scipy.optimize`) | 1.18.1 (2026-08-21) | 2010 | ≥ 3.12 | BSD-3-Clause | numpy | 15.3k / 2026-12-03 | Very active |
| Google OR-Tools | 9.15 (2026-11-25) | 2022 on this PyPI name | ≥ 3.9 | Apache-2.0 | absl-py, numpy, **pandas**, protobuf, immutabledict, typing-extensions | 14.5k / 2026-12-03 | Very active |
| DEAP | 1.4.4 (2026-04-17) | 2014 | (unspecified) | **LGPL-3.0** | numpy, moocore | 6.5k / 2026-04-17 | Slow but alive |
| PyGAD | 3.9.2 (2026-10-16) | 2020 | ≥ 3.8 | BSD-3-Clause | numpy, cloudpickle | 2.2k / 2026-11-23 | Active, single maintainer **[ASSUMPTION]** |
| pymoo | 0.6.2 (2026-06-28) | 2018 | ≥ 3.10 | Apache-2.0 | numpy, scipy, moocore, autograd, cma, **matplotlib**, alive_progress, Deprecated | 3.0k / 2026-11-29 | Active. Repo moved to the `the-dual-space` organisation. |
| Nevergrad | 1.0.12 (2025-04-23) | 2019 | PyPI says ≥ 3.6; README says 3.11+ | MIT | numpy, cma, **bayesian-optimization==1.4.0** (exact pin), pandas, directsearch, typing-extensions | 4.2k / 2026-12-02 | Repo active, **no release in ~19 months** |
| Mealpy | 3.0.3 (2025-08-16) | 2020 | ≥ 3.8 | MIT | **numpy ≤ 1.26.0**, scipy, pandas, matplotlib, opfunu | 1.3k / 2026-09-23 | Active but **pins numpy < 2** |
| Optuna | 5.1.0 (2026-11-16) | 2018 | ≥ 3.10 | MIT | alembic, sqlalchemy, numpy, colorlog, packaging, tqdm, PyYAML | 15.1k / 2026-11-29 | Very active |
| PySwarms | 1.3.0 (**2021-01-03**) | 2017 | (unspecified) | MIT | scipy, numpy, matplotlib, attrs, tqdm, **future**, pyyaml | 1.4k / **2024-08-06** | **Effectively unmaintained**. README: original author "not actively maintaining this repository anymore". |
| *NiaPy (extra)* | 2.7.1 (2026-08-17) | 2018 | ≥ 3.11 | MIT | numpy, pandas, openpyxl, matplotlib | 282 / 2026-12-01 | Active |

Exact-solver interfaces also relevant as **baselines** [VERIFIED, PyPI]: PuLP 4.3.1 (MIT, ≥3.12), python-mip 2.0.2 (EPL-2.0, ≥3.11), Pyomo 6.11 (BSD-3, ≥3.10, no core deps), CVXPY 1.9.4 (Apache-2.0, ≥3.11).

**[FINDING]** Mealpy's `numpy<=1.26.0` pin makes it impossible to install alongside any package that requires NumPy 2.x (e.g. current SciPy, OR-Tools ≥ 9.x with `numpy>=2.0.2`). This is exactly the dependency-conflict failure that a "minimal mandatory dependencies" philosophy is meant to avoid.

**[FINDING]** Most frameworks make **plotting libraries mandatory** (pymoo, Mealpy, PySwarms, NiaPy all require matplotlib). OR-Tools requires pandas. A library with a stdlib-only (or numpy-only) core and optional extras for plotting and dataframes would be unusual in this space.

---

## 2. SciPy — `scipy.optimize`

- **Algorithms [ESTABLISHED]:** local `minimize` (BFGS, L-BFGS-B, Nelder–Mead, Powell, trust-region, SLSQP, COBYLA, …); global `differential_evolution`, `dual_annealing` (a generalised SA), `basinhopping`, `shgo`, `direct`; `linprog` and `milp` (HiGHS backend); `linear_sum_assignment`; root finding; least squares.
- **Problem types:** continuous (mostly), LP and MILP, linear assignment. No combinatorial metaheuristics (no GA, ACO, Tabu).
- **API design:** functional, one call per solve: `minimize(fun, x0, method=..., bounds=..., constraints=...)` → `OptimizeResult`, a dict-like object with `x`, `fun`, `nfev`, `success`, `message`. **[FINDING]** `OptimizeResult` is a useful reference point for a transparent result object: it reports evaluation counts and success flags.
- **Dependencies:** numpy only.
- **Extensibility:** custom `minimize` methods can be passed as callables; there is no plugin registry.
- **Documentation [ASSESSMENT]:** excellent reference docs.
- **Testing:** large, mature test suite **[ESTABLISHED]**.
- **Parallelism:** `differential_evolution(workers=...)` accepts a map-like callable **[ESTABLISHED]**; most other methods are serial.
- **Strengths:** ubiquitous, reliable, numerically careful.
- **Weaknesses:** no discrete metaheuristics; parameter names differ between methods; no benchmarking harness.

## 3. Google OR-Tools

- **Algorithms [VERIFIED — README]:** "Two constraint programming solver[s] (CP* and CP-SAT)", "Two linear programming solvers (Glop and PDLP)", wrappers for MIP solvers (MPSolver, MathOpt), "Algorithms for the Traveling Salesman Problem and Vehicle Routing Problem", graph algorithms (shortest paths, min-cost flow, max flow, linear sum assignment). Also a knapsack solver **[ESTABLISHED]**.
- **Problem types:** combinatorial, LP and MIP, CP and scheduling, routing.
- **API design:** model-building, typically `model = cp_model.CpModel(); x = model.NewBoolVar(...); model.Add(...); solver.Solve(model)`. A declarative white-box approach.
- **Dependencies:** a heavy compiled C++ core plus protobuf and pandas.
- **License:** Apache-2.0.
- **Extensibility:** you write models, not new solvers. Routing supports custom callbacks and local-search metaheuristic settings (guided local search, Tabu, SA) **[ESTABLISHED]**.
- **Parallelism:** CP-SAT uses multiple worker threads **[ESTABLISHED]**.
- **Strengths:** state-of-the-art exact and hybrid solvers; **proves optimality**.
- **Weaknesses:** not a black-box metaheuristic toolkit; heavy binary dependency.
- **Role for GarbageTruck:** **[RECOMMENDATION]** The ideal **optional exact baseline** (via an extra), never a mandatory dependency.

## 4. DEAP

- **Algorithms [VERIFIED — README]:** "Genetic algorithm using any imaginable representation", genetic programming, "Evolution strategies (including CMA-ES)", "Multi-objective optimisation (NSGA-II, NSGA-III, SPEA2, MO-CMA-ES)", co-evolution, plus PSO, DE and EDA examples.
- **API design:** a `creator` (dynamic class creation) plus a `toolbox` (registering operators as partial functions). Very flexible but unconventional; heavy use of global, module-level class creation **[ESTABLISHED]**.
- **Dependencies:** numpy, moocore.
- **License:** **LGPL-3.0**. Clean-room separation matters here.
- **Extensibility:** very high; you assemble the algorithm yourself.
- **Parallelism [VERIFIED — README]:** "Parallelization of the evaluations": swap `toolbox.map` for `multiprocessing` or SCOOP.
- **Documentation [ASSESSMENT]:** good tutorials; dated in places.
- **Strengths:** maximally composable evolutionary computation; a research staple [Fortin2012].
- **Weaknesses:** steep learning curve; global `creator` state; GA/EC-centric, so not a general metaheuristic or exact-baseline comparison framework.

## 5. PyGAD

- **Algorithms:** single-objective GA with configurable selection, crossover and mutation; NSGA-II support in 3.x **[ESTABLISHED]**; helpers for training Keras/PyTorch networks with a GA.
- **API design:** one large `pygad.GA(...)` constructor with many keyword arguments, then `ga.run()`, plus callbacks (`on_generation`, …).
- **Dependencies [VERIFIED]:** core is intentionally light ("only `numpy` and `cloudpickle`"); matplotlib is an optional extra.
- **License:** BSD-3-Clause (GitHub).
- **Parallelism:** a `parallel_processing` parameter (threads or processes) **[ESTABLISHED]**.
- **Strengths:** approachable; good docs **[ASSESSMENT]**; light core.
- **Weaknesses:** GA only; a monolithic configuration object.

## 6. pymoo

- **Algorithms:** NSGA-II, NSGA-III, MOEA/D, R-NSGA-II, SMS-EMOA, CMA-ES, DE, GA, PSO, pattern search, … **[ESTABLISHED]**; strong multi-objective focus [BlankDeb2020].
- **API design:** an object-oriented `Problem` class (`_evaluate(x, out)`), an `Algorithm` object, and `minimize(problem, algorithm, termination, seed=...)`. Separate `Termination` objects. Operators (sampling, crossover, mutation, repair) are pluggable. Also supports **ask-and-tell**.
- **Dependencies [VERIFIED]:** heavy for a core: scipy, autograd, cma, matplotlib, alive_progress, Deprecated, moocore.
- **License:** Apache-2.0.
- **Extensibility:** high (custom problems, operators, repair).
- **Parallelism:** vectorised evaluation by design (the whole population at once), plus elementwise runners **[ESTABLISHED]**.
- **Strengths:** the most architecturally relevant precedent. It cleanly separates Problem, Algorithm, Termination, Operators and Repair, and has explicit `seed`. Best-in-class multi-objective support.
- **Weaknesses:** heavy dependencies; continuous and MOO-centric; combinatorial support exists but is secondary **[ASSESSMENT]**.

## 7. Nevergrad

- **Algorithms:** a large portfolio of gradient-free optimisers (CMA, DE, PSO, (1+1)-ES, Bayesian optimisation, …) plus **NGOpt**, which *selects* an optimiser automatically from the problem characteristics **[ESTABLISHED]**.
- **API design [VERIFIED — README]:** `ng.optimizers.NGOpt(parametrization=2, budget=100)`, then `optimizer.minimize(f)`. Rich **parametrisation** objects (Scalar, Log, Choice, Array). Core **ask/tell** interface. Budget is counted in evaluations.
- **Dependencies [VERIFIED]:** numpy, cma, pandas, directsearch, and an **exact pin** `bayesian-optimization==1.4.0`.
- **License:** MIT.
- **Parallelism:** `num_workers` and executor-based batch evaluation **[ESTABLISHED]**.
- **Strengths:** budget-in-evaluations semantics; parametrisation system; ask/tell; an algorithm-selection meta-layer.
- **Weaknesses:** no release since April 2025 **[VERIFIED]**; an exact dependency pin; mostly continuous or mixed, not combinatorial structures such as permutations.

## 8. Mealpy

- **Algorithms [VERIFIED — README]:** describes itself as "the world's largest Python library" of metaheuristics; its README lists roughly 180 algorithm variants (count of README entries in this pass). This includes most of the nature-inspired algorithms in this study, plus many newer metaphor-based ones.
- **API design:** each algorithm is a class (`GWO.OriginalGWO(epoch, pop_size)`), with a `problem` dict or object (`obj_func`, `bounds`, `minmax`) and `model.solve(problem)`.
- **Dependencies [VERIFIED]:** **numpy ≤ 1.26.0**, scipy, pandas, matplotlib, opfunu.
- **License:** MIT.
- **Parallelism [VERIFIED — README]:** has a "Distributed Optimization / Parallelization" example; supports thread or process modes **[ESTABLISHED]**.
- **Strengths:** breadth; one consistent interface across many algorithms [VanThieu2023].
- **Weaknesses:** breadth over depth. It includes many algorithms that the critical literature ([Sorensen2015], [CamachoVillalon2023]) considers non-novel. The NumPy pin blocks modern environments. Continuous-first; discrete support goes through bounds/rounding wrappers **[ASSESSMENT]**.

## 9. Optuna

- **Algorithms:** TPE (default), CMA-ES, GP-based BO, NSGA-II/III, QMC, random and grid samplers; pruners for early stopping **[ESTABLISHED]**.
- **API design [VERIFIED — README]:** "an imperative, *define-by-run* style user API". `study.optimize(objective, n_trials)`; the objective asks `trial.suggest_*()` for values while it runs. Storage backends (in-memory, RDB via SQLAlchemy).
- **Dependencies:** alembic and sqlalchemy (storage), PyYAML, tqdm, colorlog.
- **License:** MIT.
- **Parallelism [VERIFIED — README]:** "Easy parallelization"; distributed via shared storage.
- **Strengths:** define-by-run search spaces; persistence; dashboards; a mature community [Akiba2019].
- **Weaknesses:** designed for **expensive, low-dimensional hyperparameter optimisation**, not for combinatorial problems with thousands of binary variables. Per-trial overhead is high relative to cheap objectives **[ASSESSMENT]**.
- **Relevance:** a model for result persistence and study semantics; a fleet-compatible complement (RamenTruck tuning) rather than a competitor.

## 10. PySwarms

- **Algorithms:** global-best and local-best PSO, binary PSO, a general optimiser with custom topologies **[VERIFIED — README features]**.
- **API design:** `GlobalBestPSO(n_particles, dimensions, options={'c1','c2','w'})`, then `optimizer.optimize(f, iters)`; the objective receives the whole swarm matrix (vectorised).
- **Dependencies [VERIFIED]:** includes `future`, a Python 2 compatibility package.
- **License:** MIT.
- **Maintenance [VERIFIED]:** last release 2021-01-03; last push 2024-08-06. README notice: the original author is "not actively maintaining this repository anymore".
- **Strengths:** clean, vectorised PSO API; topology abstraction [Miranda2018].
- **Weaknesses:** effectively unmaintained; PSO only.

---

## 11. Clean-room policy (implementation guardrail)

**[RECOMMENDATION]**

- Implement every algorithm **from the original publication** (see `Academic_References.md`), not from any library's source.
- Do not open the source of a library in this list while implementing the same algorithm. Consulting the **public API documentation** for interface ideas is acceptable, because API shapes are design conventions.
- DEAP is LGPL-3.0, so be especially careful there. The MIT, BSD and Apache projects still require attribution if any code were reused, and none should be.
- Cross-check results against these libraries **only as external black boxes**, in an optional benchmark-comparison script, never as a dependency of the core package.

---

## 12. Gap analysis — where GarbageTruck can add real value

| Capability | SciPy | OR-Tools | DEAP | PyGAD | pymoo | Nevergrad | Mealpy | Optuna | PySwarms | **Gap?** |
|---|---|---|---|---|---|---|---|---|---|---|
| Exact solvers that **prove optimality** | LP/MILP | ✓✓ | — | — | — | — | — | — | — | Covered (as baselines) |
| Many nature-inspired metaheuristics | — | — | partial | GA | partial | partial | ✓✓ | — | PSO | Covered (breadth) |
| **Same problem → exact and metaheuristic solvers → one comparable result** | — | — | — | — | — | — | — | — | — | **★ GAP** |
| **Result object stating "proven optimal" vs. "heuristic" plus a gap to a bound** | partial (`success`) | ✓ (status) | — | — | — | — | — | — | — | **★ GAP (cross-family)** |
| **Built-in, statistically sound benchmark runner** (seeds, repeated trials, nonparametric tests, evaluation budgets) | — | — | — | — | partial | partial (benchmark module) | — | — | — | **★ GAP** |
| First-class combinatorial representations (binary, permutation, grouping) for *all* metaheuristics | — | n/a | ✓ (DIY) | binary/int | partial | partial | via rounding | — | binary | **Partial gap** |
| Minimal core dependencies | ✓ | ✗ | ✓ | ✓ | ✗ | ✗ | ✗ | ✗ | ✗ | Opportunity |
| Evaluation counting **enforced by the framework**, not self-reported | `nfev` | n/a | — | — | partial | ✓ (budget) | — | trials | — | **Partial gap** |
| Critical, de-biased reporting (shifted problems, novelty notes) | — | — | — | — | — | — | — | — | — | **★ GAP** |

**[FINDING — core differentiation]** No surveyed library combines all three of:

1. **exact baselines and metaheuristics behind one problem definition**,
2. **a result type that distinguishes "proved optimal" from "found good"**, and
3. **a statistically rigorous benchmark harness** with evaluation-budget fairness.

That intersection is GarbageTruck's defensible niche. Its value is **scientific comparison**, not algorithm count, where Mealpy already leads and where the critical literature warns that more is not better.

**[FINDING — what NOT to duplicate]**

- Do **not** build an exact MILP or CP solver; wrap OR-Tools, HiGHS or python-mip as optional baselines.
- Do **not** compete with Optuna on hyperparameter optimisation, or with pymoo on multi-objective breadth.
- Do **not** chase algorithm count. A curated, well-tested, well-documented set, with honest notes where the literature disputes novelty, is more valuable than another list of 200.
