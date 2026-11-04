# W4b-2m pre-registration — the tolerance at the candidate, and the rain-off pond at finer host steps

**Date:** 2026-11-03, registered before any build or run.

**Parent:** the W4b-2k record (`validation/sanity/W4b-2k_host_tolerance__2026-11-03.md`), §9.5–§9.6, and Codex's review of the
landed W4b-2k package (`validation/sanity/W4b-2k_critical_review__2026-11-03.md`, untracked), §4 and §12.

**Registered on Arik's** "integrate and proceed" (2026-11-03). The build waits for Arik's call: build as registered, or a Codex
prereg review first.

**Status:** FINAL when committed. Deviations go in §8 before the affected gate or reading is evaluated.

**Built 2026-11-03** on Arik's "build as registered": tests U1–U8 first (`19a2a4a`, all eight failing before the code); the
driver `parflow/cases/w4b2m.py` (`4bd99d6`). No shared code changed. Nothing run.

**Landed 2026-11-03** (`validation/sanity/W4b-2m_candidate_tolerance__2026-11-03.md`), all launches on battery under §8-1. tol32
passes (H32″ − H32′ at most 0.0058 b); C′'s tolerance status is "pass (×0.001 against ×0.0001 at /32)"; H32″ is accepted with
residual −0.00103 L. W reads "mixed" (the chunk-73 pond remainder rises 0.0160, 0.0133, 0.0092 L per halving of MaxStep); the
local /16 → /32 check misses (0.0373 L: the chunk's first step also matters); the projection for K′ is about 0.062 b at 0.292 d.
P3, P4, P7 miss; the other 7 hit.

**Review 2026-11-04.** Codex's review of the landed package (`validation/sanity/W4b-2m_critical_review__2026-11-04.md`, untracked)
recommends accept with corrections; it is integrated in the record's §8 on Arik's "integrate the review". The readings and scores
stand. Corrected: "the chunk's first step also matters" above is withdrawn as an attribution (the start state, the seed and the
forcing are confounded in the local check); the projection is a conditional calculation, not K′'s expectation. The registered
§5 row for W "mixed" governs: a registration on the host step at the rain-off transient comes before K′. The driver's tolerance
gate now needs V on both members (§3.2–§3.3 as registered; tests U9–U14, `b2d5420`; code `6155096`).

**Label.** W4b-2m ("the candidate's tolerance").

**The questions.** W4b-2k names H32′ (1/128, rnd(ΔK/32), 40, host tolerance ×0.001) as the provisional candidate, with its
tolerance status untested: its ×0.01 twin H32 is not accepted. Its host screen against H16′ exceeds at one endpoint, 0.29165 d,
and the archive traces that exceedance to one transient: the sump pond left at the end of chunk 73, the first chunk after the
rain ends (0.329 L at /16, 0.437 L at /32). This package asks:
1. **T.** At the candidate's settings, does tightening the host tolerance once more (×0.001 → ×0.0001) move the OBS vector by
   more than b/3? This is the review's next step (§12 (2)).
2. **W.** With chunk 73's start state and forcing fixed, does the sump pond's remainder settle as the host step shrinks below
   /32? This is a cheap local check (W4b-2k record §9.6); it prices what K′ (host /64) would face at 0.292 d.

| run | what it is | host tolerance | its reference | the reading it makes |
|---|---|---|---|---|
| W32 | H32′'s booked chunk 73 replayed from its archived start, `step_div` 1, 2, 4, 8 (host MaxStep /32, /64, /128, /256) | ×0.001 (the deck's) | H32′'s ledger | the pond ladder (reported) |
| W16 | the same for H16′'s chunk 73 (MaxStep /16, /32, /64, /128) | ×0.001 | H16′'s ledger | the local /16 → /32 check (reported) |
| H32″ | 1/128, rnd(ΔK/32), 40 | **×0.0001** | H32′ | tol32 = H32″ − H32′: the tolerance at the candidate |

