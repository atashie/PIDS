# W4b-2e — the empty transition: the window replay identity, the interface map at the first limit chunks, and one strictly under-relaxed comparator (2026-10-12)

**Prereg:** `docs/plans/2026-10-11-W4b-2e-empty-transition-prereg.md` (`5714c9f`, committed before any build or run).
Three §7 deviations, all logged before any run:
- 1 (`aea77cf`): F5 overstated what `R_f1` satisfies;
- 2 and 3 (`7187d10`, with the build): gate I's cumulative lane arrays; count and wording slips.

**Authority:** Arik, 2026-10-11: "proceed" (the package, prereg first). 2026-10-12: "Proceed with the stated plan" and
"please proceed" (the build), then "please proceed" (the runs).

**Archive:** `~/parflow-runs/w4b2e/`. Every number below is read from there unless another source is named.
- `W4b2e_gates.json`, the registered summary;
- per stage: `W4b2e_I_fo.json`, `W4b2e_I_rc.json`, `W4b2e_M.json`, `W4b2e_C_fo.json`, `W4b2e_C_rc.json`;
- the run directories `I_fo`, `I_rc`, `C_fo`, `C_rc` (`iterates.json`, `iterates.jsonl`, `coupled.npz`, the natives) and
  `M_fo`, `M_rc` (`probe_records.json`, the natives);
- `logs/` (one log per stage).

W4b-2n's archive (`~/parflow-runs/w4b2n/`: `D_rc_fo`, `D_rc`, their checkpoints and JSONs) was read only.

**Units:** m³ unless stated; L = 1e-3 m³; rates in m³/d; pressures and heads in m. Residuals are scaled by `tol_p` =
2e-4 m.

**Labels.** Registered readings are reported as computed. §5 is **post hoc** and labelled so: it was read from the
archives after the readings, and it re-reads no gate.

## 0. Verdict

Nothing here re-reads a W4b-2, W5-i or W4b-2n gate or reading. **W4b-2 does not pass and W5-i is not readable; both
stand.** The comparator is a diagnostic: nothing here adopts a setting.

1. **Gate I passes on both windows, all six clauses.** On each window:
   - the 72 iterate records match on every registered field;
   - all 72 native evaluations' decks and pressure outputs are byte-equal, with none missing either way;
   - the window times, the 3 host rows, the 42 per-chunk series and the end fields match;
   - the event stream holds one accept and one chunk commit per chunk, ends "stopped (window)", and its records equal
     the archived records.

   RC's checkpoint replay is now established. The current code, including this build's factored loop, still reproduces
   the registered loop.
2. **M0 passes on both windows.** The probe reproduces D's attempt-0 iterates 0 and 1 bit for bit, on the local and the
   coupled map. Its two host runs also take D's own run names, and their decks and pressure outputs are byte-equal
   (reported, not gated).
3. **M1: "inadmissible corner" on both windows.** At the reference far pressure, the fill residual jumps from 14.64
   (FO) / 5.747 (RC) at V = 0 to 1.5e-5 / 5.7e-6 at s = 1e-6. On the head side the cap binds on every head-contact
   segment at every sampled s, and V_out = 0 at every s > 0: no ponded root on the ray.
4. **M2: "discontinuous at zero" on both windows.**
   - FO: J = 0.0653 m (327 tol_p) against K = 1.6e-5 m;
   - RC: J = 0.187 m (935 tol_p) against K = 3.5e-5 m, on the drywell slice `far:20:42`.
5. **C: the first limit chunk converts at attempt 0 on both windows, with no return to the empty branch.**
   - FO: residual 0.298 after 5 evaluations, against D's 24 flagged;
   - RC: residual 0.083 after 6 evaluations, against D's 24 flagged.

   **The combined reading is "the extrapolation path" on both.** The registered loop's failure at k\* came from
   extrapolating (ω ≥ 1) into the empty branch.
6. **All six registered predictions hit** (P1–P6, §4).

**What this does and does not settle.**
- **It settles,** for these two chunks:
  - the dry-loam first-wetting failure is the contact rule's branch at V = 0, exposed by ω ≥ 1;
  - with ω ≤ 0.95 the loop reaches the water-limited corner from above: accepted = inflow, V_end = 0.
- **It does not settle:**
  - that this corner state is physically right. The accepted flux spreads over the head contact's 0.443 of the wall,
    the registered contact's distribution, which is not validated;
  - anything past the one chunk C ran;
  - any dry-loam run to completion, or any V4 / V8 / W5 decision quantity.

## 1. I — identity (`W4b2e_I_fo.json`, `W4b2e_I_rc.json`)

