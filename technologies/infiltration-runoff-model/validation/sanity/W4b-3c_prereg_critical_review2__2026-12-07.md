Amend again before building — several amended comparison rules could reject valid replays or pass vacuously, and the native gates before stage A leave exposure and failure handling insufficiently defined.

1. **[P1] The restore-offset repair still misses host-row counters and valid `attempt=0` records.**

   **Evidence:** [Prereg:227](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-12-07-W4b-3c-late-flags-prereg.md:227) correctly specifies per-chunk offsets, but describes archived `attempt` values as “1 or 2.” Later siblings legitimately have zero: A1 root 18’s committed attempts have ordinals **2, 0, 1, 0**; A3 root 102’s have **2, 0, 0**. Examples are [A1’s stream:219](/Users/arik/parflow-runs/w4b3b_a3/A1/iterates.jsonl:219) and [A3’s stream:1182](/Users/arik/parflow-runs/w4b3b_a3/A3/iterates.jsonl:1182).

   Separately, §11-9 adds host/piece-row comparisons, but §11-2 explicitly maps filenames and the iterate’s attempt ordinal without specifying the numerical `rejections` projection. Host rows store the restore counter itself ([parflow_host.py:1081](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:1081)). Omitting discarded attempts changes that counter by the registered offset. Leaving it unchanged falsely fails identity.

   **Amendment:** Validate each archived iterate ordinal against the reconstructed attempt sequence, including zero, then map it to the prescribed replay’s zero. Subtract the frozen chunk offset from host/piece-row `rejections`. Preserve iterate `host.rejected` unchanged. Preserve host-row `attempt` too: that field denotes the **native ladder rung**, not the coupling-attempt ordinal.

2. **[P1] “Terminal M47 component” does not reliably identify a capture trajectory.**

   **Evidence:** [Prereg:272](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-12-07-W4b-3c-late-flags-prereg.md:272) selects the signed capture gap using the terminal M47 component. However, `m47.limiting` is the combined head/capture limiter. The coupler removes the capture-only `cap_limiting` field and substitutes a head component whenever heads dominate ([coupler.py:2079](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:2079)). The archive contains the delivered/target arrays but no retained `cap_limiting` field.

   Thus this instruction can select an unrelated segment’s capture gap or fail on a head-component name. This conclusion follows from the schema; it does not require reading which components limit these lineages.

   **Amendment:** Independently select the terminal **capture-only** component by maximum absolute `delivered_m3 − target_m3`, using the bound segment ordering and a frozen tie rule. Hold that segment fixed across evaluations. Keep the combined M47 limiter separately. For heads, explicitly resolve the terminal component through the stream’s `names` vector before indexing `resid_raw_m`.

3. **[P1] Gate I’s `top_storage` comparison would be empty, and array alignment remains unspecified.**

   **Evidence:** [Prereg:297](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-12-07-W4b-3c-late-flags-prereg.md:297) requires comparison of `top_storage`. In both archived [A1/coupled.npz](/Users/arik/parflow-runs/w4b3b_a3/A1/coupled.npz) and [A3/coupled.npz](/Users/arik/parflow-runs/w4b3b_a3/A3/coupled.npz), that array has shape **`(0, 2)`**. Comparing it directly either passes vacuously or fails a nonempty-data requirement.

   Simply enabling `top_cells` is incompatible with the existing final-checkpoint call contract ([w4b_ladder.py:1204](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b_ladder.py:1204)). The parent already reconstructs this series from checkpoints ([w4b3.py:146](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3.py:146)).

   There is also an alignment distinction: fresh replays initialize several per-chunk series with dummy zeros, whereas their archived interval-start row describes the preceding chunk ([coupler.py:2251](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:2251)).

   **Amendment:** Require reconstructed top storage at every interval boundary, using identical construction/cell definitions and exactly `number_of_commits + 1` samples. Bind the intervening checkpoints, not only §11-1’s endpoints. Freeze a per-object alignment table: state boundaries include the start; per-chunk quantities exclude the initialization row; M40 and host/piece rows use their own explicit indexing.

4. **[P2] The native evidence contract omits early dumps and ambiguously includes discarded launches.**

   **Evidence:** [Prereg:243](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-12-07-W4b-3c-late-flags-prereg.md:243) distinguishes endpoint-producing launches from failures without endpoints. The host actually distinguishes `completed`, `failed`, `early_dump`, and `caught_abort` ([parflow_host.py:1033](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:1033)).

   A concrete compared-lineage example is A3’s `c0102p0a0`: `press.00001` exists, but the dump precedes the final step ([native log:35](/Users/arik/parflow-runs/w4b3b_a3/A3/c0102p0a0.out.log:35)). File existence therefore does not establish a usable endpoint. Moreover, the inherited `step_table` reader returns only times and step lengths, omitting dump markers ([pf_logs.py:20](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/pf_logs.py:20)).

   “Every archived launch of the compared interval” also needs an ownership restriction. A3 root 102’s discarded attempts 102 and 103 occupy the same interval, but B0 deliberately omits them.

   **Amendment:** Define B0’s inventory as **every launch belonging to every evaluation of its committed attempts**, selected through §11-8’s join. Keep discarded-attempt launches in the separate census. Freeze each launch’s completion status, dump timing, outcome, required files and expected absences. Compare early-dump files as early dumps, including their dump markers; do not classify them as endpoints or require them to disappear.

