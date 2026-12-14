Amend again before building — the amended diagnostic is feasible, but its cap labels, ratio-label precedence, scoring validity and identity comparisons still permit incorrect or ambiguous results.

1. **[P1] The cap classification still has undefined and misleading cases.**

   **Evidence:** [§11-2:163](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-12-10-W4b-3d-capture-iteration-prereg.md:163) leaves \(0<W/d-\mathrm{cap}\le10^{-12}\) m/d in neither “cap-active” nor “pond-active.” Its “zero request” condition is also incorrect: `W = 0` means zero starting pond, whereas the request can be zero with positive pond and zero cap, or the scaled drain can be zero because the policy scale is zero. The actual operations are `request = min(W/d, cap)` and `drain = request * scale` at [coupler.py:1759](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1759).

   Excluding all zero-request pairs can therefore exclude complete cap blockage. If no pairs remain, both “every … cap-active” and “every … pond-active” are vacuously true. No precedence or empty-population rule resolves this.

   The named archive fields **do exist**: all inspected F, C1 and C2 evaluations contain `m49.cells`, `cap_m_d`, `scale`, and piece `d`, `W_start_m`, `request_m_d`, `drain_m_d`, `capture_m3`. However, cell area is outside `m49`; it is required to compare capture with requested **volume**. Export details are at [coupler.py:2087](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:2087).

   **Amendment:** Freeze an exhaustive decision table over **cell–piece pairs**, including the tolerance band, zero pond, positive pond/zero cap, zero policy scale, empty sump population and malformed inputs. Include positive-pond/zero-cap pairs in cap-activity assessment. Give an all-dry population a separate “no demand” result rather than an automatic cap-active label.

   Define the acceptance comparator explicitly as `drain_m_d × d × cell_area`, with area taken from the bound construction. Distinguish full acceptance, shortfall, excess beyond tolerance and no scaled demand; “partial” should not absorb excess or invalid data. Specify how every new quarter category contributes to P2’s hit/miss/unscored counts.

2. **[P1] The ratio guards conflict with the label order and unnecessarily make E unreadable.**

   **Evidence:** [§11-1:152](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-12-10-W4b-3d-capture-iteration-prereg.md:152) correctly replaces the capture-map derivative with the target-based signed gap identity. But its rules simultaneously require:

   - “not read” for fewer than four evaluations or a small fixed-component delivery increment;
   - “capture-converged” first whenever terminal E is within tolerance;
   - “mixed or nondecreasing” for “otherwise,” followed by “not read.”

   A short, valid converged attempt satisfies two competing instructions. A literal ordered implementation makes the final “not read” unreachable.

   Moreover, a zero denominator for the **terminal-selected component’s** ratio need not prevent calculation of the whole-vector E ratios: other components can dominate earlier evaluations. Conversely, E’s ratios and cumulative change need their own denominator and finite-result checks.

   **Amendment:** Separate component-ratio availability from the E-based label. After structural validation, give a valid terminal capture-convergence result precedence over ratio-only prerequisites. For nonconverged attempts, require four evaluations and valid E denominators; then classify all three E ratios as uniformly decreasing or mixed/nondecreasing. Otherwise return “not read.” Guard the fixed-component ratios separately, and retain their unavailable markers without automatically suppressing a valid E label.

   Keep the clipped target and three-transition window. Explicitly distinguish the fixed terminal-selected component from the changing per-evaluation maximizer of E.

3. **[P1] Prediction scoring is not explicitly conditioned on successful identity validation.**

   **Evidence:** [§11-4:191](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-12-10-W4b-3d-capture-iteration-prereg.md:191) makes a lineage unread when B0 fails its quarter gate, while BR and BM still run. Yet [§11-3:178](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-12-10-W4b-3d-capture-iteration-prereg.md:178) scores P3 directly from BM statuses and P4 from BR successes, without saying whether those observations remain scoreable after failed B0, BM-prefix or BR-first-evaluation identity.

   Thus an invalid replay could supply a P3 hit or miss, or a P4 miss, despite its lineage being unread. “All three read” does not define this validity layer.

   The normal success/flag/abort/censor combinations are much better specified, but the status partition still omits normal returns with an invalid commit count or endpoint, inconsistent flag/residual evidence, and arms never launched because an earlier crash stopped the stage. Also, “R ≤ 1” needs an explicit definition here: R elsewhere in this registration denotes capture volume, whereas the parent uses a combined normalized residual.

   **Amendment:** Store **execution outcome and evidence validity separately**. Require the relevant identity checks before an observation contributes to P3/P4. Preserve invalid runs diagnostically, but do not count identity failures as model counterexamples. Define success using
   \[
   R_{\mathrm{combined}}=\max(r,E/10^{-7}\,\mathrm{m^3}).
   \]
   Treat malformed completion evidence as a validation crash, and explicitly represent arms unrun because the stage stopped.

   Retain prediction-specific precedence: any **valid, demonstrated** counterexample defeats censoring elsewhere. Recover completed commits—and decisive model-abort evidence when available—before assigning censoring. The numerical threshold-count rules for P1/P2 are otherwise exhaustive once their category definitions are repaired.

