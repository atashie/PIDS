# W4b-2z pre-registration — K′, the joint confirmation of the candidate H32′, with M41′ unchanged

**Date:** 2026-11-09, registered before any build or run.

**Parent:** the W4b-2y record (`validation/sanity/W4b-2y_seed_rule__2026-11-09.md`) §9.5 and §9.7; Codex's two landed W4b-2y
reviews (`validation/sanity/W4b-2y_critical_review_first__2026-11-09.md` §10 and `W4b-2y_critical_review__2026-11-09.md` §3 and §6,
both untracked); the W4b-2k record §9.5–§9.6; the W4b-2m record §8.5; the W4b-2x record §9.5.

**Registered on Arik's** "proceed" (2026-11-09), after the W4b-2y review integrations. W4b-2y's state is "change the rule" (R3, for
the reason "R0 not admissible"). For that state, §13-9 of the W4b-2y prereg permits this alternative: K′ with M41′ unchanged at /64,
the /128 stall stated, and a rule decision required before any /128 run. This package is that alternative. It is a confirmation of
the existing candidate, not a reinterpretation of W4b-2y's state. The build waits for Arik's call: build as registered, or a Codex
prereg review first.

**Status:** FINAL when committed. Deviations go in §8 before the affected gate or reading is evaluated.

**Label.** W4b-2z ("K′").

**The questions.** H32′ (radial fraction 1/128, host cap rnd(ΔK/32), 40 network substeps, host tolerance ×0.001) is the provisional
candidate C′ (W4b-2k). Its tolerance screen passes: H32″ − H32′ is at most 0.0058 b (W4b-2m). Its joint refinement is untested.
1. **K′.** When the radial step, the host cap and the network step are each refined once more, together, does the OBS vector move by
   more than b/3 from H32′? This is the registered joint confirmation (W4b-2h §3.4 and §9-2; W4b-2k record §9.6 (3); W4b-2m prereg §5).
2. **The clock.** Does K′'s host clock follow stage A's /64 chain (W4b-2y) at every chunk? Where it departs, is the cause a schedule
   change or a failure of the per-chunk clock arithmetic?
3. **K″ (conditional).** Only if K′ − H32′ passes: at K′'s settings, does ×0.001 → ×0.0001 move the OBS vector by more than b/3?
   This is the tolerance check at the finest setting, which comes before any qualification (W4b-2y record §9.5 (6)).

| run | radial fraction | host cap | network substeps | host tolerance | its reference | the reading |
|---|---|---|---|---|---|---|
| H32′ (archived, W4b-2k) | 1/128 | rnd(ΔK/32) | 40 | ×0.001 | — | the candidate C′ |
| **K′** | **1/256** | **rnd(ΔK/64)** | **80** | ×0.001 | H32′ | K′ − H32′, the joint confirmation (registered) |
| **K″** (only if K′ − H32′ reads "pass") | 1/256 | rnd(ΔK/64) | 80 | **×0.0001** | K′ | tolK = K″ − K′, the tolerance at the finest setting (registered) |

**The changes.** K′ is W4b-2k's run record for H32′ with exactly three fields changed together: `submodel_dt_frac` 1/256 (from
1/128), `host_max_step_frac` 1/64 (from 1/32) and `network_substeps` 80 (from 40). It keeps `host_tol_factor` 0.001. Everything else
is H32′'s: the schedule (K_fo's 80 chunks), the physics, the forcing, the initial state, the executable, the solver and linear-solver
settings, the retry ladder and the dump retries, the host's clock rules, and M41′ (the start step carried from the previous booked
chunk's last step, clamped to the chunk and then to the cap). **M41′ is not changed, and no startup rule and no tolerance is
substituted.** K″ is K′'s record with `host_tol_factor` 0.0001 and nothing else changed.

**A joint refinement, not a host-cap test** (W4b-2y second review §6). K′ − H32′ moves three controls at once. A pass does not show
that each component has converged, and it does not exclude cancellation between them (W4b-2m record §8.5). An exceedance does not
name an integrator.

**Archive:** `~/parflow-runs/w4b2z/` (fresh). Read only: `~/parflow-runs/w4b2k/` (H32′, H16′ and J2′, their meters, `W4b2k_E.json`,
`W4b2k_review.json`, `W4b2k_window.json`); `~/parflow-runs/w4b2m/` (H32″, `W4b2m_E.json`); `~/parflow-runs/w4b2y/W4b2y_A.json`
(the /64 chain); and, through the W4b-2k readers, `~/parflow-runs/w4b2h/`, `w4b2j/`, `w4b2i/`, `w4b2v/`, `w4b2q/`, `w4b2s/`.

