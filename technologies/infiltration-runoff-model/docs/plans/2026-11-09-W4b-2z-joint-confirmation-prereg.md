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

**Status:** FINAL when committed. Deviations go in §8 before the affected gate or reading is evaluated. **Amended 2026-11-10,
before the build,** on Codex's prereg review (§9): F1 corrected; K′'s allowlist and its checked call; the chain read from a rebuilt
chain; the clock in four parts; the roles of M40 and M43; the delivery; the clause dependencies; a manifest binding; a soft cap. **Built 2026-11-10**
(`7372e86` tests U1–U10 first, all 14 failing before the code; `72164d5` the driver; `04537b0` the closure without the venv): all 14
tests pass, and the six registered files pass. No shared code changed. Nothing run before B. **LANDED 2026-11-10** (record
`validation/sanity/W4b-2z_joint_confirmation__2026-11-10.md`): registered E "incomplete" (my D key-set error, §8-1); post hoc after §8-2
(Arik's call) K′ − H32′ "pass" (0.189 b), tolK "pass" (0.0063 b), the clock as predicted, decision row "pass / pass" (post hoc).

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
  `w4b2k.py`). W4b-2m's F1 found W4b-2k's run construction unchanged from H32′'s launch revision `ad47951` to `6c41a6f`. **[Replaced by §9-1.]**
- **F2. The settings.** H32′ is (1/128, 1/32, 40, 0.001). J2′, (1/256, 1/16, 80, 0.001), is accepted (W4b-2k record §3): the radial
  fraction 1/256 and 80 network substeps have run at ×0.001 before, at host /16. The first decks of H16′ and J2′ are identical, so
  the radial and network settings are not host deck keys. The first decks of H16′ and H32′ differ only in `TimeStep.InitialStep` and
  `TimeStep.MaxStep` (0.000217 against 0.000108 d, in both keys). **[MinStep: §9-1.]**
