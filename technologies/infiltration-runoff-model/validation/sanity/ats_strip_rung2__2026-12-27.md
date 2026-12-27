# ATS check of the sloped strip: supplement, one sloped unit in both codes (2026-12-27)

**Accepted by the reviewer (pids-5d) on 2026-12-27.** Codex read draft 2 ("accept with changes", six findings). All are taken in this text, and the table script is unchanged. Codex did not read the final text. The reviewer checked it against draft 2.

- This is a supplement to `ats_strip_check__2026-12-27.md` (09dbbca). That record and its two outcome words do not change. This supplement has no outcome word.
- **Why:** Arik answered the reviewer (pids-5d): "Run the comparison first". This is rung 2 of the ladder in registration c671c95 §8, for loam. Rung 1 (one level unit) was not approved.
- **Plan:** `docs/plans/2026-12-27-ats-rung2-plan.md`. The reviewer accepted it before the runs. It was not committed before the runs.
- **Case:** loam, 10 % slope, one unit of 1 m, mesh F1. The storm is 0.6 d of rain at 0.5 m/d, then 0.3 d without rain. The rain is 300 L per metre of width. The start is that of the last unit of the nine-unit strip. There is no run-on.
- **Code:** as in step 1 (head 09dbbca, no code change). The in-house model is f9dc404.
- **Terms:** as in step 1. **r** is the one-unit difference divided by one ninth of the nine-unit difference, both as ATS minus in-house F1.

## 1. Result

In one unit with no run-on, ATS also gives less outflow than the in-house model. The missing outflow is water that ATS keeps below the surface. The difference is about one ninth of the nine-unit difference.

**Read the r figures with two facts.**

1. The one unit is the last, wettest unit of the strip, and it gets no run-on.
2. The meanings of r were written with the step 1 per-unit figures known. Against in-house F2, fill-top intake was 3.8 to 4.9 L lower in ATS in every one of the nine units.

**A gate was read again after the runs.** Under the literal words of the plan, the kept script gives no comparison on either mesh and no r figure, because a failed control suppresses both runs of the pair. I changed the reading after the runs and before I read any figure of ATS against in-house. The reviewer accepted the change (§4).

| against in-house F1 (same mesh) | ATS | in-house | ATS minus in-house | e | one ninth of nine units | r |
|---|---|---|---|---|---|---|
| Q, with fills [L] | 57.86 | 61.34 | -3.48 | 2.84 | -2.93 | 1.19 |
| Q, control [L] | 135.82 | 140.53 | -4.71 | 1.68 | -4.72 | 1.00 |
| H [L] | -77.96 | -79.19 | +1.23 | 0.77 | +1.79 | 0.69 |

The three r figures are in one class, 0.5 to 1.5. The plan's words for this class are: "a gap of about the per-unit size is there in one unit. This points to something each unit does (infiltration)." No class names a cause. In particular, the run does not separate intake from the surface law (§6).

- A gap of this size does not need run-on or routing between units. The one unit still has its own surface routing and outlet (§6).
- H for one unit is inside its mark against in-house F1 (e = 0.77). It is outside its mark against in-house F2 (+1.75 L, e = 1.10).
- As a part of the 300 L of rain, the differences are 1.2 % (Q with fills), 1.6 % (Q control) and 0.4 % (H).

## 2. Other readings

The full tables are in Appendix C.

- The storage change differs by the same volume as Q, with the opposite sign. No water is on the surface at 0.9 d in either code. ATS puts the extra water below the surface.
- The peak outflow rate is inside its mark, with fills and without, against F1 and F2.
- ATS reaches 10 %, 50 % and 90 % of the in-house total outflow 0.015 to 0.025 d later, against F1 and F2 (e = 3.0 to 5.1). These times use the in-house total as the reference. A smaller ATS outflow also makes them later.

## 3. Post hoc: the extra water per unit in the nine-unit pairs

The plan added this reading. It uses saved outputs and no new run.

| ATS minus in-house F1, subsurface water [L] | unit 0 (upslope) | unit 4 | unit 8 (downslope) | sum of nine |
|---|---|---|---|---|
| with fills | 3.60 | 2.88 | 2.75 | 26.40 |
| control | 5.04 | 4.71 | 4.56 | 42.48 |

