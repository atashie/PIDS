# W4b-2k — the host solver tolerance at the fine host cap (2026-11-03)

**Prereg:** `docs/plans/2026-11-02-W4b-2k-host-tolerance-prereg.md` (`93c2257`), amended before the build on Codex's prereg
review (`04de778`, §9; the review `validation/sanity/W4b-2k_prereg_critical_review__2026-11-02.md`, untracked). §8 deviation
8-1 (`cebc5ca`, logged at the build before any code or run): KINSOL's failure codes in this build are positive.

**Build:** tests `8d6983c` (U1–U11, all failing before the code), driver `ad47951` (`parflow/cases/w4b2k.py`), notes
`7e8adb1`. No shared code changed.

**Archive:** `~/parflow-runs/w4b2k/`: `W4b2k_B.json`, `W4b2k_L.json` (+ `L32_meter.npz`, `L16_meter.npz`, `L32/`, `L16/`),
`W4b2k_EL.json`, `W4b2k_{H16p,H32p,J2p}.json` and their run directories, `W4b2k_M_{H16p,H32p,J2p}.json`
(+ `M_<run>_meter.npz`), `W4b2k_E.json`, `W4b2k_gates.json`. Read only: `~/parflow-runs/w4b2h/` (H16, H32, their meters,
`W4b2h_E1.json`, `W4b2h_review.json`, `W4b2h_diag.json`), `~/parflow-runs/w4b2j/` (W‴, J2), and through W4b-2j's readers
`w4b2i/`, `w4b2v/`, `w4b2q/`, `w4b2s/`. Every number below is read from these files.

Units: τ is W4b-2q's comparison tolerance; b = τ/9 per OBS item, τ/3 per event; times in d; volumes in L. H16′, H32′ and J2′
are the runs `H16p`, `H32p` and `J2p`. The one change against each twin is `host_tol_factor` 0.01 → 0.001 (`ResidualTol`
1e-8 → 1e-9).

**Review.** Codex's review of the landed package (2026-11-03, `W4b-2k_critical_review__2026-11-03.md`, at `ef0f65c`, untracked)
recommends **accept with corrections** and reproduces every registered reading and all 15 scores. It is integrated in §9:
corrections marked in place ("Review 2026-11-03", the original wording kept), the validity and deadline paths fixed (tests
U12–U19 first), an archive-only supplement (`W4b2k_review.json`) and the window diagnostic (`W4b2k_window.json`). No reading,
category or prediction changed.

## 0. The reading

