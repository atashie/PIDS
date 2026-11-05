# W4b-2x pre-registration — the crossed chunk-73 test (start state × seed × forcing)

**Date:** 2026-11-04, registered before any build or run.

**Parent:** the W4b-2m record (`validation/sanity/W4b-2m_candidate_tolerance__2026-11-03.md`), §8.4–§8.5, and Codex's review of the
landed W4b-2m package (`validation/sanity/W4b-2m_critical_review__2026-11-04.md`, untracked), §5 and §8. The W4b-2m prereg's §5 row
for W "mixed" asks for a registration on the host step at the rain-off transient before K′. This is that registration.

**Registered on Arik's** "register the crossed test" (2026-11-04). The build waits for Arik's call: build as registered, or a Codex
prereg review first. **[2026-11-04: Arik chose the Codex review, then "amend the prereg as codex recommends" (§9).]**

**Status:** FINAL when committed. Deviations go in §8 before the affected gate or reading is evaluated. **Amended 2026-11-04
before the build on the Codex review of the registration** (`validation/sanity/W4b-2x_prereg_critical_review__2026-11-04.md`,
untracked; §9). Where §9 and §0–§7 differ, §9 governs.

**Landed 2026-11-05** (`validation/sanity/W4b-2x_crossed_chunk73__2026-11-05.md`), all launches on AC power, no deviation
beyond §8-1. Both caps complete, all four identity controls hold. C32 and C64 both read **seed-led**: E_I is 0.9986 of G at C32
(+0.0372291 of 0.0372814 L) and 0.9956 at C64 (+0.0120332 of 0.0120866 L); |E_S| and |E_F| ≤ 1.2e-04 L; every interaction
< 5e-08 L. P1–P8 all hit.

**Review integrated 2026-11-05** (record §9; `validation/sanity/W4b-2x_critical_review__2026-11-05.md`, untracked): accept with
corrections, both readings and all eight hits kept. Tests U10–U15 (`e8ba96c`), code `b516f89` (the launch deadline read just before
each launch; P1 unread without a pass flag; `--stage review`). The carry audit: H32′'s seed is at the cap in 3 of 80 chunks, H16′'s in
64; in chunk 74 the roles reverse. This registration is not changed.

**Label.** W4b-2x ("the crossed test").

**The question.** At equal host MaxStep, H16′'s and H32′'s chunk 73 leave different sump ponds at the chunk's end. At MaxStep
0.000127 d the replays leave 0.3996 L (H16′'s start) and 0.4369 L (H32′'s start), a gap of 0.0373 L. The two replays differ in
three inputs:
- **S, the start state:** the pressure field at the end of chunk 72 (`c0072r2a0.out.press.00001.pfb`);
- **F, the forcing:** the booked source field of chunk 73 (`src0073r2.pfb`), which carries the coupled exchange;
- **I, the seed:** the deck's `InitialStep`, which M41′ sets from chunk 72's last accepted step.

This package crosses the three inputs at two levels each and reads which input carries the gap. It does this at two caps: MaxStep
0.000127 d (C32, H32′'s cap) and 6.35e-05 d (C64, K′'s cap). **[§9-2: C64 is half the archived C32 cap, not K′'s cap, which
rounds to 6.4e-05 d.]**

| factor | level 16 | level 32 |
|---|---|---|
| S | H16′'s start pressure | H32′'s start pressure |
| F | H16′'s source field | H32′'s source field |
| I | H16′'s seed, scaled with the cap: 0.0001025 d at C32, 5.125e-05 d at C64 | H32′'s seed, scaled: 1.7e-05 d at C32, 8.5e-06 d at C64 |

Each cap has 2 × 2 × 2 = 8 cells, so the package has 16 replays. A cell is named by its levels, for example S32F16I32. The seed
levels keep each twin's ratio of seed to cap (0.807 for H16′, 0.134 for H32′). So S16F16I16 and S32F32I32 are W4b-2m replays at
each cap, and they serve as identity controls.

**One change per factor.** Every cell is a frozen replay of chunk 73, metered. Only the two files and the two step keys vary. The
tolerance, the growth factor, the minimum step, the stop time, the solver settings and every other input stay as archived.

**Archive:** `~/parflow-runs/w4b2x/` (fresh). Read only: `~/parflow-runs/w4b2k/` (H16′'s and H32′'s run directories, ledgers and
decks) and `~/parflow-runs/w4b2m/` (the W replays `W32/` and `W16/`, `W4b2m_W.json`, `W4b2m_review.json`).

