# W4b-2k critical review — the host solver tolerance (landed)

**Reviewed:** 2026-11-03 at `ef0f65c`

**Sources:** the [landed record](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2k_host_tolerance__2026-11-03.md:1); the [registration](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-02-W4b-2k-host-tolerance-prereg.md:1), including governing §9 and deviation §8-1; the [untracked preregistration review](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2k_prereg_critical_review__2026-11-02.md:1); the specified commit history, [driver](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2k.py:1), [tests](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/tests/test_w4b2k.py:1), inherited readers and host/coupler implementation; all eleven `W4b2k_*.json` files, stage logs, coupled archives, native logs and replay/meter outputs under `/Users/arik/parflow-runs/w4b2k/`; the specified W4b-2h/W4b-2j comparators and their inherited bases; the scratch native-check script and preserved outputs; and local ParFlow source.

All new calculations and synthetic counterexamples below are **review diagnostics**. They do not amend registered thresholds, outcomes or prediction scores.

## Recommendation

**Accept with corrections.** The consequential registered results reproduce:

- L32 and L16: **local recovery**, with L16 narrowly inside its threshold.
- Localisation: L32 **localised**; L16 **not shown**.
- H16′, H32′ and J2′: **accepted**, with valid balance evidence.
- host′: **exceeds**; rn′, tol16 and tolJ2: **pass**.
- Balance claim 1: **supported**.
- C′: **H32′, provisional, tolerance untested**.
- Predictions: **13 hits, P9 and P11 misses**, none unscoreable.

The balance recovery is genuine in the archived numerical solutions. The host-screen exceedance is also genuine under the registered screen; neither endpoint matching nor the subsequent dump retry explains it away.

Corrections are needed to the individual-step wording, omitted or misleading diagnostic outputs, and several evidence-validity and deadline paths. Those code defects do not invalidate these complete archives, but they must be fixed and tested before the driver is reused as a dependable gate.

## 1. The registered numerical readings reproduce

**Priority: high.**

**Review diagnostic — local replay evidence:**

| Quantity | L32 | L16 |
|---|---:|---:|
| Replayed, metered, checked | 80/80 | 80/80 |
| D; exact clock; mapped histories; norm gate | Pass | Pass |
| Steps | 2,723 | 1,360 |
| Full-precision R0, L | −2.737437980082358 | −0.07244332508816659 |
| R_L, L | −0.009903320371225 | −0.007197278261398 |
| \|R_L/R0\| | 0.00361773324 | 0.09935046814 |
| State | Local recovery | Local recovery |
| Matched step tables | 80/80 | 80/80 |
| Newton iterations | 5,773 | 3,129 |
| One-iteration steps | 75 | 36 |
| Solver failure blocks | 0 | 0 |
| Maximum relative L2 discrepancy | 7.3704×10⁻⁹ | 2.8905×10⁻⁹ |
| Maximum reconstructed max-norm/tolerance | 0.997839866 | 0.990457241 |

The old meters reproduce the archived R0 values within \(8\times10^{-13}\) L. The actual replay inputs also match their archived source files byte for byte. The classifications use the full-precision thresholds, as required by [registration:402](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-02-W4b-2k-host-tolerance-prereg.md:402).

**Review diagnostic — coupled evidence:**

| Quantity | H16′ | H32′ | J2′ |
|---|---:|---:|---:|
| D: decks checked | 271 | 275 | 271 |
| Accepted steps | 1,360 | 2,723 | 1,360 |
| Accepted Newton iterations | 3,130 | 5,784 | 3,131 |
| One-iteration steps | 36 | 73 | 36 |
| Meter full residual at t_b, L | −0.007198899754 | −0.009551154132 | −0.007296598144 |
| A6 domain residual at t_b, L | −0.007198899817 | −0.009551154196 | −0.007296598194 |
| Maximum relative L2 discrepancy | 2.8905×10⁻⁹ | 8.5902×10⁻⁹ | 2.8905×10⁻⁹ |
| Maximum max-norm/tolerance | 0.994766152 | 0.985663796 | 0.994769117 |

For all three runs:

- A1, A2 and A4–A9 pass. A3 and A10 remain descriptive.
- All eight endpoints are readable; no flags or rung-2 chunks occur.
- All 80 booked chunks are at rung 0.
- M40 reconciles 3,040 records; strict M43 passes all 80 chunks.
- All 80 meter replays have exactly matching final pressures, matching step tables and reconciled KINSOL histories.
- Recomputed meter quantities, identity checks and norm records match the archived records.
- The 817 native evaluation logs across the three run directories contain no solver failures.

The first coupled deck differs from its twin only in `ResidualTol`; the inspected run-control fields differ only in `host_tol_factor`. H32′ has the registered single booked dump retry, `c0076r3a0d1`.

**Review diagnostic — screens on all 1,640 frozen keys:**

| Screen | State | Maximum \|d\|/b | Above b/3 | Above b/6 |
|---|---|---:|---:|---:|
| host′ | Exceeds | 0.5585006733 | 37 | 123 |
| rn′ | Pass | 0.2398779244 | 0 | 28 |
| tol16 | Pass | 0.01101865683 | 0 | 0 |
| tolJ2 | Pass | 0.01101857816 | 0 | 0 |

Acceptance, OBS items and event outputs reproduce after JSON normalisation. The record’s 22/35/22 OBS exceptions are correct: H32′ adds `V_F` rows 6–18 at 0.166656 d to the common 22-item set.

**Action:** Retain these outcomes. Continue to identify A3/A10 as descriptive and distinguish acceptance from agreement with W‴.

## 2. Claim 1 is supported; passing the meter or stopping norm alone would not establish it

**Priority: high.**

The recovery is supported by several distinct checks, not by treating a successful nonlinear solve as a conservation guarantee.

D establishes the intended deck intervention. M-I1 establishes replay identity at unchanged tolerance. M-I2 reconciles the meter with the host ledger. The norm gate checks reconstruction of the solver residual and the actual stopping criterion. None alone requires a small accumulated domain balance. An identity meter can faithfully reproduce a badly balanced run; H32 at ×0.01 is precisely that example.

Likewise, a cellwise stopping threshold does not directly bound the accumulated domain residual at A6’s scale. **Review diagnostic:** the crude bound from 11,520 cells, 2,723 steps and a per-cell tolerance of \(10^{-9}\) m³ is approximately **31.37 L**, far above A6’s 2/3 L threshold. This is a worst-case illustration, not an estimate of the observed error.

Here the additional balance checks pass. H32′’s meter residual agrees with its independently assembled A6 domain residual to approximately \(6.4\times10^{-11}\) L, and A6 passes at every endpoint. Its terminal residual is 0.003489085 of \|R0\|. Specific storage is included.

R_L and R_H are comparable as balances evaluated under the same intervention, but they are different objects:

- R_L sums 80 independently restarted local trajectories, each using the old archived start and forcing.
- R_H is the balance of the new coupled trajectory, including changed states and feedback between chunks.

Their agreement supports local and coupled recovery. Their difference is not an isolated measurement of feedback error, and the replay endpoints cannot be assembled into one continuous tighter-tolerance solution.

The replay print changes also deserve a qualified answer. Positive `DumpInterval` can alter a native time step; −1 selects output by iteration count instead. This is explicit in [solver_richards.c:3133](/Users/arik/parflow/src/pfsimulator/parflow_lib/solver_richards.c:3133). Therefore output changes cannot be declared universally passive. For these archives, however, unchanged-tolerance meters reproduce the booked pressures and histories, all L step tables match, and the coupled recovery occurs in ordinary coupled runs as well. There is no evidence that printing manufactured the recovery.

The mechanism limitation in [record:58](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2k_host_tolerance__2026-11-03.md:58) is appropriate: this does not identify a second Newton iteration as the remedy or separate that explanation from effective absolute tolerance per unit time.

**Action:** Retain “the tolerance intervention supports balance recovery.” Do not promote it to a proof of the iteration mechanism, solution accuracy or convergence.

## 3. L32 is localised by the registered rule, but “the steps shrink one by one” is false literally

**Priority: medium.**

The cohort is correctly taken from the ×0.01 archive. Every chunk matches, and the registered screens reproduce.

**Review diagnostic:**

