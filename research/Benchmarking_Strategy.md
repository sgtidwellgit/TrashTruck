# Benchmarking Strategy (Preliminary)

> **Status:** Preliminary research, **no benchmarks have been run and no results exist.** · **Date:** 2026-12-03 · Citation keys refer to `Academic_References.md`.

Labels: **[ESTABLISHED]** = methodology from the cited literature; **[RECOMMENDATION]** = proposed for GarbageTruck, requires approval; **[ASSUMPTION]** = unverified belief.

---

## 1. Principles

1. **Fairness is defined by budget, not by iterations.** Algorithms do different amounts of work per "iteration". The primary budget unit is **objective-function evaluations**, counted by the framework, with wall-clock time as a secondary budget [Hansen2021COCO, BartzBeielstein2020] **[ESTABLISHED]**.
2. **Stochastic algorithms are random variables.** A single run says nothing. Report distributions over repeated, independently seeded runs [Derrac2011, BartzBeielstein2020] **[ESTABLISHED]**.
3. **Conclusions are conditional on the instance set** (No Free Lunch [WolpertMacready1997]). Every report states the instance classes and sizes it covers.
4. **Distinguish *finding* from *proving*** (see §2).
5. **Avoid known biases.** Use instance classes of different hardness [Pisinger2005]. For continuous problems, use shifted and rotated functions [Hansen2021COCO, Niu2019].
6. **Tune fairly.** Either all algorithms use published defaults, or all receive the **same tuning budget** with the same tuner (e.g. irace [LopezIbanez2016]). Tuning on the test instances is prohibited.
7. **Everything is reproducible.** The seed, versions, platform, configuration and instance files are recorded with every result.

---

## 2. Finding a good solution vs. proving optimality

**[RECOMMENDATION]** Every run reports a **solution status** chosen from a fixed vocabulary:

| Status | Meaning | Who can produce it |
|---|---|---|
| `OPTIMAL` | Optimality **proven** (search completed, or bound = incumbent) | Brute force, DP, B&B, IP, CP |
| `FEASIBLE_BOUNDED` | Feasible solution with a **proven bound**, so the gap is known | B&B, IP or CP stopped early |
| `FEASIBLE` | Feasible solution, no optimality information | Greedy, all metaheuristics |
| `INFEASIBLE_BEST` | Best solution found violates constraints | Metaheuristics with penalty handling |
| `PROVEN_INFEASIBLE` | The problem has no feasible solution | Exact methods |
| `NO_SOLUTION` | Budget exhausted with nothing usable | Any |

Separate quantities, never conflated:

- **Optimality gap vs. known optimum** = (f* − f) / f* (maximisation), available when f* is known from DP or a library table.
- **Gap vs. bound** = (UB − f) / UB, when only an upper bound is known (e.g. the LP relaxation or the Dantzig fractional bound for knapsack). This is an *upper estimate* of the true gap.
- **Reference-relative gap** = gap vs. the best known solution (BKS), labelled as such because the BKS may not be optimal.

A metaheuristic run that hits f* has **found** an optimum, but its status is still `FEASIBLE`: it did not *prove* anything. Reports must not describe it as "solved optimally" without the qualifier "matches the proven optimum from <method>".

---

## 3. Metrics

