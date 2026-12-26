# Registration: ATS check of the sloped strip (step 1)

**By:** the reviewer (pids-5d). **Approval of the step:** Arik to pids-03, 2026-12-26: "Proceed with step 1".
**Run table approval:** Arik to the reviewer, 2026-12-26: "Approved, please proceed" (L1–L6, C1, C2, with the refit
rule of §4) and "Approved please proceed" (L7, L8). **Status:** fixed by its commit, before any nine-unit ATS run. Codex read drafts 1 and 4 (accept with changes both times; its changes are in this text). pids-03 checked the facts of draft 4.
**Code:** in-house build f9dc404 (frozen); ATS 1.6.0 container; `prototype/ats_strip/` at a2ba90b.

## 1. Question

Does an independent code (ATS 1.6.0) give the same runoff reduction from the fills as the in-house strip, for nine
units at 10 % slope, the long storm (0.5 m/d for 0.6 d, then 0.3 d without rain), loam and clay?

Why: the strip's main result rests on one code. The only outside comparison so far was one level unit against
ParFlow. Its comparison gate (G2) passed 12 of 12 rows, after an amendment that removed three rows. The trial's
registered outcome was Fail, on the mesh gate (G1) (`validation/sanity/unit2d_trial__2026-12-18.md`).

## 2. In-house side (frozen)

| Soil | Run | Mesh | Q at 0.9 d [L] | Where |
|---|---|---|---|---|
| Loam, fills | SS2 (K1 rerun) | F2 | 397.48 | `~/parflow-runs/unit2d_strip_tool/verify/a/` |
| Loam, control | D1 | F2 | 1,249.76 | `~/parflow-runs/unit2d_strip_tool/` |
| Clay, fills | SS5 (K1 rerun) | F1 | 1,243.94 | `~/parflow-runs/unit2d_strip_tool/verify/a/` |
| Clay, control | D2 | F1 | 1,871.36 | `~/parflow-runs/unit2d_strip_tool/` |
| Loam, fills, same mesh as ATS | A1 | F1 | 395.24 | `~/parflow-runs/unit2d_strip_tool/` |
| Loam, control, same mesh as ATS | new, run 2026-12-26 at f9dc404 | F1 | 1,241.72 | `~/parflow-runs/ats_strip/inhouse_loam_F1_N9_S0.1_control` |

Headline H = Q(fills) − Q(control) at 0.9 d. In-house: loam −852.28 L (31.6 % of the 2,700 L rain) on F2 and
−846.48 L on F1; clay −627.42 L (23.2 %). No in-house code or reader change. The new loam F1 control ran before
this registration was fixed; it passed K0, K4 and K5 (reported by pids-03; the reviewer checks it before the record).

## 3. ATS side

**Case.** The in-house unit mesh (F family), one cell of 1 m across, tiled nine times and rotated as one body by
asin(0.1), so cell geometry and fill positions equal the in-house ones. Same van Genuchten–Mualem parameters,
conductivities, Manning n 0.05, start (level water table, potential −0.1018 m), no-flux sides, base and ends,
closed subsurface, surface outlet with zero gradient at the downslope edge.

**Numerical settings (set in the smoke phase, §3.1; not changed after this registration):** nonlinear tolerance
1e-6; linear solve by GMRES (tolerance 1e-6) with a direct factorization (`amesos: klu`) as its preconditioner; step
controller as arm C's with largest step 43.2 s; relative permeability between cells upwind; relative-permeability
smoothing width 2e-5 in saturation; one process; column building off. The 1e-7 runs tighten the nonlinear tolerance
only. The exact launch command of every run is in §4; the record checks each run's saved settings against it.

**Declared differences (known before any nine-unit run).**

