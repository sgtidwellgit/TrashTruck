# GarbageTruck — Research Overview

> *Taking Out the Computational Trash.*
>
> **Status:** Preliminary research complete; **no implementation, no registration, no publication.** · **Date:** 2026-12-03

## 1. Vision (as given)

GarbageTruck is a standalone, vendor-neutral Python optimisation framework focused on nature-inspired algorithms, metaheuristics and combinatorial optimisation. Developers define problems, objectives, constraints and candidate solutions **without needing to know how any particular algorithm is implemented**. It joins the existing food-truck fleet of Python libraries while remaining **independently usable**.

The research question is not "how many algorithms can we implement" but:

> *How can fundamentally different optimisation strategies be consistently defined, executed, evaluated and compared within a reusable framework?*

## 2. Document map

| # | Document | Answers |
|---|---|---|
| 1 | `GarbageTruck_Research_Overview.md` (this) | Scope, method, evidence conventions, application domains, fleet integration |
| 2 | `Optimization_Algorithm_Research.md` | 10 nature-inspired, 5 other metaheuristics, 6 conventional methods, each against the 16 requested attributes |
| 3 | `Optimization_Problem_Catalog.md` | 14 problem classes: formal definitions, complexity, benchmarks, applications |
| 4 | `Python_Optimization_Ecosystem.md` | 9 frameworks (+NiaPy) with live maintenance data; gap analysis |
| 5 | `Benchmarking_Strategy.md` | Fair, reproducible, statistically sound comparison; the 0/1 knapsack pilot design |
| 6 | `Preliminary_Architecture_Considerations.md` | Component options, risks; **nothing decided** |
| 7 | `Academic_References.md` | ~90 references; DOIs machine-verified against Crossref |
| 8 | `PyPI_Registration_Report.md` | Name availability, normalisation rules, PEP 541, minimum viable release |
| 9 | `GarbageTruck_Research_Findings.md` | Feasibility, differentiation, recommendations, phases, **decisions for you** |

## 3. Method

| Activity | How | Evidence quality |
|---|---|---|
| PyPI name availability | PyPI JSON and Simple APIs; full Simple index (956,567 projects) checked against a local re-implementation of Warehouse's name-similarity rule | Primary source |
| PyPI policy | PEP 541 full text; PyPI Acceptable Use Policy; Warehouse source code (`check_project_name`, ultranormalize migration) | Primary source |
| Existing `garbagetruck` package | Metadata via the PyPI API; wheel downloaded into an isolated scratch folder and inspected as a zip (**never installed or executed**) | Primary source |
| Citations | Every DOI resolved via the Crossref REST API, with title, authors, year, venue and pages matched; two drafted DOIs that failed verification were discarded; arXiv metadata checked directly | Primary metadata |
| Ecosystem | PyPI JSON (versions, dates, Python requirements, dependencies) + GitHub API (activity, license, archive state) + READMEs | Primary source |
| Algorithm and problem descriptions | Established literature, cited per item; **not** re-derived from every primary PDF in this pass | Secondary, labelled `[ESTABLISHED]` |

**Restrictions honoured:** no algorithms implemented; no virtual environments created; nothing installed; no fleet repository modified; no packages published; no credentials touched; no benchmark results invented (no benchmarks were run).

### Evidence labels (used in all documents)

| Label | Meaning |
|---|---|
| **[VERIFIED]** | Checked against a primary source during this research |
| **[ESTABLISHED]** | Standard knowledge from cited literature, not independently re-verified |
| **[ANALYSIS]** | Derived in this research (e.g. per-iteration cost) |
| **[FINDING]** | A conclusion drawn from the evidence |
| **[RECOMMENDATION] / [OPTION]** | Proposed; **requires your approval** |
| **[ASSUMPTION]** | Believed true, not verified; flagged for follow-up |
| **[RISK]** | Identified hazard |

---

## 4. Potential application domains

**[FINDING]** In every domain below, the *problem* is domain-specific but the *solver machinery* is generic. That supports the requirement that GarbageTruck stay uncoupled from any application, engine, AI model or industry. Domain knowledge enters only through user-defined problems.

