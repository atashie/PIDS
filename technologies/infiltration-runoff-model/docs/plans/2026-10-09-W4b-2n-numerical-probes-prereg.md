# W4b-2n pre-registration — the numerical probes: a dimensional closure meter, the interface loop at the dry-loam first wetting, and the host tolerance on the 3 m box

**Date:** 2026-10-09, registered before any build or run.

**Parent:** the W4b-2 and W5-i records (`validation/sanity/W4b-2_transfer_V8_N_V4__2026-10-05.md` §9,
`validation/sanity/W5-i_dense_vs_sparse__2026-10-05.md` §4) and their Codex review
(`validation/sanity/W4b-2_W5-i_critical_review__2026-10-06.md`, untracked). This package is the review's practical step 2:
"Make short numerical probes interpretable: dimensional closure meters, incremental interface diagnostics/checkpoints, and
one measured tolerance sensitivity on the failing host geometry. Stop early on repeated unresolved interface failure."

**Approved by Arik 2026-10-09:** "proceed", on the reply that named this package next ("the closure meter, the
per-iteration archives and checkpoints, and the tolerance pair").

**Status:** FINAL when committed. Deviations go in §7 before the affected gate or reading is evaluated.

**Label.** W4b-2n ("the numerical probes"). It changes no physics, no registered algorithm (the scoped baseline, M5,
`FEEDBACK_1D`), and no gate, reading or verdict of W4b-2 or W5-i. **W4b-2 does not pass and W5-i is not readable; both
stand.** Nothing here re-reads a W4b-2 or W5-i criterion.

**Archive:** `~/parflow-runs/w4b2n/` (fresh). W4b-2's and W5-i's archives are read only. Units: m³ unless stated;
1 L = 1e-3 m³; 1 mL = 1e-6 m³.

## 0. What this package is

Three bounded probes, each answering one of the review's numerical questions. Each probe is archived so that its reading
can be checked from the files.

1. **A: the closure meter, from the archives.** A dimensional sub-model closure (M28): physical volume, the far and source
   terms included, an absolute-plus-relative criterion. It is applied at segment resolution to every completed W4b-2
   coupled run. Question: were the relative clause's failures a normalization problem or real closure error?
2. **D and R: the interface loop at the dry-loam first wetting.** The dry-loam V4 runs W4b-2 stopped are re-run from
   t = 0, with incremental per-iterate archives, checkpoints and a stop rule (M29), up to their first repeated failure.
   The first chunk at the loop's limit is then replayed from its checkpoint at the registered host tolerance and at
   ×0.1. Question: what limits the loop there, and does a tighter host tolerance convert the flag?
3. **T: the tolerance pair on the 3 m box.** The loam-wet free-outlet V4 run and its featureless control, at the
   registered host tolerance (bit-identical to W4b-2's) and at ×0.1, plus the RC run at ×0.1. Question: do the host
   books close against a criterion set from the smallest decision-relevant V4 quantity, and do the observables (R, the
   free-outlet deficit, the RC − FO increment) move?

What this package does not do: no W5 run (the sparse surface and the common accounting boundary are step 3); no fringe or
storage-law change (step 4); no V4 or V8 re-registration; no change to `FEEDBACK_1D`. Nothing here selects a setting for
a registered algorithm; it supplies measured evidence for the next registration, which is Arik's call.

### 0.1 Facts from the code and the archives, read at registration (NOT predictions)

**F1. The relative closure meter.**
- `RadialRichards.ledger_closure` is |dS − (I_wall − I_far)| / max(|dS|, |I_wall|, 1e-30), on the model's cumulative
  per-unit-wall-area values. `PlanarStack.ledger_closure` adds I_src, per column.
- The coupler records each segment's maximum over its parts per chunk (`seg_closure`). W4b-2's G-run took the maximum
  over chunks against 1e-8.
- The denominator omits |I_far| and has no physical floor. It is degenerate whenever the cumulative storage change and
  wall exchange are both near zero.

**F2. Where the relative clause failed** (`~/parflow-runs/w4b2/V4_<run>/coupled.npz`, `seg_closure`):
- **Free-outlet runs.** It failed in the first chunks only, on all 19 channel segments: rows 1–11 at L1 (t ≤ 0.0382 d)
  and rows 1–21 at L2 (t ≤ 0.0365 d).
  - After those rows the maximum is 8.5e-10 (loam wet L1), 1.2e-9 (loam wet L2) and 6.4e-9 (clay dry L1).
  - At the run's end it is 5.2e-12, 1.6e-12 and 1.0e-11.
- **RC loam wet L1.** The channel segments behave the same. The drywell (segment 20) fails at rows 1–100
  (t ≤ 0.338 d), up to 3.4e17.
- **RC clay wet L1.** Only the drywell fails, at rows 1–35.

**F3. The archived series already carry the segment-level physical closure.**
- Per chunk k and segment s: e_k,s = `seg_dS_sub` − (`seg_wet` + `seg_dry` − `seg_far`) × dt_k. Each term is the booked
  march's, at the physical weight the coupler books it with.
- Read at registration on five V4 runs:

| run | Σ\|e\| | Σ e | max \|e\| | chunk-level gross Σ(\|E_w\| + \|E_d\| + \|F\|) dt |
|---|---|---|---|---|
| FO loam wet L1 | 4.59e-13 | −2.12e-13 | 1.49e-14 | 0.958 |
| FO loam wet L2 | 4.30e-13 | +1.30e-13 | 1.15e-14 | 0.958 |
| FO clay dry L1 | 6.96e-13 | +6.57e-13 | 1.39e-14 | 0.821 |
| RC loam wet L1 (drywell included) | 6.13e-13 | +6.66e-14 | 1.46e-14 | 2.774 |
| RC clay wet L1 (drywell included) | 8.09e-13 | +4.35e-13 | 2.37e-14 | 2.511 |

- At segment resolution, the booked sub-model closure is at round-off during active exchange, the drywell included.
  These five values are facts, not predictions. Stage A archives them with the remaining runs; no per-slice value
  exists in any archive.
- **W5-i's archive cannot be metered this way.** `~/parflow-runs/w5i/dense_S2_L1/coupled.npz` saves no `seg_dS_sub`,
  `seg_wet`, `seg_dry` or `seg_far`; its driver writes a shorter series set.

**F4. The host tolerance.**
- `HostConfig.tol` is 1e-6 on every rung of the retry ladder except rung 2 (1e-5).
- `ParFlowHost(tol_factor=)` (W4b-1d-tol M19) scales every rung. `run_control` (the featureless control) has no factor.
- Earlier measurements:
  - G0: tol 1e-7 cut its 3 m box's books 21× (to 0.022 %).
  - N′ (W4b-2 deviation 3, resolved references): books 16× smaller, arrest moved 0.008 L, wall 69 → 104–106 s.
  - W4b-1d-tol (clay pad, first wetting): at ×0.1, row 17's native steps rose 3.6× and its Newton iterations 5×. Row
    254's flag converted at ×0.1. Row 21's did not, by tightening alone. The tightened solves were path-dependent at
    0.1–40 mm.

**F5. T's baselines.**
- `W4b2_V4_rc_fo_loam_wet_L1.json`:
  - R 2.275298 against the reference 2.4740: deficit 198.70 L;
  - coupled books −21.13 L (−5.869e-3 of 3.6 m³); featureless control −23.87 L (−6.630e-3);
  - 191 chunks, 0 flags, 4 halvings; walls 1020 s (coupled) and 48 s (featureless).
- `W4b2_V4_rc_loam_wet_L1.json`:
  - R 3.336546 against 3.3921;
  - books −13.74 L; featureless −27.64 L;
  - 197 chunks, 0 flags; walls 2579 s and 46 s.
- The RC − FO increment: 1.06125 against the reference's 0.91810, i.e. +15.59 % (`W4b2_review.json`).

**F6. The box.**
- 3 × 4 × 3 m; 12 × 20 × 48 cells of 0.25 × 0.2 × 0.0625 m; plan area 12 m².
- The storm: 0.5 m/d × 0.6 d = 3.6 m³; t_end 0.9 d.
- The construction is `w4b2._v4_one`'s: L1 means `refine` 1; `mapping` "layers"; `profile` "discrete";
  `capacity_law` "axial"; `min_chunk_frac` 0.5; `contact` "lumped"; `elevation` on the free-outlet run only; M5's drywell
  on RC.

**F7. V4's decision quantities** (prereg `2026-10-05-W4b-2-…` §3; `w4b2.V4_REF_R`):
- The loam criterion: |R_dry / R_wet − 1| < 0.05, which is 169.6 L at the reference's R_wet.
- **The smallest reference difference V4 reads is loam dry − wet RC recharge: 3.4282 − 3.3921 = 36.1 L (+1.1 %).**
- Clay dry − wet: 516.1 L. RC − FO increments: 777.6–918.1 L.

**F8. The interface loop** (`FEEDBACK_1D`):
- Settings: `max_iter` 8, `tol_p` 2e-4 m, Aitken from ω0 0.5, `on_limit` "halve", `max_halvings` 2, `host` True. That
  allows at most 24 host evaluations per chunk.
- The residual vector holds each segment's fill head and each segment's far band-layer pressures (names `fill:<sid>`
  and `far:<sid>:<j>`), each over `tol_p`.
- A chunk converges when the maximum is ≤ 1. Otherwise, after two halvings, the last iterate is accepted flagged.
- The iterate archive (M17, schema 3) and the chunk-start checkpoint (M18) exist.
  - The archive is written once, at the run's end. Checkpoints are written at each chunk start.
  - W4b-2 and W5-i ran with both off.
  - **A checkpoint does not carry a drywell's last accepted slice exchange (`dw["E"]`)**, which places the slices'
    exchange in the host.

**F9. The dry-loam failure** (W4b-2's decks; `w5i.chunk_ladder`):

| run (L1) | evaluations, chunks 0–… | first chunk at 24 | its start t [d] | wall to reach it | wall per 24-evaluation chunk |
|---|---|---|---|---|---|
| FO loam dry | 3 × 15, 4, 4, 11 | 18 | 0.060760 | 4.0 min | 1.7–2.1 min |
| RC loam dry | 3 × 15, 4, 20, 12, 11 | 19 | 0.059892 | 8.6 min | 2.0–2.6 min |

- From then on, every completed chunk ran 24 evaluations: 8 at each of 0.003472, 0.001736 and 0.000868 d.
- Each chunk was accepted on its 24th evaluation (the next chunk's IC). Whether that iterate converged is not in the
  decks.
- Every evaluation's deck, KINSOL log and pressure field are archived.

## 1. Stages and order

**B → A → T1 → D → R → T2 → summary**, each under `caffeinate -s -i` on AC power, each in a fresh directory (an
existing one is moved aside, never overwritten). A JSON, once written, is not rewritten.

| stage | what | cost (predicted) |
|---|---|---|
| B | build M28, M29 (tests first) | — |
| A | M28 at segment resolution on every completed W4b-2 coupled run (archives only) | < 1 min |
| T1 | FO loam wet L1 + featureless, host factor 1 (identity with W4b-2) | ≈ 18 min |
| D | FO and RC loam dry L1, coupled only, factor 1, from t = 0, to the stop rule | ≈ 10 + 17 min |
| R | FO's first limit chunk window replayed at factor 1 (identity) and 0.1 | ≈ 6 + ≤ 30 min |
| T2 | FO loam wet L1 + featureless at 0.1; RC loam wet L1 + featureless at 0.1 | ≈ 30 + 75 min |

T1 runs before D. If T1 fails, the new code perturbs the march: stop, log a deviation, fix, and re-run T1 before anything
else.

## 2. Constructions

### 2.1 M28 — the dimensional sub-model closure meter

Per sub-model **part** p and chunk k, from the booked march (the state at the chunk's end minus the state at its
start):
- **Parts:** a lumped segment's wet model; its dry model; a drywell slice; a K1 column.
- **ΔS_p,k:** the part's storage change [m³] at its booked physical weight. That is the coupler's `dS_sub`
  construction: storage per unit axial length × L × share for a lumped part; `storage_cols` × t × f_wall for a drywell
  slice; × the column area for K1.
- **Q_p,k:** the wall exchange into the soil [m³].
- **F_p,k:** the far-face outflow [m³].
- **Src_p,k:** the volumetric source [m³] (K2 only; 0 in every run here).
- **The numerator:** e_p,k = ΔS − (Q − F + Src).
- **The scale:** g_p,k = |Q| + |F| + |Src|, the chunk-level gross turnover, a lower bound on the step-level gross.

Per run: E = Σ_k Σ_p |e|, E_net = Σ e, G = Σ g.

**The criterion C_sub:** E ≤ ε_abs + ε_rel × G, with **ε_abs = 1e-6 m³ (1 mL) per run** and **ε_rel = 1e-8**.
- **ε_abs** is about 1e-3 of the smallest decision-relevant volume in these packages: W5-i's 2.420 L per 1 m strip, and
  V4's 36.1 L on the 12 m² box (F7). Rounded down, it is 1 mL. On the box that is 8.3e-5 mm, a physical area stated.
- **ε_rel** is 100× the sub-models' own Newton bound (`rtol` 1e-10 of each step's turnover).
- Also archived: per part per chunk, e and g; per segment, their sums; per part, max |e| and max |e| / g where g > 0.
- The old relative meter is kept and reported beside the new one.
- C_sub is the sub-model clause this package's gates use. It is proposed, not imposed, for later registrations.

**Segment resolution** (stage A, from any archive): the parts of a segment summed, which is F3's formula. Per-slice
resolution needs M29's part series (§2.2 (d)).

### 2.2 M29 — incremental diagnostics and the stop rule

Every item is off by default, so the registered paths are unchanged (tests and T1 / D1 / R0 check this).
- **(a) Incremental iterate archive.** `iterates.jsonl`: one M17 record per line, appended and fsynced at every chunk
  start (the previous chunk's records, by then final) and at the run's end. `iterates.json` is still written at the end
  with the same records.
- **(b) The stop rule.** The run ends normally at the end of a chunk, writing its ledger, series, `coupled.npz` and
  JSON for [0, t_stop], when either:
  - (i) **S = 3 consecutive chunks have ended flagged**; or
  - (ii) the run's wall time exceeds its cap (§5).

  The output records `stopped` = {reason, t, chunk, flagged}. A coupler option, `stop_when(k, info)`, is checked after
  each chunk; `None` leaves the loop unchanged.
- **(c) The drywell checkpoint.** `checkpoint()` carries each drywell's `dw["E"]`, and `run(start=)` restores it. An RC
  checkpoint is then complete.
- **(d) Per-part series for M28.** `part_dS`, `part_Q`, `part_F`, `part_src` [chunks × parts], with `part_names`, in
  `coupled.npz`. Per segment they must sum to the existing `seg_dS_sub`, `seg_wet` + `seg_dry` and `seg_far` (a test,
  and a live check on every run here).
- **(e) The featureless control's tolerance.** `run_control(host_tol_factor=)`, so the featureless control runs at the
  coupled run's factor.

### 2.3 B — the build, tests first (`network/tests/test_w4b2n.py`)

- **M28:**
  - the meter on synthetic series: e, g, totals and the criterion;
  - a degenerate inactive slice (zero flux, zero storage change) gives e = g = 0 and passes, where the old meter returns
    up to 1/1e-30;
  - a known injected imbalance is recovered in m³;
  - the meter on `RadialRichards` and on a cylindrical `PlanarStack` march with a Dirichlet far face equals the models'
    own ledger at their physical weight.
- **M29 (a):** the jsonl records equal `iterates.json`'s, in order.
- **M29 (b):** a toy run stops after 3 consecutive flagged chunks with its ledger closed. With the option `None`, the
  series is bit-identical to a run without it.
- **M29 (c):** checkpoint → restore of a drywell coupler reproduces `dw["E"]`.
- **M29 (d):** per segment, the part series sum to the segment series (≤ 1e-15 m³), on the toy coupler's lumped,
  drywell and K1 constructions.
- **M29 (e):** the control's deck writes ResidualTol = factor × 1e-6.
- **The driver** (`parflow/cases/w4b2n.py`): its run constructions equal `w4b2._v4_one`'s keyword set exactly, apart from
  the diagnostics added.

## 3. Gates and readings

### 3.1 A — the archived closure (`W4b2n_A.json`)

The runs: every completed W4b-2 coupled run, 18 in all (V8 ×4, N ×3, V4 ×8, V4long ×3). W5-i's dense S2 L1 is not
included: its archive lacks the series (F3).
- **A-1.** Per run: E, E_net, G, max |e| and C_sub at segment resolution, plus the old meter's maximum and its failing
  rows (first, last, t range, segments).
- **A-2 (reading, per run):**
  - **"normalization"**: the old clause fails and C_sub passes;
  - **"real closure error"**: C_sub fails;
  - **"both pass"**: neither fails.

A is diagnostic. It re-reads no W4b-2 or W5-i gate, and it supplies no per-slice value.

### 3.2 T1 — identity at the registered tolerance (`W4b2n_T_fo_f1.json`)

T_fo1 is the FO loam wet L1 run, with its featureless control, at factor 1, with M28 / M29 on (checkpoints off).

**Gate T1 passes** when:
- the coupled series in `coupled.npz` are bit-equal to `~/parflow-runs/w4b2/V4_rc_fo_loam_wet_L1/coupled.npz`: `times`,
  `V_seg`, the exchange series, `outlet_vol`, `return_seg`, `pond_sump`, `fb_resid`, `fb_flag`;
- the coupler ledger is bit-equal;
- R is bit-equal;
- the featureless control's `control.npz` series and books are bit-equal.

Also: M28 per part at factor 1, and the per-part / segment consistency (§2.2 (d)).

### 3.3 D — the dry-loam first wetting (`W4b2n_D_<run>.json`)

- **The runs:** D_fo (rc_fo loam dry L1) and D_rc (rc loam dry L1). W4b-2's construction exactly, coupled only (no
  featureless control), factor 1, from t = 0, to t_end 0.9 d or the stop rule.
- **The diagnostics:** the incremental iterate archive, checkpoints at every chunk start, and M28's part series.

**Gate D1 (identity with W4b-2's failure).** For every chunk D ran, each native evaluation must match W4b-2's evaluation
of the same chunk, attempt and iterate:
- its deck's `TimingInfo.StopTime` and `ICPressure.FileName`;
- its `press.00001.pfb`, byte-identical.

If D1 passes, D's archive describes W4b-2's failure. If it fails, D is read as its own run only, and a deviation is
logged before D2 is read.

**Readings D2** at each run's **first limit chunk k\*** (the first chunk whose loop reaches `max_iter` at all three
attempts), and at every later flagged chunk up to the stop:
- **D2a:** the chunk's status on its last evaluation, converged or flagged. This is the acceptance status the review
  found missing.
- **D2b:** the limiting component per iterate (the record's `limiting`), in one of three classes:
  - fill head (`fill:<sid>`);
  - far band (`far:<sid>:<j>`);
  - drywell slice.

  The retained attempt's class is the majority over its last four iterates; ties go to far band.
- **D2c:** contraction per attempt, ρ_a = (r₈ / r₄)^(1/4) on the scaled maxima. The retained attempt is classed:
  - **"slow contraction"**: ρ ≤ 0.9;
  - **"stagnation"**: 0.9 < ρ ≤ 1.1;
  - **"growth"**: ρ > 1.1.

  It is flagged **"oscillating"** when the limiting component's raw residual changes sign on ≥ 5 of the last 7 iterate
  pairs.
- **D2d:** the residual floor: the minimum scaled residual per attempt, and its raw value in mm.
- **D2e:** the host's native record per evaluation (steps, Newton total and maximum, step-tolerance stops, failures,
  rung) at k\*, against the last three converged chunks before it.
- **D2f:** at k\*:
  - the availability correction (`correction_applied`);
  - the wet fractions;
  - the wall kinds;
  - `network_full`;
  - the exchange proposals against the accepted exchange.
- **D3:** M28 per part on D_rc's drywell slices, inactive or active, beside the old meter.

**The registered reading D** is D_fo's k\* cell in a table of class (D2b) × contraction (D2c), with the oscillation flag.
D_rc's cell is reported alongside. §4 maps each cell to the candidate it points to.

### 3.4 R — the tolerance at the first limit chunk (`W4b2n_R_f<factor>.json`)

- **The replay:** from D_fo's checkpoint at the start of k\* (`c<k*+1>.npz`), the window from t(k\*) to D_fo's stop
  (its flagged chunks, at most 3) is replayed.
  - It uses the registered loop: `FEEDBACK_1D` exactly, halving allowed, the adaptive chunk rule.
  - The host is restored through `restore_from` with D_fo's directory as `src_dir`.
  - Iterates are archived.
- **The factors:** R0 at host factor 1; R1 at factor 0.1.
- **Infeasible:** a host stalled on every rung, or ParFlow aborting, is a registered outcome, "infeasible", as in
  W4b-1d-tol.

**Gate R0 (identity).** R0's iterate records for the window must equal D_fo's: every numeric field bit-equal (`inflow`,
`V_mid_in` / `_out`, `Psi_in` / `_out`, `resid_raw_m`, `resid_scaled`, `omega_in` / `_out`, `E` / `Ew` / `Ed` / `F` and
their proposals, `accepted`, `gap_m3`, `wet_frac`, `capture_diag_m3`). Run names and native-run labels are excluded. R0's
chunk times must equal D_fo's.

**Reading R1:**
- **"converts"**: no chunk of the window is flagged at factor 0.1;
- **"partly"**: fewer flagged chunks than R0, or k\*'s retained final residual ≤ 0.5 × R0's;
- **"does not convert"**: neither;
- **"infeasible"**.

Also reported: R1's iterate histories, D2b–D2d on R1, and the cost against R0 (wall time, native steps, Newton
iterations).

### 3.5 T2 — the tolerance on the 3 m box (`W4b2n_T_<run>.json`)

- **The runs:** T_fo01 (FO loam wet L1) and T_rc01 (RC loam wet L1). Each runs at host factor 0.1 with its featureless
  control at 0.1, with M28 / M29 on.
- **The comparison:** T_fo01 against T_fo1. T_rc01 against `W4b2_V4_rc_loam_wet_L1.json`, which T1's identity makes
  the factor-1 RC run.

**Gate T2-books.**
- Each of the four runs (two coupled, two featureless) must have **|host books| ≤ 3.61 L (0.30 mm over the 12 m²
  box)**.
- The threshold is 0.1 × the smallest reference difference V4 reads (F7: 36.1 L). A V4 re-registration must resolve
  that difference's sign.
- **Reading:** "books resolved at ×0.1" or "not resolved", reported per run, with the factor-1 values (F5) beside them.

**Gate T2-sub.** C_sub passes on T_fo1, T_fo01 and T_rc01, per part. The old meter is reported beside it.

**Reading T2-R (the free-outlet deficit).**
- ΔR_fo = R(T_fo01) − R(T_fo1), and f = ΔR_fo / (2.4740 − R(T_fo1)), against a factor-1 deficit of 198.70 L.
- **f < 0.1:** "the free-outlet deficit is not the host tolerance".
- **f ≥ 0.5:** "the deficit is mostly the host tolerance".
- **Otherwise:** "partly".
- Also reported: ΔR_rc; the increment's bias at 0.1, (R_rc01 − R_fo01) / 0.91810 − 1, against +15.59 % at factor 1;
  Δoverflow, ΔQ_outlet, Δexchange; flags; halvings.

**T2-cost.** Wall time, native steps and Newton iterations, against factor 1.

**A stopped T2 run** (§2.2 (b)) is reported as "not readable (stopped: reason)" for its T2 readings.

### 3.6 Predictions (registered; separate from the readings)

| item | prediction |
|---|---|
| A-2 | "normalization" on every run where the old clause fails; C_sub passes on all 18 (E ≤ 1e-11 m³) |
| T1 | bit-identical |
| D1 | identical; k\* = 18 (FO), 19 (RC) |
| D2a | every 24-evaluation chunk flagged |
| D | D_fo's cell: far band × stagnation, not oscillating (W4b-1d-diag found clay's flags far-band limited) |
| R0 | bit-identical |
| R1 | "does not convert" (W4b-1d-tol row 21); cost ≥ 2× R0 |
| T2-books | resolved on all four (F4: 16–21×) |
| T2-sub | passes on all three |
| T2-R | f < 0.1 (\|ΔR_fo\| ≤ 20 L); increment bias 13–18 % at 0.1 |
| T2-cost | coupled wall 1.2–2.0× factor 1 |

## 4. What comes out, and the decisions it feeds (each Arik's call)

**A.**
- "normalization" on every run: the relative clause is retired as a gate meter in favour of C_sub. W4b-2's closure-clause
  failures are reported as a meter defect, but its registered verdicts stand.
- Any "real closure error": that run's sub-model exchange is investigated before it is cited again.

**T.**
- **Books resolved and cost ≤ 2×:** factor 0.1 is the measured candidate host setting for the next 3 m registrations
  (V4 again; W5 on its own geometry would need its own check). The books gate is then set against the decision
  quantity, as here.
- **Books not resolved:** the 3 m hosts' books need another remedy (the linear solver or the time step) before V4
  can be re-registered.
- **f < 0.1:** the free-outlet recharge deficit is a modelling difference, not tolerance. The review's step-4 event
  budget (outlet, surface export, recharge, top-cell and network storage, their timing) is its diagnosis.
- **f ≥ 0.5:** V4's contrast is re-read at 0.1 before step 4.

**D / R (the interface loop's candidate):**

| D2c contraction | far band (D2b) | fill head (D2b) |
|---|---|---|
| slow contraction | more iterations or a better accelerator (the far band's own) | more iterations or a better accelerator (the head's) |
| stagnation / growth | the far-band coupling itself: band under-relaxation, a Jacobian-informed far update, or the sub-model's far boundary | the network side: the head–volume law at first wetting, the availability correction |
| oscillating (either) | a damped or per-component relaxation | a damped or per-component relaxation |

- **R1 "converts":** the host tolerance is a candidate remedy at this chunk, not a general cure (F4: the tightened solves
  are path-dependent).
- **R1 "does not convert":** the tolerance is excluded as this chunk's sole remedy within the interface budget.

The same instruments (M29) serve the next sparse replay (step 3).

**What the readings will not establish:**
- a general bound on any W4b-2 or W5-i quantity;
- the cause of the free-outlet deficit beyond the tolerance;
- a validated remedy for the interface loop;
- any spatial or temporal convergence.

## 5. Costs, wall caps, conduct

**Wall caps.** A capped run stops by M29 (b) (ii) and is reported as "cost-limited".

| run | cap |
|---|---|
| T_fo1 | 45 min |
| T_fo01 | 60 min |
| T_rc01 | 150 min |
| D_fo, D_rc | 60 min each |
| R0, R1 | 45 min each |

**Total predicted:** ≈ 3 h of runs.

**Conduct.**
- Every run under `caffeinate -s -i` on AC power, checked with `pmset -g batt` before launch. `caffeinate -s` does not
  hold on battery.
- `PARFLOW_DIR=~/parflow/install`; `.venv/bin/python`.
- One process per stage; the stages run in sequence.
- No push without Arik's instruction.

**The record:** `validation/sanity/W4b-2n_numerical_probes__<date>.md`. Every number in it is read from a named
`W4b2n_*.json` or a named run file. A §12 row is added to the plan.

## 6. Not done here

- W5 or any sparse run.
- The common trench-footprint control volume.
- The surface-routing test.
- No-flow contacts.
- Fringe or storage-law changes.
- The V4 or V8 event budgets (step 4).
- Any change to `FEEDBACK_1D`, the scoped baseline, M5 or a registered gate.
- The clay dry-antecedent runs.
- Any L2 run.

## 7. Deviations

1. **(2026-10-09, during build, before any run; R) The replay's end time.**
   - §3.4 replays the window from t(k\*) to D_fo's stop with the registered loop and the adaptive chunk rule. That rule
     caps a chunk at t_end.
   - A replay that ends at D's stop would therefore shorten k\*'s first attempt (0.002604 d at most, against D's
     0.003472 d), and R0 could not reproduce D.
   - **The replay runs with D's own t_end (0.9 d) and ends at the first chunk end at or after D's stop.** This is
     `stop_rule(t_stop=)`, reason "window", at both factors. No flagged-chunk stop applies in R.
   - The window, the loop, the gates and the readings are unchanged.

**Landed status (2026-10-09).** Every stage ran. The record is
`validation/sanity/W4b-2n_numerical_probes__2026-10-09.md`; the archive is `~/parflow-runs/w4b2n/`
(`W4b2n_gates.json`). The readings are as registered:
- **A:** "normalization" on all 11 runs where the old clause fails; C_sub passes on all 18 (E_max 5.02e-12 m³).
- **T1, D1, R0:** PASS, bit-identical.
- **D:** k\* = 18 / 19. Every 24-evaluation chunk was flagged. D_fo's cell: far band × slow contraction, not
  oscillating.
- **R1:** "partly" (3 of 3 still flagged; k\*'s final residual 8.39 → 2.40).
- **T2-books:** "not resolved" (the RC featureless control at −4.08 L against 3.61 L).
- **T2-sub:** passes.
- **T2-R:** f = −0.083, "the free-outlet deficit is not the host tolerance".

Post hoc (the record's §6): the dry-loam limit chunks have no fixed point. The iterates cycle with period 3 between
the `noflow` contact (V ≤ 0) and the fringe-wetted `head` contact (V > 0), and the availability correction caps the
latter. D2c's ρ and the oscillation flag misread the cycle, and §4's table assumed a continuous map. These are named
registration errors (record §7): the registered D reading stands as computed and is not to be acted on.

No deviation beyond §7's first.

**Review integration (2026-10-10).** Codex's review (`validation/sanity/W4b-2n_critical_review__2026-10-10.md`,
untracked) is integrated in the record's §12. No gate, criterion, reading or prediction here changed, and the summary
recomputed by the fixed code equals `W4b2n_gates.json`. Notes against this prereg:
- **§2.1:** the per-part max |e| and max |e| / g were registered but not saved by the landed `meter_entry`. They are
  computed now from the archived part series (record §12.5), and `meter_entry` carries them.
- **§2.1, M28's inputs:** the meter now rejects non-finite or mis-shaped terms and overflowing totals (it had passed
  them).
- **§2.2 (a):** the chunk-start flush kept completed chunks only; a failure lost its chunk (chunk 0 entirely).
  `iterates.jsonl` is now a per-evaluation event stream with commits and an end record. This package's archives are
  schema 1 and are read as such.
- **§3.6 / §4, T2-R:** f < 0.1 is a directional recovery reading, from one tolerance pair. The deficit row's "a
  modelling difference, not tolerance" is withdrawn (record §12.6).
- **§4, the books row:** "another remedy" omitted further nonlinear tightening.
- **The summary:** a stopped T run no longer receives a T2-books or T2-sub reading. R1 needs a completed window and a
  passing R0.


**Follow-up review integration (2026-10-11).** Codex's follow-up
(`validation/sanity/W4b-2n_followup_critical_review__2026-10-11.md`, untracked) is integrated in the record's §13.
Nothing registered here changed; the summary still reproduces `W4b2n_gates.json`.
- **The summary:** every operand of a comparative reading now needs positive completion evidence: both clocks at the
  requested endpoint, the registered factor, one endpoint and construction, and T1's identity for T2-R. That includes
  the factor-1 FO baseline and W4b-2's RC run. Cost ratios on ineligible operands are withheld (T2) or labelled
  `cost_partial` (R1).
- **§2.2 (a):** the stream's `commit` marked the interface's acceptance, not a booked chunk. It is now split into
  `accept` and `chunk_commit` (after the read-back and bookkeeping), schema `iterates-events-2`. No
  `iterates-events-1` archive exists.