- In every unit, ATS stores more water below the surface than the in-house model.
- The difference is highest at unit 0 and falls a little downslope. The nine-unit difference does not build up downslope.
- Unit 8 has the same start as the one unit of §1. With run-on, it shows 2.75 L (fills) and 4.56 L (control). Alone, the unit shows 3.48 L and 4.71 L. This comparison was not planned.

## 4. Gates, runs and cost

- ATS: both runs ended with exit 0, not capped, in 342 s and 316 s, side by side. Gates G1 to G6 pass in all four readings. Each `obs.dat` is identical to that of its pilot run (`smoke_loam_F1_N1_s1` and `s1c`). The pilot runs are not results.
- In-house: four runs, one after another. All ended with exit 0, not capped, in 8, 6, 41 and 29 s.
- In-house imbalance: the largest domain and unit entry in the four runs is about 6.1e-6 L. The largest fill entry of the two runs with fills is about 5.9e-8 L.
- No run was rerun. Each launch was on mains power with a clean tree.

**The gate that was read again.** The plan said: "worst imbalance at most 0.3 L (summary.json `worst_imbalance_L`)". In the two controls, the fill entry of that field is 40.2 L (F1) and 40.0 L (F2).

- `strip9.py`, lines 176 and 177, computes the entry. It is the intake over the fill footprint, minus the net flow out through the fill faces, minus the change of fill storage.
- A control has no fill cell and no fill face. The entry is then the intake, and it is not an imbalance.
- The step 1 controls D1, ctlF1 and D2 have the same entry (40.4, 40.6 and 23.1 L).
- As read now, the gate takes the domain and unit entries for every run. It takes the fill entry only for a run with fills.
- The script with the literal reading is kept (Appendix A).

**Order of events.** The plan was accepted before the runs. The gate re-read and the script were accepted after the runs and before any figure was read. This order rests on the message records of the two sessions. It is the attestation of the author and of the reviewer, and the run files do not prove it. The reviewer wrote it down after the fact, with the message ids, in `~/parflow-runs/ats_strip/reviewer/reviewer_notes.json`, entry `rung2_reviewer_acceptances`.

**A weakness of the table script.** `rung2_tables.py` checks only the gates that are present in a reading. It treats a missing unit or fill imbalance entry as empty. It can then report "all pass" for an incomplete file. All the required entries are present in the files used here (Codex checked this). The script is unchanged.

## 5. Check by the reviewer

The reviewer (pids-5d) recomputed the ATS side from the two obs.dat files with their own script (`reviewer/recompute.py` 786b40fd, output `reviewer/recompute_rung2.txt` 710c8a0a): Q 57.857 L (U1) and 135.822 L (U2), H −77.964 L, rain 300.000 L in both, books 1.4e-4 and 1.7e-4 L. With Q from the four in-house `summary.json` files (61.341, 140.531, 61.677, 141.387 L) the differences are −3.484, −4.709 and +1.225 L against F1, and −3.819, −5.566 and +1.746 L against F2, as in the tables. The reviewer did not recompute the peak, the times, r's nine-unit side beyond the step 1 check, or the post hoc per-unit table. The reviewer read `strip9.py` lines 176 to 177 and the four summaries before accepting the gate re-read, and read `rung2_tables.py` in full before it read any output.

## 6. Limits and what is open

- One unit, one start, one storm, one slope, loam only.
- The run does not show which difference makes the gap. These registered differences (§3 of the registration) act inside one unit: the surface slope and depth measure (2), the surface law (3), the smoothing of relative permeability (4), the face rule in the soil (5) and the flux method in the soil (6).
- **ATS mesh.** ATS ran one mesh here. In the strip, the ATS step from F0 to F1 changed Q by +21.7 L with fills and +45.0 L without. It changed H by -23.3 L. The table gives one ninth of each step beside the one-unit gap. This comparison is post hoc: it is not in the plan, and it uses existing outputs.

| per unit [L] | ATS step F0 to F1 in the strip, divided by 9 | one-unit gap, ATS minus in-house F1 |
|---|---|---|
| Q, with fills | +2.4 | -3.5 |
| Q, control | +5.0 | -4.7 |
| H | -2.6 | +1.2 |

