# W4b-1j — the top-layer pathway at the reference's resolution (stage R) (2026-10-05)

**Prereg.** `docs/plans/2026-10-05-W4b-1j-top-layer-resolution-then-M27-prereg.md` (`ec32fd5`, committed before any build
or run). §7 deviation 1 (`89ccbff`) was logged during the runs, before any reading.

**Authority.** Arik, 2026-10-05: "proceed", on the W4b-1i review's revised (b) (W4b-1i record §9.6). Stage R is that
package's registered first stage.

**Archive.** `~/parflow-runs/w4b1j/`:
- `W4b1j_R.json` (every number below unless another source is named);
- `W4b1j_R_probe.json`;
- `W4b1j_R_posthoc.json` (the labelled post hoc numbers of §2–§3);
- `W4b1j_R_run_<grid>_<case>.json` and `R/<grid>_<case>/` (15 resolved runs);
- `R_probe/`;
- the logs.

The archived C1 runs (`~/parflow-runs/w4b1f/C1_on`, `C1_off`, `C3_res_base`) and `W4b1g_review.json` were read only.

**Units and signs.** Volumes in L. Lateral flow is + out of the fill box. I_T, the box's surface intake (`top_in`) and
O are + into the trench or + reduction. G0 is the archived grid (Δx = Δz = 0.0625 m); G1 is Δx/2, G2 is Δx/4, Gz is
Δx/2 with Δz/2.

## 0. Verdict

1. **Registered decision (iii): M27 is not built, and the package stops for Arik's call.** R-O, the early outcome at
   0.15 d, is not converged at the reference resolution.
   - Predictions: P-T held, P-I held, **P-O is a registered miss.**
2. **The top-layer inflow M27 was meant to supply is a grid-scale routing split, not a converged pathway.**
   - On C1-on's filling it grows with every halving of Δx: −20.8 → −32.0 → −52.1 L (r2 = 0.39, r0 = 0.60).
   - The trench's **total intake** (surface + corner) does not move: 102.8 / 103.7 / 102.7 L (r2 = 1.0 %, r0 = 0.15 %).
   - The fill's own surface intake falls by what the corner gains: 82.0 → 71.8 → 50.6 L.
   - The same edge run-on enters the trench either way. Halving Δx shifts it from the fill surface to the corner.
3. **The growth is all on the ponded side.**
   - The upslope corner goes −14.4 → −25.6 → −45.9 L. Its wall-face flux at 0.09 d roughly doubles per halving,
     139 → 263 → 507 L/d, as F3's face law predicts.
   - The unponded downslope side is converged: −6.46 / −6.34 / −6.23 L.
4. **The end of the event is converged in x and z.** The paired outcome O at rain-off is 69.49 / 69.47 / 69.46 L on
   G0 / G1 / G2 and 69.56 L on Gz, and at 0.9 d 69.53 / 69.39 / 69.47 / 69.48 L. Both are within 0.13 %.
5. **The early outcome is x-converged but z-sensitive.**
   - O at 0.15 d is 71.45 / 71.15 / 70.55 L on G0 / G1 / G2 (r0 1.3 %), but 78.88 L on Gz (rz = 10.9 % > 5 %).
   - Post hoc (§3): that shift is mostly the no-trench control's. A thinner top layer ponds earlier: 47 % of the
     control's top cells are ponded at 0.03 d on Gz, against none on G1. By 0.15 d that is +11.9 L of control runoff,
     against +4.2 L on the trench run.
6. **Gates.** All pass:
   - G-runs, after deviation 1;
   - G-id: G0's three reruns reproduce the archived runs bit for bit, and the archived contact meter to 1e-12 m³;
   - G-grid on every grid;
   - G-A2 on every grid;
   - G-lin: the changed linear block moves no read quantity by more than 0.21 %.

## 1. The readings (C1-on filling [0, 0.15] d unless stated)

| quantity | G0 | G1 | G2 | Gz | r2 | r0 | rz | τ | label |
|---|---|---|---|---|---|---|---|---|---|
| **R-T:** top-layer lateral T | −20.815 | −31.973 | −52.093 | −25.672 | 0.386 | 0.600 | 0.197 | 0.10 | **not converged** |
| **R-I:** total intake I_T | 102.848 | 103.732 | 102.693 | 111.798 | 0.010 | 0.002 | 0.078 | 0.10 | **converged at the reference resolution** |
| **R-O:** outcome O at 0.15 d | 71.452 | 71.148 | 70.549 | 78.880 | 0.009 | 0.013 | 0.109 | 0.05 | **not converged** |
| O at 0.6 d | 69.490 | 69.469 | 69.458 | 69.560 | 0.000 | 0.001 | 0.001 | 0.05 | converged at the reference resolution |
| O at 0.9 d | 69.531 | 69.390 | 69.466 | 69.479 | 0.001 | 0.001 | 0.001 | 0.05 | converged at the reference resolution |
| R-B: below-top lateral, C1-on filling | +10.763 | +10.582 | +10.146 | +21.615 | 0.043 | 0.061 | 1.043 | 0.10 | not converged (z) |
| R-B: below-top lateral, C1-off filling | +74.769 | +74.578 | +74.413 | +73.965 | 0.002 | 0.005 | 0.008 | 0.10 | converged at the reference resolution |