| # | Difference | Expected size |
|---|---|---|
| 1 | ATS measures the surface as its horizontal projection. The rain rate is multiplied by 1/cos so the volume is 2,700 L. | none on volume (gate G2) |
| 2 | ATS uses slope tan (0.1005) and vertical depth; in-house uses 0.1 and depth normal to the slope. | at equal stored water, 1.1 % more surface flux in ATS; at equal flux, 0.65 % less stored sheet water (pids-03's calculation) |
| 3 | Surface law: diffusion wave (ATS) against kinematic wave. | under 0.5 % of rain, sign unknown (estimate, not measured) |
| 4 | Both codes smooth relative permeability near saturation, with different curves. ATS: saturation 1 − 2e-5 to 1, which is from −0.59 mm of head (loam), −0.51 mm (clay) and −1.5 mm (fill). In-house: from −0.5 mm for all three. In-house also smooths saturation there; ATS does not. | inside ATS, smoothed minus unsmoothed on one loam unit over the storm: outflow −0.056 L, soil water +0.055 L. Clay: −0.017 L and +0.022 L at 4,693 s only (weak: just after ponding; no full unsmoothed clay run exists) |
| 5 | Relative permeability at faces inside the soil, fill walls and base included: upstream cell (ATS) against the arithmetic mean of the two cells (in-house). At a wet fill beside dry soil ATS uses about 1 where in-house uses about half. It acts on fill intake, so on the headline. At the surface both take the upstream value. | measured inside ATS, one unit with a fill, F1, whole storm, arithmetic mean minus upstream: outflow +9.23 L loam, +2.81 L clay (soil water −9.23 and −2.81 L). Loam without a fill: +8.72 L, so 0.51 L per unit sits in the fill's effect; no clay control was run. **Prediction, written before any nine-unit run:** if these add over nine units, each loam ATS run gives about 80 L less outflow than the same run with the in-house rule, so the single-run Q readings are expected to fall outside their marks in both loam runs, while H moves by about 5 L (ATS H more negative), inside its mark. For clay about 25 L per run with fills; the effect on clay H is not measured. Whether one-unit figures add over nine units is not measured. The main runs stay upstream; the reviewer fixed this before the number was measured |
| 6 | Flux inside the soil: mimetic finite differences (ATS) against two-point finite volumes (in-house). Both codes put the surface water pressure at the top face of the top cell. | unknown; shrinks with mesh refinement |
| 7 | Storage: ATS has no specific storage below atmospheric pressure. | start water higher by 0.015 L (loam) and 0.024 L (clay) |
| 8 | The ATS rain table switches off 1e-6 s after 0.6 d, so the step that ends at 0.6 d gets full rain. | none |
| 9 | Largest step 43.2 s (ATS) against 216 s (in-house). | unknown, small |
| 10 | Mesh: ATS on F1 for both soils. The loam comparators are on F2. | in-house loam H differs by 5.80 L between F1 and F2 (mark 17.0 L) |
| 11 | In-house smooths surface ponding (delta 1e-5 m; depth lower by up to 5e-6 m). ATS does not. | at most 0.045 L of sheet water over the strip |

### 3.1 Smoke phase (done before this registration; listed in full)

This registration is pilot-informed: the settings below were chosen after seeing ATS runs of one and two units.
Eight trials plus the first three baseline runs and one launch that failed at mesh loading (`smoke_loam_F1_N1`, four
processes, "Mesh is not quite columnar", 0.2 s), then two F0 cost runs, a slowdown test of four runs, two arithmetic-mean
runs with fills and a control pair without fills (upstream and arithmetic mean; difference 5): 22 runs, all on one
or two units, each capped at 1,800 or 3,600 s; folders in
`~/parflow-runs/ats_strip/`. The table holds no flow value; "failure lines" counts log lines of failed solves.

| run | commit | case | ranks | preconditioner | kr_smooth | min its | kr | cap s | wall s | exit | steps | failure lines | gates |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| smoke_loam_F1_N1 | 88955dd | loam F1 N1 | 4 | block ilu | 0 | 7 | upwind | 1800 | 0.2 | 9 | - | - | not read |
| smoke_loam_F1_N1_v2 | ef96f06 | loam F1 N1 | 1 | block ilu | 0 | 7 | upwind | 1800 | 1671.7 | 0 | 11540 | 67 | all pass |
| smoke_loam_F1_N2_v2 | ef96f06 | loam F1 N2 | 1 | block ilu | 0 | 7 | upwind | 1800 | 1800.1 | 124 capped | 6278 | 27 | fail: completed, rain |
| smoke_clay_F1_N2_v2 | ef96f06 | clay F1 N2 | 1 | block ilu | 0 | 7 | upwind | 1800 | 1800.0 | 124 capped | 13693 | 608 | fail: completed, rain |
| smoke_loam_F1_N1_T1 | 6e8fdae | loam F1 N1 | 1 | amesos: klu | 0 | 7 | upwind | 1800 | 762.4 | 0 | 9390 | 123 | all pass |
| smoke_clay_F1_N1_v1 | 155a1a8 | clay F1 N1 | 1 | block ilu | 0 | 7 | upwind | 1800 | 1800.0 | 124 capped | 27698 | 1120 | fail: completed, rain |
| smoke_clay_F1_N1_s1 | 155a1a8 | clay F1 N1 | 1 | block ilu | 2e-05 | 7 | upwind | 1800 | 1800.0 | 124 capped | 11999 | 17 | fail: completed, rain |
| smoke_loam_F1_N1_s1 | 155a1a8 | loam F1 N1 | 1 | amesos: klu | 2e-05 | 7 | upwind | 1800 | 328.7 | 0 | 4818 | 86 | all pass |
| smoke_loam_F1_N1_s2 | 155a1a8 | loam F1 N1 | 1 | amesos: klu | 2e-05 | 13 | upwind | 1800 | 535.2 | 0 | 4150 | 658 | all pass |
| smoke_clay_F1_N1_s2 | 155a1a8 | clay F1 N1 | 1 | amesos: klu | 2e-05 | 7 | upwind | 3600 | 1880.6 | 0 | 23289 | 84 | all pass |
| smoke_loam_F1_N2_s1 | 155a1a8 | loam F1 N2 | 1 | amesos: klu | 2e-05 | 7 | upwind | 3600 | 1016.4 | 0 | 6183 | 66 | all pass |
| smoke_loam_F1_N2_s2 | 155a1a8 | loam F1 N2 | 4 | amesos: klu | 2e-05 | 7 | upwind | 3600 | 1506.3 | 0 | 6241 | 75 | all pass |
| smoke_loam_F0_N1_s1 | 155a1a8 | loam F0 N1 | 1 | amesos: klu | 2e-05 | 7 | upwind | 1800 | 50.0 | 0 | 3290 | 73 | all pass |
| smoke_clay_F0_N1_s1 | 155a1a8 | clay F0 N1 | 1 | amesos: klu | 2e-05 | 7 | upwind | 1800 | 247.5 | 0 | 14842 | 217 | all pass |
| smoke_loam_F1_N1_am1 | 155a1a8 | loam F1 N1 | 1 | amesos: klu | 2e-05 | 7 | arithmetic | 1800 | 319.3 | 0 | 4730 | 246 | all pass |
| smoke_clay_F1_N1_am1 | 155a1a8 | clay F1 N1 | 1 | amesos: klu | 2e-05 | 7 | arithmetic | 3600 | 1518.3 | 0 | 20704 | 402 | all pass |
| smoke_loam_F1_N1_c4a | a2ba90b | loam F1 N1 | 1 | amesos: klu | 2e-05 | 7 | upwind | 1800 | 368.2 | 0 | 4818 | 86 | all pass |
| smoke_loam_F1_N1_c4b | a2ba90b | loam F1 N1 | 1 | amesos: klu | 2e-05 | 7 | upwind | 1800 | 366.6 | 0 | 4818 | 86 | all pass |
| smoke_loam_F1_N1_c4c | a2ba90b | loam F1 N1 | 1 | amesos: klu | 2e-05 | 7 | upwind | 1800 | 364.7 | 0 | 4818 | 86 | all pass |
| smoke_loam_F1_N1_c4d | a2ba90b | loam F1 N1 | 1 | amesos: klu | 2e-05 | 7 | upwind | 1800 | 362.3 | 0 | 4818 | 86 | all pass |
| smoke_loam_F1_N1_s1c | a2ba90b | loam F1 N1 | 1 | amesos: klu | 2e-05 | 7 | upwind | 1800 | 310.4 | 0 | 4240 | 153 | all pass |
| smoke_loam_F1_N1_am1c | a2ba90b | loam F1 N1 | 1 | amesos: klu | 2e-05 | 7 | arithmetic | 1800 | 308.6 | 0 | 4501 | 235 | all pass |

(Table from pids-03, `smoke_table_v2.md`, sha256 345c2c62…. `_s2` of loam N1 is the dropped step-growth trial; `_s2` of
loam N2 is the four-process trial; `_c4a` to `_c4d` are the slowdown test; `_s1c` and `_am1c` are the control pair.)

What they were used for: cost, solver behaviour, gates, three confirmations
(surface area = projection; slope = tan; outlet flux follows normal depth, which uses outlet depth and flux and
gives a Froude number), and ATS-against-ATS differences in outflow and soil water between settings. These are
hydrologic information about ATS's answer. **No ATS outflow from any smoke run was compared with an in-house result, and none is to be before the
record.**

Changes to the ATS case made in the smoke phase, with the reason:
1. Column building off and one process: ATS rejects the tilted mesh when it splits it by columns.
2. Direct factorization as the preconditioner of the linear solve: the iterative solve hit its limit in 92 % of solves in the one-unit loam run. Neutral: 0.0016 L outflow.
3. Relative-permeability smoothing, width 2e-5: without it the clay run stalls at the start of ponding (median step
   0.02 s). The width is derived from the in-house 0.5 mm; no other width was tried. This changes the soil curve
   slightly and is not a pure solver setting; see difference 4.
4. Dropped after trial: looser step growth (neutral, slower); four processes with another partitioner (neutral,
   slower).

## 4. Runs

All nine units, 10 %, long storm, final settings, one process each.

| Code | Soil | Mesh | Fills | Face rule | Nonlinear tolerance | Projected wall, side by side [s] | Cap [s] | Stage |
|---|---|---|---|---|---|---|---|---|
| L1 | loam | F1 | yes | upstream | 1e-6 | 13,200 | 21,600 | 1 |
| L2 | loam | F1 | no | upstream | 1e-6 | 13,200 | 21,600 | 1 |
| L3 | loam | F0 | yes | upstream | 1e-6 | 2,000 | 7,200 | 1 |
| L4 | loam | F0 | no | upstream | 1e-6 | 2,000 | 7,200 | 1 |
| L5 | loam | F0 | yes | upstream | 1e-7 | 9,100 | 28,800 | 1 |
| L6 | loam | F0 | no | upstream | 1e-7 | 9,100 | 28,800 | 1 |
| L7 | loam | F1 | yes | arithmetic mean | 1e-6 | 13,200 | 21,600 | 1 |
| L8 | loam | F1 | no | arithmetic mean | 1e-6 | 13,200 | 21,600 | 1 |
| C1 | clay | F1 | yes | upstream | 1e-6 | 75,000 | 108,000 | 2 |
| C2 | clay | F1 | no | upstream | 1e-6 | 75,000 | 108,000 | 2 |

Launch commands: `launch_lines_v3.txt`, sha256 6c5aa7be5fc6f50a687a5f073f6a199631c0032d1c9a17bd0b3f61fb9ee70c9d, ten
lines, every setting spelled out; copied into the run folder's `reviewer/` before the launch and into the record.
Launchers (out of the repo, accepted by the reviewer): `stage1.py` 197b0ac2…, `stage2.py` 89153e05….

Comparators for the reader: L1, L3, L5, L7 against SS2 (K1 rerun); L2, L4, L6, L8 against D1; C1 against SS5 (K1
rerun); C2 against D2; L1 and L7 a second time against A1, L2 and L8 against the new F1 control.

Projection method: loam F1 from a power law through the measured one- and two-unit walls (329 s, 1,016 s; exponent
1.63); clay F1 from the clay one-unit wall (1,881 s) times loam's factor; F0 from the measured F0 one-unit walls
(loam 50.0 s, 0.152 of F1; clay 247.5 s); tolerance 1e-7 as 4.5 times (arm C: 4 to 5 times); all times 1.12 for
runs side by side (four one-unit loam runs at once took 362 to 368 s against 329 s alone; the machine has four
performance cores). The extrapolation runs over more than two doublings
beyond the data. Runs without fills are assumed to cost the same; measured on one loam F1 unit only (310 s without, 329 s with;
arithmetic mean 309 s and 319 s), not for clay.

Rules:
1. Stage 1 is the eight loam runs in the order L1 to L8, at most four side by side (`stage1.py 4 --with-am`). A run
   that ends with an error or is capped stops further launches. The runs not yet started then resume in the same
   order, unchanged, once the reviewer has recorded the cause; a run is withheld only if the cause would make it
   fail in the same way, with the reason recorded, and a withheld run counts as missing in §7. No reading of any
   completed run enters that decision.
2. Stage 2 (clay, both runs side by side, `stage2.py --go`) starts only when every stage 1 run has a recorded
   disposition (completed, capped, failed or withheld) and the reviewer has seen the gates of the completed ones
   and released stage 2 in a message. Refit: clay F1 projection = 1,881 s × (the larger
   completed wall of L1 and L2) / 329 s. Walls measured side by side are used as they are; C1 and C2 also run side
   by side. If neither L1 nor L2 completed, or the refit exceeds 86,400 s, stage 2 goes back to Arik. The rule trips if
   L1 or L2 takes more than 15,111 s; the projection is 13,200 s, so the margin is small.
3. A run that is capped or fails is not rerun without Arik. A diagnostic or repeated run never replaces a
   registered run's result; both are reported.

## 5. Gates per ATS run (a failed gate gives no comparison for that run's pair)

- G1 completes to 0.9 d, exit 0, not capped.
- G2 rain = 2,700 L within 1e-6 relative.
- G3 start soil water equals the in-house start on the same mesh within 1e-5 relative (computed by the reader with
  the in-house code; loam F1 7,107.373 L, clay F1 10,498.479 L), and no start surface water.
- G4 books: |rain − outflow − change of soil water − change of surface water| at 0.9 d, over the whole domain, is
  at most 1e-3 of the rain. Reported beside it, not gated: surface exchange minus soil storage change, and each
  fill's balance. A per-unit reading is flagged in the record if the absolute value of its fill's balance at 0.9 d
  exceeds 0.5 L.
- G5 series: every column finite at every step, time strictly increasing, entity counts of every observed region as
  expected at every step.
- G6 readings: every registered reading exists. A time (t10, t50, t90, t95) may be "not reached"; that is a valid
  reading, not a failed gate. Any other missing or non-finite reading fails.
- If the reader stops with an error on a run's output (for example a missing column), that run fails its gates;
  the error text is reported.

## 6. Readings and marks

Definitions as registration d4df945 §4, from per-step series; volumes from fluxes summed over every accepted step.
Reader: `prototype/ats_strip/read_case.py`, sha256 cb274e75b7f5defae55d5af44c3746db5a7053a108aa86c2415061e320772f06,
with `spec.py` (d3cca8bf…) and `unit2d/chain_read.py` (61b31227…). The reader does not compare the unit mesh or the
tolerance of a pair; it reports the comparator's mesh.
Marks as d4df945: volumes the larger of 2 % of the comparator's absolute value and 0.5 L (per metre of width; the
strip is 1 m wide); times 0.005 d; peak rate 5 %; e = |ATS − in-house| / mark. A time "not reached" in one run and
reached in the other counts as e > 1; "not reached" in both counts as e = 0. The reader applies no marks; the record's table generator does.

