**Amend before building.** The experiment is worthwhile, but the present registration overstates both the drain’s safety property and I2’s ability to attribute a causal share. Apply the following amendments in order.

1. **[P1] Correct F1–F4: a bound on the requested drain is not a guarantee about water provenance.**

   **F1 is accurate as a request-volume property:** with β = 0, the requested drain over a chunk cannot exceed its starting pond. M49 can preserve this property separately in every piece. However, W4a’s later qualification explicitly says that its zero-by-construction policy diagnostic does **not** measure soil extraction, and cites an earlier dry-out case that moved soil water despite that diagnostic being zero. Carry that qualification alongside C3. [W4a:139](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-09-25-W4a-parflow-host-prereg.md:139), [W4a:232](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-09-25-W4a-parflow-host-prereg.md:232).

   **F2’s accounting statement is correct.** `removed` is calculated from the requested net negative top flux, not from a measurement distinguishing pond water from soil water. But replace “would therefore … without an error” with **“can book extraction supplied by soil without a provenance error.”** Other arrivals can supply the sink; solver failures or the pressure-based rejection policy can also intervene. The drain deviation is applied as a volumetric sink in the **top soil cell**, so soil extraction need not appear as upward flow through the surface. [Host:431](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:431), [host:1021](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:1021).

   **Read-only diagnostic RD-F:** the archived dry-out locations and counts in F3 reproduce. Each arm has exactly one such chunk, with 19 dry cells:

   | Arm | Chunk | Start time, d | Duration, d | Starting sump pond, L | Metered infiltration, L |
   |---|---:|---:|---:|---:|---:|
   | C0 | 74 | 0.254050 | 0.020833 | 0.436900 | 0.436900 |
   | D80 | 74 | 0.254050 | 0.020833 | 0.440862 | 0.440862 |
   | D160 | 147 | 0.252017 | 0.002033 | 0.466925 | 0.466925 |
   | D320 | 293 | 0.251000 | 0.001017 | 0.473393 | 0.473557 |

   There are no negative infiltration entries in these chunks’ stored step-by-row meters. **That does not establish F3’s final provenance claim.** In D80, 313 step-by-row entries have sink demand exceeding simultaneous infiltration by more than \(10^{-10}\,\mathrm{m^3}\); their positive differences total approximately **0.2023 L**. Earlier infiltration offsets those differences: cumulative infiltration covers cumulative drain in every row to roundoff, and their terminal totals match. This supports a net surface-supply balance, not identification of the water removed from the soil cell. State precisely that result.

   **F4 is a conditional balance identity, not a demonstrated coupled fixed point.** \(W_{\rm end}=W_0+A-D\Delta t=0\) assumes no other net pond gains or losses. Safety additionally requires the cumulative balance to remain nonnegative **throughout** the chunk. Late arrivals can violate that requirement; uniform arrivals need not. Replace “every capturing chunk” and the unconditional soil-extraction conclusion with those qualifications. Keeping this alternative outside the experiment is reasonable.

2. **[P1] Add a restart control and qualify the “delay-matched” interpretation.**

   F5 mixes reproduced numerical facts with a hypothesis. **RD-R:** R6 is **1.0029922804**, over 496 eligible OBS items; the successive same-method OBS maxima are **12.779345 b** and **6.543229 b**. Those facts reproduce. They do not establish that all remaining difference is a one-interval pond delay. The parent explicitly restricts its centroid-delay model to constant durations, uniform arrivals and full starting-pond capture. [Parent prereg:362](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-17-W4b-2d-delivery-prereg.md:362).

   G2–D160 and G4–D320 are useful comparisons, but only **nominally matched in ideal mean delay**. M47 still distributes G’s total capture across the entire coarse chunk. The fine arms distribute capture across successive fine chunks and update the network, contacts and exchange at those boundaries.

   **Read-only arithmetic diagnostic RD-D:** with equal pieces and uniform arrivals, G4’s mean centroid delay is indeed \(\Delta/4\). But arrival cohorts in its four pieces have delays of **\(3\Delta/8,\Delta/8,-\Delta/8,5\Delta/8\)** under coarse, uniform delivery. D320’s corresponding ideal delay is \(\Delta/4\) for each cohort. Thus equal mean delay does not mean equal timing response; G4 can credit some water earlier than its arrival.

   **F6 reproduces:** archived run walls are 1,500.13 s for R_h and 1,149.33 s for C_id, approximately 1.305×. The historical restart-only effect is small: **0.011443 b OBS, 0.032508 b dense**. That is useful precedent, but it concerns two pieces under the earlier handoff and forcing. It does not control four pieces under M47. [W4b-2u record:130](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2u_coupling_interval__2026-11-12.md:130).

   Add **R4: D80/M47 with G4’s identical piece boundaries and restart machinery, retaining the chunk-start drain and other prescribed flux rates throughout the chunk**. Read R4−G1 for restart effects and G4−R4 for refreshing the drain. Add R2 if G2 is to receive an equally strong attribution claim; otherwise label G2 corroborative. Even with controls, describe the result as the response to a numerical intervention, not a uniquely separated physical contribution.

