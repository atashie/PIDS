# W4b-2y pre-registration — the frozen seed-rule comparison (chunks 73 and 74)

**Date:** 2026-11-06, registered before any build or run.

**Parent:** the W4b-2x record (`validation/sanity/W4b-2x_crossed_chunk73__2026-11-05.md`), §9.4–§9.5, and Codex's review of the
landed W4b-2x package (`validation/sanity/W4b-2x_critical_review__2026-11-05.md`, untracked), §7–§8. W4b-2x §9.5 lists seven points
that a seed-rule registration states. This registration states them; §11 maps each point to its section.

**Registered on Arik's** "register a frozen seed-rule comparison first" (2026-11-05) and "proceed" (2026-11-06). The build waits
for Arik's call: build as registered, or a Codex prereg review first. **[2026-11-06: Arik chose the Codex review; 2026-11-09:
"amend then build" (§13).]**

**Status:** FINAL when committed. Deviations go in §12 before the affected gate or reading is evaluated. **Amended 2026-11-09
before the build on the Codex review of the registration** (`validation/sanity/W4b-2y_prereg_critical_review__2026-11-06.md`,
untracked; §13). Where §13 and §0–§12 differ, §13 governs.

**Landed 2026-11-09** (`validation/sanity/W4b-2y_seed_rule__2026-11-09.md`), all launches on AC power, no deviation beyond §12-1. A-I,
A-II and A-III pass; all 104 cells complete; the four identity controls and the premise hold. The state is **"change the rule"**,
naming **R3**, for the reason "R0 not admissible" (R0 passes the chunk-73 screen: ε −0.0114 / −0.0072 L, Φ +0.0043 L), with the
qualifier "at the rule's predicted seeds". P1–P11 all hit.
**Codex review of the landed package integrated 2026-11-09** (record §9): accept with corrections, the reading and the eleven hits
kept; the premise's missing-evidence bug, the qualifier's early return and nonfinite scoring fixed (tests U11–U15 first); claims
narrowed; next = K′ with M41′ unchanged at /64, as the confirmation of the existing candidate (record §9.5).
**Codex's second landed review integrated 2026-11-09** (record §9.7; it had replaced the first at the same path): a failed control now
makes its dependent clauses unread (§13-10, as registered); X now binds A's archive inputs and the driver (§13-7, strengthened); tests
U16–U17 first. The re-read changes nothing landed. K′ is the joint refinement (1/256, /64, 80, ×0.001), not a host-cap-only test.

**Label.** W4b-2y ("the seed-rule test").

**The question** (§9.5 point 1). This package compares candidate seed rules, with the existing rule as one of them. It is not a
confirmation of the coupled candidate. It asks: on frozen replays of chunks 73 and 74, at the actual rounded host caps /32 and /64,
how far does each rule's seed move the chunk's response from the finest startup at the same cap? The answer feeds one explicit
decision (§6, §9): keep M41′'s carried-remainder rule for K′, or register a changed rule as a new candidate before K′. This package
does not change M41′.

**Why.** W4b-2x found the equal-cap H16′–H32′ gap at chunk 73 seed-led (E_I 0.9986 of G at C32). Its carry audit (§9.4) showed that
M41′'s seed depends on where the previous chunk's steps fall against its end: H32′'s seed is at the cap in 3 of 80 chunks and H16′'s
in 64, and in chunk 74 the roles reverse. A host-step comparison (H32′ against K′) reads a halved cap as a refined schedule. A seed set
by the previous chunk's remainder does not scale with the cap, so such a comparison can mix a cap effect with a phase effect.

**Archive:** `~/parflow-runs/w4b2y/` (fresh). Read only: `~/parflow-runs/w4b2k/` (H16′'s and H32′'s run directories, ledgers and
decks), `~/parflow-runs/w4b2m/` (`W32/`, `W16/`, `W4b2m_W.json`) and `~/parflow-runs/w4b2x/` (`W4b2x_X.json`, `W4b2x_review.json`).

Units: volumes in L; times in d unless marked s. In the tables a seed written as an integer n means n × 1e-06 d. "/N" names chunk
k's cap at fraction 1/N, rnd(dt_k / N).

**Not in this package:** K′; any coupled run; any change to M41′, to the host's ladder or to any construction; a crossed start state or
source (each cell uses one twin's own inputs); any reading at 0.292 d or of any OBS item; any extrapolation used as a result;
ParFlow cells for chunks other than 73 and 74 (stage A covers all 80 chunks by arithmetic only).

## 0. Facts read at registration (NOT predictions)

Read in memory from the archives and the ParFlow source (scratch scripts, not committed). The build derives F3, F4 and F9 again in
tested code (stage A, §3).

- **F1. The run path.** No shared code changed since `6155096`: `git diff 6155096 HEAD` on `network/pids_network/` and `parflow/cases/`
  touches only `w4b2x.py` (new). HEAD is `4fac9dd` (the inspection base at registration; the registration's own commit
  is `6a5dfdc`).
- **F2. ParFlow's step rule** (ParFlow v3.15.0, `~/parflow/src/pfsimulator/parflow_lib/`):
  - Before the loop, dt = `InitialStep` (`solver_richards.c:2079–2089`, `select_time_step.c:104–107`). At the first loop pass and after
    each accepted step, dt = dt × `GrowthFactor`, clamped to [`MinStep`, `MaxStep`] (`select_time_step.c:109–114`). So the first
    proposed step is min(1.3 s, h) for a seed s and a cap h. Every seed ≥ h/1.3 gives the same first step: the cap.
  - A failed solve halves dt and repeats the step (`solver_richards.c:3001–3016`).
  - With a positive `DumpInterval`, a step that would pass the dump time is shortened to land on it, unless it is within
    `TIME_EPSILON` of it (`solver_richards.c:3141–3162`) **[the exact predicates and the host's separate acceptance test:
    §13-1]**. `TIME_EPSILON` is 10 × FLT_EPSILON = 1.19e-06 d (`general.h:257`). A step
    that lands up to 1.19e-06 d short is kept, the dump is written early, and the stop test then adds one remainder step. The host
    reads that as a dump near miss and repeats the rung with the seed × 0.8 (`parflow_host.py:944–961`, `DUMP_RETRIES` 3).
  - A step that reaches the stop time is shortened to end on it (`solver_richards.c:3210–3231`).
  - With `DumpInterval` −1 (the replays) there is no dump test, and the clock is the same: a booked near miss and its replay take the
    same steps. Only the place of the dump differs.
- **F3. The archived clocks are pure arithmetic.** For all 160 booked chunks of H16′ and H32′ (4,083 accepted steps), the F2 rule with
  no failed solve gives every accepted time and step from the deck's `InitialStep`, `MaxStep`, `MinStep` and `StopTime`, within the
  log's print precision (largest relative step difference 4.2e-07; the logs print 7 significant digits). No booked chunk has a failed
  solve.
- **F4. The host's carry chain is reproducible.** From chunk 0 (seed dt/5), the host's rule (`parflow_host.py:929–1022`) and the F2
  clock give, for both twins, every written `InitialStep` exactly, every step count, and H32′'s one dump retry (chunk 76, `d1`:
  32 steps of 0.000651 d leave 1e-06 d). Every booked chunk is on rung 0. The coupler's rejections (r1–r3) restore the carried step,
  so they do not change the chain.
- **F5. The chunk schedule.** Both twins have the same 80 chunk lengths, with five distinct values: 0.001736, 0.003472, 0.004066,
  0.016767 and 0.020833 d. Chunk 72 is 0.003472 d, chunk 73 0.004066 d and chunk 74 0.020833 d.
- **F6. The caps** (rnd rounds to the base unit 1e-06 d, `parflow_host.py:73`):

  | chunk | dt | /16 | /32 | /64 | /128 | /256 | /512 |
  |---|---|---|---|---|---|---|---|
  | 73 | 0.004066 | 0.000254 | 0.000127 | 6.4e-05 | 3.2e-05 | 1.6e-05 | 8e-06 |
  | 74 | 0.020833 | 0.001302 | 0.000651 | 0.000326 | 0.000163 | 8.1e-05 | 4.1e-05 |

  6.4e-05 d is K′'s chunk-73 cap. W4b-2x's C64 (6.35e-05 d) was not.
