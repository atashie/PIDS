Amend before building — the one-setting experiment is viable, but the identity gates, prediction scoring, and inherited execution contract need amendments to produce an unambiguous result.

1. **[P1] A0a’s inherited projection would reject the intended G4 configuration.**

   **Evidence:** The [registration:62](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-12-12-W4b-3e-capture-budget-prereg.md:62) inherits W4b-3b’s identity against G2. However, [w4b3b.py:462](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3b.py:462) restores `on_limit="flag"` and removes `max_refine`, but leaves `max_iter` unchanged. Both the JSON-header comparison and stream comparison inspect that setting ([w4b3.py:578](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3.py:578)). Thus an otherwise identical G4 run fails on `32 != 8`.

   The no-activity premise is independently checkable. Archived G2 and W4b-3b A0a each contain **80 attempts and 309 evaluations**, with attempt lengths **3–5 evaluations**; A0b contains **79 attempts and 305 evaluations**, also 3–5. None reaches eight.

   **Amendment:** Require the actual G4 call and both archived feedback headers to contain `max_iter=32`, then explicitly normalize that field to G2’s eight for comparison. Retain every existing validated exemption: M50/M51 policy, lineage, checkpoint metadata, zero M40 refinement columns, M44 differences, and legacy M49 exports. Independently audit the newer exports and realized controls. Define budget activity as an **unconverged eighth evaluation that continues**, not merely reaching evaluation eight. Unexpected activity must fail the no-activity gate rather than justify further exemptions.

2. **[P1] N32/N0 do not yet define the promised replay identity.**

   **Evidence:** [Registration:53](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-12-12-W4b-3e-capture-budget-prereg.md:53) defines G4-flag by changing `on_limit`, but the actual BM/B0 replay factory also **removes `max_refine`** ([w4b3c.py:463](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3c.py:463)). Keeping it produces a configuration/header difference.

   Moreover, the inherited [quarter gate:693](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3d.py:693) compares against W4b-3b’s original flagged quarter, with its lineage and restore-offset projection. It is not a full replay-to-BM comparator. Its series schema includes selected series and M40 booked/proposal arrays, but excludes M43 and M40 other-work arrays ([w4b3d.py:610](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3d.py:610)).

   The selected archives verify: B0 has **8 evaluations/16 native launches**; BM has **9/18**, both covering approximately **0.300741–0.301483 d**. Their seals match all 1,436 listed files, with no inventory differences.

   **Amendment:** Freeze separate, explicit contracts:
   - G4-flag/G3-flag remove `max_refine`, retain M51, omit `capture_relax`, and use the exact validated projected start and quarter schedule.
   - N32 compares the complete new replay against archived BM; N0 compares against archived B0. The original quarter gate may additionally validate N0’s ancestry.
   - Enumerate required records, stream events, arrays—including M40/M43—both checkpoints, booked/rejected host evidence, native inventories, inputs, outputs, and step tables.
   - Enumerate only necessary provenance/time/path exemptions; reject missing evidence and unexpected fields or files.

   Both gates must pass before stage A. They are reasonable native regression anchors, not evidence that the full G4 refinement policy succeeds.

3. **[P1] Prediction scoring can confuse resource censoring or unreadable evidence with numerical failure.**

   **Evidence:** [Registration:81–87](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-12-12-W4b-3e-capture-budget-prereg.md:81) omits complete unscored rules for P3/P4 and leaves “read” undefined. Its parents differ: W4b-3 treats deadline termination as a negative S1 reading; W4b-3b §11-7 separately categorizes censoring.

   The reused implementation does not preserve that distinction for predictions. A deadline fallback becomes a screen with missing endpoint/books through [w4b3b.py:1093](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3b.py:1093), and SA reduces every nonpassing screen to `"fail"` at [line 1181](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3b.py:1181). Under the proposed P4, this could score an A1 timeout as confirmation of the head-limited-failure forecast.

   **Amendment:** Register one ordered table separating execution outcome, evidence validity, screen eligibility, and prediction score. Validate evidence first. For P1–P3: any valid demonstrated counterexample → miss; all required successes → hit; otherwise → unscored. For P4: valid numerical failure → hit; complete pass → miss; otherwise → unscored. A deadline may block proceeding without establishing the numerical prediction. Recover an earlier valid flagged commit before applying censoring; missing evidence or a binding failure is never itself a counterexample. Specify how evidenced model aborts and disk stops are classified.