3. **[P1] Make M49 an executable mathematical contract before implementation.**

   The design is implementable, but “generalize M45” leaves consequential choices open. [Registration:43](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-19-W4b-2g-pond-wait-prereg.md:43).

   Specify:

   - **Units and bounds.** Is \(W_c\) depth or volume? Current `host.pond` is depth. For volume \(W_c\), the rate is \(W_c/(A_cd_i)\). Preserve the nonnegative cap clamp and explicitly bound the policy scale.
   - **Exact piece boundaries.** Use the references’ recursive halving for m = 2 and 4, or acknowledge a different schedule. **RD-S:** six coarse durations are odd in base units; seven are not divisible by four. A plausible balanced four-way division differs from recursive halving in one parent by one base unit. All coarse entries are long enough—the minimum is 1,736 base units.
   - **The frozen coarse cap.** Keep its denominator \(\Delta\), its iterate-end network state and its accepted exchange fixed across pieces. Replacing \(\Delta\) with \(d_i\) would repeatedly offer the same network storage capacity.
   - **Per-piece forcing.** Hold rain, return rates and exchange-source rates fixed as specified; integrate each over \(d_i\). Recompute pond-dependent drain and spill. Preserve the existing rim-selection rule, including its dependence on the unscaled capped request.
   - **Combined withdrawal.** With nonnegative rim, require drain plus spill over a piece to remain within its starting pond, not merely the network drain alone.
   - **Read-back and exports.** Check each piece before summing its capture and spill volumes. Preserve the first starting pond, last state and terminal face rates; sum additive quantities. Define duration-weighted rate diagnostics where existing fields expect rates.

   Summing `removed` and then applying the old nonlinear `min(pos, drain+spill)` formula to averaged rates is generally wrong. The checked read-back must operate on the actual piece requests. Existing `_m47_books`, `_capture_diag`, iterate records and `q_hat` updates also consume the old single-request representation. [Coupler:1674](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1674), [coupler:1291](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1291), [coupler:2231](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:2231).

   M49 preserves the **coarse coupling schedule**. It changes host restart cadence, drain forcing, spill opportunities and pressure observations used by the policy. Replace “changes nothing else” with that narrower statement.

4. **[P1] Complete the predictor, rejection, transaction and restart contracts.**

   “Later starting ponds … if nothing arrived” does not define a predictor sufficiently. Specify a purely algebraic recurrence, its treatment of spill transfers, and which gains/losses are omitted. Use the starting-state axial cap and last booked exchange, as the parent does. Do not require the predictor to equal evaluated capture merely because the host fully accepts requests: later arrivals and iterate-dependent caps can change capture. [Coupler:1262](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1262).

   Preserve M47’s existing checked, unrelaxed capture update, exclusion from Aitken, clipped residual, separate debt check and commitment of the **evaluated** delivery. More pieces can change the capture-feedback map; F1 supplies no convergence guarantee. The parent’s known cap-induced oscillation remains relevant. [Parent prereg:432](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-17-W4b-2d-delivery-prereg.md:432).

   For a policy trip, explicitly restore the whole evaluation and recompute every later pond-dependent request under the next scale. Distinguish this ladder from the native solver’s retry ladder. Specify what happens when a trip survives the final policy scale—the current policy counts and accepts it.

   M45 is useful machinery, not a complete atomicity specification. It is hard-coded for two pieces; its local exception restoration is conditional on rows or attempts having been appended. M49 needs restoration even after an early state mutation, and across aggregation/read-back failures. Preserve incoming carry and the parent’s distinction between rollback before logical commit and run failure after commit/publication begins. [Host:1075](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:1075), [parent prereg:448](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-17-W4b-2d-delivery-prereg.md:448).

   Define checkpoint compatibility for `drain_pieces` and the control mode, boundary-only checkpointing, piece-record restoration, final-piece pressure/step carry, and re-indexed schedule/M44 suffixes. Preserve the m = 1 schema. Keep the parent host cap for every piece and carry native step seeds through actual predecessors. Current M47 rejects `restart_split>1`; the new path and restart control need an explicit compatibility contract. [Coupler:465](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:465).

