# W4b-2v pre-registration — the numerical qualification of the area candidate: host tolerance, interface stopping and chunk refinement, each apart

**Date:** 2026-10-21, registered before any build or run.

**Parent:** the W4b-2s record (`validation/sanity/W4b-2s_area_candidate__2026-10-17.md` §11.4–§11.5) and Codex's W4b-2s
review (`validation/sanity/W4b-2s_critical_review__2026-10-18.md`, untracked), §4 and §5 step 2. This is step 5 of the W4b-2t
record's §8.7 sequence (the numerical qualification gap; W4b-2q record §10.7 step 3), on the construction W4b-2s accepted.

**Registered on Arik's** "Integrate codex's findings then proceed" (2026-10-18) and "proceed". The build waits for Arik's
call: build as registered, or a Codex prereg review first.

**Status:** FINAL when committed. Deviations go in §8 before the affected gate or reading is evaluated.

**Landed 2026-10-29:** `validation/sanity/W4b-2v_numerical_qualification__2026-10-29.md`. The package reads "within budget
except 644 items", and S1 is the only source. P1–P9 and P11–P13 hit, and P10 misses. Nothing above this note changed.

**Codex review integrated 2026-10-29** (record §15). The reading and the scores stand. Three things change:
- the passing items are read as "passing the registered three-comparison screen", not as qualified;
- `package_reading` is repaired (an unread arm behind a sensitivity now reads "incomplete");
- an archive-only supplement (`W4b2v_review.json`) reads S2 on every item and event.

S1 and S2 refine the schedule with its dependent time-integration settings: the coupling interval, the sub-models' step cap
and the host's step controls.

**Label.** W4b-2v ("the numerical qualification").
- **The run being qualified** is W4b-2s's W: contact_override "area", host tolerance ×0.01, the interface loop at tol_p 2e-4 m
  with max_iter 8, K_fo's forced schedule, from t = 0 to t_b. It is called **the baseline** below.
- **Three comparisons**, each changing one numerical setting of the baseline and nothing else (review §4):

