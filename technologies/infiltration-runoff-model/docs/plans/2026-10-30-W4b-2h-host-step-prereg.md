# W4b-2h pre-registration — the host step at the joint arm's other settings

**Date:** 2026-10-30, registered before any build or run.

**Parent:** the W4b-2j record (`validation/sanity/W4b-2j_joint_inner_arm__2026-10-30.md`), §9.6, and Codex's review of
the landed W4b-2j package (`validation/sanity/W4b-2j_critical_review__2026-10-30.md`, untracked), §9.

**Registered on Arik's** "proceed" (2026-10-30), after my recommendation: integrate the review, then this registration.
The build waits for Arik's call: build as registered, or a Codex prereg review first. **[2026-10-30: Arik chose the Codex
review, then "amend and build" (§9).]**

**Status:** FINAL when committed. Deviations go in §8 before the affected gate or reading is evaluated. **Amended
2026-10-30 before the build on the Codex review of the registration** (`validation/sanity/W4b-2h_prereg_critical_review__2026-10-30.md`,
untracked; §9). Where §9 and §0–§7 differ, §9 governs.

**Landed 2026-11-02** (`validation/sanity/W4b-2h_host_step__2026-11-02.md`). H16 is accepted and reads "within budget except
22 items" (exactly J2's 22), with every event record within. H32 reaches t_b but is not accepted (A6: the host domain residual
−0.75 → −2.74 L against 0.667 L). So "host settled at /16" is incomplete, the candidate rule reads "incomplete (screen)", and K
was not run. "Radial and network small at /16" passes (J2 − H16 ≤ 0.240 b). On the 8 settlement rows, H16 − J carries J → J2
(−0.34 to −0.36 b). P1, P4, P5 hit; P2, P3 miss; P6–P9 not scoreable. All launches on battery under §8-1. A post-hoc
diagnosis (archive only) localises H32's residual to host steps that stopped after one nonlinear iteration (untested).

**Codex review of the landed package integrated 2026-11-02** (record §9). The readings and the scores stand. H32's A6
failure is a genuine conservation failure of the archived solution: the full residual (with specific storage) equals A6's
domain residual at every endpoint. Every accepted step met KINSOL's stopping test (the maximum norm; the printed `fnorm` is
the L2 norm), and H32's one-iteration steps carry 99.7 % of its residual; the mechanism stays untested. Two event-reader
gaps and the diagnostic parsers are fixed, with no landed reading changed. §9-9's next steps are replaced by record §9.7: a
bounded host-tolerance package (W4b-2k).

**Label.** W4b-2h ("the host step").

**The questions.** W4b-2j's J (radial 1/128, host cap rnd(ΔK/8), 40 network substeps) is within budget against W′. One
further joint refinement, J2 (1/256, rnd(ΔK/16), 80), moves 8 depth rows by more than b/3, so J is "not settled". J's
largest response is dominated by the host-step arm. J2 changes all three controls at once, so:
1. How much of J → J2 does the host cap carry, and how much the radial and network refinements together?
2. Does the host step settle at rnd(ΔK/16)?
3. Which inner setting is the candidate for the coupling package, and does one further joint refinement confirm it?

| run | the settings (radial, host cap, network substeps) | the comparison it makes |
|---|---|---|
| H16 | 1/128, rnd(ΔK/16), 40 | H16 − J: the host cap /8 → /16 at J's other settings; J2 − H16: the radial and network refinement at host /16 |
| H32 | 1/128, rnd(ΔK/32), 40 | H32 − H16: the next host level |
| K (conditional, §3.4) | the candidate with all three refined once more | K − candidate: the joint confirmation |

**No new construction.** Every run is W4b-2j's `_arm_run` construction (W″ with M40 and M43 on) with its registered
settings. The candidate stays a candidate. No W4b-2j, W4b-2i or earlier gate, reading or prediction is re-read.