Units: volumes in L; times in d unless marked s. Level labels 16 and 32 name the twin a value comes from, not a cap.

**Not in this package:** K′; any coupled run; any change to the seed rule (M41′) or to any construction; a third level of any
factor; a cap finer than C64; any reading at 0.292 d or of any OBS item; any extrapolation used as a result.

## 0. Facts read at registration (NOT predictions)

- **F1. The run path is unchanged since W4b-2m ran.** `git diff f33144b` is empty on the shared run path (`network/pids_network/`,
  `w4b_ladder.py`, `w4b2h.py`, `w4b2i.py`, `w4b2j.py`, `w4b2k.py`, `w4b2q.py`, `w4b2r.py`, `w4b2s.py`, `w4b2v.py`, `pf_logs.py`). In
  `w4b2m.py` only readers changed at `6155096` (the review integration), among them `_w_meter`, which now reads a missing end state
  as no pond.
- **F2. The two decks differ only in the two step keys.** H16′'s and H32′'s booked chunk-73 decks (`c0073r2a0.pfidb`) differ in
  `TimeStep.InitialStep` (0.000205 against 1.7e-05) and `TimeStep.MaxStep` (0.000254 against 0.000127), and in no other key. Both
  name the same input files. The six fixed inputs (`fbx`, `fby`, `fbz`, `manning`, `slope_x`, `slope_y`) are byte-identical in the
  two twins. The start pressure and the source field differ.
- **F3. Where the start states differ** (W4b-2m review diagnostics, `W4b2m_review.json`, with this registration's reading):
  - 7,081 of 11,520 cells differ. The largest difference, 0.181 m, is at layer 39 in dry soil (pressure about −125.6 m). Only 433
    cells differ by more than 1 mm, all in layers 39–42 and 46.
  - In the meter region R (95 cells), the largest difference is 0.004 m. R's storage differs by −0.000016 L and its sump pond by
    −0.00011 L (H32′ − H16′).
  - The domain storage differs by +0.0567 L.
- **F4. Where the sources differ:** 171 cells, 19 of them in R, all in layers 43–47. The booked source over the chunk differs by
  +0.00020 L (H32′ − H16′).
- **F5. How the seed acts.** ParFlow multiplies the seed by the growth factor (1.3) and clamps the step to MaxStep before the first
  step. At level I16 the first step is the cap at both caps (W4b-2m's W16 s=2 and s=4). At level I32 the first steps are 2.21e-05 d
  (C32) and 1.105e-05 d (C64), then grow by 1.3 per step until the cap.
- **F6. The identity values** (`W4b2m_W.json`): at C32, S32F32I32 is W4b-2m's W32 s=1 (0.436900235085456 L, H32′'s booked chunk)
  and S16F16I16 is W16 s=2 (0.399618797667704 L). At C64 they are W32 s=2 (0.452896495166885 L) and W16 s=4
  (0.440809935244364 L). So G is 0.0372814 L at C32 and 0.0120866 L at C64.
- **F7. The carried step** (W4b-2m record §8.4). M41′'s seed is the previous chunk's last accepted step, clamped to the cap. Chunk 72's
  last step is shortened to land on the chunk's end: 1.74e-05 d in H32′ and 2.050766e-04 d in H16′.
- **F8. The replays dump every step.** `replay_db` sets `DumpInterval` −1, so each replay writes the pressure and saturation after every
  accepted step; `press.00000` equals the start file. W4b-2m's chunk-73 replays took 0.97–1.62 s each at these caps.

## 1. Stages and order

B → X (the 16 replays, C32 then C64, one process) → EX (the readings, archive only) → summary → the record.

- Each replay directory is fresh, and a JSON once written is not rewritten.
- `pmset -g batt` is read before every launch: B and X. A launch on battery needs `--battery-deviation` naming its W4b-2x §8 entry,
  logged before the launch.
- A launcher check outside a stage, if any, keeps a small result record (power, command, duration, return code, process check).

## 2. The replays, the driver and B

- **A cell's deck** is `replay_db(D_I, 1, sd)`. D_I is the archived booked chunk-73 deck of the seed twin (H16′'s for I16, H32′'s for
  I32). sd brings that twin's MaxStep to the cap: for H16′, 2 at C32 and 4 at C64; for H32′, 1 at C32 and 2 at C64. By F2, every
  cell deck at a cap then has the same MaxStep, and its seed is the seed twin's seed divided by sd.
