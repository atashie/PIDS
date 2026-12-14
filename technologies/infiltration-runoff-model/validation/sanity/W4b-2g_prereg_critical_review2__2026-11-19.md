**Amend again before building.** Amend in this order: **(1)** separate the G/R forcing, predictor and invariant contracts; **(2)** resolve the pressure-policy confounding in the restart contrast; **(3)** correct I0 for prospective M2 metadata; **(4)** complete checkpoint compatibility; **(5)** specify prediction dependencies; **(6)** add the corresponding tests.

The first-round disposition is:

| First-round amendment | Status | What remains |
|---|---|---|
| 1. F1–F4 and provenance | **Resolved** | §10-1 correctly distinguishes requested volume, net surface supply and water provenance. |
| 2. Restart controls and delay matching | **Partly resolved** | R2/R4 and the timing qualifications are present; their forcing/invariant and policy contracts still conflict. Findings 1–2. |
| 3. Executable M49 mathematics | **Partly resolved** | The refresh-mode mathematics is substantially complete; the R-mode exceptions are not. Finding 1. |
| 4. Predictor, ladder, transaction, checkpoints | **Partly resolved** | Transaction and refresh predictor are substantially resolved. R prediction/policy and checkpoint compatibility need completion. Findings 1–2, 4. |
| 5. Piece-aware readers and meters | **Resolved as a specification** | §10-5 covers the identified reader dependencies, discarded evaluations, M2 and balance diagnostics. M2 introduces a separate I0 problem. Finding 3. |
| 6. I2 interpretation | **Resolved** | The residual-distance interpretation and signed companions are sound. Finding 7. |
| 7. Scoring and unread rules | **Partly resolved** | Core unread rules are improved; I0 and prediction dependencies remain incomplete. Findings 3, 5. |
| 8. Tests and G1-first order | **Resolved for the original requests** | §10-8 includes the requested coverage and both G1 gates. Add cases exposing the amended specification’s remaining problems. Finding 6. |
| 9. Resources and qualifications | **Resolved** | Cumulative deadlines, separate meter allowance, conduct and qualifications are adequately specified. Finding 8. |

1. **[P1] R2/R4 cannot simultaneously hold the chunk-start drain and satisfy the registered per-piece pond bounds. Their predictor also needs a separate definition.**

   The R arms hold every prescribed flux rate throughout the chunk, whereas §10-3 recomputes drain/spill and checks `(drain_i + spill_i)d_i ≤ W_i` for every piece. I1 independently requires every piece’s drain to fit its starting pond. These requirements are compatible for G, but generally incompatible for R. Both conflicting provisions occur within the governing amendments. [Prereg:182](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-19-W4b-2g-pond-wait-prereg.md:182), [prereg:200](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-19-W4b-2g-pond-wait-prereg.md:200), [prereg:80](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-19-W4b-2g-pond-wait-prereg.md:80).

   **Read-only arithmetic diagnostic RD-R2:** take starting depth 1 m, duration 1 d, two equal pieces and a nonbinding cap. R’s held drain is 1 m/d. After the first piece removes 0.5 m and another host loss removes 0.3 m, the second piece starts with 0.2 m but requests 0.5 m. Refreshing or clipping that request would change the control.

   This concern has an archived analogue. **RD-RPATH:** on D80’s unsplit chunk 74, immediately before/after the proposed half boundary, total sump pond is **0.068112/0.044887 L**, while the remaining held sink demand is **0.233085/0.219309 L**. All 19 rows are below the remaining demand. These are observations of the archived unsplit trajectory, **not predictions of R2**, but they show why the new invariant cannot simply be assumed for a held-flux control.

   The predictor recurrence also describes refresh mode. **RD-PRED:** with starting depth 1 m, coarse duration 1 d, cap 0.8 m/d, two equal pieces and full rim 0.1 m, its early spill leaves a predicted capture of **0.5 m × area**; the coarse frozen-drain predictor is **0.8 m × area**. Using the recurrence for R would change another component of the control. [Prereg:218](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-19-W4b-2g-pond-wait-prereg.md:218), [coupler:1262](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1262).

   **Amend:** give separate mode formulas. For R, calculate the capped request, rim, scaled drain, spill and spill-chain contributions from the chunk-start pond using **Δ**, once per policy scale/evaluation, then hold them across pieces. Preserve M47’s coarse predictor. Apply the piece-start pond inequalities to G; give R the coarse requested-volume bound and held-rate checks, reporting subsequent pond deficits without silently refreshing its forcing.

