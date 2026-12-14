**Amend again before building.** Make the amendments in this order: reconcile the predictor and its tests; define the commit/rollback boundary and remaining mode refusals; finish the reader, D4 and D5 contracts; then add the missing contract tests and enforceable execution limits.

The original findings are **resolved in substance: 2, 7, 8, 9 and 11; partly resolved: 1, 3, 4, 5, 6, 10 and 12.** None was ignored, but several requirements remain open. The numbered findings below correspond to the original review’s numbering.

1. **[P1] Finding 1 — partly resolved: the capture arithmetic is corrected, but the retained predictor test is false.**

   §10-1 correctly distinguishes the start-state predictor from the end-state, policy-scaled request. Full acceptance gives booked capture equal to the **evaluated drain volume**, not necessarily the predictor. However, §10-6 says its tests are “**in addition to §5**,” whose unchanged requirement is: “**iterate 0’s planned capture equals the read-back capture when the host removes the whole request**.” These statements are incompatible when the capacity or policy scale changes. [Registration:195](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-17-W4b-2d-delivery-prereg.md:195), [registration:142](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-17-W4b-2d-delivery-prereg.md:142), [registration:269](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-17-W4b-2d-delivery-prereg.md:269).

   **Read-only arithmetic diagnostic RD3:** take one segment, unit duration/area, capacity 1, initial network volume 0, starting pond 0.8, and no exchange or outlets. The predictor delivers 0.8; the network ends at 0.8; the host’s end-state cap permits only 0.2. Full acceptance therefore gives **P = 0.8, R = 0.2**. Independently, a policy scale of 0.5 can give **P = 0.8, R = 0.4** despite full acceptance. These follow directly from the cap and scale calculations. [coupler.py:1486](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1486), [coupler.py:1545](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1545).

   Amend the oracle: test P against independent **start-state** arithmetic, and R against independent **evaluated-request** arithmetic. Require P = R only under explicitly matching conditions.

   This example also exposes a genuine limitation of the specified method: the unrelaxed delivery update alternates **0.8 → 0.2 → 0.8**, although a fixed point exists at 0.5. Flagging this is consistent with the registration; convergence is not guaranteed merely because the predictor is sensible. Include this case without silently introducing capture relaxation.

2. **[P3] Finding 2 — resolved: delivery, carry and the clipped residual now form a coherent accounting contract.**

   The amended recurrence
   \[
   c_{k+1}=c_k+R_k-A_k
   \]
   correctly identifies actual delivery, preserves the initial/final-carry terms, and distinguishes bookkeeping closure from coupled-solution accuracy. The projected residual removes the original contradiction at zero delivery. Per-segment reporting and D4’s terminal-carry bound address cancellation and settlement. [Registration:203](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-17-W4b-2d-delivery-prereg.md:203), [registration:258](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-17-W4b-2d-delivery-prereg.md:258).

   One qualification should accompany “a carry below −tol_cap … can arise only at a flagged chunk”: **debt can persist through a later converged chunk**. For example, incoming carry −2·tol_cap, R = 0 and A = 0 give zero projected residual and unchanged debt. The statement is valid about the debt’s origin in a fresh run, not about every chunk carrying it. D4’s explicit carry check must remain separate from convergence.