- **A cell's inputs:** the start pressure file copied from the S twin, the source file from the F twin, and the six fixed inputs
  (identical in both twins, F2). Each copy keeps its `.dist` file. The file names stay as the deck names them.
- **The launch:** W4b-2k's bounded launcher (`run_replay_bounded`: its own process group, killed as a group), each child capped at
  min(600 s, the time left of X's 10-min deadline). The clock is read just before each launch and after each meter.
- **The meter:** W4b-2k's `_meter_chunk` on every cell (the norm gate on every step), with the end quantities. M-I1 and M-I2 against
  H32′'s archive run on C32's S32F32I32 only.
- **The driver** `parflow/cases/w4b2x.py` reuses W4b-2q's, W4b-2k's and W4b-2m's construction, launcher, meter and readers by import,
  unchanged. Its own code: the cell construction, the deck and input gates, the identity controls, the effects, the reading, the
  reported quantities and the scoring.
- **The tests** `network/tests/test_w4b2x.py` are written before the code, and each fails before it:
  - **U1** the cells: 8 per cap with the registered levels; each deck is `replay_db(D_I, 1, sd)` with the registered sd; the start
    file from S, the source from F; nothing else changes; fresh directories;
  - **U2** the deck and input gates: pass on a correct cell; fail on a wrong seed, a wrong cap, an extra or changed key, a changed
    tolerance, a start or source file from the wrong twin, a fixed input that differs;
  - **U3** the identity controls: each native corner against its W4b-2m replay (deck, inputs, step table, end pressure exact, pond
    within 1e-9 L), and M-I1 at C32's S32F32I32; each failure case;
  - **U4** the effects: the seven contrasts on synthetic cells, and G = E_S + E_F + E_I + E_SFI;
  - **U5** the reading in each state, at the 2/3 and 1/3 boundaries, with the sign rule;
  - **U6** the order and the power gate: no X without B; no EX without X; a battery launch refused without a deviation; `main`
    forwarding the deviation; the provenance;
  - **U7** X's deadline (read before each launch and after each meter) and the process-group kill on a fake child;
  - **U8** the reported quantities: the drain-down from the per-step dumps, its interpolation at the common times, the first
    accepted step, the C64-to-C32 ratios;
  - **U9** the scoring, clause by clause (W4b-2k §9-6).
- **B** runs `test_w4b2x.py`, `test_w4b2m.py`, `test_w4b2k.py`, `test_w4b2h.py` and `test_w4b2j.py`. If the build changes shared code,
  B also runs the network and cases suites, and a deviation is logged before any run.

## 3. Gates and readings

### 3.1 The deck and input gates (every cell)

- **The deck** equals `replay_db(D_I, 1, sd)` exactly as a key set, with `MaxStep` equal to the cap and `ResidualTol` unchanged.
- **The inputs:** the staged start file's sha256 equals the S twin's archived file; the source file's equals the F twin's; each fixed
  input's equals both twins'. No other file is staged.

A cell that fails a gate is "incomplete (D)".

### 3.2 Completeness and the identity controls

- **A cell is complete** when its deck and input gates pass, its run reaches the stop time (return code 0, not capped), its meter
  runs, the norm gate passes on every step, and its end sump pond (Σ R_pond, `_w_meter`) is finite.
- **The identity controls** are the four native corners (F6). Each must equal its W4b-2m replay: the same deck keys and input files,
  the same step table, the same end pressure array (exactly), and the same end sump pond within 1e-9 L. At C32, S32F32I32 must also
  pass M-I1 and M-I2 against H32′'s archive. The changed cells have no identity requirement.
- **A cap is complete** when its 8 cells are complete and its two identity controls hold.

### 3.3 The effects (per cap)

y is a cell's end sump pond (L). Each level is coded x = +1 for 32 and −1 for 16. With the sums over a cap's 8 cells:
- the main effects E_S = ¼ Σ x_S y, E_F = ¼ Σ x_F y, E_I = ¼ Σ x_I y;
- the interactions E_SF = ¼ Σ x_S x_F y, E_SI = ¼ Σ x_S x_I y, E_FI = ¼ Σ x_F x_I y, E_SFI = ¼ Σ x_S x_F x_I y;
- the gap G = y(S32F32I32) − y(S16F16I16), which equals E_S + E_F + E_I + E_SFI. The two-way interactions cancel in G. The equality is
  checked within 1e-12 L.

These are finite differences between the two archived levels. They are not derivatives, and they do not extend to other levels.

### 3.4 The reading (registered at C32; reported by the same rule at C64)

Let g = |G|. The states are read in this order:

| state | condition |
|---|---|
| **incomplete** | the cap is not complete (§3.2) |
| **no gap** | complete, and g < 1e-6 L |
| **seed-led**, **start-led** or **forcing-led** | complete; that factor's main effect has G's sign and magnitude ≥ (2/3) g; each other main effect and each of the four interactions has magnitude ≤ (1/3) g |
| **interacting** | complete, and some interaction has magnitude > (1/3) g |
| **shared** | complete, and none of the rows above holds |

At most one factor can lead. The thresholds are chosen screens, not error bounds.

### 3.5 Reported (they gate nothing)

- Per cell: the seed, the MaxStep, the first accepted step, the number of steps and the step table, the end sump pond, the rowwise
  pond and storage at the end, the meter's domain balance (`resid_ss_meter`, the cell closures), the norm gate's summary, and the end
  pressure's difference from the cap's S32F32I32 cell (cells that differ, largest |Δp|).
- Per start state: the rowwise pond and storage at the start.
- **The drain-down:** the sump pond after every accepted step, with its time. For each main-effect contrast, the difference of the
  level means at t = 0.0005, 0.001, 0.002, 0.003 and 0.004066 d, interpolated linearly between steps (descriptive).
- Per cap: the seven effects, G, and each effect's share of G. Across caps: each effect at C64 divided by its value at C32.
- No path decomposition (one factor at a time) is reported, because its result depends on the order.

### 3.6 The package reading

One line per cap: its state, G and the three main effects.

### 3.7 Predictions (registered; separate from the readings)

- **P1.** B passes on its first reading (high).
- **P2.** All four identity controls hold (high).
- **P3.** C32 reads "seed-led" (moderate). Reasoning: the equal-cap gap shrinks about threefold per halving (0.037, 0.012, 0.003 L),
  as a step-resolution effect would. W4b-2m's H16′-start ladder responds to halving 2.6 times more than the H32′-start ladder (0.041
  against 0.016 L), which fits its large first steps. Near the sumps the start states are almost equal (F3).