- The mesh step is of the size of the gap, or larger. It moved ATS toward the in-house values. It is not known how much of the gap stays on a finer ATS mesh.
- Agreement or disagreement of two codes is not agreement with field behaviour.
- Rung 1 (one level unit) is not run and not approved.
- A one-unit ATS pair on mesh F2 can test the mesh question. The generator already has this mesh. It is not on the registered ladder, its cost is not measured, and it needs an answer from Arik.

## Appendix A. Files and their sha256

Paths are under `~/parflow-runs/ats_strip/`. The plan, `rung2_tables.py` and its test are also committed with this supplement, byte for byte.

| file | sha256 |
|---|---|
| `rung2/plan_v2.md` | `6537fdfc1b05e31ba8a9e1c35b9c4beee7f4a43c8ebc420e53fc8b99c4f3022e` |
| `rung2/inhouse_launch.sh` | `d2866804b4774817bed6def2ba71df6b2d5ce6ac77ba6c51ad26e9f20b6f38a4` |
| `rung2/rung2_tables.py` | `b6ce97cafc951517c3f2dc337aaee81e2b8a81347ae649f48f5f3b731a36d807` |
| `rung2/test_rung2_tables.py` | `a7fa5c7591f447c50c187ac36402cfc1d8d11851e4e66c6a14fe8ccc37b6eafb` |
| `rung2/rung2_tables.md` | `ded89749fe02583e174cd056df172f852056ab502d67a14e2e7e0be0f9edae2b` |
| `rung2/rung2_tables_v1_literal.py` | `1e8515b5f66b618bc9597dd7003074ece3ccb36566fefac3ef89e12cb12e4ec8` |
| `rung2/test_rung2_tables_v1.py` | `0e35330a16ac130053b0e86c2bb34be96556a8df600655daf412b46842cb32c8` |
| `rung2/U1.vs_inhouse_F1.json` | `acea4f12ba428683493ce3636146d0478954f65cb17b35a2c2340b591bf567e7` |
| `rung2/U1.vs_inhouse_F2.json` | `45bba430718327d04dfd1a00308780d269686953f4589d48de41e8e63a569dc0` |
| `rung2/U2.vs_inhouse_F1.json` | `12e8334d1e9f667b09650c4c38280b26f8b6328aecb7c3816443a150c7fc3a36` |
| `rung2/U2.vs_inhouse_F2.json` | `940462791b73a3221159b684816ff5b7f83d267caa59d189b19c79a60c204269` |
| `U1_loam_F1_N1_S0.1/obs.dat` | `ca1e0606a563545a312ef3b05194db3057df2830533ed1708022b933c3888606` |
| `U2_loam_F1_N1_S0.1_control/obs.dat` | `fb1507b0e01b5ea7ac94db215467188b99512724a806e68cffb5cd233169b37c` |
| `rung2/inhouse_loam_F1_N1_S0.1/summary.json` | `0b459ef192b9661d8ab84f2765818fc23acfea0d4d87eb9b09a307a456429baa` |
| `rung2/inhouse_loam_F1_N1_S0.1_control/summary.json` | `d45046f82b7898f666c372d6c37e0876c3971caa9b958cf8e404cf9e749ba9e8` |
| `rung2/inhouse_loam_F2_N1_S0.1/summary.json` | `79e55068a48a58b7bf70665a8ffb439a98ff8325d9731dc8921f218287b88a63` |
| `rung2/inhouse_loam_F2_N1_S0.1_control/summary.json` | `81727031172de6ec83cf11e7f6f2e6acd87599abe194615e7c06fd07726202bb` |
| `reviewer/recompute.py` | `786b40fdbc6915bdf52b24abf64efdf6f5515bb058509e36e06147b49a2cb0e2` |
| `reviewer/recompute_rung2.txt` | `710c8a0aef2301964065d0b4389c632e64c4275fdba3f07b214aeb67e06c4ec5` |

## Appendix B. Launch commands

`M` is `technologies/infiltration-runoff-model`. ATS, two side by side (U2 also has `--control`):

