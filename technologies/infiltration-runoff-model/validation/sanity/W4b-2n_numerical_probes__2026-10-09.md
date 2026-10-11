# W4b-2n — the numerical probes: a dimensional closure meter, the interface loop at the dry-loam first wetting, and the host tolerance on the 3 m box (2026-10-09)

**Prereg:** `docs/plans/2026-10-09-W4b-2n-numerical-probes-prereg.md` (`2babb97`, committed before any build or run).
One §7 deviation, logged in `99871e0` before any run: R replays with D's own t_end and ends at the window.

**Authority:** Arik, 2026-10-09: "proceed" (the package), "proceed" (the build and runs), "proceed" (on AC power).

**Archive:** `~/parflow-runs/w4b2n/`. Every number below is read from there unless another source is named.
- `W4b2n_gates.json`, the registered summary;
- per stage: `W4b2n_A.json`, `W4b2n_T_fo_f1.json`, `W4b2n_D_rc_fo.json`, `W4b2n_D_rc.json`, `W4b2n_R_f1.json`,
  `W4b2n_R_f0.1.json`, `W4b2n_T_fo_f01.json`, `W4b2n_T_rc_f01.json`;
- the run directories, with `iterates.json` / `iterates.jsonl`, `coupled.npz` and (D) the chunk-start checkpoints;
- `logs/` (one log per stage, `chain.log`, `run_chain.sh`).

The factor-1 RC run is W4b-2's (`~/parflow-runs/w4b2/W4b2_V4_rc_loam_wet_L1.json`), read only. W4b-2's other archives
were read only, by stage A.

**Units:** m³ unless stated; L = 1e-3 m³; 1 mL = 1e-6 m³. Residuals are scaled by `tol_p` = 2e-4 m unless given in mm.
R is soil-only recharge.

**Labels.** Registered readings are reported as computed. Everything in §6 is **post hoc** and labelled so: it was
read from the archives after the readings, and it re-reads no gate.

**Codex review (2026-10-10).** Integrated in §12. Corrections are marked in place ("Review 2026-10-10"), with the
original wording kept. No gate, criterion, reading, prediction or cited archive changed.

**Codex follow-up review (2026-10-11).** Integrated in §13: two harness defects fixed, my water-limited outline
(§12.7) corrected, and the next steps re-ordered (§13.4 supersedes §12.8). Marked in place ("Follow-up 2026-10-11").
Again nothing registered changed.

## 0. Verdict

Nothing here re-reads a W4b-2 or W5-i criterion. **W4b-2 does not pass and W5-i is not readable; both stand.**

1. **A: "normalization" on all 11 runs where the old relative clause fails.** C_sub passes on all 18 W4b-2 coupled runs.
   The largest run total is E = 5.02e-12 m³ (V8 open L2), against a bound of ≥ 1e-6 m³. The relative clause's failures
   were a meter defect, not closure error.
2. **T1 PASS, bit-identical** to W4b-2's FO loam-wet L1 run and its featureless control (24 coupled arrays, the
   ledger, R = 2.275297777591346, the control's 5 arrays and books).
3. **D:**
   - D1 PASS: 136 (FO) and 164 (RC) native evaluations were byte-identical to W4b-2's.
   - The first limit chunk is k\* = 18 (FO) and 19 (RC), as predicted. Every 24-evaluation chunk ended **flagged**
     (FO 18–20, RC 19–21); each run then stopped by the stop rule after 3 flagged chunks.
   - **The registered cell is far band × slow contraction, not oscillating** (D_fo). D_rc's is drywell slice × slow
     contraction. The prediction, far band × stagnation, was not held.
   - **Post hoc (§6), that reading is wrong in substance.** At these chunks the interface map has no fixed point. The
     iterates cycle with period 3 between a no-flow contact and the fringe-wetted head contact. The registered metric
     read the cycle's phase as contraction. Those are my registration errors, named in §7.
     *Review 2026-10-10:* narrowed. The trace shows **observed period-3 branch switching, consistent with an inadmissible
     water-limited corner**; it does not show that no fixed point exists. The jump is the bottom's (0.286) plus the
     fringe's (0.158), not the fringe's alone (§12.2).
4. **R:**
   - R0 PASS: 72 iterate records bit-equal to D_fo's, times equal.
   - **R1 reads "partly".** All 3 chunks are still flagged at host factor 0.1. k\*'s retained final residual falls from
     8.39 to 2.40, which is ≤ 0.5 × R0's. The period-3 cycle persists at 0.1.
   - Cost against R0: wall 1.00×, native steps 1.00×, Newton iterations 1.61×.
   - Not held: the predictions "does not convert" and cost ≥ 2×.
   - *Review 2026-10-10:* the residual amplitudes fell, and **0 of 3 flags converted** (§12.3).
5. **T2-books reads "not resolved".** Three of the four runs are inside the 3.61 L threshold. The RC featureless control
   is not: −4.08 L.
   - The coupled runs come to −1.94 L (FO) and −0.73 L (RC).
   - Against factor 1, the books shrink 10.9× (FO coupled), 7.9× (FO featureless), 18.8× (RC coupled) and 6.8× (RC
     featureless).
6. **T2-sub passes** on all three runs.
7. **T2-R reads "the free-outlet deficit is not the host tolerance".** *Review 2026-10-10:* a directional reading (every f < 0.1
   reads so). The interpretation is now: the tested tenfold tightening improves conservation but moves recharge farther
   from the reference; it does not explain away the FO deficit (§12.6).
   - ΔR_fo = −16.51 L; f = −0.083 against the 198.70 L factor-1 deficit. Tightening moves R away from the reference.
   - ΔR_rc = −12.53 L.
   - The RC − FO increment's bias is +16.02 % at 0.1, against +15.59 % at factor 1.
   - Post hoc (§5.3): ΔR is 86 % (FO) and 96 % (RC) of the books change. So at factor 1, R carried 12.5–16.5 L of
     host-tolerance volume. That is 35–46 % of the 36.1 L loam difference V4 reads.
     *Review 2026-10-10:* "carried" is withdrawn. R moved by 12.5–16.5 L when the tolerance tightened. That is a sensitivity which
     is material on the decision scale. It is not an allocation of the books defect, and not an error of the dry − wet
     contrast (§12.6).
8. **T2-cost:**
   - FO coupled: wall 1.03×, native steps 0.875×, Newton iterations 1.55×.
   - RC: steps 0.886×, Newton 1.57×. The RC wall ratio (0.61) is confounded, because W4b-2's factor-1 run shared the
     machine with other runs.
   - Not held: the predicted 1.2–2.0× wall.
9. **Registration errors (mine, §7):**
   - D2c's contraction metric and the oscillation flag both misread a period-3 cycle.
   - The §4 class table assumed a continuous interface map with a fixed point.
   - *Review 2026-10-10:* errors 1 and 2 are corrected in part (§12.3). Also mine: the registered per-part maxima were not saved
     (§12.5).

## 1. A — the archived closure at segment resolution (`W4b2n_A.json`)

Here e = `seg_dS_sub` − (`seg_wet` + `seg_dry` − `seg_far`)·dt per segment per chunk, and g = |Q| + |F|. The meter is
`network/pids_network/exchange/closure.py`. The C_sub bound is 1e-6 m³ + 1e-8·G, so it is ≥ 1e-6 m³ on every run.

| run | E [m³] | E_net [m³] | G [m³] | max \|e\| [m³] | C_sub | old max | old fails: rows (t [d]) | segments | reading |
|---|---|---|---|---|---|---|---|---|---|
| V8 open L1 | 4.90e-13 | −4.30e-13 | 0.099 | 2.01e-14 | pass | 4.26e-11 | — | — | both pass |
| V8 open L2 | 5.02e-12 | −4.87e-12 | 0.098 | 2.02e-14 | pass | 1.99e-10 | — | — | both pass |
| V8 amp L1 | 2.48e-13 | +1.63e-13 | 0.084 | 6.66e-15 | pass | 4.48e-11 | — | — | both pass |
| V8 amp L2 | 1.46e-13 | −6.14e-16 | 0.084 | 8.30e-15 | pass | 8.14e-11 | — | — | both pass |
| N L1 | 1.26e-13 | −8.40e-14 | 0.129 | 3.96e-14 | pass | 6.60e-10 | — | — | both pass |
| N L2 | 1.61e-13 | −1.10e-13 | 0.132 | 2.68e-14 | pass | 6.73e-11 | — | — | both pass |
| N L4 | 5.72e-13 | −4.76e-13 | 0.133 | 2.66e-14 | pass | 4.51e-08 | 35 (0.0304) | 0–1 | normalization |
| V4 RC clay dry L1 | 1.33e-12 | +6.31e-13 | 2.785 | 1.91e-14 | pass | 2.04e17 | 1–70 (≤ 0.2105) | 0–20 | normalization |
| V4 RC clay wet L1 | 8.08e-13 | +4.35e-13 | 2.508 | 2.37e-14 | pass | 2.25e17 | 1–35 (≤ 0.1154) | 20 | normalization |
| V4 FO clay dry L1 | 6.95e-13 | +6.56e-13 | 0.821 | 1.39e-14 | pass | 4.31e-05 | 1–11 (≤ 0.0382) | 0–18 | normalization |
| V4 FO clay wet L1 | 4.18e-13 | +9.67e-14 | 0.573 | 1.69e-14 | pass | 9.41e-10 | — | — | both pass |
| V4 FO loam wet L1 | 4.59e-13 | −2.12e-13 | 0.958 | 1.49e-14 | pass | 1.33e-06 | 1–11 (≤ 0.0382) | 0–18 | normalization |
| V4 FO loam wet L2 | 4.30e-13 | +1.30e-13 | 0.958 | 1.15e-14 | pass | 1.90e-06 | 1–21 (≤ 0.0365) | 0–18 | normalization |
| V4 RC loam wet L1 | 6.13e-13 | +6.66e-14 | 2.764 | 1.46e-14 | pass | 3.39e17 | 1–100 (≤ 0.3377) | 0–20 | normalization |
| V4 RC loam wet L2 | 8.54e-13 | +1.46e-13 | 2.763 | 1.45e-14 | pass | 7.89e17 | 1–201 (≤ 0.3416) | 0–20 | normalization |
| V4long RC clay dry L1 | 1.78e-12 | +6.69e-13 | 4.993 | 2.20e-14 | pass | 2.04e17 | 1–70 (≤ 0.2105) | 0–20 | normalization |
| V4long RC clay wet L1 | 1.15e-12 | +4.05e-13 | 3.934 | 2.00e-14 | pass | 2.25e17 | 1–35 (≤ 0.1154) | 20 | normalization |
| V4long RC loam wet L1 | 8.79e-13 | −6.27e-15 | 5.845 | 2.16e-14 | pass | 3.39e17 | 1–100 (≤ 0.3377) | 0–20 | normalization |