- **P4.** E_I at C32 is in [+0.020, +0.040] L (moderate).
- **P5.** At C32, |E_S| ≤ 0.008 L and |E_F| ≤ 0.002 L (moderate). Reasoning: F3 and F4.
- **P6.** At C32, every interaction has magnitude ≤ 0.006 L (low–moderate).
- **P7.** C64 reads "seed-led" (low–moderate).
- **P8.** |E_I at C64| / |E_I at C32| is in [0.2, 0.6] (low–moderate). Reasoning: G fell to 0.32 of its C32 value at C64.

**Scoring** (W4b-2k §9-6): each prediction is a set of clauses (hit, miss, unread). A prediction is a miss if a clause is a readable
miss, and a hit if every clause is a readable hit; otherwise it is not scoreable. A miss stays a miss.

## 4. Costs, caps, conduct

- **Estimates, not promises:** B ≈ 4 min; X ≈ 1 min (16 replays at 1–2 s, plus meters); EX < 1 min.
- **Caps** (process durations): X 10 min in total; each child ≤ min(600 s, the time left). A replay that a cap stops is incomplete
  evidence, not a numerical result.
- **Conduct:** `pmset -g batt` before and after every launch, stored; the provenance at every launch (git HEAD, the run path's status,
  the executable's sha256, the Python, NumPy and pftools versions, the thread variables); calendar times and process durations apart;
  fresh directories; a JSON once written is not rewritten; nothing is pushed.

## 5. What comes out, and the decisions it feeds (each Arik's call)

| C32 reading | what it supports | next (each its own registration) |
|---|---|---|
| seed-led | at equal cap, the seed of chunk 73 carries the H16′–H32′ difference in the post-rain pond. M41′ takes that seed from chunk 72's shortened last step (F7), so the 0.292 d host′ exceedance carries a startup effect of the chunk schedule | a registration on the seed rule (for example, the seed from the last full step, or at the cap); or K′ with its chunk-73 seed read and the 0.292 d items reported without a scored expectation |
| start-led | the difference comes with the accumulated start state, not the local step; local replays cannot separate it further | K′, the joint coupled test, with the 0.292 d items reported |
| forcing-led | the coupled exchange's source field carries it | a registration on the network and radial exchange at the transient |
| interacting or shared | no single input carries it; the factorial stands as the description | K′ with the 0.292 d items reported, no scored expectation there |
| no gap or incomplete | nothing | as its cause |

C64's reading and the C64-to-C32 ratios show whether each effect shrinks with the cap. They inform K′'s registration. They are not
K′'s expectation: any expectation there states its observable, sign, interval and assumptions in its own registration.

## 6. Not done here

K′; any coupled run; a change to M41′ or any construction; a third level or a finer cap; any OBS reading; a re-reading of any
earlier gate, reading or prediction.

## 7. Open questions this registration does not answer

- Why a finer step leaves more pond at the end of chunk 73.
- Whether the coupled feedback (a new exchange from the changed pond) changes the effects. The replays hold the forcing fixed.
- Whether chunks other than 73 carry a similar seed effect.
- Whether a seed rule change would alter the readings at other times.

## 8. Deviations

**8-1. Build readings of unstated numbers and terms (logged 2026-11-05 during the build, before B and before any run).** The amended
registration names these checks but gives no number or exact rule. The driver (`parflow/cases/w4b2x.py`) reads them as follows. No
gate is relaxed, and nothing here has been read on a crossed cell.
- **(a) The source reconciliation** (§9-4 item 6) is a gate: the meter's `dt_vs_evaptranssum` ≤ 1e-12 (relative). This is the
  relative tolerance of M-I1's dump sums (`TOL_SUMS`). All eight W4b-2m replays read 2.2e-16.
- **(b) "The reconstructed step clock reaches the stop time"** (§9-8 predicate 4): the clock reconstructs every step (`seq_ok`), and
  its last time is ≥ the deck's stop time − 1e-9 d. This is the tolerance of `pf_logs.phase_complete`, the launcher's completion rule.
- **(c) "A sump cell that dries out"** (§9-3, reported): a row whose sump pond is positive at frame 0 and exactly 0 at a later frame.
  The first such frame is reported.
- **(d) "The rowwise imposed removal"** (§9-3, reported): the staged source field on the row's sump top cell × dx dy dz_nom × the
  chunk's duration (the meter's evaptranssum convention), read from the cell's directory. On the native corners this reproduces
  −9.891864 L (H16′) and −9.891753 L (H32′), §9's figures.