4. **[P1] P5 has an undefined comparison window and counting unit.**

   **Evidence:** [Registration:85](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-12-12-W4b-3e-capture-budget-prereg.md:85) compares “refined intervals” against 24 and 13, while only requiring A3 to reach rounded time 0.3148 d.

   The archive shows:
   - A2: **24 refinement events, 20 distinct refined roots**, through **0.9 d**.
   - A3: **13 refinement events, 9 distinct refined roots**, through **0.31479299999999993 d**.

   Thus 24/13 count splits at all depths, not distinct parent intervals. A full G4 A3 count also covers much more time than its G3 comparator. The rounded threshold is seven base-time units beyond the actual archived endpoint. No completion requirement is stated for A2.

   **Amendment:** Freeze the statistic and horizons before building. A defensible comparison is all-depth refinement-event counts over A2’s full 0.9 d and A3’s common prefix ending at **0.314793 d**, with an explicit rule for attempts spanning that boundary. Report G4’s later A3 refinements separately. Require complete coverage before awarding “fewer”; reaching either comparator count already establishes a miss, even if another arm is censored. Otherwise incomplete evidence is unscored. Do not change the simulated schedule merely to create the comparison boundary.

5. **[P2] The single-change claim is sound, but “unchanged bit for bit” needs a precise scope and boundary tests.**

   **Evidence:** In [coupler.py:2396](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:2396), `max_iter` controls the loop and terminal break. Convergence is checked **before** the limit, so convergence on evaluation eight is unchanged, given the same incoming state and interval.

   An unconverged eighth evaluation does change behavior: G4 computes the outgoing Aitken weight, updates heads and M47 delivery, restores the host, and evaluates again. Independently comparing archived B0/BM 102 confirms exact records through evaluation seven; evaluation eight differs in `omega_out` and `retained`.

   M49’s rule is unchanged, but its evaluated inputs and eventual retained outputs can change. M50 fires later; refinement restores and native naming consequently change. M43 books the final retained solve; M40 records additional work. Checkpoints and subsequent schedules can then differ. The scheduler has no direct evaluation-count argument ([coupler.py:989](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:989)); wall/deadline/disk limits can nevertheless intervene differently.

   **Amendment:** State equality for **scientific outputs from identical starts**, excluding validated configuration/provenance/timing differences—not raw artifact identity or later attempts after histories diverge. Extend T to cover convergence at 8, 9, and exactly 32; nonconvergence at 32; capture-only and head-only triggers; depth/floor limits; and the full drywell/host rollback transaction. Convergence at 32 must commit without refinement.

   Count costs and continuations from committed, discarded, and partial attempt streams plus the durable native-work log. `feedback_iters_total` alone omits discarded-parent evaluations ([coupler.py:2487](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:2487)). Record head residual and capture mismatch separately at evaluation eight and termination, with the attempt’s disposition.

6. **[P2] §0 omits directly relevant prior 32-evaluation evidence.**

   **Evidence:** W4b-3-diag already tested this budget on earlier flags ([record:18](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-3-diag_flags__2026-12-02.md:18)). Independent archive readings reproduce:
   - A1 chunk 15: convergence at evaluation **9**.
   - A2 chunk 44: convergence at **10**.
   - A3 chunk 32, starting **0.111104 d**: still flagged after **32**, terminal head residual **11.1285678205**, despite converged capture.

   These results bear directly on P3–P5. In particular, head limitation and failure to scale with interval length do not establish failure to converge with more iterations. W4b-3c also reports that A1’s last flagged quarter has a capture-dominated combined residual, although its heads remain unconverged ([record:96](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-3c_late_flags__2026-12-10.md:96)).

   **Amendment:** Add these known results to §0, along with the exact refinement-count baselines and the FO attempt census. Describe P1 and A4’s component of P3 as regression expectations; retain P2/P4/P5 as forecasts with limited support. The three late-quarter BM successes justify testing 32, not predicting global success or fewer refinements as a consequence of the algorithm. I found no evidence of an undisclosed G4 run; choosing 32 from BM is disclosed, outcome-informed design rather than an independent discovery.