Units: τ is W4b-2q's comparison tolerance; b = τ/9 per OBS item and τ/3 per event; times in d (s where marked); volumes in L. A seed
written as an integer n is n × 1e-06 d.

**Not in this package:** any change to M41′ (R3, a carry floor or any other startup rule); any /128 run; R3's coupled /32 and /64
pair; a tolerance level beyond ×0.0001; any physics; the coupling-interval package; a scored expectation at 0.29165 d (§3.7).

## 0. Facts read at registration (NOT predictions)

- **F1. The run path is unchanged since H32′.** `git diff 6c41a6f HEAD` is empty on W4b-2k's run path (`network/pids_network/`,
  `parflow/cases/w4b_ladder.py`, `w4b2i.py`, `w4b2v.py`, `w4b2q.py`, `w4b2s.py`, `w4b2r.py`, `pf_logs.py`, `w4b2j.py`, `w4b2h.py`,
  `w4b2k.py`). W4b-2m's F1 found W4b-2k's run construction unchanged from H32′'s launch revision `ad47951` to `6c41a6f`.
- **F2. The settings.** H32′ is (1/128, 1/32, 40, 0.001). J2′, (1/256, 1/16, 80, 0.001), is accepted (W4b-2k record §3): the radial
  fraction 1/256 and 80 network substeps have run at ×0.001 before, at host /16. The first decks of H16′ and J2′ are identical, so
  the radial and network settings are not host deck keys. The first decks of H16′ and H32′ differ only in `TimeStep.InitialStep` and
  `TimeStep.MaxStep` (0.000217 against 0.000108 d, in both keys).