| arm | the one change | the question |
|---|---|---|
| T | host tolerance ×0.001 (from ×0.01) | is ×0.01 adequate for the decision quantities? |
| I | interface tol_p 2e-5 m (from 2e-4), with max_iter 24 (from 8) | does stopping at tol_p = 2e-4 m change them? |
| S1 | every chunk of the schedule split in two | does the coupled trajectory change when the time step is refined? |
| S2 | every chunk of S1 split in two (only on §3.5's trigger) | does the S1 difference decrease? |

- **One new construction:** M39, an optional terminal checkpoint (§2.1). It is off by default and bit-identical when off. A
  re-run of the baseline with it on (W′) is the identity gate.
- **The candidate stays a candidate.** The registered contact stays the default of every registered run, whatever this package
  reads, until Arik adopts a construction.
- No W4b-2s, W4b-2t or W4b-2q gate, reading or prediction is re-read.

**Archive:** `~/parflow-runs/w4b2v/` (fresh). Read only:
- `~/parflow-runs/w4b2s/`: `W/`, `W4b2s_W.json`, `W4b2s_M.json`, `W4b2s_E.json`, `M_W_meter.npz`, `W4b2s_review.json`;
- `~/parflow-runs/w4b2q/`: `W4b2q_E.json` (τ), `W4b2q_H.json`; K_fo's `coupled.npz` (the schedule).

Units: m³ unless stated; 1 L = 1e-3 m³, 1 mL = 1e-6 m³; rates in m³/d; pressures and heads in m; times in d. τ is W4b-2q's
comparison tolerance from R4's value (W4b-2q prereg §4.1), read from `W4b2q_E.json`.

**Not in this package:**
- a native active-dry-wall test (W4b-2s record §11.5). It is needed before any claim of robustness at active dry walls, not
  before this same-window work;
- a construction hypothesis (activation, pressure sampling, ownership or placement);
- any change of a physical law: capture, pending delivery, intake, contact, storage or outlet. No same-chunk delivery, no
  held-rate replay, no new capture policy;
- R4 or any resolved run, and any change of τ;
- a fallback setting for a failed arm, a third host tolerance, or a third refinement.

## 0. What this package is

W4b-2s showed that "area" runs the window cleanly and keeps its books. It did not measure the baseline's numerical error:
W − C2 changes a contact law, not a numerical setting, and the interface residual criterion does not bound an observable's
error (review §4). This package measures the baseline's sensitivity to each of its three numerical settings, apart, on every
observable W4b-2s read, against a budget declared here.

**What it can establish:**
- for each observable and endpoint, whether each one-setting change moves it by less than its share of the budget;
- where an observable is sensitive, which setting it is sensitive to.

**What it cannot establish:**
- a rigorous error bound. Three small one-factor sensitivities are not a combined bound (review §4). The sum is reported as a
  screening total only;
- a convergence order. One refinement pair supports a sensitivity statement (review §4);
- anything about other windows, soils or initial states, or about an active dry wall;
- better physics. The 81.88 L subsurface intake gap against R4 is a construction question (W4b-2s record §11.5 item 3).

### 0.1 Facts from the code and the archives, read at registration (NOT predictions)

- **F1. The baseline's settings** (`W4b2s_W.json`):
  - W4b-2q's `_c_run` keywords with contact_override "area": water_limited, correction_wall "capped", wet_gain_diag, the
    controlled rain schedule ((0, t_a, 0.5), (t_b, 0.45831, 0.5)) and the extra switches, t_end = t_b = 0.374982 d;
  - host_tol_factor 0.01. The host's base ResidualTol is 1e-6 (`HostConfig.tol`), so rung 0 runs at 1e-8;
  - feedback: max_iter 8, tol_p 2e-4 m, relax "aitken", omega0 0.5, on_limit "flag", max_halvings 2, host True;
  - stop_flagged 3 (3 consecutive flagged chunks stop the run), cap 120 min.
- **F2. K_fo's schedule** (W4b-2q's `k_schedule`): 80 chunks.
  - 71 chunks of 0.003472 d; chunks 62 and 68 of 0.001736 d (K_fo's own halvings); chunk 73 of 0.004066 d (to t_a);
    chunk 75 of 0.016767 d; chunks 74 and 76–79 of 0.020833 d.
  - In host-clock units (BASE = 1e-6 d), chunks 74–79 are odd (20,833 and 16,767).
  - Every rain switch, extra switch and endpoint is a chunk boundary. The endpoints are boundaries 24, 36, 48, 60, 73, 76,
    78 and 80.
- **F3. The baseline's cost** (`W4b2s_W.json`): 271 native evaluations, 1,248 native steps, 3,507 Newton iterations, 646 s;
  0 native failures; every chunk converged in 3–4 evaluations. H1's meter on it (`W4b2s_M.json`): 21 s.
- **F4. What the chunk length controls** (parflow_host.py, coupler.py):
  - each chunk is one ParFlow run, with MaxStep = the chunk length and InitialStep = the carried native step (dt/5 on the
    first chunk), growth 1.3;
  - the radial sub-models' maximum step is submodel_dt_frac (0.015625) × the chunk;
  - the forcing handed to the host (sources, rain) is constant over a chunk, and the interface loop iterates once per chunk.

  So a split chunk refines the coupling step, the sub-models' maximum step and the host's step cap together. It changes no
  law.
- **F5. The host's ladder** (parflow_host.py:56): rung 0 the carried step, rung 1 step/4, rung 2 ResidualTol 1e-5, rung 3
  maxfail 9. The tolerance factor scales every rung's tolerance, rung 2's included. So at ×0.001, rung 2 runs at 1e-8, the
  baseline's rung-0 tolerance.
- **F6. Precedents for the tighter settings:**
  - the interface: W4b-2c's K10 (tol_p 2e-5, max_iter 16, on_limit "halve", host ×1, the registered contact) reached
    0.4583 d on FO in 106 chunks with no flag: 455 evaluations, at most 20 in one chunk, 997 s;
  - the host: no FO run at ×0.001 exists. On the V2b pad, ×0.001 was feasible at row 17 (about 4 times the native steps of
    ×0.01) and infeasible at row 21 (W4b-1d-tol).
- **F7. The event detection** (`w4b2r.events`): an onset or depletion is the first chunk boundary where the state holds, so
  its time resolution is the chunk length (0.003472 d on most of the schedule). The onset τ's floor, 0.003472 d, is that same
  length (W4b-2q prereg §4.1).
- **F8. The baseline's residuals and books** (W4b-2s record §5, §11.4): the largest accepted scaled residual 0.936 (chunk 56),
  0.930 from chunk 62; every OBS closure term ≤ 3.1e-4 τ; the host domain residual −0.025 to −0.080 L.
- **F9. The terminal state is not checkpointed.** W's checkpoints c0001–c0080 are the starts of chunks 0–79. M38's identity
  covers chunks 0–78 (W4b-2s A9).
- **F10. The observables** (`W4b2s_E.json`): 1,800 OBS items (16 observables, 8 endpoints, totals, means and rows; the
  `comparable` flag from W4b-2q) and 80 event items, with τ per item.
- **F11. Where the earlier qualification gap was:** V and depth at 0.167 d, and the downstream exit ((iv) out) from 0.208 d
  (W4b-2q record §10.2).

## 1. Stages and order

```
B → W′ → {T, I, S1} → S2 (only on §3.5's trigger) → M (each arm) → E → summary
```

- **B fails:** nothing runs.
- **W′ fails its identity (§3.2):** nothing else is read. A deviation finds the cause first.
- **T, I and S1** run after W′ passes, concurrently. Their wall times are then not comparable with W's; their native counts
  are.
- **An arm that stops early** (a flag stop, a native infeasibility, its wall cap) is not re-run, and no fallback setting runs
  (§3.4). The endpoints it did not reach read "not read".
- **M** runs on each arm that reached an endpoint.
- **E** reads the arms' acceptance (§3.3), the contributions (§3.4) and the package reading (§3.6).

## 2. Constructions

### 2.1 M39 — the terminal checkpoint

- `Coupler.run(..., final_checkpoint=False)`. When True and `on_chunk_start` is given, the run calls `on_chunk_start(n,
  checkpoint(...))` once more after its last chunk, with the end state. n is the number of chunks run, so `run_coupled`
  writes it as c<n+1>.npz.
- A stopped run gets it too: its state at the stop.
- `run_coupled(..., final_checkpoint=False)` passes it through. Default off: bit-identical (U1).
- With it on, M38's identity covers every chunk, the last one included (review §3).

### 2.2 The arms

Every arm is the baseline's `_w_run` keywords (W4b-2s) with `final_checkpoint=True` and exactly one more change:

| arm | the change | wall cap (soft) |
|---|---|---|
| W′ | none | 120 min |
| T | host_tol_factor 0.001 | 240 min |
| I | feedback tol_p 2e-5 m and max_iter 24; nothing else in the feedback changes | 180 min |
| S1 | schedule = halve(K_fo's schedule) | 120 min |
| S2 | schedule = halve(halve(K_fo's schedule)) | 240 min |

- **halve(sched):** each chunk of n host-clock units becomes ⌊n/2⌋ then n − ⌊n/2⌋. It keeps every original boundary, so
  every rain switch, extra switch and endpoint (F2). S1 has 160 chunks and S2 320.
- **The choices.**
  - ×0.001 and tol_p/10 are one order of magnitude past the baseline: initial probes, not accuracy bounds (review §4).
  - max_iter 24 is W4b-2t's registered replay budget. It is the iteration cap the review asks for (review §4).
  - The interface test keeps the baseline's host tolerance, and the schedule test keeps both tolerances. These are the
    "chosen" settings of review §4 if T and I read "within budget". If T or I finds a setting inadequate, S1 still runs at
    the baseline's settings, so each comparison stays a one-setting change around the baseline. A combined comparison at
    tighter settings is then a separate registration (§5).
- **Unchanged on every arm:** "area", every physical law, the forcing, the feedback's other keys, stop_flagged 3, the
  checkpoints, the iterate archive and the incremental stream.

### 2.3 M — the meter

H1's construction (W4b-2q `_replay_arm`, tol_mult 1, step_div 1) on each arm's accepted chunks to the last endpoint reached,
with M-I1 and M-I2 against the arm's own archive, as W4b-2s §2.6. W′'s meter is not run: W′ is bit-identical to W (§3.2), so
W's `M_W_meter.npz` serves.

### 2.4 The driver and B (tests first)

`parflow/cases/w4b2v.py`, `network/tests/test_w4b2v.py`. The tests are written before the code:
- **U1.** M39 off: a mock run's records, series and checkpoints equal a run without the keyword.
- **U2.** M39 on: one extra checkpoint, at k = n and t = t_end. Its V, sub-model states and host snapshot equal the run's
  final state. The earlier checkpoints equal those of a run with it off. A stopped run's extra checkpoint is at the stop.
- **U3.** M38 on a mock run with the terminal checkpoint: the identity covers every chunk.
- **U4.** halve: the sums, the BASE tiling, the kept boundaries, the odd lengths, halve(halve).
- **U5.** The arms' arguments. Each arm's `run_coupled` keywords, recorded through a monkeypatched recorder (W4b-2s test 5),
  equal the baseline's apart from final_checkpoint and its one change.
- **U6.** The full-archive identity comparator (W′ against W) fails on a one-bit change in any record, series, checkpoint,
  deck or pressure file.
- **U7.** The contribution reader (§3.4): the budgets, the categories, and "not read" after an arm's first flag, stop, cap or
  rung-2 chunk.
- **U8.** The event reader (§3.4): the states, the τ/3 budget, the detection-bracket label.
- **U9.** The package reading and S2's trigger (§3.5, §3.6).
- **U10.** The readers on a refined grid: endpoints, events and M38's inputs on a synthetic series with split chunks.
- **U11.** The rung reader: the ladder rung of every accepted host run, from the host's attempt records (`attempts`: chunk,
  rung, name), checked against each native deck's ResidualTol.

B's reading: U1–U11 pass, and the network and cases suites pass with no new failure or skip. M39 changes shared coupler
code, so both suites run.

## 3. Gates and readings

### 3.1 B (`W4b2v_B.json`)

As §2.4.

### 3.2 W′ — the identity (`W4b2v_Wp.json`)

W′ passes when it is bit-identical to W on:
- every iterate record (`iterates.json`);
- every series of `coupled.npz`, and the host's ledger rows;
- checkpoints c0001–c0080;
- every native evaluation's deck and `press.00001` (271);

and has one more checkpoint, c0081. M38 on W′ then covers chunks 0–79 (A9 with the terminal chunk).

### 3.3 Each arm's acceptance (`W4b2v_E.json`, `A`)

W4b-2s's A1–A10 (§3.4 of its prereg) on each arm, with two changes:
- **A1** reads the arm's own schedule (S1 and S2: theirs);
- **A2** has no F stage: a flagged chunk is a flag (§3.4).

An arm whose A4–A9 fail is "not accepted", and none of its values is read. W4b-2s's review readers (switch_parts,
reweighting_profile, reopening_memory) are reported on every arm, gating nothing. R_k is reported, never booked, and nothing
is tuned to make it small (review §3).

### 3.4 The contributions and the budget (`W4b2v_E.json`, `items`, `events`)

**The contributions.** For each item x at endpoint e:
- e_T = |T − W|, e_I = |I − W|, e_S = |S1 − W|;
- W's closure term c (W4b-2q prereg §4.2: |c_R| for P, the classes (i)–(iv), T_c and X_c; the network books' residual for V,
  depth and A).

**When an arm's value is read.** At e, when:
- the arm reached e and is accepted (§3.3);
- no chunk before e was flagged;
- for T, no accepted host run before e used rung 2 (F5: it would not be tighter than the baseline).

Otherwise the contribution reads "not read (⟨arm⟩: ⟨flag | stop | cap | rung | not accepted⟩)". A flagged run is never read as
accurate because an endpoint agrees (review §4).

**The budget**, declared here:
- **Volumes, depths and transfers:** b = τ/9 per contribution, so that the three shares sum to τ/3, W4b-2q's qualification
  threshold.
- **Event times:** b = τ/3 per contribution. F7: the detection resolution is one chunk, the same length as τ's floor, so
  τ/9 is below what the boundary grid can resolve.
- **The closure:** c ≤ τ/3, W4b-2q's rule.

**An item's category:**
- **"within budget":** e_T, e_I and e_S are read, each ≤ b, and c ≤ τ/3;
- **"sensitive (⟨sources⟩)":** at least one read contribution > b. Each source is named, with e_x/τ;
- **"not within budget on closure":** c > τ/3;
- **"not read (⟨arm⟩)":** as above;
- **"not comparable":** W4b-2q's `comparable` is false. "Not comparable" is never read as within budget.

**Events** use W4b-2q's event states (`censored_reading`), with the arm in the "rep" role and W in the "res" role:
- both observed: |Δt| against b;
- the state differs (one side censored, or ponded against dry): "sensitive (⟨source⟩: state)";
- jointly censored, or no event on either: labelled, no comparison.

For S1 and S2, each event also carries a label, reported and gating nothing: "within W's detection bracket" when the arm's
time is in (t_W − Δt_W, t_W], where Δt_W is W's chunk length before t_W.

**The screening total.** Σ = e_T + e_I + e_S per item, reported against τ/3. It is a screening total, not a bound (review
§4).

**Named items** (F11; reported apart, gated like every other item): V_F and depth, total and rows, at 0.167 d; (iv) out at
0.208 d and later.

### 3.5 S2's trigger and reading

- **The trigger:** S1 is accepted, and at least one comparable item has e_S > b at an endpoint where S1 is read. Otherwise S2
  does not run.
- **The reading,** on each item with e_S > b where S2 is read: "decreasing" when |S2 − S1| < |S1 − W|, else "not
  decreasing". Reported with the ratio |S2 − S1| / |S1 − W|.
- **S2 changes no category.** e_S stays |S1 − W|. Under first order in the step, the baseline's own discretization error is
  about twice e_S. This is stated, not used: one pair does not show the order.

### 3.6 The package reading

- **"within budget":** every comparable OBS item and every both-observed event item reads "within budget".
- **"within budget except ⟨n⟩ items":** some items read "sensitive" or "not within budget on closure", and none reads "not
  read". The exceptions are listed by observable, endpoint and source, with the named items (§3.4) apart.
- **"incomplete (⟨arms⟩)":** some item reads "not read". The other items keep their categories.
- **"not readable (identity)":** W′ failed §3.2.

### 3.7 Predictions (registered; separate from the readings)

- **P1.** B passes on its first reading (high).
- **P2.** W′ passes §3.2, and M38's identity on W′ covers chunks 0–79 within 1e-12 m³ (high).
- **P3.** T reaches t_b, accepted, with no flag and no rung-2 chunk (moderate).
- **P4.** I reaches t_b, accepted, with no flag (moderate).
- **P5.** S1 reaches t_b, accepted, with no flag (moderate).
- **P6.** Every OBS item where T is read has e_T ≤ τ/9 (moderate).
- **P7.** Every OBS item where I is read has e_I ≤ τ/9 (moderate).
- **P8.** S2 is triggered: at least one comparable item has e_S > τ/9 (moderate).
- **P9.** The items with e_S > τ/9 include a named item (§3.4): V_F or depth at 0.167 d, or (iv) out at ≥ 0.208 d
  (low–moderate).
- **P10.** Every both-observed onset item has e_S ≤ τ/3 (moderate).
- **P11.** If S2 runs, at least half of the items with e_S > τ/9 read "decreasing" (low–moderate).
- **P12.** On every accepted arm, the dry-wall exchange Ed is exactly 0, and the far exchange F_dry is nonzero on the open
  side of every closure and reopening (high).
- **P13.** On every accepted arm, the subsurface intake ((ii) + (iii) gross in) stays below 1 L at every endpoint (high).

A miss stays a miss.

## 4. Costs, wall caps, conduct

**Predicted wall time:**
- B: about 50 min (the suites);
- W′: about 11 min;
- T, I and S1 concurrently: about 30–60 min. T at ×0.001 is the most uncertain (F6);
- S2 if triggered: about 40–60 min;
- M: about 1–3 min per arm;
- E: a few minutes.

**Wall caps** as §2.2 (soft: checked at chunk ends). An arm that reaches its cap stops there, and the endpoints after it read
"not read (cap)".

**Conduct.**
- This prereg is committed before any build or run, and the tests come before the code.
- A deviation is logged in §8 before the affected reading.
- Every number in the record is read from a named archive file.
- Run directories are fresh, and a JSON once written is not rewritten.
- Long stages run under `caffeinate -s -i` on AC power.
- Nothing is pushed.

**The record:** `validation/sanity/W4b-2v_numerical_qualification__<date>.md`.

## 5. What comes out, and the decisions it feeds (each Arik's call)

**"within budget".** The baseline's settings (×0.01, tol_p 2e-4 m, K_fo's schedule) are the numerical baseline for the next
step: one construction hypothesis chosen from matched fields (W4b-2s record §11.5 item 3). The per-item contributions go with
it as a sensitivity statement, not as a bound.