| Localisation quantity | L32 | L16 |
|---|---:|---:|
| Old cohort size | 2,006 | 111 |
| Matched coverage of old cohort Σ\|r\| | 1.0 | 1.0 |
| Old cohort Σ\|r\|, L | 2.781028099 | 0.058035134 |
| New cohort Σ\|r\|, L | 0.007922097 | 0.001810625 |
| Reduction factor | 351.047 | 32.053 |
| Cohort share of signed change | 0.997677143 | 0.846503400 |
| Registered result | Localised | Not shown |

The large reduction in Σ\|r\| establishes that the small new signed total is not merely cancellation between large positive and negative step balances. It does **not** establish a decrease on every paired step.

**Review diagnostic — individual paired cohort balances:**

- L32: **1,940 decrease in absolute magnitude, 20 increase, 46 are unchanged**.
- L32: **75 do not decrease tenfold**.
- The largest absolute increase is approximately \(6.89\times10^{-6}\) L.
- L16: 83 decrease and 28 are unchanged.

Thus [record:44](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2k_host_tolerance__2026-11-03.md:44) overstates what both the aggregate criterion and the actual data show. The same overstatement appears in the registration and [localise:605](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2k.py:605).

Pairing replayed step s with archived step s is meaningful as a comparison of the same time interval in two forced chunk experiments. It is not a comparison at identical evolving states: after the first step, the replay trajectory can differ. Localisation therefore assigns the intervention’s balance reduction to positions on the original time grid and cohort; it does not isolate each step’s direct Newton-iteration effect.

The 99.8% figure is a share of **signed net change**, as implemented at [w4b2k.py:634](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2k.py:634). It is not a fraction of independently identified error mechanisms.

L16 is reported correctly. Its failure of the 90% attribution screen does not contradict its local recovery. **Review diagnostic:** its recovery threshold is 0.007244332509 L; the margin is only **0.000047054247 L**, about 0.0471 mL. This is a real narrow margin, not a rounding-induced classification.

**Action:** Replace “the steps shrink one by one” with “the original cohort’s aggregate absolute step balance shrinks strongly; the reduction is not explained by cancellation between step balances.” Preserve both registered localisation states.

## 4. The endpoint exceedance is valid, and the archive already locates a preceding capture/delivery difference

**Priority: high.**

The registered rule is any eligible key above b/3. All 37 exceedances being at one endpoint does not turn “exceeds” into “pass.” They comprise the stated 17 `V_F` items and 20 depth items. These are correlated observables, not 37 independent confirmations, but the registered screen still applies.

The reader selects an existing chunk boundary; it does not interpolate an endpoint state. H16′ and H32′ have identical time arrays. **Review diagnostic:** endpoint matching errors are at most \(1.7\times10^{-16}\) d, versus the reader’s \(10^{-9}\) d matching tolerance. See [w4b2r.py:812](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2r.py:812) and [w4b2a.py:904](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2a.py:904).

The chunk-76 dump retry also cannot cause the state at 0.29165 d: **chunk 76 starts there**. The discrepant endpoint ends chunk 75.

**Review diagnostic — row-8 depth difference on matching archived M43 times**, normalised throughout by that row’s b at the registered 0.29165 d endpoint:

| Time, d | (H32′ − H16′)/b |
|---:|---:|
| 0.274883000 | −0.003352 |
| 0.279074750 | +0.140695 |
| 0.283266500 | +0.279654 |
| 0.285362375 | +0.349255 |
| 0.289554125 | +0.488696 |
| 0.291650000 | +0.558501 |

These are diagnostic intermediate samples, not additional registered screens. They show growth across the preceding chunk, rather than an isolated endpoint-reader spike.

The books locate a concrete pathway:

- Rain ends at 0.249984 d.
- In chunk 74, 0.254050–0.274883 d, both arms report 19 dry-out sump cells.
- That chunk’s retained capture is **0.328883419 L at /16** and **0.436900235 L at /32**.
- Those amounts are delivered in chunk 75.
- Chunk 75’s integrated wet/dry exchange is **8.774023383 L** and **8.788512539 L**, respectively; outlet volume is zero in both.

**Review diagnostic:** the extra delivery is 0.108016816 L, partly offset by 0.014489156 L of extra exchange. Including the small initial storage difference leaves the observed endpoint storage difference of approximately **0.0930551 L**.