**One change for T.** H32″ is W4b-2k's run record for H32′ with `host_tol_factor` 0.0001 in place of 0.001. Everything else is
H32′'s: the schedule, the radial and network controls, the forcing, the initial state, the executable, the solver and
linear-solver settings, the retry ladder and the dump retries, the clock rules and M41′'s clamps. **For W,** the one change per
replay is `step_div` (W4b-2q's `replay_db`: `InitialStep` and `MaxStep` divided by it), with the archived deck's tolerance kept.

**Archive:** `~/parflow-runs/w4b2m/` (fresh). Read only: `~/parflow-runs/w4b2k/` (H16′, H32′, J2′, their meters and JSONs) and,
through the W4b-2k readers, `~/parflow-runs/w4b2h/`, `w4b2j/`, `w4b2i/`, `w4b2v/`, `w4b2q/`, `w4b2s/`.

Units: τ is W4b-2q's comparison tolerance; b = τ/9 per OBS item, τ/3 per event; times in d; volumes in L.

**Not in this package:** K′, the joint confirmation at the candidate; H16″ or J2″ (×0.0001 at /16); any solver-setting change;
any local or adaptive host step at the rain-off transient; a further tolerance level; any physics; an extrapolation used as a
result.

## 0. Facts read at registration (NOT predictions)

- **F1. The run path is unchanged since H32′ ran.** `git diff cf01aa8` is empty on the shared run path (`network/pids_network/`,
  `parflow/cases/w4b_ladder.py`, `w4b2i.py`, `w4b2v.py`, `w4b2q.py`, `w4b2s.py`, `w4b2r.py`, `pf_logs.py`). In `w4b2k.py`, an AST
  comparison against H32′'s launch revision `ad47951` (launched at `7e8adb1`) finds the run construction unchanged (`_arm_record`,
  `_as_j`, `_arm_run`, `_finish`, `stage_run`, `deck_gate_coupled`, `run_child`, `run_replay_bounded`, `_meter_chunk`); the changed
  functions are readers, gates and loops (the review integration `6c41a6f`).
- **F2. The tolerance.** `ladder_settings` at `tol_factor` 0.0001 gives 1e-10 at rungs 0, 1 and 3, and 1e-9 at rung 2. So a rung-2
  chunk of H32″ runs at H32′'s rung-0 tolerance (V excludes rung-2 chunks, W4b-2k §9-1).
- **F3. H32′** (W4b-2k record §3, at ×0.001): accepted; 2,723 accepted host steps with one dump retry at chunk 76; 5,784 accepted
  Newton iterations; 73 one-iteration steps (2.68 %); full residual at t_b −0.00955 L; process duration 1,236 s with two other runs;
  meter 69 s. Its OBS against W‴: within budget except 35 items; every event record within.
- **F4. The tolerance screens before** (W4b-2k §4): ×0.01 → ×0.001 at /16 moves H16 and J2 by at most 0.0110 b. At /32 no accepted
  ×0.01 run exists; the descriptive H32′ − H32 (H32 read as if accepted) reaches 1.63 b, carrying H32's unaccepted balance.
- **F5. The window** (W4b-2k record §9.5): the sumps hold 9.89 L of pond at the start of chunk 73 (0.249984 d) in every run; at its
  end (0.254050 d) 0.328883 L at /16 (H16′; 0.3289 in H16, J2, J2′) and 0.436900 L at /32 (H32′; 0.4377 in H32). The tolerance moves
  it by less than 0.001 L, and the radial and network refinement by about 1e-5 L. Chunk 74's dry-out deviation removes it, and it
  reaches the trench in chunk 75: +0.093 L at 0.29165 d, +0.419 b on V_F total.
- **F6. The chunk-73 decks.** H16′: `InitialStep` 0.000205, `MaxStep` 0.000254, 17 accepted steps. H32′: `InitialStep` 1.7e-05 (M41′'s
  carried-step clamp), `MaxStep` 0.000127, 36 steps. So `step_div` 2 on H16′'s deck matches H32′'s MaxStep but not its InitialStep.
- **F7. The replay meter reads the pond.** W4b-2q's `chunk_meter` end state (`_end_quantities`, `R_pond` summed over the rows) on
  W4b-2k's meter replays of chunk 73 equals the ledger's `pond_sump` (0.3288834 and 0.4369002 L), with M-I1 exact, in 0.73 s and
  1.09 s.

## 1. Stages and order

