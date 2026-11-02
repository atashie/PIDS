# W4b-2k pre-registration — the host solver tolerance at the fine host cap

**Date:** 2026-11-02, registered before any build or run.

**Parent:** the W4b-2h record (`validation/sanity/W4b-2h_host_step__2026-11-02.md`), §9.7, and Codex's review of the
landed W4b-2h package (`validation/sanity/W4b-2h_critical_review__2026-11-02.md`, untracked), §10.

**Registered on Arik's** "integrate, then register the tolerance package with J2′" (2026-11-02). The build waits for Arik's
call: build as registered, or a Codex prereg review first.

**Status:** FINAL when committed. Deviations go in §8 before the affected gate or reading is evaluated.

**Label.** W4b-2k ("the host tolerance").

**The questions.** At host tolerance ×0.01 (`ResidualTol` 1e-8), H32 (1/128, rnd(ΔK/32), 40) is not accepted: its full
host residual is −2.737 L against A6's 0.667 L. Its one-iteration Newton steps carry 99.7 % of it (W4b-2h record §9.2).
So W4b-2h's host screen is incomplete, and it names no candidate. This package asks:
1. Does a tighter host tolerance (×0.001, `ResidualTol` 1e-9) remove H32's balance failure, and does it remove it where
   the hypothesis puts it? It is tested first locally, with H32's archived chunk starts and sources fixed, then in the
   coupled run.
2. At ×0.001, is the host step settled at /16 (H32′ − H16′)? Are the radial and network refinements small at /16
   (J2′ − H16′)?
3. How far does the tolerance change move the accepted ×0.01 runs (H16′ − H16, J2′ − J2)?
4. Which setting is the candidate at ×0.001? It stays provisional: this package runs no confirmation.

| run | what it is | host tolerance | its ×0.01 twin | the comparison it makes |
|---|---|---|---|---|
| L32 | H32's 80 booked chunks replayed from their archived starts, sources and decks | ×0.001 (`tol_mult` 0.1) | H32's meter `M_H32` | the local recovery at /32 (the stopping rule) |
| L16 | the same for H16 | ×0.001 | H16's meter `M_H16` | the local recovery at /16 (reported) |
| H16′ | 1/128, rnd(ΔK/16), 40 | ×0.001 | H16 | H16′ − H16: the tolerance at /16; the base of the two screens |
| H32′ | 1/128, rnd(ΔK/32), 40 | ×0.001 | H32 (not accepted) | H32′ − H16′: the host screen at ×0.001; the causal reading |
| J2′ | 1/256, rnd(ΔK/16), 80 | ×0.001 | J2 | J2′ − H16′: the radial and network screen at ×0.001; J2′ − J2: the tolerance at J2's settings |

**One change.** The coupled runs are W4b-2h's runs (W4b-2j's J construction: W″ with M40 and M43 on) with
`host_tol_factor` 0.001 in place of 0.01. Everything else is the twin's: the schedule; the radial and network controls;
the forcing; the initial state; the executable; the solver and linear-solver settings; the retry ladder and the dump
retries; the clock rules; and M41′'s clamps on the starting step and the cap. The replays are W4b-2q's replay and meter
(`stage_replay`, `run_replay`, `chunk_meter`) with `tol_mult` 0.1 as their one change. No new construction, and no
W4b-2h, W4b-2j or earlier gate, reading or prediction is re-read.

**Archive:** `~/parflow-runs/w4b2k/` (fresh). Read only:
- `~/parflow-runs/w4b2h/`: `H16/`, `H32/`, `M_H16/`, `M_H32/`, the meters' npz files and `W4b2h_*.json` (the twins);
- `~/parflow-runs/w4b2j/`: `W3/`, `J2/`, `M_J2/`, `W4b2j_*.json` (the base W‴ and J2);
- through W4b-2j's readers, `~/parflow-runs/w4b2i/`, `w4b2v/`, `w4b2q/`, `w4b2s/` (W′'s values and meter, τ, the events).