- **(e) "M-I1 and M-I2 pass"** at C32's S32F32I32 (§3.2, P2): each gate's `pass_`. M-I1's exactness is reported beside it. The
  corner's end pressure is also checked exactly against W32 s=1's final dump (§3.2).
- **(f) Power during X:** if a replay launch finds the Mac on battery and no `--battery-deviation` was given, that cell is not
  launched and no later cell launches. Those cells read incomplete, with the reason "power".
- **(g) The common drain-down times** are §3.5's five (0.0005 to 0.004066 d). Frame 0 enters each cell's interpolation (§9-7), not the
  list of contrast times.

## 9. Amendments before the build (the Codex prereg review, 2026-11-04)

Codex reviewed this registration at `6f1ded3` (`validation/sanity/W4b-2x_prereg_critical_review__2026-11-04.md`, untracked). Its
recommendation: "amend before building; retain the 16-cell factorial design." It confirms F1–F8 with the qualifications in §9-1, and
it finds no crossed result read in advance. Arik's call: "amend the prereg as codex recommends" (2026-11-04).

**Unchanged:** the 16 cells and their levels (the seeds, the two caps 0.000127 and 6.35e-05 d, the files); the deck construction
`replay_db(D_I, 1, sd)`; the primary response (the end sump pond); the seven contrasts and G = E_S + E_F + E_I + E_SFI; the 2/3 and
1/3 thresholds; the identity controls and their tolerances; the numbers of P1–P8; no coupled run.

**Reproduced before this amendment** (read only, in memory; scratch scripts, not committed):
- `rnd(0.004066/64)` is 6.4e-05 d and `rnd(0.004066/32)` is 0.000127 d (`parflow_host.py:73`).
- In each twin, the source over the 19 sump top cells integrates over the chunk to exactly minus that twin's starting sump pond:
  −9.891864 L (H16′) and −9.891753 L (H32′). The rest of the field integrates to +3.920874 and +3.920962 L. The source difference is
  +0.000111 L (the pond-removal part) and +0.000087 L (the rest), with an L1 volume of 0.000219 L.
- In S32F16, each sump cell's starting pond plus its imposed removal ranges from −7.8e-06 to −3.7e-06 L, in total −0.000111 L.
- `_meter_chunk` computes `tables_equal` against `src_dir` whatever `gates` and `booked` are; with `gates` it reads the reference's
  dump 1 as its end state (`w4b2k.py:450-468`). `_w_meter` turns the gates on whenever s = 1 (`w4b2m.py:147`).