B → W (W32 and W16, one process) → EW (W's reading) → H32″ → its meter → E → summary → the record. W gates nothing for T: H32″
launches after B whatever W reads.

- Each run directory is fresh, and a JSON once written is not rewritten.
- `pmset -g batt` is read before every launch: B, W, H32″ and its meter. A launch on battery needs `--battery-deviation` naming its
  W4b-2m §8 entry, logged before the launch. Long stages run under `caffeinate -s -i`.
- A launcher check outside a stage, if any, keeps a small result record (power, command, duration, return code, process check)
  (W4b-2k review §11).

## 2. The runs, the driver and B

- **H32″:** W4b-2k's `_arm_record("H32p")` with `host_tol_factor` 0.0001 and its own names; W4b-2j's `_arm_run` by W4b-2k's `_as_j`,
  unchanged. Cap 180 min.
- **W32, W16:** each twin's booked chunk 73 (its archived deck and start state, read only) replayed by W4b-2q's `stage_replay` with
  `tol_mult` 1 and `step_div` s ∈ {1, 2, 4, 8}, through W4b-2k's bounded launcher (`run_replay_bounded`: its own process group,
  killed as a group). Metered by `chunk_meter`, with the end quantities and the norm gate (W4b-2k §9-2 as hardened, `6c41a6f`). The
  identity gates (M-I1 against the archived end state) are on for s = 1 only.
- **The meter of H32″:** as W4b-2k's `stage_M` (all booked chunks to t_b, M-I1 and M-I2, each replay's log reconciled with the booked
  chunk's, the norm gate), deadline 15 min.