3. **[P1] Finding 3 — partly resolved: the main loop is implementable, but failure atomicity and the allowed scope remain incomplete.**

   The amended evaluated-iterate rule, exclusion of capture from Aitken, separate volume units, one-piece restriction and prescribed-mode separation are sound. Implementation can retain the current last-evaluated-iterate selection. It must move **checked `_readback`** into every host evaluation; `_capture_diag` explicitly lacks those checks and cannot substitute for it. [Registration:219](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-17-W4b-2d-delivery-prereg.md:219), [coupler.py:1694](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1694), [coupler.py:2026](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:2026).

   The remaining failure promise is “**an exception … in the commit restores … and leaves no booked state and no carry**.” Host/sub-model restoration alone cannot deliver that promise. The current path marks an iterate accepted, updates network records and accumulators, performs read-back, updates carry and time series, and finally emits `chunk_commit`. The stream writes and fsyncs events separately. A commit-write exception can occur after an event has become visible. [Registration:226](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-17-W4b-2d-delivery-prereg.md:226), [coupler.py:2053](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:2053), [w4b_ladder.py:990](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b_ladder.py:990).

   Define the logical commit point, rollback of **coupler accounting and recorded trajectories**, and how readers treat a commit that fails during publication. “No carry” must mean **no new carry booked; preserve incoming c_k**, not erase an existing balance.

   Two scope holes also need closure:

   - `capacity_law="axial"` uses accepted exchange as well as network state. “Cap … evaluated at the chunk-start network state” does not specify its predictor exchange input. Refuse axial mode for M47 or define that input. [coupler.py:1496](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1496).
   - The existing probe API varies only midpoint volume and far pressure while closing over fixed inflow. Refuse M47 probes unless their augmented-map semantics are registered. [coupler.py:1250](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1250).

   Checkpoints are feasible, but specify treatment of **legacy checkpoints without a handoff tag**, missing/malformed carry, and resumed schedule/control suffixes. The current restart expects a schedule tiling the remaining interval, while M44 controls are indexed locally from zero. [coupler.py:1873](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1873), [coupler.py:1927](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1927).

4. **[P2] Finding 4 — partly resolved: explicit series solve the reconstruction problem, but reader applicability still needs a contract.**

   `seg_capture`, `seg_delivered` and `seg_carry`, together with a preserved lag branch, are the right correction. The implementation must replace lag assumptions throughout the readers, including row conservation and applicability—not just cumulative-series construction. W4b-2l’s Z1 still uses starting `Pend` as delivery, and W4b-2p checks retained inflow against that quantity. [Registration:236](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-17-W4b-2d-delivery-prereg.md:236), [w4b2l.py:312](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2l.py:312), [w4b2p.py:1052](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:1052).

   The remaining gap is the promise that “**the reader uses the new series**.” Existing interpretation gates also require nonbinding capacity/no policy scaling, and applicability excludes spill, return and a full network. M47 explicitly allows these outcomes to change. [w4b2l.py:371](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2l.py:371).

   Specify which identities remain general, which pathway interpretations become unread when those conditions fail, and whether such an unread **report-only** result affects S. Preserve the distinction between signed reconciliation carry and physical water in transit.

5. **[P2] Finding 5 — partly resolved: D1 and D2 are substantially determined; D4/D5 and the staged decision need finishing.**

   **Read-only archive diagnostic RD1** reconstructed comparable keys directly from W4b-2u E’s C_id/H/Q items. All three have the same **1,640 keys and identical budgets**. C_id−Q has maximum **37.5676378941 b**, with **652 exceedances**. Thus D1-OBS requires maximum ≤ **12.5225459647 b** and count ≤ **217**. Use the exact formula, not the rounded displayed threshold.

   The amended D2 populations match the archive:

   | Endpoint | Storage eligible / required successes | Wall eligible / required successes | Outlet eligible |
   |---|---:|---:|---:|
   | 24 | 0 / unscored | 40 / 27 | 0 |
   | 36 | 39 / 26 | 40 / 27 | 0 |
   | 48 | 40 / 27 | 40 / 27 | 0 |
   | 60 | 33 / 22 | 40 / 27 | 2 |

   Require **all seven scored cells** to pass. The wall populations contain 20 `iii_out` and 20 `iii_net` items each; they are related measurements, not 40 independent observations.

   More importantly, each outlet cell contains only **three possible comparable items**—`iv_in`, `iv_out`, `iv_net`. The five-item minimum therefore excludes outlet scoring **by construction**, not merely because this archive has few exceedances. That is a permissible frozen choice, but D2 cannot support a claim of demonstrated outlet improvement. [Registration:252](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-17-W4b-2d-delivery-prereg.md:252).

   **RD4** also confirmed 3,201 finite canonical dense samples per reference. The four dense populations contain **60,819 / 3,201 / 60,819 / 3,201** values. Separate per-kind D1 scoring resolves the original pooling problem.

   Remaining specifications:

   - D4 applies to **all four new arms**, but §10-12 evaluates “D1–D4” before D160/D320 exist. Define a preliminary **C0/D80 validity gate**, then final all-arm D4 before S.
   - Freeze the exact inherited D4 gate manifest, including strict M43/deck validity, network identities and meter completeness; “ledger closure and meter identities” is insufficiently precise for a new adapter.
   - D5 says “**decreasing if max |T − D160| > max |D160 − D320|**.” Specify whether that must hold separately for OBS and each dense kind, or under one declared aggregation. Define its reported counts and signed extrema.
   - Explicitly retain or replace the original D5 T−H comparison. State how unread report-only evidence is distinguished from unread decision clauses.

   The Boolean decision rows themselves are now clear, including `D3 and (D1 or D2)`. [Registration:258](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-17-W4b-2d-delivery-prereg.md:258), [registration:344](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-17-W4b-2d-delivery-prereg.md:344).