- **F3. The clock prediction** (W4b-2y stage A, `W4b2y_A.json`, the chain "R0 /64" on H32′'s 80 chunk lengths, failure-free):
  5,251 booked steps, no dump retry, rung 0 on all 80 chunks, the first step at the cap in 37 chunks, the seed at the cap in 3. Chunk 0:
  seed and cap 5.4e-05 d. Chunk 73: seed 1.6e-05 d, cap 6.4e-05 d, 66 steps. Chunk 74: seed 3.8e-05 d, cap 3.26e-04 d, 69 steps.
  The model reproduces every booked chunk of H16′ and H32′ (A-I, 160 chunks), and Codex's independent reconstruction matched it. It
  assumes no failed solve and the same chunk lengths.
- **F4. H32′** (W4b-2k record §3): accepted; reached t_b; rung 0 on all 80 chunks; D, V, M40 (3,040) and strict M43 (80) pass; 2,723
  accepted host steps, with one dump retry at chunk 76; 5,784 Newton iterations (2.12 per step; H16′ and J2′ 2.30); 73 one-iteration
  steps (2.68 %); the full residual at t_b −0.00955 L (J2′ −0.00730 L). Against W‴: within budget except 35 items (H16's 22, and V_F
  rows 6–18 at 0.167 d). Every event record within: 57 both-observed pairs within, 23 not both observed, no censoring change, the 15
  named within. Process duration 1,236 s (with two other runs); meter 69 s.
- **F5. The earlier refinements at ×0.001** (W4b-2k record §4; W4b-2m). host′ = H32′ − H16′ exceeds: 37 items above b/3, all at
  0.29165 d (the largest 0.559 b, depth row 8). At the other seven endpoints its largest is 0.329 b (depth row 18, 0.333 d).
  rn′ = J2′ − H16′ passes, at most 0.240 b over all keys. tol32 = H32″ − H32′ passes, at most 0.0058 b; tol16 and tolJ2 at most 0.011 b.
- **F6. The window** (W4b-2k record §9.5). The sump pond at the end of chunk 73 is 0.3289 L at /16 and 0.4369 L at /32. Chunk 74's 19
  dry-out cells remove it, and chunk 75 delivers it. At 0.29165 d, H32′ holds 0.093 L more trench water than H16′ (+0.419 b on V_F
  total).
- **F7. Frozen context, not forecasts** (W4b-2y record §0, §9.4 and §9.7; W4b-2m record §2 and §8). At chunk 73 with frozen inputs, R0's
  /32 → /64 change is +0.0125 L, and at the base unit the pond still rises 0.0243 L from /64 to /512. W4b-2m's projection for K′
  was 0.062 b (0.160 b in another replay family). These numbers hold the start states and the sources fixed. K′ regenerates both.
  None of them is an expectation here (§3.7).
- **F8. The costs** (W4b-2k record §1; W4b-2m record). With the three runs together, H16′ took 1,163 s, H32′ 1,236 s and J2′
  1,775 s. H32″ took 19.3 min alone. So at /16 the radial and network refinement cost about 1.5 times, and the host cap /16 → /32
  about 6 %. These durations are not a runtime estimate for K′. The meters took 45–69 s.

## 1. Stages and order

B → K′ → M_K′ (its meter) → E → [K″ → M_K″ → EK, only if E's comparison reads "pass"] → summary → the record.

- K′'s meter launches as soon as K′ ends (no wait for a notification, W4b-2k record §1).
- K″ launches only after E is written and E's registered comparison K′ − H32′ reads "pass". Otherwise K″, its meter and EK do not
  run, and P7 is not scoreable.
- Each run directory is fresh. A JSON once written is never rewritten.
- `pmset -g batt` is read before and after every launch (B, K′, M_K′, K″, M_K″), and each JSON stores the readings. A launch on
  battery needs `--battery-deviation` naming its W4b-2z §8 entry, logged before the launch, and Arik's explicit authorization. Long
  stages run under `caffeinate -s -i`.
- **The binding** (W4b-2y second review §5). Every launching stage refuses unless git HEAD, the run path's status and the driver's
  sha256 equal B's record. E and EK record the sha256 of every archive file they read. The summary reads those files again and
  reports any changed hash.

## 2. The runs, the driver and B

- **K′:** W4b-2k's `_arm_record("H32p")` with `submodel_dt_frac` 1/256, `host_max_step_frac` 1/64, `network_substeps` 80 and its own
  names; W4b-2j's `_arm_run` through W4b-2k's `_as_j`, unchanged. Wall cap 240 min.
- **K″:** K′'s record with `host_tol_factor` 0.0001 and its own names. Wall cap 240 min.
- **The meters:** as W4b-2k's `stage_M` (W4b-2m's copy): every booked chunk to t_b replayed, M-I1 and M-I2, each replay's log
  reconciled with the booked chunk's, and the norm gate. Deadline 15 min each.
- **The driver** `parflow/cases/w4b2z.py` reuses by import, unchanged: W4b-2k's construction, gates, readers, screen, window reader
  and meter loop; W4b-2m's tolerance gate; W4b-2y's clock model (`clock`, `rule_carry`, `seed_of`, `booked_chain`, `gate_A1`) and its
  input binding. Its own code: K′'s and K″'s records, the deck gates, the clock reading (§3.3), the rain-off follow-through (§3.5), the
  decision row (§5) and the scoring.
- **The tests** `network/tests/test_w4b2z.py` are written before the code, and each fails before it:
  - **U1** K′'s arguments equal H32′'s apart from the three registered fields and the names; K″'s equal K′'s apart from
    `host_tol_factor` and the names; a record with any other field changed is refused.
  - **U2** the deck gates (§3.1): K′'s first deck against H32′'s, K″'s against K′'s, every later deck's `MaxStep` and tolerance; each
    wrong piece fails alone.
  - **U3** the clock reading (§3.3) on synthetic ledgers: "as predicted"; a departure caused by a chunk length, a failed solve, a
    dump retry and a rung, each with the per-chunk arithmetic holding; an arithmetic failure; "unread"; the first departure and its
    cause recorded.
  - **U4** K′ − H32′ and tolK in their three states, with V needed on both members; the descriptive comparisons never gate.
  - **U5** the decision row for each row of §5.
  - **U6** the order: no K′ without B; no E without K′ and its meter; no K″ unless E reads "pass"; no EK without K″ and its meter; a
    second K′ or K″ refused.
  - **U7** the power gate at every launch, `main` forwarding the deviation, and the binding: a changed HEAD, status or driver refuses
    a launch with HEAD and status otherwise equal.
  - **U8** the rain-off follow-through (§3.5) on a synthetic archive: the window rows, the dense comparison at common times (a time
    mismatch unread), and the far pressures from `iterates.json`.
  - **U9** the scoring, clause by clause, with missing, nonfinite or invalid evidence unread (W4b-2y record §9.3 and §9.7).
  - **U10** the meter deadline, read before each launch and after each meter, and the process-group kill on a fake child.
- **B** runs `test_w4b2z.py`, `test_w4b2y.py`, `test_w4b2m.py`, `test_w4b2k.py`, `test_w4b2h.py` and `test_w4b2j.py`. If the build
  changes shared code, B also runs the network and cases suites, and a deviation is logged before any run.

## 3. Gates and readings

### 3.1 The deck gates (D)

- **K′:** its first deck (`c0000a0.pfidb`) equals H32′'s in every key except `TimeStep.InitialStep` and `TimeStep.MaxStep`
  (5.4e-05 d each, against 0.000108 d; F2, F3). Every deck it writes has `TimeStep.MaxStep` = rnd(ΔK_k/64) for its chunk k, and the
  tolerance of `ladder_settings` at its rung with factor 0.001.
- **K″:** its first deck equals K′'s in every key except `Solver.Nonlinear.ResidualTol` (1e-10 against 1e-09). Every deck has the
  tolerance at its rung with factor 0.0001 (rung 2 at 1e-09, W4b-2m F2).

If D fails, every reading of that run is "incomplete (D)".

### 3.2 Acceptance and V (each run)

As W4b-2k §3.2 and §9-1, with the readers as hardened at `6c41a6f`: A1–A10 with the rung rule; A6 at every endpoint (at most 2/3 L,
never relaxed); M40 (3,040 records, 38 per chunk); strict M43 with the run's own substeps (80); and V (D; no rung-2 chunk; t_b
reached; every booked chunk metered by distinct chunk records; M-I1 and M-I2; the logs reconciled; the norm gate). **Complete**
means: ran; acceptance exactly "accepted"; t_b reached; no flagged chunk; no rung-2 chunk; all 8 endpoints read; D passes; V holds.