4. **[P2] BM’s prefix identity needs an explicit exception for the eighth outgoing head-relaxation update.**

   **Evidence:** [§11-6:212](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-12-10-W4b-3d-capture-iteration-prereg.md:212) permits differing “continuation and retention metadata,” but does not identify the fields.

   The first eight **evaluated inputs, physical outputs and M47/M49 books** can match. The complete updated records cannot: [coupler.py:2414](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:2414) breaks at evaluation eight for `max_iter=8`, before computing Aitken’s outgoing weight. With `max_iter=32`, the same nonconverged evaluation proceeds through `_aitken`, emits `omega_out`, updates the head trials and restores the host. The eight-evaluation run instead retains that evaluation. The source quarter’s terminal `omega_out` is indeed null.

   The existing [record comparator:505](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3c.py:505) compares remaining fields wholesale; it cannot serve unchanged as this prefix gate. Host restoration also moves rows into rejected inventories at [parflow_host.py:906](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:906).

   **Amendment:** Freeze a prefix comparison schema: compare incoming head relaxation and evaluated states/books through evaluation eight; compare outgoing weights through evaluation seven; validate the expected eighth `omega_out`/retention/continuation difference separately. Select evaluation-owned host evidence across retained and rejected inventories, rather than treating final committed books as prefix books.

   BR’s first evaluated state and books can match B0, including its head update, because M52 changes delivery only afterward. Later BR head trajectories need not match: “unchanged Aitken” must mean the algorithm, not frozen B0 weights.

   M52’s arithmetic, clipped target, unrelaxed convergence test, signed carry and transaction contract are otherwise sound. Its identity tests should compare against the pinned legacy implementation, cover discarded as well as committed evaluations, and name provenance-only exemptions. The relaxation/rollback/piece-failure/restart tests must exercise `ω=0.5`, not only the legacy branches.

5. **[P2] The archive-only dry check needs a frozen first-quarter view and its own bound inputs.**

   **Evidence:** The checkpoint table and offset in [§11-6:207](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-12-10-W4b-3d-capture-iteration-prereg.md:207) are correct. Each source quarter-end queue contains the stated second quarter followed by the root’s second child, with lengths obtained by recursive base-unit splitting.

   But `~/parflow-runs/w4b3c_a2/B0_A3_102/` contains **three commits, four checkpoints and 44 native launches**. Its first quarter contains eight evaluations and 16 launches. Passing the whole directory to a gate requiring one commit/two boundaries must fail: the inherited gate uses whole-lineage endpoints and complete replay inventories at [w4b3c.py:1144](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3c.py:1144) and [669](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3c.py:669).

   I independently compared the appropriate prefix: its records, registered series, host/piece rows, exported M49 book, boundaries, end state and owned native evidence match after mapping. This supports feasibility; it is not execution of a newly built quarter gate.

   Also, [§11-7:227](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-12-10-W4b-3d-capture-iteration-prereg.md:227) does not explicitly bind the newly consumed W4b-3c archive, records and review material. The inherited seal covers W4b-3b, not these additional inputs.

   **Amendment:** Register a read-only view selecting replay chunk 0, checkpoints `c0001`/`c0002`, aligned series/books and its 16 owned launches. Validate the containing replay and ownership before excluding its later suffix. Keep the exact-one-quarter requirement unchanged for fresh B0 runs.

   Seal the dry-check inputs and projection recipe **before this pre-B check**, including consumed W4b-3c records, replay inventories and parent/review documents. Seal its output and verify it at B. Use the recursive split rule, not arithmetic `root_length/4`, for queue validation.

