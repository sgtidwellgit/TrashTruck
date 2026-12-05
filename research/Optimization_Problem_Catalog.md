# Optimization Problem Catalog

> **Status:** Preliminary research · **Date:** 2026-12-03 · Citation keys refer to `Academic_References.md`.

Labels: **[VERIFIED]** = bibliographic fact checked against Crossref; **[ESTABLISHED]** = standard result in the cited literature or textbooks, not re-proved here; **[ASSUMPTION]** = believed true but unchecked; **[FINDING] / [RECOMMENDATION]** as elsewhere.

**About "known optimal solutions":** benchmark libraries publish optimal or best-known values. **No specific numeric optimum is quoted in this document.** Values must be taken from each library's current table when the benchmark is built, because best-known values keep improving and would otherwise go stale.

---

## Variable-type taxonomy

| Class | Decision variables | Examples below |
|---|---|---|
| **Discrete / combinatorial** | Binary, integer, permutations, partitions, assignments | Knapsack (0/1, multiple, multidimensional), TSP, VRP, bin packing, job shop, assignment, graph colouring, set cover |
| **Continuous** | Real vectors, usually box-bounded | Continuous function optimisation, fractional knapsack |
| **Mixed** | Both | Many resource-allocation and MILP models |
| **Multi-objective** | Any of the above with more than one objective | Multi-objective optimisation |

---

## 1. 0/1 Knapsack Problem