| part | reading |
|---|---|
| L32 (H32's 80 chunks at ×0.001, from the archived starts) | **local recovery**: the aggregate local balance −0.00990 L against R0 −2.73744 L (0.36 %) |
| L16 (the same for H16) | **local recovery**, narrowly: −0.007197 L against R0 −0.072443 L (0.0994; the line is 0.1) |
| localisation (claim 2; reported) | L32 **localised**; L16 **not shown** (the cohort carries 84.7 % of the change, under 90 %) |
| H16′ (1/128, /16, 40) against W‴ | accepted; **within budget except 22 items** (H16's 22); every event record within |
| H32′ (1/128, /32, 40) against W‴ | accepted; **within budget except 35 items**; every event record within |
| J2′ (1/256, /16, 80) against W‴ | accepted; **within budget except 22 items** (J2's 22); every event record within |
| host′ = H32′ − H16′ | **exceeds**: 37 items above b/3, all at 0.29165 d (largest 0.559 b) |
| rn′ = J2′ − H16′ | **pass** (at most 0.240 b) |
| tol16 = H16′ − H16 | **pass** (at most 0.011 b) |
| tolJ2 = J2′ − J2 | **pass** (at most 0.011 b) |
| the balance reading (claim 1) | **supported** |
| the candidate C′ | **H32′, provisional**; its tolerance status **untested** (its twin H32 is not accepted) |

Predictions: P1–P8, P10, P12a, P12b, P12c and P13 hit; **P9 and P11 miss** (§6). None is not scoreable.

**What this establishes.**
- **The tighter tolerance restores H32's host balance, locally and in the coupled run.** With the chunk starts and sources
  fixed, the 80 replays at ×0.001 leave −0.00990 L, against −2.73744 L at ×0.01. The coupled H32′ ends at −0.00955 L at t_b
  (A6's domain residual −0.0095512 L), is accepted, and passes A6 at every endpoint. Every chunk of every run is at rung 0,
  with no solver failure. This is claim 1 of §9-3: the tolerance intervention supports balance recovery.
- **On L32, the recovery sits on the steps identified before** (claim 2). The 2,006 steps that stopped after one Newton
  iteration at ×0.01 carried Σ |r| 2.781 L. At ×0.001 the same steps (every step table matched) carry 0.0079 L, 351 times
  less, and carry 99.8 % of the change. Their signed sum falls from −2.7286 to −0.0074 L. The steps shrink one by one; the
  reduction is not cancellation.
  - *Review 2026-11-03:* "the steps shrink one by one" is false as written. The cohort's **aggregate** absolute step balance shrinks 351-fold, so
    the signed reduction is not explained by cancellation between step balances. Step by step, 1,940 of the 2,006 decrease, 20
    increase and 46 are unchanged; 75 do not shrink tenfold (`W4b2k_review.json`). The pairing compares the same time interval
    in two forced chunk experiments, not the same evolving state, and 99.8 % is a share of the signed net change.
- **The tolerance change moves the accepted ×0.01 runs at /16 by at most 0.011 b.** H16′ − H16 and J2′ − J2 are each at most
  0.0110 b, on all 1,640 items, largest at depth row 18 at 0.167 d. So the ×0.01 readings at host /16 (W4b-2h's H16, W4b-2j's
  J2) carry a tolerance effect of about 0.011 b at most, on this schedule.
  - *Review 2026-11-03:* read this as an observed finite sensitivity from ×0.01 to ×0.001 (about 0.01102 b) on these configurations, keys and
    schedule. It does not bound the remaining error at ×0.001.
- **The radial and network refinement at /16 is unchanged by the tolerance.** J2′ − H16′ is at most 0.240 b (at ×0.01 it was
  0.240 b), with no item above b/3.
  - *Review 2026-11-03:* "unchanged" is replaced by "changes very little": over all 1,640 keys, |(J2′ − J2) − (H16′ − H16)| / b is at most
    about 2.4e-5 (Codex's review diagnostic). This is the combined radial and network perturbation; it does not show either
    refinement small alone.
- **The host step is not settled at /16 at ×0.001, by the registered screen.** H32′ − H16′ exceeds b/3 on 37 items. All 37
  are at one endpoint, 0.29165 d: V_F on the total and rows 0–15, and depth on the mean and rows 0–18. The largest is depth
  row 8, 0.559 b. At the other seven endpoints the largest is 0.329 b (depth row 18, 0.333 d).
  - *Review 2026-11-03:* the exceedance is genuine. The endpoint is an exact chunk boundary in both runs (matching error ≤ 1.7e-16 d), and the
    later dump retry cannot cause it: chunk 76 starts at 0.29165 d. The 37 items are correlated observables (17 V_F, 20
    depth), not 37 independent findings. The difference grows through chunk 75, and it traces, descriptively, to the sump pond
    left at the end of chunk 73, the first chunk after the rain ends (§9.5).
- **So the candidate rule names H32′** (host′ exceeds, rn′ passes), provisionally.

**What it does not establish.**
- **Not the mechanism.** A pass of claim 1 and claim 2 does not show that a second Newton iteration is the remedy. It does
  not separate that account from the effective absolute tolerance per unit time. The iteration counts are diagnostics.
- **Not the accuracy of ×0.001.** tol16 and tolJ2 are a sensitivity screen from ×0.01 to ×0.001. They do not show that
  ×0.001 is accurate enough. At H32′, the candidate, the tolerance effect is untested: H32 at ×0.01 is not accepted.
- **Not host settlement at /32.** host′ exceeding at /16 does not show that /32 is settled. The radial and network
  smallness was tested at host /16, not /32. No joint confirmation (K′) ran.
- **Not convergence, and not another schedule.** These are finite differences against chosen screens (b/3 is not an error
  bound), on one schedule, at one window.
- **L16's local recovery is narrow** (0.0994 of R0 against the 0.1 line), and its localisation is not shown. L16 gates
  nothing.

## 1. Conduct

- **Power.** Every launch was on AC: B, L, the three runs and the three meters (`pmset -g batt` before and after each,
  stored in each JSON). No battery deviation was needed.
- **A native check before L** (scratchpad, outside the archive; not a registered stage). Requested in my build report and
  run on Arik's "proceed": W4b-2k's launcher on H32's chunk 0 at `tol_mult` 1. The replay completed (0.73 s), and its KINSOL
  log and step table equal the booked chunk's. With a 0.05 s limit, the child was killed (rc −9), and no `parflow`, `mpiexec`
  or MPI proxy process remained (exact process names). So the new process-group launcher runs Homebrew's `mpiexec`
  correctly, and its kill reaches the whole tree.
  - *Review 2026-11-03:* the replay's files are preserved, but its return code (−9), its 0.73 s and the process check are not: they rest on this
    session's output. A future launcher check keeps a small result record (power, command, duration, return code, process
    check).
- **Calendar times (2026-11-03) and process durations (`perf_counter`):**

  | stage | start | duration | concurrency |
  |---|---|---|---|
  | B | 09:36:44 | 139 s | alone |
  | L (L32 then L16) | 09:39:08 | 124 s (L32 70 s, L16 53 s) | alone; deadline 30 min, not reached |
  | EL | 09:41:22 | 0.1 s | archive only |
  | H16′, H32′, J2′ | 09:41:48 | 1,163 s, 1,236 s, 1,775 s | the three together |
  | M H16′, M H32′ | 10:01:25, 10:02:37 | 50 s, 69 s | M H16′ beside H32′ and J2′; M H32′ beside J2′ |
  | M J2′ | 10:28:50 | 45 s | alone (launched 17 min after J2′ ended: my wait for the notification; no value changes) |
  | E, summary | 10:29:41, 10:30:09 | 1.3 s, 0 s | archive only |

  At ×0.01 the twins took 1,108 s (H16, with H32), 1,150 s (H32, with H16) and 1,706 s (J2, alone). These durations are not
  like for like: the concurrency differs.
- Each run directory is fresh. Each JSON was written once. Nothing was pushed.

## 2. L: the local replays (`W4b2k_L.json`, `W4b2k_EL.json`)

Each set: the twin's 80 booked chunks replayed from their archived decks and start states, `tol_mult` 0.1, `step_div` 1, the
identity gates off, metered, the norm gate on every step.

| | L32 | L16 |
|---|---|---|
| V (§9-1) | holds: 80/80 replayed and metered, D 80/80, norm gate pass | holds |
| R0 (×0.01, full precision) | −2.737437980 L | −0.072443325 L |
| the ×0.01 meter's own sum (reported) | −2.737437980 L | −0.072443325 L |
| R_L (the aggregate local balance, −Σ c) | **−0.009903 L** | **−0.007197 L** |
| R_L / R0 | 0.0036 | 0.0994 |
| state | **local recovery** | **local recovery** |
| step tables equal to the archived | 80/80 | 80/80 |
| Newton iterations (×0.01 → ×0.001) | 3,594 → 5,773 | 2,858 → 3,129 |
| steps stopping after one iteration | 2,006 → 75 (2.75 %) | 111 → 36 (2.65 %) |
| solver failure blocks | 0 | 0 |
| rebuilt stopping norms | L2 within 7.4e-9; max \|F\| ≤ 0.9978 tol | L2 within 2.9e-9; max \|F\| ≤ 0.9905 tol |

**The localisation (claim 2; reported, gating nothing).** The cohort O is the twin's ×0.01 one-iteration steps. Every chunk
matched, so every step pairs with its archived step. r = −c (L):

| | O old | O new | the other steps old | the other steps new |
|---|---|---|---|---|
| L32: n | 2,006 | 2,006 | 717 | 717 |
| L32: Σ r | −2.7286 | −0.0074 | −0.0088 | −0.0025 |
| L32: Σ \|r\| | 2.7810 | 0.0079 | 0.0098 | 0.0026 |
| L16: Σ r | −0.0569 | −0.0017 | −0.0155 | −0.0055 |
| L16: Σ \|r\| | 0.0580 | 0.0018 | 0.0159 | 0.0056 |

L32 reads "localised": the coverage is 1.0, O's Σ |r| falls 351-fold, and O carries 99.8 % of the change. L16 reads "not
shown": O's Σ |r| falls 32-fold, but O carries 84.7 % of the change, under the 0.9 screen.

## 3. The coupled runs (`W4b2k_<run>.json`, `W4b2k_M_<run>.json`, `W4b2k_E.json`)

| | H16′ | H32′ | J2′ |
|---|---|---|---|
| acceptance | accepted | accepted | accepted |
| reached t_b; flags; rung | yes; none; 0 on all 80 | yes; none; 0 on all 80 | yes; none; 0 on all 80 |
| D (decks; the first deck differs from the twin's in) | pass (271; `ResidualTol` only) | pass (275; `ResidualTol` only) | pass (271; `ResidualTol` only) |
| V (§9-1) | holds | holds | holds |
| M40 (3,040); strict M43 (80) | pass; pass | pass; pass | pass; pass |
| accepted host steps (twin) | 1,360 (1,360) | 2,723 (2,723), one dump retry at chunk 76 | 1,360 (1,360) |
| accepted Newton iterations (twin) | 3,130 (2,858; +9.5 %) | 5,784 (3,594; +61 %) | 3,131 (2,862; +9.4 %) |
| one-iteration steps | 36 (2.65 %) | 73 (2.68 %) | 36 (2.65 %) |
| full residual at t_b (twin) | −0.00720 L (−0.0724) | **−0.00955 L (−2.7374)** | −0.00730 L (−0.0724) |
| meter: M-I1, M-I2, logs equal, norm gate | pass, pass, 80/80, pass | pass, pass, 80/80, pass | pass, pass, 80/80, pass |
| OBS against W‴ | within budget except 22 | within budget except 35 | within budget except 22 |
| events against W‴ | 80/80 read, all within, the 15 named within | the same | the same |

*Review 2026-11-03:* "all within" is shorthand for the registered censoring-and-budget rule: per run, 57 both-observed pairs within their
bracket-based budgets, 23 records without two observed event times, no censoring change, the 15 named depletions within. It
is not 80 measured timing differences.

- H16′'s and J2′'s 22 exceptions are exactly H16's and J2's 22 (by key). H32′'s 35 are those 22 and V_F rows 6–18 at
  0.167 d.
- H32′'s remaining residual (reported): its own 73 one-iteration steps carry −0.0068 of −0.0096 L (72 %); Σ |r| 0.0102 L.
  - *Review 2026-11-03:* E's attribution reported the cells' absolute closures of the two cohorts as zero (empty arrays passed, my error). They
    are 0.00907 L on the 73 one-iteration steps and 0.00381 L on the other 2,650 (`W4b2k_review.json`). Σ |r| and Σ `c_abs`
    are different quantities.
- The local replays anticipated the coupled Newton totals closely: L32 5,773 against H32′ 5,784; L16 3,129 against H16′
  3,130.

## 4. The comparisons (E; three states at b/3 on the 1,640 frozen keys)

| comparison | state | largest \|d\| / b (item) | above b/3 | above b/6 | the 8 settlement rows (signed d / b) |
|---|---|---|---|---|---|
| host′ = H32′ − H16′ | **exceeds** | 0.559 (depth row 8, 0.292 d) | 37 | 123 | −0.169 … −0.180 |
| rn′ = J2′ − H16′ | pass | 0.240 (depth row 0, 0.292 d) | 0 | 28 | +0.005 … +0.011 |
| tol16 = H16′ − H16 | pass | 0.011 (depth row 18, 0.167 d) | 0 | 0 | −0.010 … −0.011 |
| tolJ2 = J2′ − J2 | pass | 0.011 (depth row 18, 0.167 d) | 0 | 0 | −0.010 … −0.011 |

**host′ by endpoint, beside H32 − H16 at ×0.01** (descriptive only; H32 read as if accepted, from `W4b2h_diag.json`, an
override of the registered rule; H32's values carry its unaccepted balance):

| endpoint (d) | H32 − H16 at ×0.01: max (> b/3) | H32′ − H16′ at ×0.001: max (> b/3) |
|---|---|---|
| 0.083 | 0.033 (0) | 0.009 (0) |
| 0.125 | 0.053 (0) | 0.009 (0) |
| 0.167 | 1.442 (76) | 0.180 (0) |
| 0.208 | 1.371 (13) | 0.139 (0) |
| 0.250 | 0.683 (2) | 0.064 (0) |
| 0.292 | 0.654 (41) | **0.559 (37)** |
| 0.333 | 0.639 (22) | 0.329 (0) |
| 0.375 | 0.627 (2) | 0.254 (0) |

At ×0.001 the host-cap difference falls by a factor of about 8–11 at 0.167–0.25 d, and by a factor of 1.2 at 0.29 d. This table is
descriptive: it does not attribute the ×0.01 differences to the balance error, because those values are unqualified.

*Review 2026-11-03:* "falls by a factor of about 8–11" holds for the **maximum** normalised difference at the three listed endpoints
(8.016, 9.880, 10.629). It is not a uniform reduction for every item or time, and it does not identify the balance residual
as an additive correction to the OBS values.

**H32′ − H32** (registered as reported and descriptive, §3.4): E's report is empty, because the read rule does not read the
unaccepted H32 (my driver gap, §7). Derived here from the archive (descriptive): up to 1.63 b (depth row 18, 0.167 d), with
105 items above b/3.

**The event comparisons at b/3** (descriptive, the resolution check on): host′, rn′ and tol16 each read 42 within, 15
"unresolved (localization)" and 23 not both observed; tolJ2 reads 57 within and 23 not both observed. The b/3 event
comparisons stay descriptive (W4b-2h §9-3).

## 5. The balance reading and the candidate

- **The balance reading (§9-1): supported.** V(L32) holds and L32 reads "local recovery". V(H32′) holds, H32′ is complete,
  and |R_H| / |R0| = 0.0035 ≤ 0.1. The registered thresholds compare full-precision values.
- **The candidate (§3.6 as amended §9-1): H32′, provisional.** V holds on all three runs. The table on (host′ exceeds, rn′
  passes) gives H32′. Its tolerance status is "untested". What is untested at H32′ (W4b-2h §9-2): the radial and network
  smallness was tested at host /16, not /32; host settlement at /32 was not tested.

## 6. The predictions (`W4b2k_gates.json`; prereg §3.9, scored by clauses as amended §9-6)

| | prediction | result |
|---|---|---|
| P1 | B passes on its first reading | **hit** |
| P2 | L32 "local recovery", \|R_L\| ≤ 0.10 L | **hit** (0.0099 L) |
| P3 | L16 "local recovery" | **hit** (narrow: 0.0994 of R0) |
| P4 | step tables equal; ≤ 10 % one-iteration steps | **hit** (160/160; 2.75 %, 2.65 %) |
| P5 | the three runs accepted, no flag, no rung 2, M40, M43, D | **hit** |
| P6 | accepted steps 1,360 / 2,723 / 1,360; H32′'s dump retry at chunk 76 | **hit** |
| P7 | Newton: H16′, J2′ 3,100–4,300; H32′ 5,000–8,000 | **hit** (3,130 and 3,131: 30 above the lower bound; 5,784) |
| P8 | tol16 and tolJ2 pass, each ≤ 0.2 b | **hit** (0.011 b each) |
| P9 | host′ passes; the 8 rows in [−0.25, −0.10] b | **miss**: host′ exceeds (the band clause held: −0.169 … −0.180 b) |
| P10 | rn′ passes, ≤ 0.3 b | **hit** (0.240 b) |
| P11 | C′ = H16′, and tol16 passes | **miss**: C′ = H32′ (tol16 passed) |
| P12a | the balance reading "supported" | **hit** |
| P12b | \|H32′'s residual at t_b\| ≤ 0.10 L | **hit** (0.0096 L) |
| P12c | ≤ 10 % of H32′'s steps stop after one iteration | **hit** (2.68 %) |
| P13 | every event record of the three runs within | **hit** |

P9's reasoning ("a first-order host step halves H16 − J") did not hold at 0.29 d: there the /16 → /32 change is 0.56 b.

## 7. Errors of mine in this package

- **§9-2's failure code** (registration): I wrote "a negative return value". This build's KINSOL prints positive failure
  codes. Corrected by §8-1 before any code or run.
- **U5's last case** (test construction): it labelled the twin's items "H16p" and compared them as "H16". Corrected after
  the first run; the code was right.
- **H32′ − H32** (driver): §3.4 registered it as reported and descriptive. My E used W4b-2h's `signed`, whose read rule
  skips the unaccepted H32, so the report is empty. §4 derives it from the archive, descriptive only.
- **The meter of J2′** launched 17 minutes after J2′ ended (my wait). No value depends on it.
- *Review 2026-11-03:* the review names more:
  - the wording "the steps shrink one by one" (§0, §2, the registration's §9-3 and `localise`), false step by step;
  - EL omitted the registered cumulative local balances at the 8 endpoints (registration §9-3), and E's attribution passed
    empty cell-closure arrays for H32′'s two cohorts (zeros reported);
  - the new validity gates accepted malformed evidence on untested paths (a block without final statistics, a nonfinite
    initial or failure-block norm, duplicate chunk records, a meter summary without chunk records, partial meter arrays,
    missing old cohort evidence), and the deadline was read before staging, not after metering, and not over the whole
    of L when EL decided the launch.
  None changes a landed reading (§9.3). All are fixed, tests first (§9.3).

## 8. What it feeds (each Arik's call; prereg §5 as amended §9-4) **[replaced 2026-11-03 by §9.6]**

The registered row is "host′ exceeds; rn′ passes → C′ = H32′; its tolerance effect is untested → a further tolerance
level (×0.0001) on H32′, and K′". The options:
- **K′, the joint confirmation at H32′:** (1/256, rnd(ΔK/64), 80) at ×0.001 against H32′. It tests the joint refinement at
  the candidate, including host /32 → /64.
- **A tolerance check at H32′:** H32's settings at ×0.0001, against H32′ (the first accepted tolerance pair at /32).
- **The 0.29 d endpoint:** the host-cap difference concentrates there (37 of 37 exceedances). A diagnostic of what happens in
  the window before 0.29 d at /16 against /32 would say whether the host step there is a transient to resolve or a cap to
  carry.
- The coupling package keeps its standing requirements (W4b-2h record §9.7): one host tolerance across the compared arms
  (×0.001 now has a sensitivity screen at /16), an inner check on the finest intended schedule, and the restart diagnostic.

## 9. Sources

- `parflow/cases/w4b2k.py` at `ad47951`: `stage_L`, `replay_set` (the deadline and the process-group kill), `chunk_norms`
  and `norm_gate` (§9-2 as corrected §8-1), `replay_valid`, `l_state`, `localise`, `coupled_valid`, `balance_reading`,
  `candidate_p`, `screen`, `score_predictions`.
- W4b-2h's readers (`_run_part`, `compare`, `events_between`, `events_desc`) and W4b-2j's run construction (`_arm_run`),
  unchanged; W4b-2q's `stage_replay`, `chunk_meter`, `h_i1`, `h_i2`, unchanged.
- The descriptive tables of §4 (H32 read as if accepted): `W4b2h_diag.json` (`H32_unaccepted.minus_H16`) with
  `W4b2k_E.json`'s host′ and tol16 rows, by H32′ − H32 = host′ + tol16 − (H32 − H16), per key.
- Tests: `network/tests/test_w4b2k.py` (11), `test_w4b2h.py` (16), `test_w4b2j.py` (18), all passed in B
  (`W4b2k_B.json`).

## 9. Codex review integration (2026-11-03)

**The review** (`W4b-2k_critical_review__2026-11-03.md`, at `ef0f65c`, untracked) recommends **accept with corrections**. It
rebuilt the stopping norms on all 400 new replay and meter chunks (9,526 steps), recomputed every reading, screen and score, and
found the balance recovery and the host-screen exceedance both genuine. Arik's call: "integrate and proceed" (2026-11-03).

**What this integration adds:**
- the corrections marked in place ("Review 2026-11-03"), the original wording kept (§9.2);
- the validity and deadline paths fixed, tests U12–U19 first (`5474270`), then the code (`6c41a6f`) (§9.3);
- an archive-only supplement, `w4b2k.py --stage review` → `W4b2k_review.json` (§9.3, §9.4);
- the window diagnostic, `--stage window` → `W4b2k_window.json` (§9.5);
- the next steps, replacing §8 (§9.6), and my errors (§9.7).

No registered reading, category or prediction changes. The landed stage JSONs are not rewritten.

### 9.1 What the review confirms

- L32 and L16 read "local recovery" (L16 by 0.047 mL inside its line); L32 "localised", L16 "not shown".
- H16′, H32′ and J2′ are accepted with valid balance evidence; 817 native evaluation logs contain no solver failure.
- host′ exceeds; rn′, tol16 and tolJ2 pass; the balance reading is "supported"; C′ = H32′, provisional, tolerance untested.
- The 15 clause-level scores reproduce: 13 hits, P9 and P11 misses.
- Claim 1 rests on several distinct checks, not on the stopping test: a cellwise stopping tolerance alone would allow about
  31 L over 11,520 cells and 2,723 steps (a worst-case illustration). R_L and R_H are different objects: R_L sums 80 restarted
  local trajectories; R_H is one coupled trajectory with its feedback. Their agreement supports both recoveries; their
  difference is not a measurement of feedback error.
- `DumpInterval` −1 is not passive in general (a positive interval can alter a native step; `solver_richards.c:3133`). Here the
  unchanged-tolerance meters reproduce the booked pressures and histories, so there is no evidence that printing changed the
  solution.

### 9.2 Claims narrowed in place (marked "Review 2026-11-03")

- §0 and §2: "the steps shrink one by one" → the cohort's aggregate absolute step balance shrinks 351-fold, not explained by
  cancellation; step by step 1,940 decrease, 20 increase, 46 are unchanged, 75 do not shrink tenfold.
- §0: the tolerance sensitivity is an observed finite sensitivity (about 0.01102 b), not a bound on the remaining error.
- §0: the radial and network refinement "changes very little" under the tolerance change (at most about 2.4e-5 b in the
  difference of the two tolerance responses), not "unchanged".
- §0: the host-screen exceedance is genuine, its 37 items correlated; it grows through chunk 75 (§9.5).
- §1: the native check's return code, duration and process check are not preserved in files.
- §3: E's zero cell closures for H32′'s cohorts corrected; "all within" for the events explained as the registered rule.
- §4: "about 8–11" is a statement about the maxima at three endpoints.
- §7: the further errors the review names.

### 9.3 The validity and deadline paths (review §9, §10)

The review reproduced, in memory, malformed or missing evidence that the gates passed, and a deadline that a launch could
outrun. None occurs in the landed archive. **Fixes,** tests first (`5474270`, each failing before the code; the fixtures of U3,
U4 and U10 tightened with them):
- **U12** every KINSOL block needs its final statistics (ParFlow prints them after every solve,
  `kinsol_nonlin_solver.c`: `PrintFinalStats` before the return test), and every printed norm of every block is finite and
  ≥ 0;
- **U13** V on a replay set: the chunk records are chunks 0..79, each once, and the expected booked chunks; each summary is
  consistent (steps = step-table rows = checked steps); the whole L stage's deadline makes V fail (`stage_deadline_of`);
- **U14** V on a coupled run is read on the meter's chunk records (0..79, each once; none stalled; logs, norm gate, M-I1, M-I2
  per chunk), not only on its summaries;
- **U15** R_L needs every metered chunk's `c_sum` and `c_abs`, finite, one per step (`meter_complete`);
- **U16** missing old cohort evidence makes the localisation "unavailable"; the cohort steps are counted (decrease, increase,
  unchanged, not tenfold);
- **U17** the clock is read just before each launch (after staging) and after each chunk's meter and norm work; `stage_L` reads
  it again at the end, and a stage past its deadline is "incomplete (deadline)" with `deadline_expired`;
- **U18** the attribution carries each cohort's cell closures (`attribution_of`);
- **U19** the endpoint balances (`endpoint_balances`) and the window rows (`window_rows`).

`test_w4b2k.py` 19, `test_w4b2h.py` 16, `test_w4b2j.py` 18 passed. No shared code changed.

**On the landed archive** (`W4b2k_review.json`, 0 s, no launch), the corrected readers give:
- V holds on L32, L16, H16′, H32′ and J2′; the L stage was not past its deadline; EL's launch decision is unchanged;
- every history under U12's rules is complete: L32 2,723 blocks, L16 1,360, the coupled booked and meter logs 2,720 / 5,446 /
  2,720; no block without statistics, no failure block, no nonfinite or negative norm;
- `landed_readings_unchanged`: True.

### 9.4 The outputs the landing omitted (`W4b2k_review.json`)

**The cumulative local balances at the endpoints** (registration §9-3; L, ×0.01 → ×0.001; aggregates of restarted local
balances, not one continuous run):

| endpoint (d) | L32: ×0.01 → ×0.001 | L16: ×0.01 → ×0.001 |
|---|---|---|
| 0.083 | −0.746557 → −0.004936 | −0.013635 → −0.003944 |
| 0.125 | −1.522570 → −0.006501 | −0.013948 → −0.004157 |
| 0.167 | −2.040319 → −0.008040 | −0.014305 → −0.004431 |
| 0.208 | −2.449011 → −0.008382 | −0.014599 → −0.004718 |
| 0.250 | −2.732704 → −0.009594 | −0.068784 → −0.006083 |
| 0.292 | −2.727174 → −0.009653 | −0.068842 → −0.006364 |
| 0.333 | −2.730165 → −0.009856 | −0.069231 → −0.006752 |
| 0.375 | −2.737438 → −0.009903 | −0.072443 → −0.007197 |

**The cohort steps** (L32 / L16): 2,006 / 111 steps; 1,940 / 83 decrease in magnitude, 20 / 0 increase, 46 / 28 unchanged;
75 / 36 do not shrink tenfold.

**H32′'s attribution with its cell closures:** all 2,723 steps Σ r −0.009551 L, Σ |r| 0.010195 L, Σ `c_abs` 0.012877 L; its 73
one-iteration steps −0.006832, 0.007320, 0.009070 L; the other 2,650 −0.002719, 0.002876, 0.003806 L.

### 9.5 The window before 0.292 d (`W4b2k_window.json`; post hoc, archive only, gating nothing)

The ledger rows of chunks 72–76, by the ledger's own names, for the ×0.001 runs and the ×0.01 twins (H32 descriptive):

| | H16′ | H32′ | J2′ | H16 | H32 | J2 |
|---|---|---|---|---|---|---|
| sump pond at the start of chunk 73 (0.249984 d, rain ends) | 9.892 L | 9.892 | 9.892 | 9.892 | 9.897 | 9.892 |
| sump pond at the end of chunk 73 (0.254050 d) | **0.3289** | **0.4369** | 0.3289 | 0.3289 | 0.4377 | 0.3289 |
| chunk 74: dry-out cells; the deviation field (booked − requested) | 19; −0.3289 | 19; −0.4369 | 19; −0.3289 | 19; −0.3289 | 19; −0.4377 | 19; −0.3289 |
| trench volume at the end of chunk 74 (0.274883 d) | 39.0509 L | 39.0504 | 38.9973 | 39.0508 | 39.0570 | 38.9972 |
| chunk 75: requested source (the exchange) | 8.7740 L | 8.7885 | 8.7604 | 8.7740 | 8.7868 | 8.7604 |
| trench volume at the end of chunk 75 (0.291650 d) | 30.6058 L | **30.6988** | 30.5658 | 30.6057 | 30.7079 | 30.5657 |

**The dense trench volume** (M43, the same 40-substep times in both runs), (H32′ − H16′) / b with b the V_F b at 0.29165 d:
−0.005 (row 8) and −0.004 (total) from 0.249984 through 0.274883 d, then a steady rise through chunk 75 to +0.444 and +0.419
at 0.29165 d.

**What this shows (descriptive).**
- Chunk 73 is the first chunk after the rain ends. In it the sumps drain from 9.89 L of pond to 0.329 L at host /16 and to
  0.437 L at /32. This remainder moves with the host cap only: the tolerance changes it by less than 0.001 L (0.328901 → 0.328883
  at /16; 0.437744 → 0.436900 at /32), and the radial and network refinement by about 1e-5 L (H16′ against J2′).
- In chunk 74 the 19 sump cells dry out, and the deviation field removes exactly that remainder. The trench volumes still agree
  to 0.5 mL at the end of chunk 74.
- In chunk 75 the difference enters the trench at a steady rate (Codex's reading: the captured remainder delivered one chunk
  later, `coupler.py:1584`, `:1683`): 0.108 L more delivered at /32, 0.014 L more exchanged, so 0.093 L more trench water at
  0.29165 d.
- So the host screen's exceedance traces to one transient: the sump pond's drain-down in the 5.9-minute chunk after rain-off,
  resolved by the host step. Whether /32 has resolved it is not shown: /16 → /32 moves the remainder by 33 %. Why the finer
  step leaves more pond is not identified.

### 9.6 Next (the review's §12; replaces §8; each Arik's call)

**On Arik's "integrate and proceed" (2026-11-03):** the order the review recommends.
1. **The archive window diagnostic:** done (§9.5).
2. **The tolerance pair at the candidate:** H32's settings (1/128, /32, 40) at ×0.0001 against H32′ (×0.001), the candidate's
   untested tolerance sensitivity. Registered next, before any build or run.
3. **Then K′,** (1/256, /64, 80), against H32′ at a common tolerance chosen by step 2. If step 2 exceeds, a ×0.0001 K′ is not
   compared with a ×0.001 H32′; the common-tolerance arms are registered first, or the candidate stays provisional.

The window result adds one cheap discriminating check: a local replay of chunk 73 at finer host steps from its archived start
(as L replayed the chunks at a tighter tolerance) would show whether the sump pond's remainder settles as the host step shrinks,
before K′ spends a coupled run on it. The next registration states whether to include it.

The next registration requires (review §12): the corrected validity and deadline paths, tested before any launch; unchanged
schedule, physics, executable and other controls within each comparison; D, distinct complete meter coverage, replay identity,
mapped histories and the rebuilt stopping norms; A1–A10, A6 at every endpoint, the rung rule, M40 and strict M43; the same 1,640
keys, budgets and three states, the signed comparisons and the carried sets; terminal and endpoint residuals; separate arm caps
and meter deadlines (W4b-2k's durations do not price ×0.0001 or /64); and a small result record for any launcher check.

### 9.7 My errors (named by the review)

- The wording "the steps shrink one by one" in the registration (§9-3), the code and this record: the aggregate shrinks; the
  steps do not all shrink.
- EL's missing endpoint balances and E's empty cell-closure arrays for H32′'s cohorts.
- Validity gates that trusted counts and summaries, and a deadline read too early and too seldom.
- "Unchanged" for the radial and network refinement under the tolerance change.
- The native launcher check's result kept only in session output.