### 9-1 The facts, corrected (review §1)

- **F1:** "reads a missing end state as no pond" means unread (null), not 0 L.
- **F3:** layer numbers are zero-based (layer 47 is the top).
- **F4:** the source field has two parts: the removal of the twin's own starting sump pond (on the 19 sump top cells), and the
  subsurface exchange (the rest). Its difference is +0.000111 L and +0.000087 L in these two parts.
- **F5:** the growth and clamp rule sets the first **proposed** step. A failed solve could reduce it, so the first **accepted** step is
  read, not assumed.
- **F7:** after the clamp, the coupled builder rounds the seed to the base unit (1e-6 d) before it writes the deck. So the archived
  seeds are 0.000205 d (from the carried 0.0002050766 d) and 1.7e-05 d (from 1.74e-05 d).

### 9-2 What the factors are (review §2)

- **I is the archived seed scaled with the cap.** At a fixed cap it changes only `InitialStep`, a clean intervention. It decomposes
  W4b-2m's observed equal-cap gap, keeping its identity controls. It is **not** a test of M41′'s seed rule.
- **At C32, I16 is equivalent to starting at the cap** (any seed ≥ cap/1.3 gives the same first proposed step). So C32 contrasts
  starting at the cap with growing from the rounded shortened-remainder seed.
- **C64 is half the archived C32 cap**, not K′'s cap. K′'s coupled cap would be `rnd(0.004066/64)` = 6.4e-05 d. With each twin's
  archived carry held fixed, M41′ would give seeds of 6.4e-05 d (from H16′'s) and 1.7e-05 d (from H32′'s) at that cap, not this
  package's 5.125e-05 and 8.5e-06 d. Those counterfactual seeds are not predictions of K′'s carries.
- A seed-rule intervention is a separate registration. It would compare the rounded carried-remainder seed with a stated
  alternative (for example the cap, or the last full step) at the actual rounded coupled cap.

### 9-3 Crossing S and F (review §3)

- A crossed cell is an intervention on archived inputs, not a self-consistent alternative coupled chunk. The pond removal in F
  belongs to F's twin, so S32F16 removes about 0.00011 L more than S32's starting pond, and S16F32 about as much less. Recomputing F
  from S would destroy the crossing, so F is not recomputed.
- **F is the whole archived source field:** the pond removal and the subsurface exchange together. "Forcing-led" does not mean
  network-led or radial-exchange-led.
- **Reported per cell:** the rowwise imposed removal minus the starting pond, and any sump cell that dries out (pond zero at some
  step).
- Crossed cells are not gated against the coupled drain policy or the ledger.
- No other chunk-start state escapes the design. ParFlow computes the saturation from the pressure (`solver_richards.c:1418`). Both
  decks have `StartTime` 0, `StartCount` 0, `StopTime` 0.004066 and one rank. The pond is the positive top pressure.

### 9-4 The construction and the input manifest (review §4)

For every cell, before its launch:
1. A manifest: the deck and exactly the eight named PFB inputs, each with its `.dist`. "No other file is staged" means this
   manifest before the launch.
2. Each input's sha256 equals an independently selected reference: the S twin's start file, the F twin's source file, and the fixed
   inputs of both twins.
3. A cell that fails a manifest or hash check is not launched, and it reads "incomplete (D)".