- **The driver** `parflow/cases/w4b2m.py` reuses W4b-2k's construction, gates and readers by import, unchanged. Its own code: the W
  loop with `step_div` (W4b-2k's `replay_set` fixes `step_div` 1), W's deck gate with `step_div`, W's reading, tol32 and the tolerance
  status, the scoring.
- **The tests** `network/tests/test_w4b2m.py` are written before the code, and each fails before it:
  - **U1** H32″'s arguments equal H32′'s apart from `host_tol_factor` (0.0001 against 0.001) and the names; W's replays are
    `tol_mult` 1 with `step_div` 1, 2, 4, 8 and nothing else;
  - **U2** the deck gate for H32″ (factor 0.0001 against the twin's 0.001; rung 2 at 1e-9) and W's deck gate (exactly
    `replay_db`'s keys at `step_div` s, `ResidualTol` unchanged);
  - **U3** W's reading in its four states, the identity, and the reported quantities;
  - **U4** tol32 in its three states (W4b-2k's `screen`) and the tolerance status;
  - **U5** the order: no H32″ without B; no E without H32″ and its meter; W gates nothing;
  - **U6** the power gate at every launch, `main` forwarding the deviation, the provenance;
  - **U7** the scoring, clause by clause (W4b-2k §9-6);
  - **U8** W's deadline (10 min over the eight replays, read before each launch and after each meter) and the process-group kill on
    a fake child.
- **B** runs `test_w4b2m.py`, `test_w4b2k.py`, `test_w4b2h.py` and `test_w4b2j.py`. If the build changes shared code, B also runs the
  network and cases suites, and a deviation is logged before any run.

## 3. Gates and readings

### 3.1 The deck gates

- **H32″:** its first deck (`c0000a0.pfidb`) equals H32′'s in every key except `Solver.Nonlinear.ResidualTol` (1e-10 against 1e-9).
  Every deck it writes has `ladder_settings`' tolerance at its rung with factor 0.0001.
- **Each W replay:** its deck differs from the archived booked deck in exactly `replay_db(·, 1, s)`'s keys (`DumpInterval`, the print
  keys, and for s > 1 `InitialStep` and `MaxStep` divided by s), with `ResidualTol` unchanged.

If a deck gate fails, every reading of that run or replay is "incomplete (D)".

### 3.2 H32″'s acceptance and V

As W4b-2k (§3.2 and §9-1, with the readers as hardened at `6c41a6f`): A1–A10 with the rung rule, A6 at every endpoint (≤ 2/3 L,
never relaxed), M40, strict M43; V (D, no rung-2 chunk, reached t_b, every booked chunk metered by distinct chunk records, M-I1 and
M-I2, the logs reconciled, the norm gate). **Complete** means: ran; acceptance exactly "accepted"; reached t_b; no flagged chunk; no
rung-2 chunk; all 8 endpoints read; D passes; V holds.

### 3.3 T: tol32 (registered)

**tol32 = H32″ − H32′** by W4b-2k's `screen` (W4b-2h's `compare` with D): "pass", "exceeds" or "incomplete" at b/3 on the 1,640
frozen keys; both members complete. "The tolerance small at the candidate" is its state "pass". b/3 is a chosen screen, not an
error bound.

**C′'s tolerance status** follows: "pass (×0.001 against ×0.0001 at /32)" on "pass"; "exceeds" on "exceeds"; "untested
(incomplete)" otherwise. It is a sensitivity screen; it does not show that ×0.001 or ×0.0001 is accurate.

Reported beside, with no gate: the largest |d|/b and its item; the counts above b/6 and b/3; the 8 settlement rows; the 37 items
at 0.29165 d; H32″'s full residual at t_b and at each endpoint, its accepted steps, Newton iterations and one-iteration share; its
events against W‴. Descriptive only: H32″ − H16′ (it changes the host cap and the tolerance together) and H32″ − H32 (H32 read as if
accepted, from the archive).

### 3.4 W: the pond ladder (registered as a reported reading; it gates nothing)

p_s is the sump pond at the end of chunk 73 in W32's replay at `step_div` s (host MaxStep /(32 s)); q_s is the same for W16 (/(16 s)).
The successive changes are d2 = p2 − p1, d3 = p4 − p2, d4 = p8 − p4.

| state | condition |
|---|---|
| **settling** | complete, \|d3\| ≤ \|d2\| / 2, and \|d4\| ≤ \|d3\| / 2 |
| **not settling** | complete, and \|d3\| ≥ \|d2\| or \|d4\| ≥ \|d3\| |
| **mixed** | complete, and neither row above holds |
| **incomplete** | anything else |

**Complete** means: all eight replays ran to their stop time and were metered; every W deck gate passes; the norm gate passes on
every replay; and the identity holds: p1 and q1 equal the ledger's `pond_sump` at the end of chunk 73 (0.436900 and 0.328883 L)
within 1e-9 L, with M-I1 exact against the archived end states.

Reported beside: the q-sequence; **the local /16 → /32 check** |q2 − p1| (does halving MaxStep locally, with H16′'s start and its own
InitialStep, reproduce the coupled /32 remainder?); when "settling", a first-order extrapolation of p (labelled an extrapolation,
not a result); and a **projection for K′**: d2 / (p1 − q1) × 0.419 b, the V_F-total response at 0.29165 d that host /64 would add if
the trench response is proportional to the delivered remainder (F5). The projection is an input to K′'s registration, not a
reading.

### 3.5 The package reading

One line each: W (its state, the local check, the projection); H32″ against W‴; tol32; C′'s tolerance status.

### 3.6 Predictions (registered; separate from the readings)

- **P1.** B passes on its first reading (high).
- **P2.** W's identity holds: p1 and q1 reproduce the ledger's 0.436900 and 0.328883 L within 1e-9 L, M-I1 exact (high).
- **P3.** The local /16 → /32 check: |q2 − 0.436900| ≤ 0.0108 L, a tenth of the coupled change (moderate). Reasoning: F5 says the
  remainder moves with the host cap only; F6 says `step_div` 2 matches the cap but not the start step.
- **P4.** W reads "settling", with d2 in [+0.03, +0.08] L (low–moderate). Reasoning: the remainder rose 0.108 L from /16 to /32; a
  first-order error halves the change per halving.
- **P5.** H32″ is complete: accepted, t_b reached, no flag, no rung-2 chunk, M40, strict M43, D and V; no native solver failure
  (moderate). Risk: A1 requires zero solver failures, and ×0.0001 may meet the linear solver's or the step tolerance's limits.
- **P6.** H32″'s accepted host steps are 2,723, with one dump retry at chunk 76 (moderate).
- **P7.** H32″'s accepted Newton iterations are in 6,300–9,000 (moderate). Reasoning: ×0.01 → ×0.001 added 9.5 % at /16 and 61 % at
  /32; at ×0.001 only 2.7 % of H32′'s steps stop after one iteration.
- **P8.** tol32 passes, with largest |d| ≤ 0.02 b (moderate). Reasoning: the decade before moved /16 by 0.011 b; at /32 it is
  unmeasured.
- **P9.** |H32″'s full residual at t_b| ≤ 0.003 L (moderate).
- **P10.** H32″ against W‴: within budget except 35 items, H32′'s 35 by key, and every event record within (moderate).

**Scoring** (W4b-2k §9-6): each prediction a set of clauses (hit, miss, unread); a miss if a clause is a readable miss; a hit if every
clause is a readable hit; else not scoreable. P6 and P7 are read when H32″ reaches t_b, whatever its acceptance. A miss stays a
miss.

## 4. Costs, caps, conduct

- **Estimates, not promises:** B ≈ 4 min; W ≈ 1 min (eight replays of one chunk: the step_div-8 replay of H32′'s chunk takes about 8
  times the 1.1 s base); H32″ ≈ 20–35 min alone (H32′ took 1,236 s with two other runs; ×0.0001 adds Newton iterations); its meter ≈
  2 min; E < 1 min.
- **Caps** (process durations): W 10 min aggregate (each child ≤ min(600 s, the remaining time)); H32″ 180 min; its meter 15 min. A
  run its cap stops is incomplete evidence, not a numerical result.
- **Conduct:** `pmset -g batt` before and after every launch, stored; the provenance at every launch (git HEAD, the run path's status,
  the executable's sha256, the Python, NumPy and pftools versions, the thread variables); calendar times and process durations apart,
  with the concurrency stated; fresh directories; a JSON once written is not rewritten; nothing is pushed.

## 5. What comes out, and the decisions it feeds (each Arik's call)

| outcome | what it supports | next (each its own registration) |
|---|---|---|
| tol32 "pass" | at the candidate, ×0.001 → ×0.0001 moves the OBS vector by at most b/3 | K′ (1/256, /64, 80) at ×0.001 against H32′, with W's projection as its expectation at 0.292 d |
| tol32 "exceeds" | the ×0.001 triad carries a tolerance effect above b/3 at /32; the candidate rule at ×0.001 is not tolerance-screened | the common-tolerance arms (H16″, J2″ at ×0.0001) before any K′, or C′ kept provisional |
| tol32 "incomplete" | no tolerance status | as its cause |
| W "settling" | the rain-off remainder settles under a global host cap at fixed forcing; the projection prices K′ at 0.292 d | carried into K′'s registration |
| W "not settling" or "mixed" | a global host cap down to /256 does not settle the rain-off remainder at fixed forcing | a registration on the host step at the rain-off transient before K′ |
| W "incomplete" | nothing | as its cause |

A pass is a finite sensitivity screen at one schedule. It is not convergence, and it qualifies no setting on another schedule.

## 6. Not done here

K′; H16″ and J2″; any solver-setting experiment; any local or adaptive host step; a further tolerance level; the coupling
interval; a restart arm; any physics or construction change; a re-reading of any earlier gate, reading or prediction.

## 7. Open questions this registration does not answer

- Why the finer host cap leaves more pond at the end of chunk 73.
- Whether the rain-off transient also drives other observables at other times, at /32 against /64.
- Whether K′'s joint refinement passes at the candidate (the next package).
- The coupling interval's own fine-schedule check (W4b-2h record §9.7).

## 8. Deviations

### 8-1 The launches on battery (logged before B)

On Arik's "run it (we are on battery but battery is 100% so we should be ok)" (2026-11-03). At logging, `pmset -g batt` reads
"Battery Power", 100 %, discharging. **Scope:** this package's launches in §1's order: B, W, H32″ and its meter, each with
`--battery-deviation 8-1`. **Conduct:** `pmset -g batt` is still read and stored before and after every launch; long stages run
under `caffeinate -s -i`. **Effect:** power does not enter any value, gate or reading. A run that stops for power (the Mac sleeping
or shutting down) is incomplete evidence, not a numerical result, and a stopped run is not restarted in its directory.