- **Definition [ESTABLISHED, Kellerer2004]:** *n* items with values *vᵢ* > 0 and weights *wᵢ* > 0; capacity *W*.
- **Objective:** maximise Σ vᵢ xᵢ
- **Constraints:** Σ wᵢ xᵢ ≤ W; xᵢ ∈ {0, 1}.
- **Complexity:** NP-hard (the decision version is in Karp's list [Karp1972]), but only **weakly** NP-hard. It is solvable in pseudo-polynomial *O(nW)* time by DP and admits an FPTAS [IbarraKim1975].
- **Applicable algorithms:** brute force (small *n*), greedy (heuristic), DP, branch and bound, IP, CP; GA, SA, Tabu, ACO, binary variants of PSO/ABC/FA/CS/GWO/BA, HS.
- **Benchmarks:** Pisinger's instance classes and generator (uncorrelated, weakly correlated, strongly correlated, inverse strongly correlated, almost strongly correlated, subset-sum, and harder classes) [Pisinger2005]. **[FINDING]** Pisinger shows that instance difficulty depends heavily on the correlation between weights and values. A benchmark must cover several classes, not just random uncorrelated instances, which are typically easy.
- **Known optima:** for generated instances, computable exactly with DP or B&B at moderate sizes, so benchmarks can **always have ground truth**.
- **Applications:** capital budgeting, cargo loading, portfolio selection with indivisible assets, cutting, and selecting features or tests under a budget.

## 2. Fractional Knapsack Problem

- **Definition:** as 0/1 knapsack, but xᵢ ∈ [0, 1].
- **Complexity:** **polynomial**. Greedy by ratio vᵢ/wᵢ is optimal [Dantzig1957], in *O(n log n)* time, or *O(n)* via weighted median **[ESTABLISHED]**.
- **Algorithms:** greedy (exact) or LP.
- **Benchmark role:** **[FINDING]** Not a meaningful target for metaheuristics, since it is solved exactly in polynomial time. Its real value is as the **upper bound for the 0/1 knapsack** (the Dantzig bound), used in branch and bound and in optimality-gap reporting.
- **Applications:** divisible-resource allocation; bounding.

## 3. Multiple Knapsack Problem (MKP-multiple)

- **Definition [ESTABLISHED, Kellerer2004]:** *n* items, *m* knapsacks with capacities *Cⱼ*. Variables xᵢⱼ ∈ {0, 1}.
- **Objective:** maximise Σᵢⱼ vᵢ xᵢⱼ
- **Constraints:** Σᵢ wᵢ xᵢⱼ ≤ Cⱼ for each knapsack *j*; Σⱼ xᵢⱼ ≤ 1 for each item *i*.
- **Complexity:** **strongly** NP-hard, so there is no FPTAS unless P = NP **[ESTABLISHED, Kellerer2004]**.
- **Algorithms:** B&B, IP, GA with assignment encoding, Tabu, SA.
- **Benchmarks:** generated instances following Kellerer2004 and Martello–Toth conventions **[ASSUMPTION: no single canonical library identified in this pass]**.
- **Applications:** multi-vehicle loading; scheduling jobs onto parallel resources.

## 4. Multidimensional Knapsack Problem (MDKP)

- **Definition:** *n* items, *m* resource dimensions; item *i* uses *wᵢₖ* of resource *k*; capacities *Cₖ*.
- **Objective:** maximise Σ vᵢ xᵢ
- **Constraints:** Σᵢ wᵢₖ xᵢ ≤ Cₖ for every dimension *k*; xᵢ ∈ {0, 1}.
- **Complexity:** strongly NP-hard for *m* ≥ 2 **[ESTABLISHED, Kellerer2004]**.
- **Algorithms:** IP solvers (strong at small and medium sizes); GA with repair [ChuBeasley1998]; Tabu; ACO.
- **Benchmarks:** **Chu–Beasley instances in OR-Library** [ChuBeasley1998, Beasley1990]. Best-known values are published, and some large instances have no proven optimum **[ASSUMPTION about current status]**.
- **Applications:** project selection under several budgets; cloud VM placement with CPU, RAM and disk limits.

**[FINDING]** [ChuBeasley1998] is a direct precedent for GarbageTruck's core question: it compares a GA with exact-method results on a knapsack variant and introduced a ratio-based **repair operator** that became standard.

## 5. Traveling Salesman Problem (TSP)

- **Definition:** complete graph on *n* cities with distances *dᵢⱼ*; find a Hamiltonian cycle.
- **Objective:** minimise tour length Σ d_{π(k),π(k+1)} over a permutation π.
- **Constraints:** visit each city exactly once and return to the start. In the IP formulation, subtour-elimination constraints are required [DFJ1954].
- **Complexity:** NP-hard [Karp1972]. Exact DP takes *O(n² 2ⁿ)* [HeldKarp1962]. The metric TSP has a 3/2-approximation (Christofides 1976, ✖ unverified in this pass).
- **Algorithms:** exact (B&B, branch-and-cut, Held–Karp); heuristics (nearest neighbour, 2-opt, Lin–Kernighan [LinKernighan1973]); metaheuristics (ACO [DorigoGambardella1997], GA with permutation operators, SA [Kirkpatrick1983, Cerny1985], Tabu, ILS, VNS). Survey: [Laporte1992].
- **Benchmarks:** **TSPLIB** [Reinelt1991], which publishes optimal tour lengths for its symmetric instances **[ESTABLISHED]**.
- **Applications:** routing, PCB drilling, genome sequencing, scheduling with sequence-dependent setup times.

## 6. Vehicle Routing Problem (VRP)

- **Definition (capacitated, CVRP):** a depot, customers with demands *qᵢ*, and *K* vehicles of capacity *Q*. Find routes starting and ending at the depot.
- **Objective:** minimise total route cost.
- **Constraints:** each customer is visited exactly once; route load ≤ *Q*; fleet size. Variants add time windows (VRPTW), pickup and delivery, heterogeneous fleets, and more.
- **Complexity:** NP-hard (it generalises the TSP) **[ESTABLISHED]**.
- **Origin:** **"The Truck Dispatching Problem"** [DantzigRamser1959], which is a fitting ancestor for a project called GarbageTruck. Waste-collection routing is itself a classic VRP application **[ESTABLISHED]**.
- **Algorithms:** exact branch-cut-and-price (small and medium sizes); savings heuristics; metaheuristics (Tabu, ILS, VNS, GA, ACO, large neighbourhood search). OR-Tools has a dedicated routing library **[VERIFIED — OR-Tools README]**.
- **Benchmarks:** **CVRPLIB**, including the Uchoa et al. "X" instances [Uchoa2017], with best-known solutions maintained **[ESTABLISHED]**.
- **Applications:** logistics, **waste collection**, delivery, field service.

## 7. Bin Packing Problem (BPP)

- **Definition:** items of size *sᵢ* and bins of capacity *C*.
- **Objective:** minimise the number of bins used.
- **Constraints:** each item goes in exactly one bin; the items in a bin total ≤ *C*.
- **Complexity:** strongly NP-hard **[ESTABLISHED, GareyJohnson1979]**. First-Fit-Decreasing and other simple heuristics have proven worst-case bounds [Johnson1974].
- **Algorithms:** FF/FFD/BFD heuristics; exact via IP or column generation; grouping GA [Falkenauer1996]; SA; Tabu.
- **Benchmarks:** **BPPLIB** [Delorme2018], with optimal values available for most instances **[ASSUMPTION about exact coverage]**.
- **Applications:** container loading, memory allocation, cutting stock, VM consolidation.

**[FINDING]** Standard GA encodings perform poorly on bin packing because of symmetry (bins can be relabelled). [Falkenauer1996] introduced **grouping** representations. This is evidence that representation must be pluggable, not hard-wired.

## 8. Job Shop Scheduling Problem (JSSP)

- **Definition:** *n* jobs, each a fixed sequence of operations on *m* machines with processing times. Each machine processes one operation at a time.
- **Objective:** typically minimise **makespan** C_max (alternatives include total tardiness and flow time).
- **Constraints:** precedence within each job; machine capacity (no overlap); usually no preemption.
- **Complexity:** strongly NP-hard for *m* ≥ 3 [GareyJohnsonSethi1976].
- **Algorithms:** CP (very strong in practice), B&B, IP (weaker relaxations); Tabu on the critical-path neighbourhood; GA with operation-based encodings; SA.
- **Benchmarks:** **Taillard instances** [Taillard1993] and the classic Fisher–Thompson instances (✖). Taillard instances come with lower and upper bounds; some are still open **[ASSUMPTION about current open status]**.
- **Applications:** manufacturing, compute-cluster job scheduling, workforce task scheduling.

## 9. Resource Allocation Problem

- **Definition (general):** distribute a limited resource *R* among *n* activities. Activity *i* receives *xᵢ* and returns *fᵢ(xᵢ)*.
- **Objective:** maximise Σ fᵢ(xᵢ) (or minimise cost).
- **Constraints:** Σ xᵢ ≤ R; bounds on each xᵢ; xᵢ may be integer.
- **Complexity:** depends on the variant. The continuous separable convex case is efficiently solvable; integer and non-convex variants are NP-hard in general [Patriksson2008] **[ESTABLISHED]**.
- **Algorithms:** Lagrangian and KKT methods (continuous convex); DP (discrete separable); IP; metaheuristics for non-convex or black-box *fᵢ*.
- **Benchmarks:** **[FINDING]** No single standard library was identified; most work generates its own instances. GarbageTruck would need its own documented generator.
- **Applications:** budget allocation, compute or bandwidth allocation, marketing mix, ERP planning.

## 10. Assignment Problem

- **Definition (linear):** *n* agents, *n* tasks, cost *cᵢⱼ*.
- **Objective:** minimise Σ cᵢⱼ xᵢⱼ
- **Constraints:** each agent gets one task and each task one agent; xᵢⱼ ∈ {0, 1}.
- **Complexity:** **polynomial**: *O(n³)* with the Hungarian method [Kuhn1955, Munkres1957] **[ESTABLISHED]**. SciPy ships `linear_sum_assignment` **[ESTABLISHED]**.
- **Quadratic Assignment Problem (QAP)** [KoopmansBeckmann1957]: the cost depends on pairs of assignments. NP-hard and notoriously difficult [Loiola2007].
- **Algorithms:** linear: Hungarian or auction (exact). QAP: B&B (small sizes); Tabu, SA, GA, ACO.
- **Benchmarks:** **QAPLIB** [Burkard1997], with optimal or best-known values.
- **Benchmark role:** **[FINDING]** The *linear* assignment problem is a **sanity check**: any metaheuristic answer can be compared with the exact polynomial-time optimum. The QAP is the hard combinatorial target.
- **Applications:** task and worker assignment, facility layout (QAP), matching.

## 11. Graph Coloring Problem

- **Definition:** graph G = (V, E). Assign colours c(v) such that c(u) ≠ c(v) for every edge (u, v) ∈ E.
- **Objective:** minimise the number of colours (the chromatic number χ(G)).
- **Complexity:** NP-hard. Deciding *k*-colourability is NP-complete for *k* ≥ 3 [Karp1972] **[ESTABLISHED]**.
- **Algorithms:** greedy and DSATUR [Brelaz1979]; exact via B&B, IP or CP; Tabu (TabuCol), SA, hybrid evolutionary methods.
- **Benchmarks:** **DIMACS colouring instances** [DIMACS1996]. χ is known for some instances and only bounded for others **[ESTABLISHED]**.
- **Applications:** register allocation in compilers, exam and timetable scheduling, frequency assignment.

## 12. Set Cover Problem

- **Definition:** universe *U*, subsets S₁…S_m ⊆ U with costs *cⱼ*.
- **Objective:** minimise Σ cⱼ xⱼ
- **Constraints:** every u ∈ U is covered: Σ_{j: u∈Sⱼ} xⱼ ≥ 1; xⱼ ∈ {0, 1}.
- **Complexity:** NP-hard [Karp1972]. Greedy achieves an H(n) ≈ ln n approximation [Chvatal1979], and ln n is essentially the best possible threshold [Feige1998].
- **Algorithms:** greedy; IP (often strong); Lagrangian heuristics; GA, SA, Tabu.
- **Benchmarks:** OR-Library set-covering instances [Beasley1990] **[ASSUMPTION — the collection exists; current best-known table not checked]**.
- **Applications:** facility and sensor placement, test-suite minimisation, crew scheduling.

## 13. Continuous Function Optimization

- **Definition:** minimise f: ℝᴰ → ℝ, usually within box bounds l ≤ x ≤ u.
- **Constraints:** box bounds; optionally general g(x) ≤ 0 and h(x) = 0.
- **Complexity:** depends on the function. Convex problems are tractable; global optimisation of non-convex functions is NP-hard in general **[ESTABLISHED]**.
- **Algorithms:** gradient-based methods (if derivatives exist); CMA-ES [Hansen2003]; PSO, ABC, FA, CS, GWO, BA, HS; DE; SA; Nelder–Mead.
- **Benchmarks:** **COCO/BBOB** [Hansen2021COCO]. Its functions are **shifted and rotated**, which removes biases such as GWO's origin bias [Niu2019]. CEC competition suites are another option (✖ not reviewed in this pass). Classic functions include Sphere, Rastrigin, Rosenbrock, Ackley and Griewank.
- **Known optima:** analytic for the synthetic functions.
- **Applications:** engineering design, model calibration, hyperparameter tuning.

**[FINDING]** Unshifted classic functions (optimum at the origin) are **unsafe** for comparing algorithms (see [Niu2019]). GarbageTruck's continuous benchmarks must apply shifts and rotations, or delegate to COCO-style suites.

## 14. Multi-objective Optimization

- **Definition:** minimise F(x) = (f₁(x), …, f_k(x)) with k ≥ 2, subject to constraints. The solution is a **Pareto set**: no member is improved in one objective without worsening another.
- **Complexity:** at least as hard as the single-objective versions. The Pareto front can be exponentially large for combinatorial problems **[ESTABLISHED]**.
- **Algorithms:** NSGA-II [Deb2002], SPEA/SPEA2 [ZitzlerThiele1999], MOEA/D [ZhangLi2007], NSGA-III and many-objective methods [Li2015]; scalarisation (weighted sum, ε-constraint) with exact solvers.
- **Benchmarks:** ZDT [Zitzler2000], DTLZ [Deb2005DTLZ]. Multi-objective knapsack instances are also used [ZitzlerThiele1999].
- **Quality indicators:** hypervolume, IGD, spread. These require a reference point or reference front.
- **Applications:** cost versus quality versus risk trade-offs; portfolio optimisation; engineering design.

**[FINDING]** Multi-objective support changes the result type (a set, not a single point) and the metrics. pymoo already covers this space thoroughly (see `Python_Optimization_Ecosystem.md`). **[RECOMMENDATION]** Defer multi-objective support to a later phase, but design the result type so it can grow into a Pareto set without breaking changes.

---

## Summary matrix

| Problem | Type | Complexity | Exact baseline usable at benchmark sizes? | Standard library | Role for GarbageTruck |
|---|---|---|---|---|---|
| 0/1 Knapsack | Binary | Weakly NP-hard | **Yes** (DP, B&B) | Pisinger generator | **First benchmark** |
| Fractional Knapsack | Continuous | Polynomial | Yes (greedy) | — | Upper bound for 0/1 |
| Multiple Knapsack | Assignment | Strongly NP-hard | Small and medium (IP) | Generated | Phase 2 |
| Multidimensional Knapsack | Binary | Strongly NP-hard | Small and medium (IP) | OR-Library (Chu–Beasley) | Phase 2 |
| TSP | Permutation | NP-hard | Small (Held–Karp); larger with B&C | TSPLIB | Phase 2 (permutation representation) |
| VRP | Routing | NP-hard | Small | CVRPLIB | Later |
| Bin Packing | Grouping | Strongly NP-hard | Mostly (IP) | BPPLIB | Later (grouping representation) |
| Job Shop | Scheduling | Strongly NP-hard | Small (CP) | Taillard | Later |
| Resource Allocation | Mixed | Varies | Varies | None standard | Later |
| Assignment (linear) | Permutation | Polynomial | Yes (Hungarian) | — | Sanity check |
| QAP | Permutation | NP-hard | Small | QAPLIB | Later |
| Graph Coloring | Integer | NP-hard | Small | DIMACS | Later |
| Set Cover | Binary | NP-hard | Small and medium (IP) | OR-Library | Phase 2 candidate |
| Continuous functions | Real | Varies | Analytic optimum | COCO/BBOB | Phase 2 |
| Multi-objective | Any | ≥ single-objective | Front approximations | ZDT, DTLZ | Deferred |