The capture/readback and delayed delivery are part of the implemented coupling path; see [coupler.py:1584](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1584) and [coupler.py:1683](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1683).

This does not yet identify why the host cap changes capture—state evolution, drying timing and the sampled interface response remain possible contributors. Such sensitivity is part of the registered host-control response. It is not grounds for deleting the endpoint.

**Action:** Retain “host′ exceeds.” Focus the proposed window diagnostic on chunks 73–75, capture formation, pending delivery and interface states. Do not attribute this endpoint to the later dump retry.

## 5. The tolerance screens are plausible and narrow; the descriptive endpoint table needs one wording refinement

**Priority: medium.**

The nearly identical tol16 and tolJ2 maxima are real:

- tol16: 0.0110186568259 b.
- tolJ2: 0.0110185781608 b.
- Both occur at depth row 18, 0.166656 d.

Both configurations use host /16, identical first host decks and the same tolerance intervention. A similar dominant host-tolerance response is plausible. The values are not suspicious duplicates: their underlying differences are distinct, and the readers reproduce them.

**Review diagnostic:** over all 1,640 keys, the largest normalised difference between the two tolerance responses,
\[
|(J2′-J2)-(H16′-H16)|/b,
\]
is approximately **2.44×10⁻⁵**. This supports the statement that the **combined** radial/network screen changes very little under this tolerance intervention.

It does not establish that radial and network errors are individually small; the screen changes them together. Nor does 0.01102 b bound the remaining error at ×0.001. The defensible statement is an observed finite sensitivity from ×0.01 to ×0.001, on these configurations, keys and schedule.

At H32′, no accepted tolerance pair exists. The descriptive H32′ − H32 response reaches **1.632898645 b**, with 105 items above b/3. That cannot inherit the /16 tolerance bound.

The descriptive endpoint table in [record:160](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2k_host_tolerance__2026-11-03.md:160) is appropriate because it identifies the H32 acceptance override and gates nothing. **Review diagnostic:** ratios of the old and new endpoint maxima are **8.016, 9.880 and 10.629** at 0.166656, 0.20832 and 0.249984 d. Thus “about 8–11” is correct for those three maxima. It is not a uniform reduction for every item or every time in that interval, and it does not identify the balance residual as an additive correction to OBS values.

**Action:** Say “the maximum normalised host-cap difference at the three listed endpoints falls by about 8–11.” Use “about 0.01102 b” for the tolerance sensitivity, and “combined radial/network response changes very little,” rather than an unqualified “unchanged.”

## 6. H32′ is the correct provisional candidate, with substantial qualifications still attached

**Priority: medium.**

The candidate table is applied correctly. Both screens are complete, V holds on all three participating arms, and `(host′ exceeds, rn′ passes)` selects H32′. See [candidate_p:729](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2k.py:729).

The endpoint concentration does not authorise a different table row. Conversely, selecting H32′ establishes neither:

- host settlement at /32;
- combined radial/network smallness at /32;
- tolerance adequacy at H32′;
- joint confirmation;
- convergence or qualification of another coupling schedule.

The record explicitly preserves these limitations. The /16 radial/network result cannot silently be transported to /32. H32′’s acceptance and 35 OBS exceptions also address different questions: acceptance does not make W‴ agreement an accuracy certificate.

**Action:** Retain “H32′, provisional, tolerance untested” wherever the candidate is handed forward. Do not shorten it to “qualified /32 settings.”

## 7. All 15 prediction scores are correct; the narrow margins are adequately disclosed

**Priority: medium.**

**Review diagnostic:** recomputing `score_predictions` reproduces every archived clause and score.