- **F7. Chunks 72–74 in the twins** (W4b-2x §9.4, `W4b2x_review.json`). In each row the last step is shorter than the controller's
  proposal, and the last full step (the step before it) is the cap:

  | chunk | twin | seed | cap | first step | last full step | last step | steps |
  |---|---|---|---|---|---|---|---|
  | 72 | H16′ | 1.2e-05 | 0.000217 | 1.56e-05 | 0.000217 | 0.0002050766 | 23 |
  | 72 | H32′ | 8.2e-05 | 0.000108 | 0.0001066 | 0.000108 | 1.74e-05 | 33 |
  | 73 | H16′ | 0.000205 | 0.000254 | 0.000254 | 0.000254 | 2e-06 | 17 |
  | 73 | H32′ | 1.7e-05 | 0.000127 | 2.21e-05 | 0.000127 | 0.0001214193 | 36 |
  | 74 | H16′ | 2e-06 | 0.001302 | 2.6e-06 | 0.001302 | 0.0005133933 | 37 |
  | 74 | H32′ | 0.000121 | 0.000651 | 0.0001573 | 0.000651 | 0.0005984765 | 35 |

- **F8. Chunk 74, examined before the cases were chosen** (the review's §7 action):
  - The two twins' booked chunk-74 decks (`c0074r3a0.pfidb`) differ only in `InitialStep` and `MaxStep`. Against each twin's chunk-73
    deck they change only these two keys, `StopTime` and `DumpInterval` (0.020833 d), the start file (`c0073r2a0.out.press.00001.pfb`)
    and the source file (`src0074r3.pfb`). `MinStep` is 1e-06 d in both.
  - The start states differ by the chunk-73 remainder: a sump pond of 0.3289 L (H16′) against 0.4369 L (H32′).
  - In the booked chunk 74, all 19 sump cells dry out and the deviation field removes exactly the remainder (−0.3289 and −0.4369 L).
    The end sump pond is 0 in both twins. The lowest sump top pressure is −0.0522 and −0.0554 m. The sump columns' soil water ends at
    285.645 and 285.629 L.
  - The trench volumes still agree within 0.5 mL at the end of chunk 74. The 0.108 L remainder enters the trench in chunk 75 (W4b-2k
    record §9.5).
  - So chunk 74 passes no captured pond on. Its coupled role is the start state of chunk 75's exchange. **[Wrong: chunk 74 captures
    the chunk-73 remainder for delivery in chunk 75. Replaced by §13-3.]**
- **F9. The candidate rules' seeds** (the F4 chain under each rule of §1; no failed solve and rung 0 assumed) **[the /128 columns are
  wrong: my scratch model rejected dumps that the host accepts. Corrected in §13-1: R0 stalls at /128, chunk 63]**:

  | rule | 73 /32 | 73 /64 | 74 /32 | 74 /64 | steps over 80 chunks: /32; /64; /128 | dump retries: /32; /64; /128 |
  |---|---|---|---|---|---|---|
  | R0 carried remainder (M41′) | 17 | 16 | 121 | 38 | 2,723; 5,251; 10,336 | 1; 0; 6 |
  | R1 last full step | 108 | 54 | 127 | 64 | 2,641; 5,196; 10,310 | 7; 0; 6 |
  | R2 cap start | 127 | 64 | 417 (after 2 retries) | 326 | 2,639; 5,193; 10,305 | 10; 0; 4 |
  | R3 cap/8 | 16 | 8 | 81 | 41 | 2,960; 5,519; 10,700 | 0; 0; 5 |
  | R4 base unit | 1 | 1 | 1 | 1 | 3,718; 6,109; stall | 0; 0; stall |

  - R0's /32 chain is H32′'s booked chain. R0's /64 chain is the clock K′ would have under M41′ if K′ keeps the chunk lengths, has
    no failed solve and stays on rung 0: chunk 73 from 1.6e-05 d (66 steps), chunk 74 from 3.8e-05 d (69 steps), the seed at the cap
    in 3 of 80 chunks.
  - R1's and R2's seeds at chunk 73 are ≥ h/1.3, so both start at the cap there. In chunk 74 at /32, R2's cap start lands 1e-06 d
    short of the end (32 × 0.000651 d), so the host repeats the rung twice (seed × 0.64).
  - At /128, R4's chain stalls at chunk 0. A near miss at a seed of 1e-06 d cannot be escaped, because × 0.8 and ÷ 4 round back to
    1e-06 d.
