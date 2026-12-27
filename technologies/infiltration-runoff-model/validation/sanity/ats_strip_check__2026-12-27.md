# ATS check of the sloped strip (step 1): record (2026-12-27)

**Accepted by the reviewer (pids-5d) on 2026-12-27.** Codex read draft 1 ("accept with changes", eight findings). All were taken (§1, §3 to §7 and Appendix C). Finding 5, a reader-error path in `record_tables.py`, is taken as a note in §6, and the script is unchanged. The reviewer checked the changes of draft 2 against draft 1. Codex did not read draft 2.

- **Registration:** `docs/plans/2026-12-26-ats-strip-check-registration.md` (c671c95), written by the reviewer.
- **Code:** ATS 1.6.0 in a container, with `prototype/ats_strip/` at head c671c95 (no change from the registered a2ba90b). The in-house model is f9dc404 (frozen). The reader and `spec.py` have the registered sha256, and the launchers are unchanged.
- **Runs:** `~/parflow-runs/ats_strip/`. Ten registered runs: L1 to L8 (loam) and C1, C2 (clay). All completed. None was rerun.
- **Readings:** `~/parflow-runs/ats_strip/record/`, 14 files from the registered reader `read_case.py`, made after the last run had ended.
- **Tables:** `prototype/ats_strip/record/record_tables.py` made every table in Appendix C, except the addition at its end. The generator printed no per-unit table for L3, L5 and L7, and `post_units.py` added them after the reading. The numbers in the text come from those tables, unless the text says "post hoc".
- **Independent check:** pids-5d recomputed from each `obs.dat` with a script of their own (`reviewer/recompute.py`, output `reviewer/recompute_out.txt`).
  - H agrees with the tables on every pair: loam -830.406 L, F0 -807.096 L, F0 at 1e-7 -807.105 L, face rule -838.769 L, clay -621.633 L.
  - The rain is 2,700.000 L. The books and series checks agree with the reader's in all ten runs.
  - It also recomputes the Q and the storage change of each ATS run. It does not recompute the peak rate or the times, and it does not read the in-house runs.
  - It also confirms the pulse of §4 (at 0.02 d: L7 78.68 L, L8 79.48 L, L1 and L2 0.00 L).

## Terms

- **Q** is the surface outflow at the outlet at 0.9 d, in L per metre of width.
- **H** is Q with the fills minus Q without the fills (the control). A negative H means that the fills lower the runoff.
- **F0, F1, F2** are the meshes, from coarse to fine.
- **Mark** is the registered tolerance. **e** is |ATS - in-house| / mark.
- **Upstream** and **arithmetic mean** are two rules for the relative permeability on a face between two cells. ATS uses the upstream cell in the main runs. The in-house model uses the arithmetic mean.

## 1. Outcomes

**Loam: Agrees within 2 % of rain.** ATS checked on two meshes (F0, F1) and, on F0 only, at a tighter nonlinear tolerance. ATS result sensitive to mesh or tolerance.

- H(ATS) = -830.41 L, H(in-house) = -852.28 L, difference 21.88 L, mark 17.05 L, e = 1.28.
- Single-run readings with e > 1: 9 of 14 (fills Q, fills t10, fills t50, fills t90, control Q, control dW, control t10, control t50, control t90).
- Q difference, ATS minus in-house: fills run -28.64 L, control run -50.52 L.
- Same mesh: H(ATS) - H(in-house F1) = 16.07 L.
- Screen: H(L1,L2) - H(L3,L4) = -23.31 L, H(L5,L6) - H(L3,L4) = -0.01 L.
- ATS with the in-house face rule: H(L7,L8) = -838.77 L, difference 13.52 L against in-house F2, e = 0.79. H(L7,L8) - H(L1,L2) = -8.36 L.

**Clay: Agrees within the mark.** no ATS mesh or tolerance check for clay. no ATS run with the in-house face rule for clay.

- H(ATS) = -621.63 L, H(in-house) = -627.42 L, difference 5.79 L, mark 12.55 L, e = 0.46.
- Single-run readings with e > 1: 7 of 14 (fills t10, fills t50, fills t90, control dW, control t10, control t50, control t90).
- Q difference, ATS minus in-house: fills run -20.96 L, control run -26.75 L.

The question: does ATS give the same runoff reduction from the fills as the in-house strip? The case is nine units at 10 % slope. The storm is 0.6 d of rain at 0.5 m/d, then 0.3 d without rain. The rain is 2,700 L per metre of width.

| | loam | clay |
|---|---|---|
| H, ATS (mesh F1) | -830.4 L (30.8 % of the rain) | -621.6 L (23.0 %) |
| H, in-house | -852.3 L (31.6 %), mesh F2 | -627.4 L (23.2 %), mesh F1 |
| difference, ATS minus in-house | 21.9 L | 5.8 L |
| mark (2 % of the in-house H) | 17.05 L | 12.55 L |
| e | 1.28 | 0.46 |
| wide band (2 % of the rain, 54 L) | inside | inside |

- The difference between the two codes in H is 0.8 % of the rain in loam and 0.2 % in clay (2.6 % and 0.9 % of the in-house H).
- In both soils, ATS gives a slightly smaller reduction than the in-house model.
- Loam misses the strict mark by 4.8 L.
- The loam gap in H (21.9 L) is about the size of the change of ATS itself from F0 to F1: 23.3 L in H, and 22 and 45 L in Q. That change moves towards the in-house values. This is an observation. It does not show that a finer ATS mesh closes the gap.

### Single runs agree less well than H

| run | Q, ATS | Q, in-house | ATS minus in-house |
|---|---|---|---|
| loam, fills | 368.8 | 397.5 | -28.6 L |
| loam, control | 1,199.2 | 1,249.8 | -50.5 L |
| clay, fills | 1,223.0 | 1,243.9 | -21.0 L |
| clay, control | 1,844.6 | 1,871.4 | -26.7 L |

- ATS gives less outflow than the in-house model in all four primary runs.
- ATS reaches 10 %, 50 % and 90 % of the in-house total outflow later: loam 0.017 to 0.022 d (25 to 32 minutes), clay 0.006 to 0.008 d (8 to 12 minutes).
- These times use the in-house total as the reference. A smaller ATS outflow also makes them later. They are not independent of the gap in volume.
- H agrees better than the single runs because ATS is low both with and without the fills. Part of the shortfall cancels in the difference.
- Loam: 9 of the 14 single-run readings have e > 1: fills Q, t10, t50, t90, and control Q, dW, t10, t50, t90.
- Clay: 7 of 14 have e > 1: fills t10, t50, t90, and control dW, t10, t50, t90.

### Loam on the same mesh

Against the in-house model on F1, H differs by 16.07 L (e = 0.94), inside the mark. 9 of 14 single-run readings are still over their marks.

The readings and the fill balance of each unit are in Appendix C, for every run with fills. They are descriptive. No fill balance is over 0.5 L.

## 2. The ATS screen (loam only)

ATS checked on two meshes (F0, F1) and, on F0 only, at a tighter nonlinear tolerance.