| Prediction | Score | Decisive evidence |
|---|---|---|
| P1 | Hit | First archived B passes |
| P2 | Hit | L32 local recovery; \|R_L\| < 0.10 L |
| P3 | Hit | L16 local recovery |
| P4 | Hit | 160 matched tables; both one-iteration shares <10% |
| P5 | Hit | All three complete and accepted; flags/rungs/M40/M43/D satisfy clauses |
| P6 | Hit | 1,360/2,723/1,360 steps; H32′ retry at chunk 76 |
| P7 | Hit | 3,130/5,784/3,131 Newton iterations |
| P8 | Hit | Both tolerance screens pass and remain below 0.2 b |
| P9 | **Miss** | host′ exceeds; the eight-row band clause passes |
| P10 | Hit | rn′ passes; maximum <0.3 b |
| P11 | **Miss** | C′ is H32′; tol16 passes |
| P12a | Hit | Balance reading supported |
| P12b | Hit | \|R_H\| <0.10 L |
| P12c | Hit | H32′ one-iteration share 2.6809% |
| P13 | Hit | All event-record requirements satisfied |

The scorer correctly preserves a known miss when another clause is unread and distinguishes failed acceptance from absent evidence. Its landed use is sound.

The record explicitly calls out L16’s 0.0994 ratio and H16′’s count of 3,130 against 3,100. Those are adequate disclosures. They should remain visible; the hit count is not evidence that the underlying numerical mechanism was predicted accurately.

For P13, each arm has **57 observed pairs within budget and 23 records without two observed event times**, with no censoring change and all 15 named depletions within. At event budget b/3, the record’s 42/15/23 versus 57/0/23 counts reproduce.

**Action:** Preserve all scores. Explain “every event record within” as shorthand for the registered censoring-and-budget rule, not 80 measured timing differences. See [event_status:288](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2h.py:288).

## 8. The reporting omissions extend beyond the empty H32′ − H32 output

**Priority: medium.**

The disclosed empty report is real: [stage_E:1297](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2k.py:1297) calls a reader that excludes unaccepted H32. The record’s post-hoc reconstruction is algebraically valid:
\[
H32′-H32=(H32′-H16′)+(H16′-H16)-(H32-H16).
\]
I reproduced its maximum and 105 exceedances. This is a reporting defect, not a defect in a registered screen.

Two additional omissions belong in §7:

1. **The registered cumulative local balances at the eight endpoints are absent from EL’s localisation output.** They are computable from the meters, but [localise:651](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2k.py:651) does not report them despite [registration:476](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-02-W4b-2k-host-tolerance-prereg.md:476).

2. **H32′’s cohort `c_abs` fields are misleading zeros.** `_attribution` passes empty arrays for the one-iteration and complementary cohorts at [w4b2k.py:1234](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2k.py:1234).  
   **Review diagnostic:** their actual summed absolute cell closures are **0.009070124567 L** and **0.003806454235 L**, respectively, rather than zero. The reported all-step `c_abs`, signed balances and Σ\|r\| are correct.

The latter fields must not imply that cell residuals vanish. Σ\|r\| and Σ`c_abs` are different quantities.

**Action:** Add these omissions and the individual-step wording error to §7. Supply an explicitly descriptive supplement with the missing endpoint balances and corrected attribution fields, preserving the original immutable stage JSONs.

## 9. The new validity gates work on these archives but accept malformed evidence in untested paths

**Priority: high before reuse.**

The main implementation choices are correct for this result:

- `_arm_record`, `_as_j` and `_arm_run` preserve the twin construction.
- The coupled and replay D checks implement their registered comparisons.
- Successful KINSOL blocks map to accepted rows in order; failure counts are checked against the reconstructed clock.
- Positive failure codes and `%g` tolerance comparison follow the pre-build deviation.
- `chunk_norms` applies history, tolerance, clock, coverage and finiteness checks before numerical comparisons.
- `logs_equal`, the screens and clause-level scoring behave correctly on the complete archive.

There are nevertheless reproducible gaps.

**Review diagnostic — in-memory counterexamples:**

| Input defect | Current result |
|---|---|
| Success block with printed return 1 but missing final statistics | Norm gate passes |
| Successful block with NaN initial norm and finite final norm | Norm gate passes |
| Matched failure block with NaN norms before a valid success | Norm gate passes |
| Eighty copies of one otherwise valid replay chunk record | `replay_valid` returns valid |
| Coupled meter containing passing summaries and `n=80`, but no chunk records or explicit metered count | `coupled_valid` returns valid |
| Valid L32 JSON, but only chunk 0 available to `_set_reading` through the meter mapping | V remains true; state becomes “local recovery” from the partial sum |