| Metric | Definition / measurement | Notes |
|---|---|---|
| **Solution quality** | Best objective value at end of budget | Per run, then summarised across runs |
| **Optimality gap** | See §2 | Report median and IQR, not only the mean |
| **Evaluation count** | Calls to the objective, counted by a framework wrapper (**not** self-reported) | Primary budget unit |
| **Execution time** | `time.perf_counter()` wall clock; `time.process_time()` CPU time | Exclude instance loading; report hardware |
| **Convergence rate** | Best-so-far value as a function of evaluations (anytime curve); **ERT** (expected running time to reach a target) [Hansen2021COCO] | ERT handles unsuccessful runs correctly |
| **Success rate** | Fraction of runs reaching target f ≥ (1 − ε)·f* within budget | Choose and report the ε levels (e.g. 0, 0.1%, 1%) |
| **Constraint satisfaction** | Fraction of runs ending feasible; magnitude of violation | Critical for penalty-based methods |
| **Variance across runs** | Std, IQR, min/max of final quality | Also gives the run-to-run stability claim |
| **Memory** | Peak traced allocation via `tracemalloc`; optional RSS via an extra | `tracemalloc` slows execution, so measure in separate runs from timing |
| **CPU utilisation** | process_time / wall_time × workers | Only meaningful with parallel evaluation |
| **GPU utilisation** | Optional extra only, via vendor tools | **[RECOMMENDATION]** Out of scope until GPU support exists |
| **Hyperparameter sensitivity** | Performance across a grid or design over key parameters; or irace racing [LopezIbanez2016] | Report as heatmaps or tables per algorithm |
| **Scalability** | Quality and time as *n* grows, within an instance class | Log-log plots of time vs. *n* |

### Aggregate views across many instances

- **Performance profiles** [DolanMore2002]: the fraction of problems on which a solver is within a factor τ of the best solver.
- **Data profiles** [MoreWild2009]: the fraction of problems solved to a tolerance within *k* evaluations per (dimension + 1). Designed for derivative-free and black-box comparison, which fits metaheuristics.
- **ECDF of runtime to targets** (COCO style) [Hansen2021COCO].

---

## 4. Statistics

**[ESTABLISHED — Derrac2011, BartzBeielstein2020]**

- Metaheuristic outcomes are usually **non-normal**, so prefer **nonparametric** tests:
  - Two algorithms, paired over instances: **Wilcoxon signed-rank**.
  - Several algorithms over several instances: **Friedman test**, then a post-hoc test with **Holm** (or similar) correction for multiple comparisons.
- Report **effect sizes** (e.g. median difference, Vargha–Delaney A₁₂) alongside p-values. A significant difference can still be practically negligible.
- **Number of runs:** **[RECOMMENDATION]** at least 30 independent runs per (algorithm, instance) for the initial study, with the number fixed *before* running. This figure is a common convention, not a law; power analysis can refine it later **[ASSUMPTION on adequacy]**.
- Pre-register the analysis plan (metrics, tests, α level) in the benchmark configuration file, to avoid choosing tests after seeing results.

---

## 5. Deterministic seeding

**[RECOMMENDATION]**

- **One master seed per experiment.** Derive per-run seeds deterministically, e.g. `SeedSequence(master).spawn(n_runs)`, or a documented hash of (master, algorithm, instance, run index).
- **The same run index uses the same seed across algorithms** (common random numbers). This only pairs *instances and initial conditions*, since algorithms consume randomness differently, but it makes paired tests well-defined.
- **Instance generation is seeded separately** from algorithm randomness, so instances are identical across all algorithms and runs.
- Workers in parallel execution receive **spawned child streams**, never a shared generator.
- Record: master seed, derived seeds, Python version, library versions, OS, CPU model, worker count.
- The reproducibility contract is "same seed + same versions + same platform + serial execution ⇒ identical results", enforced by a test. Parallel and GPU runs are "statistically equivalent", not bit-identical.

---

## 6. Proposed initial benchmark: 0/1 Knapsack

### 6.1 Why knapsack first **[FINDING]**

- **Ground truth is cheap:** DP gives proven optima in *O(nW)* for all reasonable benchmark sizes, and brute force cross-checks small *n*.
- **Hardness is tunable:** Pisinger's instance classes span easy to hard [Pisinger2005].
- **Binary representation** directly tests how continuous-native algorithms are adapted (§6.4).
- **A precedent exists:** GA vs. exact methods on knapsack variants [ChuBeasley1998].

### 6.2 Instance design **[RECOMMENDATION]**