- **F3. The clock prediction** (W4b-2y stage A, `W4b2y_A.json`, the chain "R0 /64" on H32′'s 80 chunk lengths, failure-free):
  5,251 booked steps, no dump retry, rung 0 on all 80 chunks, the first step at the cap in 37 chunks, the seed at the cap in 3. Chunk 0:
  seed and cap 5.4e-05 d. Chunk 73: seed 1.6e-05 d, cap 6.4e-05 d, 66 steps. Chunk 74: seed 3.8e-05 d, cap 3.26e-04 d, 69 steps.
  The model reproduces every booked chunk of H16′ and H32′ (A-I, 160 chunks), and Codex's independent reconstruction matched it. It
  assumes no failed solve and the same chunk lengths.
- **F4. H32′** (W4b-2k record §3): accepted; reached t_b; rung 0 on all 80 chunks; D, V, M40 (3,040) and strict M43 (80) pass; 2,723
  accepted host steps, with one dump retry at chunk 76; 5,784 Newton iterations (2.12 per step; H16′ and J2′ 2.30); 73 one-iteration
  steps (2.68 %); the full residual at t_b −0.00955 L (J2′ −0.00730 L). Against W‴: within budget except 35 items (H16's 22, and V_F
  rows 6–18 at 0.167 d). Every event record within: 57 both-observed pairs within, 23 not both observed, no censoring change, the 15
  named within. Process duration 1,236 s (with two other runs); meter 69 s. **[Narrowed by §9-1.]**
- **F5. The earlier refinements at ×0.001** (W4b-2k record §4; W4b-2m). host′ = H32′ − H16′ exceeds: 37 items above b/3, all at
  0.29165 d (the largest 0.559 b, depth row 8). At the other seven endpoints its largest is 0.329 b (depth row 18, 0.333 d).
  rn′ = J2′ − H16′ passes, at most 0.240 b over all keys. tol32 = H32″ − H32′ passes, at most 0.0058 b; tol16 and tolJ2 at most 0.011 b. **[Unrounded in §9-1.]**
- **F6. The window** (W4b-2k record §9.5). The sump pond at the end of chunk 73 is 0.3289 L at /16 and 0.4369 L at /32. Chunk 74's 19
  dry-out cells remove it, and chunk 75 delivers it. At 0.29165 d, H32′ holds 0.093 L more trench water than H16′ (+0.419 b on V_F
  total).
- **F7. Frozen context, not forecasts** (W4b-2y record §0, §9.4 and §9.7; W4b-2m record §2 and §8). At chunk 73 with frozen inputs, R0's
  /32 → /64 change is +0.0125 L, and at the base unit the pond still rises 0.0243 L from /64 to /512. W4b-2m's projection for K′
  was 0.062 b (0.160 b in another replay family). These numbers hold the start states and the sources fixed. K′ regenerates both.
  None of them is an expectation here (§3.7).
- **F8. The costs** (W4b-2k record §1; W4b-2m record). With the three runs together, H16′ took 1,163 s, H32′ 1,236 s and J2′
  1,775 s. H32″ took 19.3 min alone. So at /16 the radial and network refinement cost about 1.5 times, and the host cap /16 → /32
  about 6 %. These durations are not a runtime estimate for K′. The meters took 45–69 s. **[Scoped by §9-1.]**

## 1. Stages and order

B → K′ → M_K′ (its meter) → E → [K″ → M_K″ → EK, only if E's comparison reads "pass"] → summary → the record.

- K′'s meter launches as soon as K′ ends (no wait for a notification, W4b-2k record §1).
- K″ launches only after E is written and E's registered comparison K′ − H32′ reads "pass". Otherwise K″, its meter and EK do not
  run, and P7 is not scoreable.
- Each run directory is fresh. A JSON once written is never rewritten.
- `pmset -g batt` is read before and after every launch (B, K′, M_K′, K″, M_K″), and each JSON stores the readings. A launch on
  battery needs `--battery-deviation` naming its W4b-2z §8 entry, logged before the launch, and Arik's explicit authorization. Long
  stages run under `caffeinate -s -i`. **[Scoped by §9-12.]**
- **The binding** (W4b-2y second review §5). Every launching stage refuses unless git HEAD, the run path's status and the driver's
  sha256 equal B's record. E and EK record the sha256 of every archive file they read. The summary reads those files again and
  reports any changed hash. **[Extended by §9-10: a manifest frozen at B.]**

## 2. The runs, the driver and B

- **K′:** W4b-2k's `_arm_record("H32p")` with `submodel_dt_frac` 1/256, `host_max_step_frac` 1/64, `network_substeps` 80 and its own
  names; W4b-2j's `_arm_run` through W4b-2k's `_as_j`, unchanged. Wall cap 240 min. **[The allowlist, the call, the adapter and
  the cap: §9-2, §9-12.]**
- **K″:** K′'s record with `host_tol_factor` 0.0001 and its own names. Wall cap 240 min.
- **The meters:** as W4b-2k's `stage_M` (W4b-2m's copy): every booked chunk to t_b replayed, M-I1 and M-I2, each replay's log
  reconciled with the booked chunk's, and the norm gate. Deadline 15 min each.
- **The driver** `parflow/cases/w4b2z.py` reuses by import, unchanged: W4b-2k's construction, gates, readers, screen, window reader
  and meter loop; W4b-2m's tolerance gate; W4b-2y's clock model (`clock`, `rule_carry`, `seed_of`, `booked_chain`, `gate_A1`) and its
  input binding. Its own code: K′'s and K″'s records, the deck gates, the clock reading (§3.3), the rain-off follow-through (§3.5), the
  decision row (§5) and the scoring.
- **The tests** `network/tests/test_w4b2z.py` are written before the code, and each fails before it: **[Narrowed, and U1–U10 extended, by §9-11.]**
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
  tolerance at its rung with factor 0.0001 (rung 2 at 1e-09, W4b-2m F2). **[Extended to every deck of both runs by §9-7.]**

If D fails, every reading of that run is "incomplete (D)".

### 3.2 Acceptance and V (each run)

As W4b-2k §3.2 and §9-1, with the readers as hardened at `6c41a6f`: A1–A10 with the rung rule; A6 at every endpoint (at most 2/3 L,
never relaxed); M40 (3,040 records, 38 per chunk); strict M43 with the run's own substeps (80); and V (D; no rung-2 chunk; t_b
reached; every booked chunk metered by distinct chunk records; M-I1 and M-I2; the logs reconciled; the norm gate). **Complete**
means: ran; acceptance exactly "accepted"; t_b reached; no flagged chunk; no rung-2 chunk; all 8 endpoints read; D passes; V holds. **[The roles of M40 and M43: §9-5.]**

Reported beside each run: the accepted host steps, the Newton iterations, the one-iteration share, the full residual at t_b and at
each endpoint, the dump retries and the failed solves; OBS and events against W‴, with the exception set compared to H32′'s 35.

### 3.3 The clock reading (registered and reported; it gates no comparison)