5. **[P1] Register the piece-aware reader and meter changes, not just the computational changes.**

   The inherited readers cannot simply be pointed at G4:

   - Host aggregation and meter aggregation explicitly combine **two** pieces.
   - The deck reader’s duration calculation is a two-way split.
   - Its within-evaluation predecessor rule specifically handles piece 1.
   - Meter selection reads `piece_rows` specifically for `Rh`.

   These are concrete implementation dependencies. [Host:1061](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:1061), [W4b-2u reader:480](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2u.py:480), [reader:535](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2u.py:535), [meter:1754](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2u.py:1754).

   Register arbitrary-piece completeness, ordering, predecessor, source-file, clock and aggregation checks for both retained and discarded evaluations. I1 needs archived per-piece starting ponds, requests, caps, scales, positive fluxes, spills and read-backs; aggregate rows alone cannot independently verify its new inequalities.

   Also name the **corrected terminal no-solve meter rule**. “W4b-2u’s M” is insufficient: D320 uses M2, and the earlier R_h meter required an aggregation repair. Register the corrected behavior prospectively rather than rediscovering it as a post-failure amendment. [D driver:50](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2d.py:50), [U meter:1790](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2u.py:1790).

   Keep dry-out **reported**, not automatically invalid: G1 must reproduce D80’s dry-out chunk. Add a defined per-piece balance diagnostic if the record will discuss soil extraction.

6. **[P2] Keep I2 as a residual-distance statistic; replace its causal labels.**

   The denominator selection is sensible for avoiding division by negligible baseline differences. **RD-P**, rebuilding the existing read-only comparison readers, found complete source parts, no parser errors and these eligible populations:

   | Population | D80−D160 | D80−D320 |
   |---|---:|---:|
   | OBS | 413 | 505 |
   | V_F rows | 23,760 | 29,857 |
   | V_F totals | 1,256 | 1,535 |
   | Depth rows | 26,381 | 32,224 |
   | Depth means | 1,375 | 1,713 |

   All exceed 20. Freeze these baseline eligibility sets, canonical keys and budgets before looking at G. The floor is a descriptive convention, not statistical support: dense samples are strongly dependent, as are related OBS quantities.

   Define signed progress
   \[
   s_j=\frac{D80_j-G_j}{D80_j-Y_j}.
   \]
   The registered item ratio is \(|1-s_j|\). A large ratio can mean little movement, movement in the wrong direction, or substantial overshoot. It cannot generally mean “the pond wait carries little; the coupling interval carries the rest.” A small median indicates proximity to Y for typical eligible items; it is not a fraction of water or a causal variance decomposition.

   Retain 1/3 and 2/3 as declared descriptive thresholds, with labels such as **small/intermediate/large residual distance**. Report signed progress, wrong-direction movement and overshoot alongside them. State whether maxima and exceedance counts cover eligible items or the full population; report full-population discrepancies so excluded items cannot hide new deterioration.

   The separate OBS and dense-kind labels are appropriate. Do not combine them into an overall percentage or treat G2/G4 as independent replications. [Registration:83](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-19-W4b-2g-pond-wait-prereg.md:83).

7. **[P2] Complete the scoring and unread rules for I0–I4, the decision and predictions.**

   I0 is a sound identity gate **with D0’s narrowly specified metadata exemptions**, not literal equality of all archive bytes. Freeze the adapted exemption list and require equality of scientific arrays, checkpoints, iterate values, native evidence and meter results. Keep the separate m = 1 regression against pre-option behavior.

   Add a compact dependency table specifying:

   - Missing, duplicate, unexpected, nonfinite or incomplete keys and changed/nonpositive budgets make the affected reading **unread**, before eligibility filtering.
   - I0/I1 must affirmatively pass; missing evidence must also produce “not read.”
   - A valid population below 20 is **unscored—insufficient eligible items**, distinct from malformed input. Specify its decision-row representation.
   - I3 identifies its populations and reports unread independently of I2. Its quoted D80 numbers are OBS numbers; do not apply them to dense kinds.
   - I4 uses one exact stage-wall boundary, includes discarded work and retries, and excludes or separately reports meter/build costs.
   - Predictions receive hit/miss/unscored according to valid dependencies; an incomplete run is not an efficacy miss.

   **RD-R:** D80−Q is **12.805833 b, 403 exceedances**; H−Q is **12.810423 b, 496 exceedances**. H is used by I3 but omitted from the draft’s explicit reference list—bind it too. [Registration:68](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-19-W4b-2g-pond-wait-prereg.md:68).

   P2’s eight-iterate ceiling adds little if eight is the configured maximum; report convergence, flags and actual iteration counts. P3/P4 are legitimate uncertain predictions after relabelling the statistic. P5 is scorable once its timer and conduct dependencies are fixed.