| change in ATS | H | Q, fills | Q, control |
|---|---|---|---|
| F0 to F1 (finer mesh) | -23.3 L | +21.7 L | +45.0 L |
| tolerance 1e-6 to 1e-7, on F0 | -0.01 L | 0.00 L | +0.01 L |

- The mesh figure for H is over 17.05 L. For that reason, the loam word carries "ATS result sensitive to mesh or tolerance". The tolerance has almost no effect.
- ATS was not run on a third mesh. Two meshes do not show that the ATS result has converged.
- The screen does not test the time step of ATS.
- The in-house H changes by 5.8 L from F1 to F2. That is a different mesh step, so the two figures are not a like-for-like comparison.

## 3. ATS with the arithmetic mean (L7, L8, loam only)

These results are registered, and they stand.

- H(L7,L8) = -838.8 L. Against the in-house F2 runs the difference is 13.5 L (e = 0.79).
- H(L7,L8) - H(L1,L2) = -8.4 L.
- Q is higher than with the upstream rule by 78.9 L (fills) and 87.2 L (control).
- 12 of 14 single-run readings have e > 1.

**The pulse of §4 (post hoc) makes the single-run Q, peak and t10 of L7 and L8 unusable as a stand-in for the face rule of the in-house model.** H(L7,L8) is a measured effect of the rule within ATS: H changes by -8.4 L. By 0.02 d the outflow of L7 and L8 differs by only 0.8 L, so the pulse volume nearly cancels in H. The record does not attribute the gap between the codes to the face rule, and does not rule it out, because the cause of the pulse is not found.

## 4. Post hoc: an outflow pulse at the start, and an error in the registration

This section was not registered. `prototype/ats_strip/record/post_pulse.py` makes its figures. They were looked at after the reading, because the peak outflow of L7 and L8 was 4,421 and 4,395 L/d per m. The rain rate is 4,500.

| run | outflow by 0.02 d | largest rate | rate over 3,000 L/d |
|---|---|---|---|
| L1, upstream, fills | 0.0 L | 1,557 L/d (at 0.6 d) | never |
| L2, upstream, control | 0.0 L | 2,265 L/d (at 0.6 d) | never |
| L7, arithmetic mean, fills | 78.7 L | 4,421 L/d (at 0.0025 d) | 0.0014 to 0.019 d |
| L8, arithmetic mean, control | 79.5 L | 4,395 L/d (at 0.0025 d) | 0.0014 to 0.020 d |

- With the arithmetic mean, L7 gives 78.7 L of outflow in the first 0.02 d (29 minutes), against 90 L of rain in that time. The in-house model uses the arithmetic mean and has no such pulse.
- The pulse is about as large as the extra Q. If it is subtracted, L7 gives 369.0 L against 368.8 L for L1, and L8 gives 1,207.0 L against 1,199.2 L for L2. This is arithmetic. It is not a run without the pulse.
- The t10 and peak readings of L7 and L8 show the pulse.
- **The cause of the pulse was not found.**
- The cause of the single-run gap between the codes (28.6 and 50.5 L in loam) was not found either. The record does not attribute it to the face rule and does not rule the face rule out.
- Open, and not given as a cause: the registration (§3, difference 5) states that both codes take the upstream value at the surface. This was not checked for the arithmetic-mean option of ATS.

**The reasoning of difference 5 in the registration was wrong. The reviewer wrote it and states it as their error.** It predicted that each loam run with the arithmetic mean gives about 80 L more outflow, and that H is about 5 L less negative. It explained this by the face rule at wet fills during the storm. The one-unit pilot runs that gave its numbers have the same start-up pulse (post hoc):

| one-unit pilot (F1) | extra Q with the arithmetic mean | of it in the first 0.02 d |
|---|---|---|
| loam, with a fill | 9.23 L | 8.54 L |
| loam, no fill | 8.72 L | 8.25 L |
| clay, with a fill | 2.81 L | 1.35 L |

- For loam, the prediction of 80 L rested mostly on the pulse. Of the one-unit excess, 8.54 of 9.23 L and 8.25 of 8.72 L left the outlet in the first 0.02 d, and 0.69 and 0.47 L later.
- For clay, only about half of the one-unit excess is in the first 0.02 d.
- The outflow figure came true (78.9 and 87.2 L). The H figure had the wrong sign: H is 8.4 L more negative.
- The clay figure of the registration (about 25 L per run) has no run to test it.

## 5. Gates, settings and cost

- All ten runs pass gates G1 to G6. The start water is within 2.4e-6 of the in-house start (mark 1e-5). The books close within 0.14 L (mark 2.7 L).
- No balance of a fill is over 0.5 L.
- The saved settings of each run agree with its launch line (Appendix B). Every run used c671c95 with a clean tree, on mains power, with an unchanged manifest.
- The ten runs took 149,254 s of run time (41.5 h), side by side. Stage 2 (clay) took 17.7 h.
- C1 took 63,782 s and C2 34,130 s. The refitted projection for each was 67,244 s. The loam runs on F1 took 10,543 to 12,391 s.

## 6. Deviations and approvals

- **Approvals (Arik):** "Proceed with step 1" (to the executing session, 2026-12-26). "Approved, please proceed" for the run table and "Approved please proceed" for L7 and L8 (to the reviewer, the same day).
- No run failed, reached its cap, was withheld or was rerun.
- The reviewer released stage 2 after they recorded a disposition for each stage 1 run (18:10 on 2026-12-26).
- The in-house loam F1 control ran before the registration was fixed (registration §2). The reviewer checked it: completed, Q 1,241.716 L, domain imbalance 4.4e-5 L, one failed step. Its settings name head 88955dd, with the solver files of f9dc404.
- The table scripts `read_all.py` and `record_tables.py` were written after the registration and before the full reading. Before the reading, the reviewer asked for one change to the outcome block (the screen and face-rule figures beside the word). `record_tables.py` went from ec460e92 to f5260422. No ATS run was read with the first version.
- No full reading and no comparison of any L or C run was made before both clay runs had ended.
- The generator left out the per-unit tables and fill balances of L3, L5 and L7 (registration §5 G4 and §6). They were added after the reading with `post_units.py`, which the reviewer accepted.
- `record_tables.py` stops with an error if one of the two readings of a run errors and the other does not. The registration (§5, §7) asks for "No comparison" in that case. Codex found this and reproduced it in memory. This path was not met, because no reading errored. The script is unchanged.

## 7. Limits and what is open

What no outcome shows: one storm, one start, one geometry, nine units, 10 %. Agreement of two codes that share the equations, the parameters and the mesh is not agreement with field behaviour.

- H is the difference in outflow at 0.9 d. It is not shown to be permanent retention.
- The ATS settings were chosen after one-unit and two-unit runs (registration §3.1). One of them, the smoothing of relative permeability, changes the soil curve slightly.
- Clay has one ATS mesh, one tolerance and one face rule.

**The registered ladder (§8).** The loam word is "Agrees within 2 % of rain", so the ladder is open for loam:

1. One level unit in both codes. **Not run.** The ATS generator has the slope fixed at 10 %, so this rung needs a change to it.
2. One sloped unit in both codes. **Not run.**
3. For loam, the nine-unit pair with the arithmetic mean. Done (L7, L8). Within ATS, the rule changes H by -8.4 L (§3). The record does not attribute the gap between the codes to the face rule and does not rule it out (§4).

A new run on the ladder needs its own cost check and an answer from Arik.

## Appendix A. Files and their sha256

| file | sha256 |
|---|---|
| `record/tables.json` | 263f5d463afbb3d68f2d1be50305cd9f9f3a96f5f4f2f58129e9c42258cb9a77 |
| `record/tables.md` | 5ad8e25129c68df86e01bae9221bdff59ebb87d174b4792c97e9ca499708f0bd |
| `reviewer/launch_lines_v3.txt` | 6c5aa7be5fc6f50a687a5f073f6a199631c0032d1c9a17bd0b3f61fb9ee70c9d |
| `reviewer/recompute.py` | 786b40fdbc6915bdf52b24abf64efdf6f5515bb058509e36e06147b49a2cb0e2 |
| `reviewer/recompute_out.txt` | 56381f6805b6509394f931072373daed93cf3356f598506f92c42892cc59ed1f |
| `prototype/ats_strip/record/read_all.py` | 58a8e8ab6ff822ddf42c9c5ed5ef1b33d005e8a336ea7e1f1356d63186dca52f |
| `prototype/ats_strip/record/record_tables.py` | f52604222cec6a597e097a72a27c415eb64f507e38d0c08fdf4fa8b613a0194c |
| `prototype/ats_strip/record/test_record.py` | d7da2a3bd8814ff0f23adb46a3a5c5fe229d4508966cb3b9b9cf2416c6d74ffe |
| `prototype/ats_strip/read_case.py` | cb274e75b7f5defae55d5af44c3746db5a7053a108aa86c2415061e320772f06 |
| `prototype/ats_strip/spec.py` | d3cca8bf4d0b00dd6fea470071cbf681bf658f5374b2dcc27d74a4794572457c |
| `record/C1_clay_F1_N9_S0.1.vs_SS5.json` | ae280eb2f8cfebfea9c8c8d7327e3e30e65713634162199d74c59d60de87e607 |
| `record/C2_clay_F1_N9_S0.1_control.vs_D2.json` | 475441108d0d0a4a1a696a84400cc72f2d352f31a410f320e770d0121002249c |
| `record/L1_loam_F1_N9_S0.1.vs_A1.json` | b42586987e1e250ee39bfb15136433ff338b2b16aab6720d5347ae818c622a19 |
| `record/L1_loam_F1_N9_S0.1.vs_SS2.json` | 9012c25c18cfe11ca530330bd9900303ded2f36cf5de33ba3ca712e93c95be0a |
| `record/L2_loam_F1_N9_S0.1_control.vs_D1.json` | 7fd81dee86dcc4232e7382391ed8ea318ae9929c1d2e3bef60860d7f9dade099 |
| `record/L2_loam_F1_N9_S0.1_control.vs_ctlF1.json` | 02be312249a474a2c8b85db07afab6f7aa4bb4bc92ecde899f54d332be2d5779 |
| `record/L3_loam_F0_N9_S0.1.vs_SS2.json` | a4501c7c6f4131cb98e52c86d2541e0aac221d1fc10647186aa10654d2b23f0e |
| `record/L4_loam_F0_N9_S0.1_control.vs_D1.json` | 6be66f14dcf4e7d139fac8afab3e99b8d538a5d99f76fac5bb9732cb3ef014e0 |
| `record/L5_loam_F0_N9_S0.1_tol7.vs_SS2.json` | 5f1209f171bbd6dbe7ff37ccc603d33d2f6c22ee54addab302ab70b94bdcf464 |
| `record/L6_loam_F0_N9_S0.1_tol7_control.vs_D1.json` | d607ed1f002fa10aa6b23209524ffe5d58425ab9e70a82ffa49fcf0b64351f39 |
| `record/L7_loam_F1_N9_S0.1_am.vs_A1.json` | 107f77561feaac2a7e7b0e702d8c5fdc0f45436266dc61cf000f5bb1c38455d8 |
| `record/L7_loam_F1_N9_S0.1_am.vs_SS2.json` | 483362b1434568eaf17d2aac163b1d7d0109b52594d599cb3dd4eb84262a96a5 |
| `record/L8_loam_F1_N9_S0.1_am_control.vs_D1.json` | d974cc7fe87c835a658b350542e2e815fccd35070d4084149a02054b9374a7e5 |
| `record/L8_loam_F1_N9_S0.1_am_control.vs_ctlF1.json` | 35dada38d18052579819d666fc14f1ffee5aa19d7768f353e7a43b9a845aa991 |
| `C1_clay_F1_N9_S0.1/obs.dat` | bf208d1428394ddfa977313f64249c4214d7c81f2c34ab1cb92dd8fb56d1c2c3 |
| `C2_clay_F1_N9_S0.1_control/obs.dat` | 501d64fec70149573761a8b55108edc0efc05f8056f699f9d018320101f3030f |
| `L1_loam_F1_N9_S0.1/obs.dat` | 99d29f69be4052e426c05244234992063ad3b9611166a394270b0cfa604c18dc |
| `L2_loam_F1_N9_S0.1_control/obs.dat` | 9476002f5b86f390fe092273dd44842c2bcc3f5c6a15964ba62ce23e7c94b1da |
| `L3_loam_F0_N9_S0.1/obs.dat` | d3fc35187dd84048b1bc51f5f94789ddc3d3d192fa800136049b9ca0c1ff4478 |
| `L4_loam_F0_N9_S0.1_control/obs.dat` | 96107b10bceadc5420ccd1929f440ee5ffff1e89e7e3221cd8985a921717a2d8 |
| `L5_loam_F0_N9_S0.1_tol7/obs.dat` | d2e7ebd0ce3afb2fdecdffbe0df0b76533157cbb22172f731e12e0e44bab0c22 |
| `L6_loam_F0_N9_S0.1_tol7_control/obs.dat` | e42cf4f7585a715a7842f7ce0f9552e115d627528cb2c2360b242062c0a41674 |
| `L7_loam_F1_N9_S0.1_am/obs.dat` | cdf6609f17051278944080b17e655ab1a30c9f1f8a377aec4f197f2da42d5f4d |
| `L8_loam_F1_N9_S0.1_am_control/obs.dat` | 8cead3ff53b0b25bcb97da06c4ea01a3561c3b5cf994e76177f875ad71213bdc |
| `record/post_pulse.txt` | 431542920dfed40580dc2fd377e04733f7286cbf796c3f3818ac0bd264ccb3a4 |
| `reviewer/stage1.py` | 197b0ac20d9381dee1bc3006c9dd72e19da5e9453aa0f21af1fd43f606276836 |
| `reviewer/stage2.py` | 89153e059b229cc7fd2635e9a65a2cd11e3be6616efc990e1df4d8f8f34992db |
| `prototype/ats_strip/record/post_pulse.py` | 2baaf1254c9bf22a03e7bd182d9ab54b4b88badd1e3f233fddefecbf534526eb |
| `prototype/ats_strip/record/post_units.py` | 2645bd539e338062966db3e9f30d4c8c68a7fcb52be075ddb59f8cd5f3a7b150 |
| `prototype/ats_strip/record/test_post_units.py` | c2156c13bcafa3637ac1ab1c6964a9cd2ef6570abd84bd8604dd2f63ed6113da |
| `prototype/unit2d/chain_read.py` | 61b31227c49fd37caa03d28359a1f7ae0e4dd6d5adf4e4092fe8a78978396414 |