**[The chain prediction is read by §9-3. The states are replaced by §9-4.]**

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
**"confirmed at C′ (finite joint check)"**. b/3 is a chosen screen, not an error bound (W4b-2h §9-5). **[V's source: §9-5.]**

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

**[The delivery, ψ_far and the dense times: §9-6.]** F7's frozen values are printed beside these as context. They are not forecasts, and no reading compares them.

### 3.6 The tolerance check at the finest setting (registered; only if K″ runs)

**tolK = K″ − K′** by the same screen, with V needed on both members: "pass", "exceeds" or "incomplete". **K′'s tolerance status**
is "pass (×0.001 against ×0.0001 at the finest setting)" on "pass", "exceeds" on "exceeds", and "untested" otherwise or when K″ does
not run. It is a sensitivity screen. It does not show that ×0.001 or ×0.0001 is accurate. Reported beside: §3.4's items for tolK,
and K″'s clock against K′'s (descriptive). **[K″'s clock: §9-7.]**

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
not scoreable. Missing, nonfinite or invalid evidence makes a clause unread (for example, an incomplete run or a failed V). **[The general rule is
narrowed, and P1–P8 get clause dependencies, by §9-8.]**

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
- K′: no archived duration is like for like (F8). Wall cap 240 min. **[The cap is soft: §9-12.]** Its meter: deadline 15 min.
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
rests on K′'s own acceptance. The 37 host′ exceedances stay historical exceedances in every row. **[Every row's qualifiers: §9-9.]**

## 6. Not done here

A change to M41′; R3's coupled pair; a carry floor; any /128 run; a further host level or any other refinement; the coupling
interval; any physics; a tolerance level beyond ×0.0001; any reading of the frozen values as forecasts.

## 7. Open questions this registration does not answer

- Whether each of the three refinements is small alone at /32: K′ moves them together.
- Whether the host cap's effect at the rain-off transient has converged. The frozen base-unit pond still rises from /64 to /512 (F7).
- Whether R3 or a carry floor would change the coupled result.
- Whether a pass at b/3 on K_fo's schedule holds on another schedule.

## 8. Deviations

**8-1. D's key-set rule is my build error; the registered E reads "incomplete" (logged 2026-11-10 after E, before the K″ decision and
the summary).** E (`W4b2z_E.json`, written 15:16) reads D "fails" on K′: 265 of 268 decks fail with "the key set differs". So V fails,
K′ − H32′ reads "incomplete", and K″ is not eligible. The cause is my implementation of §9-11 U2's "key sets": `deck_gate` requires each
deck's key set to equal the run's first deck's. That is wrong. Chunk 0 starts from a constant pressure (`Geom.domain.ICPressure.Value`).
Every later chunk starts from a PFB file (`ICPressure.FileName`, `RefPatch`). A chunk with a source field adds the `Solver.EvapTrans`
keys. H32′'s decks have the same pattern. U2's synthetic decks had one key set, so the tests did not find the error. A deck that failed
the key-set step was not checked further, so E did not apply the cap, seed, MinStep and tolerance checks to those 265 decks.

Read only, in memory, after E (nothing written to the archive):
- every K′ deck's key set equals the key set of H32′'s booked deck of the same chunk (0 mismatches of 268);
- cap rnd(ΔK/64), M41′'s seed for the deck's name, MinStep and the rung tolerance pass on all 268 decks; the first decks differ exactly in
  `TimeStep.InitialStep` and `TimeStep.MaxStep`;
- with D passing, `k.coupled_valid` gives V with no reason;
- E's screen numbers, as written: 1,640 rows; largest |d| 0.18908 b (depth row 0 at 0.29165 d); 0 items above b/3; 9 above b/6. With
  D and V passing, K′ − H32′ would read "pass". This is a post hoc reading.

The registered reading stays: E's comparison is "incomplete (D)", and under §1 K″ does not run. P2's D and V clauses are readable misses
under the registered reader. Any continuation (a corrected reader, tests first, a new B, a post hoc E, then K″) is a post-failure
amendment and waits for Arik's call.

## 9. Amendments before the build (the Codex prereg review, 2026-11-10)

Codex reviewed this registration at `957e87a` (`validation/sanity/W4b-2z_prereg_critical_review__2026-11-10.md`, untracked). Its
recommendation: "Amend before building. Retain the experiment." The review supports K′ as defined, one confirmation with M41′
unchanged, and K″ only after a V-gated pass. It asks for corrections to the clock reader and its states, the binding, the roles of
the instrumentation, the rain-off delivery, the scoring, the tests and the caps. It found no W4b-2z driver, test or archive, and no
sign that a prediction used a result read in advance.

**Arik's call:** "have code review then integrate their results", then "proceed". These amendments are that integration. They come
before the build. Nothing was built or run for them. Where an amendment changes registered text, the old text stays, with a marker
that points here. Where §9 and the earlier text differ, §9 governs.