**"within budget except ⟨items⟩".** The excepted items are unqualified. They are left out of the construction package's
gated set, unless that package registers its own refinement for them. Their numerical source (the host tolerance, the
interface tolerance or the chunk length) is isolated in a registered follow-up before any construction change (review §4).
That follow-up is a new registration. This package does not tighten again.

**"incomplete".** The arm's failure gets a bounded diagnostic, registered first. No fallback setting runs here.

**"not readable (identity)".** A deviation: the cause is found before anything is read.

**Whatever this reads,** it supports no claim of better physics, no adoption beyond this window, and no robustness at active
dry walls.

**Not on any outcome:** the ladder, W5, a placement change, or a joint tuning of capture, storage, contact and outlet.

## 6. Not done here

- No change to the registered contact or its default, and no physical law changed.
- No coupler change except M39 (default off).
- No R4 work and no change of τ.
- No active-wall test and no construction hypothesis.
- No re-reading of W4b-2s, W4b-2t or W4b-2q.

## 7. Open questions this registration does not answer

- Whether the baseline's error at an active dry wall resembles its error here.
- Whether ×0.001 and tol_p 2e-5 are themselves converged. This package measures one step past the baseline on each setting.

## 8. Deviations

**1. The readers' conventions, fixed before B (2026-10-21, before any test, code or run).** Arik's "build w4b-2v as
registered". The registered text leaves these open or, read literally, inconsistent. Each is fixed here before any value
exists, so no outcome can have chosen it.