- **No run reads "real closure error".**
  - "normalization": the 11 runs where the old clause fails.
  - "both pass": the other 7.
- **The prediction held:** "normalization" wherever the old clause fails, and C_sub on all 18 with E ≤ 1e-11 m³.
- **Segment 20 is the drywell; channels are 0–18 (FO) or 0–19 (RC).**
  - The drywell's old-meter values (~1e17) are the degenerate denominator on its inactive slices (F1).
  - The channels fail only in the first chunks, where the cumulative storage change and wall exchange are both small.
- **G nets each segment's wet and dry exchange.** It is therefore slightly below F3's chunk-level gross on the RC runs
  (loam wet L1: 2.764 against 2.774; clay wet L1: 2.508 against 2.511). The E values agree with F3's to within the
  last digit F3 gives.
- **A is segment-level.** It supplies no per-slice value for W4b-2's archives (F3). The per-part closures below (T1,
  D3, T2-sub) come from M29's part series.
- W5-i's dense S2 L1 is not metered: its archive lacks the series (the prereg's F3; `W4b2n_A.json` `note`).

## 2. T1 — identity at the registered tolerance (`W4b2n_T_fo_f1.json`)

- **Gate T1 PASS** (`T1.passes`):
  - the 24 coupled arrays of `coupled.npz` are bit-equal to W4b-2's, none missing;
  - the ledger is bit-equal;
  - R is bit-equal: 2.275297777591346;
  - the featureless control's 5 `control.npz` arrays are bit-equal, and so are its books.
- **With M28 / M29 on:**
  - M28 E = 4.65e-13 m³ on G = 1.030 m³; C_sub passes;
  - per part / segment consistency 2.7e-18 m³;
  - the old meter's maximum is 1.33e-6, at rows 1–11 (t ≤ 0.0382 d) on segments 0–18.
