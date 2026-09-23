# W0 reference series + G0 host-skin gate — ADVERSARIAL REVIEW (2026-09-23)

**Reviewer:** Claude Fable 5.1 (this session), written for a second reading by Opus 5.5.
**Objects under review:** `validation/sanity/reference_series/` + `W0_reference_series__2026-09-23.md`
(W0) and `G0_host_skin_gate__2026-09-23.md` + `docs/plans/2026-09-23-G0-host-skin-gate-prereg.md` (G0),
at commit `7000cb5`. **Method:** nothing was rerun. Every number below was recomputed from the summary
npz files on disk (`~/parflow-runs/trench_v1/summaries`, `~/parflow-runs/g0/summaries`, including the
`STALLED_*`/`SS20_*` set-asides) with the repo's own meters (`feature_analysis`,
`g0_report.runoff_fraction`), cross-checked against ParFlow's own `.out.log` time-step tables, dump-file
timestamps, and git commit times. Test suites: `parflow/cases` 176 pass (extractor 15, driver 47).
Reproduction commands are in the appendix.

---

## 0. Bottom line

**W0 — the core claim holds; the record's wording does not.** The 36 runs with banked scalars reproduce
them to ≤ 0.4 % on every ladder target (I also checked the 10 runs the extractor left unchecked; all
reproduce the FO-SS record to ≤ 0.14 %). Corrections needed: (i) "same solver to the digit" is an
overclaim — the native build's stall envelope differs from the container's, and one run
(`bp1_wt_base`) dies at 5 % of its storm natively while the container completed it; (ii) the archived
`bp1_wt_base` series is 3 storm frames + 40 recession frames from a 0.06 d state, not "43 of 81 frames";
(iii) the substep lever is recorded nowhere (not in the npz, tag, or archived metadata), so the manifest
is not reproducible from disk.

**G0 — the formal verdicts survive (loam PASS, clay FAIL package A, sand null), but the record's
account of WHY is wrong in three places, and one of them reverses the physics conclusion:**

