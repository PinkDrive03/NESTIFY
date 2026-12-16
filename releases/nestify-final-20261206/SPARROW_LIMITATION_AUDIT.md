# Sparrow limitation audit — 2026-12-06

This is a pre-contest research prototype. Baselines are preserved separately; an experimental implementation is not an accepted improvement. Source snapshots and access evidence are under `research/upgrades/sources/`.

## Versions and access

| Source | Revision / access |
|---|---|
| Sparrow | `6186a79ecc33ba74a4b559b74eb68910c830e073`, 0.3.0; pristine `vendor/sparrow-original`; separate augmented checkout |
| jagua-rs | `c698d366f470ff22c0f90dc1ff6382ec901d5c2c`, 2.0.0 |
| PackingSolver | `89be6988c37f97c2e0c7b2dbb79266fd9149d0ff`; Python wheel 0.1.1411 is a separate pinned implementation artifact |
| IU dataset | `74dc598ba24ae50e4b483cc6d452a932927db66c`, 1,000 JSON inputs |
| Sparrow paper | [requested v1](https://arxiv.org/html/2509.13329v1), saved HTML and extracted text |
| Official documents | Previously downloaded/read Word documents (DOCX and legacy DOC) and folder inventory retained in `research/sources/` and `research/official-folder-index.json`; schema is taken from actual dataset and rules, not inferred from a mock |
| Kaggle rank 9/4/19 links | Live HTTP/browser pages returned only JavaScript shells. Subsequently obtained and read the indexed primary-page text through web search, including method sections and ranking/date attribution. No code copied. See access supplement below. |
| Elkeran 2013 | Publisher abstract, highlights and introduction plus Crossref metadata accessible; full publisher article unavailable. No claim to having read inaccessible full text. |

GitHub issue/PR indexes, selected discussions, release notes and API responses are saved locally. An issue being closed does not establish that its proposal is present in the pinned source. Checks below refer to inspected implementation as well as issue descriptions.

## Paper sections and current implementation

Sections 4–6 describe collision detection, overlap proxies, sample evaluation and continuous coordinate descent. Sections 7–10 build separation, guided local search, exploration and compression around them. Section 11.3 is the time-sensitivity analysis (20 independent runs per point, normalized to a 20-minute baseline). Section 12 introduces real-world benchmarks and identifies the missing mechanism for repeating useful structures in homogeneous inputs. Paper results are not IU results.

| Observed limitation | Cause and current status | Non-destructive response | Cost / risk / experiment |
|---|---|---|---|
| Strip width objective differs from complete sets in a fixed rectangle | Mathematical formulation; current native core remains a strip optimizer | Exact target demand `n*q`, incremental n+1 wrapper, retain native full exploration/compression on warm starts | Repeated construction or compression overhead; B1/B2/D0 paired budgets |
| Existing SA M4 does not run the full native exploration/compression pipeline | Our previous adapter, not a Sparrow limitation: short Separator slices, 8 no-improvement iterations, one strike | Freeze B2 unchanged. New carrier retains native default GLS/sample/descent settings and calls native optimize with exact target instance | Longer native iterations may reduce opportunities under 5 s; never assume stronger parameters improve IU score |
| Warm starts alleged absent | Already supported upstream (`initial_solution`, PR 125) | Use existing API; do not reimplement or claim as novel | Ensure snapshot demand matches target; test item quantities |
| GLS weight overflow | Already capped (`GLS_WEIGHT_MAX`, related issue 188 / PR 190) | Keep upstream cap | Do not market a duplicate fix |
| Collision indexing described as a quadtree in older work | jagua 2.0 uses hazard-first arrays, sorted x intervals, chunks/shared geometry | Keep jagua default; profile before adding caches | Upstream speedup claims are not measurements on this workstation |
| Repeated geometry in final validator | Local Python f64 reconstruction repeated for identical types | Candidate E2: bounded/prepared original-geometry cache, no approximate collision truth | Measure end-to-end cost and differential malformed inputs, not only cache microbenchmarks |
| Motifs can overrepresent easy types | Fixed multi-type demand is absent from single-shape descriptions supplied by user | Soft relative-pose library with demand vectors, remaining-demand and bottleneck scores | Pair discovery bounded 128 motifs, no rigid compound pieces; E1 vs E5 |
| Rigid clustering can trap search | Algorithmic loss of degrees of freedom | Only propose individual placements; expire motifs under stagnation (E6) | Native random sampling and continuous descent always remain |
| Sample concentration and narrow contact opportunities | Stochastic candidates / objective landscape; open anchor proposal issue 192 is not treated as implemented | Add bounded randomized Halton candidates and boundary/contact proposals | Native candidates are unchanged; extra evaluations may still reduce iterations; E3/E7 |
| Circle support | Native circle primitive does not imply the SP instance importer supports analytic circle items | Circumscribed polygon only for search; export analytic original circle and validate analytic distances | Exact border fits can be missed by the surrogate; independent original-coordinate shelf fallback |
| Item gap vs boundary gap | Adapter error risk: jagua offsets items and container; current B2 imposes extra inset | Common B1/D0 adapter compensates container dimensions and exported translation; final f64 gate verifies actual geometry | This correction is common to controls, not credited as E7 alone |
| Precision and simplified geometry | Native f32 (`f32` transformations, shape modification) cannot certify checker tolerance 1e-6 mm | Reconstruct from f64 originals preserving vertex order, serialize decimal JSON, independently validate before acknowledgement/archive | f64 floating point is not exact arithmetic; quantify rejects and check official checker separately |
| Long uninterruptible native iteration / construction | Deadlines checked at algorithm boundaries; baseline may overrun internally | External process-tree watchdog; extension adds inner-loop check without reducing search | Every run includes startup, preprocessing, validation and export; report watchdog activation separately |
| Cached partial loss is not a stable function of pose alone | Upper-bound early termination, GLS weights and changing layout | Do not cache incomplete losses by pose; no giant shape-pair-angle SAT LUT | AABB rejection and early cutoff already upstream; E2 must justify any added cache |
| Search failure misread as infeasibility | Time-bounded heuristic | Report best feasible n and area-bound gap only | Never infer infeasibility of n+1 from a failed attempt |
| Conservative search clearance can miss an exact 1 mm fit | Adapter safety margin 1.02 mm plus circle approximation; unchanged native f32 core cannot certify all exact-contact configurations | Test exact-clearance independently; keep original-f64 validation and report the missed opportunity | Current E7 is a contact-candidate prototype, not a complete precision recovery algorithm. A stronger recovery must avoid passing a surrogate-infeasible layout into native optimize as if it were native-feasible |

## Protection and acceptance

`research/upgrades/baselines/B2/frozen-manifest.json` preserves pre-upgrade source/binary hashes. The pristine original source is not patched. Augmentation is in a separate fork and crate; optional candidate hooks run after native sampling, before the existing continuous refinement. Search states can overlap; a separate monotone feasible archive is updated only after independent validation of serialized coordinates. Empty placements remain the fallback.

Experimental results and rejection decisions belong in `MODULE_ACCEPTANCE_REPORT.md` and `REGRESSION_REPORT.md`. The UI and legacy CLI remain on their working engine until measured acceptance. Neither a module name nor a microbenchmark establishes an improvement.

## Access supplement: Kaggle primary text recovered through search

Rank 9 (redblackbst, 2026-01-31) describes convex decomposition before SAT, a relative-angle projection table specialized to one shape, scrambled Sobol seeding with a spacing filter, and anchor-local motif sampling. Its discretized, homogeneous setting differs from IU. We retain jagua, use continuous proposals, and do not copy the displayed code.

Rank 4 (montplusa / bowwowforeach, 2026-02-02) combines structured/manual seeds, cross-layout region replacement, overlap screening and local annealing. The author explicitly cannot attribute each final configuration to a single method. Our E4 is a narrower automatic local-region annealing prototype, not a reproduction of the complete manual pipeline.

Rank 19 (Vineet K Reddy, 2026-01-31) expands center coordinates, inserts another tree into an overlapping start, uses Sparrow exploration, and then applies external compression. Generalizing to complete IU sets requires all type quantities; scaling shapes remains forbidden. We do not use submitted layouts or those external compressors.