- **(a) "accepted" in §3.4's read rule.** Read literally as W4b-2s's acceptance reading, a stopped arm fails A1 and a
  flagged arm fails A2. Then §1's "the endpoints it did not reach read 'not read'" and §3.4's per-cause labels (flag,
  stop, cap) could never apply. So an arm's value at endpoint e is read when all of these hold:
  - A4, A7 and A8 pass on the arm;
  - A5 and A6 pass at every endpoint the arm reached;
  - A9 passes on every chunk the arm ran, the terminal chunk included (M39);
  - the arm reached e;
  - no chunk ending at or before e was flagged;
  - for T, no accepted host run ending at or before e used rung 2.

  The cause of "not read" is the first that applies, in the order "not accepted", "flag", "rung", then the reason the
  arm ended before e: "flag" for stop_flagged, "cap" for the wall cap, "stop" for an infeasibility. Each arm also reports
  its acceptance reading in W4b-2s's order: A1–A10 with §3.3's two changes, A1 on the arm's own schedule and chunk count,
  and A2 passing only with 0 flags. P3–P5 are scored on that reading ("accepted"). A1's native-failure clause is part of
  that reading. It is not a read condition: a recovered KINSOL failure or a rung-0/1/3 retry keeps the accepted run's
  tolerance, and rung 2, which does not, is the T condition above. The native failures are reported per arm, with their
  chunks.