- **F10. The screen θ.** W4b-2k's host′ comparison exceeds at 0.292 d with 0.5585 b on its most sensitive item (depth row 8). W4b-2k
  §9.5 traces it to the chunk-73 remainder, 0.10802 L more at /32 (0.436900 against 0.328883 L). If that item is proportional to the
  remainder (the conditional assumption of W4b-2m's projection), b/6 corresponds to 0.10802 / 0.5585 / 6 = 0.0322 L. This
  registration uses **θ = 0.032 L**. b/6 is half of the comparison's b/3 margin. θ is a chosen screen. It is not an error bound and
  not a K′ expectation.
- **F11. Archived replays that this package meets:**
  - chunk 73, H32′'s inputs, /32, seed 17: W4b-2m's W32 s=1 and W4b-2x's C32 S32F32I32, end sump pond 0.436900235085456 L;
  - chunk 73, H16′'s inputs, cap 0.000127, seed 0.0001025: W16 s=2 and W4b-2x's C32 S16F16I16, 0.399618797667704 L. Its first step
    is the cap, as for this package's cap cell (F2);
  - chunk 73, H16′'s inputs, /16, seed 205: W16 s=1, 0.328883419 L.

## 1. The rules (§9.5 point 2)

Each rule gives the host's carry c for chunk k. All steps after c are the host's unchanged construction:
1. c ← min(c, dt_k), then min(c, h) (the clamp to the chunk, then to the cap, in M41′'s order);
2. d0 = rnd(c / dt_div[a]): dt_div is 4 on ladder rung a = 1, and 1 on the other rungs;
3. the written seed on dump retry m (0–3) is s = rnd(max(rnd(d0 × 0.8^m), 1e-06));
4. `MinStep` = rnd(s × 1e-3), which is 1e-06 d for every seed in this package; `GrowthFactor` 1.3; `MaxStep` h;
5. ParFlow's clock (F2): the first step min(1.3 s, h); then growth and clamp; halving on a failed solve; the stop clip; and, with a
   positive dump interval, the dump test.

The five rules:
- **R0, the carried remainder (M41′ as implemented):** c = the previous booked chunk's last accepted step, as its log prints it
  (`pf_logs.last_dt`). The first chunk: c = dt/5.
- **R1, the last full step:** c = the previous booked chunk's last accepted step that the stop time did not shorten. With the
  previous chunk's steps d_1 … d_n and cap h′: c = d_(n−1) if n ≥ 2 and d_n < min(1.3 d_(n−1), h′) × (1 − 1e-06) (the shortening
  test of W4b-2x's `chunk_audit`, `REL_EQ`); otherwise c = d_n. The first chunk: c = dt/5. When the previous chunk reached its cap
  before its last step, R1 starts from that cap.
- **R2, the cap start:** c = h.
- **R3, a fixed ramp:** c = h/8.
- **R4, the base unit:** c = 1e-06 d.

R0 and R1 depend on the previous chunk. R2, R3 and R4 depend only on the cap.

**Admissible.** A rule is admissible when its 80-chunk chains at /32, /64 and /128 (stage A) complete without a stall. /128 is the
halving after K′: a rule for a halving study must survive one more halving. By F9, R4 is not admissible. **[By §13-1, R0 is not
admissible either: §13-2.]**

## 2. The design (§9.5 points 3 and 4)

### 2.1 The cells

Each cell is a frozen replay of chunk k (73 or 74) from one twin's own booked inputs. The twin T (H16′ or H32′) gives the start
pressure file and the source file of its booked chunk k: `c0072r2a0.out.press.00001.pfb` and `src0073r2.pfb` for chunk 73,
`c0073r2a0.out.press.00001.pfb` and `src0074r3.pfb` for chunk 74. The six fixed inputs are the deck's own. Nothing is crossed. Only
the seed and the cap change.

**The seed curve** at the screen caps /32 and /64: each power of two of the base unit below h/1.3, the cap itself, and each rule's
seed from F9 that is not already in the list.

| chunk, cap | seeds (× 1e-06 d) | cells per twin |
|---|---|---|
| 73, /32 (0.000127) | 1, 2, 4, 8, 16, 17 (R0), 32, 64, 108 (R1), 127 | 10 |
| 73, /64 (6.4e-05) | 1, 2, 4, 8, 16, 32, 54 (R1), 64 | 8 |
| 74, /32 (0.000651) | 1, 2, 4, 8, 16, 32, 64, 81 (R3), 121 (R0), 127 (R1), 128, 256, 417 (R2), 651 | 14 |
| 74, /64 (0.000326) | 1, 2, 4, 8, 16, 32, 38 (R0), 41 (R3), 64, 128, 326 | 11 |

The ladder points also hold R3 (16 and 8 at chunk 73), R4 (1), R2 (127, 64 and 326) and R1 at chunk 74 /64 (64). R1's seeds at
chunk 73 (108 and 54) give the same first step as the cap cells (F2). They are run as separate cells, for the equivalence check of
§4.3.

**The references:** per chunk and twin, the base-unit seed at /128, /256 and /512, and the cap start at /512 (4 cells).

**The identity controls:** each twin's booked chunk at its own cap and seed:
- I73-32: chunk 73, H32′, /32, seed 17 (a curve cell);
- I74-32: chunk 74, H32′, /32, seed 121 (a curve cell);
- I73-16: chunk 73, H16′, /16, seed 205 (an extra cell);
- I74-16: chunk 74, H16′, /16, seed 2 (an extra cell).

**In total:** 2 × (10 + 8 + 14 + 11) = 86 curve cells, 16 reference cells and 2 extra controls, **104 cells**, about 10,300 accepted
steps by the F2 clock.

### 2.2 What the comparisons separate

- **The rule at a fixed cap:** rules are compared on the same twin's frozen inputs at the same cap, so only the seed differs.
- **The cap at a fixed seed:** each seed that is in both ladders of a chunk (1–32 at chunk 73, 1–128 at chunk 74) gives a cap-only
  change from /32 to /64.
- **The rule's own halving:** each rule's seed at /32 against its seed at /64. This is the frozen counterpart of a host-step
  comparison under that rule.
- **The startup against the cap:** the base-unit and cap-start pair, from /32 to /512.
- **The start state:** the two twins at equal seed and cap. **[An archived-input-context difference, not a start-state effect: §13-4.]**

**The counterfactuals.** The frozen inputs are each twin's archived chunk. A rule's own coupled history would give another start
state and another source. R0's and R1's seeds at /64 are F4 chain predictions under F9's assumptions, not archived carries. An archived
carry held fixed at another cap would be a counterfactual, not a prediction of K′'s carry. Archived carries enter only through the
identity controls. The R2 cell at chunk 74 /32 with seed 651 is the attempt that the coupled host would reject as a near miss; the
coupled R2 starts from 417.

### 2.3 The order

**[Replaced by §13-8.]**

The four identity controls; then the curves (73 /32, 73 /64, 74 /32, 74 /64; H32′ before H16′ in each); then the references. If the
deadline stops X, the evidence before it stands.

## 3. Stages, the driver and B

B → A (archive only) → X (the 104 replays, one process) → EX (the readings, archive only) → summary → the record.

- Each run directory is fresh, and a JSON once written is not rewritten.
- `pmset -g batt` is read before B and before X, and before and after every launch. A launch on battery needs `--battery-deviation`
  naming its W4b-2y §12 entry, logged before the launch.
- **A** (no ParFlow): the F2 clock model and the F4 chain, in tested code.
  - **Gate A-I:** for H16′ at /16 and H32′ at /32, the model gives every booked chunk's written seed (within 1e-12 d), its dump-retry
    count, its rung, its step count and its accepted steps (within 1e-06 relative).
  - **Gate A-II:** the five rules' chains at /32, /64 and /128 give F9's seeds, step totals, retry counts and the R4 stall exactly. If
    A-II differs from F9, X does not launch. The difference is diagnosed and logged in §12 before any change to the cells.
  - Reported: each rule's chain at /16, /32, /64 and /128: every chunk's carry, written seed, cap, first and last steps, last full
    step, steps, dump retries, rung, and any stall.
- **X:** a cell's deck is the twin's booked chunk-k deck through `replay_db(D, 1, 1)[0]`, with exactly `TimeStep.InitialStep` and
  `TimeStep.MaxStep` set to the cell's floats (n × 1e-06 as `rnd` gives them, written as the host writes floats). The identity
  controls change no step key. The launcher is W4b-2k's `run_replay_bounded`. The meter is W4b-2k's `_meter_chunk` with the norm gate
  on every step: `gates=True` only on the four identity controls, against their twin's archive and ledger row; `gates=False,
  booked=False` on every other cell.
- **The driver** `parflow/cases/w4b2y.py` imports the construction, the launcher, the meter, the readers and the audit helpers
  (`chunk_audit`, `retry_of`, `carry_seed`) of W4b-2q, W4b-2k, W4b-2m and W4b-2x, unchanged. Its own code: the clock model and the
  chains, the cells, the gates, the derived quantities, the reading and the scoring.
- **The tests** `network/tests/test_w4b2y.py` are written before the code, and each fails before it. They check contracts with values
  given independently, not values computed by the code under test:
  - **U1 the clock:** the first step min(1.3 s, h); growth and clamp; the stop clip; the dump test at 1.19e-06 d (a near miss exactly
    at, inside and outside it); `MinStep`; hand-worked clocks, among them H32′'s chunk 76;
  - **U2 the rules:** hand-worked carries for R0–R4; R1's shortening test on both sides of its tolerance; the first chunk; the clamp
    order; the rounding; the rung divisor; × 0.8 per retry; a stall that cannot be escaped (R4 at a near miss);
  - **U3 the chain and A's gates:** a synthetic three-chunk archive; pass and fail cases of A-I and A-II; F9's table given
    independently;
  - **U4 the cells:** the 104 cells (given independently); the seeds and caps; each deck is `replay_db` plus exactly two keys; the
    identity controls unchanged; the inputs from the twin's booked chunk; missing, duplicate, extra and mislabelled cells; a wrong
    `.dist`; no launch after a failed input gate;
  - **U5 completeness and identity:** each predicate of §4.2 failing alone; each identity clause failing; one failed control makes
    the package incomplete;
  - **U6 the derived quantities:** the envelope, the startup offset, the halving change, the cap-only change, the reference spread
    and the ordering check, on synthetic curves with known answers (monotone, not monotone, ties);
  - **U7 the reading:** each state; θ and θ/3 exactly and at the adjacent floats; the qualifiers; the preferred rule by cost, with
    ties;
  - **U8 conduct:** no A without B; no X without A's pass; no EX without X; the power gate on every launch; a battery launch refused
    without a deviation; X bound to B's HEAD and run-path status; the deadline read again just before each launch, after the power
    and provenance reads; the process-group kill on a grandchild;
  - **U9 the scoring:** clause by clause (W4b-2k §9-6), with W4b-2x's §9-9 rules: missing evidence makes a clause unread, and a
    readable miss stays a miss.
- **B** runs `test_w4b2y.py`, `test_w4b2x.py`, `test_w4b2m.py`, `test_w4b2k.py`, `test_w4b2h.py` and `test_w4b2j.py`. If the build
  changes shared code, B also runs the network and cases suites, and a deviation is logged before any run.

## 4. Gates, completeness and identity (§9.5 point 5)

### 4.1 Before each launch

- A manifest: the deck and exactly the eight named PFB inputs, each with its `.dist`.
- Each input's sha256 equals the twin's archived file for the chunk. The six fixed inputs equal both twins' files.
- The deck equals `replay_db(D, 1, 1)[0]` with only the two registered keys changed (none for the identity controls).

A cell that fails a gate is not launched, and it reads "incomplete (D)".

### 4.2 A cell is complete only when every predicate holds (fail closed)

1. its (chunk, twin, cap, seed) is one of the 104 registered, and no other record has it;
2. the manifest, hash and deck gates pass;
3. the child returned 0 and was not capped;
4. the reconstructed clock reaches the stop time (within 1e-09 d), and the dumps cover every accepted step, 0 to N;
5. `press.00000` equals the twin's start array exactly;
6. the meter ran without an exception, and the applied source reconciles with the staged field (`dt_vs_evaptranssum` ≤ 1e-12, as
   W4b-2x §8-1 (a));
7. the norm gate passes (mapped histories, clock, coverage, finite norms, the L2 reconstruction and the stopping max norm). Failed
   attempts before valid accepted steps are allowed, and they are reported;
8. the end sump pond, R's 19 row storages and ponds, and the domain storage are present and finite;
9. the cell launched before the deadline.

### 4.3 Identity and equivalence

- **The identity controls** each reproduce their twin's booked chunk: the same deck keys and inputs, the same step table, the end
  pressure equal to the archive's dump exactly, and M-I1 and M-I2 passing. I73-32 also equals W4b-2x's C32 S32F32I32 (end pond within
  1e-09 L).
- If a control fails, the package is incomplete. Nothing is attributed, the cause is diagnosed, and "exact" is not relaxed.
- **The clock check** (reported): each complete cell's step table against the F2 model for its seed, cap and stop (within 1e-06
  relative). A cell with a failed solve stays complete, but it is marked, and stage A's chains are conditional on that.
- **The equivalence checks** (reported): pairs with the same first step give the same step table and the same end pressure exactly.
  The pairs: chunk 73 /32 seeds 108 and 127; chunk 73 /64 seeds 54 and 64; H16′'s chunk 73 /32 cap cell against W4b-2x's C32
  S16F16I16 (seed 0.0001025).
- **No coupled-ledger gate** applies to any cell other than the four controls. The meter and the norm gate establish the numerical
  consistency of these prescribed-input solves. They do not establish coupled admissibility or solution accuracy.

### 4.4 What a reading needs

**[Replaced by §13-8.]**

For both chunks and both twins: the base-unit cell, the cap cell and each rule's cell at /32 and /64 complete, and the four controls
holding. The references are needed only for the reference quantities; without them those quantities are unread.

## 5. The responses and the derived quantities (§9.5 point 6)

### 5.1 The primary responses

- **Chunk 73:** y = the end sump pond (Σ R_pond, L), as in W4b-2x. The coupler captures it and delivers it to the trench later.
- **Chunk 74** **[descriptive, with ψ_far its primary response: §13-3]**: y = R's end water, Σ R_storage + Σ R_pond over the 19
  rows (L). The pond drains in chunk 74 (F8), so the water left
  near the sumps is held as soil water in R. It is the start state of chunk 75's exchange.

### 5.2 Reported per cell (they gate nothing)

The seed, the cap, the first and last steps, the step count and the step table; failed attempts; the native Newton iterations; the
child's duration; the end sump pond; R's storage and pond per row; the domain storage and pond; the meter's balance (`resid_ss_meter`,
`c_R`); the norm gate's summary; the end pressure against the base-unit cell at the same chunk, twin and cap (the cells that differ and
the largest |Δp|, in R and in the domain); the raw history of y at the accepted states, with each step's mean rate of change; the
first sump cell to dry and its time (W4b-2x §8-1 (c)); the lowest sump top pressure.

### 5.3 Derived, per chunk k and twin T (y(h, s) is the cell at cap h and seed s)

- **The envelope** E(h) = max − min of y over the curve's seeds at h, and whether y is monotone in s.
- **The startup offset** of rule R: ε_R(h) = y(h, s_R(h)) − y(h, 1e-06), at /32 and /64.
- **The halving change** of rule R: Δ_R = y(/64, s_R(/64)) − y(/32, s_R(/32)).
- **The cap-only change** at each common seed: y(/64, s) − y(/32, s).
- **The base-unit sequence** y(h, 1e-06) from /32 to /512, and its successive changes (descriptive; no extrapolation).
- **The reference** y_ref = y(/512, 1e-06). Its spread is u = max(|y_ref − y(/256, 1e-06)|, |y(/512, cap) − y_ref|). The reference is
  **readable** when u ≤ θ/3.
- **The errors against the reference** (when readable): the base-unit cell's, y(h, 1e-06) − y_ref, and each rule's,
  y(h, s_R(h)) − y_ref, at /32 and /64.
- **The ordering check** (when readable): at /32 and at /64, the base-unit cell is the nearest of the curve to y_ref. The reading of
  ε as an excess error needs it. A smaller remainder alone is not taken as greater accuracy.
- **The twin difference** y(H32′) − y(H16′) at equal seed and cap.

## 6. The reading and the decision (registered)

**[The table, the qualifiers and the labels are replaced by §13-5 and §13-6.]**

θ = 0.032 L (F10). Comparisons use unrounded values, and "≤" is inclusive. The states are read in this order:

| state | condition |
|---|---|
| **incomplete** | A-I or A-II fails, or the cells of §4.4 are not complete, or a control fails |
| **keep the rule** | \|ε_R0(h)\| ≤ θ for both chunks, both twins and both caps |
| **change the rule** | not the row above, and an admissible rule R other than R0 (by F9: R1, R2 or R3) has \|ε_R(h)\| ≤ θ for both chunks, both twins and both caps |
| **no rule within θ** | none of the rows above |

- **"keep the rule"** carries one of two qualifiers:
  - **"robust"** when E(h) ≤ θ at both caps, both chunks and both twins. Then no seed that the host can write moves the frozen response
    by more than θ, whatever the carry;
  - **"at the predicted seeds"** otherwise. The reading then depends on F4's chain holding in K′.
- **"change the rule"** names the preferred rule: the rule that meets the condition with the fewest accepted steps in stage A's /64
  chain (ties: the /32 chain, then the order R1, R2, R3, R4).
- **Reported beside the state, always:** every ε_R, every Δ_R, the envelopes, the errors against the reference, u and the ordering
  check.
- If the reference is readable and the ordering check fails at a cap, the state is labelled **"provisional (ordering)"**. A
  provisional "change the rule" does not by itself support a new candidate.

**What this decides, and what it does not.** The state concerns only the startup that each rule writes, against the finest startup at
the same cap. The base-unit cell's error against the reference is reported, not judged: K′'s own qualification stays the host-step
screen at b/3 and the tolerance check at the finest setting. θ rests on F10's conditional proportionality. For chunk 74 the coupled
conversion is not known, so there θ is only a volume screen.

## 7. Predictions (registered; separate from the readings)

**[P2 and P8 are replaced, and P4, P5, P7, P9 and P10 amended, by §13-10.]**

- **P1.** B passes on its first reading (high).
- **P2.** A-I and A-II pass (high). This is a reproducibility prediction: F3, F4 and F9 were read at registration.
- **P3.** All four identity controls hold (high).
- **P4.** Every complete cell's step table equals the F2 model's, with no failed solve (moderate). Reasoning: none of the 160 booked
  chunks had one.
- **P5.** At chunk 73, at both caps and for both twins, y decreases as the seed increases over the curve (moderate). Reasoning:
  W4b-2x's two seed levels, and the steep early rise of the loss rate (W4b-2x §9.4).
- **P6.** At chunk 73, for both twins, E(/32) is in [0.030, 0.080] L and E(/64) is in [0.010, 0.040] L (low–moderate). Reasoning:
  W4b-2x's E_I (0.037 and 0.012 L) spans only part of each curve.
- **P7.** At chunk 74, for both twins, E(/32) and E(/64) are ≤ θ/4 (0.008 L) (low–moderate). Reasoning: chunk 74 starts with
  0.33–0.44 L of pond, against 9.89 L at chunk 73.
- **P8.** The state is "keep the rule" (moderate), with the qualifier "at the predicted seeds" (low–moderate). Reasoning: R0's seeds
  are 0.12–0.25 of the cap at both chunks and caps (F9), and P6 puts E(/32) at chunk 73 above θ.
- **P9.** At chunk 73 /32, ε_R2 < −θ for both twins (moderate): the cap start leaves more than θ less pond than the base-unit start.
- **P10.** At chunk 73, the base-unit sequence rises at every halving from /32 to /512, for both twins (moderate). Reasoning: W4b-2m's
  W ladders rise at every halving.
- **P11.** The reference is readable at both chunks for both twins (low–moderate).

**Scoring:** each prediction is a set of clauses (hit, miss, unread). A prediction is a miss if a clause is a readable miss, and a hit
if every clause is a readable hit; otherwise it is not scoreable. P3 has one clause per control and per check. P5–P7, P9 and P10 have
one clause per chunk, twin and cap that they name. P8 has two clauses (the state and the qualifier). Missing or invalid evidence makes a
clause unread, never a miss.

## 8. Costs, caps, conduct

- **Estimates, not promises:** B ≈ 5 min; A < 1 min; X ≈ 6–10 min (about 10,300 steps at about 0.025 s each, plus the meters);
  EX < 2 min. Disk ≈ 6.6 GB for the per-step dumps (about 0.63 MB each, W4b-2x's rate).
- **Caps** (process durations): X has a 30-min launch deadline; each child ≤ min(600 s, the time left). A replay that a cap stops is
  incomplete evidence, not a numerical result.
- **Conduct:** per launch, `pmset -g batt` before and after; the resolved command; the executable's path and sha256; the child's
  thread environment (`OMP_NUM_THREADS=1`); the cell's manifest with the reference hashes; git HEAD and the run path's status; calendar
  times and process durations kept apart. Fresh directories; a JSON once written is not rewritten; nothing is pushed.

## 9. What each reading supports (each next step its own registration; Arik's call)

**[The table is replaced by §13-9; the coupled follow-through stays, with §13-9's addition.]**

| state | what it supports | next |
|---|---|---|
| keep the rule, robust | at chunks 73 and 74, no seed the host can write at /32 or /64 moves the frozen response by more than θ from the finest startup | K′ with M41′ unchanged, as the confirmation run |
| keep the rule, at the predicted seeds | M41′'s predicted seeds stay within θ of the finest startup; some other seeds would not | K′ with M41′ unchanged. Its registration states F4's /64 chain as its clock prediction and reads the actual seeds against it |
| change the rule | M41′'s seeds exceed θ somewhere, and the named rule stays within it | a candidate registration with the named rule: new /32 and /64 coupled runs (the rule changes the candidate), the full acceptance, then the tolerance check at the finest setting |
| no rule within θ | no admissible rule keeps the startup within θ at these caps | a registration on the startup treatment or on a finer cap |
| incomplete | no reading | resolve the failure; keep the readable evidence apart |

**The coupled follow-through** (§9.5 point 7), for whichever coupled run comes next:
- every chunk's clock reported (the carry, the written seed, the cap, the first accepted step, the last full step, the terminal
  remainder, the dump retries and the rung), against stage A's chain for that rule and fraction;
- the established acceptance (A1–A10, A6 at every endpoint, the rung rule, M40, strict M43), the meter, and the comparisons (the same
  1,640 keys, budgets and three states at b/3);
- before any qualification, the tolerance check at the finest setting (W4b-2m record §8.5);
- W4b-2k's 37 host′ exceedances at 0.292 d stay exceedances. W4b-2m's 0.062 b projection stays a conditional calculation. No reading
  here gives a scored 0.292 d expectation for K′.

## 10. Open questions this registration does not answer

- Why a smaller first step leaves more pond (W4b-2x §0 gives one hypothesis, not a result).
- Whether the coupled feedback changes the rule effects: the replays hold the exchange fixed.
- How the rules act at chunks other than 73 and 74. Stage A gives their clocks only.
- Whether /64 resolves the chunk-73 transient. The reference errors are reported, not judged.

## 11. The review's seven points, mapped

| W4b-2x §9.5 point | where |
|---|---|
| 1 the question | the header ("The question") |
| 2 the exact algorithms, with "last full step" defined operationally | §1, F2, F4 |
| 3 the actual rounded caps | F6, §2.1 |
| 4 controlled comparisons; an archived carry is a counterfactual | §2.2 |
| 5 identity and validity | §4 |
| 6 the responses, and the criteria for choosing a rule in advance | §5, §6 |
| 7 the coupled follow-through | §9 |

Chunk 74 was examined before the cases were chosen (F7, F8, F9).

## 12. Deviations

**12-1. Build readings of unstated numbers and terms (logged 2026-11-09 during the build, before B and before any run).** The amended
registration leaves these open. The build (`d69f9c4` tests, `d7123d3` driver) reads them as follows:
- **(a) A-III's sump-soil identity.** The host's `column_storage` over its 19 sump cells, from each twin's booked end saturation of chunks
  73 and 74, equals the ledger's `sump_soil` within 1e-12 m³. This identity gates the sump-soil response only, as ψ_far's gates ψ_far.
- **(b) "At the cap".** A first step is at the cap when the unprinted first step equals the cap's float. A seed is at the cap when the
  written seed equals it.
- **(c) The cell directories** are `~/parflow-runs/w4b2y/X/<label>`, with the label `c<chunk>_<twin>_f<N>_s<n>` (n base units).
- **(d) The decision cells** (§13-8) hold each rule's seed. I73-32 is H32′'s R0 cell at chunk 73 /32, and I74-32 at chunk 74 /32. They
  run once, as controls, first.
- **(e) The labels.** The seed qualifier depends only on M, so it is reported beside every read state; it is attached to "keep" and
  "change". When a twin's chunk-73 reference is readable but an ordering check is unread (an incomplete curve), the reference label is
  "unread".
- **(f) P8's clauses.** "Named R3" is read whenever the state is read; another rule or none is a miss. "R0 passes the screen" is R0's
  screen result. The qualifier clause is read whenever the chunk-73 curves are complete.
- **(g) The far reader's coupler.** It is `coupler_for` with the V4 construction's keywords (`mapping`, `elevation`, `profile`, `contact`,
  `submodel_dt_frac`, `refine`, `feedback`, `capacity_law`, `min_chunk_frac`) and the twins' `water_limited`, `correction_wall`,
  `contact_override` and rain schedule, on a host in a temporary directory. A-III checks it against the archive.
- **(h) ψ_far and the end pressure differences** are reported for every complete cell at /32 to /512, chunk 73 included. The two /16
  controls enter no curve.
- **(i) The cost** of a rule is its booked steps in stage A's /64 and /32 chains (A's summaries).
- **(j) The controls' booked-log reconciliation** (`booked=True`, `logs.equal`) is reported and gates nothing.
- **(k) The premise's clock** uses `MinStep` = rnd(seed × 1e-3), 1e-06 d for every cell (the deck gate holds it unchanged), and each
  cell's deck `StopTime`.
- **(l) X refuses** when A-I or A-II has not passed, A-I included: a failed A-I means the model does not reproduce the archive.
- **(m) The tests.** Two expectations of mine were wrong in the tests commit and were corrected before the code passed: U8's deadline
  ticks (a second read at 1,799 s leaves 1 s, so that cell would launch) and U9's missing I73-32 clause (`w4b2x_pond` is registered in
  §4.3). U10, a run of EX and summary on a synthetic archive, was written after the code, as coverage of behaviour. It passed at once.

## 13. Amendments before the build (the Codex prereg review, 2026-11-06)

Codex reviewed this registration at `6a5dfdc` (`validation/sanity/W4b-2y_prereg_critical_review__2026-11-06.md`, untracked). Its
recommendation: "Amend before building." The 104-cell matrix can stay. The review confirms F1, F3–F7, F10 and F11, with wording
corrections. It finds F9's /128 columns wrong and F8's account of the capture wrong. It finds no W4b-2y result read in advance.
Arik's call (2026-11-09): "amend then build". The call came after my recommendation to keep chunk 74 descriptive, to report R0's /128
stall as its own finding, and to keep K′ with M41′ unchanged as an option that Arik chooses explicitly.

**Unchanged:** the 104 cells, their seeds, caps and files; the deck construction; θ = 0.032 L; chunk 73's primary response (the end
sump pond); the four identity controls and "exact"; the meter (`gates=True` only on the controls); the stages B → A → X → EX; the
numbers of P1–P11; no coupled run; M41′ is not changed.

**Reproduced before this amendment** (read only, in memory; scratch scripts, not committed):
- With the host's acceptance test (§13-1 (b)), every /32 and /64 seed, step total and retry count of F9 stays. At /128: R0 stalls at
  chunk 63; R1 has 2 dump retries; R2 has 0; R3 has 5, as F9; R4 stalls at chunk 0, as F9. These are the review's numbers.
- R0 at /128, chunk 62 (0.001736 d, cap and seed 1.4e-05 d): 125 steps. The dump test fires at the 124th, at
  t = 0.0017359999999999956 d. That time prints as 1.736000e-03, so the host accepts it. The stop clip then adds a step of
  4.336809e-18 d, so the next carry rounds to the base unit.
- R0 at /128, chunk 63 (0.003472 d, cap 2.7e-05 d), from the base unit: 138 steps. The dump is at 3.471625e-03 d, 3.75e-07 d short of
  the end, so the host rejects it. All 16 attempts (4 rungs × 4 dump attempts) write the base unit, so the chain stalls. R4's
  chunk-0 stall is the same case.
- R0's /64 chain: the first step is the cap in 37 of 80 chunks (9 at /32); the seed is the cap in 3.
- The coupled archive keeps the far-field pressures that the coupler read at each chunk start: `iterates.json`, `Psi_in` at iterate 0,
  19 segments × 4 band layers. The reader of §13-3, on each twin's booked end states of chunks 73 and 74, gives the archived
  `Psi_in` of chunks 74 and 75 exactly (largest difference 0.0 m). This is an archive identity of the reader, not a W4b-2y cell.

### 13-1 The clock, the acceptance test and F9, corrected (review §1, §2)

**(a) ParFlow's clock** (v3.15.0; F2 corrected):
- Before the loop, dt = `InitialStep`. At each pass after an accepted step (the first pass too): dt ← dt × 1.3, then
  dt ← max(dt, `MinStep`), then dt ← min(dt, `MaxStep`) (`select_time_step.c:104–114`).
- The dump test, with `DumpInterval` > 0 (`solver_richards.c:3141–3162`): print_dt = dump_index × `DumpInterval` − t (`StartTime`
  0). If dt + TIME_EPSILON > print_dt (strict), then dt ← print_dt when |dt − print_dt| > TIME_EPSILON (strict), and ParFlow writes
  the dump after this step. The dump index then advances, so a chunk writes one dump.
- The stop clip (`solver_richards.c:3210–3231`): if t + dt ≥ stop, then dt ← stop − t. This applies also below `MinStep` and below
  TIME_EPSILON.
- t ← t + dt in double precision. The loop ends when t ≥ stop.
- A failed solve (`solver_richards.c:3001–3016`): t ← t − dt; dt ← dt/2 only if (t + dt/2) − t > TIME_EPSILON. Otherwise ParFlow
  stops with an error.
- TIME_EPSILON = 10 × FLT_EPSILON = **1.1920928955078125e-06 d** exactly (`general.h:257`).
- The log prints each time and step with `%e` (7 significant digits; `solver_richards.c:4998`).
- The model assumes no failed solve and no other active step limiter.

**(b) The host's acceptance** (`parflow_host.py:946–961`), a separate operation. An attempt is complete when `pf_logs.phase_complete`
holds. The host accepts it when the **printed** dump time is within 1e-9 d of the chunk length (`pf_logs.dump_at`). Otherwise the
host repeats the rung with the seed × 0.8 (up to 3 times), then goes to the next rung. Only rung 1 divides the seed (by 4). Rungs 2 and
3 change only the tolerance and the failure count.

**(c) The carry** is parsed from the printed log (`pf_logs.last_dt`), never from the unprinted step. Example (review §2): H32′'s
chunk 6 has the unprinted last step 3.949999999999917e-05 d. That value gives 39 base units. The printed 3.950000e-05 gives 40, the
host's value. A chain that carries full-precision steps gives a chunk-73 seed of 46 base units, not 17. R1 also reads the printed
d_(n−1). The model keeps the host's float construction and the order of its roundings (`rnd`, `parflow_host.py:73`).

**(d) The replays.** For these constant-input decks, with the dump interval equal to the stop duration, `DumpInterval` −1 gives the
same clock, the near-miss remainder included. This is a property of this construction only.

**(e) R1, defined by its formula.** R1 is the formula of §1. It detects a last step shorter than the growth of the step before it. It
does not prove that the stop time shortened that step: a failed solve can also shorten it.

**F9, corrected** (the replacement of F9's table; the chain under each rule, no failed solve, the host's acceptance as (b)):

| rule | 73 /32 | 73 /64 | 74 /32 | 74 /64 | booked steps: /32; /64; /128 | attempted steps: /32; /64; /128 | dump retries: /32; /64; /128 | first step at the cap (of 80): /32; /64 |
|---|---|---|---|---|---|---|---|---|
| R0 carried remainder (M41′) | 17 | 16 | 121 | 38 | 2,723; 5,251; **stall at chunk 63** | 2,756; 5,251; – | 1; 0; **stall** | 9; 37 |
| R1 last full step | 108 | 54 | 127 | 64 | 2,641; 5,196; 10,310 | 2,872; 5,196; 10,570 | 7; 0; **2** | 73; 77 |
| R2 cap start | 127 | 64 | 417 (after 2 retries) | 326 | 2,639; 5,193; 10,305 | 2,969; 5,193; 10,305 | 10; 0; **0** | 75; 80 |
| R3 cap/8 | 16 | 8 | 81 | 41 | 2,960; 5,519; 10,700 | 2,960; 5,519; 11,365 | 0; 0; 5 | 0; 0 |
| R4 base unit | 1 | 1 | 1 | 1 | 3,718; 6,109; stall at chunk 0 | 3,718; 6,109; – | 0; 0; stall | 0; 0 |

"Attempted" counts the accepted steps of every attempt, the rejected attempts included. The bold entries replace F9's /128 values
(R0: 10,336 steps and 6 retries; R1: 6 retries; R2: 4 retries). F9's text bullets stay, except that R0 now also stalls at /128.

### 13-2 Admissibility, applied to every rule (review §1)

- A rule is admissible when its 80-chunk chains at /32, /64 and /128 complete in stage A. The test is the same for R0–R4.
- By §13-1, R0 and R4 are predicted not admissible. R0's stall is a finding of stage A in itself, reported as "M41′'s chain stalls at
  /128, chunk 63", with its mechanism. It does not show that R0's chunk-73 offsets exceed θ.
- If A-II passes, R0 is not admissible, so the state "keep the rule" (§13-6) is not expected. The row stays, so that the table reads
  the same for every rule.
- R0's /64 chain has no stall, so a K′ at /64 under M41′ is predicted to complete. K′ with M41′ unchanged stays an option that Arik can
  choose explicitly after any state (§13-9). Its registration would state the predicted /128 stall.

### 13-3 Chunk 74: F8 corrected, and chunk 74 descriptive (review §4)

- **F8's last bullet is replaced:** chunk 74 leaves no sump pond. It captures the chunk-73 remainder (the deviation field removes it),
  and the coupler delivers that capture to the trench in chunk 75 (`coupler.py:1583`, `:2043`). In a frozen replay, the prescribed
  source fixes that capture. The end pressure field is the start state of chunk 75's exchange.
- The start states differ by more than the pond: the two twins' chunk-74 start pressures differ in 7,081 cells, by up to 0.242609 m,
  and their source arrays differ in 171 cells (review diagnostic).
- The coupler does not read R's water. It reads the far-field pressures per segment and band layer (`Coupler._far_psi`,
  `coupler.py:812`), with the elevation interpolation of this construction. The far ring is outside R.
- **Chunk 74 is descriptive.** No pressure criterion is registered, because the evidence in hand gives no basis for one. Chunk 74
  does not enter the state (§13-6), and no conclusion is drawn about its effect on the coupled exchange.
- **Its primary descriptive response:** ψ_far, the far-pressure vector of the cell's end state (19 segments × 4 band layers, m). It is
  read by the coupled run's own reader: `Coupler._far_psi` on a coupler built by `w4b_ladder.coupler_for` with the twins' settings,
  its host's pressure set to the cell's end array. Reported per cell: the signed differences against the base-unit cell at the same
  cap and against the reference cell (the base unit at /512), and their largest absolute value.
- **Its supporting responses:** R's end water (the former y: R's storage, specific storage included, plus R's pond); R's row storages
  and ponds; the sump columns' soil water (the host's `sump_soil` construction, m³ converted to L); the drying record; the end
  pressure differences. These quantities stay apart: R has 95 cells (5 layers × 19 rows) and includes specific storage; the sump
  columns are whole columns, from the saturation only.
- ε and the other §5.3 quantities are computed on R's end water at chunk 74, reported against θ as a volume screen only.
- Chunk 73's end state also starts chunk 74's exchange, so ψ_far is reported for the chunk-73 cells too.
- **Gate A-III** (archive only; it gates ψ_far only): from each twin's booked end states of chunks 73 and 74
  (`c0073r2a0.out.press.00001.pfb`, `c0074r3a0.out.press.00001.pfb`), the reader gives the archived `Psi_in` (iterate 0, attempt 0) of
  chunks 74 and 75 within 1e-12 m. If A-III fails, ψ_far is unread. Nothing else changes.

### 13-4 The design's descriptions, corrected (review §5)

- The twin difference at equal seed and cap is an **archived-input-context difference**: the start pressure and the source both
  change. It is not a start-state effect.
- Chunk 73's common seeds are 1, 2, 4, 8, 16, 32 and 64. Chunk 74's are 1, 2, 4, 8, 16, 32, 64 and 128.
- The base-unit and cap-start pairs exist at /32, /64 and /512 only.
- The curves are **sampled** seed curves. Partial execution supports only the quantities whose cells are all complete.

### 13-5 Offsets, the screen and the references (review §6, §7)

- ε_R(h) is the **offset** associated with the seed, from the smallest registered seed (1e-06 d), at a fixed cap. It includes the growth
  ramp, the step phase and the terminal step. It is not an error and not an accuracy cost. "The finest startup" in §0–§11 means the
  smallest registered seed.
- **Φ_R = ε_R(/64) − ε_R(/32)**, the rule's contribution to the halving change, relative to the base-unit pair: Δ_R = Δ_base + Φ_R.
- **The screen of rule R:** at chunk 73, for both twins: |ε_R(/32)| ≤ θ, |ε_R(/64)| ≤ θ and |Φ_R| ≤ θ. Without Φ, offsets of +θ and
  −θ at the two caps pass, while the halving change carries 2θ of seed effect (review §7).
- **The sampled maximum** M(h) = max over the sampled seeds of |y(h, s) − y(h, 1e-06)|. It needs the complete curve. E(h) stays
  reported. E(h) > θ does not show that some seed is more than θ from the base unit (review §7: offsets −0.020, 0, +0.020 L).
- **When the reference is readable:** C_R(h) = |y(h, s_R) − y_ref| − |y(h, 1e-06) − y_ref| is reported, the excess absolute difference
  from the reference. ε is not C_R. The ordering check needs the complete curve. The spread u checks two fine-grid sensitivities. It
  is not an uncertainty bound and not an error bar.

### 13-6 The reading (replaces §6's table, its qualifiers and its labels)

θ = 0.032 L. Comparisons use unrounded values, and "≤" is inclusive. The states are read in this order:

| state | condition |
|---|---|
| **incomplete** | A-I or A-II fails; or a chunk-73 decision cell (§13-8) is not complete; or a control fails; or the premise fails (§13-7) |
| **keep the rule** | R0 is admissible, and R0 passes the screen |
| **change the rule** | not the row above, and an admissible rule R other than R0 passes the screen |
| **no admissible rule within θ** | none of the rows above |

- **Beside every state:** R0's admissibility (its stall, if any) and R0's screen result. "change the rule" carries its reason: "R0
  fails the screen", "R0 not admissible", or both. "no admissible rule within θ" carries R0's screen result.
- **The named rule** of "change the rule": the admissible rule that passes the screen with the fewest booked steps in stage A's /64
  chain (ties: the /32 chain, then the order R1, R2, R3). The booked-step count is a modeled proxy for cost, not a measured run time.
  The attempted steps are reported beside it. At chunk 73, R1's and R2's cells are equivalent (F2), so their screens are the same.
- **The seed qualifier** (on "keep" and "change", for the kept or named rule): **"within θ over the sampled seed curve"** when M(h) ≤ θ
  at chunk 73 at both caps and for both twins. Otherwise **"at the rule's predicted seeds"**: uniformity over the sampled curve is not
  established, and the reading depends on stage A's chain for that rule holding in the coupled run. The qualifier is unread when a
  chunk-73 curve is incomplete.
- **The reference label** (on "keep" and "change" alike): **"provisional (reference)"** when the chunk-73 reference of a twin is
  incomplete or not readable (u > θ/3); **"provisional (ordering)"** when it is readable and the ordering check fails at a cap for a
  twin; no label otherwise.
- **"chain conditional"** when any X cell has a failed solve: stage A's chains assume none.
- **Reported, always:** every ε_R, Φ_R and Δ_R; M and E; the cap-only changes; the base-unit sequences; u, C_R and the ordering check;
  the twin differences; chunk 74's descriptive responses (§13-3).
- **Scope:** every reading is local to chunks 73 and 74 and to the two archived input contexts. A passing screen supports a registered
  coupled confirmation. It does not show that M41′ makes halving a clean cap refinement in general: R0's /64 chain starts at the cap
  in 37 of 80 chunks, so chunks 73 and 74 cannot vouch for the others.

### 13-7 Completeness and the premise (review §8; adds to §4)

- **Stage A is bound to X's inputs.** A records the sha256 of each ledger, booked deck and booked log that it reads, and the driver's
  own sha256. X refuses to launch unless A's HEAD and run-path status equal B's and X's own.
- **The premise.** Every failure-free complete cell's step table equals stage A's clock for its seed, cap and stop (the printed values,
  within 1e-06 relative), and each equivalence pair of §4.3 is identical (the step table, and the end pressure exactly). If the premise
  fails, the state is **"incomplete (premise)"**. The model-based readings (admissibility and the rules' seeds) are then suspended,
  and the cells' numbers stay reported as numerical evidence.
- A failed solve followed by valid accepted steps keeps a cell complete (§4.2, predicate 7). The cell is marked, and the state carries
  "chain conditional" (§13-6).
- **The controls' meter:** `gates=True, booked=True`, with the twin's full ledger and the chunk's own index and booked name: k 73 and
  `c0073r2a0`, k 74 and `c0074r3a0`. The booked-log reconciliation (`logs.equal`) is reported; it gates nothing. Every other cell:
  `gates=False, booked=False`.
- **The responses:** each has its registered shape and finite values, and each m³ value is converted to L explicitly. ψ_far is 19 × 4
  and finite, or it is unread for that cell.

### 13-8 The order, and what a reading needs (review §12; replaces §2.3 and §4.4)

- **The order:** the four controls; then chunk 73: its decision cells, its references, then the rest of its curves; then chunk 74 in
  the same order. H32′ before H16′ in each group, and /32 before /64.
- **The decision cells** (per twin): at chunk 73, /32: 1, 16, 17, 108, 127; /64: 1, 8, 16, 54, 64. At chunk 74, /32: 1, 81, 121, 127,
  417, 651; /64: 1, 38, 41, 64, 326. That is the base unit, the cap and each rule's seed.
- **The state needs:** A-I and A-II; the chunk-73 decision cells of both twins; the four controls; the premise. **The seed qualifier
  needs** the complete chunk-73 curves. **The reference label needs** the chunk-73 references and the complete chunk-73 curves.
- Each unlaunched or incomplete cell keeps its reason in the stage record. X's JSON is written in every case.

### 13-9 What each reading supports (review §11; replaces §9's table)

| state | what it supports | next (Arik's call; each its own registration) |
|---|---|---|
| keep the rule | at chunk 73, in both archived contexts, M41′'s predicted seeds stay within θ of the smallest registered seed at /32 and /64, and its share of the halving change is within θ. With "within θ over the sampled seed curve", every sampled seed does too | K′ with M41′ unchanged, as the confirmation run. Its registration states stage A's /64 chain as its clock prediction and reads the actual seeds against it |
| change the rule, R0 fails the screen | M41′'s offset or Φ exceeds θ at chunk 73 for a twin; the named rule's do not | a candidate registration with the named rule: new /32 and /64 coupled runs (the rule changes the candidate), the full acceptance, then the tolerance check at the finest setting |
| change the rule, R0 not admissible only | M41′ passes the chunk-73 screen, but its chain is predicted to stall at /128; the named rule passes and completes | Arik's choice: the candidate registration with the named rule (as above); or K′ with M41′ unchanged at /64, with the /128 stall stated and a rule change required before any /128 run |
| no admissible rule within θ | no admissible registered rule meets the screen. This says nothing about other fractions or other startup treatments | a registration on the startup treatment or on a finer cap; K′ with M41′ unchanged stays Arik's explicit option, with the screen's result stated |
| any state with "provisional" | the offsets stand; the place of the smallest seed as the better startup is not established | the next step of the state with the label stated, or a reference refinement first (Arik's call) |
| incomplete | no reading | resolve the failure; keep the readable evidence apart |

- Chunk 74 enters no row. Its effect on the coupled exchange is not concluded.
- **The coupled follow-through** (§9) stays. Add: a departure of the coupled clock from stage A's chain invalidates only the
  confirmation of the chain premise. The coupled run stays subject to its own registered acceptance and comparisons.

### 13-10 The predictions (review §9; replaces P2 and P8; amends P4, P5, P7, P9, P10)

- **P1:** the first B record after the build (not the tests' intended failures before the code).
- **P2:** A-I and A-II pass against §13-1's corrected table (high). A reproducibility prediction: F3, F4 and §13-1 were read at
  registration.
- **P4:** one clause per registered cell (104). A missing or incomplete cell is unread, so P4 is a hit only when all 104 are readable
  hits. The 160 booked solves do not establish failure-free solves for new startup schedules.
- **P5:** at chunk 73, at both caps and for both twins, y is **non-increasing** in s over the sampled curve: y(s_(i+1)) ≤ y(s_i) for
  consecutive sampled seeds, ties allowed (moderate). Four clauses, each needing its complete curve. A strict decrease contradicts
  the equivalence pairs (108 and 127; 54 and 64).
- **P6:** unchanged, scored as inclusive intervals. Its /32 interval starts at 0.030 L, so it does not by itself put E above θ.
- **P7:** its clauses unchanged, on R's end water (now a supporting response). Its confidence becomes low: less starting pond does not
  bound the sensitivity of R's soil water or of the far pressures. The source, the boundary transfers and the whole start state matter.
- **P8 (replaced):** the state is "change the rule" (low–moderate); the named rule is R3 (low–moderate); R0 passes the screen, so the
  reason is "R0 not admissible" alone (low–moderate); the seed qualifier is "at the rule's predicted seeds" (moderate). Four clauses.
  Reasoning: stage A predicts R0 and R4 not admissible (§13-1). At chunk 73, R1's and R2's seeds start at the cap at both caps, and P9
  puts R2's /32 offset below −θ, so R1 and R2 fail the screen. R3's seeds (16 and 8) are close to R0's (17 and 16). If P9 hits, the
  sampled /32 curve has an offset beyond θ, so the qualifier is "at the rule's predicted seeds". These are reasons, not guarantees.
- **P9:** unchanged. It extrapolates the seed tendency that W4b-2x observed; it is not an established base-unit result.
- **P10:** unchanged. Its reasoning is heuristic: W4b-2m refined the seed and the cap together.
- **P11:** unchanged. It is the registered spread test, with no accuracy interpretation.
- **Scoring:** missing curves, invalid controls or an unread state make the dependent clauses unread. A readable miss stays a miss.

### 13-11 The tests (amended before the code; review §10)

U1–U9 keep their subjects. Their expected values come from the source reasoning above and from the review, not from the code under
test and not from the scratch models. Added:
- **U1:** TIME_EPSILON exactly; the strict dump boundaries (dt + TIME_EPSILON equal to print_dt; |dt − print_dt| equal to
  TIME_EPSILON); the dump index advancing (one dump per chunk); a terminal step below `MinStep` (4.3e-18 d); the error of a halving
  below its limit; a dump written up to 1e-9 d early by its printed time is accepted, and one beyond that is rejected.
- **U2:** H32′'s chunk-6 printed carry (40 base units, not 39); R1's one-step fallback and a last step shortened by a failed solve;
  the rung overrides (only rung 1 divides); retries that round to the same seed.
- **U3:** the corrected /128 expectations; chunk 62 accepted, then R0's chunk-63 stall; R4's chunk-0 stall; a model that passes A-I but
  uses the old near-miss predicate fails A-II.
- **U4:** the booked names per chunk (`c0073r2a0`, `c0074r3a0`) and the full ledger index (k 73 and 74); each twin's start and
  source; the exact floats; `MinStep` unchanged.
- **U5:** the new responses' shapes and units (ψ_far 19 × 4; m³ to L); a premise failure (a failure-free clock difference; an
  equivalence difference); a missing intermediate dump; a failed solve sets "chain conditional".
- **U6:** incomplete curves (M, E and the ordering unread); a reference that is unavailable and one that is not readable;
  opposite-signed offsets; ε against C_R; Φ_R at its boundary and at the adjacent floats.
- **U7:** R0 not admissible while it passes the screen (the reason); each label; review §7's envelope example (E > θ with M ≤ θ);
  cost ties; no admissible alternative.
- **U8:** the existing conduct tests; the stage record kept after an exception in staging, a launch or a meter; A's binding to X.
- **U9:** missing evidence against an explicit failure; P4 not vacuous; P5's ties; P8's four clauses.
- **Integration:** an ungated chunk-74 meter, given a ledger object that raises on any access, completes and returns no identity gate.
  A-III's reader against the archive (skipped when the archive is absent).

### 13-12 Conduct and provenance (review §12)

- **Per launch,** the executable's path and sha256 (the launcher's `run` script and the `parflow` binary) are checked against W4b-2x's
  X record (`W4b2x_X.json`), not only recorded. A mismatch refuses the launch.
- The deadline is read again just before each launch, after the power and provenance reads (W4b-2x's corrected order).
- The costs stay: 104 cells, about 10,316 accepted steps by the clock, about 6.6 GB (review §12).