## Appendix B. Launch commands (`launch_lines_v3.txt`)

```
caffeinate -s -i technologies/infiltration-runoff-model/.venv/bin/python technologies/infiltration-runoff-model/prototype/ats_strip/run_ats.py L1_loam_F1_N9_S0.1 --soil loam --level 1 --n-units 9 --nltol 1e-6 --cap 21600 --kr "upwind with Darcy flux" --max-dt 43.2 --precon "amesos: klu" --min-its 7 --partitioner "" --kr-smooth 2e-5 --ranks 1 --concurrent 4 --kind read
caffeinate -s -i technologies/infiltration-runoff-model/.venv/bin/python technologies/infiltration-runoff-model/prototype/ats_strip/run_ats.py L2_loam_F1_N9_S0.1_control --soil loam --level 1 --n-units 9 --control --nltol 1e-6 --cap 21600 --kr "upwind with Darcy flux" --max-dt 43.2 --precon "amesos: klu" --min-its 7 --partitioner "" --kr-smooth 2e-5 --ranks 1 --concurrent 4 --kind read
caffeinate -s -i technologies/infiltration-runoff-model/.venv/bin/python technologies/infiltration-runoff-model/prototype/ats_strip/run_ats.py L3_loam_F0_N9_S0.1 --soil loam --level 0 --n-units 9 --nltol 1e-6 --cap 7200 --kr "upwind with Darcy flux" --max-dt 43.2 --precon "amesos: klu" --min-its 7 --partitioner "" --kr-smooth 2e-5 --ranks 1 --concurrent 4 --kind read
caffeinate -s -i technologies/infiltration-runoff-model/.venv/bin/python technologies/infiltration-runoff-model/prototype/ats_strip/run_ats.py L4_loam_F0_N9_S0.1_control --soil loam --level 0 --n-units 9 --control --nltol 1e-6 --cap 7200 --kr "upwind with Darcy flux" --max-dt 43.2 --precon "amesos: klu" --min-its 7 --partitioner "" --kr-smooth 2e-5 --ranks 1 --concurrent 4 --kind read
caffeinate -s -i technologies/infiltration-runoff-model/.venv/bin/python technologies/infiltration-runoff-model/prototype/ats_strip/run_ats.py L5_loam_F0_N9_S0.1_tol7 --soil loam --level 0 --n-units 9 --nltol 1e-7 --cap 28800 --kr "upwind with Darcy flux" --max-dt 43.2 --precon "amesos: klu" --min-its 7 --partitioner "" --kr-smooth 2e-5 --ranks 1 --concurrent 4 --kind read
caffeinate -s -i technologies/infiltration-runoff-model/.venv/bin/python technologies/infiltration-runoff-model/prototype/ats_strip/run_ats.py L6_loam_F0_N9_S0.1_tol7_control --soil loam --level 0 --n-units 9 --control --nltol 1e-7 --cap 28800 --kr "upwind with Darcy flux" --max-dt 43.2 --precon "amesos: klu" --min-its 7 --partitioner "" --kr-smooth 2e-5 --ranks 1 --concurrent 4 --kind read
caffeinate -s -i technologies/infiltration-runoff-model/.venv/bin/python technologies/infiltration-runoff-model/prototype/ats_strip/run_ats.py C1_clay_F1_N9_S0.1 --soil clay --level 1 --n-units 9 --nltol 1e-6 --cap 108000 --kr "upwind with Darcy flux" --max-dt 43.2 --precon "amesos: klu" --min-its 7 --partitioner "" --kr-smooth 2e-5 --ranks 1 --concurrent 4 --kind read
caffeinate -s -i technologies/infiltration-runoff-model/.venv/bin/python technologies/infiltration-runoff-model/prototype/ats_strip/run_ats.py C2_clay_F1_N9_S0.1_control --soil clay --level 1 --n-units 9 --control --nltol 1e-6 --cap 108000 --kr "upwind with Darcy flux" --max-dt 43.2 --precon "amesos: klu" --min-its 7 --partitioner "" --kr-smooth 2e-5 --ranks 1 --concurrent 4 --kind read
caffeinate -s -i technologies/infiltration-runoff-model/.venv/bin/python technologies/infiltration-runoff-model/prototype/ats_strip/run_ats.py L7_loam_F1_N9_S0.1_am --soil loam --level 1 --n-units 9 --nltol 1e-6 --cap 21600 --kr "arithmetic mean" --max-dt 43.2 --precon "amesos: klu" --min-its 7 --partitioner "" --kr-smooth 2e-5 --ranks 1 --concurrent 4 --kind read
caffeinate -s -i technologies/infiltration-runoff-model/.venv/bin/python technologies/infiltration-runoff-model/prototype/ats_strip/run_ats.py L8_loam_F1_N9_S0.1_am_control --soil loam --level 1 --n-units 9 --control --nltol 1e-6 --cap 21600 --kr "arithmetic mean" --max-dt 43.2 --precon "amesos: klu" --min-its 7 --partitioner "" --kr-smooth 2e-5 --ranks 1 --concurrent 4 --kind read
```

## Appendix C. Tables made by `record_tables.py` (heading levels lowered by one, otherwise not edited), with one addition at the end

### Outcome

**Loam: Agrees within 2 % of rain.** ATS checked on two meshes (F0, F1) and, on F0 only, at a tighter nonlinear tolerance. ATS result sensitive to mesh or tolerance.
H(ATS) = -830.41 L, H(in-house) = -852.28 L, difference 21.88 L, mark 17.05 L, e = 1.28.
Single-run readings with e > 1: 9 of 14 (fills Q, fills t10, fills t50, fills t90, control Q, control dW, control t10, control t50, control t90).
Q difference, ATS minus in-house: fills run -28.64 L, control run -50.52 L.
Same mesh: H(ATS) - H(in-house F1) = 16.07 L.
Screen: H(L1,L2) - H(L3,L4) = -23.31 L, H(L5,L6) - H(L3,L4) = -0.01 L.
ATS with the in-house face rule: H(L7,L8) = -838.77 L, difference 13.52 L against in-house F2, e = 0.79. H(L7,L8) - H(L1,L2) = -8.36 L.