6. **[P1] Finding 6 — partly resolved: the expanded tests are necessary, but not yet sufficient.**

   §10-6 now covers most previously missing cases: independent arithmetic, partial acceptance, clipping, changing inflow, evaluated-iterate commitment, failures, forwarding and malformed scoring inputs. That is substantial progress. [Registration:269](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-17-W4b-2d-delivery-prereg.md:269).

   Before native runs, additionally require explicit assertions for:

   - **Aitken isolation:** changing only capture residuals must not change the weight calculated from identical existing components.
   - **Archive semantics:** raw capture units, combined convergence/limiting-component reporting, and matching in-memory/stream records.
   - **Commit failure:** rollback after partial bookkeeping and failures around event publication, preserving prior carry and rejected diagnostics.
   - **Restart compatibility:** both cross-handoff refusals, legacy/malformed checkpoints, and scientific restart equivalence with the correct M44 suffix.
   - **Reader applicability:** cap binding, scaling, spill and return must trigger the registered interpretation outcome, not an accidental false score.

   Correct the impossible §5 predictor oracle first, and include RD3’s oscillating-cap example as an expected flagged result. Merely saying “unit errors” and “rollback … commit” does not establish these specific new contracts.

7. **[P3] Finding 7 — resolved: the timing and causal claims are appropriately narrowed.**

   §10-7 correctly describes delivery as a rate, permits changed sump inventory and feedback, distinguishes the two capacity limits, and replaces the categorical causal opening with accounting consistency. The illustrative delays **2/1/0.5/1** also remove the unsupported claim that D80 should be earlier than H. [Registration:284](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-17-W4b-2d-delivery-prereg.md:284).

   The remaining overstatement concerns the interpretation of D1’s thresholds, addressed in finding 10.

8. **[P3] Finding 8 — resolved: D0 now tests meaningful numerical identity.**

   The separation between **M47-off regression** and **historical C0 reproduction** is correct. Decoded scientific equality with timing/provenance exemptions avoids impossible literal file identity, while one frozen reader prevents reader-version differences from becoming apparent simulation differences. [Registration:301](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-17-W4b-2d-delivery-prereg.md:301).

   Implement the exemptions as an explicit field/path allowlist, not recursive removal of anything named “timestamp” or “provenance.” Scientific times, controls and numerical records must remain compared.

9. **[P3] Finding 9 — resolved in substance: the reference and fine-arm roles are now defensible.**

   Q is explicitly a comparator rather than an accuracy reference. The renamed fine arms, adjacent signed comparisons and warning about offsetting errors answer the original concern. The exact D5 statistic still needs finding 5’s clarification. [Registration:308](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-17-W4b-2d-delivery-prereg.md:308).

   A **C0 → D80** experiment would answer the narrow coarse-cost question against the fixed archive. D160/D320 add useful interval-sensitivity evidence, so retaining them is reasonable. However, because global D4 requires them, their failure currently makes the **whole package “not read.”** They are consequently more than report-only auxiliaries. Keep that consequence deliberately, or amend the primary/sensitivity separation before building.