Each window was replayed in a fresh process from its W4b-2n checkpoint, at host factor 1 with `FEEDBACK_1D`. Each ran to
D's window end (stop rule "window") with the event stream on. The stream header carries the checkpoint's path and
SHA-256 (FO `aaa71be566ce…`, RC `e22d810e4200…`).

| clause | FO (`D_rc_fo` k\* 18, `c0019`) | RC (`D_rc` k\* 19, `c0020`) |
|---|---|---|
| 1 records (R0 fields, in order) | 72 compared, 0 bad | 72, 0 bad |
| 2 natives (deck + `press.00001`) | 72 byte-equal; 0 missing in D, 0 missing in the replay | 72; 0; 0 |
| 3 window | t 0.060760 → 0.063364, 3 chunks | t 0.059892 → 0.062496, 3 chunks |
| 4 host rows, field by field | 3 equal | 3 equal |
| 5 series from row k\* + 1; `press`, `satur`, `pond`; `part_names` | 42 equal; lanes by deviation 2 | 42 equal; lanes by deviation 2 |
| 6 stream | accepts and commits 0, 1, 2; end "stopped" (window); 72 records = `iterates.json` | the same |
| **gate I** | **PASS** | **PASS** |

**The window's own flags reproduce:** 3 of 3 chunks flagged, 24 evaluations each.

**The costs reproduce:**
- FO: 72 natives, 296 steps, 311 Newton iterations, the same as W4b-2n's `R_f1` (prereg F6); 190 s wall.
- RC: 72 natives, 280 steps, 333 Newton iterations; 234 s wall.

**Deviation 2 mattered for RC only.** RC's D carries a lane outflow of 1.474e-4 m³ before k\*, so the registered
column-wise comparison would have failed RC by construction. FO's lanes are zero at k\*, and both forms agree there.

## 2. M — the map probe (`W4b2e_M.json`; records in `M_<window>/probe_records.json`)

Each probe started from the window's checkpoint at k\*'s attempt 0, with dt 0.003472 d and the registered inflow. There
were 7 native evaluations per window (14 in all) and 14 local evaluations per window (28 in all; deviation 3).
- FO: 70 s, 28 native steps, 31 Newton iterations.
- RC: 87 s, 28 native steps, 42 Newton iterations.

Nothing else was evaluated.

### 2.1 M0 — the probe's identity

| | FO | RC |
|---|---|---|
| iterate 0, local / coupled | equal on every M0 field / equal | equal / equal |
| iterate 1, local / coupled | equal / equal | equal / equal |
| the hook's Ψ0 = D's iterate-0 Psi_in; dt, inflow and V equal | yes | yes |
| (reported) the host runs vs D's same-named natives | `c0018a0`, `c0018r1a0` byte-equal | `c0019a0`, `c0019r1a0` byte-equal |
| **M0** | **PASS** | **PASS** |

**The ray** is V_mid = s·u, with u = D's attempt-0 iterate-0 V_mid_out:
- FO: Σ over the channels 6.9132e-4;
- RC: Σ over the channels 3.4299e-4, plus the drywell's 2.805e-6.

**The reference far pressure Ψ_ref** is attempt 0's wet iterate with the smallest residual: FO iterate 7 (37.83), RC
iterate 2 (8.657), as registered.

### 2.2 M1 — the local map at fixed far pressure

The branch is the channels' contact: N = no-flow, H = head (RC also has the drywell, S = seepage at s = 0).

| s | FO branch | FO V_out | FO r_fill | FO min (E − A) | RC branch | RC V_out | RC r_fill | RC min (E − A) |
|---|---|---|---|---|---|---|---|---|
| 0 | all N | 6.913e-4 | +14.64 | — | all N, S | 3.430e-4 | +5.747 | — |
| 1e-6 | all H | 0 | −1.46e-5 | 0.0504 | all H | 0 | −5.75e-6 | 0.0618 |
| 1e-4 | all H | 0 | −1.46e-3 | 0.0504 | all H | 0 | −5.75e-4 | 0.0618 |
| 1e-2 | all H | 0 | −0.146 | 0.0504 | all H | 0 | −0.0575 | 0.0619 |
| 1 | all H | 0 | −14.64 | 0.0514 | all H | 0 | −5.747 | 0.0625 |
| 30 | all H | 0 | −439.3 | 0.0881 | all H | 0 | −172.4 | 0.0648 |

E − A is in m³/d. The other sampled points (1e-5, 1e-3, 0.1, 0.3, 3, 10) lie on the same lines.