1. **The books "drift" is not the solver. It is the outlet face.** G0 runs the deck with the default
   `DirEquilRefPatch` y = W face (fixed head 0.2 m) against a uniform ψ = −150 m column. That face
   injects water into the toe row from below: 6.0 m³ in clay (1.9 % of rain), 3.0 m³ in loam
   (0.96 %), 1.7 m³ in sand (1.08 %) — matching the recorded "books" 2.00 / 0.96 / 1.09 % to the
   second decimal. The RC record used `_nogw` for exactly this construction; the G0 prereg never
   specified the face. Every books-based statement in the record (§3.3, deviation 3, "clay never
   closes within 1 %") is a construction artifact.
2. **Two of the clay realizations in the record are spliced from stale dump files.** Lever reruns
   were done in the same run directory; the deck globs every `press.*.pfb` present and restarts the
   recession from the last one. The "clean A3 at ss80" is the ss20 storm (ss80's own storm stalled at
   0.373 d, earlier than ss20's completed storm) followed by an ss80 recession restarted from ss20's
   0.60 d file. The "A2 at ss80" row is ss80 to 0.43 d plus ss20's frames 0.45–0.54 d. The same
   mechanism produced W0's `bp1_wt_base` file.
3. **The clay A ladder is judgeable from data already on disk, and it converges.** The A2 storm phase
   completed at SMG (169 steps to 0.600 d; only the recession died, after 2 steps) and its trajectory
   matches the PFMG-ss20 A2 storm to < 0.005 pp at every shared frame. Storm-end runoff fractions:
   A1 0.5743 → A2 0.6088 → A3 0.6176 (edge meter): increments +3.45 then +0.88 pp, ratio 0.26 ≈ first
   order in top-cell size at a 3× refinement ratio. The recession adds +0.87 pp on every rung (B, A1,
   A3 alike), so at t_end |A3 − A2| ≈ 0.9 pp (edge) / 1.1 pp (identity, BC-polluted). The record's
   "whether A3 is converged cannot be said" (§3.4) and the §4 proposal to build package B + a 1-D
   column closure are premature: on the pre-registered criterion the clay A package is marginal, not
   unjudgeable, and "runoff rises B 0.52 → A1 0.58 → A3 0.63" is the expected first-order sequence.

Also: two pass criteria were relaxed after the data that would have failed them was in hand (loam A2
books 1.01 % → admit ≤ 1.5 %; sand zero-runoff → "null passes"); the sand cell cannot discriminate
anything and was mis-specified from a citation about saturation excess; 4 of the 5 pre-registered
predictions were wrong in sign or substance; "five levers" are three; stage 2 (running now, 0.25 m)
carries the same face artifact.

**Recommendation: do not call G0 yet.** Fix the two construction/hygiene defects (no-flow toe face;
clean run directories + substeps in the tag/npz), rerun the 1 m matrix (≈ 1 h at 1 m; the clay ladder
is the only expensive part), evaluate against the ORIGINAL prereg criteria, and only then decide
whether package B is needed. Kill or restart stage 2 accordingly (it is ~35 min in at the time of
writing; see G0-9).

---

## 1. W0 — reference series

### 1.1 What holds (verified)

| Family | Runs with banked checks | Worst relative error | Notes |
|---|---|---|---|
| FO spike (fo1/6/7/9) | 4 | 0.76 % (fo9, 0.0063 m³) | fo7 12.64 → 12.64 (0.01 %) |
| A2 ladder | 6 | 2.34 % (sb3 0.0028 m³) | 0.038/0.208/1.654/3.087 → 0.0386/0.2082/1.6547/3.0855 |
| B′ pad | 13 | 4.64 % (bp1_wt_amp 0.0040 m³) | ladder targets ≤ 0.18 % |
| RC | 12 | 0.30 % | recharge ≤ 0.06 % |
| **Unchecked by the extractor (I checked them against `fo_soil_storm_battery` §2):** | | | |
| ss_clay_burst / ss_clay_long / ss_loam_ref / ss_loam_burst / ss_loam_long / ss_sand_ref (CQ) | 6 | 0.03 % | 2.6843/5.8665/2.4828/2.4642/5.5114/1.2611 vs 2.6850/5.8667/2.4828/2.4641/5.5114/1.261 |
| ss_loam_base / ss_sand_base / fo8 (q_edge) | 3 | 0.14 % | 2.9807/1.4040/3.4563 vs 2.983/1.406/3.456 |
| bp1_2s_base_REJECTED | 0 | — | rejected in B′ §4; nothing to check against |

So 45 of 46 runs reproduce their record (35 of the 36 the extractor checks, plus 9 of 10 I checked;
the 46th is the stalled `bp1_wt_base`). The extractor, driver and tests are sound: tag→env inversion
round-trips, the meters are the records' functions, the series files carry the record's realizations.

### 1.2 Findings

**W0-1 (wording, should be corrected).** §1: "the native build and the container are the same solver
to the digit on the reference science." They are answer-invariant to 0.02–0.4 % on completing cases,
which is what matters. They are NOT the same solver: three decks stalled at ss20 natively where the
container had completed at ss5 (fo9, bp0_loam_amp864, bp1_wt_base), and `bp1_wt_base` fails natively
at every lever (see W0-2). Stalls are build-specific here; this matters for G0, where stalls are being
read as physics-adjacent evidence.

**W0-2 (record misstates a stalled run; hygiene defect).** `bp1_wt_base` "stalled ... 43 of 81 frames"
reads as a half-completed storm. The archived times are `[0, 0.03, 0.06, 1.208 … 1.50]`: the 1.2 d
storm died at 0.06 d and the deck then ran the full 0.3 d recession from that state. ParFlow's logs:
ss20 storm → frame 2 (14:45); ss5 rerun (14:57) → `Total Timesteps: 2`, last t = 0.0103 d, i.e. it
wrote only frame 0 — frames 1–2 in the ss5 summary are the ss20 run's leftover files; SMG rerun →
64 steps to 0.073 d. The archived file is correctly flagged STALLED and unusable, but the record should
say "storm dies at 0.06–0.07 d at every native lever; container completed 81/81 at ss5" — that is a
qualitatively different build discrepancy than a "stall pocket".

**W0-3 (provenance gap).** The substep lever is not stored anywhere: not in the deck's `np.savez`
(only `precond`, `eta_choice`), not in the run tag, not in the extractor's `META_KEYS`. The W0 record's
"all at ss20 except three at ss5" lives only in prose and driver logs. `run_reference_set.py --extract`
is also not reproducible from the current disk state: the unprefixed `bp1_wt_base` summary was renamed
after extraction, so a re-extract would report it MISSING. Fix: save `substeps` in the npz, add it to
`META_KEYS`, tag `_ss<N>` when non-default (as `_pc`/`_eta` already are).

**W0-4 (counting).** "45 of 46 reproduce the binding records' numbers" — the manifest checks 36 runs;
10 have no banked values (`fo8`, the 8 FO-SS runs, the REJECTED baseline) and count as "OK" by having
nothing to fail. The FO-SS record has the numbers (§1.1 above); encode them.

**W0-5 (wrong justification, negligible effect).** "the two 0.002×-class amputated-trench deliveries
to 2–5 %, i.e. within their own print precision": `bp1_wt_amp` banked 0.0040 (print precision
±1.25 %) reproduced at 0.004186 (+4.6 %); `a2_sb3_amp864` banked 0.0028 (±1.8 %) at 0.002735
(−2.3 %). Both are outside print precision. Absolute differences are 0.2 and 0.07 L; say that instead.

**W0-6 (stale text).** Plan §12 W0 row: "SMG rerun pending" (it stalled; `7000cb5`) and "47 npz +
MANIFEST" (46 npz + MANIFEST = 47 files).

**W0-7 (design note, shared with G0-2).** The deck runs the recession phase unconditionally, restarting
from whatever the last `press.*.pfb` in the directory is, and `_read_series` globs every dump present.
A phase that stalls therefore (a) never aborts the run, (b) inherits any later-numbered frames left
by a previous attempt in the same directory. The stall rule (`storm_reached < 0.95·sd`) then sees
inherited frames as progress. This is the mechanism behind W0-2 and G0-2.

---

## 2. G0 — host-skin gate

### 2.1 Reproduction

`run_g0_local.py report` and my recomputation over all 20 summary files (including set-asides)
reproduce every row of the record's §2 tables to the printed digits (f_edge, f_ident, books, loss,
frame counts). The loam ladder (0.3622 / 0.3860 / 0.3936; identity 0.3530 / 0.3759 / 0.3840) and the
sand zeros are as recorded. ParFlow's `overlandsum` on the outlet row agrees with the Manning edge
meter to 0.31 % (clay A1), 0.20 % (clay A3), 0.53 % (loam A3), 1.0 % (B) — the record's 0.3 % claim
holds for the clay A rungs.