10. **[P2] Finding 10 — partly resolved: predictions are mostly scoreable, but the “ideal” justification does not describe all of D1.**

    R1, R2, R4 and R5 now have explicit outcomes; R3 is explicitly unscored. **RD1 found 496 OBS items with |H−Q| > b**, all also within the C_id−Q exceedance population. Thus R6’s denominator filter is concrete on the frozen archive; zero denominators are already excluded. [Registration:320](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-17-W4b-2d-delivery-prereg.md:320).

    The remaining claims are “**D1 is at the method’s ideal ratio**” and “**its best case**.” The delay illustration is neither a general lower bound nor a justification for the exceedance-count target. [Registration:293](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-17-W4b-2d-delivery-prereg.md:293), [registration:317](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-17-W4b-2d-delivery-prereg.md:317).

    **Read-only arithmetic diagnostic RD5:** uniformly dividing every archived C_id−Q OBS difference by three gives maximum **12.5225459647 b**, but leaves **544 exceedances**, against D1’s limit of **217**. Under uniform scaling, approximately a **9.90-fold reduction**, rather than threefold, is needed to reach that count limit.

    Keep both targets if desired, but label them separately: the maximum-distance target is motivated by an illustrative linear-delay model; the count target is an additional, substantially stronger chosen performance requirement. Neither is the method’s established “best case.”

11. **[P3] Finding 11 — resolved: the carry list is now operational rather than nominal.**

    §10-11 requires the named phases, boundaries, peaks, windows, exclusions, rain-off and dry-out reporting; retains directional definitions and dependence; and carries the prior misses, censoring and independence limitations. It also correctly limits the prescribed-mode precedent. [Registration:332](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-17-W4b-2d-delivery-prereg.md:332).

    Completion still depends on the explicit applicability/unread behavior requested in finding 4. Reporting a frozen population does not guarantee that its old interpretation remains applicable to changed M47 states.

12. **[P2] Finding 12 — partly resolved: ordering and provenance improve substantially, but native execution is not actually wall-bounded.**

    C0’s meter and identity gate now precede intervention runs. Serial AC execution, immutable records, evidence disclosure and source/executable/configuration binding are appropriate. [Registration:344](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-17-W4b-2d-delivery-prereg.md:344).

    The inherited native caps are **soft chunk-end checks**. `stop_rule` is invoked only after a chunk is committed; the native `r.run(...)` call has no deadline in this path. A stalled solve can therefore exceed the stated cap indefinitely. This differs from the inherited meter implementation, which bounds child execution by the remaining deadline. [coupler.py:2125](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:2125), [parflow_host.py:983](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:983), [w4b2k.py:484](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2k.py:484).

    Amend execution to specify an enforceable native/process deadline, termination accounting and an aggregate package allowance. The listed native caps already total **16 hours**; the mapped meter deadlines add **75 minutes**, before build checks and analysis. The 50-GB preflight floor is not an ongoing disk bound.

    Also distinguish **validity failure** from D1/D2/D3 non-support: fine-arm execution must not become contingent on promising efficacy results unless registered that way. With zero flags required, specify whether the first flag stops an arm or whether continued work is explicitly diagnostic.

    For D3, bind the timer to exact boundaries; the current ladder timer surrounds `run_logged`, excluding host construction and subsequent packaging. For binding, retain executable **content hashes**, not merely path/version strings, and require end-of-stage revalidation as well as entry checks. The inherited manifest machinery supports content-hash verification. [w4b_ladder.py:1218](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b_ladder.py:1218), [w4b2z.py:1040](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2z.py:1040).

**Verification performed**

Read-only inspection at HEAD `5203e66` covered the amended registration, all 12 original findings, the specified coupler/host/drivers/readers, and relevant archive and provenance code. `.venv/bin/python -B` diagnostics read W4b-2u E and existing C_id/H/Q numerical archives, checked populations/budgets/canonical samples/flags, and performed the labelled arithmetic calculations above. The first-review SHA-256 matches the registration; E’s SHA-256 is `2e6edcef8148287229c705a2a89f4295f5cd0a618afc4d05e6bbf140644abb18`.

No build, ParFlow run, replay, meter, coupled run, test run or package stage was launched. No commit was made. **No file was modified, created or deleted.**