On the head side:
- the head-contact proposal sums to 1.370–2.532 m³/d (FO) and 1.555–2.047 (RC);
- the accepted exchange is 0.3982 (FO) and 0.1992 (RC), the channel inflow exactly.

The conditions:
- **(a) a jump at zero:** holds on both;
- **(b) the cap binds on the head side:** holds on both, every head-contact segment at every s > 0. RC's drywell included:
  proposal 0.0632, accepted 0;
- **(c) no ponded root on the sampled ray:** holds on both, since V_out = 0 < s·U at every s > 0.

**M1 = "inadmissible corner" on both windows.** At fixed far pressure, the head branch's only consistent limit on the
ray is V → 0⁺ with the supply accepted. The registered rule assigns V = 0 itself to the no-flow branch.

### 2.3 M2 — the coupled map's far response

| | FO | RC |
|---|---|---|
| J = max\_j \|Ψ_out,j(0) − Ψ_out,j(1e-6)\| | 0.06534 m = 327 tol_p (`far:0:2`) | 0.18703 m = 935 tol_p (`far:20:42`, the drywell) |
| K = the variation over (1e-6, 1e-4), (1e-4, 1e-2) | 1.59e-5 m = 0.079 tol_p | 3.45e-5 m = 0.173 tol_p |
| full residual at s = 0 / 1e-6 / 1e-4 / 1e-2 / 1 | 113.4 / 326.7 / 326.7 / 326.7 / 33.8 | 926.5 / 8.657 / 8.655 / 8.482 / 8.47 |
| limiting component at s = 1e-6 | `far:0:2` | `far:20:42` |
| **M2** | **"discontinuous at zero"** (J ≥ 10 K, J > tol_p) | **"discontinuous at zero"** |

