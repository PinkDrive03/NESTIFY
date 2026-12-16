# DAM-Sparrow experimental augmentation

The legacy SA engine and web default remain separate. The new carrier is a research implementation, not an automatic claim of higher quality. Acceptance decisions are reported separately.

## Preserved core

The pristine MIT Sparrow checkout is B0. B1 is an independent minimal IU adapter linked to that checkout. B2 preserves the previous SA source/binary byte-for-byte. The augmented fork changes only the optional candidate seam, sample telemetry and an inner-loop deadline check. Native focused/uniform candidates, two-stage continuous coordinate descent, overlap proxies, GLS weighting, solution-pool exploration and compression are retained. A Rust differential test checks all-off candidate/evaluation/RNG equivalence for a fixed placement search.

D0 is an additional control because the new carrier differs from old SA scheduling. Effects of E1–E7 must first be compared with D0; a difference from B2 alone cannot identify a module effect.

## Carrier and geometry

For target n+1, construct an instance with precisely `(n+1)*quantity` for every item type. Warm-start from the validated n-set layout, add all missing items with native placement search, allow collisions and invoke the native Separator with original sample/GLS settings and one worker. After failure, native `optimize` explores and compresses the exact n-set incumbent to produce another warm start. The native optimizer's full-demand strip lower bound therefore sees the correct target quantity, rather than the area-upper-bound quantity.

An original-f64 shelf construction supplies an early fallback, including exact border fits. It is not a replacement for the continuous core. Search uses conservative circle polygons and jagua offsets; JSON always reconstructs original ordered vertices / analytic circle centers. Tiny boundary rounding is corrected only by rigid f64 translations, and every resulting pair is independently rechecked. Item clearance and container contact are separate constraints.

## Optional modules

| Variant | Implementation | Deliberate limits |
|---|---|---|
| E1 | Learn at most 128 anchor-local pair motifs from the current input's incumbent; store item types, relative translation/rotation, density and a demand vector; instantiate as additional individual candidates | No persistent cross-dataset library, no rigid composite pieces, no guarantee all pairs are useful |
| E2 | Cache centered original polygons for at most 30 types; vectorize final polygon/circle distance evaluation using Shapely | Accelerates the independently validated candidate path, not jagua's native collision kernel; final original validator remains a separate gate |
| E3 | Seed-index-offset Halton bases 2/3/5 generate at most six extra continuous pose candidates, with spacing rejection among proposals | This is a bounded QMC candidate prototype, not the cited Sobol implementation or a proven Poisson-disc packing initializer |
| E4 | Select a high-loss spatial neighborhood (up to eight items); independent continuous pose perturbations with a Metropolis loss test, followed by native separation | Local region annealing only; no claim to reproduce cross-layout copy/paste, manual structures or the entire rank-4 pipeline |
| E5 | E1 with density/remaining-target-demand and failure-type weighting of motif proposals | Demand summaries refresh at target transitions; this is a heuristic soft score, not an integer motif allocation solver or proof of set completion |
| E6 | E1 with age expiry, failure-triggered motif clearing and a cooldown before rebuilding | Motifs never constrained motion; decomposition removes suggestions and leaves all items free |
| E7 | Add exact transformed-CD-bbox wall/contact proposals, then use native continuous descent | No full no-fit polygon construction; concave cavities may still be missed |
| E8-trial | Combined candidates, region operator, prepared validation and a zero-usefulness proposal kill switch | Trial portfolio only. It is not the accepted E8 release |
| B2-cache | Frozen B2 binary with the same prepared Python validation candidate path | Isolates E2 from carrier changes |

The demand vector has one component per input type; a pair contributes two total pieces, including two to the same component for a same-type pair. Counts do not create additional pieces: only the exact native target instance controls quantities. Motifs may place different sets together.

All optional poses are scored by jagua/native evaluators. Discrete-angle international instances receive no continuous-only proposals from this hook. A module panic disables the provider; the validated external archive survives engine failure. Native search states can be infeasible or worse; the published archive is monotone in complete-set count.

## Time and archive protocol

`dam_solver.py` counts wall time from initial invocation, including interpreter bootstrap. Its parent monitors the worker process tree and peak RSS. The worker reserves time for final validation/export, and Rust also receives a capped deadline. Candidate JSON is formatted with 12 decimal places, reparsed, independently validated and only then acknowledged to Rust.

Checkpoints use immutable numbered generations in a unique system temporary directory outside OneDrive. Each generation joins exact solution text, checksum and metrics. The parent selects the latest complete checksum-valid generation if the worker is stopped during a write. Two complete generations are retained. Filesystem failures and worker exit codes are exposed, never silently relabeled as successful optimization.

The final exported solution is independently validated again when the worker completes normally. A watchdog fallback uses a generation already validated after serialization. The original validator also rechecks benchmark outputs after runs. Floating-point validation is not exact arithmetic or official submission-checker certification.

