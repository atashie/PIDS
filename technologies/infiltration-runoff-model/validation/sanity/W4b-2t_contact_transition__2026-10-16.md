# W4b-2t — the contact transition: record

**Date:** 2026-10-16.
**Prereg:** `docs/plans/2026-10-15-W4b-2t-contact-transition-prereg.md` (ba336ba), as amended by §7 deviations 1–2 (a88dd4d,
logged at B before any native run). **Code:** a88dd4d (M36, M37, `parflow/cases/w4b2t.py`, `network/tests/test_w4b2t.py`).
**Archive:** `~/parflow-runs/w4b2t/` (`W4b2t_B.json`, `W4b2t_R_<attempt>.json`, `W4b2t_S.json`, `W4b2t_X_<attempt>.json`,
`W4b2t_gates.json`; run directories `R_*`, `S_*` (+ `probe_records.json`), `X_*`). Read only: `~/parflow-runs/w4b2c/K_fo/`,
`~/parflow-runs/w4b2q/C2/`. Every number below is read from those files; the tables were generated from them by script.

**Review.** Codex's review (2026-10-16) is integrated in §8, with an archive-only supplement (`W4b2t_review.json`).
Corrections are marked in place ("Review 2026-10-16"), and the original wording is kept. No gate, reading or prediction
changed.

## 0. Result

**Overall reading (§3.4): "supports a continuity correction"**:
- K62, K68, C66 and C71 read "the transition";
- C64 reads "the transition (slow)".

