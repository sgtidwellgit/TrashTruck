# Optimization Algorithm Research

> **Status:** Preliminary research · **Date:** 2026-12-03 · Citation keys refer to `Academic_References.md`.

## Evidence labels

| Label | Meaning |
|---|---|
| **[VERIFIED]** | Bibliographic fact (authors, year, venue, DOI) checked against Crossref in this pass. |
| **[ESTABLISHED]** | Standard, widely documented textbook knowledge about how the algorithm works; not re-derived from the primary paper in this pass. |
| **[ANALYSIS]** | Derived in this research, e.g. per-iteration cost counted from the algorithm's steps. |
| **[FINDING] / [RECOMMENDATION] / [ASSUMPTION]** | As defined in the other documents. |

**No performance statistics appear in this document.** Statements such as "converges quickly" or "performs well" are deliberately avoided unless a cited source establishes them. Empirical comparison is the job of the benchmark (see `Benchmarking_Strategy.md`).

### Notation

| Symbol | Meaning |
|---|---|
| *N* | Population, swarm or colony size |
| *D* | Dimension (number of decision variables) |
| *T* | Number of iterations or generations |
| *C_f* | Cost of one objective-function evaluation |
| *n* | Number of items, cities or nodes (combinatorial problems) |

Most metaheuristics cost about *O(T · N · (D + C_f))*. In practice *C_f* usually dominates, which is why **objective-function evaluations, not iterations, are the fair unit of comparison**. **[ANALYSIS]**

---

## Part 1 — Nature-inspired algorithms

### 1.1 Ant Colony Optimization (ACO)