5. **[P2] B’s native B0 runs expose diagnostic information before stage A.**

   **Evidence:** [Prereg:331](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-12-07-W4b-3c-late-flags-prereg.md:331) runs B0 on two target lineages before stage A. Their streams necessarily contain the heads, capture residuals, component identities and trajectories that stage A will read. The inherited replay driver goes further: even for B0, it explicitly records M47 status and trajectories ([w4b3diag.py:1007](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3diag.py:1007)).

   These runs can expose evidence bearing on P1/P2 and subsequent interpretation. They need not calculate the discarded ancestors’ ratios to create that exposure. Fixed, automated comparisons do not themselves invalidate the predictions, but unrestricted inspection followed by amendments would compromise the claimed separation.

   **Amendment:** Before either native gate, freeze the structural populations, feature/scoring implementation, projection rules and exclusions. Either move B0 after the sealed stage-A record, or restrict pre-A gate reporting to structural diagnostics and identity pass/fail while sealing scientific outputs until stage A is committed. Record any earlier human exposure and any subsequent amendment explicitly.

   Also narrow the validation claim: these B0 runs test replay identity. They do not establish validation-error handling, interrupted-log durability or refined-checkpoint metadata correctness; those require the promised targeted tests.

6. **[P2] The new pre-A native gates lack an explicit package-level failure policy.**

   **Evidence:** [Prereg:320](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-12-07-W4b-3c-late-flags-prereg.md:320) assigns a lineage “unread” after I failure and “censored” after an I deadline. Section 11-12 then makes two I runs part of B, without stating whether either outcome blocks **all stage A**, merely excludes that lineage’s B-tile, or allows the other native gate to proceed.

   The inherited workflows differ: W4b-3b requires B’s global `all_pass` before subsequent work ([w4b3b.py:458](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3b.py:458)); the older diagnostic handles I as a replay-specific condition.

   **Amendment:** Register B’s pass predicate and an exhaustive outcome table. If these remain mandatory build gates, require tests, binding and **both I results** to pass; explicitly state the consequences of mismatch, model abort, deadline, missing record and infrastructure failure for the remaining gate and stage A. Expected archived coupling flags must not fail B0: identity, not B-tile convergence, determines its pass.

   Explicitly include these pre-A launches in the shared two-hour accounting and require their sealed results to verify when reused in stage B. Define any authorized retry as a preserved, separately recorded attempt.

7. **[P2] Projection validity checks do not yet cover the separate maximum-based calculation.**

   **Evidence:** [Prereg:250](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-12-07-W4b-3c-late-flags-prereg.md:250) assigns nonfinite **descriptive** values “not read.” The separate projection only requires `σ < 1` and `M(quarter) > 1`. Those conditions do not establish that all contributing maxima and denominators are finite. A synthetic infinite parent maximum can yield a finite contraction ratio and pass those conditions.

   Section 11-6 also requests separate head/capture ratios without defining zero-denominator behavior. These are guard omissions, not evidence of malformed archived residuals: the scalar inputs checked here were finite and their capture tolerances matched the registration.

   **Amendment:** Require all three attempts to pass G-A and every numerical projection input to be finite, with valid positive denominators, before calculating eligibility. Define undefined per-family ratios explicitly. Register synthetic tests at the descriptive thresholds and the depth-3/4 eligibility boundaries, including invalid inputs. Preserve §11-5’s separate selection rule: a descriptive label must not silently become an additional eligibility filter.

| Earlier finding | Status | What remains |
|---|---|---|
| 1. Checkpoint addressing | resolved | All six ranges match; empty start queues, cursor zero and `next_id=root` verified. |
| 2. Restore offsets/name map | partly | Offsets match; zero ordinals and host-row counters need finding 1. |
| 3. Historical `n_near` | resolved | Comparing the interval increment is consistent with restore behavior. |
| 4. Native output requirements | partly | Legitimate missing endpoints are accommodated; complete the contract in finding 4. |
| 5. Unique replay depth | resolved | Largest qualifying depth is deterministic; other paths remain reported. |
| 6. Scaling/projection safeguards | partly | Worse-transition and maximum-based rules repair the main defects; finding 7 remains. |
| 7. Different starts/mechanisms | resolved | Shared-start labels and separate families address the issue; later-start projections remain operational heuristics. |
| 8. Limiter/trajectory semantics | partly | Head indexing and mask interpretation are feasible; capture selection needs finding 2. |
| 9. Populations and G-A | resolved | Registered roots, terminal counts, control paths and coverage are structurally feasible. |
| 10. Host census join | resolved | Unique ownership and exact work-log/deck reconciliation verified across all three arms. |
| 11. Gate I objects | partly | Objects are enumerated; counter projection, nonempty top storage and alignment remain. |
| 12. B-tile execution | resolved | Splits, floor, controls and stopping are specified; all twelve candidate schedules are structurally feasible. |
| 13. Prediction scoring | resolved | P1–P5 have complete predicates and failure precedence; the changed P3/P4 statistic is explicitly frozen. |
| 14. Binding and conduct | partly | Binding is substantially improved; intervening-checkpoint coverage and findings 5–6 remain. |

Read-only verification covered commit `6679cce`, both reviews, governing parent registrations/records, the cited implementation, and attempt 3’s streams, arrays, checkpoint metadata and selected native evidence. I reconstructed structural populations and launch ownership, checked checkpoint coverage and pending remainders, and exercised only the extracted schedule-splitting function in memory. The earlier review’s SHA-256 matches the amendment’s prefix. No files were edited, no tests or simulations were run, and no registered features, residual summaries, projections, classifications or scores were computed. This was not a complete archive hash audit.

Verification performed