- **Decision (§1.6):** R-T is "not converged" and R-O is "not converged", so the outcome is (iii).
- **The x-only steps (G0 → G1 → G2) converge for every total.** I_T, O at all three times and both below-top
  quantities move by ≤ 6.1 %. Only the top-layer split does not.
- **The z step (G1 → Gz) moves three early quantities beyond τ.** I_T moves 7.8 %, inside its τ. O at 0.15 d moves
  10.9 %, and C1-on's below-top lateral doubles. None of them moves at rain-off or after.

## 2. Where the top-layer inflow goes under refinement (C1-on filling)

| | G0 | G1 | G2 | Gz |
|---|---|---|---|---|
| upslope corner (side_lo, top 0.0625 m) | −14.359 | −25.636 | −45.862 | −18.699 |
| downslope corner (side_hi) | −6.456 | −6.338 | −6.231 | −6.972 |
| the fill's own surface intake (`top_in`) | 82.032 | 71.758 | 50.600 | 86.126 |
| total intake I_T | 102.848 | 103.732 | 102.693 | 111.798 |
| A2's wall total W (closure U) | −10.052 (2.574) | −21.391 (1.479) | −41.947 (0.818) | −4.057 (1.803) |

**The near-wall profile at 0.09 d** (the top 0.0625 m's face flux, L/d, + = +x; the wall face first, then the next two
faces out):

| | G0 | G1 | G2 | Gz |
|---|---|---|---|---|
| upslope | 139.23 / 0.65 / 0.62 | 263.22 / 0.71 / 0.62 | 506.60 / 1.05 / 0.62 | 162.44 / 10.33 / 3.90 |
| downslope | −58.58 / −18.81 / +0.61 | −55.13 / −31.10 / −14.46 | −52.33 / −39.07 / −28.25 | −56.27 / −30.95 / −12.37 |

**The face law on every grid** (post hoc; `W4b1j_R_posthoc.json` → `face`). Values are L/d at 0.06 / 0.09 / 0.12 d,
rows summed. The law is K_harm · ΔH / Δx · A with k_r = 1:

| grid | archived wall-face flux | face law | the near-wall column's surface intake | the column at x = 0.875 m |
|---|---|---|---|---|
| G0 | 147.22 / 139.23 / 136.48 | 147.25 / 139.26 / 136.50 | 205.7 / 191.9 / 187.1 | 40.8 / 33.3 / 31.5 |
| G1 | 279.27 / 263.22 / 258.28 | 279.32 / 263.27 / 258.33 | 312.7 / 295.0 / 289.1 | 20.4 / 16.6 / 15.7 |
| G2 | 390.52 / 506.60 / 497.38 | 512.12 / 506.70 / 497.48 | 391.3 / 524.6 / 514.9 | 10.3 / 8.3 / 7.9 |
| Gz | 165.25 / 162.44 / 161.64 | 217.48 / 212.95 / 211.29 | 169.6 / 165.2 / 163.7 | 17.9 / 16.0 / 15.7 |

- **The law holds to 0.02 % wherever the near-wall cell is saturated.** That is every G0 and G1 frame, and G2 from
  0.09 d. At G2's 0.06 d the cell's S_min is 0.9991; on Gz it is 0.982–0.984, and there the law overstates.
- **The far column's intake scales with its width** (40.8 → 20.4 → 10.3 L/d). **The near-wall column's does not**
  (191.9 → 295.0 → 524.6 L/d at 0.09 d).

- **Upslope (ponded):** the inflow stays in the single cell beside the wall at every Δx. Its face flux doubles as the
  cell halves: the face law K_harm · ΔH / Δx of prereg F3, with the cell kept saturated by edge run-on. The corner has
  no converged value at these resolutions. It takes whatever share of the edge run-on its cell width lets it take.
- **Downslope (not ponded):** a strip about 0.1 m wide drains into the fill at every Δx. It is fed by rain, and its
  total is converged.