The residual at s = 1e-6 says how close Ψ_ref is to a far fixed point at the corner. It is not close on either window:
327 (FO) and 8.66 (RC). Ψ_ref came from wet iterates at larger V (FO's at s ≈ 1, where the residual is 33.8). The
loop iterates Ψ too, so this alone says nothing about convergence. §3 and §5 show the far side closing once the iterate
stays on the head branch.

## 3. C — the comparator (`W4b2e_C_fo.json`, `W4b2e_C_rc.json`)

Each window was replayed from its checkpoint at factor 1 with `FEEDBACK_1D` plus `clamp` (0.05, 0.95), to D's window
end, with the event stream on. The checkpoint digests are the same as I's.

### 3.1 C1 — the first limit chunk k\*

**FO, attempt 0 (dt 0.003472 d, no halving):**

| it | 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| ω_in | — | 0.5 | 0.95 | 0.95 | 0.95 |
| branch | all N | all H | all H | all H | all H |
| resid_max | 17822 | 8911 | 119.2 | 5.961 | **0.298** |

The limiting component throughout is `far:18:2`.

**RC, attempt 0:**

| it | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| ω_in | — | 0.5 | 0.95 | 0.95 | 0.95 | 0.95 |
| branch | all N (drywell S) | all H | all H | all H | all H | all H |
| resid_max | 26598 | 13299 | 665.0 | 33.25 | 1.662 | **0.0831** |

The limiting component throughout is `far:19:2`: channel 19, the link-fed one, not the drywell.

**C1 = "converts at attempt 0" on both windows.**

### 3.2 C2 — the window

**One chunk each, unflagged** (D: 3 of 3 flagged). Converged at the full dt, the first chunk ends past D's window end, and
the stop rule ends the run there:
- FO: chunk end 0.064232 against D's end 0.063364;
- RC: chunk end 0.063364 against D's end 0.062496.

The final residuals are 0.298 (FO) and 0.0831 (RC).

**Returns to the empty branch: 0 on both, and 0 mixed iterates.** The only empty-branch iterate is each chunk's iterate
0, at V exactly 0. The construction check (§2.1 of the prereg) holds, so C is readable.

### 3.3 C3 — cost

| | evaluations | native steps | Newton | wall |
|---|---|---|---|---|
| FO k\*: C / D | 5 / 24 | 20 / 72 | 23 / 87 | |
| RC k\*: C / D | 6 / 24 | 24 / 72 | 36 / 101 | |
| FO window: C / I | 5 / 72 | 20 / 296 | 23 / 311 | 17 s / 190 s |
| RC window: C / I | 6 / 72 | 24 / 280 | 36 / 333 | 25 s / 234 s |

C's window is one full-length chunk and I's is three quarter-length chunks: different spans. The window rows compare
the work each loop did to get past k\*'s start. Wall times are reported, not compared across processes.

### 3.4 C4 — the state and the books (reported; gates nothing)

**The smallest channel V_mid_in on any iterate is 0.0**: each attempt's iterate 0, by construction. Every later iterate
is positive.

**At k\*'s accepted iterate:**

| | Σ accepted | Σ inflow | V_end |
|---|---|---|---|
| FO | 0.398223 | 0.398223 | 0 |
| RC | 0.199189 | 0.199189 | 0 |

The accepted exchange equals the inflow, and the network ends empty: **the water-limited signature.**

**M28's C_sub passes:** E = 9.5e-14 m³ (FO) and 2.9e-17 m³ (RC).

**The coupler ledger's residual** is −4.83e-4 m³ (FO) and −2.31e-4 (RC), against I's −1.98e-4 and −1.82e-4. The spans
differ (one full chunk against three quarter-chunks), so these are reported, not compared. The size is host books at
factor 1, of the kind W4b-2n measured.

### 3.5 The combined reading

| | identity | C1 | returns | **combined** |
|---|---|---|---|---|
| FO | I pass | converts at attempt 0 | 0 | **the extrapolation path** |
| RC | I pass | converts at attempt 0 | 0 | **the extrapolation path** |

## 4. Predictions (prereg §3.4; `W4b2e_gates.json`)

| | prediction | outcome |
|---|---|---|
| P1 | gate I passes on both windows | **hit** |
| P2 | M0 passes on both windows | **hit** |
| P3 | M1 "inadmissible corner" on both | **hit** |
| P4 | M2 "discontinuous at zero" on both, J ≥ 10 tol_p | **hit** (J = 327 / 935 tol_p) |
| P5 | C1 converts on both (RC at attempt 0, high confidence; FO at some attempt, moderate); combined "the extrapolation path" on both | **hit** (FO also at attempt 0) |
| P6 | RC's k\* within 8 evaluations, against D's 24 | **hit** (6) |

## 5. Post hoc (labelled; not registered): why under-relaxation converges at exactly 1 − ω

Read from `C_<window>/iterates.json` after the readings.

**1. The residual ratio is exactly 1 − ω.** After the first relaxed update, every ratio of successive scaled maxima is
0.0500:
- FO: 5.961 / 119.2 and 0.298 / 5.961;
- RC: all four.

FO's first ratio, 119.2 / 8911 = 0.0134, is the exception. Between iterates 1 and 2 the trial volume falls from 0.5 u to
0.025 u and Ψ_in moves 1.69 m, and the far output moves 0.065 m. This record does not separate the two causes.

**2. The map is nearly constant on the head branch near zero:**
- **The fill output is exactly 0 on every head iterate.** The cap takes the whole supply.
- **The far output barely moves.**
  - FO, after iterate 2: max |ΔΨ_out| is 3.8e-5 m and 1.9e-6 m, while Ψ_in moves 2.3e-2 m and 1.1e-3 m (sensitivity
    ≈ 1.7e-3).
  - RC: 8.3e-5 m against 0.126 m (≈ 6.6e-4).

  The accepted flux is fixed at the inflow, so the host's response does not depend on the iterate.
- **So the update contracts the residual by (1 − ω)(1 + O(1e-3)).** The fixed point is x\* = (0⁺, Ψ_out at the corner).
  Each update moves V_mid to (1 − ω) of its value and Ψ to within (1 − ω) of x\*.

**3. Why ω ≥ 1 fails.** From any head-branch trial, V_mid_out = 0, so V_mid + ω(0 − V_mid) = (1 − ω) V_mid.
- With ω = 1 this is exactly 0, and with ω > 1 it is negative. Either way the update returns the iterate to the no-flow
  branch.
- That is F4's observation (every return came from ω ≥ 1; the smallest 1.00000003), now with its mechanism.
- Aitken's estimate exceeds 1 here because the residual changes almost linearly along a nearly constant map. Its
  extrapolation then lands in the one region where the rule changes branch.

**4. The booked state** at both windows' k\*:
- the head contact on every channel;
- wet fraction 0.44335, the d → 0⁺ limit (prereg F1);
- E_wet = the inflow and E_dry = 0;
- the uncorrected gap 3.37e-3 m³ (FO) and 4.71e-3 m³ (RC), closed by `_correct`;
- V_end = 0.

RC's drywell sits on the head branch at V_mid ≈ 9e-12 with proposal 0.0632 and accepted 0. With every channel taking
its own supply, nothing reaches it through the links.

**5. What the clamp's convergence is.** The tolerance is met because V_mid → 0⁺ geometrically: the fill residual is
h(0) − h(V_mid). The loop never reaches V = 0 itself, where the rule would switch branch. So the converged iterate is a
positive trial within 0.2 mm (scaled ≤ 1) of the corner. This is the corner approached from above, not an admissible
state at V = 0. The water-limited candidate (W4b-2n record §13.3) would make the corner itself a consistent state.

## 6. Registration errors (mine)

1. **F5 overstated** (deviation 1). It said `R_f1` satisfies every clause of gate I; it satisfies 1–5. Clause 6 checks
   the stream, which `R_f1` predates.
2. **Clause 5 assumed per-chunk series** (deviation 2). The lane arrays are cumulative over the host's own rows. I
   checked the registration on FO only, where the pre-window outflow is 0, and generalised. RC would have failed by
   construction.
3. **Count and wording slips** (deviation 3): the local evaluations are 28, not 26 or "13 points" per window; the clamp
   test says "no ω_in > 0.95", not "≥".
4. **In the session, not the record:** after M I read FO's 327 far residual at the corner as the far side "not closing
   on its own". The loop iterates Ψ, so that residual measures Ψ_ref's distance from the corner's far fixed point, not a
   failure to converge (§2.3, §5). C showed the far side closing at 1 − ω.

None of these changed a gate's outcome, a reading or a prediction.

## 7. The decisions this feeds (prereg §4; each Arik's call)

Outcome 1 holds on both windows: "inadmissible corner" + "discontinuous at zero" + "the extrapolation path".
- **The first-wetting failure at these two chunks is the branch rule at V = 0, exposed by extrapolation.** The
  water-limited corner is the continuous limit of the head branch with the cap, and the loop reaches it from above with
  any ω < 1. Its rate is 1 − ω, because the map is nearly constant there.
- **The step-4 candidate can now be specified** (W4b-2n record §13.3), as one of two treatments of the same corner:
  - **physics side:** an explicit water-limited contact at V = 0 with supply (accepted = supply, V = 0 an admissible
    state). It needs §13.3's full specification: the m³ balance, signed against directional exchange, the within-chunk
    onset and depletion, and the capacity's dependencies;
  - **solver side:** a projected or strictly under-relaxed interface update (ω < 1, or a projection of V onto V ≥ 0⁺).
    It changes no physics. This package shows it converts these two chunks, but not that it holds over the rest of the
    first wetting, rain-off or rewetting. A clamp of 0.95 forgoes Aitken's acceleration wherever ω > 0.95 helped.
- **Either way, the flux distribution over the contact is a physical choice to defend:** 0.443 of the wall, the fringe
  included, with the accepted supply spread as a flux wall.
- **What a candidate's registration should test first:**
  - the rest of D_fo / D_rc's first wetting to their stop rules (where the W4b-2n loop flagged 3 consecutive chunks);
  - the transition out of the corner (the first chunk where the soil can no longer take the supply);
  - the wet-loam and clay runs' bit-identity where no iterate reaches the corner (T1-style).

## 8. What is not established

- Whether the corner state is physically right: the 0.443 wet fraction with the fringe, and the accepted flux as a flux
  wall over it.
- Anything past the one chunk C ran per window: the rest of the first wetting, the leaving of the corner, rain-off,
  rewetting.
- That ω ≤ 0.95 converges elsewhere, or that it does not slow the chunks where the registered loop converged with
  ω > 0.95.
- Any dry-loam run to completion, or any V4 / V8 / W5 decision quantity.
- That a fixed point does or does not exist off the sampled ray. M samples one ray at one far pressure. C's converged
  iterate is the corner approached along the loop's own path.

## 9. Costs and conduct

**Runs (2026-10-12), all under `caffeinate -s -i` on AC power:**

| stage | wall |
|---|---|
| I | 190 s + 234 s |
| M | 70 s + 87 s |
| C | 17 s + 25 s |
| total | ≈ 10.4 min (predicted ≈ 25 min) |

No wall cap was reached, and no native evaluation failed (0 step-tolerance stops, 0 failures on every stage).

**Conduct:**
- The prereg was committed before any build or run (`5714c9f`).
- The deviations were logged before the affected run (`aea77cf`, `7187d10`).
- Tests came first: `network/tests/test_w4b2e.py`, 29 cases, including a mock empty transition that reproduces the
  ω ≥ 1 return.
- **The build** (`7187d10`): `Coupler._aitken` (M30); `Coupler._fb_iterate`, the loop's body shared with
  `Coupler._probe` (M31); `run_coupled(probe=)`; `parflow/cases/w4b2e.py`.
- **Suites at the build:** network 412 passed / 3 skipped / 2 xfailed; `parflow/cases` 207 passed.
- Run directories are fresh, and each JSON was written once. W4b-2n's archive was read only.
- Nothing is pushed.