```
caffeinate -s -i M/.venv/bin/python M/prototype/ats_strip/run_ats.py NAME --soil loam --level 1 --n-units 1 \
  --nltol 1e-6 --cap 1800 --kr "upwind with Darcy flux" --max-dt 43.2 --precon "amesos: klu" --min-its 7 \
  --partitioner "" --kr-smooth 2e-5 --ranks 1 --concurrent 2 --kind read [--control]
```

NAME is `U1_loam_F1_N1_S0.1`, and `U2_loam_F1_N1_S0.1_control`.

In-house (`inhouse_launch.sh`):

```
#!/bin/bash
# plan_v2.md §1: the four in-house runs, one after another; mains and a clean tree at 09dbbca before each; no rerun
REPO=/Users/arik/github/PIDS
M=$REPO/technologies/infiltration-runoff-model
W=$HOME/parflow-runs/ats_strip/rung2
PY=$M/.venv/bin/python
for spec in "F1 " "F1 control" "F2 " "F2 control"; do
  read -r mesh control <<< "$spec"
  out=$W/inhouse_loam_${mesh}_N1_S0.1${control:+_control}
  pmset -g batt | head -1 | grep -q "AC Power" || { echo "on battery: not launched $out"; exit 1; }
  [ -z "$(git -C $REPO status --porcelain)" ] || { echo "tree not clean: not launched $out"; exit 1; }
  [ "$(git -C $REPO rev-parse --short HEAD)" = 09dbbca ] || { echo "HEAD moved: not launched $out"; exit 1; }
  if ls -d $out* >/dev/null 2>&1; then echo "exists: not launched $out"; exit 1; fi
  extra=()
  [ -n "$control" ] && extra=(--no-features)
  date "+%F %T start $(basename $out)"
  caffeinate -s -i $PY $M/prototype/unit2d/capped_any.py 1800 $out -- $PY $M/prototype/unit2d/strip9.py $out \
    --soil loam --storm long --unit-mesh $mesh --n-units 1 --slope 0.1 --sheet-slope 0.1 --anchor last_nine \
    --kind read "${extra[@]}"
  $PY -c 'import json,sys; c=json.load(open(sys.argv[1])); sys.exit(0 if c["returncode"]==0 and not c["capped"] else 1)' $out.cap.json \
    || { echo "failed or capped: $out; stopping"; exit 1; }
done
date "+%F %T all four ended"
```

## Appendix C. Output of `rung2_tables.py` (heading levels lowered by one, otherwise not edited)

## Rung 2, loam: one sloped unit in both codes (plan_v2.md 6537fdfc). Diagnostic: no outcome word.

### Runs and gates

| run | wall [s] | gates | imbalance [L] (ATS books; in-house worst) |
|---|---|---|---|
| U1_loam_F1_N1_S0.1 | 342 | all pass | 0.000143 |
| U2_loam_F1_N1_S0.1_control | 316 | all pass | 0.000171 |
| inhouse_loam_F1_N1_S0.1 | 8 | all pass | 4.73e-07 |
| inhouse_loam_F1_N1_S0.1_control | 6 | all pass | 6.11e-06 (fill entry 40.2, not gated) |
| inhouse_loam_F2_N1_S0.1 | 41 | all pass | 1.66e-07 |
| inhouse_loam_F2_N1_S0.1_control | 29 | all pass | 2.53e-06 (fill entry 40, not gated) |

In-house gate as read here: the domain and unit entries of worst_imbalance_L, and the fill entry only for a run with fills. In a control there is no fill cell and no fill face, so the fill entry is the surface intake over the fill footprint (strip9.py:176-177), not an imbalance. The plan's words were 'worst imbalance at most 0.3 L'; this reading was made after the runs.

- U1_loam_F1_N1_S0.1 obs.dat: identical to the pilot smoke_loam_F1_N1_s1 (run ca1e0606a563, pilot ca1e0606a563).
- U2_loam_F1_N1_S0.1_control obs.dat: identical to the pilot smoke_loam_F1_N1_s1c (run fb1507b0e01b, pilot fb1507b0e01b).

### One unit, ATS F1 against in-house F1 (same mesh)