| Field | Content |
|---|---|
| Originators | Marco Dorigo, with Vittorio Maniezzo and Alberto Colorni **[VERIFIED]** |
| Introduced | 1992 (Dorigo's PhD thesis); journal version 1996 **[VERIFIED for 1996]** |
| Original publication | [Dorigo1992] (thesis, no DOI); [Dorigo1996] *Ant System* |
| DOI | 10.1109/3477.484436; Ant Colony System variant: 10.1109/4235.585892 [DorigoGambardella1997] |
| Inspiration | Ant foraging: ants deposit pheromone on paths, and shorter paths accumulate pheromone faster (stigmergy). |
| Process **[ESTABLISHED]** | Each of *m* artificial ants builds a complete solution step by step. Each step is chosen with probability ∝ τ^α · η^β, where τ is pheromone and η is a problem-specific heuristic such as 1/distance. Afterwards all pheromone evaporates (τ ← (1−ρ)τ), and good solutions deposit new pheromone. Variants (Ant Colony System, MAX–MIN Ant System) change the update and selection rules. |
| Problem types | **Discrete / constructive**, especially graph and sequencing problems (TSP, VRP, scheduling, assignment). Continuous variants exist (ACO_R, ✖ unverified). |
| Parameters | Colony size *m*, α (pheromone weight), β (heuristic weight), ρ (evaporation), Q (deposit amount), τ₀ (initial pheromone), number of iterations. |
| Complexity **[ANALYSIS]** | Construction on an *n*-node graph: *O(m · n²)* per iteration. A pheromone matrix needs *O(n²)* memory. |
| Advantages | Naturally builds feasible solutions step by step. Uses problem heuristics directly (η). Strong record on routing problems [DorigoGambardella1997]. |
| Disadvantages | Needs a **construction graph** and a heuristic η, so it is not plug-and-play for an arbitrary black-box function. Has several interacting parameters. |
| Limitations | Pheromone memory grows quadratically. Pheromone values can saturate and stall the search (MAX–MIN bounds address this). |
| Convergence | Convergence-in-value proofs exist for some ACO variants (Gutjahr 2000; Stützle & Dorigo 2002; ✖ not verified in this pass). There is no general finite-time guarantee. |
| Parallelism | High. Ants build solutions independently within an iteration; the pheromone update is the synchronisation point. |
| GPU | Moderate. Construction is sequential within each ant and has data-dependent branching. Evaluation and the pheromone update vectorise well. |
| Reproducibility | Uses roulette-wheel sampling at every step. Seed the RNG per run; parallel ants need independent RNG streams. |

### 1.2 Artificial Bee Colony (ABC)

| Field | Content |
|---|---|
| Originators | Derviş Karaboğa (2005); with Bahriye Baştürk (2007) **[VERIFIED for 2007]** |
| Introduced | 2005 technical report; journal version 2007 |
| Original publication | [Karaboga2005] (TR06, Erciyes University, no DOI); [KarabogaBasturk2007] |
| DOI | 10.1007/s10898-007-9149-x |
| Inspiration | Honeybee foraging: employed bees, onlooker bees, and scouts that abandon exhausted food sources. |
| Process **[ESTABLISHED]** | *SN* food sources are candidate solutions. **Employed** bees perturb their source using a randomly chosen neighbour in one dimension, and keep the result greedily. **Onlookers** pick sources in proportion to fitness and perturb them the same way. A source that has not improved for `limit` trials is abandoned and replaced at random by a **scout**. |
| Problem types | Originally **continuous**, bound-constrained. Discrete and binary variants exist in the later literature [Karaboga2014]. |
| Parameters | Colony size (2·*SN*), `limit`, maximum cycles. Notably few parameters. |
| Complexity **[ANALYSIS]** | *O(SN · (D + C_f))* per cycle. Each perturbation changes one dimension, but the full evaluation cost is still paid. |
| Advantages | Few parameters. The scout phase gives explicit diversification. |
| Disadvantages | Changing one dimension at a time can be slow on non-separable problems **[ASSUMPTION — commonly reported, not verified here]**. |
| Limitations | Binary or combinatorial use needs a mapping or discretisation. |
| Convergence | No general proof was found in this pass. Analysed empirically [KarabogaBasturk2008]. |
| Parallelism | High within each phase. Phases are sequential. |
| GPU | Good for evaluation; the per-source greedy selection is simple. |
| Reproducibility | Standard. Seed the RNG; the neighbour and dimension choices are random. |

### 1.3 Bee Colony Optimization (BCO) — a different algorithm from ABC

| Field | Content |
|---|---|
| Originators | Panta Lučić and Dušan Teodorović |
| Introduced | 2001 ("Bee System"); renamed and generalised as BCO around 2005–2006 **[VERIFIED for 2006]** |
| Original publication | [LucicTeodorovic2001] (TRISTAN IV preprints, no DOI); [Teodorovic2006]; overview [Davidovic2015] |
| DOI | 10.1109/NEUREL.2006.341200; overview 10.2298/YJOR131011017D |
| Inspiration | Bees build solutions in alternating **forward passes** (explore and build partial solutions) and **backward passes** (return to the hive, compare, and decide whether to stay loyal to a partial solution or follow a recruiter). |
| Process **[ESTABLISHED, per Davidovic2015]** | Two families exist. **Constructive BCO** builds solutions step by step, like ACO. **Improvement BCO (BCOi)** modifies complete solutions. Loyalty and recruitment decisions are made probabilistically from the relative quality of the partial solutions. |
| Problem types | **Discrete combinatorial**, mainly transportation, scheduling and routing [Teodorovic2015]. |
| Parameters | Number of bees *B*, number of constructive moves per forward pass *NC*, stopping criterion. |
| Complexity | Problem-dependent; no general bound was found. |
| Advantages | Designed for combinatorial problems from the start. Few parameters. |
| Disadvantages | Small software footprint: little open-source tooling. Easy to confuse with ABC. |
| Limitations | Constructive BCO needs a problem-specific construction procedure, as ACO does. |
| Convergence | No general proof was found in this pass. |
| Parallelism | High within each forward pass. |
| GPU | Limited; construction is branch-heavy. |
| Reproducibility | Standard. |

**[FINDING]** ABC and BCO are often conflated. A framework that ships both must name them unambiguously.

### 1.4 Genetic Algorithms (GA)

| Field | Content |
|---|---|
| Originators | John H. Holland. Popularised by David E. Goldberg. |
| Introduced | 1975 (book). Related evolutionary computation dates back to the 1950s–60s. |
| Original publication | [Holland1975]; [Goldberg1989] |
| DOI | 1992 MIT Press edition: 10.7551/mitpress/1090.001.0001 **[VERIFIED]** |
| Inspiration | Darwinian natural selection and genetic recombination. |
| Process **[ESTABLISHED]** | A population of encoded solutions is evaluated. Parents are selected by fitness (tournament, roulette or rank). Crossover recombines them, mutation perturbs them, and survivors are chosen for the next generation, optionally with **elitism**. Repeat. |
| Problem types | **Any representation**: binary, integer, real-valued, permutation, tree (genetic programming). Discrete, continuous and mixed. |
| Parameters | Population size, crossover rate and operator, mutation rate and operator, selection scheme and pressure, elitism count, number of generations. |
| Complexity **[ANALYSIS]** | *O(T · N · (D + C_f))*, plus *O(N log N)* per generation if selection sorts the population. |
| Advantages | The most representation-agnostic family. Mature theory and practice. Easy to hybridise ("memetic" GAs add local search). |
| Disadvantages | Many design choices; results depend heavily on the operators chosen. Prone to premature convergence without diversity control. |
| Limitations | Constraint handling is not native and needs a repair, penalty or decoder (see `Preliminary_Architecture_Considerations.md`). |
| Convergence | Elitist GAs converge in probability to the global optimum on finite spaces (Rudolph 1994, ✖ unverified). Non-elitist canonical GAs do not. |
| Parallelism | Very high. Evaluation is embarrassingly parallel; island models parallelise further. |
| GPU | Very good for vectorised evaluation and operators on fixed-length encodings. |
| Reproducibility | Many random draws. Seed one generator; spawn independent child streams for parallel evaluation. |

### 1.5 Particle Swarm Optimization (PSO)

| Field | Content |
|---|---|
| Originators | James Kennedy and Russell Eberhart **[VERIFIED]** |
| Introduced | 1995 |
| Original publication | [KennedyEberhart1995]; inertia weight [ShiEberhart1998]; constriction [ClercKennedy2002] |
| DOI | 10.1109/ICNN.1995.488968 |
| Inspiration | Social behaviour of bird flocks and fish schools. |
| Process **[ESTABLISHED]** | Each particle has a position *x* and velocity *v*. Update: *v ← w·v + c₁r₁(p_best − x) + c₂r₂(g_best − x)*, then *x ← x + v*. Here *p_best* is the particle's own best and *g_best* is the best of the swarm or its neighbourhood. |
| Problem types | **Continuous**, bound-constrained. Binary PSO (Kennedy & Eberhart 1997, ✖) and permutation variants exist, but they redefine "velocity". |
| Parameters | Swarm size, inertia *w*, cognitive *c₁*, social *c₂*, velocity clamp, neighbourhood topology. |
| Complexity **[ANALYSIS]** | *O(T · N · (D + C_f))*. |
| Advantages | Simple and few parameters. Stability is understood theoretically [ClercKennedy2002]. |
| Disadvantages | The global-best topology can converge prematurely. Performance depends on the topology and the parameters. |
| Limitations | Does not natively handle discrete spaces. |
| Convergence | Stability (non-divergence) conditions on the parameters are established [ClercKennedy2002]. Standard PSO has no global-optimality guarantee. |
| Parallelism | High within an iteration; synchronous versus asynchronous updates differ in behaviour. |
| GPU | Excellent. All operations are dense vector arithmetic. |
| Reproducibility | Synchronous and asynchronous updates give different trajectories, so the update mode must be recorded. |

### 1.6 Artificial Immune Systems (AIS) — a family, not one algorithm

| Field | Content |
|---|---|
| Originators | J. D. Farmer, N. Packard, A. Perelson (1986, foundations); S. Forrest et al. (1994, negative selection); L. N. de Castro and F. J. Von Zuben (2002, CLONALG) **[VERIFIED]** |
| Introduced | 1986 onward |
| Original publications | [Farmer1986]; [Forrest1994]; [deCastroVonZuben2002] |
| DOI | 10.1016/0167-2789(86)90240-X; 10.1109/RISP.1994.296580; 10.1109/TEVC.2002.1011539 |
| Inspiration | The adaptive immune system: clonal selection, affinity maturation, self/non-self discrimination, idiotypic networks. |
| Process **[ESTABLISHED]**, CLONALG for optimisation | Select the best antibodies. Clone them in proportion to affinity (fitness). Mutate clones with **hypermutation inversely proportional to affinity**. Reselect the best, and replace the worst *d* with random newcomers. |
| Problem types | Optimisation (CLONALG, opt-aiNet), anomaly detection (negative selection), pattern recognition. For GarbageTruck, **only clonal selection is in scope**. |
| Parameters (CLONALG) | Population *N*, number selected *n*, clone factor β, mutation rate scaling ρ, replacement count *d*. |
| Complexity **[ANALYSIS]** | Per generation: *O(N log N)* for sorting, plus *O(N_clones · (D + C_f))*. Clone counts can make evaluation-heavy runs expensive. |
| Advantages | Built-in diversity (newcomers, affinity-scaled mutation). Suited to multimodal problems. |
| Disadvantages | An umbrella term; "AIS" does not specify one algorithm. Overlaps considerably with evolution strategies. |
| Limitations | Clone count multiplies evaluations per generation, so budgets must be stated in evaluations. |
| Convergence | No general proof was found in this pass. |
| Parallelism / GPU | Like a GA: high and good. |
| Reproducibility | Standard. |

**[FINDING]** If GarbageTruck implements AIS it should name the concrete algorithm (e.g. `clonalg`), not "AIS".

### 1.7 Firefly Algorithm (FA)

| Field | Content |
|---|---|
| Originator | Xin-She Yang **[VERIFIED for 2009]** |
| Introduced | 2008 (book); 2009 (conference paper) |
| Original publication | [Yang2008] (book, no DOI); [Yang2009] |
| DOI | 10.1007/978-3-642-04944-6_14 |
| Inspiration | Fireflies attract each other by flashing; attractiveness falls with distance. |
| Process **[ESTABLISHED]** | For every pair (*i*, *j*) where *j* is brighter, move *i* toward *j* by β₀·e^(−γr²)·(x_j − x_i) + α·ε, where ε is random noise. |
| Problem types | **Continuous**. |
| Parameters | Population *N*, β₀ (base attractiveness), γ (light absorption), α (randomisation, often decayed over time). |
| Complexity **[ANALYSIS]** | **O(N² · D) movement cost per iteration** because of all-pairs comparisons. Moves inside the pairwise loop can trigger up to *O(N²)* evaluations, depending on the implementation. This variable must be fixed and documented. |
| Advantages | Automatic subgrouping into multiple attractors (reported in [Yang2009]). |
| Disadvantages | Quadratic cost in population size. |
| Limitations | **Strong critique:** [CamachoVillalon2023] argues FA (and GWO, BA and others) are not genuinely novel and reproduce known PSO-type mechanics under a new metaphor. |
| Convergence | No general proof was found. |
| Parallelism | High (the pairwise loop vectorises). |
| GPU | Good: pairwise distances are a matrix operation. |
| Reproducibility | Results depend on the order of updates within an iteration (sequential versus synchronous), so the order must be fixed and recorded. |

### 1.8 Cuckoo Search (CS)

| Field | Content |
|---|---|
| Originators | Xin-She Yang and Suash Deb **[VERIFIED]** |
| Introduced | 2009 |
| Original publication | [YangDeb2009] |
| DOI | 10.1109/NABIC.2009.5393690 |
| Inspiration | Brood parasitism of some cuckoo species, combined with **Lévy flights** (heavy-tailed random walks). |
| Process **[ESTABLISHED]** | Generate a new solution with a Lévy-flight step and compare it with a randomly chosen nest, keeping the better. A fraction *p_a* of the worst nests is abandoned and rebuilt. Keep the best. |
| Problem types | **Continuous**. Discrete variants exist in the later literature. |
| Parameters | Number of nests *n*, discovery probability *p_a*, step-size scale α, Lévy exponent (commonly β = 1.5 via Mantegna's algorithm). |
| Complexity **[ANALYSIS]** | *O(T · n · (D + C_f))*. |
| Advantages | Few parameters. Heavy-tailed steps allow occasional long jumps. |
| Disadvantages | Sensitive to step-size scaling relative to the size of the search domain. |
| Limitations | Lévy sampling must be implemented carefully (numerical stability). |
| Convergence | No general proof was found in this pass. |
| Parallelism / GPU | High and good. |
| Reproducibility | Heavy-tailed sampling makes run-to-run variance large, so more repetitions are needed. |

### 1.9 Grey Wolf Optimizer (GWO)

| Field | Content |
|---|---|
| Originators | Seyedali Mirjalili, Seyed Mohammad Mirjalili, Andrew Lewis **[VERIFIED]** |
| Introduced | 2014 |
| Original publication | [Mirjalili2014] |
| DOI | 10.1016/j.advengsoft.2013.12.007 |
| Inspiration | Grey wolf social hierarchy (alpha, beta, delta, omega) and hunting. |
| Process **[ESTABLISHED]** | Each wolf moves to the average of three positions, each computed relative to the α, β and δ leaders, with coefficients driven by a parameter *a* that decreases linearly from 2 to 0. |
| Problem types | **Continuous**. |
| Parameters | Pack size and maximum iterations; *a* follows a fixed schedule. Few parameters. |
| Complexity **[ANALYSIS]** | *O(T · N · (D + C_f))*. |
| Advantages | Very simple. Few parameters. |
| Disadvantages | **Search bias toward the origin of the coordinate system:** [Niu2019] shows GWO's performance degrades when the optimum is shifted away from the origin. Results on unshifted benchmarks (optimum at 0) are therefore misleading. [CamachoVillalon2023] critiques its novelty. |
| Limitations | Comparisons are only meaningful on **shifted/rotated** benchmark functions (such as COCO/BBOB). |
| Convergence | No general proof was found. |
| Parallelism / GPU | High and excellent. |
| Reproducibility | Standard. |

**[FINDING]** The GWO critique is the strongest concrete evidence in this research that GarbageTruck's benchmarks **must** use shifted, rotated or otherwise de-biased problems. Otherwise algorithm rankings can be artefacts of where the optimum happens to lie.

### 1.10 Bat Algorithm (BA)

| Field | Content |
|---|---|
| Originator | Xin-She Yang **[VERIFIED]** |
| Introduced | 2010 |
| Original publication | [Yang2010] |
| DOI | 10.1007/978-3-642-12538-6_6 |
| Inspiration | Microbat echolocation: pulse frequency, loudness and emission rate. |
| Process **[ESTABLISHED]** | Each bat draws a frequency *f* ∈ [f_min, f_max] and updates velocity and position relative to the global best (PSO-like). With probability tied to the pulse rate *r*, it takes a local random walk around the best. A move is accepted subject to loudness *A*; *A* decreases and *r* increases on improvement. |
| Problem types | **Continuous**. |
| Parameters | Population, f_min, f_max, initial *A* and *r*, α (loudness decay), γ (pulse-rate growth). |
| Complexity **[ANALYSIS]** | *O(T · N · (D + C_f))*. |
| Advantages | Includes an explicit, adaptive switch between global and local search. |
| Disadvantages | Many parameters for what is structurally a PSO variant. Named in [CamachoVillalon2023]. |
| Limitations | Equivalence to PSO-type updates limits its unique value. |
| Convergence | No general proof was found. |
| Parallelism / GPU | High and excellent. |
| Reproducibility | Standard. |

---

## Part 2 — Other metaheuristics

### 2.1 Simulated Annealing (SA)

| Field | Content |
|---|---|
| Originators | S. Kirkpatrick, C. D. Gelatt, M. P. Vecchi (1983); independently V. Černý (1985). Acceptance rule from Metropolis et al. (1953). **[VERIFIED]** |
| Original publication | [Kirkpatrick1983]; [Cerny1985]; [Metropolis1953] |
| DOI | 10.1126/science.220.4598.671; 10.1007/BF00940812; 10.1063/1.1699114 |
| Inspiration | Annealing in metallurgy: slow cooling lets a material reach a low-energy state. |
| Process **[ESTABLISHED]** | From the current solution, propose a neighbour. Always accept an improvement. Accept a worsening Δ with probability e^(−Δ/T). Lower the temperature *T* according to a schedule. |
| Problem types | **Any** representation with a neighbourhood: discrete, continuous or mixed. |
| Parameters | Initial temperature T₀, cooling schedule (geometric α, linear, logarithmic), moves per temperature, final temperature or budget, neighbourhood operator. |
| Complexity **[ANALYSIS]** | *O(iterations · (C_neighbour + C_f))*. Incremental (delta) evaluation often makes C_f much cheaper than a full evaluation. |
| Advantages | Simple and general. Memory use is minimal (one solution). Very well studied. |
| Disadvantages | Sensitive to the cooling schedule. Single-trajectory, so it is harder to parallelise. |
| Limitations | Proven asymptotic convergence requires logarithmic cooling (Hajek 1988, ✖ unverified), which is impractically slow. Practical schedules give no guarantee. |
| Convergence | Asymptotic convergence in probability under logarithmic schedules (theory). |
| Parallelism | Low per chain. Use multiple independent chains or parallel tempering. |
| GPU | Poor per chain. Good only for many independent chains. |
| Reproducibility | Excellent with a seeded RNG; single-threaded and deterministic given the seed. |

### 2.2 Tabu Search (TS)

| Field | Content |
|---|---|
| Originator | Fred Glover **[VERIFIED]** |
| Introduced | 1986 |
| Original publication | [Glover1986]; [Glover1989]; [Glover1990] |
| DOI | 10.1016/0305-0548(86)90048-1 |
| Inspiration | Human memory: avoid revisiting recent decisions. Not biological. |
| Process **[ESTABLISHED]** | At each step, move to the **best admissible neighbour**, even if it is worse. Recently used move attributes are marked *tabu* for *tenure* iterations. An **aspiration criterion** can override tabu status (e.g. when a move gives a new global best). Long-term memory drives intensification and diversification. |
| Problem types | Mainly **discrete/combinatorial**. Continuous variants exist. |
| Parameters | Tabu tenure, neighbourhood definition, candidate-list size, aspiration rule, diversification strategy. |
| Complexity **[ANALYSIS]** | *O(iterations · \|Neighbourhood\| · C_eval)*. Usually dominated by scanning the neighbourhood, so incremental evaluation is critical. |
| Advantages | Deterministic, given a deterministic tie-break. Strong on many combinatorial problems. Memory structures are flexible. |
| Disadvantages | The design is problem-specific (what is a move, and what is made tabu). Scanning the full neighbourhood is expensive. |
| Limitations | Not a black-box method in practice: it needs move and attribute definitions. |
| Convergence | No general finite-time guarantee. |
| Parallelism | Neighbourhood evaluation parallelises well. |
| GPU | Possible for regular neighbourhoods (e.g. single bit flips); limited otherwise. |
| Reproducibility | Excellent, but **tie-breaking must be specified**; otherwise dictionary or set ordering can change results. |

### 2.3 Harmony Search (HS)

| Field | Content |
|---|---|
| Originators | Zong Woo Geem, Joong Hoon Kim, G. V. Loganathan **[VERIFIED]** |
| Introduced | 2001 |
| Original publication | [Geem2001] |
| DOI | 10.1177/003754970107600201 |
| Inspiration | Musicians improvising toward a pleasing harmony. |
| Process **[ESTABLISHED]** | Keep a *harmony memory* of HMS solutions. Build a new solution variable by variable: with probability HMCR take a value from memory, then with probability PAR adjust its pitch by ±bw; otherwise pick a random value. Replace the worst memory entry if the new solution is better. |
| Problem types | Continuous and discrete. |
| Parameters | HMS, HMCR, PAR, bandwidth bw, number of improvisations. |
| Complexity **[ANALYSIS]** | *O(iterations · (D + C_f))*; one new solution per iteration. |
| Advantages | Simple; handles discrete variables natively. |
| Disadvantages | **Novelty disputed:** Weyland (2010, ✖ unverified) argues HS is a special case of evolution strategies; [Sorensen2015] uses HS as an example of the metaphor problem. |
| Limitations | One evaluation per iteration makes parallelisation awkward. |
| Convergence | No general proof was found. |
| Parallelism | Low unless batched. |
| GPU | Poor. |
| Reproducibility | Standard. |

### 2.4 Variable Neighborhood Search (VNS)

| Field | Content |
|---|---|
| Originators | Nenad Mladenović and Pierre Hansen **[VERIFIED]** |
| Introduced | 1997 |
| Original publication | [MladenovicHansen1997] |
| DOI | 10.1016/S0305-0548(97)00031-2 |
| Inspiration | Mathematical, not biological: a local optimum for one neighbourhood need not be one for another, and a global optimum is a local optimum for every neighbourhood. |
| Process **[ESTABLISHED]** | Start with *k* = 1. **Shake**: take a random solution from neighbourhood N_k(x). Apply **local search**. If the result improves on *x*, move to it and reset *k* = 1; otherwise *k* ← *k* + 1 up to k_max. |
| Problem types | Primarily **discrete/combinatorial**; continuous variants exist. |
| Parameters | The sequence of neighbourhoods N_1…N_kmax, the local-search procedure, stopping criterion. Very few numeric parameters. |
| Complexity | Dominated by the local-search cost. |
| Advantages | Conceptually clean; few parameters; strong practical record in combinatorial optimisation [GendreauPotvin2005]. |
| Disadvantages | Needs a nested family of neighbourhoods, which is problem-specific. |
| Limitations | Single-trajectory. |
| Convergence | No general finite-time guarantee. |
| Parallelism | Moderate (parallel shaking or local search). |
| GPU | Poor. |
| Reproducibility | Excellent with a seeded RNG and deterministic local search. |

### 2.5 Iterated Local Search (ILS)

| Field | Content |
|---|---|
| Originators | Formalised by H. R. Lourenço, O. C. Martin, T. Stützle (2003). Antecedent: Martin, Otto & Felten (1991), "large-step Markov chains". |
| Introduced | 1991 (antecedent); 2003 (framework) |
| Original publication | [Martin1991] (no DOI); [Lourenco2003] |
| DOI | 10.1007/0-306-48056-5_11 **[VERIFIED]** |
| Inspiration | Mathematical: a random walk over the space of local optima. |
| Process **[ESTABLISHED]** | x* ← LocalSearch(x₀). Repeat: x' ← Perturb(x*); x'* ← LocalSearch(x'); x* ← Accept(x*, x'*). |
| Problem types | Any problem with a local search; mainly combinatorial. |
| Parameters | Perturbation strength, acceptance criterion (better-only, random walk, SA-like), local-search procedure. |
| Complexity | Dominated by local search. |
| Advantages | Minimal and modular. It is a natural **wrapper around any local search**, including problem-specific heuristics such as Lin–Kernighan [LinKernighan1973]. |
| Disadvantages | Perturbation strength is critical and problem-dependent. |
| Limitations | Single-trajectory. |
| Convergence | No general finite-time guarantee. |
| Parallelism / GPU | Low / poor (use independent restarts). |
| Reproducibility | Excellent. |

---

## Part 3 — Conventional (baseline and exact) methods

These provide the **reference points** that tell us whether a metaheuristic's answer is good, and in some cases whether it is provably optimal.

| Method | Originators / key reference | Year | DOI | Guarantees | Complexity (0/1 knapsack example) | Notes |
|---|---|---|---|---|---|---|
| **Brute-force enumeration** | No single originator (folklore) | — | — | **Exact; proves optimality** | *O(2ⁿ · n)* | Only feasible for tiny *n* (practical limit ≈ 20–25 on commodity hardware **[ASSUMPTION]**). Invaluable as a **test oracle**. |
| **Greedy** | Fractional knapsack: [Dantzig1957]. Greedy optimality on matroids: [Edmonds1971]. Set-cover greedy: [Chvatal1979]. | 1957 / 1971 / 1979 | 10.1287/opre.5.2.266; 10.1007/BF01584082; 10.1287/moor.4.3.233 | Exact for the fractional knapsack and for matroids. For 0/1 knapsack, ratio-greedy alone can be arbitrarily bad, but max(greedy, best single item) is a ½-approximation **[ESTABLISHED, Kellerer2004]** | *O(n log n)* | The cheapest baseline. |
| **Dynamic programming** | Richard Bellman [Bellman1957]. TSP: [HeldKarp1962] | 1957 | Held–Karp: 10.1137/0110015 | **Exact; proves optimality** | 0/1 knapsack *O(n·W)*, which is **pseudo-polynomial** (depends on the numeric capacity *W*). Held–Karp TSP *O(n²·2ⁿ)*. | Correct only for integer weights (or after scaling). Memory *O(W)* for the value only, *O(n·W)* to reconstruct the item set. |
| **Branch and bound** | Ailsa Land, Alison Doig [LandDoig1960] | 1960 | 10.2307/1910129 | **Exact; proves optimality** using bounds (e.g. the LP relaxation, or Dantzig's fractional bound for knapsack) | Exponential worst case; often far better in practice | Produces an **optimality gap** at any moment (incumbent vs. bound), which is valuable for benchmarking. |
| **Integer programming** | Ralph Gomory (cutting planes) [Gomory1958]; Dantzig–Fulkerson–Johnson [DFJ1954] | 1954–58 | 10.1090/S0002-9904-1958-10224-4 | **Exact** via branch-and-cut; reports proven bounds | NP-hard in general **[ESTABLISHED, Karp1972]** | Open-source solvers usable from Python: HiGHS (via SciPy `milp`), CBC (python-mip, PuLP), SCIP, OR-Tools. |
| **Constraint programming** | Montanari (constraint networks) [Montanari1974]; Mackworth (arc consistency) [Mackworth1977]; handbook [Rossi2006] | 1974 / 1977 | 10.1016/0020-0255(74)90008-5; 10.1016/0004-3702(77)90007-8 | **Exact** when the search runs to completion | Exponential worst case | Excellent for scheduling and feasibility-heavy problems. OR-Tools CP-SAT is the leading open-source option **[ASSUMPTION — reputation, not benchmarked here]**. |

**[FINDING]** Brute force, DP, branch and bound, integer programming and constraint programming can all **prove optimality**. Metaheuristics and greedy methods **cannot**: they only produce feasible solutions with an objective value. The framework's result type must make this distinction explicit (see `Benchmarking_Strategy.md` §2).

---

## Part 4 — Cross-cutting analysis

### 4.1 Classification by native search space **[ESTABLISHED / ANALYSIS]**

| Algorithm | Continuous | Binary | Integer | Permutation | Constructive (graph) | Needs problem-specific operators? |
|---|---|---|---|---|---|---|
| ACO | via variant (ACO_R) | ✓ | ✓ | ✓ | **native** | Yes: heuristic η, construction graph |
| ABC | **native** | via mapping | via mapping | via variant | — | No (continuous) |
| BCO | — | ✓ | ✓ | ✓ | **native** | Yes: construction or improvement step |
| GA | ✓ | **native** | ✓ | ✓ (special operators) | — | Operators per representation |
| PSO | **native** | via transfer function | via rounding | via variant | — | No (continuous) |
| AIS / CLONALG | ✓ | ✓ | ✓ | ✓ | — | Mutation per representation |
| FA, CS, GWO, BA | **native** | via transfer function | via rounding | weak | — | No (continuous) |
| SA | ✓ | ✓ | ✓ | ✓ | — | Neighbourhood operator |
| Tabu Search | ✓ (variant) | ✓ | ✓ | **native** | — | Moves and tabu attributes |
| Harmony Search | **native** | ✓ | ✓ | weak | — | No |
| VNS, ILS | ✓ | ✓ | ✓ | **native** | — | Neighbourhoods and local search |
| DP / B&B / IP / CP | (IP: mixed) | ✓ | ✓ | ✓ (models) | — | **White-box**: need the model, not just a function |

### 4.2 Key findings

1. **[FINDING] Six of the ten requested nature-inspired algorithms are natively continuous** (ABC, PSO, FA, CS, GWO, BA). Running them on the 0/1 knapsack requires a **binarisation scheme** (e.g. a sigmoid transfer function with stochastic or threshold rounding) and a **feasibility scheme** (repair, penalty or decoder). These choices can matter as much as the algorithm itself, so a fair benchmark must hold them constant across algorithms and report them.
2. **[FINDING] Novelty and metaphor critique.** The peer-reviewed literature ([Sorensen2015], [CamachoVillalon2019], [CamachoVillalon2023], [Niu2019]) argues that several of the requested algorithms (FA, BA, GWO; HS per Weyland, ✖) are reformulations of existing mechanisms. This is **an opportunity, not a reason to exclude them**: a framework that shows their components side by side, and benchmarks them on de-biased problems, adds real scientific value.
3. **[FINDING] White-box vs. black-box.** Exact methods need the problem's **structure** (weights, capacity, constraint matrix), not just an `evaluate(x)` function. Constructive metaheuristics (ACO, BCO) need partial-solution semantics. Population methods on vectors need only `evaluate(x)`. A single interface that forces all three through one shape will either leak or over-abstract (see `Preliminary_Architecture_Considerations.md`).
4. **[FINDING] No Free Lunch.** Averaged over *all* problems, no algorithm outperforms another [WolpertMacready1997]. Benchmark conclusions are therefore always **conditional on the problem class**. GarbageTruck's reporting should say so.

### 4.3 Reproducibility considerations common to all stochastic methods **[ESTABLISHED / RECOMMENDATION]**

- Use an explicit, injected random generator (e.g. NumPy `Generator` with `SeedSequence`, or stdlib `random.Random` instances). **Never** use global RNG state.
- For parallel evaluation, derive **independent child streams** from one root seed (`SeedSequence.spawn`), so results do not depend on worker scheduling.
- Fix the update order (synchronous vs. asynchronous) and tie-breaking rules, and record them.
- Record library versions. NumPy's RNG policy (NEP 19) does not guarantee identical random streams from `Generator` distribution methods across NumPy versions (◐ not re-fetched in this pass).
- Floating-point reductions in parallel or on a GPU may not be bit-reproducible. Specify the reproducibility guarantee as "same seed, same platform, same versions, single worker", and treat anything stronger as best effort.
