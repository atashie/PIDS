# W4b-2h pre-registration — the host step at the joint arm's other settings

**Date:** 2026-10-30, registered before any build or run.

**Parent:** the W4b-2j record (`validation/sanity/W4b-2j_joint_inner_arm__2026-10-30.md`), §9.6, and Codex's review of
the landed W4b-2j package (`validation/sanity/W4b-2j_critical_review__2026-10-30.md`, untracked), §9.

**Registered on Arik's** "proceed" (2026-10-30), after my recommendation: integrate the review, then this registration.
The build waits for Arik's call: build as registered, or a Codex prereg review first.

**Status:** FINAL when committed. Deviations go in §8 before the affected gate or reading is evaluated.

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
  run, a deviation is logged, and an identity run of J (bit-equal on every file) is added before any comparison.
- **F2. The definitions since the comparators were written.** M40's `n_cap_att` (redefined at `a3546f7`) is the same in J,
  J2 and these runs. M43 and every M40 field are unchanged since `b657684`.
- **F3. The host clock** (W4b-2i's failure-free clock on K_fo's 80 chunks): rnd(ΔK/8) 673 steps, rnd(ΔK/16) 1,360,
  rnd(ΔK/32) 2,737, rnd(ΔK/64) 5,251. The smallest caps are 2.17e-4, 1.08e-4, 5.40e-5 and 2.70e-5 d. J's and J2's accepted
  steps equal the clock (673, 1,360).
- **F4. What is carried forward by name** (W4b-2j record §3–§4):
  - the 8 settlement failures: depth rows 11–18 at 0.167 d (|J2 − J| 0.341–0.349 b);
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
- **The tests** `network/tests/test_w4b2h.py` are written before the code:
  - **U1** the runs' arguments: J's with exactly the registered changes, for H16, H32 and K in each case of §3.4;
  - **U2** the settlement readings, the candidate rule, K's settings and the stopping rule;
  - **U3** the signed comparisons, their split J2 − J = (H16 − J) + (J2 − H16), and the carried items by name;
  - **U4** event readability depends on each run's strict M43 check;
  - **U5** the order (no K without E1's candidate; no E1 without both meters);
  - **U6** the power gate at every launch, and `main` forwarding the deviation.
- **B** runs `test_w4b2h.py` and `test_w4b2j.py`. If the build changes shared code, B also runs the network and cases suites,
  and F1's identity run is added.

## 3. Gates and readings

### 3.1 Each run's acceptance

As W4b-2j §3.2: A1–A10 with the rung rule, M40's reconciliation and the strict M43 check (W4b-2j's `m43_check` at
`001f23c`), each reported in the A record. **A run's located events are read only if its strict M43 check passes.**
Otherwise its events read "not read (M43)".

### 3.2 Each run against W‴ (reported)

H16, H32 and K against W‴ on all 1,640 comparable items, the closures and the located events: W4b-2j's `run_reading`, with
the b/4 resolution rule on every event pair. The 22 J2 exceptions and the 15 named depletions are listed by name.

### 3.3 The signed comparisons (reported; gating nothing)

On every comparable item that both runs read:
- d_h1 = H16 − J;
- d_rn = J2 − H16;
- d_h2 = H32 − H16.

For each comparison: the largest |d|/b and its item; the counts above b/6 and b/3; and the 8 settlement rows by name. On
those rows, the split J2 − J = d_h1 + d_rn (an identity of the archives) is reported. That is a path split with the host
step first; it is not a causal decomposition, and no ratio is read as a fraction of error.

### 3.4 The settlement readings, the candidate and the confirmation (registered)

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

### 3.6 Predictions (registered; separate from the readings)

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

## 4. Costs, wall caps, conduct

- H16 and H32 concurrently, about 35–45 min; the meters about 1 min each; K about 40–75 min, depending on the case. Soft
  wall caps: H16 120 min, H32 180 min, K 240 min.
- The walls are concurrent and not comparable with W4b-2j's solo walls.
- Power, caffeinate and deviations: §1.

## 5. What comes out, and the decisions it feeds (each Arik's call)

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

(none)