Units: τ is W4b-2q's comparison tolerance; b = τ/9 per OBS item, τ/3 per event; times in d; volumes in L.

**Not in this package:** a joint confirmation at ×0.001 (K′); a further tolerance level (×0.0001); any change to a solver
setting (the linear solver, the iteration limits, the line search, the scaling); the coupling interval; a restart arm;
any physics; an extrapolation.

## 0. Facts read at registration (NOT predictions)

- **F1. The run path is unchanged since J2, H16 and H32 ran.** `git diff cf01aa8 <this commit>` is empty on
  `network/pids_network/`, `parflow/cases/w4b_ladder.py`, `w4b2i.py`, `w4b2v.py`, `w4b2q.py`, `w4b2s.py`, `w4b2r.py` and
  `pf_logs.py`. In `w4b2j.py`, only readers changed (`001f23c`). In `w4b2h.py`, an AST comparison against H16's and H32's
  launch revision `a6bbf37` finds three changed functions, all readers (`_located`, `events_between`, `stage_E1`), and
  added post-hoc functions. `_arm_record`, `_arm_run`, `_finish`, `stage_run` and `stage_M` are unchanged.
- **F2. The tolerance.** `host_tol_factor` scales every ladder rung's `ResidualTol` (`parflow_host.ladder_settings`).
  Rung 0 is 1e-6 × the factor: 1e-8 at ×0.01, 1e-9 at ×0.001. Rung 2's own 1e-5 becomes 1e-7 and 1e-8. W4b-2i's H2 deck
  at ×0.001 differs from S2's chunk-0 deck in `Solver.Nonlinear.ResidualTol` only (1e-9 against 1e-8). H16's and J2's
  chunk-0 decks are identical: the radial and network settings do not enter the host deck. W4b-2q's `replay_db` with
  `tol_mult` changes `ResidualTol` and, as at every replay, `DumpInterval` and the print keys.
- **F3. The stopping test.** ParFlow prints the L2 norm of its residual (`kinsol.c:1205`). KINSOL stops when the scaled
  maximum norm is at most `fnormtol` (`kinsol.c:1478`, `:1530`), and ParFlow sets the scaling to ones
  (`kinsol_nonlin_solver.c:700`). So each of the 11,520 cells must satisfy |F| ≤ `fnormtol` (m³); their sum is not bounded
  by it. W4b-2h's review supplement rebuilt both norms from the meter's cell closure on every booked step of J, J2, H16 and
  H32. The L2 norm reproduces the log within 2.5e-10 (relative), and max |F| ≤ `fnormtol` on every step (at most 0.9993
  of it).
- **F4. The ×0.01 twins** (W4b-2h record §2, §4, §9; W4b-2j record §3–§4):

  | | H16 | H32 | J2 |
  |---|---|---|---|
  | acceptance | accepted | **not accepted (A6)** | accepted |
  | accepted host steps (the clock) | 1,360 (1,360) | 2,723 (2,737; a dump retry at chunk 76 and its carry) | 1,360 (1,360) |
  | accepted Newton iterations | 2,858 | 3,594 | 2,862 |
  | one-iteration steps | 111 | 2,006 | 113 |
  | the full residual `resid_ss` at t_b | −0.072 L | −2.737 L | −0.072 L |
  | of it, on the one-iteration steps | −0.057 L | −2.729 L | −0.057 L |
  | process duration | 1,108 s (with H32) | 1,150 s (with H16) | 1,706 s (alone) |
  | meter | 43 s | 65 s | 45 s |

- **F5. ×0.001 before.** W4b-2v's T (W's schedule) against W: at most 0.0051 τ (0.046 b). W4b-2i's H2 (S2's schedule)
  against S2: at most 0.0167 τ (0.15 b). H2's host residual at t_b fell from −301 mL to −15 mL. Its accepted host steps
  equal S2's (1,193), and its accepted Newton iterations rose from 2,352 to 2,804 (+19 %).
