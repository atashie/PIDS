# W4b-2v — the numerical qualification of the area candidate: record

**Date:** B and W′ ran 2026-10-21; T, I and S1 on 2026-10-22; M, S2, E and the summary on 2026-10-29. Written 2026-10-29.
**Prereg:** `docs/plans/2026-10-21-W4b-2v-numerical-qualification-prereg.md` (3cfcf6d), with two §8 deviations:
- 1, the readers' conventions (8046a78, 538fdcf), logged before B, before any test, code or run;
- 2, the stages run on battery power (2490c1c), logged while S2 ran, before S2's M, E or any reading.

**Code:** the tests 8046a78 (`network/tests/test_w4b2v.py`, U1–U11, 16 tests, written first); the code 3f7296c (M39 in
`Coupler.run` and `run_coupled`, default off; `parflow/cases/w4b2v.py`). No other coupler, host or ladder change.
**Archive:** `~/parflow-runs/w4b2v/`:
- `W4b2v_B.json`, `W4b2v_Wp.json`, `W4b2v_T.json`, `W4b2v_I.json`, `W4b2v_S1.json`, `W4b2v_S2.json`;
- `W4b2v_M_T.json`, `W4b2v_M_I.json`, `W4b2v_M_S1.json`, `W4b2v_M_S2.json` and their `M_<arm>_meter.npz`;
- `W4b2v_E.json`, `W4b2v_gates.json`;
- the run directories `Wp/`, `T/`, `I/`, `S1/`, `S2/` (checkpoints, `iterates.json`, `coupled.npz`, native files) and `M_<arm>/`.