2. **[P1] The per-piece pressure ladder prevents an unconditional “restart effect” interpretation of R−G1.**

   Existing policy rejection observes the final chunk pressure and requires **negative net top flux**, `top[c] < 0`. The amendment observes every piece end. Thus R changes both restart cadence and the policy’s opportunities to intervene. “Drained sump cell” should also be tied explicitly to the existing net-flux predicate; testing `drain > 0` would behave differently with positive forcing or spill-only withdrawal. [Coupler:1659](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1659), [prereg:225](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-19-W4b-2g-pond-wait-prereg.md:225).

   **RD-POL, scalar diagnostic:** with negative top flux, threshold −10, intermediate pressure −11 and final pressure −5, the piece policy rejects while the original chunk-end policy accepts. No restart-induced numerical difference is needed for that distinction.

   **Amend:** either preserve the original chunk-end rejection policy in R, or explicitly call R−G1 the **combined restart-and-policy-observation response**. If retaining per-piece checks, restrict a restart-only interpretation to cases where the policy audit establishes that the extra observations did not change the accepted forcing. Likewise, G−R measures the registered refresh intervention, including its spill and policy consequences.

   The ideal-mean-delay qualification and numerical-intervention limitation in §10-2 are otherwise appropriate. They do not eliminate this additional algorithmic confound.

3. **[P1] Prospective M2 conflicts with I0’s inherited frozen exemptions. This can fail G1’s identity gate despite identical numerical results.**

   Every arm now uses M2, but D80’s archived meter is M. The existing M2 path always adds a `no_solve` record. D0’s meter comparison does not exempt or normalize that field. [Prereg:246](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-19-W4b-2g-pond-wait-prereg.md:246), [prereg:279](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-19-W4b-2g-pond-wait-prereg.md:279), [driver:1037](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2d.py:1037), [driver:1062](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2d.py:1062).

   **RD-I0:** a log-only inspection found **zero converted terminal steps** in D80’s booked meter runs. Comparing the archived meter with an in-memory copy containing M2’s resulting zero-use `no_solve` summary, using the **same archived NPZ on both sides**, gives:

   - Identity: **false**.
   - Record mismatch: **`no_solve` only**.
   - Array mismatches: **zero**.

   **Amend:** freeze an exact M2-to-M identity normalization before implementation—for example, equivalence of verified zero-use M2 evidence with the historical field’s absence—while independently requiring the new M2 check to pass. Preserve equality of scientific arrays and existing scientific record fields. Do not broadly exempt terminal-step validity evidence.

   This is a new interaction introduced by §10, rather than an objection to adopting M2.

4. **[P2] Checkpoint compatibility and the unified option mapping remain underspecified.**

   §10-4 says checkpoints carry count/mode, reject another value, and preserve the m=1 schema. It does not explicitly define missing/malformed tags or how the unchanged legacy schema is interpreted. **RD-CK:** D80 has 81 checkpoints; the inspected M47 checkpoint has `handoff="same"` but neither new piece tag. [Prereg:231](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-19-W4b-2g-pond-wait-prereg.md:231).

   Specify a compatibility table: untagged legacy checkpoints mean the supported m=1 behavior; m>1 requires valid explicit tags; mismatched counts/modes and malformed tags are refused. Also specify how retained/discarded piece records and their indices behave in a resumed suffix. Existing `restore_from` deliberately starts with empty row history; carrying pressure and the native step alone does not define archive-history equivalence. [Host:895](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:895).

   The single host mechanism is the right direction. Freeze how legacy `restart_split=2` maps to it and reject inconsistent duplicate count/mode settings. The old §5 refusal involving `restart_split>1` is superseded where §10-4 permits the unified mechanism; it must not survive unchanged as a contradictory test expectation. [Prereg:114](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-19-W4b-2g-pond-wait-prereg.md:114), [prereg:235](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-19-W4b-2g-pond-wait-prereg.md:235).

5. **[P2] The unread table is substantially improved, but “from its own dependencies” is not a complete P1–P6 scoring contract.**

   The amendments correctly distinguish malformed input from insufficient eligible items, require affirmative I0/I1 evidence, separate I3 from I2, and define I4’s timer. The remaining ambiguity is how those states propagate into each prediction and into multi-arm conjunctions. [Prereg:270](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-19-W4b-2g-pond-wait-prereg.md:270).

   **Amend with a compact dependency table:**

   | Prediction | Required explicit rule |
   |---|---|
   | P1 | Distinguish a readable identity mismatch from missing identity evidence. |
   | P2 | Define aggregation across five arms, including a readable failure alongside an unread arm. |
   | P3/P4 | State the relevant validity prerequisites and require a readable, sufficiently populated OBS I2. |
   | P5 | Require completed, comparable stage timings and applicable conduct evidence; a terminated partial runtime cannot establish the cost prediction. |
   | P6 | Require valid G1/R2/R4 comparisons; specify the full OBS and dense populations and how the two controls combine. |

   Do not inherit the parent scorer unchanged: it maps gate `"fail"` directly to a prediction miss and scores cost from finite wall values without checking completion there. [Driver:354](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2d.py:354).

   The main decision can retain “not read” for failed/missing required gates or unread I2, and display “unscored—insufficient eligible items” separately. Make explicit whether every control statistic added inside I2 is required by “an I2 reading”; as currently written, that wording includes them.