- **Books:** −21.13 L coupled, −23.87 L featureless (F5's values).
- **Wall:** 600 s in total (coupled 568.6 s, featureless 30.7 s). W4b-2's 1020 s and 48 s for the same arithmetic
  ran beside other runs. That is why §5.4 compares against T1 and not against W4b-2's walls.

## 3. D — the dry-loam first wetting (`W4b2n_D_rc_fo.json`, `W4b2n_D_rc.json`)

### 3.1 Identity and the stop

| | D_fo (FO loam dry L1) | D_rc (RC loam dry L1) |
|---|---|---|
| D1 (evaluations compared; byte-identical) | 136; PASS | 164; PASS |
| host evaluations per chunk | 0–14: 3 each; 15: 4; 16: 4; 17: 11; 18–20: 24 | 0–14: 3 each; 15: 4; 16: 20; 17: 12; 18: 11; 19–21: 24 |
| k\* (predicted) | 18 (18) | 19 (19) |
| D2a, status of each 24-evaluation chunk | 18, 19, 20 flagged | 19, 20, 21 flagged |
| stopped | "flagged", chunk 20, t 0.063364 d | "flagged", chunk 21, t 0.062496 d |
| wall | 322 s | 506 s |
| halvings / host restores | 7 / 115 | 10 / 142 |
| M28 E / G [m³] | 3.56e-13 / 6.905e-3; passes | 5.98e-13 / 6.584e-3; passes |
| per part / segment consistency | 1.4e-19 m³ | 6.8e-20 m³ |
| old meter max (rows) | 0.0198 (1–21) | 4.09e15 (1–22) |
| host books | −3.42 L | −3.54 L |

D2a answers the review's question: every chunk accepted at the 24th evaluation was accepted **flagged**. The prediction
held.

### 3.2 D2b–D2d at k\* and later

D_fo, k\* = 18. The scaled residual by iterate, per attempt (dt 0.003472, 0.001736, 0.000868 d):

| attempt | residual r₁ … r₈ | limiting (last 4) | ρ | class | floor (scaled / mm) |
|---|---|---|---|---|---|
| 0 | 17822, 8911, 149.8, 147.1, 75.2, 153.6, 50.3, 37.8 | far:1:0, far:0:0, far:0:0, far:15:0 | 0.712 | far band | 37.83 / 7.57 |
| 1 | 9643, 4425, 336.3, 397.4, 19.87, 18.88, 397.4, 19.84 | far:0:2 ×4 | 0.473 | far band | 18.88 / 3.78 |
| 2 (retained) | 5005, 2334, 147.0, 168.3, 8.42, 8.00, 168.3, 8.39 | far:0:2 ×4 | 0.473 | far band | 8.00 / 1.60 |

- **Aitken ω_in by iterate:**
  - attempt 1: —, 0.5, 0.924, 1.000, 0.05, 0.05, 1.002, 0.05;
  - attempt 2: —, 0.5, 0.937, 1.000, 0.05, 0.05, 1.003, 0.05.
- **The later flagged chunks are the same class:**
  - chunk 19: ρ 0.710, final residual 11.64 (2.33 mm), far band;
  - chunk 20: ρ 0.708, final residual 8.49 (1.70 mm), far band.
- **D_rc at k\* = 19:**
  - limiting `far:20:42` (the drywell's top slice) on every attempt's last four iterates;
  - ρ 0.471 / 0.470 / 0.473, so "slow contraction";
  - floors 8.66 / 5.37 / 14.93 scaled (1.73 / 1.07 / 2.99 mm);
  - chunks 20 and 21: drywell slice, ρ 0.471 and 0.709.
- **Oscillation flag:** none raised. The limiting component's raw residual changes sign on 3 of 7 pairs in D_fo's
  retained attempt (+ + + + − − + −).

**The registered reading D:**
- D_fo's cell is **far band × slow contraction, not oscillating**;
- D_rc's is **drywell slice × slow contraction, not oscillating**.

The prediction (far band × stagnation) was not held. §6 and §7 show why this reading should not be acted on.

### 3.3 D2e and D2f at k\*

**D2e, the host's native record.** The host is not what is struggling.
- D_fo at k\*: every one of the 24 evaluations ran on rung 0, with 2–4 native steps and 2–5 Newton iterations (≤ 2 per
  step). There were no step-tolerance stops and no failures.
- D_fo's three converged chunks before k\*:
  - chunks 15 and 16: 4–5 steps, 5–7 Newton;
  - chunk 17: 6–9 steps, 6–9 Newton.
- D_rc at k\*: 2–4 steps, 2–6 Newton, again with no stops and no failures.

**D2f, D_fo's retained attempt:**
- The availability correction applied on 5 of 8 iterates: F T T F T T F T.
- On the last iterate, all 19 segments are on the `head` contact, at a wet fraction of 0.4436; `network_full` is false.
- Σ E_proposal = 1.952 m³/d against the accepted 1.593 m³/d.
  - On attempts 0 and 1, it was 1.377 against 0.398 and 1.641 against 0.796.
  - The accepted exchange equals the chunk's inflow each time.

### 3.4 D3 — the drywell's slices (D_rc, M29 part series)

- **Of the 43 slices, 39 were inactive through the run:** e = g = 0, so C_sub passes on them.
- **4 were active,** with a total G of 1.81e-12 m³ and E ≤ 1.7e-16 m³ (`dw:20:42` carries almost all of it).
- **On the same run the old meter peaks at 4.09e15.** That is the degenerate denominator itself: the drywell held
  essentially no exchange in this window.

## 4. R — the tolerance at the first limit chunk (`W4b2n_R_f1.json`, `W4b2n_R_f0.1.json`)

- **The window:** from D_fo's checkpoint at the start of k\* = 18, t 0.060760 d, to 0.063364 d (3 chunks, deviation 1).
  Both factors stopped by "window".
- **Gate R0 PASS:** 72 iterate records, every numeric field bit-equal to D_fo's; chunk times equal.

**R1 at host factor 0.1, k\*:**

| attempt | residual r₁ … r₈ | ρ | floor (scaled / mm) |
|---|---|---|---|
| 0 | 16948, 8474, 148.7, 146.2, 74.7, 152.4, 49.96, 37.56 | 0.712 | 37.56 / 7.51 |
| 1 | 9246, 4597, 25.98, 84.12, 4.05, 3.85, 84.13, 4.03 | 0.468 | 3.85 / 0.77 |
| 2 (retained) | 4837, 2397, 21.56, 49.86, 2.39, 2.28, 49.85, 2.40 | 0.468 | 2.28 / 0.46 |

- **The reading is "partly".**
  - Flagged chunks: 3 at factor 0.1, 3 at factor 1. The first clause fails.
  - k\*'s retained final residual: 2.396 against R0's 8.392, which is ≤ 0.5×. The second clause holds.
  - The window's maximum flagged residual: 8.12 against 11.64.
- **Cost** (`R1.cost`):
  - wall 184.7 s against 184.0 s (1.00×);
  - native steps 296 against 296 (1.00×);
  - Newton iterations 500 against 311 (1.61×).
  - Neither run had a stop or a failure; both had 72 native runs.
- **The cycle is unchanged in form at 0.1:** high, low, low; high, low (84.12, 4.05, 3.85, 84.13, 4.03 on attempt 1).
  Only its amplitude fell.
- **R1 is not "infeasible".**

## 5. T2 — the tolerance on the 3 m box (`W4b2n_T_fo_f01.json`, `W4b2n_T_rc_f01.json`; factor 1: T1 and W4b-2's RC run)

None of the T2 runs stopped. All three had 0 flags.

### 5.1 Gate T2-books (threshold 3.61 L = 0.30 mm over 12 m²)

| run | factor 1 [L] | factor 0.1 [L] | reduction | \|books\| ≤ 3.61 L |
|---|---|---|---|---|
| FO coupled | −21.13 | −1.94 | 10.9× | pass |
| FO featureless | −23.87 | −3.03 | 7.9× | pass |
| RC coupled | −13.74 | −0.73 | 18.8× | pass |
| RC featureless | −27.64 | −4.08 | 6.8× | **fail** |

**The reading is "not resolved".** The predicted "resolved on all four" was not held.

The featureless controls' reductions (6.8–7.9×) are below F4's 16–21×, and below the coupled runs' own 10.9–18.8×.

### 5.2 Gate T2-sub

C_sub passes on all three runs:
- T_fo1: E 4.65e-13 m³ on G 1.030 m³;
- T_fo01: E 4.52e-13 on 1.027;
- T_rc01: E 9.21e-13 on 2.949.

The part series match the segment series to ≤ 8.2e-17 m³. The old meter fails on all three:
- 1.33e-6 at rows 1–11 (both FO runs);
- 3.39e17 at rows 1–102 (RC; the drywell's inactive slices).

### 5.3 Reading T2-R

| quantity | factor 1 | factor 0.1 | change |
|---|---|---|---|
| R_fo [m³] (reference 2.4740) | 2.275298 | 2.258793 | −16.51 L |
| R_rc [m³] (reference 3.3921) | 3.336546 | 3.324012 | −12.53 L |
| increment R_rc − R_fo [m³] (reference 0.91810) | 1.061248 (+15.59 %) | 1.065219 (+16.02 %) | +3.97 L |
| FO overflow / outlet / exchange [m³] | 0.254959 / 1.067754 / 0.397855 | 0.254405 / 1.065597 / 0.397790 | −0.55 / −2.16 / −0.06 L |
| RC overflow / exchange [m³] | 0.254211 / 1.432580 | 0.253749 / 1.430141 | −0.46 / −2.44 L |
| flags / halvings (FO; RC) | 0 / 4; 0 / 19 | 0 / 5; 0 / 19 | |
| chunks (FO; RC) | 191; 197 | 192; 198 | |

- **f = −16.51 / 198.70 = −0.083 < 0.1.** The reading is "the free-outlet deficit is not the host tolerance".
- **The prediction held:** f < 0.1, |ΔR_fo| ≤ 20 L, and an increment bias within 13–18 %.
- **f is negative.** Tightening moves R_fo further from the reference: the deficit grows from 198.70 to 215.21 L.

**Post hoc (labelled): where the tolerance volume went.** The arithmetic is on the files above.
- **FO:** the coupled books change by +19.19 L (−21.13 → −1.94), and R_fo by −16.51 L (86 % of it).
- **RC:** the books change by +13.01 L, and R_rc by −12.53 L (96 %).
- **So the factor-1 host's books error appears mostly as recharge.** 16.5 L (FO) and 12.5 L (RC) are 46 % and 35 % of
  the 36.1 L loam dry − wet difference that V4 reads.
- This supports the books gate's threshold, set against that difference: **at factor 1, the 3 m host cannot resolve
  V4's loam comparison.**
- *Review 2026-10-10:* both bullets are narrowed. The ratios are arithmetic, not an allocation: R is a storage diagnostic inside the
  balance, and paths and export moved too. What they show is that numerical sensitivity at factor 1 is material against
  V4's loam comparison. They do not give that contrast's error: dry loam has no completed run (§12.6).
- It does not show that the volume lands in R by mechanism. The two runs also differ in path.

### 5.4 T2-cost

| | FO factor 1 (T1) | FO factor 0.1 | ratio | RC factor 1 (W4b-2) | RC factor 0.1 | ratio |
|---|---|---|---|---|---|---|
| coupled wall [s] | 568.6 | 586.8 | 1.03 | 2579.4 (shared machine) | 1577.7 | 0.61 (confounded) |
| native runs | 541 | 554 | | 1113 | 1119 | |
| native steps | 2633 | 2305 | 0.875 | 4871 | 4318 | 0.886 |
| Newton iterations | 3214 | 4996 | 1.55 | 10095 | 15864 | 1.57 |
| step-tolerance stops / failures | 0 / 0 | 0 / 0 | | 0 / 0 | 0 / 0 | |
| featureless wall [s] / steps / Newton | 30.7 / 942 / 1025 | 35.6 / 768 / 1313 | 1.16 / 0.82 / 1.28 | 46.0 / — / — | 31.5 / 745 / 1161 | |

- **On the wet-loam 3 m box, factor 0.1 costs about 1.6× the Newton iterations.** It takes fewer native steps, and wall
  time is about flat.
- The prediction (1.2–2.0× wall) was not held: the wall came in below it.
- F4's clay-pad first wetting (3.6× steps, 5× Newton) does not transfer to this box.

## 6. Post hoc (labelled; not registered): why the loop cannot converge at the dry-loam first wetting

*Review 2026-10-10:* this section's "cannot converge", "no fixed point" and "from any V > 0" claim more than a short sampled
trajectory shows. Read them as observed period-3 branch switching, consistent with an inadmissible water-limited
corner (§12.2).

These readings are from `D_rc_fo/iterates.json` (chunks 12–18), `D_rc/iterates.json` (chunk 19) and
`R_f0.1/iterates.json`. The contact rules are in `network/pids_network/sidecar/coupler.py`:
- `_wall_bc` (`coupler.py:668`): V ≤ 0 gives `noflow` with wet fraction 0.
- `contacts` (`coupler.py:730`): at V > 0 the wet contact's area includes the fill's fringe, h_ae_f = −1/14.5 m.
  - For a channel, wet = (2·min(d − h_ae_f, D) + w) / (2D + w).
  - This is 0.444 in the limit d → 0⁺.
- `coupler.py:746`: the wall's condition is `head` when V > 0, and `noflow` otherwise.

**6.1 The trace (D_fo; sums over the 19 channels).** At each chunk start the network is empty: V = 0.
- From chunk 14 (t 0.048608 d) the chunk delivers inflow.
- The inflow is a volume per chunk, booked as a rate over the chunk's length: 0.398 m³/d at dt 0.003472 d, 0.796 at
  0.001736, 1.593 at 0.000868 (k\* = 18). A halving doubles it.
- Iterates fall into two states:

| state | V_mid_in | contact | wet | E_proposal [m³/d] | E accepted | V_mid_out |
|---|---|---|---|---|---|---|
| empty | ≤ 0 | `noflow` | 0 | 0 | 0 | ½ × the chunk's delivered volume (6.91e-4 m³ at k\*) |
| wet | > 0, however small | `head` | 0.443–0.449 | 1.38–2.25 (> inflow) | = inflow (availability correction) | 0 |

**The interface map has no fixed point at these chunks:**
- From the empty state, E = 0 sends the volume up.
- From any V > 0, the fringe-wetted head contact proposes more exchange than the inflow can supply. The correction caps
  it at the inflow, and the volume returns to 0.
- The physical answer is a corner: all delivered water infiltrates, the fill stays empty, and E = inflow at V = 0. In
  the map's formulation, V = 0 is the `noflow` branch, so that corner is reached only as a limit from above.

**6.2 Why chunks 14–17 converged and chunk 18 does not.**
- Chunks 14–16 converged in 3–4 iterates. Their last two iterates both stayed on the V > 0 side (final V_mid_in
  3.2e-13 to 4.1e-10 m³), both with E = inflow, so the host's response repeated.
- In chunk 17, attempt 0, iterate 3: Aitken's ω ≈ 1 extrapolated V_mid_in to −1.4e-15 m³ (from 3.9e-9). That landed on
  the `noflow` branch; the residual jumped from 1.01 to 37.83.
  - After that the iterates cycle. ω is clamped to 0.05 after the empty iterate, so V_mid_in = 0.05 × 6.69e-4. Two wet
    iterates follow. Then ω ≈ 1 extrapolates to V ≤ 0 again.
  - Attempt 0 ended at the limit. Chunk 17 converged on attempt 1 (dt 0.001736 d), at iterate 2, still on the wet side.
- From k\* = 18, every attempt starts empty (V = 0 at the chunk start), returns to the empty state at its third or
  fourth iterate, and then cycles with period 3 (empty, wet, wet). *Review 2026-10-10:* the branches do. The residual vectors
  repeat at lag 3 only on attempts 1 and 2; attempt 0's wet phase still falls (§12.3):
  - residuals 168.3 / 8.42 / 8.00 / 168.3 / 8.39 (attempt 2);
  - ω 1.000 / 0.05 / 0.05 / 1.003 / 0.05.
- The high residual is the host's far-band response to E = 0 against E = inflow: 30–80 mm at factor 1 (153.6 / 397.4
  / 168.3 scaled on attempts 0 / 1 / 2). Even the low residuals do not reach tol_p.
- **Halving cannot help.** The inflow rate doubles with each halving, the fringe-wetted proposal stays above it
  (1.38 → 1.64 → 1.95 m³/d), and the same two branches remain.
  *Review 2026-10-10:* withdrawn. Both registered halvings failed, but each doubled the delivery rate, so each changed the
  forcing along with the step. Neither a forcing-preserving subdivision, nor other damping, nor a larger budget is
  excluded (§12.2).

**6.3 RC.** D_rc's chunk 19 has the same structure.
- The channels switch between `noflow` and `head` exactly as FO's do.
- The drywell switches between `seepage` (V ≤ 0) and `head` (V > 0, wet 0.0233). Its accepted exchange is 0 in both
  states (proposal 0.063–0.123 m³/d).
- Its top slice, `far:20:42`, carries the limiting residual of the empty iterates: 935.2 / 541.6 / 315.6 scaled on
  attempts 0 / 1 / 2. The wet iterates' residuals are 15–46.

**6.4 R1 in this light.**
- At factor 0.1 the same period-3 cycle occurs: empty / wet / wet, with contacts `noflow` / `head` / `head`
  (`R_f0.1/iterates.json`, attempt 1).
- The host's response gap between the two states is smaller (84.1 against 397.4 scaled on attempt 1; 49.9 against
  168.3 on attempt 2). That is why the final residual fell 3.5× and the reading is "partly".
- The cycle is not removed. The tolerance is not this chunk's remedy: it shrinks the symptom, not the discontinuity.

**6.5 What this points to (a candidate, not a finding).**
- The limit at the dry-loam first wetting sits on the network side: the contact's discontinuity at the empty-to-wet
  transition.
  - The wet fraction jumps from 0 to the fringe's 0.444. *Review 2026-10-10:* 0.443350 is the bottom's 0.285714 plus the fringe
    sidewalls' 0.157635 (§12.2).
  - The availability correction then caps a proposal that the jump inflated.
- That is the §4 table's network-side entry ("the head–volume law at first wetting, the availability correction"). It
  is not the far band's accelerator, the entry the registered cell maps to.
- Not shown:
  - whether this persists through the rest of D's storm (both runs stopped at t ≈ 0.063 of 0.9 d);
  - whether a continuous contact law, or an admissible capacity-limited state (V = 0, E = inflow), would converge;
    *Review 2026-10-10:* a water-limited state must use each segment's own available supply, not a chain-wide E = inflow
    (§12.7);
  - what either would do to any V4 reading.

## 7. Registration errors (mine)

**1. D2c's contraction metric reads a period-3 cycle as contraction.**
- ρ = (r₈ / r₄)^(1/4) took r₄ from the cycle's high phase (168.29, an empty iterate) and r₈ from its low phase (8.39,
  a wet iterate). It returned ρ = 0.473, "slow contraction".