Read only: `~/parflow-runs/w4b2s/` (`W/`, `W4b2s_W.json`, `W4b2s_M.json`, `M_W_meter.npz`, `W4b2s_E.json`) and
`~/parflow-runs/w4b2q/` (`W4b2q_E.json` for τ; K_fo's `coupled.npz` for the schedule). Every number below is read from those
files.

**Review.** Codex's review (2026-10-29, `W4b-2v_critical_review__2026-10-29.md`, untracked) is integrated in §15, with an
archive-only supplement (`W4b2v_review.json`, `--stage review`) and one reader repair (`package_reading`, tests U12–U15
first). Corrections are marked in place ("Review 2026-10-29"), and the original wording is kept. No gate, category, package
reading or prediction changed.

## 0. Result

**The package reading (§3.6): "within budget except 644 items".** The exceptions are 616 of the 1,640 comparable OBS items
and 28 of the 80 event items. Every exception has one source: S1, the chunk refinement. No item reads "not read" or "not
within budget on closure".

- **T (host tolerance ×0.001): within budget on every item.** The largest e_T is 0.0051 τ, against b = τ/9 = 0.111 τ. The
  host residual at t_b falls from −79.9 mL to −3.9 mL, and no decision quantity moves.
- **I (tol_p 2e-5 m, max_iter 24): within budget on every item.** The largest e_I is 0.0140 τ.
- **S1 (every chunk split in two): "sensitive" on 616 OBS items, up to 2.68 τ.** The storage and the outlet exit move most:
  - V_F at 0.167 d: 31.63 L against W's 27.91 L (1.86 τ in total, rows up to 2.12 τ);
  - the mean depth at 0.167 d: 105.1 mm against 92.8 mm (2.48 τ, rows up to 2.68 τ);
  - (iv) out at 0.208 d: 33.62 L against 28.33 L (2.65 τ).

  The intake stays within budget: T_c by ≤ 0.045 τ and (i) net by ≤ 0.060 τ. In S1 the events come earlier: the 1 mm
  onset (E1) by 0.0069 d on rows 4–16, and the depletions by 0.010–0.021 d.
- **S2 (split again): triggered by 616 items; all 616 read "decreasing".** The ratio |S2 − S1| / |S1 − W| has a median of
  0.504 (range 0.000–0.823). Through the storm, the ratios of the totals P, (iii) out, X_c and (iv) out are 0.49–0.54. First
  order in the chunk length gives 0.5 (post hoc, §9).
  - *Review 2026-10-29:* S2 was read on these 616 items only (§3.5). Read on every item (post hoc, §15.1), 23 items that pass the W–S1 screen
    exceed τ/9 for W–S2, and 16 passing event items exceed τ/3. 504 of the 616 still have |S2 − S1| > τ/9.
- **Every arm reads "accepted".** Each reached t_b with no flag, rung 0 on every host run, and no native failure.
- **Predictions: P1–P9 and P11–P13 hit; P10 misses.**

**In one paragraph.**
- **Of the three numerical settings, only the chunk length matters on this window.** A tenfold tighter host tolerance or
  interface stopping moves no decision quantity by more than 0.014 τ, and no event at all.
- **Halving every chunk moves where the water is and when it leaves.** The fill system's inventory, the free water, the
  depths, the band exits and the outlet exit move by up to 2.68 τ. The total intake stays within budget, and every event
  comes earlier or stays.
- **Halving again moves the same items the same way, by about half as much** (the median ratio is 0.50). So the differences
  decrease with refinement. At K_fo's schedule, the storm-time storage and exits are not numerically qualified.
- **Qualified at the baseline's settings:** 1,024 of the 1,640 comparable OBS items and 31 of the 80 event items. These
  include the intake T_c, (i) net, (ii) in and net, (iii) in, (iv) in, and every E2 onset.
  - *Review 2026-10-29:* these items **pass the registered three-comparison screen**. That is not a general qualification: against S2, 23 of
    the 1,024 and 16 of the 31 exceed the same budgets, including 8 E2 onset rows and the E2 median (§15.1). They are not an
    eligibility list for later construction tests.

## 1. What ran

| stage | date | wall | power | result |
|---|---|---|---|---|
| B | 2026-10-21 | 2,564 s (network suite) | battery (deviation 2) | U 16/16; network 656 passed, 2 skipped; cases 207 |
| W′ | 2026-10-21 | 656 s | battery (deviation 2) | t_b in 80 chunks; the identity passes |
| T, I, S1 (concurrent) | 2026-10-22 | 717 s, 808 s, 1,035 s | AC at the start (the launcher's gate) | each t_b, no flag |
| M (T, I, S1) | 2026-10-29 | 46 s, 44 s, 64 s | battery | M-I1 and M-I2 pass on each |
| S2 (with its trigger) | 2026-10-29 | 1,580 s | battery (deviation 2) | t_b in 320 chunks, no flag |
| M (S2) | 2026-10-29 | 70 s | battery | M-I1 and M-I2 pass |
| E, summary | 2026-10-29 | 2 s, < 1 s | battery | "within budget except 644 items"; 12 hits, 1 miss |

The predicted walls (§4) were about 30–60 min for T, I and S1 together, and 40–60 min for S2. The three arms took 17 min
together, and S2 took 26 min.

## 2. B (`W4b2v_B.json`): passes (P1)

- U (`test_w4b2v.py`): 16 passed.
- The network suite: 656 passed and 2 skipped (635 + 21 new). The two skips are the same two strict-xfail tests as W4b-2s's B.
- The cases suite: 207 passed.

## 3. W′ — the identity (`W4b2v_Wp.json`): passes (P2)

W′ is bit-identical to W on:
- 271 iterate records;
- 56 `coupled.npz` series and the ledger rows. Only the ledger's wall_s is left out, as timing (§8-1 (g));
- checkpoints c0001–c0080, and it has one more, c0081 (M39);
- 271 native evaluations (decks and press.00001).

M38 on W′ covers chunks 0–79 (81 checkpoints): max 1.14e-17 m³. W′'s costs equal W's: 271 evaluations, 1,248 native steps,
3,507 Newton iterations. The baseline's OBS values read from W′ equal W4b2s_E.json's W values on all 1,800 items (§8-1 (b): 0 mismatches).

## 4. The arms

| | W′ (baseline) | T | I | S1 | S2 |
|---|---|---|---|---|---|
| the one change | none | host ×0.001 | tol_p 2e-5 m, max_iter 24 | every chunk split in two | every S1 chunk split in two |
| chunks / flagged / halvings | 80 / none / 0 | 80 / none / 0 | 80 / none / 0 | 160 / none / 0 | 320 / none / 0 |
| evaluations / native steps / Newton iterations | 271 / 1,248 / 3,507 | 272 / 1,257 / 4,110 | 317 / 1,474 / 4,215 | 488 / 2,046 / 4,875 | 964 / 3,606 / 7,099 |
| evaluations per chunk, mean / max | 3.39 / 4 | 3.40 / 4 | 3.96 / 7 | 3.05 / 4 | 3.01 / 4 |
| the largest accepted scaled residual (× tol_p) | 0.936 | 0.930 | 0.872 | 0.957 | 0.752 |
| rungs of the accepted host runs | 0 on 80 | 0 on 80 | 0 on 80 | 0 on 160 | 0 on 320 |
| native failures | 0 | 0 | 0 | 0 | 0 |
| the host residual at t_b | −79.9 mL | −3.9 mL | −80.0 mL | −83.5 mL | −301.3 mL |
| wall | 656 s | 717 s | 808 s | 1,035 s | 1,580 s |

- **T** checks each host run's deck against `ladder_settings` (§8-1 (i)). Every run used ResidualTol 1e-9 (rung 0 at ×0.001).
  No rung-2 run exists, so T is read at every endpoint.
- **I** stops each chunk at 2e-5 m. Its largest scaled residual, 0.872, is 1.7e-5 m. Its cost is 46 more evaluations
  (+17 %).
- **S1's** schedule equals halve(K_fo) at every boundary (A1), and S2's equals halve(halve(K_fo)). They cost 1.8 and 3.6
  times the baseline's evaluations.
- **The host residual grows on S2:** −76.1 mL at 0.083 d and −301.3 mL at t_b. The baseline has −25.3 and −79.9 mL, and
  S1 has −44.0 and −83.5 mL. This package does not explain the growth. A6 passes on S2. T measured the host tolerance's
  effect at 80 chunks only.
- *Review 2026-10-29:* the native steps in the table are cost counts: they include the discarded interface evaluations. The accepted host
  runs took 366 (W′, T, I), 665 (S1) and 1,193 (S2) native steps, with median step lengths 7.0e-4, 4.1e-4 and 2.2e-4 d
  (§15.2).

**M** (H1's meter on the arm's accepted chunks, §2.3). M-I1 and M-I2 pass on every arm that ran:

| | T | I | S1 | S2 |
|---|---|---|---|---|
| chunks | 80 | 80 | 160 | 320 |
| M-I1: exact, max \|Δp\| | pass, 0.0 | pass, 0.0 | pass, 0.0 | pass, 0.0 |
| M-I2: max closure | 1.4e-15 m³ | 1.6e-15 m³ | 1.8e-15 m³ | 1.5e-15 m³ |

## 5. The acceptance (`W4b2v_E.json`, `arms`): every arm "accepted"

A1–A9 pass on every arm. A3 and A10 are reported only.

| item | W′ | T | I | S1 | S2 |
|---|---|---|---|---|---|
| A9: M38's identity, max | 1.14e-17 m³ | 1.22e-17 m³ | 1.34e-17 m³ | 1.09e-17 m³ | 1.40e-17 m³ |
| A10: closures / reopenings / iterate crossings | 30 / 30 / 44 | 30 / 30 / 44 | 31 / 31 / 45 | 31 / 31 / 39 | 25 / 25 / 25 |
| Ed, the dry wall | 0 everywhere | 0 | 0 | 0 | 0 |
| F_dry nonzero at closures / reopenings | 30/30, 30/30 | 30/30, 30/30 | 31/31, 31/31 | 31/31, 31/31 | 25/25, 25/25 |
| R_k at t_b (\|R\| summed), reported only | −21.0 L (55.3 L) | −21.0 L (55.3 L) | −21.0 L (55.3 L) | −25.6 L (62.9 L) | −27.8 L (66.1 L) |
| the subsurface intake (ii) + (iii) gross in, max over endpoints | 0.100 L | 0.100 L | 0.100 L | 0.217 L | 0.335 L |

No dry wall is active on any arm: every transition has Ed = 0, and the wall cell stays at −150 m. So, as in W4b-2s, the
switch at an active dry wall is not tested here. The closed intervals keep their storage on every arm (L|ΔS_d| ≤ 4.1e-16 m³
on W′, T and I, 1.7e-17 m³ on S1, 2.2e-14 m³ on S2).

## 6. T and I: within budget everywhere

**T.** Over the 1,640 comparable OBS items, the largest e_T is 0.0051 τ (depth, row 18, 0.167 d), and the median is 1.0e-4 τ. Every
event item has |Δt| = 0 on T. The host residual at the endpoints falls by a factor of about 20: −2.1 to −3.9 mL on T, against
−25.3 to −79.9 mL on the baseline. So the residual that ×0.01 leaves in the wetting soil does not reach the decision
quantities in this window.

**I.** The largest e_I is 0.0140 τ (depth, row 18, 0.333 d), and the median is 6.7e-5 τ. Every event item has |Δt| = 0 on I. I has one
closure and one reopening more than the baseline (31 against 30), and 45 iterate crossings against 44. That change moves no
item past 0.014 τ.

**What this does not show.** Each arm is one step past the baseline on its own setting. It does not show that ×0.001 or
tol_p 2e-5 m is converged (§7). It shows that the decision quantities do not move when each setting is tightened tenfold.
- *Review 2026-10-29:* on K_fo's schedule. The finding does not transfer by itself to a finer schedule (S2's host residual grows, §4) or to a
  changed physical construction (§15.2).

## 7. S1: the chunk length moves the storage and the exits, not the intake

**By observable** (`items`; 8 endpoints; P, V_F, depth and the classes (i)–(iii) with their 19 rows and the total or mean):

| observable | items "sensitive (S1)" | the largest e_S/τ (where) | W → S1 there |
|---|---|---|---|
| P (the fill system's inventory) | 157 of 160 (every endpoint) | 1.085 (row 17, t_a) | 5.02 → 4.45 L |
| V_F | 117 of 160 (0.125 d to t_b) | 2.122 (row 18, 0.167 d) | 2.04 → 2.25 L |
| depth | 123 of 160 (0.125 d to t_b) | 2.680 (row 18, 0.167 d) | 128.7 → 142.1 mm |
| (iii) out and (iii) net | 100 of 160 each (0.083 d to t_a) | 0.828 (row 17, 0.083 d) | 0.696 → 0.778 L |
| (iv) out and (iv) net (totals only) | 5 of 8 each (0.208 d to t_b) | 2.645 (0.208 d) | 28.33 → 33.62 L |
| X_c (total only) | 7 of 8 (0.083–0.333 d) | 0.769 (0.083 d) | 16.18 → 17.72 L |
| (ii) out | 2 of 160 (0.292 d) | 0.120 (row 16, 0.292 d) | 0.199 → 0.187 L |

That is 616 items in total. A_net (160 items) is not comparable (W4b-2q's `comparable`), and is never read as within budget.

**Within budget on S1:** (i) net (≤ 0.060 τ), (ii) in (≤ 0.022 τ), (ii) net (≤ 0.050 τ), (iii) in and (iv) in (< 0.001 τ), and
T_c (≤ 0.045 τ). No closure term exceeds τ/3, on any item.

**The pattern, read from the totals:**
- **Before any free water (0.083 d).** V_F is 0 on both runs. S1 holds 1.54 L less in P (21.86 L against 23.40 L), and it
  sends 1.57 L more out through (iii), the band sides and bottom (14.65 L against 13.09 L). X_c, the common exit, is 1.54 L
  higher.
- **Through the storm (0.125–0.250 d).** S1's network holds more free water: V_F +0.37 L at 0.125 d and +3.72 L at 0.167 d.
  From 0.208 d its outlet exit (iv) is higher: +5.29 L at 0.208 d and +6.68 L at t_a.
- **After rain-off (0.292–0.375 d).** S1 holds less: V_F −3.24 L at 0.292 d and −1.23 L at t_b. Its depths drain earlier.
- **The intake does not move.** T_c differs by ≤ 1.0 L (≤ 0.045 τ) at every endpoint, and (i) net by ≤ 0.060 τ.

So the total water the fill system takes is converged in the chunk length, to within budget. Where the water is, and when
it leaves, is not. In S1 the water moves through the fill system earlier.
- *Review 2026-10-29:* "converged" is too strong: the intake **passes the declared sensitivity screen**. Against S2 it moves by at most
  1.75 L on T_c (0.054 τ; the largest ratio is 0.072 τ, 1.55 L at 0.208 d) and 1.51 L on (i) net (the largest ratio
  0.089 τ).

**This package does not say why.** One candidate is the coupling's per-chunk lag: the exchanges and the delivery are booked
per chunk, so a shorter chunk moves them earlier. W4b-1e measured such a lag (about 26 % of the drift it studied). This is a
hypothesis. No arm here tests it.
- *Review 2026-10-29:* the schedule sets three things at once: the coupling interval (when the exchanges, the availability correction and the
  pending delivery update), the sub-models' step cap (`RadialRichards.advance_to`: dt_cap = the chunk × submodel_dt_frac), and the
  host's step controls (each chunk is one ParFlow run with MaxStep = the chunk, its first step grown from the carried step).
  So S1 shows a sensitivity to **the schedule and its dependent time-integration settings**, not a delivery lag or a
  coupling-only error (§15.2).

## 8. The events

The events are W4b-2a's (§2.4): per row, the onset and the depletion of the trench depth at two thresholds, E1 (1 mm) and E2
(31.25 mm). The budget is b = τ/3 per contribution (§3.4).

**T and I:** |Δt| = 0 on every both-observed event.

**S1:** 28 of the 80 event items are sensitive to S1 (26 timed, 2 state). In every both-observed item, S1's event is earlier, or equal.

| event | rows | S1 − W | category | W's detection bracket |
|---|---|---|---|---|
| E1 onset (1 mm) | 4–16, first, median (15 items) | −0.0069 d | sensitive (S1) | outside |
| E1 onset | 0–3, 17, 18 | −0.0035 to −0.0052 d | within budget | outside |
| E2 onset (31.25 mm) | 0–18, first, median (21 items) | −0.0035 to −0.0052 d | within budget | outside |
| E1 depletion | 0, 1 | −0.0104 d | sensitive (S1) | within |
| E1 depletion | 2 | 0 | within budget | within |
| E1 depletion | 3 | W ponded at t_b, S1 depleted | sensitive (S1: state) | — |
| E1 depletion | 4–18 | both ponded at t_b | jointly censored | — |
| E2 depletion | 0, 1, 5, 6, 9, 10 | −0.0104 d | sensitive (S1) | within |
| E2 depletion | 3, 4, 8 | −0.0208 d | sensitive (S1) | outside |
| E2 depletion | 2, 7, 11 | 0 | within budget | within |
| E2 depletion | 12 | W ponded at t_b, S1 depleted | sensitive (S1: state) | — |
| E2 depletion | 13–18 | both ponded at t_b | jointly censored | — |

- **The E1 onsets.** S1 reaches 1 mm two of W's early chunks earlier (0.0069 d = 10 min) on rows 4–16. That is just over
  b (0.0064–0.0067 d). Every onset is outside W's detection bracket: W had a boundary at S1's time and had not yet reached
  the threshold there. So these are trajectory differences, not detection-grid effects.
  - *Review 2026-10-29:* the paired brackets (§15.3) bound S1's crossing on these rows to 0.0035–0.0087 d earlier than W's. So S1 is
    earlier, but whether by more than b is unresolved at the output grid.
- **The E2 onsets** are within budget on every row (S1 earlier by 0.0035–0.0052 d).
- **The depletions.** After rain-off, W's chunks are 0.0208 d (30 min) long. That is more than b on every depletion item
  (0.0082–0.0109 d). So a depletion difference of one W chunk cannot read "within budget". 8 of the 11 timed exceptions are
  within W's detection bracket: S1's time falls inside W's last chunk before W's event. The label gates nothing (§3.4).
- **Two state differences** (E1 row 3, E2 row 12): W is still above the threshold at t_b (right-censored), and S1 has
  depleted.

The τ/3 event budget was registered on F7's argument that one chunk is τ's floor. That holds for the onsets (the early chunk,
0.0035 d, is τ's floor there). For the depletions, τ's floor is 0.0208 d, one late chunk, and b is a third of it. I did not
see that at registration (§13, my registration error). The categories stand as registered.

- *Review 2026-10-29:* read with both runs' brackets, no timed event difference is resolved beyond its budget on S1 or S2. All 26 timed S1
  exceptions and 42 timed S2 exceptions read "unresolved" (§15.3). The categories, and P10's miss, stand.

## 9. S2

**The trigger (§3.5, `W4b2v_S2.json`):** S1 is accepted, and 616 comparable OBS items have e_S > τ/9 where S1 is read. E
recomputes the trigger and finds it equal to the stage's.

**The run:** t_b in 320 chunks with no flag, rung 0 on all 320 host runs, no native failure, accepted (§4, §5).

**The reading:** all 616 items read "decreasing" (|S2 − S1| < |S1 − W|). S2 changes no category: e_S stays |S1 − W|.

| observable | items | the ratio \|S2 − S1\| / \|S1 − W\|: min / median / max |
|---|---|---|
| P | 157 | 0.016 / 0.504 / 0.709 |
| V_F | 117 | 0.000 / 0.423 / 0.793 |
| depth | 123 | 0.000 / 0.424 / 0.823 |
| (iii) out, (iii) net | 100 each | 0.482 / 0.510 / 0.553 |
| X_c | 7 | 0.266 / 0.505 / 0.540 |
| (iv) out, (iv) net | 5 each | 0.162 / 0.162 / 0.531 |
| (ii) out | 2 | 0.161 / 0.183 / 0.204 |

The ratio 0.000 is V_F and depth on row 3 at t_b: S1 and S2 have both drained that row, and W has not.

**The totals over time:**

| total | 0.083 d | 0.125 d | 0.167 d | 0.208 d | t_a | 0.292 d | 0.333 d | t_b |
|---|---|---|---|---|---|---|---|---|
| P: W / S1 / S2 [L] | 23.40 / 21.86 / 21.09 | 24.91 / 23.62 / 22.99 | 61.26 / 58.67 / 57.35 | 89.01 / 80.90 / 76.73 | 94.52 / 85.36 / 80.68 | 50.56 / 47.32 / 46.61 | 36.02 / 34.07 / 33.63 | 26.81 / 25.54 / 25.26 |
| P: the ratio | 0.504 | 0.494 | 0.512 | 0.513 | 0.512 | 0.220 | 0.222 | 0.217 |
| V_F: W / S1 / S2 [L] | 0 / 0 / — | 1.06 / 1.43 / 1.70 | 27.91 / 31.63 / 33.60 | 50.79 / 51.50 / 51.82 | — | 30.54 / 27.30 / 26.60 | 16.37 / 14.44 / 14.02 | 7.48 / 6.25 / 5.99 |
| V_F: the ratio | — | 0.720 | 0.528 | 0.447 | — | 0.216 | 0.218 | 0.212 |
| (iv) out: W / S1 / S2 [L] | — | — | — | 28.33 / 33.62 / 36.43 | 94.91 / 101.59 / 105.11 | 110.06 / 113.89 / 114.51 | 110.09 / 113.91 / 114.53 | 110.11 / 113.93 / 114.55 |
| (iv) out: the ratio | — | — | — | 0.531 | 0.526 | 0.162 | 0.162 | 0.162 |

A dash marks a total that is not an S1 exception there (V_F at 0.083 d and at t_a, (iv) out before 0.208 d), so E holds
no S2 reading for it.

**Post hoc, not a registered reading, gating nothing.** Through the storm (0.083 d to t_a), the ratios of the totals P,
(iii) out, X_c and (iv) out are 0.49–0.54. First order in the chunk length gives 0.5. V_F and the depth range 0.42–0.72
there. After rain-off the ratios are 0.16–0.29, a faster decrease. If first order
holds through the storm, the baseline's own chunk-length error there is about 2 e_S (prereg §3.5). That is about 7.4 L
(3.7 τ) on V_F at 0.167 d, and 10.6 L (5.3 τ) on (iv) out at 0.208 d. Three levels give one ratio per item, not a proven
order. The host residual also grows with the run count on S2 (§4).
- *Review 2026-10-29:* S2 is a finer candidate, not a reference. Under the same post hoc assumption, S2's own remaining error is of the order
  of its latest difference: 1.97 L on V_F at 0.167 d and 2.81 L on (iv) out at 0.208 d, 8.9 and 12.6 times b. These are
  conditional estimates, not bounds.

## 10. The named items

All 45 named items (§3.4) read "sensitive (S1)", and all 45 read "decreasing" on S2:
- V_F at 0.167 d, the total and 19 rows: the total 27.91 → 31.63 → 33.60 L (W → S1 → S2), 1.86 τ, ratio 0.528;
- the depth at 0.167 d, the mean and 19 rows: the mean 92.8 → 105.1 → 111.7 mm, 2.48 τ, ratio 0.528;
- (iv) out at 0.208 d to t_b (5 totals): 2.65 τ at 0.208 d (ratio 0.531), 1.19 τ at t_a (0.526), then 0.59–0.62 τ (0.162).

These were named because W4b-2q and W4b-2s found them the least qualified (prereg F11). The chunk length is now their
measured numerical source in this window.

## 11. Predictions (`W4b2v_gates.json`)

| | claim (registered) | result |
|---|---|---|
| P1 | B passes on its first reading | hit |
| P2 | W′ passes §3.2, and M38 on W′ covers chunks 0–79 within 1e-12 m³ | hit (1.14e-17 m³) |
| P3 | T reaches t_b, accepted, with no flag and no rung-2 chunk | hit |
| P4 | I reaches t_b, accepted, with no flag | hit |
| P5 | S1 reaches t_b, accepted, with no flag | hit |
| P6 | every OBS item where T is read has e_T ≤ τ/9 | hit (max 0.0051 τ) |
| P7 | every OBS item where I is read has e_I ≤ τ/9 | hit (max 0.0140 τ) |
| P8 | S2 is triggered | hit (616 items) |
| P9 | the items with e_S > τ/9 include a named item | hit (all 45) |
| P10 | every both-observed onset item has e_S ≤ τ/3 | **miss** (15 of 42: E1 rows 4–16, first, median, by 0.0069 d) |
| P11 | if S2 runs, at least half of the items with e_S > τ/9 read "decreasing" | hit (616 of 616) |
| P12 | on every accepted arm, Ed is exactly 0 and F_dry is nonzero at every closure and reopening | hit (all five arms) |
| P13 | on every accepted arm, the subsurface intake stays below 1 L at every endpoint | hit (≤ 0.335 L, S2) |

Several hits share their evidence: P3–P5 and P12–P13 read the same five runs, and P8, P9 and P11 read the same 616 items.
They are not thirteen independent results. P10's miss stays a miss: S1's E1 onset is earlier than I predicted.

## 12. What the readings establish, and what they do not

**Established (on this window, this soil and this initial state):**
- **The host tolerance ×0.01 is adequate for every decision quantity.** Tightening it tenfold moves no OBS item by more than
  0.0051 τ and no event at all, although the host residual falls about 20 times.
- **The interface stopping at tol_p 2e-4 m is adequate for every decision quantity.** Tightening it tenfold, with three times
  the iterations allowed, moves no item by more than 0.014 τ and no event at all.
- **The chunk length is the one numerical setting of the three that matters.** Halving every chunk moves 616 of 1,640 OBS
  items past τ/9, 45 of them named, and some past τ itself (up to 2.68 τ). It moves where the water is and when it leaves: P,
  V_F, depth, the band exits (iii) early, and the outlet exit (iv) from 0.208 d. It does not move the intake (T_c, (i) net)
  past budget.
  - *Review 2026-10-29:* "the chunk length" is the schedule with its dependent time-integration settings: the coupling interval, the
    sub-models' step cap and the host's step controls (§15.2).
- **Every arm is accepted, with the books as tight as the baseline's.** No flag, no rung 2, no native failure, M38 ≤ 1.4e-17
  m³, the meter's closure ≤ 1.8e-15 m³. The wall Ed is 0 everywhere and F_dry acts at every transition, as on W.
  - *Review 2026-10-29:* "as tight as the baseline's" is too broad. All arms pass the declared closure gates. M-I2 measures how well a
    replay's meter agrees with its archived ledger, not the host's physical balance, and S2's host residual is 3.8 times
    the baseline's at t_b.
- **The S1 differences decrease under a second halving,** on all 616 items (S2). The decision quantities move toward a
  limit as the chunk shortens. They do not wander.
  - *Review 2026-10-29:* no item reverses direction between W → S1 and S1 → S2. That supports decreasing differences. It does not show a
    limiting solution or an order.

**Not established:**
- **The baseline's own chunk-length error.** Under first order in the step it is about twice e_S (§3.5). That is stated, not
  used. The S2 ratios near 0.5 on the storm-time totals agree with first order, post hoc (§9). Three levels give one ratio
  per item, not a proven order.
- **Why the chunk length matters.** The per-chunk lag of the exchanges and the delivery is one candidate (§7). The host's
  own stepping changes with the chunk too (1,248 native steps on W, 2,046 on S1), so S1 refines both at once.
  - *Review 2026-10-29:* 1,248 and 2,046 are cost counts with the discarded evaluations. The accepted runs took 366 and 665 native steps.
    The sub-models' step cap is a third part that S1 refines (§15.2).
- **Convergence of ×0.001 and tol_p 2e-5.** One step past the baseline on each setting (§7 of the prereg).
- **Anything at an active dry wall.** No dry wall is active on any arm.
- **Physical adequacy.** The subsurface intake stays ≤ 0.34 L on every arm. The path gap to R4 (W4b-2s §8) is not a
  numerical effect of any of the three settings.
  - *Review 2026-10-29:* narrowed to: none of the tested refinements materially closes the path gap. No numerical limit was measured.

## 13. Deviations, and their effect on the readings

- **Deviation 1** (the readers' conventions, (a)–(k)) was fixed before any test, code or run. No arm stopped, flagged, used
  rung 2 or stalled, so (a)'s per-endpoint rule, (j)'s own chunk counts and (k)'s infeasible-arm rule read every arm at
  every endpoint. (b): the baseline read from W′ equals W4b2s_E.json's W values on all 1,800 items.
- **Deviation 2** (battery power). B, W′, S2 and the M stages ran on battery, under `caffeinate -s -i`. B and W′ were my
  unlogged error. S2 ran on my reading of Arik's "proceed". The power source enters no deck, input or setting. B passed, and
  W′ is bit-identical to W, so the battery-run gates carry their own evidence. S2's elapsed time (13:24:50 to 13:51:13) equals its
  wall_s to within 3 s, so the Mac did not sleep during it.

**My errors.**
- **Conduct:** B and W′ ran on battery, against §4, with no deviation logged until 2026-10-29.
- **Registration: the event budget for depletions.** F7 justified b = τ/3 for event times by "the detection resolution is one
  chunk, the same length as τ's floor". That holds for the onsets. For the depletions, W's chunk after rain-off is 0.0208 d,
  τ's floor there, so b is a third of one chunk. A depletion difference can then read "within budget" only when it is zero.
  8 of the 11 timed depletion exceptions lie within W's detection bracket. They stay exceptions, as registered.
- **The predicted wall:** T, I and S1 took 12–17 min, not 30–60 min.

## 14. Next (each Arik's call)

*Review 2026-10-29:* replaced by §15.5, the review's pathway.

**What the reading feeds (prereg §5, "within budget except ⟨items⟩"):**
- **The 644 excepted items are unqualified at the baseline's settings.** They are left out of the construction package's
  gated set, unless that package registers its own refinement for them. They are P at every endpoint, V_F and the depth from
  0.125 d, the band exits (iii) to t_a, the outlet exit (iv) from 0.208 d, X_c, two (ii) out rows, 15 E1 onsets, 11 depletions and 2 depletion
  states.
- **Their numerical source is the chunk length.** It is isolated in a registered follow-up before any construction change.
  This package does not tighten again.
- **The settings ×0.01 and tol_p 2e-4 m are the numerical baseline** for the 1,024 qualified OBS items and the 31 qualified
  event items.
- **Unchanged:** the candidate stays a candidate, and the registered contact stays every registered run's default until
  Arik adopts a construction.

**The options:**
1. **A Codex review of this record** (recommended first, as for every landed package).
2. **The chunk-length follow-up,** registered first. Candidate questions for it:
   - Does the coupling interval matter, or the host's own stepping? S1 refines both: the host took 1,248 native steps on W
     and 2,046 on S1. Refine one while the other is held.
   - Can a reference for the excepted items be registered, for example S2 or an extrapolation from W, S1 and S2, with its
     own error estimate and with the host residual's growth on S2 bounded?
   - What does a schedule cost that brings the storm-time storage within τ/9? Under first order it is about 30–50 times
     shorter chunks than K_fo's (post hoc, §9). If that cost is too high, the per-chunk coupling itself becomes a
     construction question. That is a separate registration, not this one.
3. **The native active-dry-wall test** (W4b-2s record §11.5). It is still needed before any adoption beyond this window.

Not on any outcome: the ladder, W5, a placement change, or a joint tuning of capture, storage, contact and outlet.

## 15. Codex review integration (2026-10-29)

**The review** (`W4b-2v_critical_review__2026-10-29.md`, at 3140d09, untracked) recommends keeping the registered result,
"within budget except 644 items", and narrowing what the passing set means before it guides the next experiment. It
reproduced every registered value:
- all 1,800 OBS entries, the 80 event entries and the 616 S2 readings;
- the trigger, the package reading and the prediction scores;
- W′'s full identity.

I reproduced each of its diagnostics and code citations, and I reject no finding.

**What this integration adds:**
- `package_reading` repaired (§15.4), with tests U12–U15 written first (8e551aa) and the code after (b86b78d);
- `w4b2v.py --stage review` → `~/parflow-runs/w4b2v/W4b2v_review.json`. It is archive only (2 s), post hoc, and gates nothing;
- `test_w4b2v.py` (20) and `test_w4b2s.py` (23): 43 passed. The network and cases suites were not rerun: no shared code
  changed.

No gate, category, package reading or prediction changed. The repaired reader gives the landed reading again.

| review § | finding | reproduced | disposition |
|---|---|---|---|
| §1 | M39, the identity, the arms' settings and the registered readings hold | yes | kept |
| §1 | the battery deviation is conduct, not a numerical defect; no rerun for the power source | — | accepted; deviation 2 stays explicit |
| §2 | S2 read only on the 616; on every item 23 passing OBS items and 16 passing events exceed for W–S2 | yes (23: 9 V_F, 7 depth, 6 (ii) out, 1 X_c; 16 + 1 state) | supplement (§15.1); "qualified" → "passes the registered three-comparison screen" |
| §2 | "converged" intake and "not a numerical effect" path gap too strong | — | narrowed in place (§7, §12) |
| §3 | the schedule sets the coupling interval, the sub-model cap and the host's step controls | yes (`radial.py:262`) | §15.2; §7 and §12 narrowed |
| §3 | the 1,248 / 2,046 / 3,606 native steps are costs; the accepted runs took 366 / 665 / 1,193 | yes | §4, §12 marked; supplement |
| §3 | S2's host residual growth; M-I2 is replay agreement, not host balance; "as tight" too broad | yes (−301.3 mL vs −79.9 mL) | §12 narrowed; a fine-schedule host check before S2 is used (§15.5) |
| §4 | read events with both runs' brackets | yes | supplement (§15.3): no timed difference resolved beyond budget |
| §5 | `package_reading` misses an unread arm behind a sensitivity | yes (the counterexample reads "within budget except 1 items") | repaired, U12; the landed reading unchanged |
| §6 | a bounded sequence before 30–50 times the chunks; S2 not a reference | — | §15.5 |

### 15.1 S2 on every item (review §2)

**The selection rule.** E reads S2 only on the trigger's 616 items, as §3.5 registered. E's events read T, I and S1 only, so
the S2 detection-bracket labels that §3.4 promised were not produced. That was my build omission. The supplement reads S2
on every comparable OBS item and every event with the existing `obs_at` and `events_of`, the same τ and the same budgets.

| W–S2, post hoc | count |
|---|---|
| OBS items passing the W–S1 screen that exceed τ/9 for W–S2 | 23 of 1,024 (9 V_F, 7 depth, 6 (ii) out, 1 X_c) |
| … of them with \|S2 − S1\| > τ/9 | 0 (the largest \|S2 − S1\| among the 1,024 is 0.088 τ) |
| the largest \|S2 − W\| among the 1,024 | 0.194 τ |
| the 616 exceptions with \|S2 − S1\| > τ/9 | 504 |
| the 616 exceptions with a sign reversal between W → S1 and S1 → S2 | 0 |
| event items passing for S1 that exceed τ/3 for S2 | 16 of 31 |
| jointly censored events that differ in state on S2 | 1 of 21 |

| example | W | S1 | S2 | b |
|---|---|---|---|---|
| V_F, row 2, 0.125 d | 0.04210 L | 0.05275 L | 0.06153 L | 0.01111 L |
| V_F, total, t_a | 54.399 L | 55.031 L | 55.299 L | 0.6953 L |
| X_c, total, t_b | 302.06 L | 304.59 L | 305.35 L | 3.247 L |
| E2 onset, row 3: the shift from W | — | −0.005208 d | −0.007812 d | 0.007268 d |

- **The 16 events:** E1 onset rows 1–3 and 17; E2 onset rows 1, 3, 5, 9–11, 16, 17 and the E2 median; E1 depletion row 2;
  E2 depletion rows 2 and 7. So "every E2 onset" passes the W–S1 screen, not W–S2.
- **The state change** is E1 depletion row 4: W and S1 are ponded at t_b, and S2 depletes at t_b. Its timing bound is
  about 0 (−5e-16 d). So it shows no material delay.
- **The extra W–S2 exceptions come from accumulated drift.** No successive difference S2 − S1 on a passing item exceeds τ/9.
- **The intake** moves by at most 1.75 L on T_c (0.054 τ) and 1.51 L on (i) net (0.063 τ). The largest ratios to τ are 0.072
  and 0.089, at 0.208 d. The subsurface-intake deficit to R4 remains on every arm.

### 15.2 The schedule sets three parts (review §3)

From the code:
- **The coupling interval:** the exchanges, the availability correction and the pending delivery update once per chunk.
- **The sub-models' step cap:** W's lumped contact keeps a wet and a dry `RadialRichards` model per segment
  (`coupler.py:448–464`), advanced at `:955–981`. `RadialRichards.advance_to` sets `dt_cap = (t_target − t) * dt_max_frac`,
  the chunk times submodel_dt_frac (1/64) (`network/pids_network/exchange/radial.py:262`). PlanarStack has the same rule
  (`planar_stack.py:246`), but it serves only the K1/K2 contacts and the drywells.
- **The host's step controls:** each chunk is one ParFlow run with stop = MaxStep = the chunk. Its InitialStep is
  min(the carried step, the chunk), and the steps grow by 1.3 (`parflow_host.py:923–942`).

So halving the chunk halves the sub-model cap and the host's maximum step, and adds host restarts.

**The accepted host steps** (`accepted_steps`, from the ledger rows' step times, as the log prints them):

| | W′ | T | I | S1 | S2 |
|---|---|---|---|---|---|
| accepted runs | 80 | 80 | 80 | 160 | 320 |
| native steps / Newton iterations | 366 / 1,034 | 366 / 1,211 | 366 / 1,032 | 665 / 1,594 | 1,193 / 2,352 |
| steps per run: median (max) | 3 (10) | 3 (10) | 3 (10) | 4 (14) | 3 (11) |
| step length: median (max) [d] | 7.0e-4 (1.4e-2) | 7.0e-4 (1.4e-2) | 7.0e-4 (1.4e-2) | 4.1e-4 (7.0e-3) | 2.2e-4 (3.6e-3) |
| the first step / the chunk, median | 0.30 | 0.30 | 0.30 | 0.25 | 0.30 |

- T and I took W′'s accepted step history exactly; only their Newton work differs.
- Each halving roughly halves the host's step length, so S1 and S2 refine the host's integration as well as the coupling.
- **The sub-models' steps are not archived.** `coupled.npz` holds no sub-model step record, so where the cap binds cannot
  be read here. The next package has to archive it.

**The host tolerance on a finer schedule.** S2's host residual grows to −301.3 mL at t_b, against −79.9 mL on W′. T tested
the tolerance on the 80-chunk schedule only. So ×0.01 and tol_p 2e-4 m are adequate for **the tested baseline-schedule
screen**, and are not carried over to S2 or a changed construction without a check. M-I2 (≤ 1.8e-15 m³) measures a
replay's agreement with its ledger, not the host's balance.

### 15.3 The paired detection brackets (review §4)

An event detected at t on a run's own grid crossed in (t − Δt, t]. With both runs' brackets, (l_A, u_A] and (l_W, u_W], the
signed difference of the crossings lies in (l_A − u_W, u_A − l_W), for the crossing those brackets hold (`paired_bracket`).
Against the event's b, an item reads:
- "resolved beyond budget" when the interval lies outside [−b, b];
- "within the bracket-based budget" when it lies inside;
- "unresolved" otherwise.

| arm | registered category → paired reading | items |
|---|---|---|
| S1 | within budget → within the bracket-based budget | 17 |
| S1 | within budget → unresolved | 14 |
| S1 | sensitive (S1) → unresolved | 26 |
| S2 | within budget → within the bracket-based budget | 10 |
| S2 | within budget → unresolved | 5 |
| S2 | sensitive (S2) → unresolved | 42 |

- **No timed difference is resolved beyond its budget,** on S1 or S2. The E1 onset on rows 4–16 is S1 0.0035–0.0087 d
  earlier: the sign is resolved, the size against b (0.0064–0.0067 d) is not. The depletions are wider still: for example,
  E2 depletion row 3 lies in (−0.0313, 0) d.
- A zero difference between two detection times is not proof of equal crossings: 14 S1 items that read "within budget"
  are unresolved.
- The censored states stay apart, with their bounds (§15.1).
- **The registered categories and P10's miss stand.** If timing is decision-critical, the next registration needs finer
  output or event localization with its own verification. Enlarging τ to one coarse chunk is not the fix.

### 15.4 The package-reader defect (review §5)

My reader defect. Deviation 1 (c) puts a sensitivity ahead of a missing arm in an item's category, and keeps the missing arm
in `not_read`. But `package_reading` looked only at the category. So an item reading "sensitive (S1)" with T unread gave
"within budget except 1 items" instead of "incomplete (T)". The repair counts an item with a nonempty `not_read` as
incomplete, and keeps its exception listed. U12 covers OBS and events, a sensitivity and a closure failure, and a
non-comparable item. Every arm here was read, so the repaired reader gives the landed reading, "within budget except 644
items" with n_not_read 0 (`W4b2v_review.json`, `package`).

### 15.5 Next (the review's pathway; replaces §14; Arik's call)

1. **The archive supplement and the reader repair:** done here (§15.1–§15.4). The decision-critical quantities stay named:
   the early storage (P, V_F, depth) and the later exits ((iii), (iv), X_c). They are not dropped because they are
   currently unqualified.
2. **A fine-schedule host-tolerance check.** S2's schedule at a prospectively tighter host tolerance, with the physical laws
   unchanged. Completion, local and domain closure, and the observables' sensitivity are gated separately. The domain
   residual is not subtracted from an observable or used as a bound on every row.
3. **The inner integrators at a fixed coupling schedule.** The sub-models' cap alone, and the host's actual step controls
   alone, each with the other held. MaxStep alone does not fix the host's step history: restarts and carried steps change
   it too. The sub-model steps are archived first. Short checkpoint probes can diagnose a mechanism, but an accumulated
   trajectory is needed to bound its downstream effect.
4. **Then the coupling interval,** compared with inner integration insensitive at the intended budget. The odd host-clock
   units, the forcing switches and the event sampling are registered first. If a first-order coupling effect dominates, a
   better coupling algorithm or a targeted finer schedule goes in its own package, with the physical laws fixed.

**Not now:**
- S2 or an extrapolation as a reference. That needs a demonstrated regime, signed differences, and checks near emptying and
  other branch changes;
- any physical construction change (placement, capture timing, contact) on the present attribution;
- the 30–50-fold refinement as a schedule. It is a cost warning: neither the order nor the wall-time scaling is established.

**After numerical control** is adequate for the named storage and exit decisions: one physical construction hypothesis from
matched pressure and flux histories. The active-dry-wall test is still needed before broader adoption, but not before this
same-window numerical diagnosis. The ladder and W5 stay downstream. The candidate stays a candidate.

### 15.6 Claims narrowed in place (marked "Review 2026-10-29", the original wording kept)

- §0: S2 read on the 616 only; "qualified" → "passes the registered three-comparison screen".
- §4: the native steps are costs; the accepted steps.
- §6: ×0.01 and tol_p 2e-4 m adequate on K_fo's schedule only.
- §7: the intake "converged" → "passes the declared sensitivity screen"; the schedule's three parts.
- §8: the E1 onsets' size against b unresolved; no timed difference resolved beyond budget.
- §9: S2 a finer candidate, not a reference; its own remaining error.
- §12: the chunk length → the schedule with its dependent settings; "as tight as the baseline's" → "pass the declared
  closure gates"; decreasing, not a limit; the accepted steps and the sub-model cap; the path gap.
- §14: replaced by §15.5.

### 15.7 My errors (named by the review)

- **"Qualified"** for the 1,024 OBS items and 31 events. They passed a screen against S1. S2 shows 23 and 16 of them beyond
  budget.
- **"Converged"** for the intake, and "not a numerical effect" for the path gap. No numerical limit was measured.
- **"The books as tight as the baseline's".** All arms pass the declared gates. S2's host residual is 3.8 times the
  baseline's.
- **The mechanism reduced to two parts** (the coupling interval or the host's stepping). I left out the sub-models' step
  cap, which the schedule also sets.
- **The native-step counts read as the host's refinement.** They are costs with the discarded evaluations. The accepted
  steps are 366, 665 and 1,193.
- **`package_reading`**: it missed an unread arm behind a sensitivity (§15.4).
- **The S2 detection-bracket labels** that §3.4 promised were not produced: E read events for T, I and S1 only.
- **In this integration, a wrong code citation.** c64b62d said that W's sub-models are PlanarStack, and "corrected" the
  review's `radial.advance_to`. W's lumped contact uses RadialRichards, so the review's citation was right. Fixed in the next
  commit, before anything read it.
- **In this integration, two errors in my new tests,** both fixed before the code was committed. U12's items lacked
  `comparable`. U14 had an arithmetic slip in one datum.