After its run:
4. `press.00000` equals the selected S array exactly.
5. The start and end arrays have the domain's shape and are finite; the 19 row quantities are present and finite.
6. The applied source is reconciled with the staged F field and the step durations (the meter's `dt_vs_evaptranssum`).

The deck is built as `replay_db(D_I, 1, sd)[0]` (the function returns the deck and its changes) and written with `write_db`.

### 9-5 The adapter contract (review §5)

- The crossed inputs are staged explicitly from the two twins. `replay_db` and `write_db` are reused; `stage_replay` and `w_set` are
  not, because each stages from one directory.
- `_meter_chunk` runs with `gates=True` only for C32's S32F32I32, against H32′'s archive, as W4b-2m's W32 s=1. Every other cell runs
  with `gates=False, booked=False`. `_w_meter` is not used, because it ties the gates to s = 1.
- The inherited `tables_equal` (against the original twin) is descriptive only. It is expected to be false in the changed cells.
- The four corner identities are this package's own check against each W4b-2m replay: its final dump index (not dump 1) and its
  own step table.
- The record keeps each cell's step table and the meter arrays the reporting needs.
- Shared helpers are not modified to hide these differences.

### 9-6 The reading (review §6; §3.4's wording amended, its rule unchanged)

- **"X-led"** means average main-effect leadership under this screen. It does not mean that X has the same effect in every corner.
- **Reported beside the state:**
  - each factor's four conditional effects (its change at each fixed level of the other two), with any sign reversal;
  - the four terms that sum to G (E_S, E_F, E_I, E_SFI), apart from the three two-way interactions;
  - the signed shares, which can be negative or above 1.
- **"No gap" is renamed "no diagonal gap".** It is a chosen numerical screen, not a statement that nothing responds. Here the identity
  controls fix G near 0.0372814 L (C32) and 0.0120866 L (C64), so this state signals a provenance problem if it occurs.
- **"Interacting"** means that some interaction in the response surface exceeds g/3. A two-way interaction can do so while it adds
  nothing to G. **"Shared"** is the residual state; it can include cancellation and opposing effects.
- **Boundaries:** the rule is evaluated on unrounded values, with "≥ (2/3) g" and "≤ (1/3) g" inclusive as registered. The tests
  check values exactly at and one float either side of each boundary.

### 9-7 The responses and the reporting (review §7)

- The primary response stays the total sump pond at elapsed time 0.004066 d (the chunk's end). The rowwise and trajectory reports
  qualify its interpretation; they do not replace it.
- **The drain-down:** times are elapsed from the replay's zero; the absolute coupled time (0.249984 d at the start) is reported
  apart. Frame 0 is included. Each cell's pond is interpolated onto the common times first, then the contrasts are formed. The
  accepted times must be strictly increasing and complete; a common time outside a cell's bracket is unread, never extrapolated.
- **Rowwise:** the endpoint contrasts per row, and any row whose contrast has the opposite sign to the total.
- **Across caps:** the C64 values describe the combined cap and seed scaling of this design, not a cap-only sensitivity or
  convergence. The signed ratio of each effect (C64 over C32) is reported apart from P8's magnitude ratio. A ratio is unread when its
  denominator is below 1e-9 L in magnitude. A ratio near zero from cancellation or a sign change is reported as such, not as an
  improvement.

### 9-8 Completeness, fail closed (review §8; §3.2 made explicit)

**A cell is complete** only when every predicate below holds; a missing piece of evidence makes it incomplete, with its reason:
1. its factor tuple is one of the 16 expected, and no other record has the same tuple;
2. the manifest, hash and deck gates pass (§3.1, §9-4);
3. the child returned 0 and was not capped;
4. the reconstructed step clock reaches the stop time (0.004066 d) and the dumps cover every accepted step, 0 to N;
5. the meter ran without an exception;
6. the norm gate passes (mapped histories, clock, coverage, finite norms, the L2 reconstruction and the stopping max norm). Failed
   attempts followed by valid accepted steps are allowed, and they stay visible in the record;
7. the end sump pond and the 19 row quantities are present and finite;
8. the cell launched before the deadline.

**A cap is complete** when its 8 distinct cells are complete and its two identity controls hold. If an identity control fails, the
cap is incomplete and nothing in it is attributed; the cause is diagnosed, and "exact" is not relaxed.

**The deadline** is a launch deadline, not a hard stage cap: no cell launches after 10 min from X's start; each child is capped at
min(600 s, the time left); the clock is read before each launch and after each meter. The meter runs in process (about 1 s per
cell) and is not hard-bounded. C32 runs before C64. If C64 meets the deadline, C32's complete evidence stands and C64 is incomplete.
X's JSON is written in every case.

The meter and the norm gate establish the numerical consistency of these prescribed-input solves. They do not establish coupled
admissibility or solution accuracy, and no coupled acceptance suite applies.

### 9-9 The predictions' scoring (review §9; §3.7's scoring made explicit)

- **P1** reads the first B record after the build (not the tests' intended failures before the code).
- **P2** has one clause per identity control and per check (deck, inputs, step table, end pressure, pond; M-I1 and M-I2 at C32's
  S32F32I32).
- **P3** needs a complete C32; **P7** a complete C64.
- **P4–P6** need valid effects at C32. P5 has two clauses (E_S, E_F); P6 has four (E_SF, E_SI, E_FI, E_SFI).
- **P8** needs valid effects at both caps and a denominator of at least 1e-9 L.
- Missing or invalid evidence makes a clause unread, never a miss or a zero. A readable miss stays a miss when another clause is
  unread.
- **The reasoning given for P3, P5 and P8 is heuristic**, not a bound:
  - The shrinking diagonal gap combines S, F, I and their interactions, so it does not single out the seed.
  - The small R differences do not bound the S effect.
  - The small source totals do not bound a nonlinear F effect.
  - P8 uses G's ratio for the unknown ratio of E_I.
- P2 is a reproducibility prediction for archived controls, not a new scientific test.

### 9-10 What each reading supports (review §10; replaces §5's table)

| C32 reading | what it supports | next (each its own registration; Arik's call) |
|---|---|---|
| seed-led | the scaled seed leads, on average, under the endpoint screen for the frozen chunk-73 gap at equal cap. It does **not** show a startup effect in the 0.292 d coupled exceedance: the replays do not recompute the exchange, chunk 74's dry-out, the delivery or the later trench state | inspect the conditional effects and the drain-down first; then a seed-rule comparison if changing M41′ is the aim, or K′ with the rule unchanged, its actual seed and clock reported, and no scored 0.292 d expectation drawn from this test |
| start-led | the full start pressure field leads under the screen. This does not identify which earlier process made that state, and it does not exclude a local seed sensitivity | K′ as the joint coupled test; a spatial or state-localization probe is a separate option |
| forcing-led | the whole archived source field leads | first separate the pond removal from the subsurface exchange, before any network or radial follow-up |
| interacting or shared | no factor meets the average-leadership screen, or a response-surface interaction exceeds g/3. This does not show that no single mechanism matters | examine the conditional effects and any cancellation before choosing a follow-up |
| no diagonal gap | a generic state, effectively excluded here by the identity controls | investigate the provenance |
| incomplete | no attribution | resolve the specific failure; keep the readable evidence apart |

**The order stays:** this amended local test → its archive reading → a separately registered next experiment or K′. M41′ is not
changed before a K′ meant to confirm the existing candidate. Before K′ is used as a qualified setting, a tolerance check at the
finest setting is registered (the W4b-2m record §8.5).

### 9-11 The tests (amended before the code; review §11)

The tests check the contracts above, not only agreement between the code and its own helpers. U1–U9 keep their subjects and add:
- **U1 construction:** expected seeds and caps given independently (not computed by the code under test); all 16 cells distinct;
  missing, duplicate, mislabelled and extra cells; a wrong `.dist`; an unexpected file name in the deck; a crossed-only S/F swap; no
  launch after a failed input gate.
- **U3 identity:** the W reference's end selected by its final dump index, not `00001`; the corner mapping given independently; M-I1
  and M-I2 failure cases; one control failing makes its cap incomplete.
- **New: meter integration** (in U3): a crossed I32 cell at C32 does not get the s = 1 identity gates; the expected inequality of
  `tables_equal` does not fail a crossed cell; the source is read from the staged directory; the ledger rows do not validate changed
  cells.
- **New: completeness** (in U2 or U8): return code 0 without stop-time coverage; a missing start, end or intermediate dump; a wrong
  row shape; null, NaN or infinite quantities; a failed history mapping, clock or norm rebuild; a meter exception after a successful
  child.
- **U4–U5 reading:** two-way interactions that cancel in G; a negative G; opposing main effects; a tiny or zero G with large effects;
  a conditional sign reversal under a leading average; the exact thresholds and the adjacent floats.
- **U8–U9 reporting and scoring:** the elapsed-time alignment; a common time without a bracket; the exact endpoint; a zero or
  near-zero ratio denominator; a sign reversal across caps; partial prediction evidence; a miss that persists beside an unread
  clause.
- **U6–U7 conduct and deadline:** power read for each replay launch; the child's effective environment recorded; staging, meters and
  exceptions consume the same deadline; a C64 deadline does not erase valid C32 evidence; the process-group kill shown on a
  descendant (a grandchild process), not only the shell parent.

### 9-12 Conduct, provenance and costs (review §12)

- **Per replay launch:** `pmset -g batt` before and after; the resolved command; the executable's path and sha256 (resolved as the
  launcher resolves it, with `PARFLOW_DIR` defaulted); the child's effective thread environment (`OMP_NUM_THREADS=1`); the
  factor-to-file manifest with the reference hashes; the build revision; calendar timestamps and monotonic durations apart.
- **B is bound to the launched code:** X refuses to launch unless git HEAD and the run path's status equal B's record.
- Partial, failed or deadline evidence is saved without overwriting earlier records.
- **Disk:** the per-step dumps take about 0.5 GB for the 16 cells (W16/s2 is about 21 MB, W32/s2 about 41 MB).
- The estimates in §4 stand: B ≈ 4 min, X ≈ 1 min, EX < 1 min.