- Over one period the residual does not contract at all: r₇ / r₄ = 168.31 / 168.29.
- ρ is meaningful only for a monotone sequence. The registration should have tested for periodicity, or compared
  iterates a period apart.
- *Review 2026-10-10:* corrected. A contraction ratio does not need a monotone sequence. The error was reading a short ratio
  across two phases of a cycle as a stable contraction estimate (§12.3).

**2. The oscillation flag cannot see this cycle.**
- The flag counted sign changes of the limiting component's raw residual (≥ 5 of 7 pairs). That suits a period-2
  oscillation of one component.
- A period-3 (+, −, −) cycle gives at most 2 changes per 3 pairs. Here the limiting component also changed identity
  (`far:18:2` → `far:0:2`). The count was 3 of 7: "not oscillating".
- *Review 2026-10-10:* the change of identity is not an explanation. `attempt_reading` counts sign changes on one fixed
  component, the last limiting one's index (§12.3).

**3. The §4 class table assumed a continuous interface map with a fixed point.**
- Its rows (contraction, stagnation, growth, oscillation) are properties of an iteration toward a fixed point. Its
  columns (D2b's limiting class) name **where** the residual shows.
- Here the far band shows the host's response to a contact switch. It does not locate the cause.
- The registered cell's candidate, "more iterations or a better accelerator (the far band's own)", is therefore not
  supported. More iterations would continue the cycle, and halving does not remove it (§6.2).
- The table had a network-side entry, but keyed it only to fill head × stagnation or growth. It had no row for "no fixed
  point".

The registered reading stays as computed: far band × slow contraction, not oscillating. **Errors 1–3 mean it should
not be acted on.**

## 8. Predictions (prereg §3.6)

| item | prediction | outcome | held |
|---|---|---|---|
| A-2 | "normalization" wherever the old clause fails; C_sub on all 18 (E ≤ 1e-11 m³) | 11 normalization, 7 both pass; E_max 5.02e-12 | yes |
| T1 | bit-identical | bit-identical | yes |
| D1 | identical; k\* = 18 (FO), 19 (RC) | 136 / 164 identical; 18, 19 | yes |
| D2a | every 24-evaluation chunk flagged | 6 of 6 flagged | yes |
| D | far band × stagnation, not oscillating | far band × slow contraction, not oscillating (and §7) | **no** |
| R0 | bit-identical | 72 records bit-equal | yes |
| R1 | "does not convert"; cost ≥ 2× R0 | "partly"; wall 1.00×, Newton 1.61× | **no** |
| T2-books | resolved on all four | 3 of 4 (RC featureless −4.08 L) | **no** |
| T2-sub | passes on all three | passes on all three | yes |
| T2-R | f < 0.1 (\|ΔR_fo\| ≤ 20 L); bias 13–18 % at 0.1 | f −0.083 (−16.51 L); +16.02 % | yes |
| T2-cost | coupled wall 1.2–2.0× | 1.03× (Newton 1.55×) | **no** |

## 9. The §4 decisions this feeds (each Arik's call)

**A.**
- §4's row: "normalization" on every run where the old clause fails, so the relative clause is retired as a gate meter
  in favour of C_sub.
- W4b-2's closure-clause failures are reported as a meter defect. Its registered verdicts stand.
- C_sub is proposed for later registrations, not imposed.

**T, the books.**
- §4's row is "books not resolved": the 3 m hosts' books need another remedy (the linear solver or the time step)
  before V4 can be re-registered.
- *Review 2026-10-10:* that list left out further nonlinear tightening (my omission). The proposed next probe is the featureless
  pair at a registered factor 0.01, on a common archived schedule (§12.6).
- The miss is narrow and on one run: the RC featureless control, at 1.13× the threshold. Both coupled runs are within
  it by 1.9× and 4.9×.
- The cost side would have passed (≤ 2×). The featureless controls take 30–46 s per run, so any further books remedy
  can be measured on them cheaply.

**T, the deficit.**
- §4's row: f < 0.1, so the free-outlet recharge deficit is a modelling difference, not tolerance.
  *Review 2026-10-10:* "a modelling difference, not tolerance" is withdrawn. The tested tightening does not explain away the
  deficit; this one tolerance pair establishes no more than that (§12.6).
- The review's step-4 event budget (outlet, surface export, recharge, top-cell and network storage, their timing) is
  its diagnosis.

**D / R.**
- The registered cell maps to "more iterations or a better accelerator (the far band's own)". §7 says that mapping
  should not be followed.
- R1 "partly" is not in §4's mapping, which defines only "converts" and "does not convert".
- What the files support:
  - the tolerance reduces the residual at k\* but does not convert the flag, and does not remove the cycle;
  - the post hoc mechanism (§6) points to the network-side contact at the empty-to-wet transition.

**My recommendation for the next package (Arik's call).** One bounded registration of the first-wetting contact.
- Either a contact law continuous at V → 0, or the capacity-limited state (V = 0, E = inflow) made admissible.
- Tested by replay from D's checkpoints at the start of k\* (`D_rc_fo/checkpoints/c0019.npz` for k\* = 18,
  `D_rc/checkpoints/c0020.npz` for k\* = 19; c<k\*+1>, as prereg §3.4 and R used) with R's harness and M29's
  instruments, against D's flags.
- The dry-loam V4 runs cannot be read until the loop converges there.
- *Review 2026-10-10:* an RC replay-identity gate comes first, because R0 proved only the FO checkpoint. The candidate is a
  water-limited state on local availability (§12.7, §12.8).
- The review's steps 3 (W5's common control volume and surface routing) and 4 (the V4 / V8 event budgets) remain
  queued behind it, or ahead of it, as Arik orders.