- **F6. At ×0.01** (W4b-2h): J2 − H16 is at most 0.240 b ("pass"). H16 − J is −0.339 to −0.361 b on the 8 settlement rows
  (depth rows 11–18 at 0.167 d), and at most 0.361 b over all 1,640 items.
- **F7. The carried sets** (W4b-2h §9-6), read by key: the 8 settlement rows; the 22 J2 exceptions, which are also H16's;
  the 15 named depletions.

## 1. Stages and order

B → L (L32 and L16: the replays at ×0.001 and their meters, one process) → EL (L's reading) → **if EL reads L32 as "local
recovery" or "partial":** H16′, H32′ and J2′ concurrently (three processes) → their meters → E (the readings) → summary →
the record. **If EL reads L32 as "no local recovery" or "incomplete",** the coupled runs do not launch, and the package
ends with that reading (§3.6).

- Each run directory is fresh, and a JSON once written is not rewritten.
- `pmset -g batt` is read before every launch: B, L, the runs and the meters. A launch on battery needs
  `--battery-deviation` naming its W4b-2k §8 entry, logged before the launch. Long stages run under `caffeinate -s -i`.

## 2. The runs, the driver and B

- **H16′, H32′:** W4b-2h's run record for H16 and H32 with `host_tol_factor` 0.001. **J2′:** W4b-2j's run record for J2
  with `host_tol_factor` 0.001. No other argument differs from the twin's.
- **L32, L16:** W4b-2q's `_replay_arm` on the twin's 80 booked chunks (their archived decks and start states, read only),
  with `tol_mult` 0.1 and `step_div` 1. The identity gates against the archive are off, because the solution is meant to
  change. The meter (`chunk_meter`) is on.
- **The meters of the coupled runs:** H1's meter on each run's accepted chunks (W4b-2j's `stage_M` under W4b-2k's names).
- **The stopping norms:** on every booked step of L32, L16, H16′, H32′ and J2′, W4b-2h's `_step_closures` and `norm_check`
  against the run's own KINSOL log.
- **The driver** `parflow/cases/w4b2k.py` reuses W4b-2h's, W4b-2j's and W4b-2q's run construction and readers by import,
  unchanged.
- **The tests** `network/tests/test_w4b2k.py` are written before the code, and each fails before it:
  - **U1** the runs' arguments: each is its twin's record with `host_tol_factor` 0.001 and nothing else changed. The
    replays have `tol_mult` 0.1, `step_div` 1, and nothing else changed;
  - **U2** the deck gate D (§3.1) on synthetic key databases;
  - **U3** L's reading in its four states;
  - **U4** the causal reading in its four states;
  - **U5** the four comparisons in their three states, the candidate and its tolerance status;
  - **U6** the order and the stopping rule: no coupled launch unless EL reads L32 as "local recovery" or "partial"; no E
    without the three meters;
  - **U7** the power gate at every launch, `main` forwarding the deviation, and the provenance;
  - **U8** the predictions score only on complete evidence.
- **B** runs `test_w4b2k.py`, `test_w4b2h.py` and `test_w4b2j.py`. If the build changes shared code, B also runs the
  network and cases suites, and a deviation is logged before any run.

## 3. Gates and readings

### 3.1 The deck gate D (the one change)

- **Each coupled run:** its first deck (`c0000a0.pfidb`) equals its twin's in every key except
  `Solver.Nonlinear.ResidualTol`, which is 1e-9 against 1e-8. Every deck the run writes has the `ResidualTol` that
  `ladder_settings` gives at its rung with `tol_factor` 0.001 (rung 0: 1e-9; rung 2: 1e-8).
- **Each replay:** every replayed deck differs from the archived booked deck in exactly `replay_db`'s keys, with
  `ResidualTol` the archived value × 0.1.

D is read before any reading of the run (in EL for the replays, in E for the coupled runs). If D fails, every reading of
that run is "incomplete (D)".

### 3.2 Each coupled run's acceptance

As W4b-2h (§3.1 as amended §9-1 and §9-3), unchanged: A1–A10 with the rung rule, M40's reconciliation and the strict M43
check. A6 is unchanged: the network books ≤ 1e-9 m³, every closure term ≤ τ/3, the host domain residual ≤ 2/3 L, at
every endpoint, never relaxed. **Complete** means: ran; acceptance exactly "accepted"; reached t_b; no flagged chunk; no
rung-2 chunk; all 8 endpoints read; and D passes. Events are read only when strict M43 passes on both members and both
are accepted (W4b-2h's readers as fixed at `05dd04e`).

### 3.3 L's reading (registered)

R0 is the twin's archived full residual over its 80 booked chunks: −2.737438 L for H32, −0.072443 L for H16. R_L is the
replay's full residual, −Σ F over every replayed step (the meter's closure; W4b-2h record §9.2). The ×0.01 meters are
the same replays at `tol_mult` 1, and they reproduce R0 exactly. So L changes the tolerance and nothing else.

| state | condition |
|---|---|
| **local recovery** | the replay is complete (below), and \|R_L\| ≤ \|R0\| / 10 |
| **partial** | complete, and \|R0\| / 10 < \|R_L\| < \|R0\| / 2 |
| **no local recovery** | complete, and \|R_L\| ≥ \|R0\| / 2 |
| **incomplete** | anything else |

**Complete** means: all 80 replays ran to their stop time and were metered; D passes on every deck; and the stopping
norms check on every step. That check requires the rebuilt L2 norm within 1e-6 (relative) of the replay's printed final
`fnorm`, and max |F| ≤ the replay's `fnormtol`. The thresholds are chosen screens. A tenfold tightening that removes the
residual in proportion reads "local recovery". A residual that does not even halve reads "no local recovery".

L32's state gates the stopping rule. L16's state is reported and gates nothing. Reported beside each state, with no
gate: the one-iteration steps and the share of R_L on them; the iteration distribution; and the chunks whose replayed
step table differs from the archived one. A tolerance change can change a step only through a solver failure or a dump
near-miss.

### 3.4 The registered comparisons (three states)

Each comparison uses W4b-2h's `compare` (§9-1): "pass", "exceeds" or "incomplete", at b/3, on the 1,640 frozen keys.
Both members must be complete.

| comparison | its name |
|---|---|
| host′ = H32′ − H16′ | "host settled at /16 at ×0.001" |
| rn′ = J2′ − H16′ | "radial and network small at /16 at ×0.001" |
| tol16 = H16′ − H16 | "the tolerance small at H16's settings" |
| tolJ2 = J2′ − J2 | "the tolerance small at J2's settings" |

b/3 is a chosen screen, not an error bound (W4b-2h §9-5). H32′ − H32 is not registered, because H32 is not accepted. Its
signed difference is reported, labelled descriptive, and gates nothing. H16′ − J is not read: it changes both the cap and
the tolerance.

For each comparison, the following are reported: the largest |d|/b and its item; the counts above b/6 and b/3; the 8
settlement rows; and the carried sets by key (F7).

### 3.5 The causal reading (registered)

| state | condition |
|---|---|
| **supported** | L32 reads "local recovery"; H32′ is complete (§3.2, so A6 passes at every endpoint); its stopping norms check on every step; and \|H32′'s full residual at t_b\| ≤ \|R0(H32)\| / 10 = 0.274 L |
| **not supported** | L32 reads "no local recovery"; or H32′ reached t_b and was metered, and \|its full residual at t_b\| ≥ \|R0(H32)\| / 2 = 1.369 L |
| **mixed** | L32 reads "local recovery" or "partial", H32′ reached t_b and was metered, and neither row above holds |
| **incomplete** | anything else |

Reported beside, with no gate: H32′'s one-iteration steps; its iteration distribution; the per-step attribution of its
residual; its rebuilt stopping norms; and its residual at each endpoint. A change in the iteration counts alone supports
nothing.

### 3.6 The candidate at ×0.001, and the stopping rule

- **The candidate C′** from W4b-2h's table on (host′, rn′):
  - (pass, pass) → H16′;
  - (exceeds, pass) → H32′;
  - (pass, exceeds) → J2′;
  - (exceeds, exceeds) → none;
  - any "incomplete" → "incomplete (screen)".

  C′ is provisional (W4b-2h §9-2). This package runs no confirmation.
- **C′'s tolerance status** is read with it: tol16 for H16′; tolJ2 for J2′; "untested" for H32′, whose twin is not
  accepted. Two accepted runs at ×0.001 give a host screen at ×0.001. They do not show that the tolerance effect at C′ is
  small.
- **The stopping rule.**
  - If L32 reads "no local recovery", the coupled runs do not launch. The package ends: "the tighter tolerance does not
    restore the host balance locally".
  - If L32 reads "incomplete", the coupled runs do not launch either. The package ends "incomplete (L)".
  - Otherwise, the three coupled runs run once each. No further arm runs in this package: no K′, no ×0.0001 level, and no
    rerun.

### 3.7 The events

Each coupled run against W‴ at the ordinary budget (W4b-2h §9-3 (4)): all 80 records, the changed censoring, every
both-observed pair against its bracket-based budget, and the 15 named depletions. The four comparisons' event pairs at
b/3 are descriptive, with the resolution check on (W4b-2h §9-3 (5)).

### 3.8 The package reading

One line for each part:
- L32 and L16;
- H16′, H32′ and J2′ against W‴;
- the four comparisons;
- the causal reading;
- C′ and its tolerance status.

### 3.9 Predictions (registered; separate from the readings)

- **P1.** B passes on its first reading (high).
- **P2.** L32 reads "local recovery", with |R_L| ≤ 0.10 L (moderate–high). Reasoning: H16 at ×0.01 carries 0.072 L in
  magnitude. H2's residual fell twentyfold at ×0.001. A second Newton iteration converges quadratically.
- **P3.** L16 reads "local recovery" (|R_L| ≤ 0.0072 L) (moderate).
- **P4.** In L32 and L16, every replayed step table equals the archived one (moderate–high), and at most 10 % of the steps
  stop after one iteration (moderate).
- **P5.** H16′, H32′ and J2′ reach t_b, accepted, with no flag and no rung-2 chunk. M40, the strict M43 check and D pass
  (moderate).
- **P6.** The accepted host steps equal the twins': 1,360, 2,723 and 1,360. H32′ again takes one dump retry at chunk 76
  (moderate). Reasoning: H2's accepted steps equal S2's. The step sequence depends on the cap, the growth rule and
  failures, not on the tolerance.
- **P7.** Accepted Newton iterations: H16′ and J2′ each in 3,100–4,300 (+8 % to +50 %); H32′ in 5,000–8,000 (+39 % to
  +123 %) (moderate).
- **P8.** tol16 and tolJ2 pass, each with largest |d| ≤ 0.2 b (moderate). Reasoning: T 0.046 b; H2 0.15 b.
- **P9.** host′ passes. On the 8 settlement rows, H32′ − H16′ lies in [−0.25, −0.10] b (low–moderate). Reasoning: H16 − J
  is −0.339 to −0.361 b there, and a first-order host step halves it.
- **P10.** rn′ passes, with largest |d| ≤ 0.3 b (moderate). At ×0.01 it is 0.240 b.
- **P11.** C′ = H16′, and tol16 passes (low–moderate).
- **P12.** The causal reading is "supported". H32′'s full residual at t_b is at most 0.10 L in magnitude, and at most 10 %
  of its steps stop after one iteration (moderate).
- **P13.** Every event record of H16′, H32′ and J2′ against W‴ is read. Every both-observed pair is within its
  bracket-based budget, no censoring state changes, and the 15 named depletions are within (moderate–high).

**Scoring** (as W4b-2h §9-8):
- A prediction about a part that is incomplete or not run is "not scoreable".
- P6 and P7 are scored on each coupled run that reaches t_b.
- If the stopping rule ends the package after L, P5–P13 are not scoreable.
- A miss stays a miss.

## 4. Costs, wall caps, conduct

- **Estimates, not promises:**
  - B ≈ 3 min.
  - L ≈ 3–5 min: the ×0.01 meters, each a replay, took 43 s and 65 s; the tighter tolerance adds Newton iterations.
  - The coupled runs, concurrently, ≈ 30–45 min. Most of the cost is the network and radial integrators, not the host
    solve: H32's twice as many host steps cost 4 % more than H16.
  - The meters ≈ 3 min.
- **Caps** (process durations, `perf_counter`): H16′ 120 min, H32′ 180 min, J2′ 240 min (J2's cap), L 30 min. A run that
  its cap stops is incomplete evidence, not a numerical result.
- **Conduct,** as W4b-2h §9-10:
  - `pmset -g batt` before and after every launch, stored in the stage's JSON;
  - the provenance at every launch: git HEAD, the run path's status, the executable's sha256, the Python, NumPy and
    pftools versions, and the thread variables;
  - calendar times and process durations recorded apart, with the concurrency stated;
  - fresh run directories; a JSON once written is not rewritten; nothing is pushed.

## 5. What comes out, and the decisions it feeds (each Arik's call)

| outcome | what it supports | next (each its own registration) |
|---|---|---|
| L32 "no local recovery" | the tolerance is not the lever, locally; the hypothesis is not supported | a renewed accounting and solver investigation; no coupled runs |
| L32 "incomplete" | nothing | find why first |
| causal "supported"; host′ and rn′ pass | C′ = H16′, provisional at ×0.001. If tol16 also passes, ×0.01 → ×0.001 moves H16 by at most b/3 | K′, the joint confirmation at ×0.001 at (1/256, /32, 80); or the coupling package with H16′'s controls as the working candidate and its own fine-schedule check |
| host′ exceeds; rn′ passes | C′ = H32′; its tolerance effect is untested | a further tolerance level (×0.0001) on H32′, and K′ |
| rn′ exceeds | C′ = J2′ if host′ passes; else none | the joint confirmation at J2′, (1/512, /32, 160) at ×0.001, if C′ exists |
| tol16 or tolJ2 exceeds | the ×0.01 results at /16 carry a tolerance effect above b/3. The ×0.01 screens (W4b-2h, W4b-2j) do not carry to ×0.001 | the coupling package fixes ×0.001 or tighter, with its own tolerance check |
| causal "mixed" | the balance recovers locally, but not in the coupled run | a diagnostic of the coupled feedback |
| a screen incomplete | no candidate | as its cause |

A candidate at ×0.001 is a finite check at one schedule. It is not convergence, and it qualifies no setting on another
schedule.

## 6. Not done here

The joint confirmation K′; a further tolerance level; any solver-setting experiment (kept apart, so that the tolerance's
effect stays identifiable); the coupling interval; a restart arm; any physics or construction change; a re-reading of any
earlier gate, reading or prediction.

## 7. Open questions this registration does not answer

- Whether ×0.001 is itself settled at the fine host cap (it needs ×0.0001).
- Whether the one-iteration mechanism also limits a shorter coupling interval's fine schedule. That schedule must be
  checked directly.
- How the host residual propagates into individual OBS items. This package compares accepted runs; it does not attribute.

## 8. Deviations

None.