| Domain | Typical optimisation problems | Matching catalog entries | Notes |
|---|---|---|---|
| **Artificial intelligence** | Search and planning; feature or architecture selection; constraint satisfaction | Knapsack (feature selection under budget), set cover, CSP-style CP | Metaheuristics as planners or search back-ends |
| **Machine learning** | Feature selection; hyperparameter search; ensemble pruning; neural-network weight evolution (neuroevolution) | Binary knapsack/subset, continuous | **Avoid duplicating Optuna** for HPO; the GarbageTruck angle is combinatorial subset selection and transparent comparison |
| **Enterprise resource planning** | Production planning, capacity allocation, procurement | Resource allocation, multiple/multidimensional knapsack, job shop | Usually MILP territory; metaheuristics for very large or non-linear variants |
| **Workforce scheduling** | Shift rostering, task assignment, crew scheduling | Assignment, set cover (crew pairing), job shop | CP is very strong here; good benchmark contrast |
| **Logistics** | Routing, loading, warehouse slotting, **waste-collection routes** | VRP [DantzigRamser1959], TSP, bin packing, QAP (layout) | The thematic home of a "GarbageTruck" |
| **Financial optimisation** | Portfolio selection (cardinality-constrained), capital budgeting | 0/1 and multidimensional knapsack; multi-objective (risk vs. return) | Mixed-integer, non-convex variants favour metaheuristics |
| **Inventory management** | Reorder policies, multi-echelon stocking, assortment | Resource allocation, knapsack | Often stochastic, which needs noisy-objective support (future) |
| **Software engineering** | Test-suite minimisation, release planning (the "next release problem"), configuration tuning, register allocation | Set cover, knapsack, graph colouring | Search-based software engineering is an established field **[ASSUMPTION — not surveyed in this pass]** |
| **Game development** | Procedural content generation, level layout, AI-parameter tuning, resource balancing | Continuous, permutation, multi-objective | **Must stay engine-agnostic**: no engine imports, plain callables only |
| **Autonomous agents** | Path and task planning, action sequencing | TSP/VRP-like, scheduling | GarbageTruck as a solver an agent *calls*, not an agent framework |
| **Multi-agent systems** | Task allocation, coalition formation | Assignment, set partitioning | Swarm algorithms are a natural fit conceptually; decentralised execution is out of scope |
| **Computational research** | Reproducible algorithm comparisons; teaching | All | **The strongest fit for the differentiation found** (exact vs. heuristic with rigorous statistics) |

---

## 5. Fleet integration without mandatory dependencies

**Fleet rule (standing):** fleet packages **never import each other**; composition happens only in user code, through plain data such as arrays, dicts and DataFrames.

| Fleet member | Possible user-level composition | Mechanism that keeps independence |
|---|---|---|
| **ThaiTruck** (DataFrame cleaning) | Clean benchmark result tables; profile instance data | GarbageTruck exports CSV/JSON (core) or a DataFrame via an optional `pandas` extra; ThaiTruck consumes DataFrames |
| **RamenTruck** (ML toolkit) | Feature-subset selection by knapsack-style search; ensemble member selection | The user wraps a RamenTruck score in a plain Python objective callable; GarbageTruck never knows it is ML |
| **SushiTruck** (ingestion) | Load benchmark instances (TSPLIB, OR-Library) from files or URLs | SushiTruck produces DataFrames or arrays; the user builds a GarbageTruck problem from them |
| **BentoTruck** (orchestration, per fleet memory) | Run benchmark campaigns as orchestrated jobs | GarbageTruck's benchmark runner is a plain callable with a serialisable config |
| **FishTruck** (anomaly detection) | Detect anomalous runs (outliers in convergence or time) | Consumes exported result tables |
| **ChickenTruck** (knowledge engineering) | Record provenance of benchmark claims (which algorithm, seed, version produced which result) | Consumes the JSON result manifest |

**[RECOMMENDATION]** Document these as *"user code"* recipes, matching the convention already used across the fleet, and never ship helper functions that call another truck.