Reported beside each run: the accepted host steps, the Newton iterations, the one-iteration share, the full residual at t_b and at
each endpoint, the dump retries and the failed solves; OBS and events against W‴, with the exception set compared to H32′'s 35.

### 3.3 The clock reading (registered and reported; it gates no comparison)

For each of K′'s 80 booked chunks, from its ledger, deck and log: the carry (the previous booked chunk's printed last step; for
chunk 0, ΔK_0/5), the written seed, the cap, the first accepted step, the last full step, the terminal remainder, the steps, the rung,
the dump retries, the rejections in the booked name, and the failed solves (a halving in the step table, or a nonlinear failure in
the log).

Two checks:
- **The chain prediction:** each chunk against stage A's chain "R0 /64" (F3), by W4b-2y's `gate_A1` (the seed within 1e-12 d and
  the deck's float strings, the rung and dump retry, the step count, every accepted step within 1e-06 relative), and the chunk length
  against A's (within 1e-12 d).
- **The per-chunk arithmetic:** each chunk against the clock model given its own actual carry, cap, stop, rung, dump retry and
  failed solves (`rule_carry`, `seed_of` and `clock` with `fails`). This check is conditional on what happened before the chunk.

The states:
- **"as predicted":** every chunk passes the chain prediction, and no solve failed. Stage A's /64 chain is then confirmed for K′.
- **"departs at chunk n (cause)":** n is the first chunk that fails the chain prediction, and every chunk passes the per-chunk
  arithmetic. The cause is read at n, in this order: "chunk length", "failed solve", "dump retry", "rung", "other".
- **"arithmetic fails at chunk m":** some chunk fails the per-chunk arithmetic. This is a failure of the clock model, not a
  schedule change. The first chain departure is reported beside it.
- **"unread":** a chunk's deck, log or ledger row cannot be read.

A departure with the arithmetic holding is a schedule change: the run took another path, for example after a failed solve, and the
clock arithmetic still explains every chunk. A departure invalidates only the confirmation of stage A's chain premise (W4b-2y record
§9.5). The coupled run stays subject to its own acceptance. Chunks 73 and 74 are reported in full in every state: K′'s actual seeds
are read, not assumed (W4b-2m record §8.5).

### 3.4 The comparison K′ − H32′ (registered)