**Clay: Agrees within the mark.** no ATS mesh or tolerance check for clay. no ATS run with the in-house face rule for clay.
H(ATS) = -621.63 L, H(in-house) = -627.42 L, difference 5.79 L, mark 12.55 L, e = 0.46.
Single-run readings with e > 1: 7 of 14 (fills t10, fills t50, fills t90, control dW, control t10, control t50, control t90).
Q difference, ATS minus in-house: fills run -20.96 L, control run -26.75 L.

What no outcome shows: one storm, one start, one geometry, nine units, 10 %. Agreement of two codes that share the equations, the parameters and the mesh is not agreement with field behaviour.

### Headline H

| comparison | H ATS [L] | H in-house [L] | difference [L] | mark [L] | e | readings with e > 1 |
|---|---|---|---|---|---|---|
| Loam, primary: ATS F1 against in-house F2 | -830.41 | -852.28 | 21.88 | 17.05 | 1.28 | 9 of 14 |
| Clay, primary: ATS F1 against in-house F1 | -621.63 | -627.42 | 5.79 | 12.55 | 0.46 | 7 of 14 |
| Loam, same mesh: ATS F1 against in-house F1 | -830.41 | -846.48 | 16.07 | 17.05 | 0.94 | 9 of 14 |
| Loam, screen: ATS F0 against in-house F2 | -807.10 | -852.28 | 45.19 | 17.05 | 2.65 | 10 of 14 |
| Loam, screen: ATS F0, tolerance 1e-7, against in-house F2 | -807.11 | -852.28 | 45.18 | 17.05 | 2.65 | 10 of 14 |
| Loam, ATS with the in-house face rule against in-house F2 | -838.77 | -852.28 | 13.52 | 17.05 | 0.79 | 12 of 14 |
| Loam, ATS with the in-house face rule against in-house F1 | -838.77 | -846.48 | 7.71 | 17.05 | 0.45 | 12 of 14 |

### ATS screen (loam only)

ATS checked on two meshes (F0, F1) and, on F0 only, at a tighter nonlinear tolerance.

| figure | H(L1,L2) - H(L3,L4) | H(L5,L6) - H(L3,L4) |
|---|---|---|
| H [L] | -23.31 | -0.01 |
| Q, fills run [L] | 21.71 | -0.00 |
| Q, control run [L] | 45.03 | 0.01 |

### ATS with the in-house face rule (loam only)

H(L7,L8) = -838.77 L against -852.28 L in-house: difference 13.52 L, e = 0.79. H(L7,L8) - H(L1,L2) = -8.36 L.

Written prediction (§3, difference 5): with the in-house face rule each loam run gives about 80 L more outflow, and H is about 5 L less negative. Measured Q(arithmetic mean) - Q(upstream): fills 78.85 L, control 87.22 L.

### Single-run readings

Volumes in L per m of width, peak in L/d per m, times in d. e = |ATS - in-house| / mark. "-" in a time column is "not reached".

#### Loam, primary: ATS F1 against in-house F2

| reading | ATS | in-house | difference | e |
|---|---|---|---|---|
| fills Q | 368.83 | 397.48 | -28.64 | 3.60 |
| fills dW | 2331.17 | 2302.52 | 28.64 | 0.62 |
| fills dSurf | 0.00 | 0.00 | 0.00 | 0.00 |
| fills peak | 1557.18 | 1589.55 | -32.37 | 0.41 |
| fills t10 | 0.3326 | 0.3151 | 0.0176 | 3.51 |
| fills t50 | 0.4833 | 0.4659 | 0.0175 | 3.49 |
| fills t90 | 0.5931 | 0.5750 | 0.0181 | 3.62 |
| control Q | 1199.24 | 1249.76 | -50.52 | 2.02 |
| control dW | 1500.76 | 1450.24 | 50.52 | 1.74 |
| control dSurf | 0.00 | 0.00 | 0.00 | 0.00 |
| control peak | 2264.67 | 2266.47 | -1.80 | 0.02 |
| control t10 | 0.1213 | 0.1015 | 0.0198 | 3.96 |
| control t50 | 0.3465 | 0.3244 | 0.0222 | 4.43 |
| control t90 | 0.5676 | 0.5453 | 0.0223 | 4.46 |

#### Clay, primary: ATS F1 against in-house F1

| reading | ATS | in-house | difference | e |
|---|---|---|---|---|
| fills Q | 1222.98 | 1243.94 | -20.96 | 0.84 |
| fills dW | 1477.09 | 1456.06 | 21.03 | 0.72 |
| fills dSurf | 0.00 | 0.00 | 0.00 | 0.00 |
| fills peak | 2948.78 | 2951.60 | -2.82 | 0.02 |
| fills t10 | 0.1949 | 0.1882 | 0.0067 | 1.33 |
| fills t50 | 0.3910 | 0.3843 | 0.0068 | 1.35 |
| fills t90 | 0.5652 | 0.5581 | 0.0071 | 1.42 |
| control Q | 1844.62 | 1871.36 | -26.75 | 0.71 |
| control dW | 855.52 | 828.64 | 26.88 | 1.62 |
| control dSurf | 0.00 | 0.00 | 0.00 | 0.00 |
| control peak | 3180.82 | 3212.55 | -31.73 | 0.20 |
| control t10 | 0.0784 | 0.0728 | 0.0056 | 1.12 |
| control t50 | 0.3147 | 0.3070 | 0.0076 | 1.53 |
| control t90 | 0.5502 | 0.5419 | 0.0083 | 1.66 |

#### Loam, same mesh: ATS F1 against in-house F1

| reading | ATS | in-house | difference | e |
|---|---|---|---|---|
| fills Q | 368.83 | 395.24 | -26.40 | 3.34 |
| fills dW | 2331.17 | 2304.76 | 26.40 | 0.57 |
| fills dSurf | 0.00 | 0.00 | 0.00 | 0.00 |
| fills peak | 1557.18 | 1587.46 | -30.28 | 0.38 |
| fills t10 | 0.3323 | 0.3167 | 0.0156 | 3.12 |
| fills t50 | 0.4825 | 0.4664 | 0.0161 | 3.21 |
| fills t90 | 0.5918 | 0.5751 | 0.0167 | 3.34 |
| control Q | 1199.24 | 1241.72 | -42.48 | 1.71 |
| control dW | 1500.76 | 1458.28 | 42.48 | 1.46 |
| control dSurf | 0.00 | 0.00 | 0.00 | 0.00 |
| control peak | 2264.67 | 2267.58 | -2.91 | 0.03 |
| control t10 | 0.1209 | 0.1051 | 0.0158 | 3.17 |
| control t50 | 0.3447 | 0.3263 | 0.0185 | 3.70 |
| control t90 | 0.5644 | 0.5457 | 0.0187 | 3.74 |

#### Loam, screen: ATS F0 against in-house F2

