# W4b-2k pre-registration — the host solver tolerance at the fine host cap

**Date:** 2026-11-02, registered before any build or run.

**Parent:** the W4b-2h record (`validation/sanity/W4b-2h_host_step__2026-11-02.md`), §9.7, and Codex's review of the
landed W4b-2h package (`validation/sanity/W4b-2h_critical_review__2026-11-02.md`, untracked), §10.

**Registered on Arik's** "integrate, then register the tolerance package with J2′" (2026-11-02). The build waits for Arik's
call: build as registered, or a Codex prereg review first. **[2026-11-02: Arik chose the Codex review, then "Integrate
codex's plans before we proceed with the plan" (§9).]**

**Status:** FINAL when committed. Deviations go in §8 before the affected gate or reading is evaluated. **Amended
2026-11-02 before the build on the Codex review of the registration** (`validation/sanity/W4b-2k_prereg_critical_review__2026-11-02.md`,
untracked; §9). Where §9 and §0–§7 differ, §9 governs.

**Built 2026-11-02** on Arik's "Please build now": §8-1 logged before the code (`cebc5ca`); tests U1–U11 first (`8d6983c`, all
eleven failing before the code); the driver `parflow/cases/w4b2k.py` (`ad47951`). No shared code changed. Nothing run.

**Landed 2026-11-03** (`validation/sanity/W4b-2k_host_tolerance__2026-11-03.md`), every launch on AC. L32 and L16 read "local
recovery" (R_L −0.0099 L against −2.737 L; −0.0072 L against −0.0724 L, narrowly); L32's recovery is localised on the ×0.01
one-iteration cohort. H16′, H32′ and J2′ are accepted (H32′'s residual −0.0096 L). host′ exceeds (37 items above b/3, all at
0.292 d, at most 0.559 b); rn′ passes (0.240 b); tol16 and tolJ2 pass (0.011 b). The balance reading is "supported". C′ =
H32′, provisional, its tolerance status untested. P9 and P11 miss; the other 13 hit.