### 2.2 Findings, by severity

**G0-1 (MAJOR, construction): the fixed-head outlet face injects water into the dry domain.**
`env_for` sets neither `PF_NOGW` nor `PF_FREE_OUTLET`, so the deck's default applies:
`Patch.y_upper.BCPressure.Type = DirEquilRefPatch`, head = `H_EXT` = 0.20 m referenced to z = 0 — a
26 m × 3 m face held at ψ = 0.2 − z against an interior at ψ = −150 m. The deck's own comment calls
this "the BC artifact the pad construction replaces". Evidence (soil-water gain over the run, per
1 m row, corrected θ):

| cell | interior rows | row 38 | row 39 (toe) | excess in toe rows | as % of rain | record's "books" |
|---|---|---|---|---|---|---|
| clay A1 (ss80) | 3.26–3.27 m³ | 3.77 | 8.78 | 6.0 m³ | 1.93 % | 2.00 % |
| loam A3 | 4.73–4.75 | 5.09 | 7.40 | 3.0 | 0.96 % | 0.96 % |
| sand A3 | 3.90 | 5.25 (row 38), 4.03 (37) | 4.11 | 1.7 | 1.08 % | 1.09 % |

The toe row's bottom-cell pressure at t_end is −0.39 m (clay), −0.27 m (loam), +0.04 m (sand) versus
−150 m one row upslope and everywhere at t = 0; the gain in the toe row is in the BOTTOM 12 layers
(clay: 5.23 m³ below, 3.55 above; interior rows: 0.0 below). The identity residual keeps growing
through the recession (clay −1.10 % at 0.6 d → −2.00 % at 0.9 d) when rain and edge flow are both
zero — only a boundary can supply that. Consequences:

- §3.3 ("the drift is in the subsurface solve"; "ParFlow's books on dry clay close to ~2 %, not 1 %")
  is wrong. The subsurface solve closes; the face is an unmetered inflow.
