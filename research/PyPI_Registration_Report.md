# PyPI Registration Report — GarbageTruck

> **Status:** Preliminary research · **Date:** 2026-12-03 · **Nothing has been published or registered.**

## Evidence labels used in this document

| Label | Meaning |
|---|---|
| **[VERIFIED]** | Checked directly against the primary source during this research pass (PyPI JSON API, PyPI Simple index, Warehouse source code, PEP text, GitHub API). |
| **[FINDING]** | Conclusion drawn from verified evidence. |
| **[RECOMMENDATION]** | Proposed course of action — requires approval. |
| **[ASSUMPTION]** | Believed true but not verified in this pass. |

---

## 0. Decision (2026-12-03)

**Chosen name: TrashTruck / `trashtruck`.** Re-verified the same day: PyPI 404 for `trashtruck`, `trash-truck` and `trash_truck`; no ultranormalization collision; no stdlib clash; GitHub `sgtidwellgit/TrashTruck` is available. **[VERIFIED]** Nothing has been registered or uploaded. The name stays at risk until the first functional release is approved and uploaded.

## 1. Headline result

**The PyPI distribution name `garbagetruck` is NOT available.** **[VERIFIED]**

| Item | Result |
|---|---|
| `https://pypi.org/pypi/garbagetruck/json` | HTTP 200 — project exists |
| Owner / author | Brad Robel-Forrest (third party) |
| Summary | "A small tool to periodically move old files into the local file system trash." |
| Releases | One: `0.1.0`, uploaded **2016-09-04** (wheel + sdist), not yanked |
| License | MIT |
| Homepage | `https://github.com/bradrf/garbagetruck` |
| GitHub repo state | Not archived; created 2016-09-03; last push **2023-02-08** |
| PyPI project status meta-tag | `active` |
| Classifiers | Pre-Alpha; Python 2.6/2.7/3.3–3.5 |

### Import-name collision **[VERIFIED]**

The existing wheel (`garbagetruck-0.1.0-py2.py3-none-any.whl`) was downloaded into an isolated scratch directory and inspected **without being installed or executed**:

- `top_level.txt` → `garbagetruck` — it installs a top-level **`garbagetruck` import package**.
- `entry_points.txt` → `[console_scripts] garbagetruck = garbagetruck.cli:main` — it also installs a **`garbagetruck` command**.

