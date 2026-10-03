# W4b-1e stage A — the capture-timing experiment on prescribed histories (2026-10-03)

**Prereg:** `docs/plans/2026-10-02-W4b-1e-capture-timing-prereg.md` (amended §8 before the build; §7 deviations 1–4
logged before the gates they affect). **Build:** commit `20f89d6` (M21 `Coupler(prescribed=)`, `w4b_ladder.coupler_for`,
driver `parflow/cases/w4b1e_timing.py`, tests `network/tests/test_w4b1e_timing.py`). **Archive:** `~/parflow-runs/w4b1e/`
(`W4b1e_gates.json`, `A0_<level>.json`, `A1_<tag>.json`, one run directory per tag). Every number below is read from
`W4b1e_gates.json` or the per-tag JSON unless named otherwise. Volumes in L (1 L = 1e-3 m³).

## 0. Verdict

| gate | result |
|---|---|
| A0-a (identity of the registered path) | **PASS** at L1, L2, L4: every contracted field of the re-runs equals the W4b-1d archive to the bit (the coupler ledger's 29 keys, the host ledger but `wall_s`, the 41 arrays, the JSON fields; the keys added since W4b-1d present at their required values; L4's one dump near-miss reproduced) |
| A0-b (the archive's capture identity) | **PASS** at L1, L2, L4: max \|capture_k − delivered_k+1\| 1.1e-19 / 5.4e-20 / 2.7e-20 m³; the last capture = the ledger's pending exactly; every delivered rate = the capture over its dt to the bit. Schedules: diff(times) ≠ dt on 250 / 497 / 995 chunks by ≤ 5.33e-17 / 4.51e-17 / 3.49e-17 d (§8-4 reproduced) |
| A1-a (construction) | **PASS**: the delivered inflow series and the clock bit-equal; E_s 65.227 vs 65.239 L (−0.0117 L, 0.018 %) at L1, 86.754 vs 86.756 L (−0.0023 L, 0.003 %) at L4. **Floor ε = 0.0117 L**; no flag companion raised it (δ_flag ≤ 4.9e-4 L) |
| A1-b (the books) | **FAIL as registered** on the network-closure clause in 23 of the 24 runs (the 15 registered, 6 flag companions and 3 midpoint decision runs; only `HL1_SL1_lag` within; \|residual\| 1.03e-9 – 4.59e-9 m³ against 1e-9 m³). Every miss is ≤ 2 × the registered coupled path's own closure on the same schedule (6.5e-10 / 1.5e-9 / 3.0e-9 m³ at L1 / L2 / L4, §7 deviation 4), labelled "the solver's closure". Every exact-accounting clause passes on every run: the prescribed capture conserved to ≤ 8.0e-15 m³, the phase identities to ≤ 2.2e-16 m³, no negative inflow, the representation checks (overlap conservation ≤ 2.4e-15 m³, no Ψ out of range) |
| A1-c (the decision reading) | **"other"** — registered and determinative readings agree, no clause within ε; the midpoint-Ψ decision set agrees ("other"). Read under §7 deviation 4(d), labelled "A1-b missed on the network-closure clause at the solver's tolerance" |
| registered prediction ("history dependence", formerly "throughput") | **not held**: the lag drift d1 = 3.857 L exceeds its ceiling 0.25 d1_c = 3.286 L (margin −0.571 L, 49 ε) |

**What the run set shows, on these prescribed histories (the limitation of §8-1 applies to all of it):**

1. **The one-chunk lag is a first-order timing error, and a same-chunk handoff removes it.** On the L4 history the storm
   wet exchange under the same-chunk handoff is 88.710 / 88.710 / 88.724 L on the L1 / L2 / L4 schedules (the L1 history:
   72.443 / 72.509 / 72.492 L). Under the lag it is 80.887 / 84.744 / 86.754 L (65.227 / 68.936 / 70.747 L). The gap
   same − lag halves with every halving of the chunk: 7.823 / 3.966 / 1.970 L (7.216 / 3.572 / 1.745 L).
2. **The direct lag effect is about a quarter of the coupled drift.** From the L1 to the L4 schedule the lag drift is
   5.867 L on the L4 history and 5.520 L on the L1 history: 27 % and 26 % of the coupled 21.517 L.
3. **The history effect is about three quarters, and it is not mainly pressure.** At S = L4 the history effect
   E(H = L4) − E(H = L1) is 16.007 L under lag and 16.231 L under the same handoff. Check: 5.520 + 16.007 = 21.527 L
   against the coupled 21.517 L. The crossed cases split it into the capture history **+30.990 L** and the pressure
   history **−15.224 L**, interaction −0.240 L. Two large parts of opposite sign: "mixed".
4. **M20 is not built.** The reading is not "delivery timing". A same-chunk handoff alone would remove about a quarter of
   the drift on these histories. The larger part is the chunk dependence of the capture history itself: 1015.148 /
   1220.939 / 1373.118 L captured during the storm at L1 / L2 / L4 (§0 of the prereg; +36 %). That capture was still
   +152 L (+12 %) between the two finest levels.

**Limitation, verbatim from §8-1.** This isolated test holds C and Ψ fixed, removing the feedback paths through which the
lag could change them in the coupled system (the network's volume sets the drain cap and so the capture; the wall
exchange moves the host pressures). A feedback-mediated timing effect is not excluded under any reading. The capture
law remains a candidate, not an identified cause. Across schedules the Ψ averaging, the capture's piecewise-constant
representation, the network's dt / substeps and the sub-models' step cap also change. The lag / same pair at a fixed
schedule is the direct handoff comparison. A1-b's conservation is not evidence of convergence.

**Corrections 2026-10-03 (the Codex review of stage A, §7).** The gates, the reading "other" and the prediction's miss
stand. Five statements above overreach the evidence and are narrowed; the originals are kept above.

1. Finding 1's "a same-chunk handoff removes it" holds under the dt-weighted mean Ψ only. Under the midpoint Ψ the
   same-chunk storm wet exchange on the L4 history is 88.178 / 88.043 / 88.724 L on the L1 / L2 / L4 schedules: a
   0.681 L span (§2). That is still far below the lag's 5.867 L, but the claim depends on the representation. ε =
   0.0117 L is the decision floor A1-a measured. It is not a bound on all numerical error or on the crossed-history
   effects.
2. Findings 2–3's quarter / three-quarter split is a conditional decomposition along one path, not a causal
   attribution. 5.520 + 16.007 = 21.527 L moves along the schedule at the L1 history, then along the history at the
   L4 schedule; the other order gives 15.660 + 5.867 L (73 % / 27 %). Both reconstruct the endpoint difference.
   Neither says what a coupled same-chunk solve would remove: such a solve would change the histories, which the
   lagged coupled model generated through its capacity cap, axial routing, overflow, host response and lag feedback.
   Neither shows that the rest originates in the intake law.
3. "It is not mainly pressure" (finding 3's heading) is withdrawn. With the registered definitions both contrasts sit
   at the high-history corner, so Δ_H = Δ_C + Δ_Ψ − I = 30.990 − 15.224 + 0.240 = 16.007 L. The pressure contrast
   offsets 49 % of the capture contrast, and its magnitude is 95 % of the joint effect. The reading is "mixed, with
   opposing contributions". It is no reason to defer the pressure and geometry work the loam sign needs.
4. Finding 4's "the larger part is the chunk dependence of the capture history itself" reads the gross capture as if
   it were retained water. It is not: 94 % of its increase returns to the host (§4's correction).
5. The A1-b row's 1.03e-9 – 4.59e-9 m³ is the range of the 23 misses; over all 24 runs the range is 4.93e-10 –
   4.59e-9 m³, and each miss is ≤ 1.67 × the registered path's closure on its schedule. The label "the solver's
   closure" is a comparison rule: the residuals are consistent in scale with the baseline numerical closure. It is
   not an experiment showing that the Newton tolerance causes them; the solver also clips at 0 and V_max and handles
   active sets. Deviation 4 was written after the A1 runs had begun and before A1-b was evaluated, with what had been
   seen disclosed. It was committed with the landing, so that order rests on this session's account, not on a
   committed timestamp. It is a transparent exploratory allowance, not an untouched prospective gate. A1-b stays FAIL.

## 1. A0 — the registered path re-run with the iterate archive

| level | chunks | interface iterates archived | flagged | coupled wall [s] | resid / rain |
|---|---|---|---|---|---|
| L1 | 252 | 510 | 0 | 317 | −1.19e-4 |
| L2 | 499 | 855 | 0 | 519 | −4.91e-4 |
| L4 | 997 | 1591 | 0 | 900 | −2.68e-4 |

The iterate counts equal W4b-1d's own feedback evaluations. Wall times are awake time (`time.perf_counter`, macOS's
monotonic clock, stops during system sleep). Three lanes ran with Spotlight indexing the run directories. The Mac
idle-slept four times during A0 (1004–1019 s gaps, simultaneous on all three lanes); runs were then held with
`caffeinate -s -i`. The computation is deterministic, so this affects elapsed time only. A0-a's contract followed
§8-4 and §7 deviation 1 (L1 / L2 carry `dump_retries` = 0 and `dump_near_misses` = [] on the re-run, the W4b-1d L1 / L2
archives having predated those fields).

## 2. A1 — the run set and its readings

Each run: M21 on the coupled construction (FEEDBACK_1D with host=False, on_limit "flag"), the target level's archived dt
as the forced schedule, empty chain at t = 0 → 0.9 d. The sub-models' t = 0 state equals the coupled run's
(max |ΔΨ0| = 0 on every run). Paths: "self" = the records' own values; "overlap" = the §2.1 representation.

| tag | C / Ψ path | E_s | E_rec | E_s / delivered | storm captured | storm delivered | pending at rain-off | storm return | recession drawdown | storm flags |
|---|---|---|---|---|---|---|---|---|---|---|
| HL1_SL1_lag | self / self | 65.227 | 4.245 | 0.0645 | 1015.148 | 1011.819 | 3.329 | 740.4 | 9.264 | 0 |
| HL1_SL1_same | self / self | 72.443 | 3.908 | 0.0714 | 1015.148 | 1015.148 | 0 | 736.9 | 8.901 | 0 |
| HL1_SL2_lag | overlap | 68.936 | 4.061 | 0.0680 | 1015.148 | 1013.172 | 1.976 | 738.5 | 8.939 | 2 |
| HL1_SL2_same | overlap | 72.509 | 3.827 | 0.0714 | 1015.148 | 1015.148 | 0 | 736.9 | 8.861 | 2 |
| HL1_SL4_lag | overlap | 70.747 | 3.872 | 0.0697 | 1015.148 | 1015.094 | 0.054 | 737.6 | 9.846 | 0 |
| HL1_SL4_same | overlap | 72.492 | 3.778 | 0.0714 | 1015.148 | 1015.148 | 0 | 736.9 | 8.873 | 0 |
| HL4_SL1_lag | overlap | 80.887 | 4.644 | 0.0591 | 1373.118 | 1368.429 | 4.689 | 1079.1 | 11.629 | 0 |
| HL4_SL1_same | overlap | 88.710 | 4.071 | 0.0646 | 1373.118 | 1373.118 | 0 | 1076.7 | 11.024 | 0 |
| HL4_SL2_lag | overlap | 84.744 | 4.295 | 0.0619 | 1373.118 | 1370.126 | 2.992 | 1077.8 | 10.896 | 1 |
| HL4_SL2_same | overlap | 88.710 | 3.993 | 0.0646 | 1373.118 | 1373.118 | 0 | 1076.6 | 11.057 | 1 |
| HL4_SL4_lag | self / self | 86.754 | 4.096 | 0.0632 | 1373.118 | 1372.536 | 0.582 | 1077.1 | 11.932 | 0 |
| HL4_SL4_same | self / self | 88.724 | 3.964 | 0.0646 | 1373.118 | 1373.118 | 0 | 1076.6 | 11.093 | 0 |
| CL1_PL4_SL4_lag | overlap / self | 55.764 | 4.256 | 0.0549 | 1015.148 | 1015.094 | 0.054 | 752.5 | 10.009 | 0 |
| CL4_PL1_SL4_lag | self / overlap | 101.978 | 3.717 | 0.0743 | 1373.118 | 1372.536 | 0.582 | 1062.0 | 11.770 | 0 |
| HL4_SL1_lag_mid | overlap (Ψ mid) | 80.361 | 4.489 | 0.0587 | 1373.118 | 1368.429 | 4.689 | 1079.7 | 11.630 | 0 |

**Readings beside the rule.**

- **The overflow segments are 17–18 on every run but one.** `HL4_SL1_lag` overflows at 14–18, and its midpoint twin
  at 13–18: the L4 capture history delivered one coarse chunk late piles up upstream.
- **The throughput ratio depends on the history, not the schedule, under the same handoff.** The registered
  prediction "0.063–0.065 at every schedule under the L4 history" holds under the same handoff (0.0646 ×3) but not
  under lag (0.0591 / 0.0619 / 0.0632). The L1 history's ratio is 0.0714, so the ratio is not history-independent.
- **The midpoint-Ψ sensitivity is small but above the floor.** δ_mid = 0.526 L (0.65 %; the prediction "within
  1 %" held), above ε, so the midpoint decision set ran (§8-5). Under it the same handoff shows a small residual drift
  (0.135 / 0.681 L), the Ψ representation's own share at coarse schedules. Its reading is "other" (lag d1 3.716 L and
  d2 2.677 L both exceed their ceilings).
- **The flag companions changed almost nothing.** Every flagged storm set got its `max_iter` 16 companion, the
  midpoint runs' included. Each converged unflagged, and E_s moved by 6.0e-5 – 4.9e-4 L.
- **Cost.** 24 M21 runs, 11,089 s of awake wall in 7–8 lanes (the L4 schedules ≈ 815 s each). No ParFlow beyond A0.

## 3. The decision reading (registered, §3 with §8-1, §8-5, §7 deviations 2 and 4)

| clause | value [L] | threshold [L] | margin [L] | state |
|---|---|---|---|---|
| lag d1 ≥ 0.5 d1_c | 3.857 | 6.572 | −2.715 | fails |
| lag d2 ≥ 0.5 d2_c | 2.010 | 4.186 | −2.177 | fails |
| lag finer = larger (L1→L2, L2→L4) | +3.857, +2.010 | ≥ 0 | +3.857, +2.010 | holds |
| same d1 ≤ 0.25 d1_c | 0.000 | 3.286 | 3.286 | holds |
| same d2 ≤ 0.25 d2_c | 0.014 | 2.093 | 2.079 | holds |
| lag d1 ≤ 0.25 d1_c | 3.857 | 3.286 | −0.571 | fails |
| lag d2 ≤ 0.25 d2_c | 2.010 | 2.093 | 0.084 | holds |
| Δ_H (S = L4, lag) ≥ 0.5 × 21.517 | 16.007 | 10.758 | 5.248 | holds |

ε = 0.0117 L on every clause. Outcome 1 ("delivery timing") fails on both lag magnitude clauses. Outcome 2 ("history
dependence; small direct handoff effect") fails on lag d1 alone. **Reading: "other"** (registered = determinative). By
§3 the follow-up is Arik's call, and B and C are not run. The attribution (§8-1): Δ_C = +30.990, Δ_Ψ = −15.224,
I = −0.240 L, against Δ_H = 16.007 L. "Capture-history dominated" fails on |Δ_Ψ| ≤ 4.00 L, "pressure-history
dominated" fails on |Δ_C| ≤ 4.00 L, so the label is **"mixed"**.

## 4. What this establishes, and what it does not

**Established on these histories:**

- The registered one-chunk lag carries a first-order-in-dt error in the storm wet exchange: same − lag halves per
  halving, and is 1.97 L (2.3 %) at the finest level.
- The same-chunk handoff removes the schedule dependence of the isolated fill–wall system: ≤ 0.07 L across a 4×
  change of chunk.
- That direct effect accounts for about a quarter of the coupled storm drift. The remaining three quarters ride on
  the chunk dependence of the prescribed histories, in which the capture history and the pressure history act in
  opposite directions with comparable magnitudes.

**Not established:**

- Any statement about the coupled system's response to a same-chunk handoff, which acts through the feedbacks this
  test removes.
- That the capture law causes the history's chunk dependence. It is the leading candidate, since captured + spill is
  within 1.1 % across levels while the split moves by 36 %, but no capture-law experiment has been run.
- Anything about the loam sign (W4b-1c's attribution) or V2b's arrest, 38.2 L above its band at L4.
- Any validation claim. R-E, C1″ and T1 keep their failures.

**Bearing on the plan.** The quantity that moves most with the chunk is the storm CAPTURE: 1015 → 1221 → 1373 L,
still +12 % at the last halving. That is the volume a PIDS impact assessment reads first. Sparse mode at acre scale
would run longer chunks, not shorter. The capture law's chunk convergence is therefore a prerequisite for the W5
dense-vs-sparse comparison, not a residual of this pad box. That is the case for folding a capture-law convergence
test into the next package rather than registering it as another sub-package. The next step is Arik's call (§3
"other").

**Corrections 2026-10-03 (the Codex review, §7 findings 2–4).** Five statements of this section are narrowed or
withdrawn; the originals are kept above.

(a) "≤ 0.07 L across a 4× change of chunk" holds for the mean-Ψ representation only; the midpoint one spans 0.681 L.

(b) "That direct effect accounts for about a quarter" is a path decomposition (26 % or 27 % by the order), not the share
a coupled same-chunk solve would remove (§0 correction 2).

(c) **The gross storm capture is not the volume an impact assessment reads first, and it is not water retained by the
feature.** The storm partition of the A0 runs below is read from `~/parflow-runs/w4b1e/W4b1e_partition.json`
(`w4b1e_timing.py --gates partition`, prereg §7 deviation 5). The review's table reproduces to the mL. Storm = chunks
ending at or before 0.6 + 1e-9 d; volumes in L.

| quantity | L1 | L2 | L4 |
|---|---:|---:|---:|
| gross captured | 1015.148 | 1220.939 | 1373.118 |
| network overflow returned to the host | 740.422 | 933.475 | 1077.126 |
| captured − returned | 274.726 | 287.464 | 295.992 |
| network inventory at rain-off | 206.158 | 206.772 | 208.653 |
| net wall exchange | 65.239 | 78.383 | 86.756 |
| pending at rain-off | 3.329 | 2.310 | 0.582 |
| spill | 1470.054 | 1280.506 | 1140.177 |
| balance residual [m³] | 6.5e-10 | 1.5e-9 | 3.0e-9 |

- **The balance.** captured − returned = inventory change + net wall exchange + pending change + residual. This chain
  has no outlet. The residual is the network's own closure (§7 deviation 4).
- **Where the extra capture goes.** From L2 to L4 the capture rises 152.178 L and the return 143.651 L: 94.4 % of the
  increase goes back to the host. From L1 to L4 the figures are 357.970 and 336.704 L, 94.1 %. That leaves +8.527 L
  (+21.266 L) in captured − returned, which is the wall exchange's +8.374 L (+21.518 L), plus the inventory's
  +1.882 L (+2.496 L), minus the pending's 1.728 L (2.747 L).
- **The spill shift.** The spill falls by almost what the capture gains: −140.329 L (−329.876 L). The return and the
  spill both go to the exit cell (`Coupler._host_step`, W4b prereg §7-4). So at finer chunks more of the run-on is
  routed through the network and back out rather than past it.
- **What the partition is not.** It is a throughput and bypass partition, not a 36 % increase in retention, and these
  numbers do not show repeated recapture of the same water. Captured − returned is not recharge or a runoff
  reduction either: it holds pending and inventory, and exchanged water can later drain. An impact reading needs a
  matched control and a stated horizon.
- **The whole-run totals.** Whole-run raw host runoff is 3350.301 / 3352.110 / 3351.283 L (spread 1.809 L). The
  host's storage change is 773.146 / 773.105 / 773.075 L. Meanwhile the storm wall exchange spans 21.518 L. That
  calls for inspecting compensating partitions. It is not evidence that the internal errors are harmless: a stable
  runoff total cannot validate an exchange of the wrong sign.

(d) **"Sparse mode at acre scale would run longer chunks" is withdrawn.** The plan defines sparse mode by its grid
(DX = 1 m) and the fractional-coverage capture closure (plan §3.1, §6 W5). The chunk is a prospective cost choice, and
acre size does not by itself set the local exchange timescale. W5 compares dense and sparse on a common, sufficiently
accurate communication schedule first. It then evaluates the cheaper sparse schedule with its own error and cost
reading.

(e) **The recommendation that followed is withdrawn:** "the capture law's chunk convergence is a prerequisite for W5",
and a capture-law convergence test placed ahead of the loam physics. The review's pathway (§7) replaces it. The
capture / capacity treatment is tested, bounded, as an interacting subsystem inside the one physics package. The
gross capture stays an internal diagnostic, and the outcome metrics are read separately.

## 5. Reproduction

```
cd technologies/infiltration-runoff-model
# A0 (three lanes, ≈ 5–15 min each awake)
for lv in L1 L2 L4; do PARFLOW_DIR=~/parflow/install caffeinate -s -i .venv/bin/python parflow/cases/w4b1e_timing.py --gates A0 --levels $lv --out ~/parflow-runs/w4b1e & done
# A1 (any lane split; e.g.)
caffeinate -s -i .venv/bin/python parflow/cases/w4b1e_timing.py --gates A1 --tags HL1_SL1_lag,HL4_SL4_lag --out ~/parflow-runs/w4b1e
# ... the other 13 tags of ablation_specs(), then the companions the summary lists (companions_owed), then
.venv/bin/python parflow/cases/w4b1e_timing.py --gates W4b1e_summary --out ~/parflow-runs/w4b1e
```

## 6. What was built and changed after the build commit

The build (`20f89d6`) is described in its commit message. After it, before the affected gates were read:

- §7 deviation 4: A1-b's residual clause labelled against the registered path's closure, with the decision
  reading's precondition (`network_closure`, `gate_A1b(closure_ref=)`, `A1b_readable`).
- The `max_iter` 16 companions extended to the midpoint decision runs, each midpoint run's own ε used in the midpoint
  reading (`spec_of`, `evaluate`).
- A test of the residual labels.
- Suites: network 176 passed + 3 skipped + 2 xfailed before the build, unchanged by it; `test_w4b1e_timing.py` 11
  passed.

## 7. The Codex review (2026-10-03) integrated 2026-10-03

**The review.** `validation/sanity/W4b-1e_stage_A_critical_review__2026-10-03.md` (untracked, Codex's file). Its
disposition is adopted: accept stage A as diagnostic evidence, keep A1-b FAIL and the reading "other", keep the agreed
move to one larger physics package with a bounded capture / capacity diagnostic inside it, and do not make the gross
capture's convergence the objective. Every number it cites was reproduced from the archives before any text changed.
The originals above are kept and the dated corrections follow them (§0, §4). Prereg §7 carries a note on deviation 4
and a new deviation 5 (a reading added, no gate).

| # | finding | reproduced | action |
|---|---|---|---|
| §1 | what holds: A0's 41 arrays bit-equal, NaNs included, and the A0-a contract; A0-b 1.08e-19 / 5.42e-20 / 2.71e-20 m³; the 24 A1 runs re-integrated (23 closure misses, full range 4.93e-10 – 4.59e-9 m³, the capture identity 2.43e-16 m³); "other" on both readings; the six flag companions 0.000058 – 0.000485 L | from `W4b1e_gates.json`, the run JSON and the 24 A1 `coupled.npz`: misses 1.0253e-9 – 4.5878e-9, `HL1_SL1_lag` 4.9329e-10 m³, max ratio to the baseline closure 1.67; the whole-run capture identity ≤ 2.22e-16 m³ in this summation (roundoff either way); the companions 5.83e-5 – 4.85e-4 L | none |
| 2 HIGH | gross capture is not retained water or the primary impact metric: 94.4 % of the L2 → L4 capture increment returns to the host; whole-run runoff spread 1.809 L against the 21.518 L exchange span | every entry of its table to the mL (`W4b1e_partition.json`), the 94.4 % / 8.527 L, the L1 → L4 357.970 / 336.704 L, the runoff 3350.301 / 3352.110 / 3351.283 L; also the spill shift (−329.876 L L1 → L4) and the return's destination (the exit cell, as the spill's) | §4 correction (c)–(e); `storm_partition` / `partition_reading` in the driver and their test; the recommendation withdrawn |
| 3 HIGH | the quarter / three-quarter split is a conditional decomposition, not causal attribution; Δ_H = Δ_C + Δ_Ψ − I; the pressure effect offsets about half the capture effect | 5.520 + 16.007 and 15.660 + 5.867 L (both paths = 21.527 L); 30.990 − 15.224 + 0.240 = 16.007 L; Δ_Ψ / Δ_C = −0.49, \|Δ_Ψ\| / Δ_H = 0.95 | §0 corrections 2–3 ("not mainly pressure" withdrawn), §4 (b) |
| 4 MEDIUM | schedule independence holds under the mean Ψ only (midpoint same 88.1776 / 88.0427 / 88.7238 L, span 0.6811 L); ε is a decision floor, not an error bound; "the solver's closure" is a comparison rule, not proof of cause (clips, active sets); deviation 4 was introduced after the runs began | midpoint values and span from the gates JSON; the cap / clip code (`NetworkSolver`'s clips at 0 and V_max); deviation 4's text says "found while A1 ran"; it was committed only with the landing | §0 corrections 1 and 5, §4 (a); prereg §7 note on deviation 4 |
| §5 | the practical next package: A the decision table and its budget from existing archives; B capture / capacity as an interacting subsystem (common external supply, a responding sump and network, an independently time-resolved reference, three communication intervals, the existing law first, one named correction, the two-sided conservation contract for any same-chunk implementation); C the loam sign under matched physical conditions (a consistent elevation field, an independent receiving boundary, matched initial state; exchange under common imposed fill and far-field heads first, then the released fill; a zero-flow geometry check first; the vertical-wetting hypothesis one off / on comparison with a conservation contract); D one confirmation at three intervals, then the ladder with claim limits | the cap's description verified in `Coupler._host_step`: `cap = ((V_max − V[k]) / dt + q_out_seg) / (n · area)` from the post-solve volume and the external-outlet rate at the end-of-chunk head; in this no-outlet chain `q_out_seg` = 0 and the axial transfer creates vacancy only through the next solve; sparse mode defined by DX and the fractional-coverage closure (plan §3.1, §6 W5), no chunk length | adopted as the shape of the next package (plan §12 row); its pre-registration follows, before any build or run |

**Pushback (stated to Arik).** None on the facts. One emphasis, not a dispute: the wall exchange is the quantity that
carries the drift (+21.518 L, 33 %, L1 → L4), and it is the feature's route into the soil. It stays an internal
quantity until a matched control reads it as an outcome. Its chunk dependence remains the defect that matters for a
recharge claim, which the review's §2 states too ("stable net runoff alone cannot validate a model whose internal
exchange has the wrong sign").

**The call.** Stage A stands as registered:
- A0-a / A0-b / A1-a PASS;
- A1-b FAIL (the closure clause; deviation 4 an exploratory allowance);
- reading "other";
- the prediction not held;
- M20 not built.

Five readings are narrowed: the representation-dependent schedule independence, the path decomposition, the "mixed"
attribution with opposing parts, the gross capture as throughput, and sparse mode's chunk. Nothing physical, no gate,
no threshold and no archive changed. `W4b1e_gates.json` is untouched; `W4b1e_partition.json` is a new file.

**Reproduction of the partition.**
`.venv/bin/python parflow/cases/w4b1e_timing.py --gates partition --out ~/parflow-runs/w4b1e` (reads A0's three
`coupled.npz`, refuses to overwrite).

**Tests.** `test_w4b1e_timing.py` 11 → 12: the partition's balance on a synthetic two-segment series, a volume defect,
and the write-once rule.