- **(b) The baseline's values are read from W′'s archive** (W bit for bit when §3.2 passes, plus c0081), with W's meter
  (§2.3). So the baseline and the arms go through one reader path at the last boundary, where a terminal checkpoint
  replaces coupled.npz's end state and the last record's capture_diag_m3. Reported: W′'s values against W4b2s_E.json's
  W values on every OBS item.
- **(c) An item's category when several labels apply.** It is the first of: "not comparable", "sensitive (⟨sources⟩)",
  "not within budget on closure", "not read (⟨arms⟩)", "within budget". Every label that applies is reported with it: the
  sources above b, a closure above τ/3, and the arms not read.
- **(d) Events have no endpoint.** An arm's event values are read when the arm is read at t_b: the bracket needs the whole
  window (W4b-2q record §10, deviation 2). Each arm plays censored_reading's "rep" role and the baseline the "res" role.
  An event item's category follows (c):
  - "sensitive (⟨source⟩)" when a read arm's |Δt| > τ/3;
  - "sensitive (⟨source⟩: state)" when a read arm's state differs from the baseline's;
  - "jointly censored" or "no event on either" when every read arm shares the baseline's censored or dry state;
  - "within budget" when every arm is read, both observed, within τ/3.
- **(e) S2's trigger and reading use comparable OBS items** (§3.5: "comparable item"). Event items with e_S > τ/3 are
  reported beside the trigger and trigger nothing.