| reading | ATS | in-house | difference | e |
|---|---|---|---|---|
| fills Q | 347.12 | 397.48 | -50.36 | 6.33 |
| fills dW | 2352.88 | 2302.52 | 50.36 | 1.09 |
| fills dSurf | 0.00 | 0.00 | 0.00 | 0.00 |
| fills peak | 1531.81 | 1589.55 | -57.74 | 0.73 |
| fills t10 | 0.3460 | 0.3151 | 0.0310 | 6.19 |
| fills t50 | 0.4970 | 0.4659 | 0.0312 | 6.24 |
| fills t90 | - | 0.5750 | - | > 1 (not reached in one) |
| control Q | 1154.21 | 1249.76 | -95.55 | 3.82 |
| control dW | 1545.79 | 1450.24 | 95.55 | 3.29 |
| control dSurf | 0.00 | 0.00 | 0.00 | 0.00 |
| control peak | 2263.59 | 2266.47 | -2.88 | 0.03 |
| control t10 | 0.1396 | 0.1015 | 0.0381 | 7.61 |
| control t50 | 0.3663 | 0.3244 | 0.0419 | 8.39 |
| control t90 | 0.5875 | 0.5453 | 0.0422 | 8.44 |

#### Loam, screen: ATS F0, tolerance 1e-7, against in-house F2

| reading | ATS | in-house | difference | e |
|---|---|---|---|---|
| fills Q | 347.12 | 397.48 | -50.36 | 6.34 |
| fills dW | 2352.88 | 2302.52 | 50.36 | 1.09 |
| fills dSurf | 0.00 | 0.00 | 0.00 | 0.00 |
| fills peak | 1531.82 | 1589.55 | -57.73 | 0.73 |
| fills t10 | 0.3460 | 0.3151 | 0.0310 | 6.19 |
| fills t50 | 0.4970 | 0.4659 | 0.0312 | 6.24 |
| fills t90 | - | 0.5750 | - | > 1 (not reached in one) |
| control Q | 1154.22 | 1249.76 | -95.54 | 3.82 |
| control dW | 1545.78 | 1450.24 | 95.54 | 3.29 |
| control dSurf | 0.00 | 0.00 | 0.00 | 0.00 |
| control peak | 2263.59 | 2266.47 | -2.88 | 0.03 |
| control t10 | 0.1396 | 0.1015 | 0.0381 | 7.61 |
| control t50 | 0.3663 | 0.3244 | 0.0419 | 8.39 |
| control t90 | 0.5875 | 0.5453 | 0.0422 | 8.44 |

#### Loam, ATS with the in-house face rule against in-house F2

| reading | ATS | in-house | difference | e |
|---|---|---|---|---|
| fills Q | 447.69 | 397.48 | 50.21 | 6.32 |
| fills dW | 2252.31 | 2302.52 | -50.21 | 1.09 |
| fills dSurf | 0.00 | 0.00 | 0.00 | 0.00 |
| fills peak | 4420.88 | 1589.55 | 2831.33 | 35.62 |
| fills t10 | 0.0102 | 0.3151 | -0.3049 | 60.98 |
| fills t50 | 0.4195 | 0.4659 | -0.0463 | 9.26 |
| fills t90 | 0.5410 | 0.5750 | -0.0341 | 6.81 |
| control Q | 1286.46 | 1249.76 | 36.70 | 1.47 |
| control dW | 1413.54 | 1450.24 | -36.70 | 1.27 |
| control dSurf | 0.00 | 0.00 | 0.00 | 0.00 |
| control peak | 4394.65 | 2266.47 | 2128.18 | 18.78 |
| control t10 | 0.0790 | 0.1015 | -0.0225 | 4.50 |
| control t50 | 0.3082 | 0.3244 | -0.0162 | 3.24 |
| control t90 | 0.5292 | 0.5453 | -0.0161 | 3.23 |

#### Loam, ATS with the in-house face rule against in-house F1

| reading | ATS | in-house | difference | e |
|---|---|---|---|---|
| fills Q | 447.69 | 395.24 | 52.45 | 6.64 |
| fills dW | 2252.31 | 2304.76 | -52.45 | 1.14 |
| fills dSurf | 0.00 | 0.00 | 0.00 | 0.00 |
| fills peak | 4420.88 | 1587.46 | 2833.41 | 35.70 |
| fills t10 | 0.0101 | 0.3167 | -0.3066 | 61.31 |
| fills t50 | 0.4185 | 0.4664 | -0.0479 | 9.58 |
| fills t90 | 0.5396 | 0.5751 | -0.0356 | 7.11 |
| control Q | 1286.46 | 1241.72 | 44.74 | 1.80 |
| control dW | 1413.54 | 1458.28 | -44.74 | 1.53 |
| control dSurf | 0.00 | 0.00 | 0.00 | 0.00 |
| control peak | 4394.65 | 2267.58 | 2127.07 | 18.76 |
| control t10 | 0.0785 | 0.1051 | -0.0266 | 5.32 |
| control t50 | 0.3064 | 0.3263 | -0.0198 | 3.97 |
| control t90 | 0.5260 | 0.5457 | -0.0197 | 3.95 |

### Runs, gates and settings

| run | gates | exit | capped | wall [s] | steps | failure lines | books [L] | start water, relative | exchange - storage [L] | settings as launched | head c671c95, clean | on mains | manifest unchanged |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| L1_loam_F1_N9_S0.1 | all gates pass | 0 | no | 10543 | 8836 | 84 | 0.00024 | 2.1e-06 | 0.00024 | yes | yes | yes | yes |
| L2_loam_F1_N9_S0.1_control | all gates pass | 0 | no | 11761 | 8351 | 499 | -0.0022 | 2.1e-06 | -0.0022 | yes | yes | yes | yes |
| L3_loam_F0_N9_S0.1 | all gates pass | 0 | no | 1082 | 5547 | 26 | 1.9e-05 | 2.1e-06 | 1.9e-05 | yes | yes | yes | yes |
| L4_loam_F0_N9_S0.1_control | all gates pass | 0 | no | 983 | 4858 | 228 | 3.5e-05 | 2.1e-06 | 3.5e-05 | yes | yes | yes | yes |
| L5_loam_F0_N9_S0.1_tol7 | all gates pass | 0 | no | 1439 | 7419 | 6 | -3.2e-06 | 2.1e-06 | -3.2e-06 | yes | yes | yes | yes |
| L6_loam_F0_N9_S0.1_tol7_control | all gates pass | 0 | no | 864 | 4261 | 77 | 2.4e-05 | 2.1e-06 | 2.4e-05 | yes | yes | yes | yes |
| L7_loam_F1_N9_S0.1_am | all gates pass | 0 | no | 12391 | 11428 | 369 | 0.00051 | 2.1e-06 | 0.00051 | yes | yes | yes | yes |
| L8_loam_F1_N9_S0.1_am_control | all gates pass | 0 | no | 12278 | 9459 | 661 | 0.00068 | 2.1e-06 | 0.00068 | yes | yes | yes | yes |
| C1_clay_F1_N9_S0.1 | all gates pass | 0 | no | 63782 | 51704 | 104 | -0.074 | 2.3e-06 | -0.074 | yes | yes | yes | yes |
| C2_clay_F1_N9_S0.1_control | all gates pass | 0 | no | 34130 | 25894 | 635 | -0.14 | 2.4e-06 | -0.14 | yes | yes | yes | yes |