**Codex review of the landed package integrated 2026-11-03** (record §9). The readings and the scores stand. Corrected: §9-3's
"the steps shrink one by one" (the cohort's aggregate absolute step balance shrinks; 1,940 of 2,006 steps decrease, 20 increase, 46
are unchanged); the missing endpoint balances and cohort cell closures supplied (`W4b2k_review.json`); the validity gates and the
deadline (§9-1, §9-2, §9-5) hardened, tests U12–U19 first, with the landed readings unchanged. The window before 0.292 d traces to the
sump pond left at the end of chunk 73 (0.329 L at /16, 0.437 L at /32; `W4b2k_window.json`). Next: the tolerance pair at the
candidate (record §9.6).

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
(`stage_replay`, `run_replay`, `chunk_meter`) with `tol_mult` 0.1 as their one change. **[amended 2026-11-02, §9-5:
`run_replay`'s child handling is replaced by a deadline-bound launcher of the same ParFlow command.]** No new construction, and no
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

## 1. Stages and order **[amended 2026-11-02, §9-5, §9-8]**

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
  with `tol_mult` 0.1 and `step_div` 1. **[amended 2026-11-02, §9-5: W4b-2k's own loop with an aggregate deadline]** The identity gates against the archive are off, because the solution is meant to
  change. The meter (`chunk_meter`) is on.
- **The meters of the coupled runs:** H1's meter on each run's accepted chunks (W4b-2j's `stage_M` under W4b-2k's names).
- **The stopping norms:** on every booked step of L32, L16, H16′, H32′ and J2′, W4b-2h's `_step_closures` and `norm_check`
  against the run's own KINSOL log. **[amended 2026-11-02, §9-2: through `norm_gate`, with the histories reconciled]**
- **The driver** `parflow/cases/w4b2k.py` reuses W4b-2h's, W4b-2j's and W4b-2q's run construction and readers by import,
  unchanged.
- **The tests** `network/tests/test_w4b2k.py` are written before the code, and each fails before it **[amended 2026-11-02, §9-7: U3, U4, U5, U8
  amended; U9–U11 added]**:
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

### 3.3 L's reading (registered) **[amended 2026-11-02, §9-1: "complete" replaced by V; R_L is the aggregate local balance, §9-3]**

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

### 3.5 The causal reading (registered) **[replaced 2026-11-02 by §9-1's balance reading; §9-3]**

| state | condition |
|---|---|
| **supported** | L32 reads "local recovery"; H32′ is complete (§3.2, so A6 passes at every endpoint); its stopping norms check on every step; and \|H32′'s full residual at t_b\| ≤ \|R0(H32)\| / 10 = 0.274 L |
| **not supported** | L32 reads "no local recovery"; or H32′ reached t_b and was metered, and \|its full residual at t_b\| ≥ \|R0(H32)\| / 2 = 1.369 L |
| **mixed** | L32 reads "local recovery" or "partial", H32′ reached t_b and was metered, and neither row above holds |
| **incomplete** | anything else |

Reported beside, with no gate: H32′'s one-iteration steps; its iteration distribution; the per-step attribution of its
residual; its rebuilt stopping norms; and its residual at each endpoint. A change in the iteration counts alone supports
nothing.

### 3.6 The candidate at ×0.001, and the stopping rule **[amended 2026-11-02, §9-1: C′ needs V; §9-4: the stopping text]**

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

**Scoring** (as W4b-2h §9-8) **[replaced 2026-11-02 by §9-6; P12 split]**:
- A prediction about a part that is incomplete or not run is "not scoreable".
- P6 and P7 are scored on each coupled run that reaches t_b.
- If the stopping rule ends the package after L, P5–P13 are not scoreable.
- A miss stays a miss.

## 4. Costs, wall caps, conduct **[amended 2026-11-02, §9-5: the L and meter deadlines enforced; the cost explanation corrected]**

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

## 5. What comes out, and the decisions it feeds (each Arik's call) **[amended 2026-11-02, §9-4: three rows replaced, two added]**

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

### 8-1 The failure block's return code (my registration error; logged at the build, before any code or run)

§9-2 defines a failure block as "a complete block with a negative return value". That is wrong for this build. Its bundled
KINSOL prints positive codes: 1 = KINSOL_SUCCESS and 2 = KINSOL_INITIAL_GUESS_OK (`parflow/cases/pf_logs.py`). The failures
seen in the archive are 4 and 8 (Codex review G0-S2-05), and 7 prints without a label. ParFlow's wrapper accepts 1 and 2
only (`kinsol_nonlin_solver.c`), and halves the step on any other code. W4b-2h's U13 had used −6 as a synthetic code. The
definitions in §9-2 are replaced:
- **a success:** a printed return value of 1 or 2, or a block with no return line and zero nonlinear iterations (code 2, as
  `pf_logs.kinsol_returns` reads it);
- **a failure:** a block with a printed return value other than 1 and 2;
- **anything else** (no return line with nonzero iterations, no final statistics, an unreadable value): "incomplete
  (history)".

The tolerance check of §9-2 ("equal to the deck's `ResidualTol`") compares at the print's precision. ParFlow prints
`fnormtol used` as `%g` (six significant digits), so the check is: the printed value equals `float(f"{deck:g}")`. Nothing else
in §9 changes. No gate, reading or prediction has been evaluated.

## 9. Amendments before the build (the Codex prereg review, 2026-11-02)

Codex reviewed this registration at `93c2257` (`validation/sanity/W4b-2k_prereg_critical_review__2026-11-02.md`,
untracked). Its recommendation: "retain the experiment, amend the decision rules and reader requirements before building."
It confirms the baseline numbers, and it adds no arm. Arik's call: "Integrate codex's plans before we proceed with the plan"
(2026-11-02).

**Unchanged:** the five runs; the one change; the physics; the 1,640 comparison keys and b/3; A6; L's thresholds (/10 and
/2); the comparisons' three states; the candidate table; the stopping rule's arm limits; and the numbers of P1–P13.

**Reproduced before this amendment** (in memory and on the read-only archives; scratch scripts, not committed):
- `w4b2h.norm_check`:
  - an all-zero closure with a printed norm of zero raises `ZeroDivisionError`;
  - two steps, the second with a NaN cell, return `max_rel_l2` 0, `n_over_tol` 0, `max_inf` 1e-10 and `sum_L` NaN;
  - no steps return `n_over_tol` 0 and null maxima.
- `w4b2q.run_replay` gives each chunk 600 s (`REPLAY_CAP_S`), then kills its child. The child is `sh $PARFLOW_DIR/bin/run`,
  and that script starts ParFlow with `eval $CMD`, not `exec`. So the kill stops the shell, and ParFlow can continue as an
  orphan. `_replay_arm` has no aggregate deadline: 2 × 80 × 600 s = 26.7 h. W4b-2h's `stage_M` computes `cost_limited`
  after its loop.
- The baseline of the localisation reading (§9-3), from the archived ×0.01 meters (`M_H32`, `M_H16`: the per-step domain
  closure `c_sum` and the cells' absolute closure `c_abs`) and their KINSOL logs. The step balance is r = −`c_sum`.

  | run | steps | Σ r (L) | Σ r < 0 | Σ r > 0 | Σ \|r\| | Σ `c_abs` |
  |---|---|---|---|---|---|---|
  | H32, one-iteration cohort | 2,006 | −2.728596 | −2.754812 | +0.026216 | 2.781028 | 3.111409 |
  | H32, the other steps | 717 | −0.008842 | −0.009335 | +0.000493 | 0.009828 | 0.010889 |
  | H16, one-iteration cohort | 111 | −0.056901 | −0.057468 | +0.000567 | 0.058035 | 0.074903 |
  | H16, the other steps | 1,249 | −0.015542 | −0.015744 | +0.000202 | 0.015947 | 0.020490 |

  At ×0.01, H32's cohort residual has little cancellation: Σ |r| exceeds |Σ r| by 1.9 %.
- The booked chunks' own logs (`c*.out.log`, `c*.out.kinsol.log`) are archived in each run directory.

Nothing has been built or run.

### 9-1 Valid balance evidence before every balance reading (review §2)

**The predicate V(X),** for a replay set (L32, L16) or a coupled run (H16′, H32′, J2′). V(X) holds when all of these hold:
1. **The intervention.** D passes on every deck of X (§3.1). For a coupled run, there is also no rung-2 chunk. *(Mine, not
   the review's: rung 2's tolerance at ×0.001 is 1e-5 × 0.001 = 1e-8, which is rung 0's value at ×0.01. So a rung-2 chunk
   does not carry the intervention.)*
2. **The meter's coverage.** Every chunk that X must cover is metered: for L32 and L16, all 80 booked chunks; for a coupled
   run, every accepted chunk to t_b. No chunk stalled, and no chunk was stopped by a deadline (§9-5).
3. **The solver histories and the norms** pass on every chunk (§9-2).
4. **For a coupled run, the meter's identity.** M-I1 and M-I2 pass, and every chunk's meter-replay log equals the booked
   chunk's log (§9-2).

V does not include acceptance. A6 does not have to pass to diagnose A6: valid evidence of a large residual is readable when
the run is not accepted. Acceptance stays required where §3.2 requires it: "complete", the comparisons and the candidate.
Neither V nor a small residual at t_b overrides a failed acceptance at any endpoint.

If V fails, the reading that needs it is "incomplete (evidence)", with each failed condition listed. It is never read as a
numerical result.

**L's reading (§3.3, amended).** "Complete" in §3.3 is replaced by V(L32), or V(L16). The four states and their
thresholds stand. The code takes R0 at full precision from `W4b2h_review.json` (`runs.<run>.host_balance.resid_ss_total_L`:
H32 −2.737437980082358 L, H16 −0.07244332508816659 L). The rounded figures in §3.3 and §3.5 explain the thresholds. They
are not other thresholds. |R_L| = |R0|/10 exactly reads "local recovery", and |R_L| = |R0|/2 exactly reads "no local
recovery" (§3.3's ≤ and ≥).

**The balance reading (§3.5 replaced).** It is renamed from "the causal reading" (§9-3). R_H is H32′'s full residual at t_b,
from its meter (`resid_ss`, the quantity that A6 books).

| state | condition |
|---|---|
| **supported** | V(L32), and L32 reads "local recovery"; V(H32′); H32′ complete (§3.2: accepted, so A6 passes at every endpoint); and \|R_H\| ≤ \|R0(H32)\| / 10 |
| **not supported** | V(L32), and L32 reads "no local recovery"; or V(H32′), H32′ reached t_b, and \|R_H\| ≥ \|R0(H32)\| / 2 (acceptance not required) |
| **mixed** | V(L32), and L32 reads "local recovery" or "partial"; V(H32′); H32′ reached t_b; and neither row above holds |
| **incomplete** | anything else, with the failed evidence listed |

In every state other than "supported", the record gives the parts: L32's state and R_L/R0; H32′'s acceptance and its failed
clauses; R_H/R0; and the criterion that failed.

**The candidate (§3.6, amended).** C′ needs V on the three coupled runs that enter its two screens: H16′, H32′ and J2′. If V
fails on any one of them, C′ reads "incomplete (evidence)", and this package selects no candidate (Codex's recommendation).
The four comparisons keep §3.4's states: they compare OBS values of accepted runs. A member's failed V is reported beside
each comparison it enters.

### 9-2 The norm gate and the solver histories (review §3)

`w4b2h.norm_check` stays as it is: a descriptive helper of W4b-2h's supplement. W4b-2k reads the norms through its own
validating wrapper, `norm_gate` in `w4b2k.py`. No shared helper changes, so this does not trigger §2's broader test rule.

`norm_gate` takes, per chunk: the step table's accepted rows; the clock (`step_sequence`) and its `seq_ok`; the KINSOL log;
the deck's `ResidualTol`; and the meter's closure arrays. It checks, in this order:
- **The history.** Each KINSOL block is one of these:
  - a success: return value 1, or the zero-iteration form (as W4b-2h's `kinsol_steps`);
  - a failure: a complete block with a negative return value;
  - anything else: the chunk reads "incomplete (history)".

  The successes map in order onto the step table's accepted steps, one to one. Before each accepted step, the number of
  failures equals the clock's `failures` for that step. Any other number reads "incomplete (history)". The failures are
  counted and reported, and they enter no norm. `kinsol_steps` is not used here: it raises on a failure block, and an
  exception must not stop the record from being written.
- **The tolerance.** Every block prints `fnormtol used`, equal to the deck's `ResidualTol`. A missing or different value
  reads "incomplete (tolerance)".
- **The clock.** `seq_ok` holds. If the clock falls back to the printed (rounded) times, the chunk reads "incomplete
  (clock)".
- **The coverage.** At least one step. The closures, the successes and the step table's rows are equal in number. Each
  closure has the host's cell shape (11,520 cells). Otherwise "incomplete (coverage)".
- **Finiteness.** Every closure cell, every printed norm and every tolerance is finite. The printed norms are ≥ 0, and the
  tolerances are > 0. Otherwise "incomplete (nonfinite)".
- **The L2 check, per successful step.** If the printed final `fnorm` is positive: |L2 / printed − 1| ≤ 1e-6, as
  registered. If the printed norm is zero: a pass only if the rebuilt L2 is exactly zero. A nonzero L2 against a zero print
  reads "fails (zero print)". No absolute floor is added.
- **The maximum check, per successful step.** max |F| ≤ that block's `fnormtol`.

The result for X: "pass" (every chunk passes both checks); "fails" (valid inputs, and at least one step fails a check, with
the steps listed); or "incomplete (reason)", with the chunks. `norm_gate` returns a record and does not raise on its inputs.
Each stage writes its JSON in every case.

**The coupled runs.** Their closures come from their meter replays (`tol_mult` 1 on the booked chunks), and only after M-I1
and M-I2 pass. On every chunk, the meter replay's log is reconciled with the booked chunk's own log: equal step tables;
equal successes (iterations, final printed `fnorm`, `fnormtol`); equal failures. A difference reads "incomplete (history)"
for that run.

### 9-3 Net recovery and localisation are two claims (review §4)

- **R_L is the aggregate local balance.** It is the sum of 80 local balances, each from its own archived start. It is not
  the domain balance of one continuous run at ×0.001. The record names it that way.
- **Claim 1, "the tolerance intervention supports balance recovery",** is §9-1's balance reading. "Supported" means this
  claim only.
- **Claim 2, "the recovery is localised to the steps identified before",** is a separate reading on L32 (L16 is reported the
  same way). It is reported. It gates nothing, and no prediction scores it.
  - **The cohort O:** H32's booked steps that stopped after one iteration at ×0.01 (2,006 steps, −2.728596 L). O is taken
    from the ×0.01 archive, not from the new steps: after the tightening, many of these steps can take two iterations.
  - **A matched chunk:** its replayed step table equals the archived one, row for row as printed. On a matched chunk, step s
    of the replay pairs with step s of the archive.
  - **Reported:** within the matched chunks, on O and on its complement: the old and new Σ r, and each one's share of the
    change; the totals of each sign (old and new); Σ |r|; Σ `c_abs`; the cumulative balance at the 8 endpoints. Also the
    unmatched chunks' old and new totals, and the new one-iteration steps and their share.
  - **"Localised"** holds when all four hold:
    1. V(L32), and L32 reads "local recovery";
    2. the matched chunks carry at least 90 % of O's old Σ |r|;
    3. on O in the matched chunks, the new Σ |r| ≤ the old Σ |r| / 10 (the steps shrink one by one, not by cancellation);
    4. O's change is at least 90 % of the matched chunks' change.

    "Unavailable" when 1 holds and 2 fails. "Not shown" otherwise, with the failed conditions listed. The thresholds are
    chosen screens, as §3.3's.
  - **H32′** (coupled): its per-step attribution (as W4b-2h record §9.2), its totals of each sign and its Σ |r| are reported
    beside the balance reading, with H32′ − H32 per chunk. Its steps are not paired with H32's: the trajectories differ.
- **What neither claim shows.** A pass does not show that a second Newton iteration is the remedy. It does not separate that
  account from the effective absolute tolerance per unit time. The iteration counts stay diagnostics.
- **tol16 and tolJ2.** A pass is a sensitivity screen from ×0.01 to ×0.001. It does not show that ×0.001 is itself accurate
  enough (§7).

### 9-4 The wording of the outcomes (review §2, §4)

- **§3.6's stopping text.** "The tighter tolerance does not restore the host balance locally" is replaced by "this tenfold
  tightening did not meet the registered local-recovery screen". The stopping decision stands.
- **§5's rows, three replaced and two added:**

  | outcome | what it supports | next (each its own registration) |
  |---|---|---|
  | L32 "no local recovery" (with V) | this tenfold tightening did not meet the registered local-recovery screen. It does not rule out another tolerance level or an interaction | a renewed accounting and solver investigation; no coupled runs |
  | L32 "incomplete (evidence)" | nothing | the failed evidence first |
  | balance "not supported", with L32 "local recovery" | the local screen passed, and the coupled residual did not halve | a diagnostic of the coupled feedback |
  | balance "mixed" | given by its parts (§9-1): L32's state and R_L/R0; H32′'s acceptance and its failed clauses; R_H/R0; the failed criterion | as the failed criterion. A diagnostic of the coupled feedback only if \|R_H\| > \|R_L\| |
  | C′ "incomplete (evidence)" | no candidate | the failed evidence first |

  The other rows of §5 stand. In them, "causal" reads "balance".

### 9-5 The deadlines, and the cost wording (review §6)

- **L has one aggregate deadline: 30 min** (process duration, `perf_counter`). It covers the whole L stage: both replay sets,
  their meters, and the §9-2 norm work, which is done in L chunk by chunk. So EL only reads L's records.
- **W4b-2k's own replay loop.** It does `_replay_arm`'s steps (`stage_replay`, the ParFlow command, `chunk_meter`, the
  end-state reductions), with three changes:
  1. each chunk's child gets min(600 s, the remaining time) as its limit;
  2. no chunk launches when no time remains;
  3. each child starts in its own process group. On a timeout, the whole group is killed, so no ParFlow outlives it.

  The ParFlow command, its environment, the staged files and the meter are unchanged.
- **On the deadline,** the stage writes its JSON once, as "incomplete (deadline)", with the completed coverage: the chunks
  replayed, metered and checked. V(L32) then fails, so the coupled runs do not launch.
- **The coupled runs' meters** each have an aggregate deadline of 15 min (W4b-2v's `CAP_M_MIN`, now enforced the same way,
  not only labelled after the loop). At ×0.01 they took 43–65 s. A meter stopped by its deadline makes V of its run fail.
- **The coupled runs** keep their caps (§4).
- **§4's cost explanation corrected.** "Most of the cost is the network and radial integrators, not the host solve: H32's
  twice as many host steps cost 4 % more than H16" does not follow. H32 also took fewer Newton iterations per host step
  (1.32 against H16's 2.10). The split of the cost between the host and the network is not measured. The estimates stay
  estimates, and the concurrent and solo durations stay apart.

### 9-6 The prediction scoring (review §5; §3.9's "Scoring" replaced)

- **Clauses.** Each prediction is a set of clauses. A clause is "hit", "miss" or "unread". A prediction is a **miss** if any
  clause is a readable miss. It is a **hit** if every clause is a readable hit. Otherwise it is **not scoreable**. Unread
  evidence never makes a hit, and a known miss stays a miss when another clause is unread.
- **"Not scoreable"** is kept for evidence that does not exist: an arm not launched under the stopping rule, or a reader
  whose own inputs are unavailable.
- **P2, P3:** their states need V of their replay set. **P4:** per replay set, the step tables (read on every chunk whose
  history passes §9-2) and the one-iteration share (read on the histories).
- **P5,** per run and clause by clause: reached t_b; acceptance "accepted"; no flag; no rung-2 chunk; M40; strict M43; D. A
  run that is not accepted (A6 included), that does not reach t_b, or that fails D is a P5 miss. P5 is not scoreable only if
  the coupled runs did not launch.
- **P6, P7:** per run that reaches t_b, whatever its acceptance (as §3.9).
- **P8–P11, P13:** each clause on its own reader's evidence. A comparison clause reads the comparison's state: "pass" a hit,
  "exceeds" a miss, "incomplete" unread. P9's band reads the 8 rows when host′ is complete. P11's C′ clause is unread when C′
  is "incomplete". P13 reads the events (§3.7).
- **P12 is split:**
  - **P12a** the balance reading is "supported": a hit on "supported"; a miss on "not supported" or "mixed"; also a miss when
    L32 reads "partial" or "no local recovery" with V(L32), because "supported" is then impossible; otherwise unread;
  - **P12b** |R_H| ≤ 0.10 L: read on V(H32′) and H32′ reaching t_b;
  - **P12c** at most 10 % of H32′'s steps stop after one iteration: read on its §9-2 histories.

  Each is scored and reported apart.
- **If the stopping rule ends the package after L:** P1–P4 and P12a are scored; P5–P11, P12b, P12c and P13 are not
  scoreable.
- **The summary is written in every case.** A missing E after an early stop does not suppress L's reading, the scores or the
  terminal summary.
- A miss stays a miss.

### 9-7 The tests (amended before the code)

U1, U2, U6 and U7 stand. Amended and added, each written before the code and failing before it:
- **U3** L's four states on the full-precision R0. Values exactly at |R0|/10 and |R0|/2, and the adjacent floats
  (`np.nextafter`) on each side. "Incomplete (evidence)" for each failed V condition.
- **U4** the balance reading's four states (§9-1), with these cases:
  - L32 local recovery, and H32′ with a large residual that fails V: "incomplete", not "mixed";
  - a failed D with a large residual: "incomplete", not "not supported";
  - a valid H32′ that is not accepted, with |R_H| ≥ |R0|/2: "not supported";
  - a valid accepted H32′ with |R_H| just above |R0|/10: "mixed";
  - a rung-2 chunk;
  - the exact thresholds and the adjacent floats.
- **U5** as registered, and C′ "incomplete (evidence)" when V fails on H16′, H32′ or J2′.
- **U8** (replaced) the scoring of §9-6 on synthetic cases:
  - a run that reaches t_b and fails A6: P5 a miss;
  - a stop before the coupled launch: P5–P11, P12b, P12c and P13 not scoreable, P12a scored;
  - a failed deck;
  - a known failed clause with another clause unread: a miss;
  - unread evidence only: not scoreable;
  - the summary written without E.
- **U9** (new) `norm_gate`, which returns a record and never raises, on:
  - a zero closure with a zero print (pass), and a nonzero closure with a zero print ("fails (zero print)");
  - NaN and ±inf in a closure, a printed norm and a tolerance; a negative printed norm; a zero or negative tolerance;
  - no steps; fewer closures than steps; a wrong cell shape;
  - a missing `fnormtol`; a tolerance unequal to the deck's; `seq_ok` False;
  - a failure block before an accepted step, matched and mismatched with the clock; a block that does not parse;
  - a booked log and a meter-replay log that differ.
- **U10** (new) the deadlines, with a fake clock and a fake child (a script that starts a grandchild and sleeps):
  - each child's limit is min(600 s, the remaining time);
  - no launch after the deadline;
  - the process group killed on a timeout, with no grandchild left;
  - the stage JSON written once, "incomplete (deadline)", with the completed coverage;
  - the meters' deadline the same.
- **U11** (new) the localisation reading: matched and unmatched chunks; its three states; a small Σ r with a large Σ |r|
  (cancellation), which reads "not shown"; the cohort taken from the ×0.01 archive.

### 9-8 The order and the costs

The order stands: B → L → EL → (if EL reads L32 as "local recovery" or "partial", with V) H16′, H32′, J2′ → their meters → E →
summary → the record. EL reads L's records (the norms and histories are computed in L, §9-5). The estimates stand (≈1 h).