The history issues arise because [history:241](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2k.py:241) does not require final statistics for a printed successful return, and finiteness at [w4b2k.py:318](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2k.py:318) checks successful final norms rather than every printed norm required by the registration.

The coverage issues arise because the predicates trust counts and summaries, while [_set_reading:1043](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2k.py:1043) silently skips missing meter entries without invalidating V. `localise` also excludes missing old chunks from its coverage denominator, so incomplete old evidence can overstate coverage.

These are not explanations of the landed result: I verified distinct, complete coverage and rebuilt the relevant quantities. They are failures of the promised behaviour on missing or malformed evidence.

**Action:** Require unique expected chunk identities, complete finite meter arrays with matching step lengths, consistent per-chunk summaries, complete solver statistics and the registered norm finiteness checks. Missing old cohort evidence must reduce availability rather than disappear from the denominator. Add tests for the demonstrated cases before reuse.

## 10. The process-group kill is useful, but the aggregate deadline is not fully enforced

**Priority: high before reuse.**

`run_child` uses a new session and kills the process group on timeout, addressing the inherited shell-only kill problem. The ordinary timeout path is substantially improved.

The complete stage deadline remains porous:

- `replay_set` computes remaining time **before** staging files and checking the deck, then launches using that stale allowance.
- Metering and norm work proceed without another deadline check.
- No final deadline check detects expiry during the last chunk’s metering.
- If the overall L deadline is reached in L16 after L32 completes, EL can still authorise coupled launches from L32’s valid state, contrary to the registered whole-L deadline stop.

See [replay_set:489](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2k.py:489), [stage_L:1006](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2k.py:1006), [stage_EL:1097](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2k.py:1097), and [registration:510](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-02-W4b-2k-host-tolerance-prereg.md:510).

**Review diagnostic:** with all filesystem mutations and child execution replaced by in-memory fakes, a deadline of 1 s permitted a child to start at 2 s, finish metering at 3 s and return `deadline_hit=False`. A separate synthetic L record marked incomplete by an L16 deadline produced `EL.launch=True`.

U10 checks the intended child timeout and loop-entry behaviour but misses these paths. No deadline was approached in the landed runs: L took 124 s against 1,800 s, and meters took 45–69 s against 900 s.

**Action:** Recompute remaining time immediately before launch; check and record expiry after metering and at stage completion; propagate the whole-L deadline into launch eligibility. If a hard cap includes in-process meter work, make that work interruptible or explicitly register its permitted overrun. Extend U10 accordingly.

## 11. Conduct and provenance are consistent with the record, with limited proof for the scratch kill check

**Priority: low.**

The eight formal launch records—B, L, three coupled runs and three meters—contain AC readings before and after, no battery deviation, launch revision `7e8adb1`, clean run-path status and the same executable hash. The current executable reproduces that hash:

`546cca54e4529564b2cd140ca707d773e681678f773f63701504425433e18faa`

Commit order supports registration → governing amendment → failure-code deviation → tests → implementation → launch notes → runs → landed record. The U5 correction changes the mislabeled fixture as disclosed. No numerical code changed between the launch revision and `ef0f65c`.

All inspected `moved_aside` fields are null; stage logs and file timestamps are consistent with fresh directories and one recorded execution per stage. This supports the conduct account, although current files cannot independently prove every historical write operation.

The concurrency and J2′ meter delay are accurately reported. J2′ ends around 10:11:23; its meter starts at 10:28:50. The delay affects elapsed workflow time, not the archived result. The old and new durations must not be treated as controlled performance comparisons.

The [scratch native-check script](/private/tmp/claude-501/-Users-arik-github-PIDS/e4a3e4a7-70c6-4d74-8db1-5f41914f4430/scratchpad/w4b2k_native_smoke.py:1) stages one unchanged-tolerance H32 chunk and then a timeout case. Its preserved successful output independently passes completion, deck and step-table checks and matches all 33 KINSOL blocks. Its files precede B.

The historical rc −9, 0.73 s duration and absence of surviving MPI processes are not established by the preserved solver files alone. I did not rerun that experiment. The scratch check is a disclosed infrastructure check authorised separately; it is not an extra numerical arm or a reason to change prediction scoring.

**Action:** Preserve the conduct account and timing caveats. Future launcher checks should retain a small result record containing power, command, elapsed time, return code and process checks.