**Predictions:** P1–P6 and P8 hit; **P7 and P9 miss** (C64's registered replay converged at it 10). A miss stays a miss.

**In one paragraph.**
- **The registered rule.** At all five attempts the registered contact map is discontinuous at the limiting segment's
  threshold V_thr = 2.8664078567e-3 m³. The proposal E_j jumps by 8.5–9.4 L/d. That is exactly the area ratio:
  E(+δ1)/E(−δ1) − 1 = 0.1666668 on every attempt, against 1/wet − 1 = 0.1666667, and all of it is in the wet exchange.
  The limiting far pressure jumps by 0.71–1.34 mm, which is 3.6–6.7 tol_p.
- **The fill step.** At the attempt's last iterate the fill step points across the threshold from both sides.
- **With three times the iterations,** the registered loop still does not converge on four attempts:
  - K62 and C71 cycle with period 2, K68 with period 6, and C66 irregularly;
  - each crosses the threshold 3–5 times in its last 8 iterates;
  - C64 converges at it 10.
- **The comparator.** M36 "area" keeps the dry model closed and the wet fraction physical. Its map is continuous across
  V_thr,j: E jumps by 7e-9 m³/d and the far pressure by ≤ 1e-9 m. All five attempts converge in 3–4 evaluations.
  - *Review 2026-10-16:* continuous at these states only, where no dry wall carried any exchange. Where the dry soil at the
    wall is wetter than h_ae,f, the closure at U = 0 switches Ed off, and the total E jumps (§8.1). "Physical" means the
    existing geometric formula, with the exchange placed in the band layers (§8.4).

**What it does not establish (prereg §4):**
- that "area" is physically right;
- anything about a window run (none was made);
- convergence elsewhere;
- anything about the 81.88 L subsurface intake gap.

**Two things the reader must weigh (§6):**
- **Deviation 2 decided readability.** As registered, X0 and S4 would have made every attempt "not readable (construction)"
  or "area not continuous", because "area" also changes the 3–8 other segments sitting at U = 0.
  - *Review 2026-10-16:* accepted as a correction to the measurement definition. The result reads "as amended before native
    runs" (§8.2).
- **The safeguard was never exercised at these states.** The rule without the override ("off") released nothing.

## 1. What ran

| stage | what | wall | native runs | outcome |
|---|---|---|---|---|
| B | `tests/test_w4b2t.py` (19), network suite, cases suite | 2378 s | — | 19 / 19; 615 passed, 2 skipped; 207 passed: **all pass** |
| R | the five attempts at max_iter 24, registered contact | 178 s | 107 | gate I passes on all five |
| S | the probe at each chunk start (M0, S0, 32 local, 8 native per attempt) | 315 s | 40 | M0, S0, X0 pass on all five |
| X | the five attempts at max_iter 24, M36 "area" | 28 s | 16 | X1 converges on all five |
| summary | §3.4 with §7 deviation 1 | — | — | "supports a continuity correction" |

**Conduct.**
- **Runs:** about 8.7 min in all, against ≈ 15 min predicted. Every run was on AC power under `caffeinate -s -i`, in fresh
  directories; nothing was moved aside.
- **Deviations:** two were logged before any native run (§7 of the prereg; §6 here), plus one erratum to deviation 2's list
  (§6.1).

## 2. R — the registered replays (`W4b2t_R_<attempt>.json`)

**Gate I passes on all five,** on all three clauses:
- **records:** iterates 0–7 equal the archive on the 26 fields, and omega_out on 0–6;
- **native:** 8 of 8 complete decks and `press.00001` files byte-equal;
- **start:** the clock equals the checkpoint's t, and the stream header carries the checkpoint's path and SHA-256.

| attempt | j | gate I (records / decks / start) | R1 | evaluations | resid it 8-23 (min, max) | switches from it 2 | last 8 | last V_j - V_thr (mL) | last branch | wall (s) |
|---|---|---|---|---|---|---|---|---|---|---|
| K62 | 13 | True / 8 of 8 / True | not converged in 24 | 24 | 3.96, 6.72 | 12 | 3 | +0.225 | U = 0 (wet 1.000000) | 43 |
| K68 | 15 | True / 8 of 8 / True | not converged in 24 | 24 | 1.36, 3.62 | 14 | 5 | +0.073 | U = 0 (wet 1.000000) | 33 |
| C64 | 9 | True / 8 of 8 / True | converges at it 10 | 11 | 0.92, 6.13 | 5 | 4 | +0.107 | U = 0 (wet 1.000000) | 19 |
| C66 | 14 | True / 8 of 8 / True | not converged in 24 | 24 | 1.42, 4.25 | 15 | 4 | -0.049 | physical (wet 0.857136) | 43 |
| C71 | 8 | True / 8 of 8 / True | not converged in 24 | 24 | 2.14, 3.56 | 12 | 3 | +0.149 | U = 0 (wet 1.000000) | 40 |

**Reading the table.**
- **The cycles.** From it 8, K62's residual alternates between 6.70–6.72 and 3.96–4.66, settling to 6.72, 4.15, 6.70,
  4.15 from it 18. C71's alternates between 3.55–3.56 and 2.14–2.36 from it 8. K68 repeats a 6-cycle (1.36, 2.63, 2.39, 3.62, 2.18, 3.62) from it 10. C66 stays irregular between 1.42 and 4.25.
- **The limiting component** is the archived one, `far:j:0`, on every iterate from it 8.
- **Where the loop ends.** On every attempt it ends within −0.05 to +0.23 mL of V_thr. Its last iterate is on the U = 0
  branch, except C66, which ends on the physical branch with wet = 0.857136.
- **C64** converges at it 10 (resid_max 0.92), after 4 more switches.

## 3. S — the frozen-state sweep (`W4b2t_S.json`)

**The gates and the threshold.**
- **M0 passes on all five.** The four identity evaluations reproduce the archived iterates 0 and 7 on W4b-2e's field
  lists, and Ψ0, dt, inflow and V equal the archived iterate 0's.
- **The native files (reported).** The it 0 host run's complete deck and `press.00001` are byte-equal to the archive's.
  The it 7 host run's `press.00001` is byte-equal to the archived it 7's, under another run name.
- **S0 passes:** V_thr = 2.8664078567050407e-3 m³ on all five (45 bisection steps). That is 1.9e-17 m³ from the closed form
  n_f A (D − 0.0625 + h_ae,f), and U(V_thr − 1e-10) = 6.3e-9 m.

**S1 (the contact jump) and S2 (the fill step), local, registered** (E in m³/d; f = V_mid,out − V_mid at x_ref):

| attempt | M0 (4 of 4) | S0 | V_thr - closed form (m^3) | J_E (m^3/d) | K_E | E(+d1)/E(-d1) - 1 | J_E split Ew / Ed | Ed(-d1) | F_dry(-d1) -> (+d1) (m^3/d) | S2 | f(-d1), f(+d1) (mL) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| K62 | True | True | 1.9e-17 | 0.00943 | 3.9e-08 | 0.1666668 | 0.00943 / 0.0 | 0.0 | -0.0144 -> 0.0 | crossing | +0.695, -0.520 |
| K68 | True | True | 1.9e-17 | 0.00875 | 3.7e-08 | 0.1666668 | 0.00875 / 0.0 | 0.0 | -0.0132 -> 0.0 | crossing | +0.337, -0.592 |
| C64 | True | True | 1.9e-17 | 0.00920 | 3.8e-08 | 0.1666668 | 0.00920 / 0.0 | 0.0 | -0.0254 -> 0.0 | crossing | +1.272, -0.098 |
| C66 | True | True | 1.9e-17 | 0.00900 | 3.7e-08 | 0.1666668 | 0.00900 / 0.0 | 0.0 | -0.0141 -> 0.0 | crossing | +0.340, -0.735 |
| C71 | True | True | 1.9e-17 | 0.00850 | 3.6e-08 | 0.1666668 | 0.00850 / 0.0 | 0.0 | -0.0315 -> 0.0 | crossing | +0.637, -0.627 |

- **S1 reads "discontinuous at U = 0" on all five.** J_E is 2.35–2.45e5 times K_E. The jump is entirely Ew; Ed is exactly 0
  on both sides.
- **Why Ed is 0.** At −δ1 the dry model has a seepage wall, but the soil next to it is drier than h_ae,f, so the seepage face
  carries nothing.
- **What does change at the switch** is the dry model's far exchange F_dry, which goes from −0.013 to −0.031 m³/d to 0
  (§5.3).
- **`wet_share_L47`** goes from 0 at −δ1 to 1/7 at +δ1 under the registered rule.
- **S2 reads "crossing" on all five,** with no root of the fill component between the sampled points on either side. The
  step's size: +0.34 to +1.27 mL below V_thr, and −0.10 to −0.74 mL above it.

**S3 (the far response, coupled, registered) and S4 (the comparator), with X0:**

| attempt | S3: J_psi (mm) | J_psi / tol_p | K_psi (mm) | resid_max at -d1 / +d1 | S4: J_E^A (m^3/d) | J_psi^A (m) | S4 | registered-form J_psi^A (m) [dev. 2] | X0 | other segments at U = 0 at x_ref |
|---|---|---|---|---|---|---|---|---|---|---|
| K62 | 1.342 | 6.71 | 0.0062 | 3.76 / 2.95 | 7.4e-09 | 9.1e-10 | area continuous | 1.44e-04 | True | [10, 11, 12] |
| K68 | 0.725 | 3.63 | 0.0035 | 3.61 / 0.19 | 7.0e-09 | 5.0e-10 | area continuous | 8.70e-05 | True | [7, 8, 9, 10, 11, 12, 13, 14] |
| C64 | 1.228 | 6.14 | 0.0058 | 4.84 / 1.30 | 7.3e-09 | 8.3e-10 | area continuous | 1.21e-04 | True | [10, 11, 12] |
| C66 | 0.849 | 4.24 | 0.0040 | 1.07 / 3.18 | 7.2e-09 | 5.7e-10 | area continuous | 9.08e-05 | True | [9, 10, 11, 12, 13] |
| C71 | 0.712 | 3.56 | 0.0035 | 1.75 / 1.81 | 6.9e-09 | 5.0e-10 | area continuous | 8.19e-05 | True | [9, 10, 11, 12, 13] |

- **S3 reads "far discontinuous" on all five.**
  - J_Ψ is 3.56–6.71 tol_p and K_Ψ is 0.017–0.031 tol_p.
  - The largest J over every far component is the limiting one, `far:j:0`, on every attempt.
  - At x_ref, the coupled residual changes across V_thr,j by up to 3.5 (C64: 4.84 → 1.30). On K68 it drops to 0.19, below
    tolerance, at V_thr + δ1. The fill step there (−0.59 mL) sends the trial back below V_thr.
- **S4 reads "area continuous" on all five** (deviation 2's form). J_E^A is 6.9–7.4e-9 m³/d, about 8e-7 of J_E. J_Ψ^A is
  5.0–9.1e-10 m, 2.5–4.6e-6 tol_p.
  - *Review 2026-10-16:* this is continuity at inactive dry walls. Ed is exactly 0 on every segment and point of S (§8.1).
- **The registered form** |Ψ_j^A(+δ1) − Ψ_j(−δ1)| is 0.82–1.44e-4 m, which is 0.41–0.72 tol_p and above the 0.1 tol_p
  threshold. It is almost entirely Ψ_j^A(−δ1) − Ψ_j(−δ1): the other segments' rule change at fixed V_j (§6).

**X0's clauses 2 and 3, the "off" rule and the implied sub-model storage:**

| attempt | X0 clause 2: max L(1-wet)|dS_d| (m^3) | clause 3: max |wet - physical| | wet range at +delta | 'off' at +delta: Ed, release (m^3) | implied storage jump at the switch, registered / area (m^3) |
|---|---|---|---|---|---|
| K62 | 5.7e-17 | 0.0e+00 | 0.8571429 - 0.8585865 | 0.0, 5.7e-17 | -1.25e-04 / -2.5e-11 |
| K68 | 1.5e-17 | 0.0e+00 | 0.8571429 - 0.8585865 | 0.0, 1.5e-17 | +1.14e-04 / +2.3e-11 |
| C64 | 1.6e-17 | 0.0e+00 | 0.8571429 - 0.8585865 | 0.0, 1.6e-17 | -3.67e-05 / -7.4e-12 |
| C66 | 1.3e-17 | 0.0e+00 | 0.8571429 - 0.8585865 | 0.0, 1.3e-17 | +1.68e-06 / +3.4e-13 |
| C71 | 1.6e-18 | 0.0e+00 | 0.8571429 - 0.8585865 | 0.0, 1.6e-18 | +3.33e-04 / +6.7e-11 |

- **X0 passes on all five.**
  - Clause 1 (deviation 2): segment j's own quantities are equal at all 6 −δ points. The whole records are not, because of
    the neighbours.
  - Clause 2: the closed dry model's storage change is ≤ 5.7e-17 m³, and Ed = F_dry = 0 exactly.
  - Clause 3: wet equals the physical formula exactly (0.0 difference) and lies in [6/7, 1).
  - The coupled "area" −δ1 point equals the registered one on segment j as well.
- **The "off" rule releases nothing at these states:** Ed = 0 and a storage change ≤ 5.7e-17 m³. The release W4b-1c
  deviation 6 guarded against needs a dry-model soil wetter than h_ae,f at the wall, and these states have none.
- **The implied sub-model storage L·[wet·S_w + (1 − wet)·S_d]** jumps at the registered switch by −0.125, +0.114, −0.037,
  +0.002 and +0.333 L. This is a re-weighting of the two models' unbooked storage (F1), not water moving through any ledger.
  Under "area" it is ≤ 7e-11 m³.
  - *Review 2026-10-16:* that is the jump at the switch only. A continuous wet fraction still re-weights the unbooked storage
    from chunk to chunk (§8.3). Neither is a loss from the host or the network balance.

## 4. X — the comparator replays (`W4b2t_X_<attempt>.json`)

| attempt | X1 | resid_max by iterate | evaluations | last V_j - V_thr (mL) | last wet_j | closed dry models checked / failures | wall (s) |
|---|---|---|---|---|---|---|---|
| K62 | converges at it 2 | 1099.023, 549.531, 0.143 | 3 | +3.669 | 0.857672 | 9 / 0 | 6 |
| K68 | converges at it 2 | 375.905, 187.967, 0.161 | 3 | +4.757 | 0.857830 | 26 / 0 | 4 |
| C64 | converges at it 3 | 936.031, 467.838, 1.445, 0.078 | 4 | +4.137 | 0.857740 | 27 / 0 | 6 |
| C66 | converges at it 2 | 616.027, 308.031, 0.183 | 3 | +4.265 | 0.857759 | 15 / 0 | 5 |
| C71 | converges at it 2 | 286.158, 143.145, 0.400 | 3 | +5.305 | 0.857909 | 6 / 0 | 6 |

**Reading the table.**
- **X1 converges at it ≤ 7 on all five,** in 3 evaluations (C64: 4). That is faster than K_fo's halved attempts, which took
  4 iterates. The first two iterates are the sequential scheme and the first relaxed step. The third, at Aitken ω = 1.0003–1.0018
  (C64: the fourth, at 0.997), meets the tolerance.
- **The end state.** The limiting segment ends at U = 0 with a physical wet fraction of 0.8577–0.8579, 3.7–5.3 mL above
  V_thr. The registered rule never retains that state.
  - *Review 2026-10-16:* X changes every segment at U = 0, lowers the exchange there (wet 0.858 against 1) and moves the
    solution above V_thr. It shows that the changed map converges, not that the registered solution was computed more
    accurately (§8.2).
- **The dry closures.** Every closed dry model on every iterate has Ed = Ed_proposal = 0 exactly and is labelled `noflow`:
  6–27 segment-iterates per attempt, no failures.

## 5. The combined and overall readings (`W4b2t_gates.json`)

| attempt | I | M0 | S0 | X0 (all) | S1 | S3 | S4 | R1 | R last 8 | X1 | combined |
|---|---|---|---|---|---|---|---|---|---|---|---|
| K62 | True | True | True | True | discontinuous at U = 0 | far discontinuous | area continuous | not converged in 24 | 3 | converges at it 2 | **the transition** |
| K68 | True | True | True | True | discontinuous at U = 0 | far discontinuous | area continuous | not converged in 24 | 5 | converges at it 2 | **the transition** |
| C64 | True | True | True | True | discontinuous at U = 0 | far discontinuous | area continuous | converges at it 10 | 4 | converges at it 3 | **the transition (slow)** |
| C66 | True | True | True | True | discontinuous at U = 0 | far discontinuous | area continuous | not converged in 24 | 4 | converges at it 2 | **the transition** |
| C71 | True | True | True | True | discontinuous at U = 0 | far discontinuous | area continuous | not converged in 24 | 3 | converges at it 2 | **the transition** |

X0 is read over all five attempts, as §1 requires; it passes on each.

**Overall: "supports a continuity correction."**

### 5.1 Predictions

| | claim | confidence | outcome |
|---|---|---|---|
| P1 | gate I passes on all five | high | **hit** |
| P2 | M0 and S0 pass on all five | high | **hit** |
| P3 | S1 discontinuous, E ratio − 1 in [0.165, 0.170] | high | **hit** (0.1666668 on all five) |
| P4 | S2 crossing on all five | moderate–high | **hit** |
| P5 | S3 far discontinuous, J_Ψ ≥ 2 tol_p | moderate | **hit** (3.56–6.71 tol_p) |
| P6 | X0 passes and S4 area continuous | moderate–high | **hit** (S4 in deviation 2's form; §6) |
| P7 | R1 not converged in 24 on all five | low | **miss** (C64 converges at it 10) |
| P8 | X1 converges at it ≤ 7 on all five | moderate | **hit** (it 2–3) |
| P9 | "the transition" on all five, overall "supports" | low–moderate | **miss** (C64 reads "the transition (slow)"; the overall reading still "supports") |

### 5.2 What the readings establish, and what they do not

**Established, at these five attempts:**
- The non-convergence is the registered override's area jump at U = 0.
- The contact map jumps by exactly the 1/7 perimeter (1/6 of E).
- The far response jumps by 3.6–6.7 tol_p, while a continuous version of the same map converges in 3–4 evaluations.
- The registered loop, given 24 iterations:
  - stays in limit cycles across the threshold on four attempts;
  - needs 11 evaluations on the fifth.
- *Review 2026-10-16:* narrowed. The wet-area discontinuity at U = 0 is an evidenced cause. Removing it throughout the tested
  map resolves these five replay failures. X is global, so it does not isolate the limiting segment as the only cause, and a
  tolerance-satisfying iterate is not proof of an exact fixed point (§8.2).

**Not established** (prereg §4, unchanged):
- that "area" is physically right: the dry layer-47 portion's no-contact and the band placement of the wet portion's
  exchange are choices;
- any trajectory effect, since no window was run;
- convergence at any other chunk;
- anything about the 81.88 L subsurface intake gap, the onsets, the depletions or the exit;
- that a fixed point of the registered coupled map exists or not off the sampled ray. On K68 one sampled point is below
  tolerance (§3).

### 5.3 What a correction's registration would have to carry (from these readings; for Arik's call, §7)

- **The storage guarantee is untested here.**
  - "off" released nothing at all five states, so these attempts cannot show that a candidate keeps the guarantee.
  - The candidate must keep the closure, as "area" does, and the window test must check it wherever a dry model is closed
    with soil wetter than h_ae,f.
- **The dry model's far exchange F_dry still switches at closure under "area":** −0.013 to −0.031 m³/d at −δ1, 0 at +δ1.
  - It does not enter the host or the network solve. It enters only the coupler ledger's `far_field` diagnostic, so the
    loop's map is continuous without it.
  - A candidate should state it as a remaining switch, or make it continuous.
  - *Review 2026-10-16:* the dry exchange Ed can switch the same way, and Ed does enter the host and the network solves. Its
    weight L·(1 − wet) tends to 1/7 on FO, not 0. Here Ed was 0 on both sides, but on an active dry wall the closure switches
    it off (§8.1).
- **"area" changes every segment at U = 0, not only the stuck one** (3–8 of them at x_ref here). A window test therefore
  changes the trajectory wherever the fringe reaches the top cell. This is the registered §4 design ("the registered
  observables against C2's as a sensitivity, not a validation").
- **The re-weighting.** The registered rule's switch re-weights the unbooked sub-model storage by up to 0.33 L per switch at
  these states; "area" removes it. Under the books item of §4, the candidate's record should show the implied storage
  across the run's transitions.
  - *Review 2026-10-16:* "area" removes the jump at U = 0 only. The chunk-to-chunk re-weighting term remains under a
    continuous wet fraction, and `dS_sub` does not carry it (§8.3).

## 6. Deviations, and their effect on the readings

**Deviation 1** (prereg §7, logged at B before any run):
- **What it fixed:** the combined reading's labels for "R stalled without switching" and for a failed run, the order of the
  steps, and the switch counts.
- **Effect:** none on the outcome. No attempt read "unlabelled" or "not readable (run)". The four unconverged R runs have 3–5
  switches in their last 8 iterates.

**Deviation 2** (prereg §7, logged at B before any run; my registration error). It restated:
- X0 clause 1, to segment j's own quantities;
- S4's far term, to the "area" map across V_thr,j.

**Effect: decisive for readability.** Under the clauses as originally registered:
- **X0 clause 1** would fail on all five, by construction: the whole "area" record at −δ differs from the registered one
  at 0 of 30 points equal, because 3–8 other segments sit at U = 0 at x_ref. Every attempt would then read "not readable
  (construction)", and the overall reading would be "partial".
- **S4's far term** would read "area not continuous" on all five: 0.41–0.72 tol_p against 0.1 tol_p, almost entirely the
  neighbours' rule change at fixed V_j.

**How it was found and logged.**
- The deviation was found by a failing mock test at B and confirmed from the archive's `u_sum`, which is an input, not a
  reading.
- It was committed (a88dd4d) before B's result and before any native run.
- It added no evaluation and changed no threshold. What it changed is which comparison measures continuity across V_thr,j.
- A reviewer should judge whether the restatement is the registration's intent.
  - *Review 2026-10-16:* the review accepts the restatement as a correction to the measurement definition, committed before any
    native reading and with no tolerance relaxed (§8.2).

### 6.1 Erratum to deviation 2's list (2026-10-16, after S; no rule changed)

Deviation 2 listed the attempts' **full** U = 0 sets at x_ref, which include segment j where j itself is at U = 0. The other
segments at U = 0 (`W4b2t_S.json`, `X0.other_U0_at_x_ref`) are:

| attempt | other segments at U = 0 |
|---|---|
| K62 | 10–12 |
| K68 | 7–14 |
| C64 | 10–12 |
| C66 | 9–13 |
| C71 | 9–13 |

The substance (3–8 other segments) is unchanged.

## 7. Next (each Arik's call)

1. **A Codex review of this package** before anything is built on it. Recommended, because deviation 2 decided readability
   and the reading supports changing a registered safeguard.
2. **The next registration under the §4 decision rule:** a continuity correction tested alone against C2 over the window to
   t_b, with identical host tolerance (×0.01), schedule (K_fo's), feedback and construction.
   - It starts from M36 "area", renamed as a candidate, with §4's requirements plus §5.3's.
   - Record §10.7 step 3 (the numerical gap) would then run on whichever construction is chosen.
   - *Review 2026-10-16:* replaced by §8.7, the review's practical sequence.
3. **Nothing here changes the registered contact, any registered run, or W4b-2q's readings.**

## 8. Codex review integration (2026-10-16)

**The review.** `validation/sanity/W4b-2t_critical_review__2026-10-16.md`, written at `bf67c83`. Like every review file, it
is untracked.
- **What it checked independently:**
  - it reran `test_w4b2t.py`, `test_w4b2q.py` and `test_w4b2e.py` (87 passed);
  - it recomputed the overall summary, and the five attempts' S0–S4 and X0 readings from `S_*/probe_records.json`;
  - it rechecked gate I on all five: the 40 decks and `press.00001` files, the iterate fields and the checkpoint hashes;
  - it ran the existing `sweep` fixture, and the reader on an early-convergence input.

  No native run, archive write, implementation change or commit.
- **Its assessment:**
  - Accept "supports a continuity correction" within the five tested attempts.
  - The next isolated window sensitivity is justified. It tests a wet-area correction with an explicit dry-contact closure
    rule. It does not promote "area" as a continuous or physically validated contact law.
  - New: "area" can still jump in total exchange where the dry model is wet enough to release water. The five native
    states cannot show this, because no dry wall in them carried any exchange.
  - The package does not qualify the represented model numerically, explain the 81.88 L subsurface intake gap, or show
    agreement with the resolved fill.

**How it was integrated.**
- **A read-only review stage.** `w4b2t.py --stage review` wrote `~/parflow-runs/w4b2t/W4b2t_review.json` and
  `stage_review.log` in 0.2 s.
  - It reads the stage JSONs, the R and X iterate archives, the five `probe_records.json` files, and the K_fo and C2
    iterate archives.
  - No native solver ran, and no stage JSON was rewritten.
- **New pure readers, tests first:** `combined_reading_v2` with `READER_VERSION = 2` (§8.5), and `dry_wall_activity` with
  `probe_dry_activity` (§8.1). The registered `combined_reading` and `overall_reading` are unchanged.
- **Tests:** `test_w4b2t.py` went from 19 to 21. The 2 new reader tests were written before the code, and both failed
  before it.
  - The mock test `test_M36_area_E_is_continuous_across_V_thr_where_registered_jumps` is renamed
    `test_M36_area_Ew_is_continuous_and_the_dry_closure_switches_Ed` (§8.1). Its assertions now pin the review's
    counterexample. It passed before and after the change, because it pins existing behaviour.
  - Targeted run: `test_w4b2t.py` + `test_w4b2q.py` + `test_w4b2e.py`, **89 passed**.
  - The network and cases suites were not rerun. The change adds functions and a stage to `w4b2t.py`, renames one test,
    and changes no shared code.
  - B's count in §1 (19) is historical, and so is the old test name in prereg §7 deviation 2.
- **Nothing registered changed** (`W4b2t_review.json`, `registered`):
  - `summary_of`, recomputed from the stage JSONs, equals `W4b2t_gates.json`: the overall reading, the five combined labels
    and the nine predictions.
  - `combined_reading_v2` reads the same five labels and the same overall reading.

**Disposition.** Every value the review cites reproduces. No finding is rejected.

| review | finding | reproduced | disposition |
|---|---|---|---|
| §1 | "area" removes the wet-area jump only. At an active dry wall the closure at U = 0 switches Ed off, so the total E jumps. The dry weight L(1 − wet) tends to 1/7 on FO, not 0. The native S4 tested inactive dry walls only | yes: the mock values to every digit (jump 3.72165e-4 m³/d, 1,548 times the variation). Every archived dry exchange is exactly 0 (§8.1) | accepted. Test renamed and pinned. S4 narrowed (§8.1) |
| §2 | Deviation 2 corrects the measurement definition. X is global: it changes 3–8 other segments and moves the solution. "The cause" is too strong | yes: the other segments at U = 0 (§6.1). X ends 3.7–5.3 mL above V_thr (§4) | accepted. "As amended before native runs". §5.2 narrowed (§8.2) |
| §3 | A continuous wet fraction still re-weights the unbooked sub-model storage: R_k = L(w_k − w_(k−1))(Sw_(k−1) − Sd_(k−1)). The jumps are not balance losses | yes: `dS_sub` uses the current wet at both ends (coupler.py:967, :984) | accepted. §5.3 narrowed. Carried into the next registration (§8.3) |
| §4 | The wet exchange goes into band layers 43–46. `wet_share_L47` is an allocation. "Physical" is the geometric formula | yes: `band` = [43, 44, 45, 46] in every archive read. `_host_step` places Ew by s_k over the band | accepted. Term defined. Carried (§8.4) |
| §5 | The reader gives "slow" to an R that converges at it ≤ 7 | yes: R1 "converges at it 3" with X1 "converges at it 4" reads "the transition (slow)" | accepted. `combined_reading_v2`. No effect on this landing (§8.5) |
| sequence | One isolated candidate package; one paired window to t_b against C2; operational and accounting acceptance apart from physical improvement; full histories; then the numerical gap | — | accepted. Replaces §7 item 2 (§8.7) |

### 8.1 "Area" removes the wet-area jump, not every jump (review §1)

**The finding.** Under "area" the wet exchange Ew is continuous across V_thr. The dry exchange Ed is not, wherever the dry
wall carries exchange.
- At U > 0, the dry model has a seepage wall. Its weight is L·(1 − wet) (`_advance_submodels`, coupler.py:982).
- On FO, 1 − wet tends to 1/7 as U → 0+, not to 0. The 1/7 is the two layer-47 side faces (§8.4).
- At U = 0, `_dry_closed` makes the wall no-flow, so Ed = 0.
- So E = Ew + Ed jumps by |Ed(U → 0+)| wherever the dry soil at the wall is wetter than h_ae,f. Ed enters the network and
  host solves, unlike F_dry (§5.3).

**The mock counterexample** (the `sweep` fixture, segment 0, with the dry model wetter than h_ae,f at the wall; pinned by the
renamed test):

| quantity | V_thr − 1e-10 | V_thr + 1e-10, "area" |
|---|---|---|
| wet | 0.9193548303 | 0.9193548471 |
| Ew (m³/d) | 0.7187136468 | 0.7187136735 |
| Ed (m³/d) | −0.0003721383 | 0 |
| E (m³/d) | 0.7183415085 | 0.7187136735 |
| dry wall | seepage | noflow |

- The total jump is 3.72165e-4 m³/d (0.372 L/d). That is 1,548 times the summed variation at the adjacent offsets
  (2.40e-7 m³/d).
- The jump in Ew is 2.7e-8 m³/d, inside its own variation.
- Under "off", the total E stays continuous (2.7e-8 m³/d), because the seepage wall keeps releasing. That release is what
  W4b-1c deviation 6 guarded against. At an active dry wall, continuity of E and the closure therefore conflict.
- The mock geometry differs from FO, so the size does not predict the window's error.

**Where the dry walls were active in this package's archive** (`W4b2t_review.json`, `dry_wall_activity`): nowhere.

| records | segment-iterates (S: segment-points) | seepage dry wall | Ed or Ed_proposal ≠ 0 |
|---|---|---|---|
| R, five replays | 2,033 | 1,446 | 0 |
| X, five replays | 304 | 221 | 0 |
| S, five probe sets (registered, "area" and "off") | 3,800 | 2,899 | 0 |
| K_fo, the whole archive (379 records, 106 chunks, to t = 0.457 d) | 7,201 | 6,290 | 0 |
| C2, the whole archive (289 records, 80 chunks, to t_b) | 5,491 | 5,073 | 0 |

- Every dry exchange in these records is exactly 0. The dry soil at the wall never reached h_ae,f, on the archived
  trajectories or at these states.
- So S4's "area continuous" reads continuity of E at inactive dry walls. It does not show that the total exchange under
  "area" is continuous.
- A candidate trajectory differs from K_fo's and C2's. Zero activity on the archived trajectories does not show zero
  activity on the candidate's.

**Why both switches remain (my reading of the code and geometry; no run).**
- As U → 0+, the dry part's area tends to the two layer-47 side faces (1/7 of the perimeter).
- Its host coupling does not follow that area. far_dry samples the band's dry thickness U, which tends to 0, and Ed is
  placed over the band layers by u_k (`contacts()`, `_host_step`).
- F_dry and Ed both carry the weight L·(1 − wet), so both switch off at closure.
- So the candidate's registration must name who owns the layer-47 side faces, for the wet part and for the dry part. This
  is the review's §4 question (§8.4).

**Disposition.**
- The native S4 readings stand, read as continuity at the tested inactive-dry-wall states (marked in §0, §3 and §5.3).
- The test is renamed. Its old name claimed continuity of E. Its assertion already allowed a jump as large as |Ed(−δ1)|.
  I wrote that allowance and did not report it here (§8.8).
- The next registration separates wet-area continuity, dry-contact activation, total exchange and host response. It
  includes active dry walls on both sides of the threshold, and closure and reopening sequences (§8.7).
- If the candidate keeps a finite Ed switch on purpose, its registration states the area rationale and measures the effect.
  It does not call the contact law continuous.
- Not on this evidence: removing the closure to smooth the curve, or a smoothing width fitted to convergence.

### 8.2 Deviation 2, and what X shows (review §2)

**Deviation 2 is accepted** as a correction to the measurement definition. The result is "as amended before native runs".
- The comparator's continuity is Ψ^A(+δ) against Ψ^A(−δ). The registered form compared it against Ψ(−δ), so it included
  the other segments' rule change.
- Equality below V_thr,j concerns segment j's own proposal, not the whole coupled response.
- The amendment was committed with the build (a88dd4d), before any native reading. It relaxed no tolerance. §6 reports the
  original clauses' failures.

**X is a global change.**
- X applies "area" to every segment at U = 0, including the 3–8 other segments at x_ref (§6.1).
- At U = 0 it lowers the exchange: wet 0.8577–0.8579, against the registered 1.
- It moves the converged trial volumes 3.7–5.3 mL above V_thr (§4).
- So X shows that the changed contact map resolves the five replay failures. It does not isolate the limiting segment as
  the only cause. It does not show that the registered solution was computed more accurately.
- A segment-only intervention is needed for stronger causal isolation. The review does not require it before the global
  window sensitivity.

**Fixed points.** A tolerance-satisfying iterate is not proof of an exact fixed point. A 24-iterate failure is not proof
that no fixed point exists (§5.2 already says the second).

**The review's R and X table** (`W4b2t_review.json`, `table`; equal to §2 and §4):

| attempt | R evaluations | R1 | X evaluations | X last resid_max |
|---|---|---|---|---|
| K62 | 24 | not converged in 24 | 3 | 0.1431 |
| K68 | 24 | not converged in 24 | 3 | 0.1612 |
| C64 | 11 | converges at it 10 | 4 | 0.0784 |
| C66 | 24 | not converged in 24 | 3 | 0.1825 |
| C71 | 24 | not converged in 24 | 3 | 0.3998 |

**§5.2 narrowed:** the wet-area discontinuity at U = 0 is an evidenced cause. Removing it throughout the tested map resolves
these five replay failures.

### 8.3 The storage re-weighting has no storage contract (review §3)

- **The diagnostic.** `dS_sub` weights both ends of each sub-model's advance by the current chunk's wet (coupler.py:967 and
  :984).
- **The inventory.** For one segment, I_k = L·[w_k·Sw_k + (1 − w_k)·Sd_k], with Sw and Sd the storages per unit length.
- **The missing term.** Relative to the inventory with the previous chunk's weight, R_k = L·(w_k − w_(k−1))·(Sw_(k−1) −
  Sd_(k−1)).
- R_k is nonzero under a continuous wet-area law too. "Area" removes only the finite jump at U = 0 (§3: ≤ 7e-11 m³ there).
- Per-model closure and M28's `C_sub` do not show that the weighted inventory evolves conservatively.
- The registered switch's −0.125 to +0.333 L (§3) are re-weightings of unbooked storage. They are not losses from the host
  or the network balance, and they are not added to it.
- **Carried into the next registration (§8.7):**
  - archive the accepted weights and both models' storages at each chunk's start and end;
  - report the direct inventory change, the weighted advance and R_k, signed and absolute, cumulative over the window;
  - keep R_k outside the physical balance, unless a separate model gives it physical ownership. Adding it risks counting
    host soil storage twice;
  - record the closed duration and the dry pressure profile at each closure and reopening. A closed model redistributes its
    water internally while it conserves its storage (the mock test shows this), so a reopening has memory;
  - the loop records do not carry the probe's `detail`, so a window test needs accepted-state diagnostics beyond
    `dry_closures()`.

### 8.4 The top-layer allocation is a construction assumption (review §4)

- **Where the wet exchange goes.** `_host_step` places Ew over the band layers by s_k. The band is layers 43–46 in every
  archive read here (`W4b2t_review.json`, `band`).
- **The wet fraction includes layer 47.** Between the band threshold and full wetting, wet runs from 6/7 to 1. The part
  above 6/7 is on the layer-47 side faces. Under "area", the rest of the layer-47 sides is dry and closed.
- **`wet_share_L47`** (w4b2a.py:848) is a geometric allocation of the lumped flux. It does not make layer 47 receive the
  source.
- **The term.** In this record, "physical wet fraction" means the fraction from the existing geometric formula
  (`physical_wet`, `contacts()`). It is not a validated exchange placement.
- **Carried into the next registration (§8.7):**
  - the candidate's name and contract carry these choices;
  - record the wet, dry and inactive areas, the pressure sampling location and the receiving layers separately;
  - recompute W4b-2q's functional boundary partition with the candidate's weights, with the direct host-face meters beside
    the allocated contact terms;
  - a changed upper-versus-band allocation is not evidence that the top-layer pressure and contact mismatch is fixed;
  - the placement stays unchanged for the isolated sensitivity. It is a separate construction hypothesis afterwards.

### 8.5 The reader's early-convergence defect (review §5)

- **The defect.** `combined_reading` gives "the transition (slow)" to any converged R. §3.4 reserves that label for an R
  that converges at it 8–23. R1 "converges at it 3" with X1 "converges at it 4" reads "the transition (slow)".
- **No effect on this landing.** The only converged R is C64, at it 10.
- **The fix, beside the registered reader:** `combined_reading_v2` (`READER_VERSION = 2`).
  - An R that converges at it ≤ 7 reads "unlabelled (R converges within the registered budget)". The overall reading is
    then "partial".
  - A convergence at it ≥ 24 reads "not readable (run)".
  - Every other label is the registered one. The test compares 22 cases and the range boundaries.
- **On the archive,** v2 reads the same five labels and "supports a continuity correction" (`W4b2t_review.json`).
- A later package that reuses this reader uses v2.

### 8.6 Claims narrowed in place (marked "Review 2026-10-16", the original wording kept)

- §0: the comparator's continuity and "physical"; deviation 2.
- §3: S4; the implied storage under "area".
- §4: the end state.
- §5.2: "established".
- §5.3: F_dry and the possible Ed switch; the re-weighting.
- §6: deviation 2's review question.
- §7: item 2.

### 8.7 Next (the review's practical sequence; replaces §7 item 2; Arik's call)

1. **Register one isolated candidate package.** No broad search over relaxation, capture, storage and outlet changes.
   - Keep the geometric wet-area weighting and the no-flow dry closure as separate, named parts.
   - State the active dry-wall switch (§8.1), the band placement kept (§8.4), and the reading of unbooked sub-model state
     (§8.3).
   - Add local closure and reopening checks on the existing mock machinery, with active dry walls on both sides of the
     threshold.
   - If those checks show an unacceptable contact rule, resolve the rule before the native window. Do not amend it after the
     window's result.
2. **Run one paired window sensitivity, from the window start to t_b,** against the archived C2.
   - Identical host tolerance (×0.01), K_fo's forced accepted schedule, the original feedback budget, the forcing and every
     other construction choice.
   - The candidate runs the whole trajectory. The five checkpoints are mechanism tests, not a replacement trajectory.
   - A fresh archive and complete iterate histories.
3. **Register operational and accounting acceptance apart from physical improvement.**
   - Completeness, every interface flag, the per-component residuals, the dry closure and storage, the actual source and
     host meters, the network and host closure, the availability correction and `C_sub`.
   - Cover every candidate transition, and report any dry-exchange jump that remains.
   - A flag needs a bounded diagnostic declared beforehand, or the result reads incomplete. Agreement with the resolved
     model does not excuse a flag.
4. **Report the full sensitivity, with no favourable endpoint chosen.**
   - Row and time histories of storage, surface intake, subsurface gain and loss, downstream exit, pending water, onset and
     depletion state.
   - Keep W4b-2q's censored-event distinctions and delay bounds.
   - A changed path allocation or a closer final volume is not alone evidence of better physics.
   - Set the tolerances before running. The candidate's observables need not equal C2's, because the contact law changes on
     purpose.
5. **Then close the numerical qualification gap on the chosen construction** (W4b-2q record §10.7 step 3).
   - The bounded host-tolerance check and a schedule sensitivity, including the early inventory and the later exit.
   - A converged loop and small books do not bound the time-discretization or the host-solver error.
   - R4 stays the working reference. Then one construction change, chosen from aligned pressure, material and flux histories
     (step 4). The ladder and W5 stay downstream of that decision.

**No more replay budget on the five attempts** is needed for this sequence. If the window is clean and the path mismatch
persists, that separates numerical robustness from physical adequacy. It is not a reason against the area correction.

### 8.8 My errors (named by the review)

1. **S4's continuity, generalised** (§0, §3, §5.3). The native states had inactive dry walls, so S4 tested the continuity
   of Ew only. My own mock test's bound allowed a jump of |Ed(−δ1)|, and I did not carry that into the record (§8.1).
2. **"The non-convergence is the registered override's area jump"** (§5.2). X changes every segment at U = 0 and moves the
   solution. The evidence supports "an evidenced cause" (§8.2).
3. **"'Area' removes it"** for the re-weighting (§5.3). It removes the jump at U = 0 only (§8.3).
4. **"Physical wet fraction"**, used without saying that it is the geometric formula, with the exchange placed in the band
   (§8.4).
5. **The reader's iteration ranges** (§8.5). §3.4 gives "slow" only to an R that converges at it 8–23, and my reader did
   not enforce that. No effect on this landing.