**Unchanged:** the three runs and their settings; M41′; the stages and their order; K′ − H32′ by `k.screen` at b/3 on the 1,640
frozen keys, with V on both members; K″ only after a pass; tolK; no expectation at 0.29165 d; the numbers of P1–P8; the five
numerical rows of §5; no /128 run and no carry floor without a registered rule decision.

**Read before this amendment** (read only; no run):
- Every W4b-2k launch JSON (B, L, the three runs and their meters) records `git_head` `7e8adb1`. H32′ was launched there. `ad47951` is the commit of W4b-2k's driver code.
- From `7e8adb1` to `957e87a`, the run path (with `w4b2.py` and `w4b2c.py`) changes only in `w4b2k.py` (288 lines added, 55
  removed: its later stages).
- `TimeStep.MinStep = rnd(dt0 × 1e-3)` (`parflow_host.py:641`).
- The host's snapshot holds `dt0` (`parflow_host.py:853`), so a restore resets the carry. Only the booked evaluation leaves
  `dt0 = min(the last printed step, ΔK)` (`parflow_host.py:1022`).
- H32′'s record has `cap_min` 180 (`w4b2k.py:72`).
- H32′ wrote 8 decks at chunk 76: `c0076a0`, `c0076r1a0`, `c0076r2a0` and `c0076r3a0`, each with a `d1` retry. The booked name is
  `c0076r3a0d1`.
- The coupler reads `stop_when` only after a chunk commits (`coupler.py:2085`).
- Stage A's `_strip` keeps no array of accepted steps (`w4b2y.py:1168`), and `gate_A1` reads it (`w4b2y.py:332`).
- Stage A's /64 chunk 0: carry 0.0006944 d, seed and cap 5.4e-05 d, 65 steps, last step 1.6e-05 d (the terminal step), last full
  step 5.4e-05 d. Chunk 1's carry is 1.6e-05 d.
- H32″'s meter took 81.49 s (`W4b2m_M_H32pp.json`).
- The iterate record holds `pending_delivered_m3` (`coupler.py:1737`).
- `W4b2k_H32p.json` holds H32′'s run record field by field and `parflow_sha256` `546cca54…`.

### 9-1 The facts, corrected (review §1)

- **F1 replaced.** H32′'s numerical run construction is unchanged since its launch. H32′ was launched at `7e8adb1`. `ad47951` is
  the commit of W4b-2k's driver. `git diff 6c41a6f 957e87a` is empty on the listed path. From `7e8adb1`, only `w4b2k.py` changed, and
  the nine construction and launch functions that W4b-2m F1 names are AST-identical (Codex). I shortened W4b-2m's F1 wrongly. It
  says "launch revision `ad47951` (launched at `7e8adb1`)". My path list also omitted `w4b2.py` and `w4b2c.py`. §9-10's manifest
  includes them.
- **F2, an addition.** `TimeStep.MinStep` depends on the seed: rnd(seed × 1e-3). Every K′ seed of stage A's chain is at most
  0.000326 d, so MinStep rounds to the base unit, 1e-06 d. Every H16′ and H32′ deck has 1e-06 d. D reads it on every deck (§9-7).
- **F4, narrowed.** "One dump retry at chunk 76" describes the booked chain. Each of H32′'s four evaluations of chunk 76 wrote a dump
  retry. Inventories of retries and failures count the booked and the discarded evaluations apart (§9-4).
- **F5, unrounded.** host′: largest 0.558500673 b; at the other endpoints 0.328860471 b. rn′: 0.239877924 b. tol32: 0.005811626 b.
  "At most 0.0058 b" and "at most 0.011 b" are rounded values, not bounds. Read them as "about".
- **F8, scoped.** The 45–69 s range is W4b-2k's three meters. H32″'s meter took 81.49 s. Scaled in proportion to 5,251 steps, the
  H32′ and H32″ meters give about 134 s and 157 s. This shows the workload. It is not a runtime estimate.

### 9-2 K′'s record, its call and U1 (review §2)