6. **[P2] The supplement still needs source mappings, temporal definitions and an honest M40 aggregation level.**

   **Evidence:** [§11-8:243](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-12-10-W4b-3d-capture-iteration-prereg.md:243) lists conceptual quantities without fully defining their archive sources:

   - Evaluation-end volume is available as `wl.books.V_end`; `V_mid_in/out` are different quantities. Per-segment `V_max` is not a direct iterate field and requires the bound construction.
   - M49 supplies **piece-start** ponds, not a field representing every evaluation’s final pond.
   - U is exported as `u_sum`; “`wet_frac` or U crossing 0” leaves a choice between different switching events.
   - The drywell head mask is `wl.slices[20].head`, whose complement requires the complete slice dimension.

   These distinctions follow [coupler.py:1199](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1199) and [2042](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:2042).

   More significantly, the source’s seven discarded F attempts have **no per-attempt M40 counters in their discard events**. Its `refine_n_acc`/`refine_n_fail` columns aggregate discarded work into the subsequent committed chunk, as [coupler.py:1878](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1878) describes. Those totals cannot uniquely separate, for example, two discarded ancestors sharing that chunk.

   **Amendment:** Add a field-source table defining state time, units, dimensions, derived quantities and unavailable cases. Specify both relevant wet/dry switching predicates rather than leaving “or.” Define whether the pond inventory means piece starts or includes ends reconstructed from owned native outputs.

   Report native work per discarded attempt where ownership supports it; report M40 refinement work at its available **committed-chunk aggregate** level, without assigning the same total to multiple ancestors. Keep the A3-only supplement label. Clarify the matrix’s `(n)` row: identifier validation is needed here; A0 projection maintenance is separate.

The disclosure in §11-0 is substantially repaired. P1 remains a meaningful, prespecified **secondary archive check**, but it is informed by summaries of closely related tail behavior and cannot count as independent predictive confirmation. Those summaries do not themselves establish strict decrease in all three E transitions. P2 examines newly specified piece activity; P3/P4 remain falsifiable intervention forecasts. Their scalar-λ arguments are heuristic: positive E ratios do not establish a positive scalar eigenvalue, a 32-evaluation convergence guarantee, or slower convergence of the coupled relaxed iteration. Filesystem evidence cannot establish what the author previously viewed.

| Earlier finding | Status | Remaining issue |
|---|---|---|
| 1. Capture-map slope/stability | partly | Interpretation repaired; guards and label precedence remain inconsistent (#2). |
| 2. Predictor/cap/capture conflation | partly | Correct separation; cap categories and aggregation remain incomplete (#1). |
| 3. Scoring and replay outcomes | partly | Normal combinations repaired; validity gates and exceptional outcomes remain undefined (#3). |
| 4. M52 executable contract | partly | Numerical contract repaired; identity exemptions and relaxed-path test coverage need precision (#4). |
| 5. Quarter replay/gate | partly | Checkpoints and queues correct; prefix comparison and dry-check view need specification (#4–5). |
| 6. Populations and features | partly | Counts, selection and deduplication correct; feature rules remain incomplete (#2, #6). |
| 7. Carry-forward and supplement | partly | Applicability and A3 scope improved; field sources and work granularity remain (#6). |
| 8. Replay selection and binding | partly | Unconditional order and allowance resolved; additional consumed evidence needs binding (#5). |
| 9. Prior-knowledge disclosure | resolved | Related generated/read features and the prior replay are now disclosed; interpretation limits stated above. |

**Verification performed**

All work was read-only. No files were edited, builds/tests or simulations launched, or registered population A/R readings, gaps, ratios, labels, cap outcomes or prediction scores calculated.

- Inspected amendment `29e2d31`, the earlier nine-finding review, relevant parent registrations/records/reviews, driver, coupler, host and ladder code. Confirmed the earlier review’s stated hash prefix.
- Reconstructed populations structurally: F has **14 attempts**, IDs `102–105, 108–111, 114–119`, on seven flagged paths; C1 is exactly `99, 100, 101, 107, 113`.
- C2 has **20 roots**: `44, 47, 50, 53, 56, 60, 64, 73, 76, 85, 89, 93, 100, 136, 144, 155, 164, 176, 202, 220`. Its **68 attempts** are `44–58, 60–62, 64–66, 73–78, 85–87, 89–91, 93–97, 100–102, 136–138, 144–148, 155–157, 164–168, 176–180, 202–204, 220–222`.
- Checked field coverage across **112 F, 29 C1 and 447 C2 evaluations**, quarter checkpoints/queues, and the existing root-102 replay prefix. Independently checked its native endpoint evidence.
- Verified hashes for **10 inspected source-archive files, four code files and six replay artifacts** against recorded hashes; this was not a complete archive-seal audit. Used synthetic boundary checks for label gaps and iteration-tail differences.