| Dimension | Levels |
|---|---|
| Correlation class [Pisinger2005] | Uncorrelated, weakly correlated, strongly correlated, inverse strongly correlated, subset-sum |
| Size *n* | 20 (brute-force verifiable), 50, 100, 200, 500, 1000 |
| Data range *R* (max weight or value) | 10³ and 10⁴ (affects DP cost via *W*) |
| Capacity | Fraction of total weight, e.g. W = ⌊h/(H+1) · Σwᵢ⌋ (Pisinger's series) or fixed ratios {0.25, 0.5, 0.75} |
| Instances per cell | e.g. 10, generated from a recorded seed |

Generated instances are **saved to files** (with their DP-proven optimum and the Dantzig upper bound) so that the benchmark set is frozen and versioned, not regenerated on each run.

### 6.3 Competitors

| Group | Algorithms | Expected status |
|---|---|---|
| Exact | Brute force (n ≤ 25), DP, B&B (Dantzig bound); optional IP via an extra (OR-Tools / HiGHS / python-mip) | `OPTIMAL` |
| Heuristic baseline | Greedy ratio + best single item | `FEASIBLE` |
| Trajectory | SA, Tabu Search, ILS, VNS | `FEASIBLE` |
| Population | GA, ACO, binary PSO, ABC, BCO, CLONALG, FA, CS, GWO, BA, HS | `FEASIBLE` |
| Sanity | Uniform random sampling with repair at the same budget | `FEASIBLE`, the floor every method must beat |

**[FINDING]** The **random-search baseline at equal budget** is essential. If a metaheuristic does not significantly beat it, the metaphor adds nothing on that class.

### 6.4 Controlled adaptation for binary problems

To isolate the algorithm from adaptation choices, fix these **framework-wide** and vary them only in a dedicated ablation study:

- **Binarisation** (continuous-native algorithms): sigmoid transfer + stochastic rounding (default); alternatives tested in the ablation.
- **Constraint handling:** **greedy repair** by value/weight ratio (drop worst-ratio items until feasible, then add best-ratio items that fit) as the default, following [ChuBeasley1998]. Penalty-based handling only in the ablation.
- **Initialisation:** identical distribution for all population methods (e.g. random feasible via repair).

### 6.5 Budgets

- **Fixed-budget** mode: B ∈ {1,000·n, 10,000·n} evaluations **[ASSUMPTION — to be calibrated in a pilot]**.
- **Fixed-target** mode: stop when within ε of f*; record evaluations used (for ERT).
- Exact methods: unlimited evaluations, but a **wall-clock cap**. Report time-to-optimal and time-to-proof separately (B&B often finds the optimum long before proving it).

### 6.6 Outputs

- A tidy results table: one row per (algorithm, configuration, instance, run). Columns: seed, status, best value, gap, evaluations, time, feasibility, convergence trace reference.
- Summary tables per instance class; performance and data profiles; convergence plots (median plus IQR band); statistical test tables.
- An environment manifest (versions, hardware, seeds).
- **[RECOMMENDATION]** The core writes only stdlib-friendly formats (CSV/JSON). DataFrames and plots belong to optional extras, which also keeps the fleet independence rule intact.

---

## 7. Threats to validity (to state in every report)

- **Implementation quality bias:** a poorly implemented algorithm loses for reasons unrelated to its concept. Mitigation: implementation from the primary source, unit tests against paper examples where they exist, code review, and published code.
- **Parameter bias:** defaults favour some algorithms. Mitigation: equal tuning budgets.
- **Instance bias:** see §1.5.
- **Measurement noise:** timing on shared machines. Mitigation: repeated runs, CPU pinning where possible, reporting evaluations as the primary measure.
- **Overgeneralisation:** knapsack conclusions do not transfer to TSP or continuous problems.

---

## 8. Open questions for approval

1. Accept "evaluations" as the primary budget unit (wall time secondary)?
2. Accept ≥ 30 runs and Friedman + Holm / Wilcoxon as the default statistical protocol?
3. Which optional exact solver backend to support first (OR-Tools vs. HiGHS-via-SciPy vs. python-mip)?
4. Should the frozen instance set be shipped inside the package, or as a separate versioned data artefact?