- **The allowlist.** K′'s record is H32′'s record with three numerical fields changed: `submodel_dt_frac` 1/256,
  `host_max_step_frac` 1/64 and `network_substeps` 80. Only these other fields can differ: the names (`tag`, `arm`), `prereg`,
  `change`, `base`, the archive directory, and `cap_min` 240 (H32′'s is 180). K″'s record is K′'s with `host_tol_factor` 0.0001,
  its own names, and nothing else changed. "Exactly three fields" (§0 and the header) means three numerical fields.
- **The call.** The check reads the arguments that reach `run_coupled` (`w4b2j.py:523`), not only the record, because `_arm_run`
  sets some arguments itself. The driver intercepts the call for H32′'s record and for K′'s. It compares the complete arguments with
  their nested configuration. A difference outside the allowlist refuses the launch before any directory is made.
- **The frozen baseline.** H32′'s record from the current constructor must equal the run record in `W4b2k_H32p.json`, field by
  field. Thus a change to a shared constructor cannot move both sides of the check.
- **The adapter.** `k._as_j` reads `k.CHANGE[arm]` and `k.PREREG`, so it does not accept new labels. The driver has its own adapter,
  as W4b-2m's did, with W4b-2z's `PREREG` and `CHANGE` for K′ and K″.
- **The records.** M40 stays 38 records per chunk (3,040). Strict M43 uses 80 substeps: 81 samples per chunk, with its allowance for
  a truncated last substep. The 1,640 OBS keys do not change.
- **U1, amended.** It intercepts `run_coupled` and compares the complete forwarded arguments of H32′, K′ and K″. It reads the archived
  baseline. It shows each permitted difference. It shows a refusal before launch for each forbidden change: the feedback, the
  schedule, the contact, the recording (M40, M43, the iterate archive), the checkpoints, K′'s tolerance and M41′'s carry.

### 9-3 The chain prediction, from stage A's record (review §3)

Stage A's JSON keeps the compact chain. `gate_A1` needs the accepted steps, so it cannot read A's JSON directly (Codex:
`KeyError: 'steps'`). Also, `gate_A1` pairs records by position, and a NaN step passes it. The chain prediction is read in this
order:
1. Bind stage A: `W4b2y_A.json` has its manifest sha256 (§9-10), and `y.input_binding(A)` passes.
2. Rebuild the chain: `chain(A["durations"], 64, "R0")`.
3. `_strip` of the rebuilt chain must equal A's stored chain, and its summary must equal A's. Otherwise the chain prediction is
   "unread".
4. Validate K′'s booked chunks: chunks 0–79, each once, in order, each with its chunk identity; finite values; the deck fields read;
   each log complete. A chunk that fails is "unread".
5. Apply `gate_A1` to the rebuilt chain and the validated chunks. Compare each chunk length with A's (within 1e-12 d).

U3 adds the compact-archive path, missing, duplicate and reordered chunks, nonfinite values and malformed logs. Its expected values
are literals (§9-11), not outputs of the clock function.

### 9-4 The clock: the carry, the parts of the reading and the causes (review §4)

**The carry.** A rejected evaluation does not pass its last step to the next chunk. A restore resets `dt0` together with the
pressure state. Only the booked evaluation leaves the carry. In a booked name `c<k>[r<rej>]a<rung>[d<m>]`, r counts the restores in
the chunk. It is not a rung, not a dump retry and not a count of feedback iterations. a is the rung, and d is the dump retry.

**The failures.** A failed solve in a discarded evaluation does not change the carry. A failed solve in the booked evaluation can
change its last step, and so the later carries. The per-chunk arithmetic reads the booked evaluation's ordered KINSOL solve blocks.
It gives `clock(fails=...)` their zero-based solve-attempt indices. W4b-2k's history parser (`w4b2k.py:245`) is the start. A short
terminal step is not a failure.

**The last full step** is the accepted step before the terminal step, with a flag for a clipped terminal step. It need not equal the
cap. The carry is the printed last step, which is the terminal step (stage A's chunk 0: 1.6e-05 d).

**§3.3's states are replaced by four separate parts:**
- (a) **the chain:** "agrees" (every chunk passes §9-3), "departs at chunk n", or "unread";
- (b) **the per-chunk arithmetic:** "holds" (at every chunk), "mismatch at chunk m, needs diagnosis", or "unread";
- (c) **the failures and retries:** the failed solves, the dump retries and the rungs, listed for the booked and the discarded
  evaluations apart;
- (d) **the coupled acceptance:** §3.2, unchanged.

"As predicted" is (a) "agrees" with (b) "holds". A failure in a discarded evaluation is listed in (c), and it does not change (a).
But A1 needs zero native failures and the registered schedule (`w4b2v.py:810`), so it fails (d). The clock reading waives no
acceptance requirement.

**A departure.** If (a) departs at n and (b) holds, the reading is "a realized host-step sequence departure at chunk n". If a chunk
length differs from A's, it is "a changed coupling schedule at chunk n", and A1 fails. Every antecedent at n is listed: the chunk
length, the failed solves at n and before it, the dump retries, the rungs, and a carry that changed at n − 1. Their order is a
display convention, not a cause. "(b) holds" shows consistency with the supplied carry, rung, retry and failures. It does not name the
cause.

**A mismatch** does not prove the clock model wrong. A wrong parse, a wrong choice of evaluation, a wrong seed construction or changed
code gives the same result. It is reported as "an arithmetic mismatch, needs diagnosis", beside the first chain departure.

U3 adds: a failure in a discarded evaluation; a clipped terminal step with no failure; a departure carried from a predecessor's
retry; and mixed unread and mismatching evidence.

### 9-5 The comparison and the roles of the instrumentation (review §5)

- **The OBS screen** stays §3.4: `k.screen` with V on both members. H32′'s V comes from `W4b2k_review.json`. `W4b2k_E.json` is used
  only when that value is absent. An explicit `False` never falls back (as W4b-2m's `_twin_valid`, `w4b2m.py:313`).
- **M40 and strict M43 do not gate the OBS screen.** This is their inherited role: `h.run_complete` reads neither, and
  `h.arm_acceptance` records both with `gates=False`.
- **Their consequences.** Strict M43 on both members is necessary before the dense comparison (§3.5) and the event comparisons. If
  M40 or strict M43 fails, the OBS state stays as `k.screen` gives it, with the note "instrumentation failed (M40 or M43)". The
  hand-off is then qualified (§9-9).
- **U4, amended.** E and EK fixtures with V false, and V absent, on each member. The stored state and K″'s launch decision follow the
  gated result.

### 9-6 The rain-off follow-through: the delivery and the times (review §6)

- **Exchange is not delivery.** `source_in_L` is the requested exchange. `source_booked_L` includes the deviation field. §3.5 adds
  chunk 74's capture (the deviation field) and chunk 75's pending delivery from the booked evaluation's iterate record
  (`pending_delivered_m3`), with their difference and its sign. In the archive, chunk 75's delivery reproduces chunk 74's capture
  (Codex).
- **ψ_far.** Chunk 75's `Psi_in` at attempt 0, iterate 0 is the far pressure from booked chunk 74's end state, before feedback
  relaxation. The reader needs exactly one record (k = 75, attempt 0, it 0), the 19 segments, and 19 × 4 finite values in m.
  Otherwise it is "unread".
- **The dense times.** Even substeps are common times in exact arithmetic, but not always the same floats. The reader matches samples
  per chunk by their M43 offsets: K′'s sample 2j against H32′'s sample j. A shared chunk endpoint counts once. An extra terminal
  sample with no partner is reported and not compared. A time difference of more than 1e-12 d makes the dense reading "unread".
  (Codex: H32′'s 40-substep times and J2′'s even 80-substep times differ by at most 5.55e-17 d.)
- **The units.** At 0.29165 d, the V_F b is 0.2222 L for the total and 0.01111 L for row 8.
- **U8, amended.** The capture–delivery difference; the separate b and units; a truncated M43 substep; duplicate and missing iterate
  records; invalid M43.

### 9-7 K″: its decks and its clock (review §7)

- K″ runs only after a V-gated K′ − H32′ "pass", as registered. After an exceedance, K″ is a separate diagnostic and not in this
  package. That reading stays "a difference at ×0.001, with K′'s tolerance sensitivity untested".
- **D, extended to every deck of both runs.** `MaxStep` = rnd(ΔK_k/64). `InitialStep` = M41′'s seed for the deck's name (its rung
  and dump retry) from the booked carry. `MinStep` = rnd(seed × 1e-3). The tolerance is its rung's: for K′, 1e-09 at rungs 0, 1 and
  3 and 1e-08 at rung 2; for K″, 1e-10 and 1e-09. A booked rung-2 chunk of K″ makes K″ not complete, although its tolerance equals
  K′'s rung-0 tolerance.
- **K″'s clock** is read by §9-4's method. Its difference from K′'s clock is reported apart. A clock difference from the tolerance is
  part of the tolerance response. Alone, it is not a failed tolK.

### 9-8 The predictions: the clause dependencies (review §8)

§3.10's general rule is narrowed. Applied to every clause, "an incomplete run makes a clause unread" would make P2 unable to miss.
The rule now: a clause is unread only when its evidence is missing, nonfinite or invalid. A recorded event that the clause predicts
absent is a readable miss.

- **P1.** "B" is the first formal B after the build commit. The planned failing runs of the tests before the code are not B.
- **P2.** A recorded failure to reach t_b, a failed D, a flag, a rung other than 0, a failed M40 or strict M43, or a failed V is a
  readable miss of its clause. A clause is unread only when its record is missing.
- **P3.** Its first clause reads "(a) agrees and (b) holds" (§9-4). A readable departure or mismatch at any chunk is a readable miss,
  even if a later chunk is unread. A hit needs all 80 chunks read. The step total needs all 80 chunks, and each seed needs its chunk.
  Its basis is narrowed: given its seed, cap, stop, minimum step, dump behavior and solve history, the clock arithmetic has no direct
  radial or network argument. The radial and network settings can change the sources, the feedback and the failures, and through
  them the realized clock.
- **P4.** Its clauses need valid comparison evidence (D, and V on both members). "Neither was measured at /32" is replaced by: "The
  next host increment (/32 → /64) and the radial and network increment at a host setting finer than /16 are not measured." The
  confidence stays low–moderate. 0.329 b is already near b/3.
- **P5.** A recorded A6 failure is a readable miss of the A6 clause. Missing residual evidence is unread.
- **P6.** The interval stays. Its two clauses are not independent. With no zero-iteration step and at most 10 % of steps at one
  iteration, the total is at least 9,977 (5,251 × 1.9). Thus 8,000–9,976 needs zero-iteration steps or a miss of the second clause.
  H32′'s and J2′'s exact averages on 5,251 steps give about 11,154 and 12,089 (Codex).
- **P7.** Two parts. "K″ is complete" is read as P2. "tolK reads pass" and "the largest |d| at most 0.05 b" need valid comparison
  evidence. P7 stays not scoreable if K″ does not run.
- **P8.** Four clauses: every event record read; every both-observed pair within; no censoring change; the 15 named depletions within.
  A failed strict M43 on K′ is a readable miss of the first clause, and the other three are then unread.

### 9-9 The decision rows: the qualifiers (review §9)

The five rows of §5 stay. Every row carries these qualifiers, each read apart:
- K′'s clock (§9-4 (a)–(c)), and K″'s when K″ runs;
- M40 and strict M43 of each run;
- the events: the exceptions, censoring changes, unread events and the limits of localization.

A stepping departure with (b) holding: the chain prediction is not confirmed, and the comparison stands on its own gates. An unread
clock or an arithmetic mismatch: the readable numerical results stay, and the open audit is named. A row with an open required audit
(the clock, M40 or M43) is not reported as a complete package. An OBS pass with event exceptions, changed censoring or unread events
carries that limit (W4b-2h §9-9).

The "pass / pass" hand-off keeps all of W4b-2h §9-9's coupling-package requirements: the physical inner controls on the common
coarse intervals; the realized histories archived; an inner check on the finest intended schedule; one host tolerance across the
arms, with its sensitivity checked on the fine configuration; a restart diagnostic; coarse → half → quarter for a trend claim; M43 on
every arm, with validated event grids. The prohibition stays: no /128 run with M41′ unchanged, and no carry floor, without a separate
rule decision.

### 9-10 The binding: a manifest frozen at B (review §10)

§1's binding (HEAD, the run path's status, the driver's sha256) stays, but it is not sufficient. The status cannot tell two versions
of a modified file apart, and the driver's hash does not cover what the driver imports. B freezes a manifest:
1. **The source:** the sha256 of every repository file in the import closure of `w4b2z.py` (the network package and every
   `parflow/cases` module it imports, `w4b2.py` and `w4b2c.py` among them), and of the six test files. The closure must be clean in
   git at B.
2. **Stage A:** the sha256 of `W4b2y_A.json`, and `y.input_binding(A)` passing (its 324 inputs).
3. **The comparators:** the sha256 of every regular file under `~/parflow-runs/w4b2k/` `H32p`, `H16p`, `J2p` and their meter
   directories, and of the top-level `W4b2k_*.json` and `*_meter.npz`; under `~/parflow-runs/w4b2m/`, of `H32pp`, its meter and
   `W4b2m_*.json`; and of every other file under `~/parflow-runs/` that E's readers open in a dry read at B (H32′ against itself,
   with an `open` hook).
4. **The executable:** the ParFlow binary's sha256 must equal H32′'s archived `parflow_sha256` (`546cca54…`). The launcher's
   identity (the ParFlow path and the Python, numpy and pftools versions) must equal H32′'s provenance.

Before each launch (K′, M_K′, K″, M_K″) and each reading stage (E, EK, the summary), the stage verifies the manifest. A changed or
missing file refuses the stage, with a record: no launch, and no conclusion. U7 adds three cases, each through the real launch path:
changed content of a shared file with the status unchanged, a changed archive input, and a changed executable.

Codex found all 324 inputs of stage A unchanged, and the executable equal to H32′'s. The manifest closes a gap in enforcement. No
substitution was seen.

### 9-11 The tests: independent values and stage-level failures (review §11)

U1, U3, U4, U7 and U8 add what §9-2 to §9-10 name. The others add:
- **U2:** both runs' caps, seeds and MinStep on every deck; malformed names and key sets; the decks of rejected evaluations; the
  literal rung tolerances.
- **U5:** every numerical row of §5 with each run's clock, instrumentation and event qualifiers.
- **U6:** a partial directory with no stage JSON; an incomplete run; a meter failure; no second launch.
- **U9:** a readable failure against missing evidence; equality and the adjacent floats at each numerical boundary.
- **U10:** a deadline crossed during staging, during a child, during the meter and after the last chunk, with the stop recorded.

The clock fixtures are literals: stage A's chunk 0 (65 steps, first step 5.4e-05 d, last step 1.6e-05 d) and F3's chunk-73 and
chunk-74 values. No expected value comes from the function under test.

§2's "each fails before it" is narrowed. A test of new behavior fails before the code. A test that documents correct imported
behavior can pass at once. The test commit lists which tests pass before the code.

### 9-12 Caps, directories and power (review §12)

- **The 240-min cap is soft.** The inherited `stop_when` is read after each chunk commits (`coupler.py:2085`). It cannot stop a hung
  native solve or a long chunk, so a run can pass 240 min by up to one chunk. No hard deadline is added, because it would change the
  launch path. A run stopped by the cap is incomplete and is not extended. If no chunk commits for 60 min, I report it to Arik, and
  the stop is Arik's call.
- **The meters** keep W4b-2k's enforced 15-min deadline with the process-group kill (U10).
- **Fresh directories.** The driver refuses before it calls an inherited helper if the run's directory or its meter's directory
  exists. The inherited `_arm_run` and `replay_set` can move an existing directory aside.
- **Power.** "Every launch" in §1 means the five stages B, K′, M_K′, K″ and M_K″. A meter's replays are inside its stage. Each stage
  reads `pmset -g batt` at its start and at its end. The end reading, the stop record and the outcome are written on every return,
  early returns and exceptions included.

**8-2. The post-failure amendment (Arik's call 2026-11-10: "Correct D, then run K″"; logged before any affected build or stage).**
- **The corrected key-set rule.** Each deck's key set must equal the key set of the reference run's booked deck at the same chunk (K′:
  H32′'s; K″: K′'s). A deck at a chunk with no reference booked deck fails. Every other D check is unchanged, and it now applies to every
  deck whose key set passes.
- **Tests first.** U2 is amended to pass the reference key sets, with the chunk-0 / PFB / EvapTrans key pattern. A new U11 tests the rule
  on that pattern, and an integration test reads K′'s archive. They fail before the code.
- **Stages.** B2 (the six test files and a new manifest, `W4b2z_B2.json`) → E2 (E with the corrected D, labelled post hoc,
  `W4b2z_E2.json`) → K″ only if E2's V-gated comparison reads "pass" → M_K″ → EK (K′'s V from E2) → summary. Every stage after B2 binds
  to B2's manifest and provenance. The registered B stays the record for P1, and the registered E stays in the archive.
- **Scoring and reading.** The summary reports the registered scoring (with E) and the post hoc scoring (with E2) apart. The decision row
  comes from E2 and EK, labelled "after the post-failure amendment §8-2".
- **What it can mean.** K″ runs on the same launch path, with its call gate unchanged; only the reader changed. A pass through E2 is
  "pass after a post-failure correction of D's reader", not a registered pass.
- **Built 2026-11-10** (`cd0b193` tests, 7 failing before the code; then the code): `deck_gate` needs the reference's same-chunk key sets
  (`ref_keys`, read from the reference's ledger), stages B2 and E2, K″ and EK on E2, every later stage bound to B2, and the summary's two
  scorings. All 16 W4b-2z tests pass, the integration on K′'s 268 decks among them. Two test expectations were corrected after the first
  run of the code: U2's reference key sets were written with an integer `**` keyword, and U11 expected a recorded V failure to leave P2
  unread, but §9-8 makes it a readable miss.

**Codex's landed review integrated 2026-11-11** (record §12; review `validation/sanity/W4b-2z_critical_review__2026-11-11.md`,
untracked): "Accept with corrections." Every landed number and both scorings stay. Reader and binding defects fixed for reuse (tests
`00fd13f`, code `9365784`); the re-read `W4b2z_review.json` changes nothing landed. The dense excursion above b/3 covers rows 0–8 (row 0
−0.452 b). The decision row's qualifiers are corrected.