**Archive:** `~/parflow-runs/w4b2h/` (fresh). Read only:
- `~/parflow-runs/w4b2j/`: `W3/`, `J/`, `J2/`, `W4b2j_*.json` (the base and the comparators);
- `~/parflow-runs/w4b2i/`, `~/parflow-runs/w4b2v/`, `~/parflow-runs/w4b2q/`, `~/parflow-runs/w4b2s/` through W4b-2j's readers
  (W′'s values and meter, τ, the events).

Units: τ is W4b-2q's comparison tolerance; b = τ/9 per OBS item, τ/3 per event; times in d.

**Not in this package:** the coupling interval; a restart arm; a fine schedule; the host tolerance (×0.01 stays); any
physics; a second confirmation arm; an extrapolation.

## 0. Facts read at registration (NOT predictions)

- **F1. The run path is unchanged since J and J2 ran.** `git diff cf01aa8 <this commit>` on `network/pids_network/`,
  `parflow/cases/w4b_ladder.py`, `w4b2i.py` and `w4b2v.py` is empty. In `w4b2j.py` only readers changed (`001f23c`:
  `m43_check`, `located_bracket`, `transitions`, `located_pair`, `located_events`, `successive_signs`, `_m40_free_eq`,
  `_located_run`, `stage_review`); `_arm_run`, `_arm_record` and `_finish` are unchanged. So J's and J2's archives are valid
  comparators for runs at this code. **No archive identity is registered.** If any shared or run-path code changes before a
  run, a deviation is logged, and an identity run of J (bit-equal on every file) is added before any comparison. **[Replaced 2026-10-30, §9-6: no rerun can be
bit-equal on every file; F1 and F2 narrowed.]**
- **F2. The definitions since the comparators were written.** M40's `n_cap_att` (redefined at `a3546f7`) is the same in J,
  J2 and these runs. M43 and every M40 field are unchanged since `b657684`.
- **F3. The host clock** (W4b-2i's failure-free clock on K_fo's 80 chunks): rnd(ΔK/8) 673 steps, rnd(ΔK/16) 1,360,
  rnd(ΔK/32) 2,737, rnd(ΔK/64) 5,251. The smallest caps are 2.17e-4, 1.08e-4, 5.40e-5 and 2.70e-5 d. J's and J2's accepted
  steps equal the clock (673, 1,360).
- **F4. What is carried forward by name** (W4b-2j record §3–§4):
  - the 8 settlement failures: depth rows 11–18 at 0.167 d (|J2 − J| 0.341–0.349 b) **[corrected 2026-10-30, §9-6: 0.334–0.349 b]**;
  - the 22 J2 exceptions: depth rows 0–18 and the depth mean at 0.167 d, and (iv) out and (iv) net at 0.208 d;
  - the 15 named depletions: E1 depletion rows 0–2 and E2 depletion rows 0–11.
- **F5. The sizes.** J − W′ reaches 0.879 b and J2 − W′ 1.228 b, both on depth row 18 at 0.167 d. J2 − J reaches 0.349 b. The
  successive increments reverse sign on 269 of 1,576 items (W4b2j_review.json).
- **F6. Costs, run alone on battery:** J 1,066 s, J2 1,706 s, the meters 30–45 s.

## 1. Stages and order

B (tests first, then code, then the tests) → H16 and H32 concurrently → their meters → E1 (the comparisons, the
settlement readings, the candidate) → K and its meter, if E1 names a candidate → E (K's reading) → summary → the record.

- Each run directory is fresh, and a JSON once written is not rewritten.
- `pmset -g batt` is read before every launch, the meters and B included. A launch on battery needs `--battery-deviation`
  naming its §8 entry, logged before the launch. Long stages run under `caffeinate -s -i`.

## 2. The runs, the driver and B

- **H16, H32:** W4b-2j's `_arm_record` for J with `host_max_step_frac` 1/16 or 1/32. No other argument differs from J's.
- **K:** the candidate's settings with the radial fraction halved, the host cap fraction halved and the network substeps
  doubled (§3.4).
- **The meters:** H1's meter on each run's accepted chunks (W4b-2j's `stage_M`).
- **The driver** `parflow/cases/w4b2h.py` reuses W4b-2j's run construction and readers by import, unchanged.
- **The tests** `network/tests/test_w4b2h.py` are written before the code **[replaced 2026-10-30 by §9-7's U1–U8]**:
  - **U1** the runs' arguments: J's with exactly the registered changes, for H16, H32 and K in each case of §3.4;
  - **U2** the settlement readings, the candidate rule, K's settings and the stopping rule;
  - **U3** the signed comparisons, their split J2 − J = (H16 − J) + (J2 − H16), and the carried items by name;
  - **U4** event readability depends on each run's strict M43 check;
  - **U5** the order (no K without E1's candidate; no E1 without both meters);
  - **U6** the power gate at every launch, and `main` forwarding the deviation.
- **B** runs `test_w4b2h.py` and `test_w4b2j.py`. If the build changes shared code, B also runs the network and cases suites,
  and F1's identity run is added.

## 3. Gates and readings

### 3.1 Each run's acceptance **[amended 2026-10-30, §9-3]**

As W4b-2j §3.2: A1–A10 with the rung rule, M40's reconciliation and the strict M43 check (W4b-2j's `m43_check` at
`001f23c`), each reported in the A record. **A run's located events are read only if its strict M43 check passes.**
Otherwise its events read "not read (M43)".

### 3.2 Each run against W‴ (reported)

H16, H32 and K against W‴ on all 1,640 comparable items, the closures and the located events: W4b-2j's `run_reading`, with
the b/4 resolution rule on every event pair. The 22 J2 exceptions and the 15 named depletions are listed by name.

### 3.3 The signed comparisons (reported; gating nothing) **[amended 2026-10-30, §9-4]**

On every comparable item that both runs read:
- d_h1 = H16 − J;
- d_rn = J2 − H16;
- d_h2 = H32 − H16.

For each comparison: the largest |d|/b and its item; the counts above b/6 and b/3; and the 8 settlement rows by name. On
those rows, the split J2 − J = d_h1 + d_rn (an identity of the archives) is reported. That is a path split with the host
step first; it is not a causal decomposition, and no ratio is read as a fraction of error.

### 3.4 The settlement readings, the candidate and the confirmation (registered) **[amended 2026-10-30, §9-1, §9-2, §9-5]**

- **"Host settled at /16":** |H32 − H16| ≤ b/3 on every comparable item both read.
- **"Radial and network small at /16":** |J2 − H16| ≤ b/3 on every comparable item both read.
- **The candidate C:**

  | host settled at /16 | radial and network small | C | K |
  |---|---|---|---|
  | yes | yes | H16 (1/128, /16, 40) | (1/256, /32, 80) |
  | no | yes | H32 (1/128, /32, 40) | (1/256, /64, 80) |
  | yes | no | J2 (1/256, /16, 80) | (1/512, /32, 160) |
  | no | no | none | not run |

- **The confirmation:** K reaches t_b accepted, and |K − C| ≤ b/3 on every comparable item both read: "confirmed at C".
  Otherwise "not confirmed at C".
- **The stopping rule:** at most one K. If no candidate exists, or K does not confirm, the package ends with that reading.
  No further arm is run in this package.
- **The events in the settlement comparisons** (H32–H16, J2–H16, K–C, at b/3) are descriptive: paired brackets with the
  resolution check on, the "unresolved (localization)" pairs counted. They do not enter the readings above.

A confirmation is a finite check of one further refinement at one schedule. It is not convergence, and it does not
qualify C on another schedule.

### 3.5 The package reading

One line per part: H16, H32 and K against W‴; "host settled at /16" or not; "radial and network small at /16" or not;
the candidate; "confirmed at C", "not confirmed at C", or "no candidate".

### 3.6 Predictions (registered; separate from the readings) **[amended 2026-10-30, §9-8]**

- **P1.** B passes on its first reading (high).
- **P2.** H16 and H32 reach t_b, accepted, with no flag and no rung-2 run, and pass M40 and the strict M43 check
  (moderate–high).
- **P3.** H16's and H32's accepted host steps equal the clock: 1,360 and 2,737 (moderate).
- **P4.** On the 8 settlement rows, |J2 − H16| ≤ b/6: the host cap carries most of J → J2 there (moderate).
- **P5.** "Radial and network small at /16" (moderate).
- **P6.** "Host settled at /16" (moderate). Reasoning: if the host carries about 0.3 b of J → J2 on the depth rows, and the
  next host halving moves them by 0.4–0.5 of that, |H32 − H16| ≈ 0.12–0.17 b.
- **P7.** C = H16, and K confirms it (low–moderate).
- **P8.** H32 against W‴ reads "within budget except" at least one item (moderate–high).
- **P9.** Every both-observed located pair H16–W‴ and H32–W‴ is within its bracket-based budget (moderate–high).

P5 and P6 together give P7's candidate. P3 and P9 are mostly instrumentation checks. A miss stays a miss.

## 4. Costs, wall caps, conduct **[amended 2026-10-30, §9-10]**

- H16 and H32 concurrently, about 35–45 min; the meters about 1 min each; K about 40–75 min, depending on the case. Soft
  wall caps: H16 120 min, H32 180 min, K 240 min.
- The walls are concurrent and not comparable with W4b-2j's solo walls.
- Power, caffeinate and deviations: §1.

## 5. What comes out, and the decisions it feeds (each Arik's call) **[replaced 2026-10-30 by §9-9]**

| outcome | next |
|---|---|
| confirmed at C | the coupling package at C's physical controls (ΔK/radial, rnd(ΔK·host), ΔK/substeps on the common coarse intervals), with its fine-schedule inner check |
| not confirmed at C | the inner settings are not settled at this schedule's resolution: a further inner package, or the coupling package with C as an unqualified working candidate and its fine-schedule inner check deciding |
| no candidate | both the host and the radial/network parts move items by more than b/3 at the next level: a further inner package |

The coupling package's requirements stand (W4b-2i record §9.6; W4b-2j prereg §5; W4b-2j record §9.6).

Unchanged: no physical construction change, no claim of better physics, no adoption.

## 6. Not done here

The coupling interval; a restart arm; a fine schedule; the host tolerance; a second confirmation; any physics.

## 7. Open questions this registration does not answer

- Whether the candidate holds on a finer schedule (the coupling package's inner check).
- Why the successive increments reverse sign on about 17 % of the items.

## 8. Deviations

**8-1 (logged 2026-10-30 16:11 EDT, before B and before any native run): the launches start on battery.** On Arik's "start on battery
now" (2026-10-30), after I reported that the Mac was on battery, that the launcher was waiting for AC, and offered this
deviation. `pmset -g batt` at logging: `Now drawing from 'Battery Power' -InternalBattery-0 (id=7209059)	99%; discharging; 19:43 remaining present: true`. The AC-waiting launcher was stopped before it launched anything
(`~/parflow-runs/w4b2h/` empty).
- **Scope.** This package's launches in §1's order (as amended §9): B, H16 and H32, their meters, and K and its meter if
  E1 names a candidate. Each runs with `--battery-deviation 8-1`, and the launcher does not wait for AC. A stage that
  starts on AC runs on AC. W4b-2j's 8-1 is not extended; this entry is W4b-2h's own (§9-10).
- **The record.** The driver reads `pmset -g batt` before and after every launch and stores both in the stage's JSON, with
  the deviation and the provenance (§9-6). The power at each launch is reported in the record.
- **The effect on the readings: none expected, and none is claimed from it.** The power source enters no deck, input or
  setting. `caffeinate -s` has no effect on battery, but `-i` still holds off idle sleep. A sleep pauses the processes, and
  `perf_counter` excludes it, so a pause changes elapsed time only. The walls are concurrent (§4) and become less comparable
  still. The runs are compared with J and J2, which also ran on battery (W4b-2j 8-1).
- **Risk.** About 1–2 h of runs, H16 and H32 concurrently, at the charge above. A low-battery sleep pauses the runs; it does
  not change a value. A run stopped by its wall cap is incomplete evidence (§9-1, §9-10), not a numerical result.

## 9. Amendments before the build (the Codex prereg review, 2026-10-30)

Codex reviewed this registration at `df6307c` (`validation/sanity/W4b-2h_prereg_critical_review__2026-10-30.md`,
untracked). Its recommendation: "Amend first. Keep H16 and H32. The experiment does not need a wholesale redesign, but the
present decision logic should not be built unchanged." Arik's call: "amend and build" (2026-10-30).

Reproduced on the read-only archives before this amendment (scratch scripts, not committed):
- The 8 settlement rows: `depth_mm` rows 11–18 at 0.166656 d, |J2 − J|/b = 0.333954, 0.337495, 0.340691, 0.343466,
  0.345764, 0.347542, 0.348782, 0.349493.
- W4b-2j's `settled` on J2's items with every endpoint after the first marked unread ("cap"): "settled at J" on 205 items
  (max 0.0369 b). With J2's 20 depth items at 0.166656 d set to NaN: "settled at J" on 1,640 items, 0 exceedances.
- J2's 22 OBS exceptions carry the item flag `named` on 21. `iv_net` (total, 0.20832 d) does not.
- J2 − J at b/3 with the resolution check: 42 within, 15 "unresolved (localization)", 23 not both observed. J paired with
  itself gives the same counts. The largest width is 0.288 of b/3 for J2 − J and 0.384 for J − J.

Nothing has been built or run.

### 9-1 Three states for every registered comparison (review §1)

The settlement readings and the confirmation used W4b-2j's rule "every comparable item both read". That rule passes on a
subset, and it passes NaN (the reproduction above). Replaced:

- Each registered comparison X − Y (H32 − H16, J2 − H16, K − C) reads one of three states.
  - **"incomplete"** when any one of these fails:
    1. X and Y each complete: ran; acceptance "accepted" (A1–A10 as W4b-2j §3.2, the meter included); reached t_b; no
       flagged chunk; no rung-2 chunk; all 8 endpoints read (`reads` all None).
    2. Each item list has unique keys (id, level, row, e). The keys marked comparable are exactly the registered set: the
       1,640 comparable keys of J's items in `W4b2j_EJ.json` (frozen; 1,800 keys in all).
    3. On every one of the 1,640 keys: both values read (W4b-2j's `_read`), both finite, and the budget b finite,
       positive and equal on both sides.
  - **"exceeds"** when complete and |X − Y| > b/3 on at least one key.
  - **"pass"** when complete and |X − Y| ≤ b/3 on every key.
- The values are unrounded. The largest |X − Y|/b, its key, and every key above b/3 are reported in every state. An
  incomplete comparison lists why.
- "Host settled at /16" is the state "pass" of H32 − H16. "Radial and network small at /16" is "pass" of J2 − H16.
  "Confirmed at C" is "pass" of K − C.
- An incomplete comparison never selects or confirms C. It is never read as a numerical failure.
- The archived J and J2 enter through the same rule: their acceptance, reads and items in `W4b2j_EJ.json` and
  `W4b2j_E.json`. Both are complete.

### 9-2 The candidate is provisional (review §2)

- §3.4's table stands, with one more row: if either screen is "incomplete", there is no candidate, K is not run, and the
  package reads "incomplete (screen)".
- Every C is a **provisional candidate**. "Confirmed at C" means only this: C passes one complete joint OBS refinement check
  (K − C) on K_fo's schedule. It does not show that the host, radial or network step is settled at C one at a time.
- What each row has not tested is stated with its reading:
  - C = H16: both screens start at H16. A pass of each does not guarantee the joint pass; K tests the joint.
  - C = H32: the radial and network smallness was tested at host /16, not /32. Host settlement at /32 was not tested.
  - C = J2: the host settlement was tested at radial 1/128 and 40 substeps, not at J2's settings.
  - Both screens exceed: this rule selects no candidate. That does not mean no setting is acceptable. The two screens can
    fail on different items.
- In the first row, K = (1/256, /32, 80) completes a rectangle with H16, H32 and J2. Three more signed reports come from
  runs that exist, gating nothing:
  - K − H32: the radial and network refinement at host /32;
  - K − J2: the host /16 → /32 at J2's radial and network settings;
  - K − H32 − J2 + H16: the rectangle's interaction, that is, how each finite change depends on the other's setting.
- No arm is added. At most one K: §3.4's stopping rule stands.

### 9-3 Separate outputs; events need strict M43 on both members (review §7)

For each run (H16, H32, K), its record keeps five parts apart:
1. acceptance and closures: A1–A10 with the rung rule (W4b-2j §3.2). The closures enter only through A4–A9 (A6's
   allowance is τ/3), never the b/3 screens;
2. M40's reconciliation (all 3,040 entries) and the strict M43 check (W4b-2j's `m43_check` at `001f23c`, all 80 chunks).
   Reported; they gate no OBS reading;
3. the OBS reading against W‴ (the OBS part of W4b-2j's `run_reading`, all 1,640 items);
4. the events against W‴ at the ordinary budget: all 80 event records, changed censoring, unread records, the
   both-observed pairs with the b/4 rule, and the 15 named depletions;
5. the descriptive event comparisons at b/3 (H32–H16, J2–H16, K–C), with the resolution check on.

- The located events of a pair are built only when the strict M43 check passes on **both** members. Otherwise the pair's
  events read "not read (M43)". W‴, J and J2 pass it (`W4b2j_review.json`), and are checked again at the read.
- A run's package line is its OBS reading plus its event status. An OBS pass with event exceptions, changed censoring or
  events not read carries that qualification. It is not presented as a full-trajectory pass.
- At b/3, the resolution check leaves 15 pairs unresolved even for J paired with itself (the reproduction above). So the
  b/3 event comparisons stay descriptive, and no event enters a settlement reading.

### 9-4 The signed comparisons on all items (review §3)

§3.3 stands, and:
- d_h1 = H16 − J, d_rn = J2 − H16 and d_h2 = H32 − H16 are stored signed on all 1,640 keys, each with its coverage (§9-1).
- The split J2 − J = d_h1 + d_rn is checked on every key that all three runs read (the residual is roundoff). It is reported
  on the 8 rows by name.
- Cancellation is reported: the count of keys where d_h1 and d_rn are both nonzero with opposite signs, and the count where
  |J2 − J| ≤ b/3 while |d_h1| or |d_rn| exceeds b/3.
- This is a split along one path, host first. It does not give the reverse path, separate radial and network parts, an
  error against a limit, or a trend under further refinement.

### 9-5 b/3 is a chosen screen (review §4)

b/3 = τ/27 per OBS item is a chosen screen on finite differences, carried from W4b-2j. It is not an error bound. A pass does
not bound the remaining integration error. "Settled" in this package means only the §9-1 state "pass". The threshold is not
relaxed after any reading.

### 9-6 The facts corrected; the carried sets as keys; the identity fallback replaced (review §5, §6)

- **F4 corrected.** The 8 settlement failures span 0.334–0.349 b (row 11 0.333954 … row 18 0.349493), not 0.341–0.349 b.
  My registration error: 0.341 had no source.
- **F1 and F2 narrowed.** The numerical construction, its evolution and the M40 and M43 record definitions are unchanged
  since J and J2 ran. The post-run validation changed: `m43_check` became strict at `001f23c`. W‴, J and J2 pass it
  (`W4b2j_review.json`).
- **The carried sets are frozen as keys** (in the driver; tested):
  - the 8 settlement failures: (`depth_mm`, `row`, 11 … 18, `0.166656`);
  - the 22 J2 exceptions: (`depth_mm`, `row`, 0 … 18, `0.166656`), (`depth_mm`, `mean`, None, `0.166656`),
    (`iv_out`, `total`, None, `0.20831999999999998`), (`iv_net`, `total`, None, `0.20831999999999998`). The item flag
    `named` does not select them (it marks 21 of the 22);
  - the 15 named depletions: `E1_depletion` rows 0–2, `E2_depletion` rows 0–11.
- **The identity fallback replaced.** "An identity run of J (bit-equal on every file)" cannot pass: wall times, power
  snapshots and native timing differ on every rerun. If numerical code or the run path changes before a run, a deviation is
  logged first. Then every archived comparator the change can affect (J and J2) gets a rerun and a same-schema numerical
  identity: the comparable key sets; every numerical array of `coupled.npz`, M40 and M43 included (the host ledger's wall_s
  exempt, as W4b-2v); the iterate records; the checkpoint sets and contents; the native decks and results (W4b-2v's and
  W4b-2i's comparators). The 8-2 `n_cap_att` exemption does not carry over: J, J2 and the new runs share one definition.
- **Provenance at every launch** (B, the runs, the meters): the git HEAD and the run path's status; the sha256 of
  `$PARFLOW_DIR/bin/parflow`; the Python, NumPy and pftools versions; the thread settings in the environment.

### 9-7 The driver's adapters and the tests (review §8)

The driver reuses W4b-2j's numerical construction (`_arm_run`, `_finish`) and its readers unchanged. The stage plumbing
that is hard-wired to J and J2 (`_arm_record`'s settings, `stage_M`'s arm list, `settled`'s value keys, `_as_v`'s names) is
adapted in `w4b2h.py`. `w4b2j.py` is not edited. The runs and the meters run as separate processes.

The tests, written before the code (they replace §2's U1–U6):
- **U1** the arguments that `run_coupled` receives for H16, H32 and K in each row equal the arguments J receives, apart from
  exactly the registered settings, the tag, the run directory, the wall cap and the log header; each record's name and
  archive destination.
- **U2** the three states (§9-1): "pass" and "exceeds" on complete inputs; "incomplete" on a missing key, a duplicate key, a
  changed comparable set, an unread item, NaN, a nonpositive or unequal b, a missing endpoint, a run not accepted, a flag,
  a rung-2 chunk; b/3 on unrounded values.
- **U3** the candidate table's four rows and the incomplete row; K = C with the radial and host fractions halved and the
  substeps doubled; the provisional wording.
- **U4** the signed comparisons, the split's identity, the cancellation counts, the rectangle reports in the first row, and
  the carried sets by exact key.
- **U5** strict M43 on both members before any located event, "not read (M43)" otherwise; all 80 event records reported at
  the ordinary budget.
- **U6** the order: no E1 without H16, H32 and their meters; no K without E1's candidate; a second K refused; an incomplete
  screen runs no K; no E without K's meter.
- **U7** the power gate at every launch, `main` forwarding the deviation, and the provenance record.
- **U8** the prediction scoring of §9-8, the not-scoreable cases included.

B runs `test_w4b2h.py` and `test_w4b2j.py`. If the build touches shared code, B also runs the network and cases suites
(§2 stands).

### 9-8 Predictions (amended before any run; the originals kept above) (review §9)

- **P1, P2, P3:** unchanged. P2 scores H16's and H32's completion, acceptance, flags, rungs, M40 (3,040 entries) and strict
  M43 (80 chunks) one by one. P3 also reports the per-chunk agreement of the printed step tables with the clock. **[Added at the build, before any
  run:]** P3 is scored only if both runs reach t_b; otherwise not scoreable (an incomplete run cannot be compared with the
  clock's 80-chunk totals). A run that does not reach t_b is a P2 miss.
- **P4:** the signed path contribution on the 8 rows, not a fraction of error. Scored only if H16 is complete and all 8 rows
  are read and finite on H16, J and J2; otherwise not scoreable.
- **P5, P6:** scored on the §9-1 states: "pass" a hit, "exceeds" a miss, "incomplete" not scoreable. P6 is speculative. Its
  reasoning assumes that the host carries about 0.3 b of J → J2 on the depth rows, and that the next host halving moves
  them by 0.4–0.5 of that. Neither is measured at these settings, and 0.4 is a joint ratio that includes reversals. The
  arithmetic is corrected: 0.3 b × (0.4–0.5) = 0.12–0.15 b, not 0.12–0.17 b. P6 covers every item, not only the depth rows.
- **P7:** its two parts are reported apart: C = H16, and K "confirmed at C". A hit if both hold. A miss if both screens are
  complete and C ≠ H16, or if K − C is complete and "exceeds". Not scoreable otherwise.
- **P8:** at least one comparable OBS item of H32 beyond b against W′ (OBS exceptions only; events do not count). Scored only
  if H32 is complete with all 1,640 items read; otherwise not scoreable.
- **P9:** for each of H16 and H32 against W‴: strict M43 passes on both members; all 80 event records are read; no
  censoring changes; every both-observed pair is within its bracket-based budget under the b/4 rule, the 15 named
  depletions among them. A hit if all hold for both runs. A miss if a pair is not within budget or a censoring state
  changes. Not scoreable if the events are not read.

### 9-9 §5 replaced: the outcomes and the next steps (each Arik's call) (review §11)

| outcome | what it supports |
|---|---|
| K − C "pass" (complete), the other diagnostics valid | the coupling registration at C: a provisional candidate supported by one finite K_fo check; the fine-schedule inner check is still required |
| K − C "exceeds" (complete) | this joint refinement exceeded the screen on the listed items; it does not name an integrator. A further inner package, or the coupling package with C as an explicitly unqualified working candidate, its fine-schedule inner check decisive |
| K or a screen "incomplete" | resolve the run, acceptance, meter or reader problem; no numerical conclusion |
| both screens "exceed" | no candidate selected by this rule; a separately registered inner package |
| an OBS pass with event exceptions, changed censoring or events not read | that limit carried with the reading; not a full-trajectory confirmation |

The physical controls at C, for the coupling package: the radial step cap = ΔK × the radial fraction; the host step cap =
rnd(ΔK × the host fraction); the network step = ΔK / the substeps; on the common coarse intervals. §5's "ΔK/radial" was
ambiguous.

The coupling package's requirements stay explicit at the hand-off (W4b-2i record §9.6; W4b-2j prereg §5; W4b-2j record
§9.6):
- the physical inner controls on the common coarse intervals;
- the rounding, forcing boundaries, starts, carries and truncations specified, and the realized histories archived;
- an inner check on the finest intended schedule;
- one host tolerance across the compared arms, with its sensitivity checked on the intended fine configuration;
- a restart diagnostic (host state, source integrals, pending transfers, bookkeeping) with matched restart boundaries;
- coarse → half and half → quarter for any trend claim;
- M43 on every arm, with validated event grids, the resolution rule and the censoring rules.

### 9-10 Costs and conduct (review §10)

- The costs and the soft caps stand (§4). They are estimates.
- A run that stops at its wall cap, or ends incomplete for any other reason, is incomplete evidence (§9-1). It is not read
  as a numerical non-settlement.
- H16 and H32 run as two separate processes.
- A launch on battery needs W4b-2h's own §8 entry, logged before the launch. W4b-2j's 8-1 does not extend to this package.
- Each run and meter records its launch and end power, its provenance (§9-6), any stop, and its costs.
