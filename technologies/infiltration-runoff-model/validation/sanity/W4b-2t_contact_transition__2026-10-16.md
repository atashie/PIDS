# W4b-2t — the contact transition: record

**Date:** 2026-10-16.
**Prereg:** `docs/plans/2026-10-15-W4b-2t-contact-transition-prereg.md` (ba336ba), as amended by §7 deviations 1–2 (a88dd4d,
logged at B before any native run). **Code:** a88dd4d (M36, M37, `parflow/cases/w4b2t.py`, `network/tests/test_w4b2t.py`).
**Archive:** `~/parflow-runs/w4b2t/` (`W4b2t_B.json`, `W4b2t_R_<attempt>.json`, `W4b2t_S.json`, `W4b2t_X_<attempt>.json`,
`W4b2t_gates.json`; run directories `R_*`, `S_*` (+ `probe_records.json`), `X_*`). Read only: `~/parflow-runs/w4b2c/K_fo/`,
`~/parflow-runs/w4b2q/C2/`. Every number below is read from those files; the tables were generated from them by script.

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

**What it does not establish (prereg §4):**
- that "area" is physically right;
- anything about a window run (none was made);
- convergence elsewhere;
- anything about the 81.88 L subsurface intake gap.

**Two things the reader must weigh (§6):**
- **Deviation 2 decided readability.** As registered, X0 and S4 would have made every attempt "not readable (construction)"
  or "area not continuous", because "area" also changes the 3–8 other segments sitting at U = 0.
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
- **"area" changes every segment at U = 0, not only the stuck one** (3–8 of them at x_ref here). A window test therefore
  changes the trajectory wherever the fringe reaches the top cell. This is the registered §4 design ("the registered
  observables against C2's as a sensitivity, not a validation").
- **The re-weighting.** The registered rule's switch re-weights the unbooked sub-model storage by up to 0.33 L per switch at
  these states; "area" removes it. Under the books item of §4, the candidate's record should show the implied storage
  across the run's transitions.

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
3. **Nothing here changes the registered contact, any registered run, or W4b-2q's readings.**