**[FINDING]** Even under a different distribution name, using `import garbagetruck` would clash with this package if a user ever had both installed (one would overwrite the other's files in `site-packages`). The probability is low (the existing package is a tiny 2016 utility) but non-zero, and the clash would be silent.

### GitHub **[VERIFIED]**

| Item | Result |
|---|---|
| `github.com/sgtidwellgit/GarbageTruck` | HTTP 404 — **available** under the fleet's account |
| Other repos named "garbagetruck" | ~55 across GitHub (Rust, Go, JS, Java, etc.), including `bradrf/garbagetruck` (the PyPI owner) |

GitHub repository names are scoped per account, so the other repositories do not block `sgtidwellgit/GarbageTruck`.

---

## 2. PyPI name normalization rules

### 2.1 PEP 503 normalization (exact-conflict rule) **[VERIFIED — Warehouse source]**

PyPI lower-cases a name and collapses runs of `-`, `_`, `.` to a single `-`. `GarbageTruck`, `garbagetruck`, `GARBAGETRUCK` are all the **same project**. Warehouse's `check_project_name()` (in `warehouse/packaging/services.py`) rejects a new name whose normalized form equals an existing project's (`ProjectNameUnavailableExistingError`).

### 2.2 "Ultranormalization" (similar-name rule) **[VERIFIED — Warehouse source]**

The same function then rejects names that are *too similar* (`ProjectNameUnavailableSimilarError`). The SQL function (migration `d18d443f89f0_ultranormalize_name_function.py`) does, in order:

1. Remove every `.`, `_`, `-`.
2. Replace `l`, `L`, `i`, `I` with `1`.
3. Replace `o`, `O` with `0`.
4. Lower-case.

`garbagetruck` ultranormalizes to `garbagetruck` (no l/i/o characters), so **all of these are blocked**:
`garbage-truck`, `garbage_truck`, `garbage.truck`, `Garbage-Truck`. **[VERIFIED — see §3]**

### 2.3 Other checks in the same function **[VERIFIED]**

- Must match the PEP 508 project-name regex.
- Must not collide with a Python standard-library module name.
- Must not be on PyPI's (non-public) prohibited-names list.

**[FINDING]** Because the prohibited-names list is not public, any name reported "free" below means *free of public collisions*; final confirmation only happens at first upload (or by registering a Trusted Publisher "pending publisher", which reserves nothing but validates the name).

---

## 3. Candidate names checked

Method: downloaded PyPI's full Simple index (956,567 projects as of 2026-12-03) and re-implemented the Warehouse ultranormalization locally; each candidate was compared against every existing project. **[VERIFIED]**

| Candidate | Result |
|---|---|
| `garbagetruck` | ❌ BLOCKED — exists |
| `garbage-truck` | ❌ BLOCKED — similar to `garbagetruck` |
| `dumptruck` / `dump-truck` | ❌ BLOCKED — `dumptruck` exists |
| `garbagetruck-opt` | ✅ free |
| `garbagetruck-optimize` | ✅ free |
| `garbagetruck-optimization` | ✅ free |
| `garbagetruck-py` / `pygarbagetruck` | ✅ free |
| `garbage-truck-opt` | ✅ free |
| `trashtruck` / `trash-truck` | ✅ free (these two are the *same* name to PyPI) |
| `trashtruck-opt` | ✅ free |
| `refusetruck`, `wastetruck`, `scraptruck`, `junktruck`, `compactortruck` | ✅ free |
| `gtruck`, `gt-optimize`, `garbagehauler` | ✅ free |

Availability can change at any moment; re-check immediately before the first upload.

---

## 4. Can the existing name be obtained? (PEP 541)

PEP 541 ("Package Index Name Retention", status **Final**) governs transfers. **[VERIFIED — PEP text]**

A project is **abandoned** only when **all** hold: owner unreachable (PyPI tries ≥3 times over six weeks, using profile e-mail, author e-mail and documented e-mails); no releases in the past 12 months; and no owner activity on the project's home page.

Transfer "for purposes of reusing the name" additionally requires **all** of:

- the candidate demonstrates their own failed attempts to contact the owner;
- the replacement project **already exists and meets notability requirements**;
- the candidate shows why a fork under a different name is not an acceptable workaround;
- download statistics indicate the existing package is not being used; and
- PyPI maintainers have no further reservations.

And: **"Under no circumstances will a name be reassigned against the wishes of a reachable owner."**

### Assessment

| Criterion | Status |
|---|---|
| No release in 12 months | Met (last release 2016) **[VERIFIED]** |
| Owner unreachable | Unknown — an author e-mail is published in the package metadata, so the owner may well be reachable **[ASSUMPTION]** |
| No owner activity on home page | **Questionable** — the GitHub repo had a push in Feb 2023 **[VERIFIED]** |
| Replacement project exists and is notable | **Not met** — GarbageTruck does not exist yet |
| Download statistics show non-use | Not checked (would need PyPI BigQuery / pypistats) |

**[FINDING]** A PEP 541 transfer is **not realistic now**. The only fast route to the exact name is a *voluntary* transfer: politely asking the current owner whether they would hand over the name. PEP 541 explicitly encourages users to "get in touch with each other". That is your decision; nothing has been sent.

---

## 5. PyPI policy on squatting and placeholders

**[VERIFIED — PEP 541 §Invalid projects]** A project is **invalid and will be removed** if, among other things, it "is name squatting (package has no functionality or is empty)". The PyPI Acceptable Use Policy also prohibits abusing the index "for purposes it was not intended" and treats PyPI as "a platform used primarily for installation and run-time use of code".

**[FINDING]** This matches your instruction: an empty v0.0.1 "reservation" is exactly what the policy forbids. Note the fleet history: earlier members (e.g. SushiTruck, RamenTruck) were first published as v0.1.0 *stubs*. That is a fleet precedent, **not** a model to repeat for GarbageTruck.

---

## 6. Minimum genuinely functional initial release

**[RECOMMENDATION — not approved, not implemented]** The smallest release that is unambiguously *functional* (not a placeholder), is useful on its own, and exercises the core research question ("define once, solve with different strategies, compare fairly"):

| Component | Content | Why it is the minimum |
|---|---|---|
| Problem | 0/1 Knapsack definition (values, weights, capacity) with validation | The chosen first benchmark |
| Exact baseline | Dynamic-programming solver returning a **proven optimum** | Provides ground truth; deterministic |
| Exact baseline 2 | Brute force, guarded to small *n* | Test oracle for DP and heuristics |
| Heuristic baseline | Greedy by value/weight ratio (with the "best single item" safeguard) | Classic cheap baseline |
| One metaheuristic | Simulated Annealing **or** a binary Genetic Algorithm | Shows the "different strategy, same problem" idea |
| Result object | best solution, objective, feasibility, **optimality status** (proven / heuristic), evaluation count, wall time, seed | Transparency requirement |
| Reproducibility | Every stochastic solver takes a seed; same seed → same result | Core philosophy |
| Tests | One test file per module; property tests vs. brute force on small instances | Fleet convention |
| Docs | README with a runnable example; CHANGELOG; LICENSE | Fleet convention |

Explicitly **excluded** from v0.1: other algorithms, benchmark runner, registry, plugins, parallelism, GPU, multi-objective.

Release-gate checklist (fleet rules):

1. Build sdist + wheel; unpack both; grep file names and contents case-insensitively for forbidden AI-tool references → zero hits.
2. `[tool.hatch.build.targets.sdist]` uses an **include allowlist**.
3. `twine check dist/*` passes.
4. Full CI matrix green; failures reproduced in Docker before any "fixed" claim.
5. Your explicit approval before `twine upload`.

---

## 7. Python version floor (related release decision)

**[ASSUMPTION — based on the CPython release schedule, PEPs 596/619, not re-checked in this pass]** Python 3.9 reached end of life in October 2025 and 3.10 in October 2026. ThaiTruck still declares `>=3.9`. Several libraries GarbageTruck might *optionally* interoperate with now require newer Pythons **[VERIFIED — PyPI metadata]**: SciPy 1.18 (`>=3.12`), pymoo 0.6.2 (`>=3.10`), python-mip 2.0 (`>=3.11`), CVXPY 1.9 (`>=3.11`).

**[RECOMMENDATION]** Start GarbageTruck at `requires-python >= 3.11` rather than copying ThaiTruck's 3.9 floor. Decision is yours (see Findings, Outstanding Decisions).

---

## 8. Decisions required from you

1. **Distribution name**, one of:
   - (a) `garbagetruck-opt` (or `-optimize`), keeping the brand; **or**
   - (b) a different truck name (`trashtruck` is free); **or**
   - (c) first ask the current owner of `garbagetruck` for a voluntary transfer (slow, uncertain).
2. **Import name** — `garbagetruck` (brand-consistent, small clash risk with the 2016 package) vs. one matching the distribution name (e.g. `garbagetruck_opt`).
3. **GitHub repo** — `sgtidwellgit/GarbageTruck` is available; create it now or after the name decision.
4. Approval of the v0.1 scope in §6 before any implementation.