## 10. What is not established

- **A cause for the dry-loam limit.** §6 is post hoc. No contact change was run.
- **Whether the cycle persists past t ≈ 0.063 d**, or recurs at later first wettings.
- **Whether W5-i's sparse non-convergence from chunk 0 is the same mechanism.** Its archive has no iterates. M29 now
  makes that checkable.
- **A host setting for the 3 m box.** Factor 0.1 leaves one featureless control outside the books threshold.
- **Any bound on a W4b-2 or W5-i quantity**, beyond A's meter reading.
- **The cause of the free-outlet deficit beyond the tolerance.**
- **Any spatial or temporal convergence.**
- **Per-slice closure on W4b-2's archives.** A is segment-level.
- *Review 2026-10-10:* **whether the dry-loam switching extends beyond the sampled states** (§12.2), and **any bound on R's
  numerical error**. T2 is one tolerance pair (§12.6).

## 11. Costs and conduct

**Walls:**

| stage | wall | predicted |
|---|---|---|
| A | 0.03 s | < 1 min |
| T1 | 600 s | ≈ 18 min |
| D | 322 + 506 s | ≈ 10 + 17 min |
| R | 184 + 185 s | ≈ 6 + ≤ 30 min |
| T2 | 623 + 1610 s | ≈ 30 + 75 min |

- The chain ran from 13:59:43 to 15:06:55 (`logs/chain.log`): ≈ 67 min of runs against ≈ 3 h predicted.
- No wall cap was reached, and no stage log shows an error.

**Conduct:**
- Every stage ran under `caffeinate -s -i` on AC power, in sequence, one process per stage, in fresh directories.
- Each JSON was written once. The save refuses an existing name.
- **Tests:** `network/tests/test_w4b2n.py` has 22 tests (`99871e0`, written first). The network suite had 358 passing
  at the build.

**The summary stage's T2-cost.**
- The prereg registers the native steps and Newton iterations against factor 1.
- The summary code was completed before its only run. It added the RC native counts (factor 1 from W4b-2's run
  directory) and the note that W4b-2's walls are confounded.
- This is reporting the prereg already registered, not a deviation. The code is committed with this record.

**Review 2026-10-10, conduct:**
- Prereg §2.1 registered per-part max |e| and max |e| / g. `meter_entry` saved only E and G, and this record did not
  say so. That was mine; §12.5 now reports both.
- The first write of `W4b2n_review.json` used a wrong population. It was moved aside before any citation (§12).

**Prereg §5:** no push without Arik's instruction.

## 12. Codex review integration (2026-10-10)

**The review.** `validation/sanity/W4b-2n_critical_review__2026-10-10.md`, written at `5b84bde`. Like every review file it
is untracked.

**How it was integrated.**
- **A new read-only stage.** `w4b2n.py --stage review` recomputed every number below from the archives. It wrote
  `W4b2n_review.json` and `logs/review.log` in 0.47 s; no native solver ran.
  - The stage's first write used the wrong population for the empty-iterate counts: it included the 42 iterates of
    the no-inflow chunks 0–13. It also lacked e and g at the max |e| / g entries.
  - That file was moved aside before anything cited it (`W4b2n_review.superseded-1.json`,
    `logs/review.superseded-1.log`). The stage was corrected, test first, and rerun.
- **The harness fixes** from the review's §4 and §5, which are its programme's step 1. Tests were written first:
  `test_w4b2n.py` gained 17 tests and one superseded test was replaced, so it now has 38. The network suite reads 374
  passed, 3 skipped, 2 xfailed (358 passed at the build); the cases suite reads 207 passed.
- **Nothing registered changed:** no gate, criterion, reading, prediction or cited archive.
  - The fixed summary code, run on the stage JSONs, reproduces `W4b2n_gates.json` exactly (`gates_reproduced`; also a
    test).
  - The registered readings stand. Corrections are marked in place ("Review 2026-10-10"), with the original wording
    kept.

**Disposition.** Every value I checked reproduces, and no finding is rejected. On five points I add precision or push back
(§12.7).

| review | finding | reproduced | disposition |
|---|---|---|---|
| §1 | M28 retires the relative meter as a gate. T1 / D1 / R0 and the JSONL / JSON agreement hold | yes (E_max 5.02e-12 m³) | accepted |
| §2 | The local mechanism, and chunk 18's trace (attempt 2, iterates 3–7) | yes, every value (§12.1) | accepted. Added: every return to the empty branch came from ω ≥ 1 and landed below 0 |
| §2 | The jump is not all fringe: bottom 0.285714 + fringe 0.157635 = 0.443350 | yes (§12.2) | accepted. §6.5 corrected |
| §2 | "No fixed point" and "any V > 0" are not shown | — | accepted. Narrowed to observed switching, with the conditional argument in §12.2 |
| §2 | "Halving cannot help" is too broad | — | accepted. Withdrawn |
| §2 | A water-limited state before an area taper; local availability, not a chain-wide E = inflow; the drywell as counterexample | yes: drywell proposal 0.063–0.123 m³/d, accepted 0 | accepted. On the taper see §12.7 |
| §3 | T2-R's label is directional, from one pair; schedules 191 / 192 and 197 / 198 chunks | yes (§12.6) | accepted. Reading kept; interpretation adopted |
| §3 | The 86 / 96 % are not an allocation; the 36.1 L comparison is sensitivity, not error | — | accepted. "Carried" and "cannot resolve" narrowed |
| §3 | The featureless probe at 0.01 on a common schedule; the decision table omitted further nonlinear tightening | — | accepted as a proposal. The omission was mine |
| §4 | The logger loses a failing chunk (chunk 0 entirely) | yes (`w4b_ladder.py` as landed) | fixed (§12.4) |
| §5 | A non-finite closure passes; part shapes broadcast | yes; a 1e308 overflow also passed | fixed (§12.4) |
| §5 | A stopped run still gets T2-books / T2-sub readings; R1 does not need its window | yes (`w4b2n.py` as landed) | fixed. The archived gates are unchanged |
| §5 | The prereg's per-part maxima were not saved | yes | admitted (conduct, §11). Computed now (§12.5) |
| §5 | Segment resolution can hide cancellation; neither meter verifies exchange accuracy | — | accepted |
| §6 | Use lag-2 / lag-3 distances and branch sequences. §7's "monotone" and the identity point are wrong | yes (§12.3) | accepted. §7 errors 1–2 corrected |
| §6 | R1: zero of three flags converted | yes | added (§0 item 4) |
| §7 | The bounded programme | — | accepted, with an order (§12.8) |

### 12.1 The chunk-18 trace (review §2)

`W4b2n_review.json` → `traces.D_fo`, attempt 2 (dt 0.000868 d). E = every channel's contact `noflow`; W = every
channel's `head`. Volumes [m³] and rates [m³/d] are sums over the 19 channels.

| it | branch | V_mid_in | min V_mid_in | V_mid_out | E_proposal | accepted | resid | ω_in | wet (min) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | E | 0 | 0 | 6.91315e-4 | 0 | 0 | 5004.66 | — | 0 |
| 1 | W | 3.457e-4 | 1.639e-5 | 0 | 1.971926 | 1.592892 | 2334.32 | 0.5 | 0.445716 |
| 2 | W | 2.176e-5 | 1.032e-6 | 0 | 1.951101 | 1.592892 | 146.98 | 0.937 | 0.443499 |
| 3 | E | −3.069e-10 | −1.631e-11 | 6.91315e-4 | 0 | 0 | 168.288 | 1.000014 | 0 |
| 4 | W | 3.457e-5 | 1.639e-6 | 0 | 1.951921 | 1.592892 | 8.416 | 0.05 | 0.443586 |
| 5 | W | 3.284e-5 | 1.557e-6 | 0 | 1.951811 | 1.592892 | 7.996 | 0.05 | 0.443575 |
| 6 | E | −9.703e-8 | −5.156e-9 | 6.91315e-4 | 0 | 0 | 168.313 | 1.002955 | 0 |
| 7 | W | 3.447e-5 | 1.635e-6 | 0 | 1.951915 | 1.592892 | 8.392 | 0.05 | 0.443586 |

Rows 3–7 match the review's table. The inflow is 1.592892 m³/d on every iterate.

**Added, from `empty_iterates`, over every chunk that delivers inflow:**
- **The returns to the empty branch.** Every one after an attempt's start came from an update with ω ≥ 1, and every one
  landed at a strictly negative channel V_mid_in:

  | run | returns, negative / total | smallest ω |
  |---|---|---|
  | D_fo | 20 / 20 | 1.0000004 |
  | D_rc | 26 / 26 | 1.00000003 |
  | R at ×0.1 | 18 / 18 | 1.00001 |

- **Attempt starts.** The attempts' first iterates (14 / 18 / 9) sit at exactly V = 0, the chunk-start state.
- **No iterate was mixed** (some channels `head`, others `noflow`).
- The 42 iterates of the no-inflow chunks are counted apart.

**Precision on "the Aitken weight can exceed one".**
- ω = 1 exactly would give V_mid = V_mid_out = 0, which is also on the `noflow` branch (V ≤ 0). After a wet iterate
  whose output is 0, any ω ≥ 1 reaches the empty branch; ω > 1 makes the volume negative.
- So clipping at 0 would land on the same branch, as the review says.