**K′ − H32′** by W4b-2k's `screen` (W4b-2h's `compare` with D): "pass", "exceeds" or "incomplete" at b/3 on the 1,640 frozen keys,
with V needed on both members (W4b-2m's `tol_gate`; H32′'s V from `W4b2k_review.json`, else `W4b2k_E.json`). Its state "pass" is
**"confirmed at C′ (finite joint check)"**. b/3 is a chosen screen, not an error bound (W4b-2h §9-5).

Reported beside, with no gate: the largest |d|/b and its item; the counts above b/6 and b/3; the signed d/b on the 8 settlement
rows; the largest |d|/b at each endpoint; K′ − H32′ at each of the 37 host′ items (0.29165 d); the items above b/3, listed by endpoint
and observable; and the event comparisons at b/3 (descriptive, with the resolution check on, W4b-2h §9-3).

### 3.5 The rain-off follow-through (reported; gating nothing)

For K′ beside H32′ (and H16′ and J2′ from the archive), by W4b-2k's `window_rows` on chunks 72–76:
- chunk 73: the sump pond at its start and at its end;
- chunk 74: the dry-out cells, the deviation field (the captured remainder), the trench volume at its end, and the far pressures
  ψ_far at its end (the archived `Psi_in` of chunk 75, iterate 0, attempt 0: 19 segments × 4 band layers) as K′ − H32′, with the
  largest |Δ| and where it is;
- chunk 75: the requested source (the exchange), the booked source and the trench volume at its end;
- the dense trench volume (M43) from 0.249984 to 0.291650 d, as (K′ − H32′)/b on the total and on row 8, with b the V_F b at
  0.29165 d. It is read at H32′'s 40-substep times, which are K′'s even substeps. A time mismatch above 1e-12 d makes it unread;
- the later coupled response: K′ − H32′ on the V_F total and on the depth mean at 0.29165, 0.333 and 0.375 d.

F7's frozen values are printed beside these as context. They are not forecasts, and no reading compares them.

### 3.6 The tolerance check at the finest setting (registered; only if K″ runs)

**tolK = K″ − K′** by the same screen, with V needed on both members: "pass", "exceeds" or "incomplete". **K′'s tolerance status**
is "pass (×0.001 against ×0.0001 at the finest setting)" on "pass", "exceeds" on "exceeds", and "untested" otherwise or when K″ does
not run. It is a sensitivity screen. It does not show that ×0.001 or ×0.0001 is accurate. Reported beside: §3.4's items for tolK,
and K″'s clock against K′'s (descriptive).

### 3.7 No expectation at 0.29165 d

No scored expectation is drawn for 0.29165 d, the endpoint of host′'s 37 exceedances (W4b-2x record §9.5; W4b-2y second review
§3). The frozen chunk-73 numbers, the readable frozen reference and the 0.062 b projection do not predict K′. K′ − H32′ at 0.29165 d
is read by §3.4's registered screen, as at every other endpoint, and reported in full.

### 3.8 The descriptive comparisons (gating nothing)

Each states its changed controls:
- K′ − J2′: the host cap /16 → /64 (two halvings) at radial 1/256 and 80 substeps;
- K′ − H16′: all three controls, the host cap by two halvings;
- K′ − H32″, and K″ − H32″ when K″ runs: mixed-control comparisons (the joint refinement, and for K′ the tolerance as well).

Each gives the largest |d|/b and its item, the counts above b/6 and b/3, and the 8 settlement rows. No state is read.

### 3.9 The package reading

One line per part: K′ against W‴; the clock reading; K′ − H32′ ("confirmed at C′ (finite joint check)", "exceeds" or "incomplete");
K′'s tolerance status; the decision row of §5.

### 3.10 Predictions (registered; separate from the readings)

Each prediction is scored clause by clause: a miss if any clause is a readable miss, a hit if every clause is a readable hit, else
not scoreable. Missing, nonfinite or invalid evidence makes a clause unread (for example, an incomplete run or a failed V).

- **P1.** B passes on its first reading (high).
- **P2.** K′ is complete: D passes; it reaches t_b accepted, with no flag and rung 0 on all 80 chunks; M40 and strict M43 pass; V holds
  (moderate). Basis: H32′ and J2′ met all of these at ×0.001 (F2, F4).
- **P3.** The clock reads "as predicted", with 5,251 booked host steps, the chunk-73 seed 1.6e-05 d and the chunk-74 seed 3.8e-05 d
  (moderate). Four clauses. Basis: the same model reproduces all 160 booked chunks of H16′ and H32′, neither with a failed solve (F3).
  The host clock depends on the seed, the cap, the stop and the failures, not on the radial or network settings.