7. **[P2] The allowances can exhaust before the primary arm, and fourfold evaluations are not a run-cost bound.**

   **Evidence:** [Registration:100–105](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-12-12-W4b-3e-capture-budget-prereg.md:100) places A3 after A0a, A0b, A4, and A2. Scaling the inherited stage-A caps gives **5, 5, 12, 24, 24, and 8 hours**, totaling **78 hours**, inside a **24-hour** allowance. A3 can therefore receive little or no time.

   Fourfold evaluation capacity applies per attempted interval. Refinement topology, interval lengths, host retries, and the additional A3 horizon can all change. The reused deadline covers the coupled run **and its control**, and charges launch wall time ([w4b3b.py:698](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3b.py:698)). Its actual stage-B allowance is 12 hours, despite earlier prose saying 20, so explicit precedence matters.

   **Amendment:** Publish the numeric caps and charging rules. Reserve time for A3 or move it immediately after A0. State N32/N0’s individual and cumulative limits; distinguish B/B2, meter time, and stage allowances. Retain process-group deadlines, charge failed/killed launches, and explicitly preserve the 50-GB launch/20-GB chunk-end disk rule.

   Keep `stop_flagged=3` as three consecutive **booked** flags; S2 fails on the first. A stopped run answers “G4 did not complete,” while resource censoring leaves completion unresolved. Describe 8–16 hours as an estimate, not a bound.

8. **[P2] Stage reuse needs an executable stage contract, especially for meters, controls, and S.**

   **Evidence:** The abbreviated order omits the actual meter stages, although inherited SA refuses missing meter/link records ([w4b3b.py:1164](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3b.py:1164)).

   Matched controls use **neither G3 nor G4 feedback**. They are featureless host runs on the coupled run’s realized schedule, with its host tolerance, step fraction, restart split, and abort-rung setting ([w4b_ladder.py:1405](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b_ladder.py:1405)). Reusing G3 control outputs would therefore be wrong when G4 changes the schedule.

   The inherited final scorer also appends W4b-3b’s **P6b**, which is not registered here ([w4b3b.py:1251](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3b.py:1251)).

   **Amendment:** Enumerate the stages and outputs: M2 plus piece-link readings for A0a/A0b/A4, with their inherited 30-minute deadlines outside the allowance; fresh matched controls on each G4 schedule; unchanged A0b population and exact thresholds; unchanged S1–S5; and a new scorer containing only this package’s P1–P5.

   Stage B remains V8 blocked L1 and open/blocked L2, reusing A1 as open L1, with unchanged criteria and precedence: not readable → chunk-sensitive → numerically unresolved → pass/fail. Report the realized G4 schedules/refinements at both levels.

   A3’s primary result must stand separately from SA: **A3 cannot unlock V8; A1 controls that screen. V4 remains reference-blocked even if A3 passes.** Label conditional V8 stage B as a secondary transfer question and justify its additional cost, or cut it from this A3-focused package.

9. **[P2] Carry-forward safeguards must cover the new production paths and all consumed artifacts.**

   **Evidence:** The [registration:92](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-12-12-W4b-3e-capture-budget-prereg.md:92) names the right safeguards, but the reused driver does not automatically acquire them. Its child launcher invokes its own `__file__`, its child constructs G3 directly, and its binding verifies the old manifest ([w4b3b.py:727](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3b.py:727), [line 972](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3b.py:972), [line 633](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3b.py:633)). Merely importing stages and adding `g4_kw` is insufficient.

   W4b-3d’s [seal helper:826](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3d.py:826) seals one replay directory and record. Stage A additionally consumes sibling control directories, meter arrays/records, and link outputs. W4b-3b’s B2 only records selected stage-A digests; its stage-B order check does not itself verify those digests.

   **Amendment:** Specify and test the complete production binding:
   - Freeze the new driver, reused drivers/readers/scorers, test helpers and fixtures, final registration, effective calls, caps, executable, and linked libraries.
   - Bind the named archive attempts and complete required comparator dependencies—not merely the ten A-R summary records—and detect added as well as changed/missing files.
   - Seal coupled/control inventories, meters and links, gate outputs, SA/B2/E/S, and fallback/partial records; verify them at every consuming stage.
   - Exercise the actual new-driver launch route and exceptional paths with mocked execution, without bypassing order/binding checks.
   - Carry forward the **full** §14-1 pre-suite executable-and-libraries guard and archive-local pytest temporary-directory cleanup. Preserve records when recovery finds an earlier decisive flag.

   This is particularly necessary because the landed review already found safeguards implemented as helpers without complete production wiring.

**Verification performed:** Read-only inspection of the registration, parent amendments and records, coupler/host, drivers, and relevant test definitions. Independently counted archived attempts/refinements, recomputed all nine W4b-3d replay terminal capture mismatches, checked B0/BM’s eight-evaluation prefix, inspected the older B1 results, verified the selected B0/BM seals, and matched all ten reused A-R record digests. No files edited; no tests or models run.