## 12. Next: finish the archive window diagnostic, check tolerance at H32′, then perform joint confirmation

**Priority: high.**

The three proposed next steps answer different questions. The useful order is:

1. **Finish the archive-only window diagnostic first.** The existing data already narrow the endpoint response to the drying/capture/delivery sequence. Examine per-row capture, pending volumes, host states and exchange across chunks 73–75. Keep these exploratory readings separate from the frozen screens.

2. **Run the registered next tolerance pair at H32’s settings:** `(1/128, /32, 40)` at ×0.0001 against accepted H32′ at ×0.001. This addresses the selected candidate’s untested tolerance sensitivity.

3. **Then run K′**, `(1/256, /64, 80)`, against H32′ at a common tolerance chosen by the preceding result. If the ×0.001 tolerance screen passes, K′ at ×0.001 preserves the current comparison framework. K′ still needs an inner tolerance check at its own finer host cap before that configuration is relied upon.

If the H32 tolerance screen exceeds, do not quietly compare a ×0.0001 K with ×0.001 H32′. Register the required common-tolerance arms or retain the old package as provisional. Re-establishing the candidate table at ×0.0001 requires the corresponding H16 and J2 configurations at that tolerance; it cannot be inferred from the old triad.

The next registration should require:

- Corrected validity and deadline paths, tested before numerical launches.
- Unchanged schedule, physics, executable and other controls within each intended comparison.
- D, complete distinct meter coverage, replay identity, mapped histories and reconstructed stopping norms.
- A1–A10 with their existing roles, all endpoint A6 checks, rung rule, M40 and strict M43.
- The same 1,640 keys, budgets and incomplete/exceeds/pass semantics; explicit signed comparisons and carried exception sets.
- Both terminal and endpoint residuals, full step/iteration/retry accounting, and event resolution/censoring checks.
- A predeclared tolerance comparison at the finest intended setting. Acceptance alone cannot establish tolerance adequacy.
- Explicit language that a joint K′ pass tests the combined perturbation; it does not separately prove each component settled or exclude cancellation.

For interpretability, preserve the original H16′, H32′, J2′ and ×0.01 archives and names. Report new comparisons directly and keep H32’s ×0.01 values descriptive. If both tolerance levels are available for K and H32, report the difference between their joint-refinement responses as an interaction diagnostic.

Costs remain estimates. The relevant observations are approximately 20.6 minutes for H32′ and 29.6 minutes for J2′ under mixed concurrency, plus roughly one minute per meter. Neither measures the cost of ×0.0001 or host /64. Register separate arm caps, meter deadlines and concurrency assumptions; do not promise the new package will cost the same as W4b-2k. The later coupling package still needs its own finest-schedule inner check and restart diagnostic.

**Action:** Adopt this sequence. Keep window explanation, tolerance qualification and joint confirmation as separate decisions.

## Verification performed

- Confirmed HEAD `ef0f65c` and inspected the specified registration/build history and U5 correction.
- Read all eleven W4b-2k stage JSONs and stage logs, the specified comparators, inherited readers and relevant native/coupler source.
- Reconstructed stopping norms for **all 400 new replay/meter chunks, covering 9,526 accepted native steps**.
- Rechecked replay decks, L input-file identity, clocks, histories, step-table matching, meter arrays, coupled meter identities and ledger reconciliation.
- Recomputed L states, localisation, coupled acceptance, M40, strict M43, four screens, candidate, balance reading, event readings and all 15 prediction scores.
- Checked all 817 coupled native evaluation logs for solver failures.
- Reproduced the descriptive endpoint maxima and H32′ − H32 reconstruction.
- Calculated the individual-step localisation and pre-0.292 d window diagnostics reported above.
- Invoked the seven existing pure test functions U2, U3, U4, U5, U8, U9 and U11 in memory: **all passed**. Read the remaining tests and the archived B result of **45 passed**; did not rerun the file-writing full suite.
- Exercised the reported malformed-evidence and deadline counterexamples entirely in memory.
- Inspected, but did not execute, the scratch native check.
- **No file was modified, created or deleted; no commit was made; no ParFlow, replay solver or coupled run was launched.**