- **(f) Predictions:**
  - P6 and P7 range over every OBS item with a τ where the arm is read;
  - P10 ranges over the onset items (per row, first and median) where S1 and the baseline are both observed;
  - P12 needs at least one closure and one reopening on each arm (not vacuous);
  - "accepted" in P12 and P13 is (a)'s condition, on every arm run (W′ included);
  - P13 is read at every endpoint each arm reached, with its meter;
  - P11 reads "not applicable" (neither hit nor miss) when S2 does not run.
- **(g) Wall caps are run conduct, not numerical settings.** U5 compares each arm's run_coupled keywords with the
  baseline's, apart from log, log_header, final_checkpoint, wall_cap_s and the arm's one change.
- **(h) M39 in run_coupled.** final_checkpoint=True needs checkpoints=True and no top_cells, else a ValueError. The extra
  hook call then writes only c<n+1>.npz.
- **(i) The rung reader (U11).** It reads the rung of every accepted host run from coupled.npz's `attempts` (one per
  booked chunk: the host deletes a discarded iterate's attempt on restore) and the run name from the ledger rows. It
  checks each run's `.pfidb` Solver.Nonlinear.ResidualTol, and its ledger row's tol_used, against the tolerance
  `ladder_settings` gives that rung at the arm's host_tol_factor (with HostConfig.tol 1e-6: 1e-8 at rungs 0, 1 and 3 and
  1e-7 at rung 2 for the baseline; 1e-9 and 1e-8 for T).