## Instrumentation

Native telemetry counts `SampleEvaluator` evaluations and time spent in complete placement searches. Periodic snapshots survive a watchdog stop; partial snapshots are labeled. These are not counts of every jagua CDE query. Throughput for uninstrumented B0/B1/B2/B3 is unavailable, not fabricated. Peak RSS is sampled, so very short peaks can be missed. First-feasible time means first positive complete-set solution observed and validated by the common runner.

## Experimental CLI

```powershell
python dam_solver.py input.json output.json --variant D0 --time-limit 120 --seed 42
python dam_solver.py input.json output.json --variant E5 --time-limit 30 --seed 123
```

`solver.py` remains the stable offline CLI. No solve path fetches research data, recognizes dataset identities or loads prebuilt solutions.

## Additional boundary-certificate prototype C0

This separate optional preprocessor only returns when a construction reaches a proved upper bound. For a single input type it tries an original-geometry grid with the actual 1 mm piece gap and no artificial boundary gap. Polygon area bounds use exact rational arithmetic on the parsed original coordinates. An integral area ratio is tightened when positive clearance between multiple pieces makes zero waste impossible. For non-line circles, `pi > 3` supplies a conservative area bound; no floating-point pi is called exact.

If a circle diameter equals a fabric dimension, centers are forced onto a line. Integer interval packing then gives the exact piece-count bound; dividing by quantity gives complete sets. For example, 750 mm radius circles on 6000 × 1500 mm fabric allow three complete one-circle sets: four would require 6003 mm including the three gaps. This is a mathematical example, not a fabricated benchmark measurement.

All constructions still pass the independent f64 validator after decimal JSON serialization. Rational bounds do not make the floating-point geometric gate exact arithmetic. No certificate means continue native search; no angle discretization, manual layout, dataset identity or precomputed answer is imposed. C0 remains separate from the frozen research carriers. Its conditional accepted path is integrated through `sa_sparrow/production.py` for the default CLI and Studio worker; an environment flag disables it. The paired integration study exercises the actual `python solver.py input output` entry point, separately from the standalone certificate prototype.

## Profile-driven pipeline experiments IO0 / IO1

The initial D0 carrier waits for each f64 validation acknowledgement. This is safe but can spend much of a short budget validating an obsolete chain of smaller layouts. IO0 allows the **native search incumbent** to proceed while the independent Python validator coalesces pending candidates. That native working state is not the certified best-feasible archive. Only the external serialized-original-geometry gate can update the monotone published archive. Intermediate working states may therefore be unvalidated; they are never exported as certified best merely because native search advanced.

IO1 additionally uses the existing native `SPSolution`/`SPProblem.restore` API across exact-demand target instances. It preserves native placement bits and shared geometry rather than reconstructing every warm start through f64-to-f32 transforms; it also preserves the compressed warm-start strip width when invoking native optimize. This is correct use of upstream warm-start facilities, not a claim that warm starts are newly invented. A unit test verifies unchanged native transformations and the remaining target quantities after restore. The 240-piece microbenchmark (`native-warm-profile.json`) is construction-only evidence; it is not an end-to-end speedup claim.

The D0-v3 source/binary was frozen before IO1. Separate executable `dam-sparrow-snapshot.exe` avoids altering ongoing original experiments. IO0 and IO1 remain optional and require their own paired development/validation/held-out results.


## Certificate scope and mathematical argument

C0 is deliberately conditional and uses classical bounds. It is not a newly invented nesting theorem. The 1,000 official inputs have 6–16 types; the single-type C0 gate does not apply to those inputs. Its improvement evidence concerns independent exact-fit geometry tests, not a higher IU dataset score.

For polygons, the shoelace sum is evaluated as a rational number on the parsed f64 input coordinates, without floating-point cancellation. If the sheet area is an integer multiple of set area and the proposed upper-bound solution would contain at least two positive-area pieces, their strictly positive separation prevents their union from covering the connected closed sheet. At least one complete set must therefore be removed from that integral area bound. This is a bound for the stated rigid, inside-container problem; the geometric validator separately applies the published numerical tolerance.

For a radius-r circle whose diameter equals one fabric dimension, all feasible centers lie on the same line. On the other dimension D, k circles require `k*(2r)+(k-1)*1 <= D`, hence `k <= floor((D+1)/(2r+1))`. Quantities convert this piece bound into a complete-set bound. The constructed grid is returned only if it attains the bound and its serialized original geometry validates. A smaller grid, a failed search, or an inconclusive area estimate is never labeled an optimality certificate.

The construction is limited to 10,000 pieces as a resource guard. Cancellation and outer watchdogs still apply. The certificate's integer/rational reasoning does not make GEOS/f64 arithmetic exact or confer official checker certification.
