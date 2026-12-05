# GarbageTruck — Research Findings

> *Taking Out the Computational Trash.*
>
> **Status:** Final document of the preliminary research phase · **Date:** 2026-12-03 · **Implementation has not started and awaits your approval.**

Labels as defined in `GarbageTruck_Research_Overview.md` §3.

---

## 1. Executive summary

1. **The project is feasible, and it has a real, defensible niche.** **[FINDING]** None of the nine surveyed frameworks combines all three of these:
   - (a) exact solvers *and* metaheuristics behind one problem definition,
   - (b) a result that honestly separates *proven optimal* from *found good*, and
   - (c) a statistically rigorous, evaluation-budgeted benchmark harness.

   That combination is GarbageTruck's contribution.
2. **The PyPI name `garbagetruck` is taken** by a 2016 third-party utility. PyPI's similarity rule also blocks `garbage-truck` and similar variants. **[VERIFIED]** A name decision is the first blocker (§8, decision D1).
3. **The literature supports a critical, comparison-first stance.** Peer-reviewed work questions the novelty of several requested algorithms (FA, BA, GWO) and shows GWO is biased toward the origin. **[VERIFIED citations]** A framework that benchmarks them fairly against exact baselines and random search adds scientific value instead of adding to the noise.
4. **The 0/1 knapsack is a sound first benchmark**: cheap proven optima (DP), tunable hardness (Pisinger classes) and an established GA-vs-exact precedent (Chu & Beasley). **[FINDING]**

---

## 2. Project feasibility

| Dimension | Assessment | Basis |
|---|---|---|
| Technical | **Feasible.** All requested algorithms are well documented; exact baselines are classical or available as optional open-source solvers. | Algorithm research; ecosystem survey |
| Scientific | **Feasible, with discipline.** Fair comparison requires controlled adaptation (binarisation, repair), evaluation budgets, repeated seeded runs and nonparametric statistics. | Benchmarking strategy; [Derrac2011], [BartzBeielstein2020] |
| Dependency | **Feasible with a minimal core** (NumPy only, or stdlib only). Every exact-solver, plotting and DataFrame dependency can be an optional extra. | Ecosystem dependency table |
| Packaging / naming | **Blocked until a name is chosen.** Alternatives are free (`garbagetruck-opt`, `garbagetruck-optimize`, `trashtruck`). | PyPI report |
| Fleet fit | **Good.** The fleet already uses independent packages composed in user code; GarbageTruck fits the pattern. | Fleet rules |
| Effort | **Phased** (§6). The minimum functional release is small; the full vision spans several phases. | — |

---

## 3. Opportunities for differentiation

| # | Opportunity | Why it is not already solved |
|---|---|---|
| O1 | **One problem → many solver families → one comparable result schema** | SciPy and OR-Tools are exact-focused; DEAP, PyGAD, Mealpy and PySwarms are metaheuristic-only; pymoo and Nevergrad are mostly continuous or multi-objective |
| O2 | **Honest solution status** (`OPTIMAL` / `FEASIBLE_BOUNDED` / `FEASIBLE` / …) with gap-to-optimum and gap-to-bound | Metaheuristic libraries report only "best found" |
| O3 | **Built-in scientific benchmark runner** (frozen instance sets, master seed → per-run seeds, evaluation budgets, ERT, performance/data profiles, Friedman/Holm, Wilcoxon) | No surveyed library ships this as a first-class feature |
| O4 | **Framework-enforced evaluation counting** | Most libraries rely on iteration counts or self-reporting |
| O5 | **First-class combinatorial representations** so continuous-native algorithms get *documented, controlled* adaptations | Elsewhere the adaptations are ad hoc (rounding wrappers) |
| O6 | **Minimal core dependencies** | pymoo, Mealpy, PySwarms and NiaPy require matplotlib; OR-Tools requires pandas; Mealpy pins numpy < 2 |
| O7 | **Critical documentation**: each algorithm cites its primary source and links known critiques | Breadth-first libraries do not do this |

**Do not compete on:** algorithm count (Mealpy), MILP/CP solving (OR-Tools, HiGHS), hyperparameter optimisation (Optuna), or multi-objective breadth (pymoo).

---

## 4. Recommended initial algorithm selection

**[RECOMMENDATION — for approval]** A deliberately small first set, chosen to span the three solver families and the main metaheuristic archetypes:

| Phase | Algorithm | Family / archetype | Rationale |
|---|---|---|---|
| **v0.1** (minimum release) | Brute force (guarded *n*) | Exact | Test oracle |
| v0.1 | Dynamic programming (knapsack) | Exact | Proven optima for the benchmark |
| v0.1 | Greedy ratio (+ best single item) | Heuristic baseline | Classic cheap baseline |
| v0.1 | **Simulated Annealing** *or* **Genetic Algorithm** (one only) | Trajectory or population | Demonstrates the strategy interface |
| Phase 2 | The other of SA / GA | — | Both archetypes covered |
| Phase 2 | Random search with repair | Sanity baseline | The floor every method must beat |
| Phase 2 | Branch and bound (Dantzig bound) | Exact, bounded | Shows `FEASIBLE_BOUNDED` and gap reporting |
| Phase 2 | Tabu Search, ILS | Trajectory with memory / perturbation | Strong combinatorial references |
| Phase 2 | **ACO** | Constructive | Exercises the constructive capability |
| Phase 2 | **PSO** (with binarisation) | Continuous swarm | Exercises the continuous→binary adaptation layer |
| Phase 3 | ABC, BCO, CLONALG, HS, VNS | Remaining requested methods | Fill out the comparison |
| Phase 3 | FA, CS, GWO, BA | Critiqued metaphor-based methods | Included **with** critique links, benchmarked on de-biased problems |
| Optional extra | IP / CP via OR-Tools or HiGHS | Exact (external) | Baselines beyond DP / B&B |

**Choice to make for v0.1:** SA is simpler and single-trajectory, with excellent reproducibility. GA exercises population, representation and operator design more thoroughly. **Leaning: SA for v0.1** (smallest correct surface), with GA immediately after.

---

## 5. Recommended initial benchmark problems

| Order | Problem | Why |
|---|---|---|
| 1 | **0/1 Knapsack** (Pisinger classes, n = 20 … 1000) | Proven optima cheaply via DP; tunable hardness; binary representation |
| 2 | Linear Assignment (sanity) | Exact polynomial optimum (Hungarian); validates the permutation representation |
| 3 | Multidimensional Knapsack (OR-Library Chu–Beasley) | Harder, strongly NP-hard; published best-known values |
| 4 | TSP (small TSPLIB instances) | Permutation representation; known optima |
| 5 | Shifted/rotated continuous functions (COCO-style) | The native space of most swarm methods; de-biased against origin bias |
| later | Set cover, bin packing (grouping), job shop, VRP, QAP, graph colouring, multi-objective | Each adds a new representation or result shape |

---

## 6. Proposed development phases

| Phase | Goal | Contents | Exit criterion |
|---|---|---|---|
| **0 — Decisions** | Unblock | Decisions D1–D10 (§8) | Your approval |
| **1 — Minimum functional release (v0.1)** | Establish the project on PyPI legitimately | Knapsack problem; brute force, DP, greedy, SA (or GA); Result with status; seeded reproducibility; tests; README; CHANGELOG | Fleet release gate passes (allowlist sdist, clean build grep, CI green, Docker-verified fixes) **and your explicit publish approval** |
| **2 — Comparison core** | Make comparison the product | Benchmark runner, frozen instance sets, statistics (optional extra), B&B, random search, GA/SA, Tabu, ILS, ACO, PSO + binarisation layer; ask/tell interface | First pilot benchmark report on knapsack, with all threats to validity stated |
| **3 — Breadth with rigour** | Cover the requested algorithm list | ABC, BCO, CLONALG, HS, VNS, FA, CS, GWO, BA; permutation and continuous representations; TSP, MDKP, continuous suites | Every algorithm meets the inclusion criteria (Architecture §8) |
| **4 — Scale and integration** | Production use | Parallel evaluation (executors, child RNG streams), optional exact-solver extras, plugin entry points, fleet "user code" recipes | Performance benchmarks; reproducibility contract tests |
| **5 — Extensions** | Optional | Multi-objective (Pareto results, hypervolume), GPU backends, noisy objectives | Separate design review |

---

## 7. Technical challenges and architectural risks

| # | Challenge / risk | Severity | Mitigation (detail in Architecture §7) |
|---|---|---|---|
| 1 | Unifying black-box, constructive and exact solvers without over-abstraction | High | Capability protocols + a shared Result schema |
| 2 | Fairness of continuous→binary adaptation (binarisation, repair) | High | Framework-level defaults held constant; ablations |
| 3 | Python-loop performance distorting time comparisons | Medium | Evaluations as the primary budget; vectorised batch evaluation |
| 4 | Reproducibility across platforms, parallelism and NumPy versions | Medium | Injected RNG, spawned streams, an explicit reproducibility contract |
| 5 | Scope creep toward algorithm count | Medium | Inclusion criteria; phases |
| 6 | Result schema must later hold Pareto sets | Medium | Design for extension in v0.1 |
| 7 | Dependency drift and conflicts | Medium | NumPy-only core; extras; CI on old and new NumPy |
| 8 | Python floor (3.9 and 3.10 EOL; key extras need ≥ 3.11/3.12) | Low–Medium | Decide the floor now (D4) |
| 9 | Name collision with the 2016 `garbagetruck` package | Medium | Decide names now (D1, D2) |
| 10 | Implementation-quality bias in benchmarks | Medium | Primary-source implementations, tests, published code, stated threats to validity |

---

## 7a. Decisions recorded (2026-12-03)