- **A2's wall total W is not converged either** (−10.1 → −21.4 → −41.9 L), because it contains the corner. The
  meter's closure holds on every grid. That is why the A2-validated C1 contact target was itself grid-dependent.
- **Fill timing** is the same within one frame: full at 0.15 d on G0, 0.165 d on the refined grids, with
  S_drain 94.66 L on G0–G2 and 94.75 L on Gz.

## 3. The early outcome's z-sensitivity (post hoc, labelled)

Whole-domain runoff (rain − ΔS − Δpond, L) from `W4b1j_R_posthoc.json` → `runoff`, with O = control − trench run:

| t, d | G1: trench run / control runoff | Gz: trench run / control runoff | O on G1 | O on Gz |
|---|---|---|---|---|
| 0.06 | 7.71 / 14.86 | 14.78 / 29.86 | 7.15 | 15.08 |
| 0.09 | 26.28 / 54.49 | 34.95 / 72.48 | 28.20 | 37.53 |
| 0.12 | 46.87 / 99.23 | 56.00 / 117.55 | 52.37 | 61.55 |
| 0.15 | 80.97 / 152.12 | 85.18 / 164.06 | 71.15 | 78.88 |

- **At 0.03 d the control's top cells are 47 % ponded on Gz and 0 % on G1** (`pond_frac`) (100 % on both by 0.06 d). The thinner top
  layer saturates first, and infiltration-excess runoff starts earlier. That is the ponding-time sensitivity to the
  surface layer's thickness.
- **By 0.15 d it adds 11.9 L of control runoff and 4.2 L of trench-run runoff.** O therefore rises 7.7 L. By rain-off
  the difference is gone: O at 0.6 d is 69.47 vs 69.56 L.
- **What this means for comparisons:**
  - The represented host also uses 0.0625 m layers. The control's share of this sensitivity is common to the
    represented and resolved controls, and it cancels in a represented-vs-resolved comparison at matched Δz.
  - The trench run's own share (+4.2 L, 5.2 % of its runoff) does not cancel.
  - This decomposition is post hoc and does not change the registered reading.

## 4. Gates

| gate | result |
|---|---|
| G-runs | all 15 runs complete, after deviation 1 (§5) |
| G-id | G0's C1-on, control and C1-off reruns equal the archived runs at every frame (max \|Δp\| = 0; velocities and saturation too). The contact meter reproduces `W4b1g_review.json → contact` (all / top / below_top, every phase) to 1e-12 m³ |
| G-grid | on every grid, including G0L, the trench box's x faces are 1.25 / 1.50 m and frame 0 equals the hydrostatic IC exactly |
| G-A2 | C1-on filling and C1-off filling close within 5 % on G0, G1, G2 and Gz (C1-on U 2.57 / 1.48 / 0.82 / 1.80 L) |
| G-lin | \|Q_G0L − Q_G0\| / \|Q_G0\|: T 0.005 %, I_T 0.11 %, O(0.15) 0.05 %, O(0.6) 0.00 %, O(0.9) 0.09 %, B on 0.21 %, B off 0.00 % (limits 1 % / 0.5 %) |

## 5. Deviation 1 (prereg §7)