**The drywell (D_rc, k\* = 19).**
- Its proposal on the wet iterates is 0.063 / 0.088 / 0.123 m³/d (attempts 0 / 1 / 2). Its accepted exchange is 0 on
  every iterate, and its V_mid_in stays ≤ 1.4e-6 m³.
- The channels' supply is not the drywell's.

### 12.2 What the trace supports (review §2)

- **Withdrawn:** "the interface map has no fixed point" (§0 item 3, §6.1), "from any V > 0" (§6.1), §6's title
  "cannot converge", and "halving cannot help" (§6.2).
- **What stands:** observed period-3 branch switching at the first limit chunks. It is consistent with an
  inadmissible water-limited corner: V = 0, with all the local supply infiltrating.
- **What would make it general (not tested).**
  - On the channel component, the sampled map takes two values:
    - V_mid ≤ 0 → V_mid_out = ½ the delivered volume;
    - every sampled V_mid > 0 → V_mid_out = 0. These range from about 1e-6 to 2e-5 m³ per segment (sums 2.2e-5 to
      3.5e-4 m³).
  - **A fixed point needs a ponded state.** It must be a positive-volume state whose proposal is at or below the local
    supply.
  - **What the samples show.** At far pressures that are nearly self-consistent (the wet pairs, 8 scaled, ≈ 1.6 mm),
    the proposal is 1.95 m³/d against a supply of 1.59.
  - **The missing step.** If the proposal is nondecreasing in V at a fixed far pressure, no positive state is a fixed
    point; head and area both grow with depth. Neither that monotonicity nor the far response off the sampled
    trajectory was tested.
- **The halvings.** Both registered halvings failed. Under the pending convention each one doubled the delivery rate,
  so each changed the forcing along with the step.
  - Not excluded: a forcing-preserving subdivision, other damping, or a larger budget.
  - Chunks 14–16 met tol_p while approaching zero from the wet side.
- **The jump's anatomy.**
  - The d → 0⁺ wet fraction is 0.443350. It is the bottom's w / (2D + w) = 0.285714 (w 0.25 m, D 0.3125 m) plus the
    fringe sidewalls' 2·(1/14.5) / (2D + w) = 0.157635. At the smallest sampled volume it was 0.443499.
  - Removing the fringe would still leave the bottom's jump.
  - These are geometric fractions, not an attribution of the exchange error.

### 12.3 The convergence diagnosis (review §6)

Lag distances are on the full scaled residual vectors, in a fixed component order (`traces`):
d_L(i) = max|r_i − r_{i−L}| / max(|r_i|, |r_{i−L}|).

| attempts | branches | lag 3, i = 6, 7 | lag 2, i = 7 | lag 1, i = 6, 7 |
|---|---|---|---|---|
| D_fo k\* 1, 2 | EWWEWWEW | 1.0e-4–3.2e-3 | 0.047–0.048 | 1.0 |
| D_rc k\* 0, 1, 2 | EWWEWWEW | 2.6e-5–3.2e-3 | 0.049–0.052 | 1.0 |
| R ×0.1, k\* 1, 2 | EWWEWWEW | 6.9e-4–1.7e-2 | 0.051–0.054 | 1.0 |
| D_fo k\* 0 and R ×0.1 0 | EWEWWEWW | 0.66, 0.50 | 1.2 | 1.3, 0.25 |

**Reading the table.**
- **Period 3 on full vectors.** The EWWEWWEW attempts repeat with period 3 to ≤ 1.7 %. Lag 2 compares the two wet
  iterates of one phase, which differ by one ω = 0.05 step.
- **D_fo's attempt 0 is not periodic.** Its branch pattern is periodic from iterate 2, but its vectors are not: the
  empty phase repeats (lag 3 at i = 5: 0.025), while the wet phase's residuals still fall (147.1, 75.2, 50.3, 37.8).
- **So §6.2's "cycles with period 3"** holds for the branches everywhere, and for the vectors on the later attempts
  only.

**Corrections to §7:**
- **Error 1.** A contraction ratio does not need a monotone sequence. The error was reading a short ratio across two
  phases of a cycle as a stable contraction estimate.
- **Error 2.** `attempt_reading` counts sign changes on one fixed component, the index of the last limiting one. The
  change of argmax identity therefore does not explain the count. The count still cannot see a period-3 pattern (≤ 2
  changes per 3 pairs).

**R1.** The residual amplitudes fell, and **0 of 3 flags converted** (`R1_flags`). "Partly" is correct under its rule;
it is not a solve. A small iterate update alone is not convergence either.

### 12.4 The harness fixes (review §4, §5; tests first)

**1. The iterate stream.**
- **Where:** `w4b_ladder.IterateLog`, `run_logged`, `read_iterates_jsonl`, and the new `Coupler.iterate_sink`.
- **Format:** `iterates.jsonl` is now an event stream (schema `iterates-events-1`). Each event is flushed and fsynced as
  it is written, and the file must not already exist.
- **The events:**
  - `header`: the schema, the settings, and the start checkpoint's time and source. R's caller adds the checkpoint's
    path and SHA-256.
  - `names`: the residual's component names.
  - `iterate`: an M17 record, written as soon as the coupler appends it, after its native solve and before the next.
  - `update`: fields set later (omega_out, …).
  - `commit`: the chunk's retained iterate and its flag. *Follow-up 2026-10-11:* wrong as a "booked chunk". It was
    emitted at the interface's acceptance, before the host step, the read-back and the bookkeeping. It is now split
    into `accept` and `chunk_commit` (schema `iterates-events-2`, §13.2).
  - `end`: ok, stopped or exception (with the error), written in a `finally`.
- **The reader** keeps the records of a chunk without a commit apart (`partial`). It reports a missing `end` (a kill)
  and a cut last line.
- **Failure tests:**
  - an injected exception in chunk 0 after 5 evaluations: the vectors, ω and attempt identity survive, nothing is
    committed, and `end` reads "exception";
  - a kill: no `end`, and a truncated last line;
  - a failure in chunk 2: chunks 0–1 are committed and the partial chunk is kept apart;
  - the sink is bit-identical to no sink;
  - the reader reads W4b-2n's schema-1 archives, which stay as they are. On all seven new runs it returns records
    equal to `iterates.json`: 541 / 554 / 1119 / 136 / 164 / 72 / 72, the review's counts (checked at integration).
- **The wall cap is soft:** it is checked at chunk ends, and this is now documented. A bound on a single native
  evaluation was not built.

**2. M28's input contract** (`closure.py`).
- **The defects, reproduced first:**
  - `closure_meter([[0]], [[inf]], [[0]])` passed;
  - the (2,1) / (2,3) / (2,1) inputs passed as (2,3);
  - entries of 1e308 passed, with E = G = inf.
- **The contract now:**
  - the terms must share one 2-D shape, with no broadcasting;
  - terms and tolerances must be finite, and the tolerances ≥ 0;
  - e, g and the totals must stay finite (an overflow raises);
  - an empty series raises unless `allow_empty` is given;
  - inactive parts still pass.
- `segment_terms` now requires finite, strictly increasing times and one row per time.

**3. Stopped runs in the summary** (`summary_of`). *Follow-up 2026-10-11:* incomplete. Only the tighter runs were
checked before T2-R, and the absence of a stop reason was taken as completion. Fixed in §13.1.
- A stopped T run's T2-books and T2-sub read "not readable (stopped)", with its values kept under `partial`.
- R1 needs a passing R0 and both windows completed. "Infeasible" is checked first, as registered.
- On W4b-2n's complete runs the recomputed gates equal the archived file.

**4. T2-R's classifier** is documented as directional (`t2_reading`) and kept as registered.

### 12.5 M28 per part (review §5; prereg §2.1's registered maxima)

From the archived part series (`M28_per_part`). Locations are (part, chunk); g is the gross turnover at the max |e| / g
entry [m³].

| run | E [m³] | max \|e\| [m³] (where) | max \|e\| / g (where; g there) | active parts |
|---|---|---|---|---|
| T_fo_f1 | 4.654e-13 | 1.49e-14 (wet:18, 173) | 1.33e-6 (dry:18, 0; 2.5e-9) | 38 / 38 |
| T_fo_f01 | 4.524e-13 | 1.45e-14 (wet:18, 172) | 1.33e-6 (dry:3, 0; 2.5e-9) | 38 / 38 |
| T_rc_f01 | 9.213e-13 | 1.62e-14 (wet:7, 177) | 1.0 (dw:20:2, 0; 1.95e-18) | 83 / 83 |
| D_rc_fo | 3.565e-13 | 3.90e-15 (dry:3, 16) | 0.0194 (dry:1, 0; 1.9e-14) | 38 / 38 |
| D_rc | 5.983e-13 | 7.37e-15 (dry:18, 13) | 1.0 (dw:20:0, 0; 5.2e-20) | 44 / 83 |
| R_f1 | 5.63e-14 | 1.68e-15 (wet:0, 0) | 5.25e-7 (dry:16, 2; 5.8e-10) | 38 / 38 |
| R_f0.1 | 5.42e-14 | 1.65e-15 (wet:0, 0) | 5.26e-7 (dry:5, 2; 5.8e-10) | 38 / 38 |

- **Every part's |e| per chunk is ≤ 1.7e-14 m³.**
- **The relative maximum reaches 1 only where g ≤ 2e-18 m³:** drywell slices at chunk 0, where |e| = g at round-off.
  That is the degenerate case the dimensional criterion exists for.