### Per unit (descriptive)

ATS / in-house. Volumes in L per m of width, psi_b in m, t95 in d. A fill balance over 0.5 L in absolute value is flagged.

#### Loam, primary: ATS F1 against in-house F2

| unit | C@end | Xin@end | Xout@end | Sf_max | t95 | psi_b_max | fill balance [L] |
|---|---|---|---|---|---|---|---|
| 0 | 113.74 / 118.61 | 38.77 / 35.69 | 146.81 / 148.78 | 33.59 / 33.59 | 0.3258 / 0.3121 | 0.2955 / 0.2984 | -6.9e-05 |
| 1 | 151.93 / 156.17 | 25.28 / 23.62 | 171.49 / 174.24 | 33.59 / 33.59 | 0.2361 / 0.2164 | 0.2992 / 0.2991 | -7e-05 |
| 2 | 152.69 / 156.68 | 24.62 / 23.07 | 171.59 / 174.21 | 33.59 / 33.59 | 0.2341 / 0.2149 | 0.2998 / 0.2998 | -7e-05 |
| 3 | 152.88 / 156.85 | 24.41 / 22.87 | 171.57 / 174.17 | 33.59 / 33.59 | 0.2328 / 0.2138 | 0.3004 / 0.3003 | -7e-05 |
| 4 | 152.96 / 156.89 | 24.24 / 22.70 | 171.47 / 174.05 | 33.59 / 33.59 | 0.2314 / 0.2127 | 0.3009 / 0.3008 | -7e-05 |
| 5 | 152.99 / 156.91 | 24.07 / 22.53 | 171.33 / 173.90 | 33.59 / 33.59 | 0.2299 / 0.2115 | 0.3014 / 0.3013 | -7.1e-05 |
| 6 | 152.98 / 156.89 | 23.90 / 22.36 | 171.16 / 173.71 | 33.59 / 33.59 | 0.2284 / 0.2102 | 0.3018 / 0.3018 | -7.1e-05 |
| 7 | 152.93 / 156.81 | 23.71 / 22.18 | 170.93 / 173.46 | 33.59 / 33.59 | 0.2267 / 0.2088 | 0.3023 / 0.3022 | -7.1e-05 |
| 8 | 150.98 / 154.74 | 23.50 / 21.98 | 168.74 / 171.15 | 33.59 / 33.59 | 0.2247 / 0.2073 | 0.3028 / 0.3027 | -7.3e-05 |

#### Loam, same mesh: ATS F1 against in-house F1

| unit | C@end | Xin@end | Xout@end | Sf_max | t95 | psi_b_max | fill balance [L] |
|---|---|---|---|---|---|---|---|
| 0 | 113.74 / 120.67 | 38.77 / 32.59 | 146.81 / 147.71 | 33.59 / 33.59 | 0.3258 / 0.3142 | 0.2955 / 0.2985 | -6.9e-05 |
| 1 | 151.93 / 157.35 | 25.28 / 21.36 | 171.49 / 173.13 | 33.59 / 33.59 | 0.2361 / 0.2203 | 0.2992 / 0.2993 | -7e-05 |
| 2 | 152.69 / 157.84 | 24.62 / 20.86 | 171.59 / 173.12 | 33.59 / 33.59 | 0.2341 / 0.2187 | 0.2998 / 0.2999 | -7e-05 |
| 3 | 152.88 / 157.99 | 24.41 / 20.68 | 171.57 / 173.09 | 33.59 / 33.59 | 0.2328 / 0.2176 | 0.3004 / 0.3005 | -7e-05 |
| 4 | 152.96 / 158.03 | 24.24 / 20.53 | 171.47 / 172.98 | 33.59 / 33.59 | 0.2314 / 0.2164 | 0.3009 / 0.3009 | -7e-05 |
| 5 | 152.99 / 158.02 | 24.07 / 20.39 | 171.33 / 172.83 | 33.59 / 33.59 | 0.2299 / 0.2151 | 0.3014 / 0.3014 | -7.1e-05 |
| 6 | 152.98 / 157.99 | 23.90 / 20.24 | 171.16 / 172.66 | 33.59 / 33.59 | 0.2284 / 0.2137 | 0.3018 / 0.3019 | -7.1e-05 |
| 7 | 152.93 / 157.90 | 23.71 / 20.08 | 170.93 / 172.42 | 33.59 / 33.59 | 0.2267 / 0.2122 | 0.3023 / 0.3024 | -7.1e-05 |
| 8 | 150.98 / 155.85 | 23.50 / 19.90 | 168.74 / 170.15 | 33.59 / 33.59 | 0.2247 / 0.2105 | 0.3028 / 0.3029 | -7.3e-05 |

#### Clay, primary: ATS F1 against in-house F1

| unit | C@end | Xin@end | Xout@end | Sf_max | t95 | psi_b_max | fill balance [L] |
|---|---|---|---|---|---|---|---|
| 0 | 110.12 / 110.69 | 9.25 / 8.15 | 110.35 / 109.77 | 33.59 / 33.59 | 0.1657 / 0.1594 | 0.2992 / 0.2992 | 0.0005 |
| 1 | 119.39 / 119.51 | 6.82 / 6.21 | 117.15 / 116.62 | 33.59 / 33.59 | 0.1115 / 0.1042 | 0.3004 / 0.3004 | 0.00052 |
| 2 | 118.89 / 119.05 | 6.67 / 6.05 | 116.50 / 116.00 | 33.59 / 33.59 | 0.1106 / 0.1035 | 0.3013 / 0.3013 | 0.00055 |
| 3 | 118.67 / 118.86 | 6.51 / 5.89 | 116.13 / 115.65 | 33.59 / 33.59 | 0.1098 / 0.1029 | 0.3021 / 0.3021 | 0.00057 |
| 4 | 118.42 / 118.64 | 6.36 / 5.73 | 115.72 / 115.27 | 33.59 / 33.59 | 0.1090 / 0.1022 | 0.3030 / 0.3030 | 0.0006 |
| 5 | 118.06 / 118.32 | 6.22 / 5.58 | 115.22 / 114.81 | 33.59 / 33.59 | 0.1081 / 0.1016 | 0.3036 / 0.3036 | 0.00063 |
| 6 | 117.62 / 117.90 | 6.08 / 5.46 | 114.30 / 114.14 | 33.59 / 33.59 | 0.1072 / 0.1008 | 0.3042 / 0.3042 | 0.00067 |
| 7 | 117.00 / 117.32 | 5.87 / 5.27 | 110.53 / 111.62 | 33.59 / 33.59 | 0.1062 / 0.1001 | 0.3049 / 0.3049 | 0.0007 |
| 8 | 114.19 / 114.57 | 5.66 / 5.05 | 102.54 / 104.09 | 33.59 / 33.59 | 0.1052 / 0.0993 | 0.3055 / 0.3055 | 0.00078 |

### Addition, made after the reading: per unit for L3, L5 and L7