- **Headline H.** Mark, fixed here and not recomputed: 17.05 L loam (2 % of 852.28 L, against F2), 12.55 L clay (2 %
  of 627.42 L). Wide band: 2 % of the rain = 54 L.
- **Single runs** (each ATS run against its comparator): Q, storage change, surface water at the end, peak outlet
  rate, t10/t50/t90 against the comparator's final outflow: 7 readings per run, 14 per pair. Reported with e, and
  counted per comparison, never pooled: the primary pair (14), the loam same-mesh pair (14), and each of the
  screen and face-rule pairs against its comparators (14 each).
- **Per unit:** intake through fill tops, wall and base exchange, largest fill storage, t95, ψ_b: descriptive.
- **Loam on the same mesh:** H and the single-run readings against A1 and the new F1 control, reported beside the
  primary comparison.

## 7. Outcome per soil (fixed words)

Set by the soil's F1 pair only (loam: L1, L2; clay: C1, C2), in this order:

1. **No comparison** — either run of the pair is missing, capped, or fails a gate.
2. **Agrees within the mark** — e(H) ≤ 1.
3. **Agrees within 2 % of rain** — e(H) > 1 and |H(ATS) − H(in-house)| ≤ 54 L.
4. **Disagrees** — |H(ATS) − H(in-house)| > 54 L.