- **P4.** K′ − H32′ is within b/3 on every comparable item at the seven endpoints other than 0.29165 d (low–moderate). Seven clauses,
  one per endpoint. Basis: coupled evidence only. At those endpoints, host′ (/16 → /32) is at most 0.329 b, and rn′ (the radial and
  network refinement at /16) is at most 0.240 b over all keys (F5). Neither was measured at /32, and their effects can add.
- **P5.** K′'s full residual at t_b is within ±0.05 L, and A6 passes at every endpoint (moderate). Basis: H32′ −0.0096 L and J2′
  −0.0073 L at ×0.001 (F4). K′ takes about twice H32′'s host steps.
- **P6.** K′'s accepted Newton iterations lie in 8,000–12,500 (1.52–2.38 per step at 5,251 steps), and at most 10 % of its accepted
  steps stop after one iteration (low–moderate). Basis: 2.30 iterations per step at /16 and 2.12 at /32 (F4).
- **P7.** If K″ runs, it is complete, and tolK reads "pass" with the largest |d| at most 0.05 b (moderate). Basis: tol32 0.0058 b,
  tol16 and tolJ2 0.011 b (F5). Not scoreable if K″ does not run.
- **P8.** Every event record of K′ against W‴ is read, every both-observed pair is within, no censoring changes, and the 15 named
  depletions are within (moderate). Basis: H16′, H32′ and J2′ all met this (F4).

The predictions overlap (P3's clauses; P2 and P5 both touch the acceptance). Their hits are not independent confirmations.

## 4. Costs, caps, conduct

- B: about 3–4 min (the six test files).
- K′: no archived duration is like for like (F8). Wall cap 240 min. Its meter: deadline 15 min.
- K″, if it runs: wall cap 240 min. Its meter: deadline 15 min.
- E, EK and the summary: archive only, seconds each.
- A cap or deadline reached stops the stage with a record. The run is then read as incomplete, and it is not extended.
- Power, caffeinate, fresh directories, write-once JSONs, and no push: as §1.

## 5. What comes out, and the decisions it feeds (each Arik's call)

| K′ − H32′ | tolK | what it supports | next (Arik's call) |
|---|---|---|---|
| pass | pass | H32′ stays the provisional candidate, now supported by one finite joint check on K_fo's schedule, with ×0.001 screened at the finest setting. It is not an accuracy claim; it does not show each component converged; it does not exclude cancellation | the coupling-interval package at C′'s physical controls, with its fine-schedule inner check (W4b-2h §9-9) |
| pass | exceeds | the joint check passes at ×0.001, but ×0.001 → ×0.0001 at K′ moves items above b/3: the candidate is not tolerance-screened at the finest setting | a registered tolerance decision (for example, common-tolerance comparisons such as K″ − H32″) before any qualification |
| pass | incomplete | the joint check passes; the tolerance at K′ is untested | resolve K″; no qualification |
| exceeds | (K″ not run) | the joint refinement moves the listed items by more than b/3. The qualification stays open. This names no integrator, and it does not show the startup responsible | one of: R3's own coupled /32 and /64 pair, with all radial, network and tolerance controls stated (H32′ cannot be R3's /32 member); a registration on the listed observables; K′ as an explicitly unqualified working candidate |
| incomplete | (K″ not run) | no comparison reading | resolve the run, acceptance, meter or reader problem |

In every row, no /128 run under unchanged M41′ and no carry floor is permitted without a separately registered rule decision first
(W4b-2y record §9.5 (7)). The clock reading qualifies every row: if it departs, stage A's chain premise is not confirmed, and the row
rests on K′'s own acceptance. The 37 host′ exceedances stay historical exceedances in every row.

## 6. Not done here

A change to M41′; R3's coupled pair; a carry floor; any /128 run; a further host level or any other refinement; the coupling
interval; any physics; a tolerance level beyond ×0.0001; any reading of the frozen values as forecasts.

## 7. Open questions this registration does not answer

- Whether each of the three refinements is small alone at /32: K′ moves them together.
- Whether the host cap's effect at the rain-off transient has converged. The frozen base-unit pond still rises from /64 to /512 (F7).
- Whether R3 or a carry floor would change the coupled result.
- Whether a pass at b/3 on K_fo's schedule holds on another schedule.

## 8. Deviations

None yet.
