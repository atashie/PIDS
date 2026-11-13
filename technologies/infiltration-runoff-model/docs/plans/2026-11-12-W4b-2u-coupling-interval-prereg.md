# W4b-2u pre-registration — the coupling interval at C′, with C′'s inner steps held in physical time

**Date:** 2026-11-12, registered before any build or run.

**Parent:** the W4b-2z record (`validation/sanity/W4b-2z_joint_confirmation__2026-11-10.md`) §10 and §12.5–§12.6; Codex's landed
W4b-2z review (`validation/sanity/W4b-2z_critical_review__2026-11-11.md`, untracked) §4, §10 and §11; the W4b-2h prereg §9-9; the
W4b-2i record §9.6 items 3–5; the W4b-2j prereg §5 and Codex's W4b-2j review §7; the W4b-2v record §7 and §15.2–§15.5.

**Registered on Arik's** "proceed" (2026-11-12), after the layout of 2026-11-12. That layout gave four choices with a
recommendation each, and "proceed" took all four: the restart-only arm R_h always runs; the fine-time (dense) reading is gated; the
carry rule M41′ (R0) stays unchanged; and the order is this registration, then a Codex review of it, then the build and the runs.

**Status:** FINAL when committed. Deviations go in §8 before the affected gate or reading is evaluated. **LANDED 2026-11-12** (record
`validation/sanity/W4b-2u_coupling_interval__2026-11-12.md`): registered "incomplete (I)" (gate I's stream rule, §8-4, my error); post hoc
after §8-5 and §8-7 (Arik's calls) "too coarse, no trend": S_HC 24.9 b, coupling-led (R_RC 0.033 b), not decreasing at the forcing
switches and the rain-off; localize first. **Amended 2026-11-12, before
the build,** on Codex's prereg review (§9): the facts scoped; M44 named as parent-based ceilings; M45's contract and the native check N;
gate I's exact contract; D's start schema and predecessors; the reader identities and adapters; the dense canonical samples; the margin as
an empirical envelope, not an attribution; the populations and thresholds of the split and the trend; H − R_h in the boundary diagnostic;
the decision layers and precedence; the prediction clauses; the tests, the binding, the disk and the conduct.

**Label.** W4b-2u ("the coupling interval").

**Units.** τ is W4b-2q's comparison tolerance. b = τ/9 per OBS item and τ/3 per event. Times are in d, volumes in L. A clock value
written as an integer n is n × 1e-06 d (one base unit, 1 µd).

## The questions

C′ = H32′ (radial cap ΔK/128, host cap rnd(ΔK/32), network step ΔK/40, host tolerance ×0.001, the carry rule M41′) is the provisional
candidate. W4b-2z supports it with one finite joint check of its inner steps on K_fo's 80-chunk schedule (K′ − H32′ "pass", 0.189 b, an
endpoint result after a post-failure reader correction). The coupling interval is not screened at C′.

1. **The coupling interval.** C′'s inner steps stay fixed in physical time. When every coupling interval is halved (H), and halved again
   (Q), how much do the OBS items, the fine-time storage and the events move? Does the change decrease from coarse → half to
   half → quarter?
2. **The split.** How much of the coarse → half change comes from the extra host restarts (with their carries and truncations), and how
   much from the more frequent exchange updates? R_h keeps C's exchange updates and H's host restarts.
3. **The checks on the finest schedule.** At Q, do the inner steps (refined once more, together) and the host tolerance (×0.001 →
   ×0.0001) each move the OBS items and the fine-time storage by more than b/3?
4. **The clocks.** Does each arm's host clock follow its registered failure-free chain (stage A)?

## The arms

| arm | schedule (chunks) | exchange updates | host restarts | radial cap | host cap | network step | host tol | role |
|---|---|---|---|---|---|---|---|---|
| **C_id** | K_fo (80) | 80 | 80 | ΔK/128 | rnd(ΔK/32) | ΔK/40 | ×0.001 | C′ through M44 at m = 1; must equal H32′ bit for bit (gate I); then the base C |
| **H** | halve(K_fo) (160) | 160 | 160 | ΔK_p/128 | rnd(ΔK_p/32) | ΔK_p/40 (20 per chunk) | ×0.001 | coarse → half |
| **R_h** | K_fo (80) | 80 | 160 (M45, m = 2) | ΔK/128 | rnd(ΔK/32) | ΔK/40 | ×0.001 | restarts only, at H's boundaries |
| **Q** | halve(halve(K_fo)) (320) | 320 | 320 | ΔK_p/128 | rnd(ΔK_p/32) | ΔK_p/40 (10 per chunk) | ×0.001 | half → quarter |
| **Q_K** | as Q (320) | 320 | 320 | ΔK_p/256 | rnd(ΔK_p/64) | ΔK_p/80 (20 per chunk) | ×0.001 | the inner check on the finest schedule (K′'s refinement at Q) |
| **Q_T** | as Q (320) | 320 | 320 | ΔK_p/128 | rnd(ΔK_p/32) | ΔK_p/40 (10 per chunk) | **×0.0001** | the tolerance check on the finest schedule |

ΔK_p is the length of the fine chunk's parent: the K_fo chunk that contains it. m is the number of pieces per parent (1, 2 or 4).

**The physical controls (W4b-2h §9-9; W4b-2i record §9.6 item 3).** A fine chunk keeps its parent's values. The fractions are not
applied again to each fine chunk:
- the radial step cap is ΔK_p × f_r (f_r = 1/128; Q_K 1/256). The coupler passes the per-chunk fraction f_r × ΔK_p / dt_k to the
  sub-models, so their cap dt_k × f_r × ΔK_p / dt_k equals ΔK_p × f_r to floating rounding. For equal pieces the ratio ΔK_p / dt_k is
  exactly m;
- the host step cap is rnd(ΔK_p × f_h) (f_h = 1/32; Q_K 1/64), in base units. The start step is clamped to it once, before the ladder,
  as M41′ does;
- the network step count per fine chunk is N/m (N = 40; Q_K 80). Its step dt_k/(N/m) equals ΔK_p/N exactly for equal pieces, and within
  1 µd/(N/m) for the unequal pieces (§0 F2).

**The carry rule M41′ (R0) is not changed.** Every arm starts each host run from the previous booked run's printed last step, clamped
to the run's length and then to its cap, as H32′ does. No startup rule, carry floor or tolerance is substituted. No arm uses a host cap
finer than its parent's rnd(ΔK_p/64).

**Not in this package:** a change to M41′ (R3, a carry floor or any other rule); a host cap fraction /128 of any parent; a restart-only
arm at the quarter schedule; a coupling-method change; any physics; a tolerance level beyond ×0.0001; S2 or any extrapolation as a
reference; a change to b, τ or the frozen keys.

**Archive:** `~/parflow-runs/w4b2u/` (fresh). Read only: `~/parflow-runs/w4b2k/` (H32′ and its meter, `W4b2k_E.json`,
`W4b2k_review.json`), `~/parflow-runs/w4b2z/` (K′, K″, their meters, `W4b2z_E2.json`, `W4b2z_EK.json`, `W4b2z_review.json`),
`~/parflow-runs/w4b2y/W4b2y_A.json`, and through the inherited readers `w4b2h/`, `w4b2j/`, `w4b2i/`, `w4b2v/`, `w4b2q/`, `w4b2s/`.

## 0. Facts read at registration (NOT predictions)

- **F1. The run path.** H32′'s numerical run construction is unchanged since its launch at `7e8adb1` (W4b-2z prereg §9-1). Since then
  only `w4b2k.py` (readers and gates, after the W4b-2k review) and the W4b-2z driver changed. This package changes shared code: the
  coupler (`network/pids_network/sidecar/coupler.py`), the host (`network/pids_network/sidecar/parflow_host.py`) and
  `parflow/cases/w4b_ladder.py` (§2.1–§2.2). Each change is off by default and bit-identical when off. Gate I tests M44 natively at
  m = 1; M45 has no native identity arm (§3.1). **[Scoped by §9-1; stage N added by §9-3.]**
- **F2. The schedules** (`w4b2v.halve` on the 80 K_fo chunk lengths of `W4b2y_A.json`: 71 × 3,472, 2 × 1,736 at chunks 62 and 68,
  4,066 at chunk 73, 20,833 at chunk 74, 16,767 at chunk 75, 20,833 at chunks 76–79; sum 374,982 = t_b). `halve` splits n units into
  floor(n/2) and n − floor(n/2), so every K_fo boundary and every forcing switch stays a boundary.
  - H: 160 chunks. Parents 74–79 have odd lengths, so their halves differ by 1 µd (10,416 + 10,417; 8,383 + 8,384).
  - Q: 320 chunks. Parents 73–79 have pieces that differ by 1 µd (chunk 73: 1,016 / 1,017 / 1,016 / 1,017).
  - With N/m network steps per piece, the fine network times lie within 0.50 µd (H) and 0.75 µd (Q) of C's 40-step times.
- **F3. The parent caps** in base units (ΔK: rnd(ΔK/32), rnd(ΔK/64)): 1,736: 54, 27; 3,472: 108, 54; 4,066: 127, 64; 16,767: 524, 262;
  20,833: 651, 326. H32′'s decks have the /32 values; K′'s the /64 values.
- **F4. The clock arithmetic** (computed at registration with W4b-2y's `rule_carry`, `seed_of`, `clock` and `accepted`, as
  `y.chain` does, but with each fine chunk's cap taken from its parent; failure-free; the same ladder and dump retries). At m = 1 it
  reproduces `W4b2y_A.json`'s chains "R0 /32" (2,723 steps, H32′) and "R0 /64" (5,251 steps, K′) seed for seed.
  | arm | host runs | booked steps | stall | rungs | dump retries (fine chunk, parent, retry) | seeds of 1–2 µd (fine chunk, parent) |
  |---|---|---|---|---|---|---|
  | C | 80 | 2,723 | no | 0 only | (76, 76, 1) | none |
  | H and R_h | 160 | 3,090 | no | 0 only | (130, 65, 1), (142, 71, 1), (144, 72, 1), (153, 76, 2) | none |
  | Q and Q_T | 320 | 3,485 | no | 0 only | (276, 69, 2), (299, 74, 2), (307, 76, 2), (315, 78, 2) | (249, 62), (276, 69), (295, 73) |
  | Q_K | 320 | 6,126 | no | 0 only | (274, 68, 1), (277, 69, 1) | (249, 62), (251, 62), (277, 69) |
  The pieces of chunks 73 and 74 (fine chunk: seed, cap, steps): C 73: 17, 127, 36; 74: 121, 651, 35. H 146: 20, 127, 20; 147: 52, 127,
  17; 148: 112, 651, 20; 149: 96, 651, 20. Q 292–295: (21, 12), (33, 10), (121, 9), (1, 23) at cap 127; 296–299: (26, 17), (92, 12),
  (501, 8), (417, 9) at cap 651. Q_K 292–295: (13, 19), (32, 17), (25, 17), (54, 16) at cap 64; 296–299: (57, 20), (25, 22), (256, 16),
  (318, 16) at cap 326. R_h's pieces have the same lengths, caps and carries as H's chunks, so its chain is H's.
  - Each halving adds host steps although the caps are the same: +13 % (H) and +28 % (Q). The extra steps are the truncated last steps
    at the new boundaries. Equal caps do not give equal host histories (W4b-2i record §9.6 item 3).
  - On Q, the last quarter of chunk 73 starts from 1 µd. W4b-2x found chunk 73's pond seed-led (W4b-2x record §9.5).
  - I computed this table before the registration, to check for a stall, and showed it to Arik in the layout. Stage A (§1) recomputes it
    in the build. **[Tightened by §9-1.]**
- **F5. H32′** (W4b-2k record §3; W4b-2z prereg §9-1): accepted; t_b reached; rung 0 on all 80 chunks; 2,723 booked host steps with one
  dump retry at chunk 76 (each of chunk 76's four evaluations wrote one); 275 decks; 5,784 Newton iterations; 73 one-iteration steps;
  full residual at t_b −0.00955 L; D, V, M40 (3,040) and strict M43 (80) pass. Process duration 1,236 s with two other runs.
- **F6. The earlier schedule arm** (W4b-2v record §4, §7, §9, §15): S1 (every chunk halved, at W′'s inner settings, where the
  inner caps were fractions of the chunk) moved 616 of 1,640 OBS items beyond b, up to 2.68 τ (depth row 18, 0.167 d). V_F total at
  0.167 d: W′ 27.91, S1 31.63, S2 33.60 L. (iv) out at 0.208 d: 28.33, 33.62, 36.43 L. The intake T_c passed the screen. S2's ratio
  |S2 − S1| / |S1 − W| on the 616: median 0.504; no sign reversal. S1 refined the coupling, the restarts and the inner caps together.
- **F7. The inner steps one at a time** (W4b-2i record): R (radial), N (host cap) and Q (network substeps), each alone at W′'s
  schedule, reproduce essentially none of S1's change (median ρ 1.025). **[Replaced by §9-1.]**
- **F8. The inner checks at C** (W4b-2z record §2, §5, §12.4): K′ − H32′ endpoint largest 0.18908 b (depth row 0, 0.29165 d), 0 items
  above b/3; dense trench volume inside chunk 74, each row over its own b: rows 0–8 above b/3 (row 0 −0.452 b, row 8 −0.360 b), the total
  −0.287 b. tolK = K″ − K′ 0.00626 b. K′ and K″: no failed solve in 268 evaluations each. **[Extended by §9-1.]**
- **F9. Costs** (not runtime estimates): H32′ 1,236 s (with two other runs), its meter 69 s; K′ 1,851 s, K″ 1,846 s (268 decks each);
  W4b-2v: W′ 656 s (271 evaluations), S1 1,035 s (488), S2 1,580 s (964). An 80-chunk run directory holds about 0.5 GB. The Mac has
  10 cores and 16 GB of memory; 262 GB of disk are free. **[Separated by §9-1; the disk by §9-17.]**
- **F10. The budgets** (W4b-2q `tau`): b = τ/9 with τ = max(0.10 |res|, floor). The floors give b = 0.01111 L on a V_F row, 0.2222 L on
  the V_F total and 0.5556 mm on a depth row or the mean; larger values at 0.208 and 0.250 d (for example V_F total 0.554 and 0.695 L).

## 1. Stages and order

B → A → C_id → M_Cid → I → {H, R_h, Q, Q_K, Q_T} → their meters → E → summary → the record. **[Amended by §9-18: stage N.]**

- **B:** the tests (§2.6) and the manifest (§1, binding). **A:** the stage-A arithmetic (archive only, seconds) → `W4b2u_A.json`.
- **C_id** launches only after A passes. **I** (gate I, §3.1) reads C_id and its meter against H32′. The five fine arms launch only
  after I passes. They run concurrently, each in its own process. Each meter launches as soon as its run ends.
- **E** reads every run, meter and comparison (§3). It runs when every launched run has ended and every run that reached an endpoint
  has its meter. A run that did not complete is read as incomplete, with its record.
- Each run and meter directory is fresh. A JSON once written is never rewritten. No push.
- **Power.** `pmset -g batt` is read at the start and the end of every launching stage (B, C_id, M_Cid, each fine arm, each meter), and
  each JSON stores both readings. A launch on battery needs `--battery-deviation` naming its W4b-2u §8 entry, logged before the launch,
  and Arik's explicit authorization. Every native stage runs under `caffeinate -s -i`, and the launcher records the command and the
  caffeinate process.
- **The binding** (W4b-2z §9-10, as corrected 2026-11-11). B freezes a manifest: the sha256 of every repository file in the import
  closure of `w4b2u.py` (the venv excluded) and of the test files, clean in git at B; the sha256 of `W4b2y_A.json` and its input
  binding; the comparators (every regular file under `~/parflow-runs/w4b2k/H32p`, `M_H32p` and the `W4b2k_*.json` files; under
  `~/parflow-runs/w4b2z/Kp`, `Kpp`, `M_Kp`, `M_Kpp` and the `W4b2z_*.json` files; and every other file that E's readers open in a dry
  read at B); and the executable (the ParFlow binary's sha256 equal to H32′'s `546cca54…`, the launcher's ParFlow path and Python,
  numpy and pftools versions equal to H32′'s provenance). Every stage after B verifies the manifest first. A changed or missing file
  refuses the stage with a record. E and the summary also record the sha256 of every generated input they read (A's JSON, each run's
  JSON, `coupled.npz`, `iterates.json`, the ledgers, the meters). A failed binding at the summary makes the decision "not current". **[Expanded by §9-16.]**

## 2. The mechanisms, the runs, the driver and the tests

### 2.1 M44 — the per-chunk inner controls (coupler and host; off by default) [named and scoped by §9-2]

- `run_coupled(..., chunk_controls=None)` passes a list to `Coupler.run`, one entry per scheduled chunk: `radial_frac`, `host_cap` (in
  days, a multiple of the base unit) and `substeps` (an integer ≥ 1). It needs `schedule=` of the same length.
- At each chunk start, before the interface loop, the coupler sets its sub-model fraction (every `dt_max_frac` use in that chunk) and its
  network substeps from the entry, and sets the host's `max_step_abs` to `host_cap`.
- The host: when `max_step_abs` is set, `h_max = max_step_abs` replaces M41′'s rnd(dt × f), and the start step is clamped to it once,
  before the ladder, as M41′ does. Every rung and dump retry writes `TimeStep.MaxStep = h_max`.
- `coupled.npz` gets three arrays, `m44_radial_frac`, `m44_host_cap` and `m44_substeps`, with the realized values per booked chunk.
  Without `chunk_controls`, no key is added, and the run is bit-identical.
- Refused: a list whose length differs from the schedule's; a non-finite or non-positive value; a host cap off the base unit; a
  non-integer substep count.

### 2.2 M45 — the host's restarts inside a chunk (host; off by default) [the contract, atomicity and stage N: §9-3]

- `ParFlowHost(..., restart_split=m)` with m = 1 (the default, today's path, bit-identical) or m = 2. With m = 2, `run_chunk(dt, top,
  src)` runs two native runs back to back: the pieces `halve([dt])`, each from the previous piece's pressure output, each with the same
  top flux and source rates, the cap rnd(dt × f_h) of the whole chunk (M41′), the ladder and the dump retries.
- **The carry inside a chunk:** piece 1 starts from the carried step clamped to piece 1's length, then to the cap; piece 2 from piece 1's
  printed last step, clamped the same way. After the chunk, the carry is piece 2's printed last step (M41′).
- **The names:** `c<k>[r<rej>]p<i>a<rung>[d<m>]`, with k the coupled chunk, rej the evaluation's rejection count and i the piece (0 or
  1). Each piece that has a source writes its own field `src<k>[r<rej>]p<i>.pfb`. Each piece books its own ledger row, with `chunk` = k
  and `piece` = i.
- **What survives the split:** the requested source and the top flux of the two pieces sum to the whole chunk's (rate × dt) to within
  1e-12 relative; `removed` and `inflow` are summed over the pieces before the read-back; the pond and the pressures carry through the
  PFB output; the host's clock advances by each piece and must equal the coupler's at the chunk end (the existing 1e-9 d check); a host
  restore removes both pieces' rows; the policy trip check reads the state after piece 2.
- The coupler, the sub-models, the network, the pending delivery, the availability correction and the coarse-boundary bookkeeping are
  unchanged: they see one chunk of length dt (the W4b-2j prereg §5 definition of "restart-only"). R_h changes the host's restart
  boundaries, and with them its carries and truncations. Its name for that combination is "restarts, with their carries and
  truncations".

### 2.3 The records and the call

- Each arm's record is H32′'s record (`k._arm_record("H32p")`) with only these fields changed: the names (`prereg`, `tag`, `arm`,
  `change`, `base`), `cap_min`, and:
  - C_id: `chunk_controls` (80 entries: 1/128, rnd(ΔK/32), 40);
  - H, Q: `schedule` and `chunk_controls`;
  - R_h: `restart_split` 2;
  - Q_K: `schedule`, `chunk_controls` with f_r 1/256, f_h 1/64, N 80, and `submodel_dt_frac` 1/256, `host_max_step_frac` 1/64,
    `network_substeps` 80 as the parent values;
  - Q_T: as Q, and `host_tol_factor` 0.0001.
- The run goes through W4b-2j's `_arm_run` (via W4b-2k's `_as_j`), with `chunk_controls` and `restart_split` passed through.
- **The call gate** (W4b-2z §9-2): before each launch, the actual `run_coupled` call is captured dry. Its canonical form must equal H32′'s
  frozen call (sha256 `966ca00b…`) except for an allowlist of paths per arm (the fields above, the log header's names and the wall
  cap). The record must equal H32′'s archived record except for the same fields. Any other difference refuses the launch.

### 2.4 The meters

H1's meter on each run's booked native runs, as W4b-2z's `stage_M` (M-I1, M-I2, each replay's log reconciled with the booked run's, the
norm gate), under an enforced deadline with the process-group kill: 15 min for C_id, H and R_h, 30 min for Q, Q_K and Q_T. On R_h every
piece is a booked native run.

### 2.5 The driver [the identities and adapters: §9-6]

`parflow/cases/w4b2u.py`. It reuses by import, unchanged: W4b-2z's call gate, deck gate (with the value checks), clock readers
(`chain_part`, `arith_part`, `evaluations`, `failures_part`, `clock_reading`, `clock_diff`), `dense_gated`, the manifest functions and the
scorer; W4b-2k's `screen` and V; W4b-2h's `compare`, `events_between` and `events_desc`; W4b-2y's clock model; W4b-2a's `rep_depth`;
W4b-2v's `halve`. Where an inherited reader assumes 80 chunks or one substep count, the driver passes the run's own chunk count and
per-chunk substeps, and the tests show the inherited and the generalized readers give the same result on H32′'s archive. Its own code:
stage A, the arm records, the per-chunk controls, D's reference map for fine chunks, gate I, the dense gate (§3.6), the margin rule
(§3.7), the split and the trend (§3.8), the boundary diagnostic (§3.9), the decision (§5) and the predictions.

### 2.6 The tests (written before the code) [additions: §9-15]

`network/tests/test_w4b2u.py`. A test of new behavior fails before the code. A test that documents correct imported behavior can pass
at once. The test commit lists which tests pass before the code. The expected values are literals, not outputs of the functions under
test.
- **U1** the schedules and the controls: H and Q tile [0, t_b] and keep all 80 K_fo boundaries; the per-chunk controls of chunks 0, 62,
  73, 74 and 75 at m = 1, 2 and 4 (literals from F2–F3); m = 1 gives H32′'s values exactly.
- **U2** M44 without ParFlow (a recording fake host and sub-model): at m = 1 the sub-models' `dt_max_frac`, the network's step and the
  host's MaxStep and InitialStep equal the default path's, bit for bit; at m = 2 the parent values; the `m44_*` arrays; each refusal.
- **U3** M45 with a fake native run: the piece names, lengths, seeds and carries; the same source field and top flux in both pieces;
  `removed` and `inflow` summed; one row per piece; a restore removes both rows; a rejected evaluation's names; the ladder and a dump
  retry inside a piece; m = 1 bit-identical.
- **U4** stage A: the chains reproduce `W4b2y_A.json`'s "R0 /32" and "R0 /64" at m = 1; F4's counts, retries and chunk-73/74 seeds
  (literals); a stall is detected and refuses the launches.
- **U5** the records and the call gate for each arm, through the real launch path (`CallRefused` is neither a `RuntimeError` nor a
  `SystemExit`).
- **U6** gate I on synthetic archives: an identical copy passes; a changed byte in a series, a deck, a log or a press file fails; the
  three `m44_*` keys are the only allowed additions.
- **U7** D for fine chunks and pieces (§3.2): each dynamic key by its rule, each wrong piece failing alone; the decks of rejected
  evaluations; the chunk-0 / PFB / EvapTrans key pattern.
- **U8** the clock reading per arm on synthetic ledgers: "as predicted"; each departure cause; "arithmetic fails"; "unread"; R_h's pieces
  read against H's chain.
- **U9** the dense gate (§3.6): matching within 1 µd, a larger offset unread, a missing sample unread; the budget rule at an endpoint,
  between endpoints and before the first; depth through `rep_depth`; strict M43 needed on both members; Q_K's every second sample.
- **U10** the comparisons (§3.5): the three states from the OBS and the dense parts, with V on both members; the margin rule with literal
  inputs, including equality at 1 + m; the trend labels; the attribution label.
- **U11** the boundary diagnostic (§3.9) on synthetic checkpoints; R_h's piece identities (a changed source field in piece 1 fails).
- **U12** every row of §5's decision table, and its qualifiers.
- **U13** the order: no A before B; no C_id before A passes; no fine arm before I passes; no E before every launched run has ended and
  every run that reached an endpoint has its meter; no second launch of any stage.
- **U14** the power gate, `main` forwarding the deviation, and the binding: a changed shared file with the git status unchanged, a changed
  archive input and a changed executable each refuse a launch.
- **U15** the predictions clause by clause, with missing, nonfinite or invalid evidence unread.
- **U16** the meter deadlines (15 and 30 min) and the process-group kill on a fake child.
- **Integration (no ParFlow):** the generalized readers on H32′'s archive reproduce `W4b2k_E.json`'s and `W4b2z_review.json`'s readings
  for H32′ (its items, V, D against itself, the clock "as predicted" against "R0 /32", strict M43 with 40 substeps).

**B** runs `test_w4b2u.py`, `test_w4b2z.py`, `test_w4b2y.py`, `test_w4b2m.py`, `test_w4b2k.py`, `test_w4b2h.py`, `test_w4b2j.py`,
`test_w4b2i.py` and `test_w4b2v.py`, and, because the build changes shared code, the network and cases suites. A failure stops the
package before A.

## 3. Gates and readings

### 3.1 Gate I: C_id against H32′ (registered; it gates every fine arm) [the exact contract: §9-4]

C_id must reproduce H32′ bit for bit, as W″ reproduced W′ (W4b-2i): every series of `coupled.npz` apart from exactly the three added
`m44_*` keys; `iterates.json` apart from the log header's names; every ledger row; every deck; every native log's step table; every
press output. M40 and M43 must equal H32′'s. If I fails, no fine arm launches, and the package reads "incomplete (I)".

When I passes, C (the base of every comparison) is C_id, read by this package's readers in this archive. H32′ stays its identity
reference.

M45 has no native identity arm. Its m = 1 path is today's path (U3). Its m = 2 path is checked by U3, by R_h's piece identities (§3.3)
and by R_h's clock against H's chain (§3.4).

### 3.2 The deck gate D (each arm, every deck) [the start schema, predecessors and piece sources: §9-5]

The value checks of W4b-2z (as corrected 2026-11-11), with the reference deck of a fine chunk or piece set to **H32′'s booked deck of
its parent chunk**. Every key outside the dynamic set equals the reference deck's. The dynamic set and its rules:
- `TimingInfo.StopTime` and `TimingInfo.DumpInterval` equal the fine chunk's or piece's length;
- `TimeStep.MaxStep` equals the parent cap (F3; /64 on Q_K);
- `TimeStep.InitialStep` equals M41′'s seed for the deck's name (the carry from the arm's own previous booked run, clamped, the rung's
  divisor, ×0.8 per dump retry);
- `TimeStep.MinStep` equals rnd(InitialStep × 1e-3);
- `Solver.Nonlinear.ResidualTol` equals the rung's tolerance at the arm's factor (Q_T 0.0001);
- the initial-pressure file is the arm's own previous booked run's press output (chunk 0's first piece: the constant start);
- the `Solver.EvapTrans` keys are present exactly when the arm wrote that evaluation's source file, and name it;
- `Solver.MaxConvergenceFailures` equals the rung's.

On C_id every deck must equal H32′'s deck of the same name, key for key (gate I). If D fails on a
run, every reading of that run is "incomplete (D)".

### 3.3 Acceptance and V (each run)

As W4b-2z: A1–A10 with the rung rule; A6 at every endpoint (at most 2/3 L, never relaxed); M40 (38 records per booked chunk: 3,040 on
C_id and R_h, 6,080 on H, 12,160 on Q, Q_K and Q_T); strict M43 with the run's per-chunk substeps; V (D; no rung-2 run; t_b reached;
every booked native run metered by distinct records; M-I1 and M-I2; the logs reconciled; the norm gate). **Complete** means: ran;
acceptance exactly "accepted"; t_b reached; no flagged chunk; no rung-2 run; all 8 endpoints read; D passes; V holds.

R_h adds its piece identities to V: for every evaluation, the two pieces' source fields are byte-identical and their top fluxes are
equal; the requested source of the two booked pieces sums to the chunk's within 1e-12 relative; piece 2's initial pressure is piece 1's
output; and the host clock equals the coupler's at every chunk end within 1e-9 d.

Reported beside each run: the booked host steps, the Newton iterations, the one-iteration share, the full residual at t_b and at each
endpoint, the dump retries and the failed solves (booked and discarded apart), the evaluations per chunk, the wall time.

### 3.4 The clock (registered and reported; it gates no comparison) [the departure's name: §9-1; H against R_h: §9-6]

W4b-2z's reading in four parts, per arm, against the arm's stage-A chain (F4; R_h against H's chain piece by piece, Q_T against Q's):
(a) the chain against A; (b) the per-chunk arithmetic with the run's own carry, cap, stop, rung, dump retries and failed solves;
(c) the failures and retries, booked and discarded apart; (d) the acceptance. The states: "as predicted", "departs at chunk n (cause)",
"arithmetic fails at chunk m", "unread". A departure with the arithmetic holding is a schedule change in the host's path. It invalidates
only that arm's chain premise. Reported beside: the clock of H against R_h, run by run (they are predicted equal), and the pieces of
chunks 73 and 74 in full for every arm.

### 3.5 The registered comparisons [the stored fields: §9-7]

Each comparison X − Y is read on the 1,640 frozen keys (the OBS part) and on the fine-time storage (the dense part, §3.6), at a level
frac × b, with V needed on both members:

| comparison | what changes | frac |
|---|---|---|
| **S_HC = H − C** | the coupling interval, coarse → half (exchange updates and restarts together) | 1 |
| **S_QH = Q − H** | the coupling interval, half → quarter | 1 |
| **R_RC = R_h − C** | the host restarts, with their carries and truncations | 1 |
| **R_HR = H − R_h** | the exchange updates, at matched restart boundaries | 1 |
| **I_Q = Q_K − Q** | the inner steps, once more together, on the finest schedule | 1/3 |
| **T_Q = Q_T − Q** | the host tolerance, ×0.001 → ×0.0001, on the finest schedule | 1/3 |

- **The OBS part:** W4b-2k's `screen` (W4b-2h's `compare` with D) at frac: "pass", "exceeds" or "incomplete".
- **The dense part:** §3.6 at the same frac: "pass", "exceeds" or "incomplete".
- **The state:** "incomplete" if either part is incomplete; else "exceeds" if either part exceeds, naming the part; else "pass". The
  readable part is reported beside an incomplete one.
- R_RC + R_HR = S_HC to floating rounding, item by item and sample by sample. The identity is checked (relative 1e-12).
- Reported beside each: the largest |d|/b and its item or sample; the counts above b/3 and b; the signed d/b on the 8 settlement rows;
  the largest |d|/b at each endpoint and in each K_fo chunk (dense); the exceedances listed by observable, row and time.
- b is a chosen screen, not an error bound. A pass does not show convergence.

### 3.6 The dense part (gated) [canonical samples, units and alignment: §9-8]

- **The observables:** from M43's booked network volumes V (rows 0–18): V_F on each row and the total; depth on each row through W4b-2a's
  `rep_depth` (with the represented n_f), and the mean over rows.
- **The samples:** each run's M43 samples at every network step end (the chunk-start sample dropped except at t = 0, so each time
  appears once). C, H, R_h, Q and Q_T then have 3,201 samples each at C′'s physical network step; Q_K has 6,401.
- **The matching:** a sample of X is matched to the sample of Y with the nearest time. The pair is read when the times differ by at most
  1e-06 d. A larger offset, or a sample with no partner, makes the dense part "incomplete". Q_K's samples are matched to Q's: every second
  Q_K sample. The largest offset is reported with its effect bound (the largest |ΔV| between adjacent samples × offset / step).
- **The budget:** for observable o, row r and time t: at an endpoint (within 1e-06 d), that endpoint's b; strictly between two endpoints,
  the smaller of their b; before the first endpoint (0.083328 d), the first endpoint's b. The b values are C's frozen-key b (F10).
- **The gate:** "exceeds" when |X − Y| > frac × b at a read sample; "pass" when every sample is read and none exceeds; "incomplete"
  when strict M43 fails on a member or a sample is unread.
- **The windows** reported: every K_fo chunk, with chunks 72–76 (the rain-off) in full.

### 3.7 The margin rule: exceedances that the schedule can carry (registered) [renamed by §9-9: an empirical envelope, not an attribution]

An exceedance of a schedule comparison (S_HC, S_QH, R_RC, R_HR) can come from the inner steps or the tolerance, not from the schedule.
The margin m(o, r) is the largest |d|/b on observable o and row r (the total and mean count as rows), over the endpoints and, where a
dense part exists, the dense samples, among four inner and tolerance differences: K′ − H32′ and K″ − K′ (W4b-2z's archive, at C's
schedule) and I_Q and T_Q (at Q). An exceedance with |d|/b > 1 + m(o, r) is **"attributable to the schedule"**. An exceedance with
1 < |d|/b ≤ 1 + m(o, r) is **"not separable"**. If any of the four differences is not readable on (o, r), its exceedances are "not
separable". The margin is a proxy for the inner error at each schedule, not a bound: it is measured at C and at Q, not at H.

Each schedule comparison then reads: "pass" (no exceedance); "exceeds" (at least one attributable exceedance); "exceeds, not
separable" (exceedances, none attributable); or "incomplete".

### 3.8 The split and the trend (registered labels) [replaced by §9-10]

- **The attribution** (only if S_HC "exceeds"). On each OBS key where S_HC has an attributable exceedance, s_r = R_RC and s_c = R_HR.
  "coupling-led" if |s_c| ≥ 2 |s_r| on at least 2/3 of those keys; "restart-led" if |s_r| ≥ 2 |s_c| on at least 2/3; else "mixed". "Not
  read" if S_HC does not read "exceeds" or R_RC or R_HR is incomplete. The same split on the dense samples is reported beside.
- **The trend** (only if S_HC "exceeds"). On each such key: "decreasing" if |Q − H| < |H − C| and either the signs agree or
  |Q − H| ≤ b/3; "reversing" if the signs differ and |Q − H| > b/3; else "not decreasing". The package trend is "decreasing" if at
  least 95 % of the keys are decreasing and none reverses; else "not decreasing (n keys)". The ratio |Q − H| / |H − C| is reported
  (minimum, median, maximum) by observable.
- **Reported, gating nothing:** Q − C at b with its state, and the first-order reading (H − C)/(1 − r) on the decreasing keys. These
  are descriptions. No extrapolation becomes a reference.

### 3.9 The boundary diagnostic (reported; the requirement of a restart diagnostic, W4b-2j prereg §5) [completed by §9-11]

At each of the 81 coarse boundaries (t = 0, the 79 inner K_fo boundaries and t_b), from each run's checkpoint at that boundary (M18;
the final checkpoint M39 at t_b), for H − C, R_h − C, Q − H and Q − C:
- **the host state:** the largest |Δψ| over the domain and over the sump columns; Δ host storage, Δ sump pond and Δ sump soil (L);
- **the source integrals:** Δ cumulative requested exchange source and Δ cumulative network exchange (L);
- **the pending transfers:** Δ pending delivery (the sum of `removed_prev`) and its largest segment (L);
- **the bookkeeping:** each run's cumulative host residual (`resid_ss`) and coupler ledger gap at the boundary, and their Δ.
The first boundary where each Δ exceeds the b of the nearest comparable OBS item is reported. Chunks 72–76 are reported in full,
with W4b-2z's rain-off rows (the chunk-73 pond, chunk 74's dry-out cells and capture, chunk 75's delivery, ψ_far at chunk 75's start)
on every arm.

### 3.10 The events (registered and reported; they qualify the decision, not the OBS states) [corrected by §9-12]

For each comparison of §3.5, W4b-2h's `events_between` and `events_desc` with the resolution check, at the comparison's frac, read only
when strict M43 passes on both members and both are accepted: "within", "resolved beyond", "unresolved" or "not both observed", with the
15 named depletions and the censoring states. With the physical network step the same on every arm, the located events of every arm lie
on the same network times (within 1 µd). Each run is also read against W‴ (W4b-2j) as W4b-2z did, reported.

### 3.11 The package reading

One line per part: gate I; each run's completeness; each clock; S_HC, S_QH, R_RC, R_HR (with §3.7's state); I_Q and T_Q; the attribution
and the trend; the events; the decision row of §5 with its qualifiers.

### 3.12 Predictions (registered; separate from the readings) [clauses and dependencies: §9-14]

Scored clause by clause: a miss if any clause is a readable miss, a hit if every clause is a readable hit, else not scoreable. Missing,
nonfinite or invalid evidence makes a clause unread. Where a clause needs another prediction's evidence, the dependence is named.

- **P1.** B passes on its first reading (high).
- **P2.** A passes and reproduces F4 exactly (high).
- **P3.** Gate I passes (moderate–high). Basis: M44 at m = 1 passes the same values through a new path; W″ and W‴ passed theirs.
- **P4.** H, R_h, Q, Q_K and Q_T are complete: D, acceptance, V, M40 and strict M43 pass; rung 0 on every native run (moderate).
  Basis: H32′, K′ and K″ complete with no failed solve; S1 and S2 complete at W′'s settings; F4 predicts no stall.
- **P5.** Each fine arm's clock reads "as predicted", with 3,090 (H), 3,090 (R_h), 3,485 (Q), 6,126 (Q_K) and 3,485 (Q_T) booked host
  steps (moderate). Five clauses. One failed solve on an arm makes its clause a miss. K′ and K″ had none in 268 evaluations each; Q has
  about 950.
- **P6.** S_HC reads "exceeds", and V_F total at 0.166656 d has H − C in [+1.5, +6.0] L (low–moderate). Two clauses. Basis: F6 (S1 −
  W′ +3.72 L there) and F7 (the inner steps carry none of S1's change). C′'s finer inner steps can change the size.
- **P7.** The trend reads "decreasing", with the median ratio |Q − H| / |H − C| in [0.35, 0.70] (low–moderate). Basis: S2's median 0.504.
  Not scoreable unless S_HC exceeds.
- **P8.** R_RC reads "pass" (low). Basis: the host-cap halving at K_fo's schedule moved the OBS items by at most 0.559 b alone (host′)
  and 0.189 b jointly (K′ − H32′); R_h changes only the restarts. Against it: chunk 73 is seed-led (W4b-2x), and F8's dense excursion.
- **P9.** The attribution reads "coupling-led" (low). It depends on P6 and P8.
- **P10.** I_Q's OBS part passes at b/3, and its dense part exceeds b/3 on at least one of rows 0–8 between 0.25405 and 0.274883 d
  (chunk 74) (low). Two clauses. Basis: F8 at C.
- **P11.** T_Q reads "pass", with the largest |d| at most 0.05 b over both parts (moderate). Basis: tolK 0.00626 b, tol32 0.0058 b.
- **P12.** Every fine arm's full host residual at t_b is within ±0.05 L, and A6 passes at every endpoint (moderate). Basis: H32′
  −0.0096 L; W4b-2v's H2 (S2 at ×0.001) −15.4 mL.
- **P13.** In S_HC, every both-observed E1 onset on rows 4–16 is at the same time or earlier in H than in C (moderate). Basis: F6 (S1's
  onsets were earlier on every both-observed item).

The predictions overlap (P4 and P12 touch the acceptance; P6, P7 and P9 share S_HC). Their hits are not independent confirmations.

## 4. Costs, caps, conduct

- B: 60–90 min (the shared code changes need the network and cases suites; W4b-2i's B took 2,703 s, and `test_w4b2j.py` alone 1,432 s
  on 2026-11-10). A: seconds.
- C_id: about 20 min alone. The five fine arms concurrently: about 60–100 min, the longest Q_K. These are estimates from F9, not
  bounds. The soft wall caps: C_id 120 min; H and R_h 240 min; Q and Q_T 360 min; Q_K 480 min. A cap is read after each chunk commits
  (W4b-2z §9-12). If no chunk commits for 60 min, I report it to Arik, and a stop is Arik's call.
- The meters: 15 or 30 min deadlines (§2.4). E: minutes. The summary: seconds.
- A run stopped by its cap, or incomplete for any other reason, is incomplete evidence. It is not extended and not read as a numerical
  result.
- Disk: about 7 GB in total (F9). **[Replaced by §9-17: 20–25 GB.]**
- Status lines during the runs; the battery reading before every launch.

## 5. What comes out, and the decisions it feeds (each Arik's call) [replaced by §9-13]

| the schedule reading (§3.7) | the checks at Q (I_Q, T_Q) | what it supports | next (Arik's call) |
|---|---|---|---|
| S_HC "pass", S_QH "pass" | both "pass" | K_fo's 80-chunk interval passes the coupling screen at C′, and C′'s inner steps and tolerance pass on the quarter schedule. C′ on K_fo's schedule is a screened working configuration, not a qualified one | the physics step: the active-dry-wall test, or one construction hypothesis from matched pressure and flux histories |
| S_HC "exceeds", trend "decreasing" | both "pass" | the 80-chunk interval is too coarse for the listed items, and the change decreases with refinement | by the attribution: "restart-led" → a registered carry-rule package (R3 or a floor, with its own admissibility) on the fine schedule; "coupling-led" → a coupling-method package, or a finer schedule at the listed windows only; "mixed" → both named |
| S_HC "exceeds", trend "not decreasing" | both "pass" | no trend claim at the quarter | localize with §3.9 first; no schedule chosen |
| S_HC "pass", S_QH "exceeds" | both "pass" | non-monotone in the schedule | localize first |
| any "exceeds, not separable" | any | the exceedances are within the inner margin | an inner-step package on the fine schedule before a coupling claim |
| any of the above | I_Q or T_Q "exceeds" | the inner steps or the tolerance move items by more than b/3 on Q; the schedule reading stands only where §3.7 calls it attributable | the schedule row's next step with the inner limit named, and an inner or tolerance registration on the fine schedule |
| a registered piece "incomplete" | — | no numerical conclusion on that piece | resolve the run, acceptance, meter or reader problem |

Every row carries its qualifiers: each clock's state; gate I; the event readings (§3.10); the dense windows that exceed; H32′'s
provisional status and W4b-2z's post-failure provenance; the 42 exception keys against W‴ and the 37 historical host′ exceedances. A
complete package has every registered piece complete. In every row, no /128 host cap under unchanged M41′ and no carry floor is permitted
without a separately registered rule decision.

## 6. Not done here

A change to M41′; a carry floor; any /128 host cap; a restart-only arm at the quarter schedule; a coupling-method change; any physics;
a tolerance level beyond ×0.0001; a reference or extrapolation; a new budget.

## 7. Open questions this registration does not answer

- Whether the restart/coupling split at the half holds at the quarter (no R_q arm).
- Whether the inner margin measured at C and Q bounds the inner error at H.
- Whether a pass at b on K_fo's schedule holds for another storm, soil or network.
- Whether a better coupling method removes a coupling-led change without a finer schedule.

## 8. Deviations

None at registration.

**8-1. M45's rows: one coupled row per chunk, plus the per-piece rows (logged 2026-11-12 before the build; it changes §2.2's and §9-3's
"one booked row per piece").** Many inherited readers key `coupled.npz["rows"]` by chunk (for example `{int(x["chunk"]): x for x in
rows}`), and A1 compares the row count with the schedule. Two rows per coupled chunk would make those readers keep one piece silently.
So, with M45:
- `host.rows` keeps **one row per coupled chunk**, aggregated from its two pieces: the additive terms summed (`net_top_in`, `source_in`,
  `dS`, `dPond`, `overland_out`, `resid`, `source_booked`, `deviation_in`, `dS_ss`, `resid_ss`, `over_total`, `dS_sump_soil`, and
  `edge_out` element by element); `t0` from piece 0 and `dt` the chunk's; the end state from piece 1 (`pond_sump`, `sump_soil`,
  `p_top_min_sump`, and `dry_out`, the coarse-end count); the native identity of piece 1 (`name`, `attempt`, `tol_used`, `native`,
  `source_file`, `rejections`), with `pieces` naming both native runs. The next chunk starts from piece 1's output, which is this row's
  `name`.
- `host.piece_rows` keeps **one row per piece**, exactly as §9-3 registered (`chunk`, `piece`, its own terms and native identity, and its
  piece-end `dry_out_piece`). A restore moves a discarded evaluation's piece rows to `rejected_piece_rows`. `coupled.npz` gets
  `piece_rows` and `rejected_piece_rows` only when m = 2.
- `host.attempts` keeps one entry per coupled chunk (the higher rung of the two pieces); each piece row has its own rung.
  `dump_near_misses` keeps one entry per native run, with the piece in its name.
- The native-level readers (D, the clock, the meter, the accepted steps and carries) read `piece_rows` on R_h. The coupled-axis readers
  (A1–A10, the OBS items, A6, the lanes, the window rows, the boundary books) read `rows`, unchanged. R_h's meter replays every piece and
  aggregates each coupled chunk's two piece meters (the per-step arrays concatenated with piece 1's times offset by piece 0's length; the
  closure maps summed) before the OBS reader reads them.
The registered per-piece evidence is kept in full. Nothing of the design changes. No gate or reading has been evaluated.

## 9. Amendments before the build (Codex's prereg review, 2026-11-12)

Codex reviewed this registration at `b67e64d` (`validation/sanity/W4b-2u_prereg_critical_review__2026-11-12.md`, untracked):
"Amend before building. Retain the six coupled arms." F2–F6 and F10 reproduce, and the failure-free clock arithmetic (F4) reproduces in an
independent reconstruction. Every finding is accepted. Nothing was built or run before these amendments. Where an amendment replaces
text above, the text above is marked "[Amended by §9-n]", and the amendment governs.

### 9-1 The facts, corrected (review §1, §2, §9)

- **F1, scoped.** The statement covers the numerical construction path listed in W4b-2z §9-1, not the repository: from `7e8adb1` that
  path is unchanged, and the changes since are in the readers and drivers.
- **F4, two statements tightened.** (1) The added host steps are not only extra terminal steps. A new truncation changes the next carry
  and its growth ramp, and a dump retry changes a seed. (2) A clock departure with the arithmetic holding is a **host-step-sequence
  departure**: the native path differs from the failure-free chain. It is not a change of the prescribed coupling schedule (W4b-2z §9-4).
  F4 stays a disclosed calculation made before the registration, conditional on its assumptions (no failed solve, the same lengths).
- **F7, replaced.** One at a time at W′'s schedule, R, N and Q reproduce little of S1's change in typical items: ρ = 1 − s_R − s_N has
  median 1.0253 [0.9956, 1.0370], and ρ₃ = ρ − s_Q has median 1.0143. "Essentially none" was narrowed in the W4b-2i review integration: N
  reaches about −25 % and +24 % of S1's response on two P rows, and these one-change arms do not exclude schedule-dependent inner effects
  or interactions (W4b-2i record §4, narrowed in place by its review integration).
- **F8, extended (a review diagnostic, not a W4b-2u outcome).** With this registration's dense budget rule applied to the C-schedule
  archives, K′ − H32′ reaches about 0.5715 b on depth row 0 at 0.26707 d. The trench-volume excursion of F8 is not the largest archived
  dense excursion once depth is included. The archived tolK dense depth maximum is about 0.0070 b.
- **F9, separated.** The durations and the coupled-directory sizes are historical facts. The Mac's cores, memory and free disk are
  observations at registration. The disk estimate is replaced by §9-17.

### 9-2 M44: parent-based ceilings, not identical inner histories (review §3, §5)

- **The name.** M44 gives **"parent-based physical ceilings and nominal network steps"**. It does not give identical inner trajectories.
  The carries, the truncations and the update cadence change with the schedule, and they are retained as part of the intervention:
  - the radial cap is ((m.t + dt_k) − m.t) × f_r × ΔK_p / dt_k, computed by `advance_to` from the sub-model's own clock. The sub-model's
    carried step `m.dt` persists across chunks. A truncated terminal step leaves it unchanged; failures and other accepted steps change it.
    More boundaries therefore change the realized radial march under the same ceiling;
  - the interface loop's `tol_p`, iteration limit, relaxation rule and first weight are fixed; its trial state and Aitken history restart
    each chunk. `dt_h_min` is fixed and not active under a forced schedule. The M34 correction, the water-limited contact, the far field and
    the contacts are re-evaluated at the chunk cadence with their laws fixed. The network solver uses the given fixed step with a terminal
    clip. The drain requests (pond/dt and capacity/dt), the spill, the capture and the trip checks follow the chunk cadence. All of these
    change legitimately in H and Q, and stay coarse in R_h.
- **Arithmetic paths kept.** `RadialRichards.advance_to` is not changed; M44 passes the per-chunk fraction. At m = 1 the fraction
  f_r × ΔK_p / dt_k evaluates to exactly 1/128 on all 80 parents (review diagnostic). The host cap is computed as `rnd(ΔK_p * f_h)` by the
  same function and float path as M41′'s `rnd(dt * f)`. PlanarStack's paths (`h_total × dt_max_frac`) keep their behavior when M44 sets
  the fraction.
- **H − R_h** is the effect of the exchange-update cadence at matched host restarts. It does not isolate the pending-delivery lag or any
  single coupling mechanism.
- **"The realized histories archived"** means: the host's full booked and discarded native step tables (the logs); M40's per-march
  summaries (caps, carried steps, truncations, failures, replay subdivisions) by coupled chunk and parent; the network's fixed steps and
  M43's samples; M44's realized per-chunk controls. Full ordered radial step vectors are not archived. The comparison of realized inner
  histories reads M40's caps, carries and truncations by parent.

### 9-3 M45: the field-by-field contract, atomicity and a native equivalence check (review §4)

**"Source fields fixed"** means fixed between the two pieces of one evaluation. R_h's coupled sources can differ from C's, because its
host response changes the interface iterates.

The host state after `run_chunk(dt, top, src)` with m = 2:

| quantity | rule |
|---|---|
| `removed` | the two-piece integral (piece 0 + piece 1), cell by cell; `_readback` reads it unchanged |
| `inflow` | the two-piece integral (whole-call semantics), cell by cell |
| `press`, `satur`, `pond`, `vconv`, `ic` | piece 1's end state and output |
| `runoff_out`, `source_total`, `source_booked`, `subsurf_out` | each piece accumulated once; `source_booked` includes the top deviation field, as today |
| `dry_out` | the coupled (coarse-end) count, from piece 1's end state, as today's meaning; each row keeps its own piece-end count in `dry_out_piece` |
| `t` | advanced by each piece; equal to the coupler's clock at the chunk end (1e-9 d) |
| `k` | advanced once per coupled chunk, after piece 1 |
| `rej`, `rej_chunk` | per coupled chunk and evaluation, as today; both pieces of one evaluation carry the same `r<rej>` |
| `dt0` (the carry) | piece 0 starts from the carried step; piece 1 from piece 0's printed last step; after the chunk, piece 1's printed last step |
| `rows` | one booked row per piece (`chunk` = k, `piece` = i, `name`, the piece's `t0`, `dt`, ledger terms) |
| `attempts`, `dump_near_misses` | one entry per native run, with the piece index |
| `ic_check` | from piece 0 of chunk 0 only |

- **The policy trip check** reads the top pressures after piece 1 only. It is not applied at the midpoint.
- **Atomicity.** A coupled chunk is booked only when both pieces succeed. If piece 1 stalls after piece 0 succeeded, `run_chunk` raises
  as today (the run stalls), and piece 0 is not booked as a coupled chunk. A restore (a discarded iterate or a policy rejection) removes
  both pieces' rows and restores every cumulative quantity; their files stay on disk as discarded evidence.
- **The integrals, componentwise.** For each cell, the top flux of the two pieces is identical, and for each cell and layer the source
  rate is identical (the two pieces' source PFBs have identical data). The booked volumes satisfy, per component,
  |V₀ + V₁ − rate × dt| ≤ 1e-12 × |rate × dt| + 1e-15 m³, including cells with zero net source.
- **The producer side.** With M45, `run_coupled` reports `chunks` as the coupled chunks and `native_runs` as the booked rows, and it
  aggregates the lane quantities and every row-indexed series onto the coupled axis (the two pieces' sums per coupled chunk). The per-piece
  rows are kept.
- **Stage N, a native equivalence check (new; before R_h).** On two cases, M45's two-piece path is compared with two independently staged
  native calls (`build_host_run` and a run each) given identical prescribed fields, the parent cap, the seeds and the predecessor pressure:
  - N0: chunk 0 (3,472 µd, even; the constant start in piece 0, a PFB start in piece 1; rain on);
  - N74: chunk 74 (20,833 µd, odd; from H32′'s checkpoint at chunk 74's start; a fixed top flux with a nonzero drain deviation and a
    fixed nonzero subsurface source, taken from H32′'s booked chunk-74 evaluation where archived, else stated literals).
  Each case must give bit-identical press outputs and equal step tables, and M45's `removed`, `inflow`, `source_total` and
  `source_booked` must equal the sums of the two native runs' terms. The check establishes the wrapper's equivalence. It does not compare
  one coarse native solve with two. If N fails, R_h does not launch, and R_RC, R_HR and the split read "incomplete (N)".

### 9-4 Gate I: the exact contract (review §5)

C_id passes I when all of these hold against H32′:
- `coupled.npz`: the same keys plus exactly `m44_radial_frac`, `m44_host_cap` and `m44_substeps`; each added array equal to the expected
  controls (1/128, rnd(ΔK/32), 40 per chunk). Every shared numerical array equal in dtype, shape and value bytes. Object and JSON records
  compared after decoding, field by field. The inherited exemption is `ledger.wall_s` only (W4b-2v `w4b2v.py:153`, W4b-2j `w4b2j.py:361`).
  Archive contents are compared, not container bytes.
- **The checkpoints:** the same complete set (c0001–c0080 and the final c0081), each with equal numerical contents.
- **The iterate records:** `iterates.json` equal entirely; the incremental stream `iterates.jsonl` equal record by record apart from its
  caller header's `prereg`, `arm` and `change` fields.
- **The ledgers:** every booked and discarded row and the evaluation inventory equal.
- **The native evidence:** every deck equal key for key and value for value; every native log's step table equal; every press output
  equal in values.
- C_id's own acceptance, D, V, M40 (3,040) and strict M43 (40 substeps) pass.
No numerical difference is exempt because a file name or a metadata field changed. Passing m = 1 does not show that the m = 2 and m = 4
controls are applied. U2 and the realized `m44_*` arrays of H, Q, Q_K and Q_T show that.

### 9-5 D: the start schema, the predecessor graph and the piece sources (review §6)

- **The start schema.** The first native run of the whole run (coupled chunk 0's first fine chunk or piece 0, every evaluation and every
  retry of it) starts from the constant pressure, with H32′'s chunk-0 deck's IC keys (`ICPressure.Type` constant, `Value`). Every other
  native run starts from a PFB, with H32′'s chunk-1 deck's IC keys (`ICPressure.Type` PFB, `FileName`, `RefPatch`). This includes the later
  daughters of parent 0 and R_h's piece 1 of chunk 0. The IC key set is checked as well as the file name.
- **The predecessor graph.** H, Q, Q_K, Q_T: fine chunk j starts from fine chunk j − 1's booked output. R_h: piece 0 of chunk k starts from
  chunk k − 1's booked piece 1 output; piece 1 of an evaluation starts from piece 0's accepted output **of the same evaluation** (also in a
  rejected evaluation). A rung or dump retry keeps the initial state of its own run, never a failed attempt's output.
- **The piece sources.** A piece with a source names its own `src<k>[r<rej>]p<i>.pfb`. The two pieces' source fields of one evaluation
  have identical data (checked by content).
- **Kept invariant:** the rain BC at the physical chunk start (a daughter keeps its parent's), the growth factor, the base unit, the native
  `StartTime` 0, and every other solver setting, against H32′'s booked parent deck.
- Tests: the later daughters of parent 0, a rejected piece pair, a retry inside a piece, and a forcing switch (§9-15).

### 9-6 The identities and the reader interfaces (review §7, §2)

- **Five identities**, recorded for every native run: the coupled chunk (the coupler's index), the parent (the K_fo index), the piece
  (0 or 1 under M45; 0 otherwise), the evaluation (coupled chunk, rejection count) and the chronological native run. The name parser
  accepts `c<k>[r<rej>]p<i>a<rung>[d<m>]`.
- **Evidence is kept per native run and aggregated explicitly** onto the coupled axis for the OBS items, A6, the lane quantities and the
  boundary books. M40 stays indexed by coupled chunk (R_h 3,040).
- **The adapters** (the driver's own functions, with explicit arguments; no global replacement of 80): a `screen` that passes `frac` to
  `h.compare` and keeps W4b-2k's D handling; V with the run's coupled chunk count and native-run count; strict M43 with per-chunk substeps;
  D with the parent map, the arm's parent caps and §9-5's schema; the clock readers with the parent caps, the piece identities and the
  coupled/native counts; the meter with the native-run count (R_h: 160 pieces); the OBS and A6 readers with piece aggregation; the window
  rows by coupled chunk; the record adapter `_as_j` with this package's names; `_arm_run` forwarding `chunk_controls` and `restart_split`.
  Each adapter is tested on H32′'s archive (equal to the inherited reader) and on synthetic fine and piece archives (§9-15).
- **H against R_h's clock** is compared by physical identity (parent, piece, booked step vector), not by native names, which differ.

### 9-7 The comparison fields (review §8)

Each comparison stores apart: the OBS state, the dense state, the combined raw state (§3.5), the envelope labels (§9-9) and the
eligibility (V on both members, gate I, N where needed). A measured difference above frac × b stays an exceedance in the raw state,
whatever its envelope label. The same 1,640 keys and the inherited budgets are frozen on both members. An M40 failure, an unread or
failing clock part, or an unread required diagnostic opens a package audit (the package is not complete). It does not change a readable
OBS or dense state.

### 9-8 The dense part: canonical samples, units and alignment (review §9)

- **Canonical samples.** On C′'s network step (N = 40 per parent), a sample's ID is (p, j): parent p, j = 1..40, plus (0, 0) at t = 0. A
  run's sample maps to its ID by its chunk's parent, the piece offset and its local index (H piece i, local l: j = 20 i + l; Q quarter i:
  j = 10 i + l; R_h and C: j = l). Q_K maps to (p, j′) with j′ = 1..80; in I_Q, Q's (p, j) pairs with Q_K's (p, 2j), and Q_K's odd j′ are
  not part of that screen. The pairing is one-to-one by construction. The time agreement |t_X − t_Y| ≤ 1e-06 d is a validation of the map,
  not the matching rule.
- **Extra samples.** A chunk whose M43 record has an extra terminal (truncated) substep keeps its nominal IDs. The extra sample is excluded
  and counted. A missing nominal ID makes the dense part "incomplete".
- **The budget** is assigned by the canonical time of the ID (the parent's start + j × ΔK_p / 40), the same for both members. An endpoint
  is matched when the canonical time is within 1e-06 d of it. The budgets are the inherited frozen b (F10), not recomputed from any arm.
- **Units.** `rep_depth` returns metres; depth is converted to millimetres before the depth budget is applied.
- **Alignment.** The adjacent-sample slope × the time offset is an **alignment sensitivity estimate**, not a bound. A sample whose |d|
  lies within that estimate of frac × b is flagged "alignment-sensitive" and reported; its classification stands.
- The budget before 0.083328 d (the first endpoint's) is a chosen extension. The rule is a prospective convention, not a continuous-time
  error budget.

### 9-9 The envelope, not an attribution (review §10)

§3.7's labels are renamed. For an exceedance of a schedule comparison on observable o and row r:
- **"exceeds the registered empirical sensitivity envelope"** when |d|/b > 1 + m(o, r);
- **"not separable under this screen"** when 1 < |d|/b ≤ 1 + m(o, r), or when a contributing difference is unreadable on (o, r).

m(o, r) stays the largest |d|/b over all times of K′ − H32′, K″ − K′, I_Q and T_Q on (o, r): a deliberately conservative descriptive
envelope. For every margin, the contributing check and its time are reported. The time-local envelope (per endpoint, and per K_fo chunk on
the dense part) is reported beside it. The four differences are finite sensitivities at different configurations. They are not error
estimates of C, H, Q or R_h, and they do not exclude cancellation or schedule-dependent amplification. The labels set priorities for
investigation. They do not certify the absence of an inner contribution, and no causal attribution is claimed from them. Each schedule
comparison's envelope reading is "beyond the envelope" (at least one exceedance beyond it), "within the envelope" (exceedances, none beyond
it), "pass" or "incomplete".

### 9-10 The split and the trend: populations, thresholds and dense-only cases (review §11)

- **The populations.** The OBS population is the set of OBS keys where S_HC exceeds the envelope; the dense population is the set of dense
  (observable, row, ID) samples where S_HC exceeds the envelope. Both are frozen when C, H, R_h, I_Q, T_Q and the archived envelope
  checks are read, and before Q − H is computed.
- **The dominance convention** (descriptive; not an error fraction), per population: s_r = R_h − C, s_c = H − R_h. "coupling-led" when
  3 × #{|s_c| ≥ 2 |s_r|} ≥ 2 n; "restart-led" when 3 × #{|s_r| ≥ 2 |s_c|} ≥ 2 n; else "mixed"; "not read (empty)" when n = 0; "not read"
  when R_RC or R_HR is incomplete. The package label: the two populations' labels when they agree; the readable one when the other is
  empty; "mixed" when they disagree.
- **The trend**, per population: sign(0) = 0. "decreasing" when |Q − H| < |H − C| and either sign(Q − H) = sign(H − C) or |Q − H| ≤ b/3;
  "reversing" when sign(Q − H) = −sign(H − C) and |Q − H| > b/3; else "not decreasing". A population trends "decreasing" when
  20 × #decreasing ≥ 19 n and no member reverses; else "not decreasing (counts)". "Not read (empty)" when n = 0, and "not read" when Q's
  evidence is incomplete. The package trend is "decreasing" only when every nonempty population is decreasing.
- Reported per population: counts, signs, the cancellation diagnostic (#{sign(s_r) ≠ sign(s_c)}), and the ratio |Q − H| / |H − C| by
  observable (minimum, median, maximum).
- **The split identity** is a reader check: |(R_RC + R_HR) − S_HC| ≤ 1e-12 × max(|C|, |H|, |R_h|) + 1e-15 × b per item and sample.
- **The first-order reading (H − C)/(1 − r) is removed.** No extrapolation is computed.

### 9-11 The boundary diagnostic, completed (review §12)

- **The pairs:** H − C, R_h − C, **H − R_h**, Q − H and Q − C at every coarse boundary (81).
- **The matched half boundaries:** H's checkpoint at each half boundary against R_h's booked piece-0 press output and its host totals. R_h
  has no coupling update there; this compares host states only.
- **The sources.** Host state (pressures, pond, saturation, storage), the pending transfers (`removed_prev`) and the host source totals
  (`source_total`, `source_booked`, `runoff_out`) come from the checkpoints. The cumulative host residual (`resid_ss`) comes from the
  ledger rows' prefix up to the boundary, with M45's pieces aggregated. The coupler's cumulative books (exchange, outlet, spill, return)
  come from `coupled.npz` at the boundary's series index.
- **Units:** ψ in m; volumes in L. **No threshold label** is applied. The quantities are reported, with the first boundary where each Δ is
  nonzero beyond 1e-12 relative and its largest value and boundary.
- Every checkpoint and file read is in the binding (§9-16).

### 9-12 The events (review §13)

- Corrected: Q_K's network grid is nested in the others (every second Q_K sample lies on the common times within 1 µd); it is not
  identical. Equal nominal resolution does not guarantee resolved timing: the reader needs a bracket width ≤ 1/4 of the event's budget
  (b/12 at frac 1/3, `w4b2j.py:191`), and the inherited resolution failures can remain.
- Each event pair keeps its actual times and its paired brackets. The 15 named depletions and every censoring change are carried by name. A
  changed censoring state or an absent pair is not a within-budget result, and "not both observed" is never pooled with "within".

### 9-13 The decision: layers and precedence (review §14)

The package reading has four layers, read in this order:
1. **Validity:** the binding, B, A, N, gate I, each run's completeness. A failed binding makes every dependent decision "not current"
   (the historical readings are kept). Gate I failing: the package is "incomplete (I)", with no fine-arm evidence.
2. **The raw screens:** each comparison's OBS, dense and combined states (§3.5, §9-7).
3. **The limits:** the envelope labels (§9-9), the trend and the dominance labels (§9-10), the events (§9-12), and the open audits
   (clock, M40, diagnostics).
4. **The next-step hypothesis**, by the first matching row:

| condition (first match) | reading | next (Arik's call) |
|---|---|---|
| a validity failure | as layer 1 | resolve it |
| S_HC or S_QH incomplete | no schedule reading | resolve the run, acceptance, meter or reader problem |
| S_HC and S_QH pass; I_Q and T_Q pass | the 80-chunk interval passes the coupling screen at C′; C′'s inner steps and tolerance pass at Q. A screened working configuration, not a qualified one | an adequacy review of the named storage and exit decisions (W4b-2v record §15.5) before any physical construction change |
| S_HC and S_QH pass; I_Q or T_Q exceeds | the schedule screens pass; the inner steps (I_Q) or the tolerance (T_Q) are unresolved at b/3 on Q | a registration for the one that exceeds: an inner-step package for I_Q, a tolerance package for T_Q |
| S_HC beyond the envelope; trend decreasing | the 80-chunk interval is too coarse for the listed items; the change decreases | by the package dominance label: restart-led → a carry-rule package (R3 or a floor, with its own admissibility); coupling-led → a coupling-method package, or a finer schedule at the listed windows; mixed or not read → both named, no selection |
| S_HC beyond the envelope; trend not decreasing or not read | no trend claim at the quarter | localize with §3.9/§9-11 first |
| S_HC within the envelope only | raw exceedances within the envelope: "not separable under this screen" | the check whose margin contributes (§9-9) is registered first: inner steps or tolerance |
| S_HC pass; S_QH exceeds | the coarse-to-half screen did not reveal the later sensitivity. This alone does not show non-monotonicity: same-sign differences can grow | localize; no schedule chosen |

- R_h incomplete with S_HC readable: the schedule rows stand; the dominance label is "not read", and no dominance-selected next step.
- A dense-only exceedance uses the dense population's trend and dominance; it never inherits an empty OBS label.
- A clock departure with the arithmetic holding fails that chain prediction only; the screens stand on their own gates.
- Every row keeps §5's qualifiers. §5's table is replaced by this one.

### 9-14 The predictions: clauses and dependencies (review §15)

An observed gate failure is a **readable miss** of the prediction about that gate. Missing evidence is "unread", not a miss.

| P | clauses (each scored on its own evidence) | scoring dependency | note |
|---|---|---|---|
| P1 | the first formal B passes | none | the intentionally failing pre-implementation tests are not B |
| P2 | A reproduces F4 | none | a reproduction of known arithmetic, not a confirmation |
| P3 | gate I passes | C_id ran | |
| P4 | per arm: D; acceptance; V; M40; strict M43; rung 0 on every native run (6 clauses × 5 arms) | the arm ran | |
| P5 | per arm: the booked chain reads "as predicted" with the stated booked steps | the arm's clock is read | failed solves are reported apart; a discarded failure that leaves the booked chain unchanged does not miss P5 |
| P6 | S_HC's raw state is "exceeds"; H − C on V_F total at 0.166656 d in [+1.5, +6.0] L | S_HC complete | the basis is heuristic: F6 and F7 (§9-1) at W′'s settings |
| P7 | the package trend is "decreasing"; the median of |Q − H| / |H − C| over the OBS population in [0.35, 0.70] | the OBS population nonempty, Q read | dense-only: not scoreable |
| P8 | R_RC's raw state is "pass" | R_RC complete | the rationale is an analogy (host-cap changes at fixed boundaries), not a restart bound |
| P9 | the package dominance label is "coupling-led" | the label readable | P8 is a rationale, not a scoring dependency |
| P10 | I_Q's OBS part passes; I_Q's dense part exceeds b/3 on V_F or depth, on at least one of rows 0–8, at a canonical time in [0.25405, 0.274883] d | I_Q complete | the failure carries its full decision consequence (§9-13) |
| P11 | T_Q's largest |d|/b over both parts ≤ 0.05 | T_Q complete | basis: tolK 0.00626 b (endpoints), tolK dense depth ≈ 0.0070 b (§9-1) |
| P12 | per arm: the full residual at t_b within ±0.05 L; A6 at every endpoint | the arm complete | a small global residual does not bound an observable's error |
| P13 | on S_HC, for each of rows 4–16: the paired bracket (l, u) of t_H − t_C has u ≤ 1e-06 d (a hit); l > 1e-06 d on any row is a miss | all 13 rows both observed in both runs, M43 strict on both; else not scoreable | an unresolved bracket (l ≤ 1e-06 d < u) makes the clause unread |

### 9-15 The tests: additions (review §16)

- **U1–U4:** nonzero sub-model clocks and carried steps; Q's unequal pieces; the contact, flux, prepass and M34 correction paths and
  PlanarStack under M44; the realized M40 caps and carries; M45's coarse counters; a piece-1 failure (atomicity); feedback and policy
  rollback of both pieces; the trip check after piece 1 only; the componentwise integrals with a zero-net-source cell.
- **U5–U8:** the forwarding of `chunk_controls` and `restart_split` through `_arm_run`; parent 0's PFB schema for later daughters;
  per-evaluation piece predecessors; malformed, duplicate and missing native identities; H and R_h's clock equality by physical identity.
- **U9–U12:** one-to-one canonical matching; endpoint budget discontinuities; an extra terminal sample; the depth units; a dense-only
  exceedance; empty populations; cancellation; missing Q or R_h; a tolerance-only exceedance; open audits; the decision precedence.
- **U13–U16:** an existing partial directory (refused before any inherited helper moves it aside); exceptions and early returns with their
  records; a binding failure through the real summary path; deadlines during staging, during reading and after the last native child.
- **N:** U17 tests stage N's comparison on fake native runs (equal and one-byte-different outputs).
- **Integration:** synthetic fine and piece archives through the complete OBS, A6, meter and boundary paths; H32′'s archive through every
  adapter (an H32′ archive cannot expose a one-row-per-chunk defect, so it is not enough alone).

### 9-16 The binding, expanded (review §16)

The manifest also binds: this prereg with its amendments; every test file and fixture; the complete comparator inventories (the file lists
as well as their hashes); and every generated input that I, N, E and the summary read, including the checkpoints, the press and source files
and the eligibility records. Expected inventories are frozen with the hashes, so a missing required file is detected (the inherited
`generated_inputs` skips absent files). A failed or absent required binding makes the dependent evidence "not current".

### 9-17 Costs and conduct, corrected (review §17)

- **Disk:** about 7 GB for the new coupled directories and about 15 GB for the meters (review estimate, scaled from H32′'s 1.68 GB and
  K′'s 3.09 GB meter directories); a planning allowance of 20–25 GB. Each launch checks at least 60 GB free.
- **Workers:** at most five coupled or meter processes at a time; a meter takes its run's slot. The effective thread settings
  (`OMP_NUM_THREADS` and the like) are recorded at each launch. A monitor samples memory pressure and swap (`vm_stat`, `sysctl
  vm.swapusage`) every 5 min during the concurrent runs and records them. If swap grows past 2 GB, I report it to Arik.
- **No-commit watch:** an external monitor reads each run's `iterates.jsonl` and reports any run with no chunk commit for 60 min. The soft
  caps cannot stop a stuck native solve. A stop is Arik's call. The meter deadlines stay enforced.
- **Records on every exit:** the power readings, the command, the caffeinate assertion and process group, and the outcome are written on
  success, exceptions and early returns.
- **Repairs:** a failed or interrupted stage keeps its own record. A repair is a separately named stage with a logged amendment; it never
  overwrites the earlier evidence.

### 9-18 The order, amended

B → A → N → C_id → M_Cid → I → {H, Q, Q_K, Q_T, and R_h only if N passed} → their meters → E → summary → the record.

**8-2. C_id's soft wall cap is H32′'s 180 min, not 120 (logged 2026-11-12 before the build).** The run writes its wall cap into the
incremental stream's header (`iterates.jsonl`, `settings.stop.wall_cap_s`). With 120 min, §9-4's stream identity (equal apart from the
caller header's `prereg`, `arm` and `change`) would fail by construction. The cap is soft and C_id takes about 20 min, so 180 min changes
no reading. C_id's call then differs from H32′'s only in its directory name, the log header's names and `chunk_controls`.

**8-3. A build check outside the archive (logged 2026-11-12, before B; not evidence).** Before B, the real launch path of H, R_h and Q_K
ran natively in the scratchpad, on AC under `caffeinate`, each stopped at the first chunk end at or after 0.0075 d (`stop_t`; 5, 3 and 9
coupled chunks). Its purpose was to find build defects in M44 and M45 on native output before the long runs. E's per-run readers read
those partial runs: strict M43 passed with the per-chunk substeps; each booked chain read "as predicted" against stage A's chain prefix
(R_h's pieces against H's chain); D passed on 15, 18 and 25 decks; R_h booked one aggregated row and two piece rows per coupled chunk
(§8-1), and its accepted steps were read on the pieces. One reader defect was found and fixed before the code commit: strict M43 refused a
stopped run because it compared all registered substep counts with the booked chunks (it now reads the first n). These partial runs
are not in `~/parflow-runs/w4b2u/` and no reading uses them.

**8-4. Gate I fails on the stream header's creation timestamp: my registration error (logged 2026-11-12 after I, before any fine arm;
any continuation is a post-failure amendment and waits for Arik's call).** `W4b2u_I.json` (written 17:33 **[corrected 2026-11-13: about 17:41:34, the archive's time]**) reads I "fails", with one part
failing: the incremental stream (`iterates.jsonl`). Every other part passes: iterates.json (records and header), coupled.npz with exactly
the three M44 arrays and their expected values, the 81 checkpoints, every deck and press output, every step table; and C_id's own
acceptance ("accepted"), D, V, M40 (3,040) and strict M43 (80) pass. Read only, after I (nothing written to the archive):
- the two streams have 625 lines each; all 624 records after the header are identical;
- the header differs in `caller.prereg`, `caller.arm` and `caller.change` (exempt under §9-4) and in `created`, the stream's creation
  timestamp (2026-11-12T17:08:29 against 2026-11-03T09:41:49). That is a clock reading, like the host ledger's `wall_s`, which §9-4
  exempts. §9-4 did not name it, and the tests' synthetic stream did not contain it;
- with `created` exempt as well, the stream part passes, and so does every part of I.
The registered reading stays: I "fails", the package reads "incomplete (I)", and under §3.1 no fine arm launches. P3 is a readable miss
under the registered reader. A corrected stream rule (the header's `created` exempt, tests first), a post hoc I2, and the fine arms on I2
would be a post-failure amendment: "pass after a post-failure correction of gate I's stream rule", not a registered pass.

**8-5. The post-failure amendment (Arik's call 2026-11-12: "Correct the rule, go on"; logged before any affected build or stage).**
- **The corrected stream rule.** In §9-4's stream part, the header's `created` timestamp is exempt as well as the caller's `prereg`, `arm`
  and `change`. Every other header field and every record must still be equal. No other part of I changes.
- **Tests first.** U6 is amended: a changed `created` passes; a changed `settings` field fails. U13 is amended for the new order. They fail
  before the code.
- **Stages.** B2 (the test files and a new manifest, `W4b2u_B2.json`; the shared code is unchanged since B, so B's network and cases suite
  results stand, and B2 checks that the shared files are unchanged) → I2 (gate I with the corrected stream rule, labelled post hoc,
  `W4b2u_I2.json`) → H, Q, Q_K, Q_T, and R_h (N passed), only if I2 passes → their meters → E → summary. Every stage after B2 binds to B2's
  manifest and provenance. The registered B, A, N, C_id, M_Cid and I records stay in the archive unchanged.
- **Scoring and reading.** P3 is a readable miss under the registered I and is reported again under I2 (post hoc), apart. The decision row
  is labelled "after the post-failure amendment §8-5". A pass through I2 is "pass after a post-failure correction of gate I's stream
  rule", not a registered pass.

**8-6. Two findings after the fine arms' meters, before E (logged 2026-11-12; the continuation waits for Arik's call).** All five fine arms
ran complete: t_b reached, no flag, rung 0 on every chunk, no native failure, and every booked step count equal to stage A's (H 3,090,
R_h 3,090 on its pieces, Q 3,485, Q_K 6,126, Q_T 3,485). The meters of H and Q_K pass.
1. **A no-solve terminal step that the inherited parser reads as "bad" (Q and Q_T).** Fine chunk 294 (the third quarter of parent 73,
   1,016 µd) books 9 steps: 8 × 127 µd to the dump at 0.001016 d, then a 9th step of 2.168404e-19 d, below ParFlow's time epsilon (the
   float residue that stage A's clock model also produces: it predicted 9 steps here). Its KINSOL block has no norm line, Nonlin. Its. 0
   and Func. Evals 0. W4b-2k's `history` accepts a zero-iteration block only with its printed initial norm (its §8-1), so it reads this
   block "bad". The booked and replay KINSOL logs are byte-identical and the step tables equal. It occurs in the three evaluations of
   chunk 294 on Q and on Q_T, and nowhere on C_id, H, R_h or Q_K. Under the registered readers the meters' log comparison and norm gate
   read "incomplete (history)" on chunk 294, so V fails on Q and Q_T; S_QH, I_Q and T_Q then read "incomplete"; and the clocks of Q and
   Q_T read an arithmetic mismatch there (8 solver blocks against 9 solve attempts), an open audit.
2. **R_h's meter crashed after replaying all 160 pieces: my build defect.** The aggregation onto the coupled chunks treated each record's
   `c_R` as a list; it is a float. My U16 fixture had the same wrong shape. `W4b2u_M_Rh.json` holds only its header; `M_Rh_meter.npz` and
   `M_Rh_pieces_meter.npz` were written. Under §9-17 the failed stage keeps its record, and a repair is a separately named stage.
Under the registered readers, V fails on Q and Q_T and is unread on R_h. Only S_HC is readable, and the decision would read "incomplete".

**8-7. The post-failure amendment (Arik's call 2026-11-12: "Fix both, then E"; logged before any affected build or stage).**
- **The no-solve terminal step.** A KINSOL block is read as a no-solve terminal step, a success with no iteration and no printed norm, only
  when all of these hold: it prints no norm line; its Iteration column shows Nonlin. Its. 0 and Func. Evals 0; it prints its fnormtol; it
  is the last block of its log; and the run's last step-table step is below ParFlow's time epsilon (`y.TIME_EPSILON`, 1.19e-6 d). Every
  other block keeps W4b-2k's reading. In the norm gate, the L2-against-print check does not apply to such a step (there is no print);
  the max-norm check (max |F| <= fnormtol) still applies to its rebuilt closure. The rule is applied by wrapping W4b-2k's `history` and
  `_norms_core` inside the repaired meters and in E's clock reader; W4b-2k's code is not changed.
- **R_h's aggregation.** Each piece record's `c_R` and `resid_ss_meter` are floats, summed per coupled chunk.
- **Tests first.** The rule on the real block pattern and on four near misses (a block that is not last, one function evaluation, a
  step above the epsilon, a printed norm); the norm gate with a no-solve step (a pass and a failing max-norm); U16's fixture corrected to
  float `c_R`; the meter selection and M2's refusals. They fail before the code.
- **Stages.** B3 (the test files and a new manifest; the shared code unchanged since B) → M2 for Q, Q_T and R_h (fresh directories
  `M2_<arm>`, records `W4b2u_M2_<arm>.json`; the same replays as the registered meters, with the rule and the fixed sum) → E (reading M2
  where it exists, the registered meter elsewhere) → summary. Every stage after B3 binds to B3. The registered meter records stay in the
  archive unchanged. H's, Q_K's and C_id's meters contain no such block, so the rule cannot change their reading.
- **What it can mean.** The readings of Q, Q_T and R_h through M2 are "after a post-failure correction of the KINSOL parser (§8-7)", not
  registered readings. The decision row carries §8-5's and §8-7's labels.

**8-8. Two reader defects found after E, in reported quantities (logged 2026-11-12 after E; neither gates a reading).**
1. **H against R_h's clock.** E reports 80 of 160 native runs "differing". The cause is `booked_native`: on H (and Q's arms) it gives
   every fine chunk piece 0, not its index within the parent, so the (parent, piece) identity of H's second halves differs from R_h's
   piece 1. Read only, after E: all 160 booked native runs of H and R_h have equal seeds and equal step vectors, as F4 predicted.
2. **The caffeinate assertion.** The provenance records "asserted: False" on every launch. Every launch command used `caffeinate -s -i`,
   but on macOS caffeinate runs as a child of the command and asserts "on behalf of" its process ID (checked on 2026-11-12 with
   `pmset -g assertions`). The detector looked at the parent processes only. The launch commands are in the launcher scripts and the
   stage logs.
Both are fixed for reuse with tests first in the landed-review integration. No reading changes.

**8-9. B4 fails its manifest because I edited this file while B4 ran: my conduct error (logged 2026-11-13 after B4, before B5 and before
any later stage).** B4 (`W4b2u_B4.json`, on AC, 08:00:37 to 08:41:37) passes every test: U 212 passed, network 666 passed and 2
skipped, cases 207 passed. Its manifest fails for one cause only: this file was modified in git. While B4 ran, I put the dated correction
marker into §8-4. This file is in the source closure (§1), and B reads the git status of the closure at its end. The gate did its job.
1. **B5 is B4 again, with no change to the rule:** the same three suites, the same manifest and the same closure, from a clean tree. It
   writes a new file (`W4b2u_B5.json`), because a written record is never rewritten. The later stages and the review stage bind to B5
   (`B_KEY`). B4 stays in the archive and in the binding inventory as a failed gate. No reading uses B4.
2. **The code change is the key only,** with the test first (U31) and the fixtures that stand for a passed B moved to B5.
3. **I take this as a rerun of an unchanged gate, not as a post-failure amendment,** because the rule, the suites and the closure do not
   change. If Arik reads it as an amendment, the review stage's outputs carry the label "after §8-9" and can be withdrawn.
4. **Conduct:** I do not edit a closure file while B5 runs, and I make no commit between B5 and the review stage (the review stage
   requires B5's git HEAD).