6. **[P2] Add targeted tests for these amendment interactions; preserve the now-correct order.**

   The original §5 plus §10-8 is a strong coverage list: unequal recursive pieces, cap preservation, forcing, partial acceptance, spill chains, rejected evaluations, terminal steps, rollback, publication failures and independent arithmetic oracles are all registered. The explicit requirement for **both I0 and I1(G1)** before R2 is adequate. [Prereg:290](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-19-W4b-2g-pond-wait-prereg.md:290).

   Add, before implementation:

   - R held forcing with a later-piece pond deficit, and distinct G/R predictors under binding caps and spill.
   - An intermediate-only pressure trip and the exact net-flux predicate.
   - Prospective M2 against historical M with zero terminal conversions.
   - Legacy, missing, malformed and cross-mode/count checkpoints; resumed piece-record indexing.
   - The P1–P6 dependency table, including partial runtimes and mixed failure/unread states.
   - Remaining-allowance deadlines, including expiration during an active child.

   The last case matters because the reused parent driver currently refuses a launch when its **full arm cap** exceeds the remaining allowance; it does not implement §10-9’s smaller remaining-time deadline. This is a required adaptation, not a defect in the amended resource policy. [Driver:884](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2d.py:884).

7. **[P3] The refresh-mode mathematics and revised I2 are substantially sound.**

   For G, §10-3 now specifies consistent depth/rate units, recursive base-unit pieces, a nonnegative frozen coarse cap, fixed external forcing rates, the unscaled-request rim selection, combined withdrawal, checked per-piece read-back and correct aggregation. The first-start/last-end/terminal-rate distinctions and duration-weighted diagnostic rates address the earlier export problem. §10-4 supplies a defined no-arrival predictor, preserves M47’s iteration/debt rules, and closes the early-mutation rollback gap. [Prereg:193](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-19-W4b-2g-pond-wait-prereg.md:193), [prereg:218](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-19-W4b-2g-pond-wait-prereg.md:218).

   **RD-A:** D80 has 80 chunks, minimum duration **1,736 base units**, six odd durations and seven not divisible by four. The registered recursive construction handles those cases.

   I2’s identity `|G−Y|/|D80−Y| = |1−s|` is correct. The descriptive labels, wrong-direction/overshoot shares, signed quantiles and eligible/full-population discrepancies repair the original interpretation. The controls’ analogous readings are useful once findings 1–2 are settled.

   **RD-P2:** read-only reconstruction found complete D80/D160/D320 source parts and no comparison-parser problems, reproducing every registered eligible count:

   | Population | Full population | D80−D160 eligible | D80−D320 eligible |
   |---|---:|---:|---:|
   | OBS | 1,640 | 413 | 505 |
   | V_F rows | 60,819 | 23,760 | 29,857 |
   | V_F totals | 3,201 | 1,256 | 1,535 |
   | Depth rows | 60,819 | 26,381 | 32,224 |
   | Depth means | 3,201 | 1,375 | 1,713 |

   Freeze the promised canonical populations and budgets before any G/R run. These reproductions use the shared readers and are not independent physical validation. [Prereg:255](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-19-W4b-2g-pond-wait-prereg.md:255).

8. **[P3] Resources, conduct and the provenance corrections are adequate as amended.**

   The individual native caps total **1,380 minutes**, but the explicit **600-minute cumulative limit**, remaining-allowance deadline and active-child termination make that coherent. Meter caps total **105 minutes**, explicitly outside the native allowance. The inherited fresh-directory rules, locks, disk thresholds, process-group termination, hashes, pre-suite source freeze, stage manifest checks and sentinel discipline are sufficient requirements. [Prereg:302](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-19-W4b-2g-pond-wait-prereg.md:302).

   §10-1 also resolves the provenance overclaim. **RD-F2** reproduces D80’s **313** step-by-row sink deficits above \(10^{-10}\,\mathrm{m^3}\), totaling **0.2022699 L**, with no negative infiltration and cumulative infiltration covering cumulative sink demand to roundoff. That supports the amended net-supply statement, not water identity. [Prereg:155](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-19-W4b-2g-pond-wait-prereg.md:155).

   The obsolete causal wording and other conflicting statements above §10 are superseded by the explicit precedence rule. They are not additional blockers. The new substantive inconsistencies are the R-mode rules and the M2/I0 interaction identified above.

## Verification performed

- Confirmed repository HEAD **fed226f**.
- Read the complete amended registration and complete first-round review; inspected relevant parent preregistration and delivery-record sections.
- Inspected the relevant coupler, host, checkpoint, predictor, policy, read-back, export, recursive-schedule, deck-reader, meter, identity, comparison, scoring and execution-control code. Inspected existing test definitions; did not execute them.
- Ran repository-root **`.venv/bin/python -B`** read-only diagnostics:
  - **RD-A:** archived schedules and dry-out locations.
  - **RD-P2:** comparison reconstruction and full/eligible population counts.
  - **RD-F2/RD-RPATH:** D80 checkpoint/meter balances and the archived trajectory around the half boundary.
  - **RD-R2/RD-PRED/RD-POL:** scalar arithmetic and policy counterexamples.
  - **RD-I0:** log-only terminal-step inspection and an in-memory identity comparison using unchanged archived arrays.
  - **RD-CK/RD-H/RD-COST:** checkpoint metadata, document hash prefixes, historical walls and allowance arithmetic.
- Did not rehash the complete archive closure or independently validate the physical model.
- **No file was modified, created or deleted. No commit, build, ParFlow run, replay, meter, coupled run, test run or package stage was launched.**