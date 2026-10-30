# W4b-2j — the joint inner arm, and event times located inside the chunk (2026-10-30)

**Prereg:** `docs/plans/2026-10-30-W4b-2j-joint-inner-arm-prereg.md` (`3c03850`). §8 deviations 1 (`17f8839`, the launches
on battery, logged before B) and 2 (`eb48f3c`, W‴'s identity with M40's `n_cap_att` exempt within a bound, logged after W‴'s
registered gate failed and before J, on Arik's choice).

**Build:** tests `e3b8cfc` (U1–U9, all failing before the code), code `b657684` (M43, `parflow/cases/w4b2j.py`); for
deviation 2, test `0eec5f1` (U10, failing before its code) and code `cf01aa8`.

**Archive:** `~/parflow-runs/w4b2j/`: `W4b2j_B.json`, `W4b2j_W3.json` (the registered gate), `W4b2j_W3_dev2.json` (§8-2's
re-read), `W4b2j_J.json`, `W4b2j_J2.json`, `W4b2j_M_{J,J2}.json` (+ `M_<run>_meter.npz`), `W4b2j_EJ.json`, `W4b2j_E.json`,
`W4b2j_gates.json`, the run directories. Read only: `~/parflow-runs/w4b2i/` (W″, the separate arms' items) and
`~/parflow-runs/w4b2v/` (W′). Every number below is read from these files.

**Review.** Codex's review (2026-10-30, `W4b-2j_critical_review__2026-10-30.md`, untracked) is integrated in §9, with an
archive-only supplement (`W4b2j_review.json`, `--stage review`) and reader fixes, tests U11–U18 first. Corrections are
marked in place ("Review 2026-10-30"), and the original wording is kept. No reading, category or prediction changed.

Units: τ is W4b-2q's comparison tolerance; b = τ/9 per OBS item, τ/3 per event; times in d.

## 0. The reading

| part | reading |
|---|---|
| W‴, the registered gate (§3.1) | **fails** (my registration error, §2) |
| W‴ under §8-2 | **passes** |
| J, the joint arm (1/128, rnd(chunk/8), 40 substeps) | **within budget** |
| J2's trigger (J's largest e/b 0.879 > 1/2) | **fires** |
| J2 (1/256, rnd(chunk/16), 80 substeps) against W‴ | **within budget except 22 items** |
| "settled at J" (\|J2 − J\| ≤ b/3) | **not settled** (8 items, at most 0.349 b) |
| the located events | **every pair decided, all within budget**, the 15 named items included |

Predictions: P1 and P3–P10 hit; P2 misses (§6).

**What this establishes.**
- **Together, the three inner refinements stay within budget on K_fo's schedule.** J's largest response is 0.879 b, on the
  depth rows at 0.167 d. There it equals the separate arms' sum: N −0.100 τ, Q +0.003 τ, R −0.000 τ. The interaction
  ι = d_J − (d_R + d_N + d_Q) is at most 0.086 b on the 1,640 items.
- **One further joint refinement moves the same items further.** J2 is 1.23 b from W′ on depth row 18 at 0.167 d, and 22
  items exceed b: 20 depth items at 0.167 d (rows 0–18 and the mean), and (iv) out and (iv) net at 0.208 d. J2 − J reaches
  0.349 b. So W′'s inner settings do not pass the screen at J2's level, and J's are not settled against b/3.
  - *Review 2026-10-30:* these are finite differences. The finite inner sensitivity at J exceeds b/3. 1.23 b is a measured
    difference from W′, not W′'s error against an unknown limit.
- **The events decide when they are located.** On the network's substep grid, every both-observed pair reads within its
  bracket-based budget, for J and for J2. That includes the 15 depletions that the chunk ends leave unresolved. The
  located widths are at most 0.19 b.
  - *Review 2026-10-30:* these are timings of the represented model's sampled path: the network's backward-Euler substeps
    under each chunk's constant inflow and exchange. They are not physical or continuous-system crossing times, they do
    not remove the coupling lag, and sampling does not exclude an excursion between two substeps.

**What it does not establish.**
- It does not say which integrator carries J → J2: J2 changes all three at once. On J's largest items J's response is N's,
  but J2 is not decomposed.
  - *Review 2026-10-30:* "is N's" → "is dominated by the host-step arm N". They are close, not identical: Q offsets part of
    N's response.
- It is not a convergence study. The median ratio |J2 − J| / |J − W′| is 0.40 (306 items), reported. No extrapolation is
  read (§3.5).
- It certifies no setting on another schedule. The next package's fine-schedule inner check is still needed (§5).
- No physical construction, physics claim or adoption follows.

## 1. Conduct

- **The power.** Every launch was on battery under §8-1, on Arik's "start on the battery now". Each deviation was committed
  before the launches it covers. `pmset` at each launch and end, from the stage JSONs:

  | stage | start | end |
  |---|---|---|
  | B | 92 % (09:13) | 74 % (10:00) |
  | W‴ | 74 % | 70 % |
  | J | 68 % | 62 % |
  | J2 | 62 % | 52 % |

  The meters and the readings ran on battery too. These are snapshots, not continuous monitoring. No reading depends on
  the power source.
- **The launcher.** The first launcher waited for AC; it was stopped before it launched anything, when Arik chose battery.
  - *Review 2026-10-30:* this rests on the session's launcher log (outside the archive). The archive's stage chronology
    agrees with it.
- **W‴'s registered gate failed, and J refused to launch,** as §3.1 requires. The diagnosis was read only. Deviation 8-2 was
  logged and committed, with its test first, before the re-read and before J (§2).
- **B ran U1–U9** at `b657684`. U10 (deviation 2) was added after B: `test_w4b2j.py` 10 passed. No shared code changed after
  B.
- **Run directories:** fresh. No JSON was rewritten; `W4b2j_W3.json` keeps the registered failure. Nothing was pushed.

## 2. B and W‴

**B** (`W4b2j_B.json`, 2,815 s) passed on its first reading:
- U: 9 passed;
- the network suite: 696 passed, 0 failed, 2 skipped (the registered skip and xfail);
  - *Review 2026-10-30:* both skipped entries are registered `pytest.xfail`s.
- the cases suite: 207 passed.

**W‴** (`W4b2j_W3.json`, 662 s): 80 chunks, all at rung 0, no flag, no native failure, 366 accepted host steps. M40
reconciles on 3,040 of 3,040 entries. M43 passes on 80 of 80 chunks: each recorded path starts and ends on the booked storage
bit for bit, with 21 samples per chunk and no truncated substep.

**The registered gate fails** on the `coupled.npz` comparison, on `m40_booked` and `m40_proposal` only. The 271 iterate
records and iterates.json's header, the checkpoints c0001–c0081, every native deck and press.00001, and the 58 other keys
are bit-equal to W″'s.

**The cause is my registration error.** `a3546f7`, the W4b-2i review's fix committed before this registration, redefined
`n_cap_att` to count the truncated cap-bound attempts too. W″'s archive carries the old definition, and §3.1 still required
the two arrays to be bit-equal.

**The read-only diagnosis:**
- only `n_cap_att` differs: on 2,223 of 3,020 finite booked entries and 498 of 654 proposal entries;
- W‴ − W″ is 0 or +1 everywhere, never above the entry's own n_trunc + n_fail;
- every other M40 field is bit-equal, the NaN patterns are equal, and `m40_other` and `m40_names` are equal.

**Under §8-2** (`W4b2j_W3_dev2.json`), W‴'s identity exempts `n_cap_att` only within [0, n_trunc + n_fail], and every other
field and key stays bit-equal. W‴ passes. So W‴ is W″ bit for bit in every number that the coupled run computes. The
launches, the meters and the readings read this gate.

*Review 2026-10-30:* §8-2 is an amendment made after the gate failed. It does not make the original gate pass, and P2
stays a miss. "W‴ is W″ bit for bit in every number that the coupled run computes" is too broad: it holds for the dynamical
state and every compared quantity, with the diagnostic field and the timing fields exempt. The supplement shows a stronger
signature than 8-2's bound: W‴ − W″ in `n_cap_att` equals W‴'s n_trunc on every finite entry, and n_fail is 0 everywhere
(§9.1).

## 3. J

### 3.1 Acceptance, steps and costs

J reached t_b and passed A1, A2 and A4–A9 (accepted). All 80 host runs were at rung 0, with no flag and no native failure.
M40 reconciles on 3,040 of 3,040 entries, M43 passes on 80 of 80 chunks, and the meter passes M-I1 and M-I2 on every
chunk.

| run | wall (s, alone) | accepted host steps | evaluations | native steps | host Newton its | wet / dry sub-model steps |
|---|---:|---:|---:|---:|---:|---:|
| W‴ | 662 | 366 | 271 | 1,248 | 3,507 | 97,546 / 97,546 |
| J | 1,066 | 673 | 271 | 2,291 | 5,659 | 194,806 / 194,807 |
| J2 | 1,706 | 1,360 | 271 | 4,619 | 9,734 | 389,346 / 389,346 |

J's accepted host steps equal N's (673) and its sub-model steps equal R's. The walls ran one at a time on battery: they are
comparable with each other, not with W4b-2i's concurrent walls.

### 3.2 The OBS items (J against W‴, b = τ/9)

1,640 comparable items, all within budget. The largest is 0.0976 τ = 0.879 b (depth, row 18, 0.167 d). 352 items are above
0.01 τ, 42 above b/2, none above b. The largest items are the depth rows 11–18 at 0.167 d (0.093–0.098 τ). These are the
items where N moved most in W4b-2i.

### 3.3 The interaction (§3.3; reported)

On the 1,640 items that J, R, N and Q all read:
- max |ι| = 0.0095 τ = 0.086 b (depth, row 2, t_b); no item has |ι| > b/3;
- on J's largest items, d_J equals the separate arms' sum to within 0.0001 τ. Example: depth row 18 at 0.167 d, d_J
  −0.0976 τ, against R −0.0001, N −0.1001 and Q +0.0026.

ι is a finite interaction diagnostic, not a decomposition.

### 3.4 The located events (§3.4)

- **The dense grids:** W‴ 1,600 substeps (chunk/20), J 3,200 (chunk/40). No excursion inside a chunk on W‴, J or J2: every
  located crossing lies inside its chunk-end bracket. The chunk-end brackets recomputed from `V_seg` equal J's archived
  contract bracket.
  - *Review 2026-10-30:* "no excursion" is about the first events only. The supplement's transition scan finds no chunk on
    W‴, J or J2 whose sampled path crosses a threshold twice (§9.2).
- **J against W‴:** 57 events both observed, 23 jointly censored, as in W4b-2i. All 57 located pairs read "within the
  bracket-based budget". The widths are at most 0.19 b (median 0.04 b), and |t_J − t_W‴| is at most 0.064 b. Each
  difference is 0 (14 pairs) or one or two of J's dense steps (43), never more than one of W‴'s: at most 0.75 min.
- **The chunk-end reading of the same pairs** (continuity): 42 within, 15 unresolved. These are W4b-2i's numbers, and the
  same 15 items.
- **The 15 named items** (E1 depletion rows 0–2, E2 depletion rows 0–11): all within budget on the located brackets.
  Their bounds lie within [−0.13, +0.19] b.

## 4. J2

**The trigger fired:** J's largest comparable e/b is 0.879 > 1/2. J2 reached t_b, accepted, with all 80 runs at rung 0, no
flag, no native failure, and M40, M43, M-I1 and M-I2 passing.

**J2 against W‴: "within budget except 22 items".**
- The largest is 0.1365 τ = 1.228 b (depth, row 18, 0.167 d). 507 items are above 0.01 τ, 42 above b/2, and 22 above b.
- The 22: the depth rows 0–18 and the depth mean at 0.167 d (0.121–0.137 τ), and (iv) out and (iv) net at 0.208 d
  (0.121 τ). 21 of them are named items.
- The events: all 57 located pairs are within budget, the 15 named included. No event's censoring state differs.

**"Settled at J": not settled.**
- |J2 − J| exceeds b/3 on 8 items: depth rows 11–18 at 0.167 d, at most 0.349 b.
- The next largest are (iv) out and (iv) net at 0.208 d (0.313 b) and V_F row 18 at 0.167 d (0.277 b). 65 items exceed b/6.
- The median of |J2 − J| / |J − W′| on the 306 items where |J − W′| > b/10 is 0.40 (reported).
- The located event pairs J2–J are all within b/3.

J2 moves the same items in the same direction as J, by about 0.4 of J's step. No extrapolation is read: this is one
further finite refinement.

*Review 2026-10-30:* false as a general statement. The storm-time depth rows continue in J's direction, but the successive
increments reverse sign on 269 of the 1,576 items where both are nonzero, and on 127 of the 306 ratio-selected items. The
ratio 0.40 is a summary of magnitudes and hides those reversals. J2's chunk-end reading of the same events leaves 16
unresolved: the 15 and E2 onset row 12. The located reading resolves all 16. The J2–J pairs at b/3 are descriptive: 15 of
them are wider than b/12, so they could not pass §3.4's resolution check at that budget (§9.2).

## 5. What it feeds (each Arik's call; prereg §5)

*Review 2026-10-30: replaced by §9.6.*

**The outcome.** §5's row is "J2 'not settled' → the inner error at J's level is material against b/3; the coupling
package uses J2's controls, or a further inner package". Beside it, J2 against W′ exceeds b on 22 items. So a comparison run
at W′'s inner settings carries up to 1.23 b of inner-integration difference on the storm-time depth rows.

**The options, each its own registration:**
1. **The coupling package at J2's physical controls:** ΔK/256 radial cap, rnd(ΔK/16) host cap, ΔK/80 network step, with the
   fine-schedule inner check. J2 costs 1,706 s on K_fo, and a half schedule doubles that. *(Review 2026-10-30: the doubling
   is an unsupported estimate; with common physical inner controls the inner work need not double.)*
2. **A bounded inner package first, to find which integrator carries J → J2** (on J's largest items it was the host step) and
   whether it settles. For example, the host cap alone at rnd(chunk/16) and rnd(chunk/32), with J's other settings. If the
   host step carries it, the coupling package needs only that control refined, at a lower cost.
3. **Codex review of this landed package first** (recommended before either). The registration error of §2 and deviation
   8-2 are its main points to check.

The coupling package's requirements of prereg §5 stand: common physical inner controls, the fine-schedule inner check,
restart-only defined, successive schedules, one host tolerance, and M43 on every arm. The located events resolved the 15
timings here, so M43 is ready for that use.

Unchanged: no physical construction change, no claim of better physics, no adoption.

## 6. The predictions (`W4b2j_gates.json`; prereg §3.7)

| | claim | result |
|---|---|---|
| P1 | B passes on its first reading | hit |
| P2 | W‴ passes §3.1 | **miss** (the registered gate fails; §2) |
| P3 | J reaches t_b, accepted, with no flag and no rung-2 run | hit |
| P4 | J reads "within budget" on the OBS items | hit (max 0.879 b) |
| P5 | max \|ι\| ≤ b/3 | hit (0.086 b) |
| P6 | J2's trigger fires | hit |
| P7 | J2 reads "not settled" | hit (0.349 b on 8 items) |
| P8 | every both-observed located pair J–W‴ decides | hit (57 of 57) |
| P9 | the 15 items of F6 read within the bracket-based budget | hit (15 of 15) |
| P10 | no excursion inside a chunk on W‴ or J | hit |

- P3–P10 are scored under §8-2's gate. The summary records both gates: registered False, read True.
  - *Review 2026-10-30:* P3–P10 are conditional on that post-failure amendment. They are not evidence that the original
    protocol passed. P7 scores the numerical outcome only; its host-step explanation is untested, because J2 changes three
    controls.
- P4 and P5 are not independent: with small interactions, J tracks the surrogate (F3: 0.879 b, exactly J's maximum).
- P7's reasoning predicted about 0.45 b (first order in the host step). The observed 0.35 b and the 0.40 ratio sit below
  first order. That is a description, not a fitted order.
  - *Review 2026-10-30:* "below first order" → "below the stated first-order heuristic". W′ → J is not a uniform twofold
    host refinement, and three controls change together, so these ratios do not measure an order of convergence.
- P2 and P10 are mostly instrumentation checks. The informative hits are P4, P5, P7 and P9.

## 7. Errors of mine in this package

- **The registration's identity rule (§2).** I wrote §3.1 a few hours after committing the `n_cap_att` fix myself, and
  still required W‴'s M40 arrays to be bit-equal to W″'s. U6 tested the comparator only on synthetic arrays that were equal
  on both sides. The registered gate failed (P2 miss), and deviation 8-2 was needed. Lesson: before an identity against an
  older archive is registered, list every definition change since that archive and exempt or justify each one.
- **Four errors in my tests,** all found before the tests-first commit `e3b8cfc`:
  - U5 expected W‴'s radial cap as None (it is W″'s explicit 1/64);
  - U7 and U9 wrote a run's JSON where the write-once guard then refused the run first;
  - U8 miscounted the ratio case;
  - U4 had an unclear helper.
- **Two omissions in my first driver draft,** both fixed before the code commit `b657684`. The chunk-end continuity reading
  of §3.4 was missing, and W‴'s located-versus-chunk-end report used the dense step for the chunk-end side.
- *Review 2026-10-30:* the review names more (§9.7).

## 8. Sources

- Stage JSONs and logs: `~/parflow-runs/w4b2j/` (`stage_<x>.log`, `stage_<x>.out`; `stage_J_refused_gate.out` is J's refusal
  behind the registered gate).
- The readers: `parflow/cases/w4b2j.py`:
  - the gate and identity: `w3_gate`, `same_identity` (with `m40_free` under §8-2), `_m40_free_eq`, `stage_W3g`;
  - M43 and the events: `m43_check`, `dense_series`, `excursions`, `located_pair`, `located_events`;
  - the readings: `run_reading`, `interaction`, `j2_trigger`, `settled`, `score_predictions`.

  W4b-2i's and W4b-2v's readers are used by import, unchanged.
- The construction: `network/pids_network/sidecar/coupler.py` (`network_record`, `m43_arrays`; the booked solve kept at the
  booking line); `parflow/cases/w4b_ladder.py` (`run_coupled(network_record=)`, `coupler_for(network_record=)`).

## 9. Codex review integration (2026-10-30)

**The review** (`W4b-2j_critical_review__2026-10-30.md`, at `6eeec42`, untracked) recommends **accept with corrections**.
It reproduced every landed reading:
- W‴'s failed and amended gates;
- both runs' 3,600 OBS records, categories and package readings, the interaction, the trigger and "not settled";
- the located and chunk-end events and the 15 named items;
- the meters on all 160 chunks, and the ten prediction scores.

No run needs repeating. None of its counterexamples occurs in the landed archives. I reproduced each archive diagnostic
that this section cites, and I reject no finding.

**What this integration adds:**
- tests U11–U18 first (`d955138`), then the code (`001f23c`);
- `w4b2j.py --stage review` → `~/parflow-runs/w4b2j/W4b2j_review.json`. It is archive only, post hoc, and gates nothing;
- `test_w4b2j.py`: 18 passed. No shared code changed, so the suites were not rerun.

No reading, category or prediction changed. The landed JSONs are unchanged.

| review § | finding | reproduced | disposition |
|---|---|---|---|
| §1 | 8-2 is defensible but post-failure; its bound is necessary, not the exact signature; +0.5 passed | yes | kept as a post-failure amendment; whole counts required (U15); the exact signature in the supplement (§9.1) |
| §2 | "same direction" false in general; "is N's" → "dominated by N"; finite sensitivity, not error; "below first order" | yes (269 / 1,576; 127 / 306) | narrowed in place |
| §3 | M43 records the booked solve; the summary schema gains `network_record`; "bit for bit in every number" too broad | yes | narrowed in place; U16 tests every sample |
| §4 | the located events time the sampled model path, not physical crossings; J2 chunk-end leaves 16; J2–J at b/3 descriptive (15 wider than b/12) | yes | narrowed in place (§9.2) |
| §5 | b/4 exempted "resolved beyond"; endpoint-only M43 check; a stopped run crashes; a first-sample onset gives a negative interval; the excursion check's scope | yes | fixed (U11–U14); the landed readings unchanged on re-read (§9.2) |
| §6 | test gaps: whole path, terminal checkpoint, corrections, unequal grids, schema compatibility, U10's scope | yes | U12, U15–U17; U10's scope stated (§9.4) |
| §7 | P3–P10 conditional on 8-2; P7's host explanation untested | — | labelled in place |
| §8 | conduct consistent; the launcher's stop is session evidence; the "doubles" cost unsupported | — | labelled in place |
| §9 | a bounded host-step package next, with the residual comparison and a joint confirmation rule | — | §9.6 |

### 9.1 Deviation 8-2 (review §1)

8-2 stays as registered: an amendment after the gate failed, with P2 a miss. Two changes:
- **The exemption now takes whole counts.** It also requires equal finite and NaN patterns (`_m40_free_eq`, U15). A +0.5
  or an inf no longer passes. A failed truncated cap-bound attempt (n_trunc 0, n_fail 1, +1) still passes, as it must.
- **The exact signature,** read in the supplement: W‴ − W″ in `n_cap_att` equals W‴'s own n_trunc on every finite entry
  (3,020 booked, 654 proposal), and n_fail is 0 everywhere. The tightened comparison passes on the landed archive.

The cleanest control would have been a fresh run of W″'s configuration with the fixed code. The review does not require it,
and I do not add one.

### 9.2 The event reader (review §4, §5)

**Fixes,** each re-read on the landed archives in `W4b2j_review.json`:
- **The b/4 rule** now applies to every reading, "resolved beyond budget" included (U11). On the re-read no landed event
  reading changes: J and J2 both 57 within, 23 jointly censored.
- **The whole-path M43 check** (U12) covers the columns, finite samples, increasing times, and even substeps within 1e-9,
  with the last in (0, h]. W‴, J and J2 pass on all 80 chunks, with no extra step.
- **A stopped run** now reads its events as not read instead of crashing. An onset at the first sample reads "initial
  sample", with no negative interval (U13). Neither occurs in the landed runs.
- **The transition scan** reports any chunk whose sampled path crosses a threshold twice or more (U14). It finds none on W‴,
  J or J2.

**Continuity and the reduced budget:**
- J2's chunk-end reading has 41 within and 16 unresolved: the 15 and E2 onset row 12.
- J2 − J at b/3 with the resolution check on: 42 within, 15 "unresolved (localization)"; the widest is 0.288 of b/3.

### 9.3 Claims narrowed in place (marked "Review 2026-10-30", the original wording kept)

- §0: finite sensitivity, not error; the located events are the sampled model path; "is N's" → "dominated by N".
- §1: the stopped launcher is session evidence.
- §2: both skips are xfails; 8-2 a post-failure amendment; "bit for bit in every number" narrowed.
- §3.4: "no excursion" means the first events; the transition scan.
- §4: "same direction" false in general; J2's chunk-end continuity; J2–J at b/3 descriptive.
- §5: the "doubles" cost; §5 replaced by §9.6.
- §6: P3–P10 conditional on 8-2; P7's explanation untested; "below the stated first-order heuristic".

### 9.4 Tests (review §6)

Written before the code (`d955138`):
- **U11**: a wide "resolved beyond" pair.
- **U12**: the whole-path M43 check.
- **U13**: a stopped run, and a first-sample onset.
- **U14**: an excursion after the first event.
- **U15**: whole counts; a failed truncated attempt; old and new `march_fields` differing by the cap-bound truncations.
- **U16**: every M43 sample is the last network solve of its chunk, on halved and corrected chunks; the terminal
  checkpoint's time and storage.
- **U17**: each run's own dense step on unequal grids.
- **U18**: the successive signs.

U16 and U17 passed before the code: they cover paths that were already correct. U18 had one datum of mine wrong, corrected
in `001f23c`. U10 covers the comparator, the immutable re-read and `_w3_passed`. Stage E reads EJ's stored gate; U10 does
not drive E itself.

### 9.5 Conduct (review §8)

The chronology supports the order: the deviation, its test, its code, the re-read, then J. The battery snapshots support
the launch conduct. They are not continuous monitoring. The stopped AC launcher rests on the session log, which is outside
the archive.

### 9.6 Next (the review's §9; replaces §5; each Arik's call)

**A bounded host-step package next** (registered separately as W4b-2h). Its outline:
1. **Freeze the schema and check the identities first.** Fix the readers first (done here). Before registering, check every
   intended identity against the actual source archives, and list every definition change since each archive.
2. **The arms.** Two host-only arms on K_fo at J's other settings (radial 1/128, 40 network substeps): host caps rnd(ΔK/16)
   and rnd(ΔK/32). Tolerance, interface loop, construction, forcing, schedule and initial condition stay fixed, with M40,
   M43, meters and terminal checkpoints.
3. **The comparisons.**
   - H16 − J: the host cap at J's other settings.
   - J2 − H16: the radial and network refinement at the same host cap.
   - H32 − H16: the next host level.

   Report signed vectors and locations, never ratios as causal fractions.
4. **A full-trajectory decision.** Score all 1,640 comparable items, the closures and the events. Carry the 8 settlement
   failures, the 22 J2 exceptions and the 15 named depletions forward by name.
5. **No cheaper combination inferred from separate small differences.** Register the residual budget, the candidate rule,
   the joint confirmation at the candidate, and the stopping rule before any run.
6. **Event settlement stays honest about resolution.** Either the comparison stays descriptive, or the resolution is
   registered and verified in advance.

The coupling package's requirements stand (W4b-2i record §9.6; this prereg §5). The alternative also stays open: the coupling
package with J2 as an unqualified working candidate, with the fine-schedule inner check deciding.

### 9.7 My errors (named by the review)

- **The b/4 exemption.** I let "resolved beyond budget" bypass the registered resolution check, and I did not register the
  exception.
- **An endpoint-only M43 check**, presented as validating the event grid.
- **A reader that crashes on a stopped run,** and a negative interval at a first sample.
- **An exemption comparator that took fractional counts.**
- **Wording:**
  - "same direction" stated generally;
  - "is N's";
  - "below first order";
  - "bit for bit in every number";
  - "the events decide" without the sampled-path limit;
  - "doubles" as a cost;
  - "the registered skip and xfail".
- **U18's datum,** found while writing the code.