- Criterion 4 (books ≤ 1 %) was failed by clay and grazed by loam (1.01 %) because of the face, not the
  skin. Deviation 3 (admit ≤ 1.5 %, "two meters that each carry ~0.5 % noise") is a guess that happens
  to cover the artifact; the noise attribution is unsupported.
- The sand identity fraction is negative (−1.0 to −1.2 %) for the same reason.
- The partition itself is barely touched (the injected water sits at depth in one row; the toe row's
  top-half gain is +0.3 m³ ≈ 0.1 % of rain), so the loam PASS and the clay numbers survive — but the
  books tripwire, the one validity check the gate has, is disabled on every cell.
- The prereg §2 table lists domain, antecedent, soils, rungs, solver — and never the outlet face. The
  RC record (`coupled_recharge_dry_wet` §5) fenced the identical IC with `_nogw` ("no water table — a
  uniformly-unsaturated deep column").

Fix: `PF_NOGW=1` (the deck's existing `FluxConst 0` path, tagged `_nogw`) for every G0 cell; expect
books at the loss-diagnostic level (0.05–0.2 %). Stage 2 is currently running WITH the artifact.

**G0-2 (MAJOR, run hygiene → provenance): lever reruns in the same directory splice realizations.**
`run_g0_local.py` reuses `runs/<tag>/` for every substep rerun (only `precond`/`eta` change the tag);
the deck globs every `press.*.pfb` and restarts the recession from the highest-numbered one. Evidence:

| rung / lever | directory | storm log (steps, last t) | recession log | frames | what the summary actually is |
|---|---|---|---|---|---|
| A1 ss5 | first in dir | (overwritten) | full | 39 | own stall at 0.54 d |
| A1 ss20 | same | (overwritten) | full | 41 | own: frames 19–20 did not exist before it; no frame equals ss80's |
| A1 ss80 | same | 186, **0.600** | 138, 0.300 | 41 | **clean** |
| A1 SMG | own | 95, 0.373 | 89, 0.3 | 33 | own stall |
| A2 ss5 | first in dir | (overwritten) | full | 19 | own stall at 0.54 d |
| A2 ss20 | same | (overwritten) | full | 39 | own to 0.54 d (frames 15–18 differ from ss5's) |
| A2 ss80 | same | 126, **0.431** | 123, 0.3 | 39 | frames 15–18 (0.45–0.54 d) **bit-identical to ss20's**; recession restarted from ss20's 0.54 d file |
| A2 SMG | own | 169, **0.600 (storm complete)** | **2, 0.0013** | 21 | complete storm; recession died at its first step |
| A2 Walker2 | own | 135, 0.292 | 131, 0.3 | 30 | own stall |
| A3 ss5 | first in dir | (overwritten) | full | 31 | own stall at 0.30 d |
| A3 ss20 | same | (overwritten) | full | 41 | own complete storm (frames 11–20 new); recession diverged, −14.8 % |
| A3 ss80 | same | 109, **0.373** | 179, 0.3 | 41 | frames 13–20 (0.39–0.60 d) **bit-identical to ss20's**; recession restarted from ss20's 0.60 d file |
| A3 SMG | own | 136, 0.513 | 78, 0.3 | 38 | own stall |
| B ss20 | own | 167, 0.600 | 78, 0.3 | 41 | clean |

So: "A3 (2 mm) completes only at ss80" is false — the ss80 storm stalled EARLIER than ss20's, which
completed; the record's clean A3 is the ss20 storm plus an ss80 recession restarted from ss20's end
state (a legitimate two-lever realization, but not what the record says, and the "ss80 rescued A3"
inference is wrong). "A2 stalls at ss80" is true, at 0.43 d rather than the tabulated 0.54 d, and the
tabulated ss80 A2 numbers are ss20's. The record's §2 table cannot distinguish these because the
substep lever is invisible in the files (W0-3). The loam, sand, B, SMG and Walker2 realizations are
single runs in their own directories and are clean.

Fix: the driver must empty (or version) the run directory before a rerun; tag `_ss<N>`; the deck should
abort the phase loop when a phase's log does not reach its StopTime (or at least stamp the summary),
and `_read_series` should ignore dump files older than the run's own `.pfidb`. Add a test.

**G0-3 (MAJOR, conclusion): the clay A ladder is first-order convergent, and the record had the data.**
Storm-end (t = 0.600 d) runoff fractions from the files on disk, all complete storm phases:

| rung | realization | f_edge (0.60 d) | f_ident (0.60 d) | f_edge (t_end) |
|---|---|---|---|---|
| B (50 mm) | ss20 | 0.5134 | 0.4996 | 0.5221 |
| A1 (18 mm) | ss80 (ss20) | 0.5743 (0.5738) | 0.5633 (0.5633) | 0.5830 (0.5825) |
| A2 (6 mm) | **SMG, storm complete** | **0.6088** | **0.5952** | — (recession died) |
| A3 (2 mm) | ss20 storm | 0.6176–0.6179 | 0.6066 | 0.6263–0.6267 |

- Increments (edge): B→A1 +6.1, A1→A2 **+3.45**, A2→A3 **+0.88 pp**; ratio 0.26 at a 3× refinement of
  the top cell → first order; Richardson remainder at A3 ≈ 0.3 pp. Identity meter: +3.19 / +1.14 pp
  (this meter carries the G0-1 injection).
- The A2 SMG storm is not a fluke: at every one of the 18 frames it shares with the PFMG-ss20 A2 run
  the edge fraction agrees to < 0.005 pp (0.5988 vs 0.5988 at 0.54 d). SMG vs PFMG is answer-invariant
  here, as E2 and RC found.
- The recession increment is rung-independent: +0.87 pp for B, A1 and A3 (loam: +0.61–0.62 pp on all
  three rungs). So at t_end the clay ladder would read ≈ 0.583 / 0.618 / 0.626: |A3 − A2| ≈ 0.9 pp
  (edge), ≈ 1.1 pp (identity). Marginal on the 1 pp criterion, monotone-decreasing, both meters within
  0.15 pp of the line.
- The partial-storm data say the same thing at every earlier time (0.45 d: 0.5331 / 0.5789 / 0.5906;
  0.54 d: 0.5605 / 0.5990 / 0.6085), with the increments shrinking as the storm proceeds.

Formally the prereg needs a completed A2 run to t_end, so "FAIL package A" stands as a process
verdict. But §3.4's "whether A3 is converged cannot be said: A2 is missing and A1→A3 is +4.3 pp" is
contradicted by the SMG file the record lists and discards, and §4's proposal to build package B plus a
1-D column skin closure is a response to a problem the data do not show. With G0-1 fixed, a completed
A2 (SMG storm + a recession at any lever that runs) is the cheapest experiment in the gate.

**G0-4 (process): two pass criteria were relaxed after the failing data existed.** Commit times vs run
times: loam rungs finished 14:50–14:53 (A2 books 1.01 %); sand 14:52 (f = 0 everywhere). Deviation 1
(sand null rule) committed 14:54:37; deviation 3 (books ≤ 1.5 %) committed 14:56:01. The prereg text is
candid about this ("loam A2 sat at 1.01 %"), but §7's framing "logged before the affected rungs were
evaluated" is only true of rungs not yet run; the loam PASS as recorded depends on deviation 3, and
§1's "books 0.9–1.0 %" rounds 1.01 down past the original criterion. With G0-1 fixed the relaxation is
unnecessary; fix the construction and restore the 1 % criterion rather than keep the deviation.

**G0-5 (design): the sand cell cannot discriminate anything.** 1.0 m/d rain on Ks = 7.13 m/d sand at
ψ = −150 m with no water table cannot produce Hortonian runoff; the prereg's basis (partition record
§28 "sand-intense +6.4 pp") was a shallow-water-table saturation-excess case, which the dry
construction excludes by design. Deviation 1 relabels a mis-specified cell as a "null PASS". G0 has two
informative cells. If a third is wanted, choose one that can run off (loam-intense, or sand with a
shallow water table, which then tests a different mechanism).

**G0-6 (prereg calibration): 4 of 5 registered predictions were wrong.**

| cell | registered prediction (§5) | outcome |
|---|---|---|
| clay | f DEcreases with refinement; \|A3 − A2\| < 1 pp | f INcreases (+3.45, +0.88 pp); marginal on 1 pp |
| loam | A1 OVER-predicts by > 5 pp; likeliest FAIL | A1 UNDER-predicts by 3.1 pp; the only clean PASS |
| sand | A1 over-predicts by ~5 pp; converges by A3 | zero runoff at every rung |
| solver | A3 needs ss20/SMG in ≥ 1 cell; A1 clean at ss5 | clay A1 stalled at ss5; loam/sand A3 clean at ss5 |
| DX effect | < 2 pp | pending |

The record presents the clay direction as "as the prereg §5 anticipated" (§3.4) — the prereg predicted
the opposite sign. A predictions-vs-outcomes table belongs in the record; it is the point of
pre-registering them.

**G0-7 (solver): "five levers" are three, and the time lever made things worse.** `PF_SUBSTEPS` sets
only `InitialStep`, `BaseUnit` and `MinStep` (= dt·1e-3); `MaxStep` = the dump interval at every
setting, and ParFlow's growth factor reaches it within ~10 steps. ss5/ss20/ss80 are one lever at three
floors. On the A2 and A3 storms, ss80 stalled EARLIER than ss20 (0.43 vs 0.54 d; 0.37 vs complete),
so "the time lever rescued A1 and A3" is wrong for A3. The A2 stall is a KINSOL line-search
β-condition failure (return 7) on a residual plateau at fnorm ≈ 4e-6 against tol 1e-6, with 134 linear
convergence failures in 182 nonlinear iterations — the linear solve (GMRES, KrylovDimension 20,
MaxRestart 2, PFMG on 167:1–500:1 cells) is the visible bottleneck, and no linear-solver lever was in
the ladder; nor was the tol 1e-5 rung B′ used. "SMG made every clay rung worse" is wrong for A2, whose
storm completed at SMG.

**G0-8 (host mismatch).** G0 runs the deck's kinematic `OverlandFlow`; plan §3.1 specifies
`OverlandDiffusive` for the host (needed for sumps), and the W3 keys record found diffusive routing
leaks through the perimeter. A partition gate should run the routing the host will run; at minimum the
record should state the difference.

**G0-9 (runtime, stage 2).** Dump timestamps for loam A2 at 0.25 m: 00000–00002 within 17 s of
15:34:21 (dry start), 00003 at 15:41, 00004 at 15:50, 00005 at 16:05 — 7, 9, 15 min per 0.015 d and
rising as the front develops. The record's "3 of 41 dumps after 50 min" is inconsistent with the
timestamps (stage 2 started 15:34; the record was committed 15:40), but its order of magnitude
(≥ 10 h per 0.9 d) is right and probably optimistic. Caveats the record should carry: two 400 k-cell
runs are running concurrently (LOCAL-MAC.md says one at a time), each serial (`Process.Topology`
1×1×1 hard-coded in the deck), so "not a workstation job" is untested against a P×Q decomposition on
the 10 cores; and both runs carry G0-1.

**G0-10 (minor).** Walker2 is not in prereg §7 (unregistered lever; harmless, it failed). §7 numbering
is 1, 3, 4, 2. §1 says "2–14 min per run"; the 14.2 min is a stalled SMG run. The loss diagnostic is
one-sided (`max` of losses) and blind to gains, which is why G0-1 slipped past it.

---

## 3. What I recommend, in order

1. **Decide on stage 2 now.** It is ~35 min in with the face artifact and serial runs. Kill it; relaunch
   after items 2–3 (its cost is the finding; the numbers would need rerunning anyway).
2. **Hygiene fix + tests** (`run_g0_local.py`, `run_reference_set.py`, deck): clean the run directory
   before a rerun; tag `_ss<N>`; save `substeps` in the npz and archive it (`META_KEYS`); abort or stamp a
   run whose phase does not reach StopTime; `_read_series` ignores dumps older than the run's `.pfidb`.
3. **Rerun the 1 m matrix with `PF_NOGW=1`** (loam/sand ≈ 2 min each; clay A1/A3 at ss20 ≈ 10 min
   each; clay A2 at SMG ≈ 15 min, then its recession at ss20/PFMG restarted from the completed storm
   if SMG's recession dies again). Evaluate against the ORIGINAL criteria (books ≤ 1 %, both meters);
   retire deviation 3 if books close. Log this as a deviation (face BC) with the reason.
4. **Rewrite G0 §2–§4** with the provenance table above, the storm-end ladder, and a predictions-vs-
   outcomes table; keep the diverged-recession finding (A3 ss20, −14.8 %) — it is real and the loss
   diagnostic is a good addition.
5. Only then decide package B. On current evidence it is not needed for the partition; it may still be
   wanted for cost (2 mm cells at 0.25 m), which is a different argument.
6. W0: apply W0-1…W0-6 to the record and manifest; encode the FO-SS checks; add the `substeps` field.

---

## 4. Things I checked that held up

- Tag→environment inversion for all 46 reference decks; 176 tests green; extractor meters are the
  records' functions (`feature_analysis`, `fo_report._vessel_mask`, `spike_a0_analyze.vessel_masks`).
- All reference npzs carry `theta_percell=True`, so raw and corrected θ coincide and `vessel_V`
  (raw θ) and `W_soil` (corrected) are on the same basis.
- fo9 and bp0_loam_amp864 ss5 reruns completed both phases on their own (storm 184/189 steps to
  0.600 d; recession to 0.300 d); all their dump files are from the 14:57 run.
- The G0 profiles: Σ dz_scale = 24.000, top cells 18.0 / 6.0 / 2.0 / 50.0 mm as registered.
- Loam ladder increments 2.37 / 0.76 pp (edge), 2.28 / 0.81 (identity); ratio ≈ 0.32 → first order;
  Richardson remainder ≈ 0.4 pp. The PASS is physically sound independent of deviation 3.
- The A3-ss20 recession divergence (−14.8 % of rain in one interval after rain-off, all frames
  present) is real; the ss20 storm-phase partition is unaffected (0.6179 vs 0.6176 in the ss80-
  recession twin at 0.60 d).
- `overlandsum` vs Manning edge meter: 0.2–0.5 % on the A rungs.
- Stage-1 wall-clock figures in §1/§2 match the driver logs.

---

## Appendix — reproduction (all from `parflow/cases`, project venv)

```
# W0
python -m pytest test_extract_reference_series.py test_run_reference_set.py -q     # 15 + 47
python - <<'PY'   # unchecked FO-SS values
import numpy as np; d='../../validation/sanity/reference_series'
for k in ['ss_clay_burst','ss_clay_long','ss_loam_ref','ss_loam_burst','ss_loam_long','ss_sand_ref']: print(k, float(np.load(f'{d}/{k}.npz')['cq']))
for k in ['ss_loam_base','ss_sand_base','fo8','bp1_wt_base']: z=np.load(f'{d}/{k}.npz'); print(k, float(z['q_edge']), z['times'][:4], int(z['n_frames']))
PY
grep -h 'Total Timesteps' ~/parflow-runs/trench_v1/runs/clay_base_pad_ps0.1_sd1.2_g48x24x16/*_storm.out.log   # 2

# G0
python run_g0_local.py report
python - <<'PY'   # every realization incl. set-asides; injection rows; storm-end ladder; frame identity
import os, glob, numpy as np, feature_analysis as fa, g0_report as g
root=os.path.expanduser('~/parflow-runs/g0/summaries')
for p in sorted(glob.glob(root+'/*.npz')): print(os.path.basename(p), g.runoff_fraction(fa.load(p)))
z=fa.load(root+'/trench_clay_base_ic-150_sd0.6_dzA1_h3_g26x40x24.npz'); th=fa.corrected_theta(z); dzs=z['dz_scale']
W=th*(1*1*0.125*dzs[None,:,None,None]); print((W[-1]-W[0]).sum(axis=(0,2))[-5:], z['press'][-1,0,-1,:].mean())
a=fa.load(root+'/SS20_trench_clay_base_ic-150_sd0.6_dzA3_h3_g26x40x24.npz'); b=fa.load(root+'/trench_clay_base_ic-150_sd0.6_dzA3_h3_g26x40x24.npz')
print([i for i in range(41) if np.array_equal(a['press'][i], b['press'][i])])          # [0, 13..20]
PY
for r in ~/parflow-runs/g0/runs/clay_*; do echo $r; grep -h 'Total Timesteps' $r/*_storm.out.log; tail -n +15 $r/*_storm.out.log | grep -E '^\s+[0-9]{6}' | tail -1; done
stat -f '%Sm %N' -t '%H:%M:%S' ~/parflow-runs/g0/runs/loam_base_ic-150_sd0.6_dzA2_h3_g104x160x24/*storm.out.press.*.pfb
git log --format='%h %ad %s' --date=format:'%H:%M:%S' 04b194d..HEAD
```