- **(j) The arms' chunk counts are their own.** M and E read each arm's chunks from its own series. W4b-2s's
  rep_obs_at caps the count at 80, so it is not used on S1 or S2.
- **(k) A native infeasibility leaves no series.** A host stall raises inside Coupler.run before run_coupled writes
  coupled.npz. The arm's checkpoints, iterate stream and native files survive, but no reader works without the series.
  So an infeasible arm reads "not read (⟨arm⟩: stop)" at every endpoint, including those it reached; §1's per-endpoint
  reading applies to flag and cap stops only. No partial reader is built here (§6: no coupler change except M39). If an
  arm stalls, the record names the chunk, and the bounded diagnostic of §5 "incomplete" is a new registration.

**2. Stages run on battery power (logged 2026-10-29, while S2 runs, before S2's M, E or any reading).** §4's conduct puts
long stages on AC power. Three long stages ran on battery, each under `caffeinate -s -i`:
- **B (2026-10-21, 43 min) and W′ (2026-10-21, 11 min).** My error: I launched both on battery (`pmset -g batt` read
  "Battery Power" before, during and after each), and I logged no deviation then. Only T, I and S1 had the AC gate: their
  launcher waited for "AC Power" before it started them (2026-10-22). Whether AC stayed connected through their 12–17 min
  is not on record (the pmset log on this Mac starts at 2026-10-22 13:37).
- **S2 (2026-10-29).** The trigger fired, and the Mac was on battery (99 %). I started a waiter that held S2 until AC power,
  and I told Arik so. Arik's next message was "proceed". I read it as an instruction to run S2 without the wait. S2 started
  at 13:24:51 (`stage_S2.log`), and S2's M follows in the same launcher.
- **The M stages** (about 1 min each) are not long stages. T's, I's and S1's ran on battery on 2026-10-29.

**The effect on the readings: none expected, and none is claimed from it.** The power source enters no deck, input or
setting. On battery, `-s` has no effect, but `-i` still holds off idle sleep. A sleep pauses the processes, and
perf_counter excludes the sleep (memory: environment facts, 2026-10-03), so a pause changes elapsed time only, not the soft
wall cap or a value. The evidence on the battery-run stages is their own gates: B passed (P1), and W′ is bit-identical to W
on every record, series, checkpoint and native file (§3.2, P2). No gate, reading or prediction changes.