The generator left these tables out. `post_units.py` printed them from the reading files with the generator's own functions. Heading levels are lowered by one.

ATS / in-house. Volumes in L per m of width, psi_b in m, t95 in d. A fill balance over 0.5 L in absolute value is flagged.

#### Loam, screen: ATS F0 against in-house F2

| unit | C@end | Xin@end | Xout@end | Sf_max | t95 | psi_b_max | fill balance [L] |
|---|---|---|---|---|---|---|---|
| 0 | 114.23 / 118.61 | 36.10 / 35.69 | 144.40 / 148.78 | 33.58 / 33.59 | 0.3344 / 0.3121 | 0.2930 / 0.2984 | -0.0001 |
| 1 | 150.86 / 156.17 | 23.47 / 23.62 | 168.38 / 174.24 | 33.59 / 33.59 | 0.2490 / 0.2164 | 0.2996 / 0.2991 | -0.00011 |
| 2 | 151.83 / 156.68 | 22.80 / 23.07 | 168.67 / 174.21 | 33.59 / 33.59 | 0.2464 / 0.2149 | 0.3001 / 0.2998 | -0.00011 |
| 3 | 152.01 / 156.85 | 22.61 / 22.87 | 168.67 / 174.17 | 33.59 / 33.59 | 0.2449 / 0.2138 | 0.3006 / 0.3003 | -0.00011 |
| 4 | 152.07 / 156.89 | 22.46 / 22.70 | 168.58 / 174.05 | 33.59 / 33.59 | 0.2433 / 0.2127 | 0.3011 / 0.3008 | -0.00011 |
| 5 | 152.09 / 156.91 | 22.31 / 22.53 | 168.46 / 173.90 | 33.59 / 33.59 | 0.2416 / 0.2115 | 0.3016 / 0.3013 | -0.00011 |
| 6 | 152.08 / 156.89 | 22.16 / 22.36 | 168.30 / 173.71 | 33.59 / 33.59 | 0.2398 / 0.2102 | 0.3021 / 0.3018 | -0.00011 |
| 7 | 152.04 / 156.81 | 22.00 / 22.18 | 168.10 / 173.46 | 33.59 / 33.59 | 0.2379 / 0.2088 | 0.3026 / 0.3022 | -0.00011 |
| 8 | 150.17 / 154.74 | 21.81 / 21.98 | 166.01 / 171.15 | 33.59 / 33.59 | 0.2357 / 0.2073 | 0.3032 / 0.3027 | -0.00011 |

#### Loam, screen: ATS F0, tolerance 1e-7, against in-house F2

| unit | C@end | Xin@end | Xout@end | Sf_max | t95 | psi_b_max | fill balance [L] |
|---|---|---|---|---|---|---|---|
| 0 | 114.23 / 118.61 | 36.10 / 35.69 | 144.40 / 148.78 | 33.58 / 33.59 | 0.3344 / 0.3121 | 0.2930 / 0.2984 | -2.9e-06 |
| 1 | 150.86 / 156.17 | 23.47 / 23.62 | 168.37 / 174.24 | 33.59 / 33.59 | 0.2490 / 0.2164 | 0.2996 / 0.2991 | -2.9e-06 |
| 2 | 151.83 / 156.68 | 22.80 / 23.07 | 168.67 / 174.21 | 33.59 / 33.59 | 0.2464 / 0.2149 | 0.3001 / 0.2998 | -2.9e-06 |
| 3 | 152.01 / 156.85 | 22.61 / 22.87 | 168.67 / 174.17 | 33.59 / 33.59 | 0.2448 / 0.2138 | 0.3006 / 0.3003 | -2.9e-06 |
| 4 | 152.06 / 156.89 | 22.46 / 22.70 | 168.58 / 174.05 | 33.59 / 33.59 | 0.2433 / 0.2127 | 0.3011 / 0.3008 | -2.9e-06 |
| 5 | 152.09 / 156.91 | 22.31 / 22.53 | 168.45 / 173.90 | 33.59 / 33.59 | 0.2416 / 0.2115 | 0.3016 / 0.3013 | -2.9e-06 |
| 6 | 152.08 / 156.89 | 22.16 / 22.36 | 168.30 / 173.71 | 33.59 / 33.59 | 0.2398 / 0.2102 | 0.3021 / 0.3018 | -3e-06 |
| 7 | 152.03 / 156.81 | 22.00 / 22.18 | 168.10 / 173.46 | 33.59 / 33.59 | 0.2379 / 0.2088 | 0.3026 / 0.3022 | -3e-06 |
| 8 | 150.17 / 154.74 | 21.81 / 21.98 | 166.01 / 171.15 | 33.59 / 33.59 | 0.2356 / 0.2073 | 0.3032 / 0.3027 | -3e-06 |

#### Loam, ATS with the in-house face rule against in-house F2

| unit | C@end | Xin@end | Xout@end | Sf_max | t95 | psi_b_max | fill balance [L] |
|---|---|---|---|---|---|---|---|
| 0 | 114.89 / 118.61 | 29.56 / 35.69 | 138.95 / 148.78 | 33.58 / 33.59 | 0.3469 / 0.3121 | 0.2939 / 0.2984 | -1.1e-05 |
| 1 | 152.15 / 156.17 | 19.34 / 23.62 | 165.95 / 174.24 | 33.59 / 33.59 | 0.2488 / 0.2164 | 0.2992 / 0.2991 | -1.2e-05 |
| 2 | 153.91 / 156.68 | 18.92 / 23.07 | 167.30 / 174.21 | 33.59 / 33.59 | 0.2429 / 0.2149 | 0.2998 / 0.2998 | -1.2e-05 |
| 3 | 155.40 / 156.85 | 18.74 / 22.87 | 168.60 / 174.17 | 33.59 / 33.59 | 0.2376 / 0.2138 | 0.3004 / 0.3003 | -1.2e-05 |
| 4 | 156.75 / 156.89 | 18.56 / 22.70 | 169.78 / 174.05 | 33.59 / 33.59 | 0.2324 / 0.2127 | 0.3009 / 0.3008 | -1.2e-05 |
| 5 | 158.00 / 156.91 | 18.38 / 22.53 | 170.84 / 173.90 | 33.59 / 33.59 | 0.2274 / 0.2115 | 0.3014 / 0.3013 | -1.2e-05 |
| 6 | 159.16 / 156.89 | 18.20 / 22.36 | 171.83 / 173.71 | 33.59 / 33.59 | 0.2224 / 0.2102 | 0.3018 / 0.3018 | -1.3e-05 |
| 7 | 160.21 / 156.81 | 18.01 / 22.18 | 172.69 / 173.46 | 33.59 / 33.59 | 0.2175 / 0.2088 | 0.3023 / 0.3022 | -1.3e-05 |
| 8 | 159.29 / 154.74 | 17.80 / 21.98 | 171.52 / 171.15 | 33.59 / 33.59 | 0.2125 / 0.2073 | 0.3028 / 0.3027 | -1.6e-05 |