8. **[P2] Expand the tests and require G1 validity before launching the treatment arms.**

   The proposed tests are a good starting list, but need explicit coverage of the contracts above:

   - Unequal recursive pieces, invalid types/counts, preserved parent caps and native step carry.
   - Binding axial caps, rain/returns to both destinations, spill chains, partial acceptance and piece-varying flux signs.
   - Later arrivals and exchange-dependent capture; positive/negative carry, clipping, debt and expected nonconvergence.
   - Failures before a piece row exists, in later pieces, aggregation, read-back and publication; checkpoint suffix equivalence.
   - Four-piece deck/meter completeness, rejected evaluations, terminal no-solve handling and malformed populations **before** dictionary deduplication.
   - Restart-control invariants, signed-progress examples, overshoot and unread propagation.

   Test the predictor and evaluated capture against **different independent arithmetic oracles**, carrying the parent’s corrected lesson. [Parent prereg:434](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-17-W4b-2d-delivery-prereg.md:434).

   The stage order currently names I0 before G2/G4, but not an explicit successful **I1(G1)** prerequisite. Require both identity and primary validity before further native work. Treatment efficacy should not gate subsequent valid arms. [Registration:71](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-19-W4b-2g-pond-wait-prereg.md:71).

9. **[P2] Make the resource limits enforceable and carry the parent’s complete qualifications.**

   The native deadlines total **780 minutes**, while the package allowance is **600 minutes**. These can coexist only with a cumulative limit that constrains each launch by the remaining allowance and terminates a running child when that allowance expires. Specify whether meters are outside those ten hours; their listed limits total another 60 minutes. Revise estimates and limits for the restart control. The historical R_h ratio is a planning precedent, not evidence for M47’s four-piece cost.

   Carry the parent’s fresh-directory/record refusal, run lock, disk checks and stop threshold, process-group deadlines, recorded termination, source/executable/library/configuration/comparator hashes, and start/end manifest checks. Freeze the test source closure before B’s suite and verify it afterwards; do not claim a pre-suite check when a manifest was only constructed afterwards. Preserve sentinel completion and the distinction between a child PID assertion check and evidence of parent caffeinate protection. [Parent prereg:508](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-17-W4b-2d-delivery-prereg.md:508).

   The draft correctly carries the corrected general deck gate, separately reported Z9, malformed-population refusal and separate clipped-residual/debt checks. Those corrections are present in the current driver. Also carry:

   - Registered parent result **“not read”**, post hoc **“partial”**, with original failed records preserved.
   - Q as a fixed, cross-method comparator; “about H’s distance to Q” as a particular statistic, not equivalence.
   - P11/P12 misses and mixed later predictions, event censoring, host residual growth, I_Q/old T_Q/restart limitations.
   - Shared reader definitions and the prescribed-mode-only precedent.
   - Pathway results as **net partitions**, not tracking identical water.

   Make the mechanism reports operational: first wetting, transitions/onsets, named peaks/windows, odd-piece boundaries, rain-off, dry-out, binding caps, policy scales, spills and returns. Preserve applicable “unread (applicability)” labels when their assumptions fail. A collection of residual-distance medians alone cannot explain *why* an arm moved. [Parent record:213](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2d_delivery__2026-11-19.md:213), [parent prereg:403](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-17-W4b-2d-delivery-prereg.md:403).

## Verification performed

- Confirmed repository HEAD **74c8b5b**.
- Read the complete W4b-2g registration; relevant parent preregistration, record and landed-review sections; W4a C3 and its later qualification; and W4b-2u’s restart/control evidence.
- Inspected the host, coupler, checkpoint, policy, M47, M44, driver, identity, comparison, deck and meter paths, plus relevant existing test definitions.
- Used repository-root **`.venv/bin/python -B`** read-only diagnostics on archived JSON/NPZ data:
  - **RD-F:** dry-out counts, clocks, starting ponds and stepwise infiltration balances for all four parent arms. Checkpoints were matched by stored time and host chunk index.
  - **RD-S:** base-unit schedules and alternative piece-boundary arithmetic.
  - **RD-P:** reconstructed D80−D160 and D80−D320 comparisons and eligible populations through the existing readers.
  - **RD-D:** algebraic centroid-delay examples.
  - **RD-R:** archived comparison statistics, R6, restart effects and recorded walls.
- Reader reconstruction shares the package’s definitions; it is not independent physical validation. I did not rehash the complete archive closure.

**No file was modified, created or deleted. No commit, ParFlow run, replay, meter, coupled run, test run or package stage was launched.**