| ID | Decision | Notes |
|---|---|---|
| **D1** | **Name: TrashTruck** (`trashtruck`) | Re-verified 2026-12-03: `trashtruck`, `trash-truck`, `trash_truck` all return 404 on PyPI; no similarity collision across 956,567 projects; no stdlib clash; `github.com/sgtidwellgit/TrashTruck` free. **Not registered**: PyPI has no reservation mechanism, and a placeholder would breach PEP 541. The name is secured only by the first functional upload, after your approval. |
| **D2** | Import name `trashtruck`; repo `TrashTruck` | **[ASSUMPTION — confirm]**: follows from D1. It also removes the import collision with the 2016 `garbagetruck` package. The local folder is renamed to `E:\TrashTruck` (requested 2026-12-03). |
| **Algorithms** | **Genetic Algorithm, Particle Swarm, Grey Wolf, Bat**, plus "other algorithms" | See the implications below. |

### Implications of the chosen algorithm set **[FINDING]**

- **One discrete-native and three continuous-native algorithms.** GA works on binary encodings natively. PSO, GWO and BA are continuous, so the 0/1 knapsack benchmark needs the binarisation and repair layer (`Benchmarking_Strategy.md` §6.4) from the start, not in Phase 2.
- **This set is a good scientific test bed.** PSO is the reference swarm method. The 2023 critique [CamachoVillalon2023] argues that GWO and BA are PSO-like reformulations. Benchmarking all three side by side, with identical adaptation layers, directly tests that claim.
- **GWO origin bias** [Niu2019]: continuous benchmarks must use shifted or rotated functions. The binary knapsack does not have this issue in the same form, but the binarisation threshold should be checked for an analogous bias toward all-0 or all-1 solutions.
- **Exact baselines are still required** (brute force, DP, greedy), so that the four metaheuristics can be scored against proven optima and a random-search floor. They are infrastructure, not competitors.
- **"Other algorithms" — needs clarification.** Either (a) the remaining requested metaheuristics (SA, Tabu, HS, VNS, ILS), or (b) the conventional baselines. Until clarified, the plan assumes (b) is needed regardless and (a) follows in a later phase.
- **First-release metaheuristic (D6):** SA is no longer in the set. **GA** becomes the v0.1 metaheuristic, since it needs no binarisation layer. PSO, GWO and BA follow in Phase 2 with the adaptation layer.

## 8. Outstanding decisions requiring your approval

| ID | Decision | Options | Research leaning |
|---|---|---|---|
| **D1** | **PyPI distribution name** | `garbagetruck-opt` · `garbagetruck-optimize` · `trashtruck` · ask the 2016 owner for a voluntary transfer | `garbagetruck-opt`: keeps the brand; free; no policy friction |
| **D2** | **Import name** | `garbagetruck` (brand; small clash risk with the 2016 package) · `garbagetruck_opt` (no clash) | Depends on D1. If the distribution is `garbagetruck-opt`, importing as `garbagetruck` is defensible but should be a conscious choice |
| D3 | Create GitHub repo `sgtidwellgit/GarbageTruck` | Now · after D1 | After D1 (the repo name may follow the package name) |
| D4 | Python version floor | ≥ 3.9 (fleet precedent) · ≥ 3.11 · ≥ 3.12 | ≥ 3.11 |
| D5 | Core dependency policy | stdlib-only · NumPy-only · NumPy + SciPy | NumPy-only |
| D6 | v0.1 metaheuristic | SA · GA | SA |
| D7 | v0.1 scope as listed in PyPI report §6 | Approve · amend | — |
| D8 | Problem/solver interface style | Capability protocols · inheritance · functional | Capability protocols + ask/tell, *to be prototyped before committing* |
| D9 | Benchmark protocol defaults | Evaluations as primary budget; ≥ 30 runs; Friedman + Holm / Wilcoxon | Approve as defaults |
| D10 | Naming theme for modules | Waste-collection theme (e.g. `dumpster`, `compactor`, `recycling`) · descriptive names · fleet food theme | Your call; plain-language aliases in the docs either way |
| D11 | Optional exact-solver backend to support first | OR-Tools · HiGHS via SciPy · python-mip | No strong leaning; OR-Tools is most capable, HiGHS-via-SciPy is lightest |
| D12 | Whether frozen benchmark instances ship inside the package | Inside · separate data artefact | Separate (keeps the wheel small) |

---

## 9. What was **not** done (by instruction or by limits of this pass)

- No code was written, nothing was installed, and no virtual environment was created; no fleet repository was modified; nothing was published or registered; no contact was made with the existing `garbagetruck` owner.
- No benchmarks were run, so **this research contains no performance numbers**.
- Primary-source PDFs were not read in full for every algorithm. Algorithm mechanics are labelled `[ESTABLISHED]`, and the ✖ items in `Academic_References.md` §J must be verified before any citation is published.
- PyPI download statistics for the existing `garbagetruck` package were not retrieved (only relevant if you pursue a PEP 541 or voluntary transfer).