- **E matches the saved M28 E** on the five runs that saved one. R's stage saved none.
- **Retained from the review:**
  - Segment resolution can hide cancellation between parts, and A's 18 archives have segment resolution only.
  - Neither meter verifies exchange accuracy, the host's water balance, or conservation across a change in the wet /
    dry partition. M28 meters the booked sub-model march at its applied weights.

### 12.6 The tolerance readings (review §3)

**The numbers** (`T2_R_split`):
- Signed recovery f = −0.0831; the absolute sensitivity |ΔR_fo| / deficit is the same 0.0831.
- The FO deficit grows from 198.70 L to 215.21 L.
- |ΔR| is 0.457 (FO) and 0.347 (RC) of the 36.1 L loam difference.
- Chunk counts: 191 → 192 (FO) and 197 → 198 (RC).

**The interpretation adopted** (the registered reading is kept): **the tested tenfold tightening improves conservation
but moves recharge farther from the reference. It does not explain away the FO deficit.**
- It is one tolerance pair, run through the full adaptive algorithm: native steps and chunk schedules both differ.
  It is not an error bound.
- No plateau, temporal convergence, or matching reference convergence is shown.

**What the 12.5–16.5 L shift is, and is not.**
- It is the amount R moved when the tolerance tightened. That sensitivity is material on the decision scale.
- It is not an allocation of the books defect. R is a storage diagnostic inside the balance, and paths and export moved
  too.
- It is not an error of the dry − wet contrast. Dry loam has no completed run.
- A future contrast needs sensitivity checks on both operands and a stated combined error budget. Two 3.61 L
  allowances would sum to 7.22 L only if they were error bounds; closure residuals are not.

**The next tolerance probe** (a proposal).
- The prereg's "another remedy" list (§9) omitted further nonlinear tightening; that was my omission.
- The review's probe is accepted as a proposal: the featureless FO / RC pair at a registered factor (0.01), with a cost
  stop, on a common archived chunk schedule.
- The controls run on given times (`run_control(…, times)`), so factor 0.1 and 0.01 can run on the factor-1 times of
  T1 and of W4b-2. That separates the setting from the schedule.

**Precision on the review's §1** ("without the predicted wall-time penalty"):
- That was measured on FO only (1.03×). RC's wall ratio is confounded.
- Newton iterations rose 1.55–1.57× on both.

### 12.7 Where I add to or push back on the review

1. **Wall cost:** FO only (§12.6).
2. **ω ≥ 1, not only ω > 1,** reaches the empty branch (§12.1).
3. **The taper: I disagree with the mechanism, not the conclusion.** *Follow-up 2026-10-11:* the review accepts the
   mechanism with a qualification I accept. Mine is an equilibrium argument. Finite storm windows, competing outlets
   and moisture-dependent capacity can change the integrated infiltration as well as its timing, so it guarantees
   nothing for this coupled transient problem.
   - The review: forcing the area smoothly to zero "could suppress legitimate infiltration through the bottom of a
     barely ponded trench". In a supply-limited chunk a taper with capacity → 0 as V → 0 would not suppress
     infiltration. The fill would pond to the small V_eq at which capacity(V_eq) = supply, and infiltrate the supply
     from there.
   - The taper's real costs, all set by the regularization scale:
     - an artificial ponded storage;
     - a delay of order V_eq / supply;
     - a split of the flux over the wall that the taper sets rather than the physics.
   - The review's test (state the physical meaning; check sensitivity to the scale) is the right one. I agree an
     explicit water-limited state is preferable.
4. **The water-limited state, framed.** *Follow-up 2026-10-11:* an outline, not a scheme. Its notation mixes a volume
   (A_k) with rates (E_k, C_k), and it double-counts soil supply. It does not say which V is complementary to capacity.
   Corrected in §13.3. It is the switch infiltration makes under rainfall: limited by supply before
   ponding, by capacity after.
   - **Notation, per segment k:**
     - A_k = the local available supply over the chunk, all signed: start storage, pending delivery, link transfers,
       outlets, returns, soil supply;
     - C_k = the capacity, C_k(V_k, Ψ);
     - E_k = the accepted exchange.
   - **The admissible states:** V_k ≥ 0, E_k ≤ C_k, and V_k·(C_k − E_k) = 0 (complementarity). So either the fill is
     empty and E_k = A_k ≤ C_k, or it holds water and E_k = C_k.
   - **What the candidate must still register at V = 0:** where on the wall the supply enters the host (the layer
     weights). E is fixed, but its distribution is not. The fill's fringe inventory must be booked (the review's
     caution).
   - **This is not a chain-wide E = inflow.** The drywell (§12.1) is the counterexample.
5. **The conditional argument for generality** (§12.2).

### 12.8 Next (the review's programme; Arik's call)

*Follow-up 2026-10-11:* superseded by §13.4. The comparator below must be strictly under-relaxed (ω < 1); ω = 1 can
reach exactly zero, by my own §12.1. The candidate is registered only after the probe reads.