| reading | fills: ATS | in-house | ATS - in-house | e | control: ATS | in-house | ATS - in-house | e |
|---|---|---|---|---|---|---|---|---|
| Q | 57.86 | 61.34 | -3.48 | 2.84 | 135.82 | 140.53 | -4.71 | 1.68 |
| dW | 242.14 | 238.66 | 3.48 | 0.73 | 164.18 | 159.47 | 4.71 | 1.48 |
| dSurf | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| peak | 172.1 | 175.2 | -3.054 | 0.35 | 257.2 | 258.1 | -0.899 | 0.07 |
| t10 | 0.1416 | 0.1225 | 0.0191 | 3.82 | 0.1178 | 0.1026 | 0.0152 | 3.03 |
| t50 | 0.4174 | 0.3947 | 0.0228 | 4.55 | 0.3434 | 0.3258 | 0.0177 | 3.53 |
| t90 | 0.5846 | 0.5645 | 0.0201 | 4.02 | 0.5638 | 0.5456 | 0.0182 | 3.64 |

| pair | H: ATS | in-house | ATS - in-house | e |
|---|---|---|---|---|
| H [L] | -77.96 | -79.19 | 1.23 | 0.77 |

### One unit, ATS F1 against in-house F2 (loam working mesh)

| reading | fills: ATS | in-house | ATS - in-house | e | control: ATS | in-house | ATS - in-house | e |
|---|---|---|---|---|---|---|---|---|
| Q | 57.86 | 61.68 | -3.82 | 3.10 | 135.82 | 141.39 | -5.57 | 1.97 |
| dW | 242.14 | 238.32 | 3.82 | 0.80 | 164.18 | 158.61 | 5.57 | 1.75 |
| dSurf | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| peak | 172.1 | 175.3 | -3.186 | 0.36 | 257.2 | 258 | -0.869 | 0.07 |
| t10 | 0.1420 | 0.1192 | 0.0228 | 4.57 | 0.1181 | 0.0993 | 0.0188 | 3.76 |
| t50 | 0.4189 | 0.3934 | 0.0254 | 5.09 | 0.3451 | 0.3241 | 0.0211 | 4.21 |
| t90 | 0.5864 | 0.5643 | 0.0221 | 4.42 | 0.5668 | 0.5452 | 0.0215 | 4.31 |

| pair | H: ATS | in-house | ATS - in-house | e |
|---|---|---|---|---|
| H [L] | -77.96 | -79.71 | 1.75 | 1.10 |

### r = one-unit difference / (nine-unit difference / 9), on F1

Read these figures with two facts. (1) The one unit is the last, wettest unit of the strip, and it gets no run-on. (2) The meanings of r were written with the step 1 per-unit figures known: fill-top intake 3.8 to 4.9 L lower in ATS in every unit.

| quantity | one unit [L] | nine units / 9 [L] | r | class |
|---|---|---|---|---|
| Q fills | -3.48 | -2.93 | 1.19 | same |
| Q control | -4.71 | -4.72 | 1.00 | same |
| H | 1.23 | 1.79 | 0.69 | same |

All three: about the per-unit size (0.5 <= r <= 1.5). This points to something each unit does (infiltration).
No class names a cause.

For F2 (no class is assigned):

| quantity | one unit [L] | nine units / 9 [L] |
|---|---|---|
| Q fills | -3.82 | -3.18 |
| Q control | -5.57 | -5.61 |
| H | 1.75 | 2.43 |

### Post hoc (plan §7, no run): change of subsurface water per unit, nine-unit pairs, ATS - in-house [L]

| unit (0 is upslope) | fills, F1 | control, F1 | fills, F2 | control, F2 |
|---|---|---|---|---|
| 0 | 3.60 | 5.04 | 4.08 | 6.10 |
| 1 | 2.93 | 4.79 | 3.17 | 5.75 |
| 2 | 2.91 | 4.77 | 3.17 | 5.70 |
| 3 | 2.90 | 4.74 | 3.15 | 5.65 |
| 4 | 2.88 | 4.71 | 3.11 | 5.59 |
| 5 | 2.85 | 4.67 | 3.07 | 5.53 |
| 6 | 2.81 | 4.62 | 3.02 | 5.46 |
| 7 | 2.78 | 4.57 | 2.97 | 5.39 |
| 8 | 2.75 | 4.56 | 2.89 | 5.33 |
| sum | 26.40 | 42.48 | 28.64 | 50.52 |
