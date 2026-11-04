# W4b-2x pre-registration — the crossed chunk-73 test (start state × seed × forcing)

**Date:** 2026-11-04, registered before any build or run.

**Parent:** the W4b-2m record (`validation/sanity/W4b-2m_candidate_tolerance__2026-11-03.md`), §8.4–§8.5, and Codex's review of the
landed W4b-2m package (`validation/sanity/W4b-2m_critical_review__2026-11-04.md`, untracked), §5 and §8. The W4b-2m prereg's §5 row
for W "mixed" asks for a registration on the host step at the rain-off transient before K′. This is that registration.

**Registered on Arik's** "register the crossed test" (2026-11-04). The build waits for Arik's call: build as registered, or a Codex
prereg review first.

**Status:** FINAL when committed. Deviations go in §8 before the affected gate or reading is evaluated.

**Label.** W4b-2x ("the crossed test").

**The question.** At equal host MaxStep, H16′'s and H32′'s chunk 73 leave different sump ponds at the chunk's end. At MaxStep
0.000127 d the replays leave 0.3996 L (H16′'s start) and 0.4369 L (H32′'s start), a gap of 0.0373 L. The two replays differ in
three inputs:
- **S, the start state:** the pressure field at the end of chunk 72 (`c0072r2a0.out.press.00001.pfb`);
- **F, the forcing:** the booked source field of chunk 73 (`src0073r2.pfb`), which carries the coupled exchange;
- **I, the seed:** the deck's `InitialStep`, which M41′ sets from chunk 72's last accepted step.

This package crosses the three inputs at two levels each and reads which input carries the gap. It does this at two caps: MaxStep
0.000127 d (C32, H32′'s cap) and 6.35e-05 d (C64, K′'s cap).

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

None.