1. **Done here:** the interpretation, and the harness fixes (the review's step 1).
2. **RC replay identity.** Replay `D_rc/checkpoints/c0020.npz` in a fresh process with unchanged physics; FO's R0
   stands. The drywell-checkpoint test restores `dw_E` but never advances a resumed RC trajectory.
3. **The empty-transition probe, then one candidate.**
   - **The probe:** on the restored local states, at exactly zero and at small positive trial volumes, with a
     consistent far response. A relaxation-only comparator (ω ≤ 1) runs as a comparator, not a candidate.
   - **The candidate:** one registered water-limited state (§12.7), replayed at both first-limit windows.
   - **Its checks:**
     - nonnegative storage and local availability;
     - consistent host, network and sub-model fluxes;
     - M28 and the interface residual;
     - zero supply, supply below and above capacity, wet-soil return, and the hydrostatic equilibria;
     - a small resolved first-wetting comparison, for amount and timing.
   - **The delivery convention:** the registered pending convention for the primary A/B. Any held-rate subdivision
     is a separate experiment that conserves the undelivered remainder.
4. **Independent of 2–3:**
   - the featureless tolerance probe (§12.6);
   - the archived FO / RC event budget, on the same footprint and times: rain, surface and subsurface export, outlet,
     soil, top-cell and network storage, and pending, with each internal exchange counted once.
5. **Then:**
   - a successful candidate through first wetting and a short rain-off and rewetting;
   - the dry-loam FO / RC runs to completion;
   - a temporal check.
6. **W5:** the common control volume, the surface-routing mini-test, and an instrumented first sparse chunk. The event
   stream now keeps a failing first chunk.

**My recommendation:**
- Steps 2 and 3 as one package, with 2 as its identity gate (minutes: FO's R0 window took 184 s). Preregister it first.
- Step 4's event budget needs no native runs. It can go first or alongside, as you order.

## 13. Codex follow-up review integration (2026-10-11)

**The review.** `validation/sanity/W4b-2n_followup_critical_review__2026-10-11.md`, written at `9ea6bb6`. It supplements
the 2026-10-10 review and, like every review file, is untracked.
- **What it checked independently:**
  - the branch returns, 20 / 26 / 18 empty-branch returns, all after ω ≥ 1;
  - the lag-3 vectors;
  - all seven per-part closure totals and maxima (largest |e| 1.62235e-14 m³);
  - JSONL = JSON on all seven archives.
- **It finds two remaining harness defects**, asks for a complete time-discrete specification of the water-limited
  candidate, and re-orders the pathway.
- **Nothing registered changed.** No native solver ran for the review or for this integration. The recomputed gates
  still equal `W4b2n_gates.json` (the reproduction test passes). The review sees no reason to rerun the original
  experiments to give their archives the new log schema; I agree.

**Disposition.**

| review | finding | reproduced | disposition |
|---|---|---|---|
| §1 | The revised claims reproduce; keep the corrections | their independent checks | accepted |
| §2 | A stopped baseline still gets an ordinary T2-R; the cost ratios are unqualified | yes, at `9ea6bb6`: with only T1 stopped, T2-R read "…not the host tolerance" with f = −0.0831 and fo_wall was computed | fixed (§13.1) |
| §3 | `commit` marks the interface's acceptance, not a booked chunk | yes, at `9ea6bb6`: after a read-back failure in chunk 0, all 11 records read as committed and 0 as partial | fixed (§13.2) |
| §4 | The water-limited candidate is an outline: units, signed exchange, the midpoint proxy, the capacity's dependencies | — | accepted. My errors are named, plus one addition from the code (§13.3) |
| §5 | My pushback accepted, with one qualification on the taper | — | accepted (§12.7 marker) |
| §6 | The pathway: the map probe before the candidate; a strictly under-relaxed comparator; the tolerance pair on one schedule | — | accepted. §13.4 supersedes §12.8 |

### 13.1 A comparative reading needs eligible operands (review §2; tests first)

**The defect.** I reproduced it at `9ea6bb6` in a scratch worktree, on the summary tests' synthetic fixtures.
- **Setup:** stop only the factor-1 FO baseline, at t = 0.4 d.
- **Result:** T2-books read "not readable (stopped)". T2-R still read "the free-outlet deficit is not the host
  tolerance", with f = −0.0831, and the FO cost ratio was computed.
- **The archive:** the archived baseline completed, so the archived result stands.

**The fix** (`w4b2n.summary_of`). A comparative reading now needs positive evidence that every operand completed and is
comparable; the absence of a stop reason is not enough.
- **Completion** (`run_problems`), per full run:
  - no stop;
  - the coupler's and the host's clocks within 1e-9 d of the requested endpoint;
  - the registered host tolerance factor.
- **Comparability** (`cross_problems`):
  - one requested endpoint across the operands;
  - one construction (soil, level, IC, `long`);
  - each compared pair is the same run and kind.
- **Which operands each gate checks:**
  - T2-R and T2-cost check all four operands, W4b-2's RC run included. T2-R also needs T1's identity.
  - T2-books and T2-sub check the three T runs. T2-books compares no run against T1, so T1's identity does not gate it.
  - R1 (`window_problems`): each run's times must cover [t_start, t_end], not just name "window" as the stop reason,
    on its registered factor (1 / 0.1). Both runs must share the window, k* and source.
- **On failure:**
  - **The reading:** "not readable (…)", naming the first of: stopped, the baseline identity failed, not complete,
    not comparable.
  - **What is kept:** `ineligible` lists each reason, and `partial` keeps the measured values.
  - **T2-cost** reads "withheld (…)" and keeps the raw native counts and walls.
  - **R1, when not readable or infeasible,** puts its cost under `cost_partial`.

**Tests.** No comparative gate is read in any of these cases:
- the baseline stopped alone;
- its identity failed alone;
- both clocks complete on a different requested endpoint;
- the host clock short with no stop reason;
- a different tolerance factor;
- a different level;
- W4b-2's RC run short, or on a different IC;
- R: times short of a named window, no stop reason with the window unreached, different windows, a wrong factor.

**Limits.**
- The T JSONs carry no start time. All T runs start at t = 0 from the registered IC, so start identity is checked
  only for R. The next driver should record t_start.
- W4b-2's RC run has no identity gate in W4b-2n: it is the cited archive itself. The RC replay identity is §13.4
  step 2.

### 13.2 Acceptance is not a booked chunk (review §3; tests first)

**The defect.**
- **Where:** `Coupler._iter_commit` ran when the interface loop ended. That was before:
  - the host step (with feedback that excludes the host);
  - `_readback`, which can legitimately reject a clock mismatch, an excess removal or a negative capture;
  - the pending update, the clock and the chunk series.
- **Reproduced at `9ea6bb6`:** an injected read-back failure in chunk 0 left all 11 of its records reported as
  committed, 0 as partial, and an exception `end`. On the review's mock chain it was 1 record; it is the same defect.

**The fix.** There are now two events, and the schema is `iterates-events-2`.
- **`accept`:** the interface loop's selected iterate. It sets `retained`.
- **`chunk_commit`:** (k, t, dt, t_end, flagged), emitted after the read-back and the chunk's bookkeeping, and before
  the stop rule. The prescribed-history loop emits it after its bookkeeping.
- **The reader** returns `accepts` and `commits` apart.
  - A chunk's records count as `records` only after its chunk commit.
  - An accepted but unbooked iterate stays in `partial` with `retained` true. It is kept as diagnostic evidence.
- **`iterates-events-1` is refused, with the reason.** No archive of it exists; there is no event-schema
  `iterates*.jsonl` under `~/parflow-runs`. W4b-2n's schema-1 archives read unchanged.

**Tests:**
- a read-back failure, and a host-step failure, after acceptance in chunk 0: 11 partial records, the last retained,
  one acceptance, no commit;
- a read-back failure in chunk 2: chunks 0–1 booked, and chunk 2's accepted iterate partial;
- a successful run: each commit carries the run's clock (t and t_end equal `res.times`) and its flag;
- the superseded schema is refused;
- the sink stays bit-identical to no sink;
- the prescribed-history loop: one acceptance and one chunk commit per chunk, on the run's clock
  (`test_w4b1e_timing.py`).

### 13.3 The water-limited candidate: what §12.7 got wrong, and what its registration must specify (review §4)

**My errors in §12.7 item 4:**
1. **Units.** A_k is a volume over the chunk; E_k and C_k are rates. "E_k = A_k" mixed them.
2. **A double count.** A_k included the soil supply, but E_k is the signed net exchange, which already contains it.
3. **A missing step.** The inequalities do not give E = A on an empty segment. That needs the balance and a stated
   endpoint state.
4. **Which V.** The complementarity was put on "V_k" without saying which. The interface's
   V_mid = (V_start + V_end)/2 is not the state at which a segment empties or begins to pond.

**Accepted: the registration must specify, before any build:**
- **The balance:** the segment balance in m³ over the chunk (the review's template), with every transfer defined on
  the actual discretisation.
- **The exchange:** either signed net exchange or two directional transfers, each booked once. Soil-to-fill supply is
  distinct from network-to-surface return.
- **The complementary volume:** which volume is complementary to capacity, and how within-chunk emptying and ponding
  onset are resolved. The options are substeps, a chunk split, or a justified implicit approximation whose timing
  error is measured.
- **The capacity:** its dependencies (the restored sub-model state, dt, the trial head, the far pressure) and the
  flux-boundary solve under a supply limit.
  - The layer weights and the fringe inventory are physical choices.
  - Gross directional transfers are metered as well as the net.
- **Acceptance:** only when nonnegative storage, local balance, contact admissibility and the host / interface
  residual all pass at the same retained state.
- **Two tests added:** initially ponded depletion within a chunk; ponding onset within a chunk.

**My addition** (from reading the code; no run): part of the machinery already exists.
- **The solver's substep cap.** The network solver caps each backward-Euler substep's exchange at
  min(E, V_n/dt + I) (`solver.py:114`).
  - The cap counts storage at the substep start plus prescribed inflow. It does not count same-substep link inflow.
  - So, in the head branch, an initially ponded segment that empties within the chunk is already resolved in volume
    at the substep scale.
- **The correction.** `Coupler._correct` then re-advances the wet sub-model under a flux wall equal to the accepted net
  (`wet_only_flux`). That is already a flux-boundary solve under a supply limit.
- **What neither does:**
  - at V_mid ≤ 0 the contact is no-flow and E = 0, so the cap never binds and no flux wall is applied. This is
    §12.1's empty branch;
  - the flux wall is spread over the contact chosen at V_mid.
- **So the candidate's real content is the empty-with-supply branch and the flux's distribution.** Its registration
  should say whether it builds on the cap and the correction or replaces them.
- **Two discretisation choices to state:**
  - the cap's exclusion of same-substep link inflow (it matters for a segment fed only by links);
  - the step's clip of V to [0, V_max] after its Newton solve. The candidate's balance must show the clip inactive,
    or book it.

### 13.4 Next (the follow-up's pathway; supersedes §12.8; Arik's call)

1. **Done here:** the harness fixes and their regressions (the pathway's step 1).
2. **RC replay identity.** Replay `D_rc/checkpoints/c0020.npz` in a fresh process, with unchanged physics and the new
   logger. Trajectory, ledger and window identity are required before any RC candidate is compared. The drywell
   checkpoint test checks only restoration.
3. **The empty-transition map probe, plus one relaxation-only comparator.**
   - **The probe** measures two maps, which are not to be confused: a root of the first is not a fixed point of the
     second.
     - The local map, with the far pressures fixed: it measures the contact discontinuity.
     - The coupled map, with the host's response included.
   - **Its conduct:** restored chunk-start states throughout, with the trial-volume range and the evaluation budget
     registered in advance.
   - **The comparator** is strictly under-relaxed, ω < 1. That keeps V_mid > 0 from a positive trial, whereas ω = 1
     can reach exactly zero (§12.1).
     - It keeps the undamped residual and every state constraint, and compares evaluation cost.
     - A small damped step is not convergence, and no storage floor is tuned.
   - **If the probe is inconclusive, that is the reading.** It is not a finding that no fixed point exists.
4. **One fully specified water-limited candidate (§13.3),** registered after step 3 reads.
   - It is replayed on the FO and RC windows.
   - It needs balance, admissibility, the residuals, and a bounded native cost.
   - Then depletion, rain-off and rewetting.
   - The pending delivery is unchanged in the primary comparison.
5. **Independent of these:**
   - **The archived event budget:**
     - matching footprints and storm / recession windows;
     - top-cell and network storage, and pending, included;
     - each internal transfer counted once;
     - RC − FO labelled a construction contrast.
   - **The featureless tolerance pair:** factors 0.1 and 0.01 on the same archived schedule for each geometry.
     - The existing ×0.1 controls ran on their own coupled schedules, so they cannot be the 0.1 arm.
     - It checks recharge, storage and exports as well as closure.
     - A plateau would justify a setting, not establish convergence.
6. **After those gates:** a small resolved first-wetting comparison; then the dry-loam FO / RC runs to completion and a
   temporal refinement.
7. **W5's restart:** a common footprint control volume, a routing mini-test, and an instrumented first sparse chunk.

**My recommendation:**
- Steps 2 and 3 as one preregistered package, with step 2 as its identity gate.
- The event budget alongside; it needs no native run.
- Step 4 is registered only once step 3 has read.

**Tests and conduct.**
- **Tests:** `test_w4b2n.py` gained 9 tests and five tests were updated, so it now has 47; `test_w4b1e_timing.py`
  gained one. The network and cases suite
  counts are in the commit message. No native run, archive write or push was made for this integration.
- **Conduct:** both defects were in fixes I had just made and called done (§12.4). The first assumed that "not
  stopped" means "complete". The second named the event `commit` at the wrong point in the chunk.