**The archived linear-solver block** (KrylovDimension 20, MaxRestart 2) **failed on G1's C1-on storm at 0.1509 d.**
ParFlow reported `KINSOL_KRYLOV_FAILURE` as the fill reached full. The deviation was logged before any reading.
- **The probe** (`W4b1j_R_probe.json`, G2's C1-on storm):
  - 60 / 6 failed (42 s);
  - 100 / 10 completed (34 s).
- **The refined grids ran with 100 / 10.** The nonlinear block, the time stepping and the physics are unchanged.
- **G0 kept the archived block**, so G-id stayed bit for bit.
- **G0L** (G0 with 100 / 10) bounds the block's own effect at ≤ 0.21 % of every read quantity (G-lin).

## 6. What this establishes, what it does not, and the next choices

**Established (registered, on C1):**
- **The trench's top-layer lateral inflow on a ponded side is not a converged quantity of the reference.** It is a
  grid-scale split of edge run-on between the corner and the fill's surface.
- **The trench's total intake is converged in x at the reference resolution** (1 %), and within 7.8 % under z
  refinement.
- **The end-of-event outcome is converged in x and z** (≤ 0.13 % at 0.6 and 0.9 d).
- **The early outcome (0.15 d) is converged in x** (1.3 %) **but not in z** (10.9 %). It is a registered miss of P-O.
- **C1-off's below-top wall export is converged** (0.8 %). **C1-on's below-top lateral during wetting is not** (it
  doubles at Δz/2).

**What it means for W4b-1i and M27 (by analogy to V2b, labelled):**
- **W4b-1i's post hoc reading needs restating.** It said "the missing top-layer lateral inflow carries 51.5 of the
  63.1 L supply difference". On C1 the matching quantity is a routing split that the reference's own Δx sets.
  - On V2b the resolved fill's surface intake plus its top-layer inflow is 204.25 + 51.24 = 255.49 L at 0.129 d. The
    represented footprint's is 234.83 − 0.25 = 234.58 L (`W4b1i_E.json`, feature runs).
  - On C1's evidence, the pooled shortfall (−20.9 L) is the comparison that survives refinement. The pathway split
    (51 L) does not.
  - The represented excess export below the top (+12.4 L) is unaffected.
- **A top-layer-pathway M27 measured on the top-layer meter would be fitted to the reference's Δx.** The registered
  decision does not build it.
- **The V2b early-storm target is probably x-converged but z-sensitive.** On C1 the z-sensitivity is mostly the
  control's ponding time, which the represented host shares at 0.0625 m layers. The trench-side part, about 5 % on C1,
  is the part that would not cancel.
- **The pad was not refined** (prereg F6), so none of this is measured on V2b.

**Not established:**
- the V2b reference's own x- or z-convergence;
- whether the V2b deficit shrinks when the trench intake is pooled across routes;
- any candidate.

**The next choices (Arik's call):**
- **(d) V4 / V8 and the sparse closure on the scoped baseline (recommended).** The limitations are restated:
  - the end-of-event targets are converged on C1;
  - the early storm is the host's vertical-resolution regime (C1: about 11 % in the paired outcome at the end of
    filling, mostly the control's ponding time);
  - the remaining represented early deficit is a pooled intake shortfall plus an excess below-top export, not a
    missing top-layer pathway.
- **(e) A z-refined V2b reference first.**
  - The amp864 and control dense runs at nz = 32 (the pad deck's x refinement is not clean; its z refinement needs
    checking).
  - Then re-read W4b-1i's t* budget pooled by route. This would measure how much of V2b's −32 L survives a vertical
    refinement.
  - About 10 min of runs, plus a deck check.
- **(b′) M27 re-registered against converged metrics:** the trench's pooled intake and the paired outcome on C1, not
  the top-layer meter. Its target on V2b would be about 21 L of intake plus 12 L of export.
  - I would not start it before (e). An early target that may move by a third of its size under z refinement is weak
    ground for a contact candidate.

## 7. Cost and reproduction

**Awake compute:** about 5 min. The 15 runs took 3.2 min in all (G2's C1-on 67 s, the largest), the probe 76 s, and
R_read 4 s.

```
PARFLOW_DIR=~/parflow/install .venv/bin/python parflow/cases/w4b1j.py --stage R_probe,R,R_read,R_posthoc --out ~/parflow-runs/w4b1j
```

## 8. What was built and the suites

- **`parflow/cases/contour_box.py`:** the deck, `run_resolved` and `fill_supply_field` take an optional grid and an
  optional linear block. Without them the deck is the archived deck: its key database, IC and supply field compare
  equal, and G-id confirms it bit for bit.
- **`parflow/cases/w4b1j.py`:**
  - the grids;
  - the box and geometry per grid;
  - the depth grouping;
  - A2's wall meter per wall and layer;
  - T / B / I_T / O and the near-wall profile;
  - the labels, the decision and G-lin;
  - the stages `R_probe`, `R`, `R_read` and `R_posthoc` (`face_law`).
- **`network/tests/test_w4b1j.py`:** 13 tests. With `test_w4b1i.py` and `test_w4b1f_loam.py`, 46 passed. Cases: 207
  passed. No library code changed.

## 9. Review status (2026-10-05)

**Source.** Codex added a continuation note to the W4b-1i review (`validation/sanity/W4b-1i_critical_review__2026-10-05.md`,
untracked) at `4ce2f33`, after this record landed. It is integrated in W4b-1i record §9.8.

**What it says about this package.**
- **It accepts the consequence for M27.** This result supersedes the W4b-1i review's recommendation to develop M27 on
  the top-layer flux as a fixed physical target.
- **It holds M27** "pending assessment of reference resolution and suitable aggregate targets".
- **It is not an audit of this package.** The note says it read this record but did not independently check its
  implementation or native results. **Every reading above is this package's own until W4b-1j itself is reviewed.**

**What changes here.** Nothing registered: no gate, reading, prediction, decision or archive. §6's choices stand.
- The note fits both (d), which holds M27, and (e), which assesses the reference's resolution.
- "Suitable aggregate targets" are the kind (b′) proposes.
- The note does not rank the choices. The recommendation of (d) is mine, not the reviewer's.