For loam the word is set by the primary comparison (F2 comparators). Always stated with the word:
- the number of the primary pair's 14 single-run readings with e > 1, and which; each run's own Q difference, so that a cancelling pair
  of errors in H is visible;
- for loam, the same-mesh H difference (against A1 and the F1 control);
- **the ATS screen (loam only), always worded as a screen:** "ATS checked on two meshes (F0, F1) and, on F0 only,
  at a tighter nonlinear tolerance". Its figures: H(L1,L2) − H(L3,L4) and H(L5,L6) − H(L3,L4), and the same for
  each run's Q. If either H figure exceeds 17.05 L in absolute value, the loam word also carries "ATS result
  sensitive to mesh or tolerance". If a pair of the screen is missing, capped or fails a gate, the loam word
  carries "ATS screen incomplete" and names the pair. F0 is coarser than F1, so the mesh figure shows sensitivity,
  not convergence; no outcome claims that the ATS result is independent of mesh, tolerance or step.
- **ATS with the in-house face rule (loam only):** H(L7,L8) against the same comparators, with its e, and
  H(L7,L8) − H(L1,L2). It is reported beside the word and never replaces it. If L7 or L8 is missing, capped or
  fails a gate, the record says so.
- clay always carries "no ATS mesh or tolerance check for clay" and "no ATS run with the in-house face rule for
  clay".

What no outcome shows: one storm, one start, one geometry, nine units, 10 %. Agreement of two codes that share the
equations, the parameters and the mesh is not agreement with field behaviour.

## 8. If a soil's word is "Disagrees" or "Agrees within 2 % of rain" (registered ladder; each rung needs its own cost check and, over 3,600 s, Arik)

1. One level unit in both codes. 2. One sloped unit in both codes. 3. For clay, the nine-unit ATS pair with
arithmetic-mean relative permeability (difference 5); for loam this is L7, L8.

## 9. Rules

- No nine-unit ATS run before this registration is committed.
- Any change to the generator, runner or reader goes to the reviewer before use. After any nine-unit result, a
  reader change keeps and runs both versions and the record reports both classifications; a change to the case or
  its settings gives a new, separately labelled run and leaves the registered run's outcome standing.
- Launches on mains power only; no tracked edit while a run is going; nothing is pushed unless Arik asks.
- The reviewer recomputes H and the gates from each run's `obs.dat` with a script of their own.
- Codex reads this registration before it is fixed, and the record's draft before it is committed.
