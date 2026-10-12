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
- `logs/` (one log per stage);
- `W4b2e_review.json` and `logs/review.log`: the read-only review stage, added at the review's integration (§10).

W4b-2n's archive (`~/parflow-runs/w4b2n/`: `D_rc_fo`, `D_rc`, their checkpoints and JSONs) was read only.

**Units:** m³ unless stated; L = 1e-3 m³; rates in m³/d; pressures and heads in m. Residuals are scaled by `tol_p` =
2e-4 m.

**Labels.** Registered readings are reported as computed. §5 is **post hoc** and labelled so: it was read from the
archives after the readings, and it re-reads no gate. Codex's review (2026-10-12) is integrated in §10. Corrections are
marked in place ("Review 2026-10-12"), with the original wording kept.

## 0. Verdict

Nothing here re-reads a W4b-2, W5-i or W4b-2n gate or reading. **W4b-2 does not pass and W5-i is not readable; both
stand.** The comparator is a diagnostic: nothing here adopts a setting.

1. **Gate I passes on both windows, all six clauses.** On each window:
   - the 72 iterate records match on every registered field;
   - all 72 native evaluations' decks and pressure outputs are byte-equal, with none missing either way;
     *Review 2026-10-12:* the gate's comparator reads two deck keys (StopTime, ICPressure) and `press.00001`, not the
     complete deck. The complete decks were compared afterwards, read only: 72 of 72 byte-equal on each window (§10.1).
     The gate does not enforce that;
   - the window times, the 3 host rows, the 42 per-chunk series and the end fields match;
   - the event stream holds one accept and one chunk commit per chunk, ends "stopped (window)", and its records equal
     the archived records.

   RC's checkpoint replay is now established. The current code, including this build's factored loop, still reproduces
   the registered loop.
2. **M0 passes on both windows.** The probe reproduces D's attempt-0 iterates 0 and 1 bit for bit, on the local and the
   coupled map. Its two host runs also take D's own run names, and their decks and pressure outputs are byte-equal
   (reported, not gated). *Review 2026-10-12:* compared on two deck keys plus `press.00001`. The complete decks were
   compared afterwards and are byte-equal too (§10.1).
3. **M1: "inadmissible corner" on both windows.** At the reference far pressure, the fill residual jumps from 14.64
   (FO) / 5.747 (RC) at V = 0 to 1.5e-5 / 5.7e-6 at s = 1e-6. On the head side the cap binds on every head-contact
   segment at every sampled s, and V_out = 0 at every s > 0: no ponded root on the ray.
   *Review 2026-10-12:* no root at the sampled points of the ray; nothing between them or off the ray was searched (§10.3).
4. **M2: "discontinuous at zero" on both windows.**
   - FO: J = 0.0653 m (327 tol_p) against K = 1.6e-5 m;
   - RC: J = 0.187 m (935 tol_p) against K = 3.5e-5 m, on the drywell slice `far:20:42`.
5. **C: the first limit chunk converts at attempt 0 on both windows, with no return to the empty branch.**
   - FO: residual 0.298 after 5 evaluations, against D's 24 flagged;
   - RC: residual 0.083 after 6 evaluations, against D's 24 flagged.

   **The combined reading is "the extrapolation path" on both.** The registered loop's failure at k\* came from
   extrapolating (ω ≥ 1) into the empty branch.
6. **All six registered predictions hit** (P1–P6, §4).
   *Review 2026-10-12:* they are related predictions about one mechanism, not six independent demonstrations of physical
   validity.

**What this does and does not settle.**
- **It settles,** for these two chunks:
  - the dry-loam first-wetting failure is the contact rule's branch at V = 0, exposed by ω ≥ 1;
  - with ω ≤ 0.95 the loop reaches the water-limited corner from above: accepted = inflow, V_end = 0.
    *Review 2026-10-12:* the retained iterate is a positive trial beside the discontinuity: channel trials 1.56e-9 to
    2.90e-9 m³ (FO) and 2.6e-13 to 5.7e-11 m³ (RC), every output exactly 0. That is a one-sided limiting state, not a
    fixed point of the present map at V = 0, where the rule selects no-flow. C1 met the registered stopping rule on the
    undamped residual, and that is what it establishes (§10.2). The clamp stays a diagnostic comparator. It is not
    adopted as a repair.
- **It does not settle:**
  - that this corner state is physically right. The accepted flux spreads over the head contact's 0.443 of the wall,
    the registered contact's distribution, which is not validated;
  - anything past the one chunk C ran;
  - any dry-loam run to completion, or any V4 / V8 / W5 decision quantity;
  - *(added 2026-10-12)* the accuracy of the booked recharge. The host / coupler residual is 0.483 L (FO) and 0.231 L
    (RC), 35 % and 33 % of the accepted exchange (§10.4);
  - *(added 2026-10-12)* a matched-horizon comparison. C's chunk delivers the pending volume at a quarter of the rate of
    D's retained attempt (§10.4).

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

*Review 2026-10-12:* clause 2's "deck" is two keys (StopTime, ICPressure; `n2.deck_identity`). The complete decks are
byte-equal too, 72 of 72 per window (`W4b2e_review.json`), but that was checked after the gate, which does not enforce
it (§10.1).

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

*Review 2026-10-12:* "byte-equal" in the reported row was two deck keys plus `press.00001` (`_native_equal`). The
complete decks are byte-equal too, 2 of 2 per window (`W4b2e_review.json`).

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
  *Review 2026-10-12:* this excludes a root at the sampled points, not between them or off the ray. The registered
  alternative, "ponded root" (V_out ≥ s·U at some s), would not have established a root of the vector map either
  (§10.3). Neither window took it.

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
*Review 2026-10-12:* the forcing rates differ too. D's retained attempt delivered the same pending volume at 4× C's rate
(1.592892 against 0.398223 m³/d, FO). The matched comparison is k\*'s attempt 0 (same dt, same forcing). The window rows
are not matched-horizon accuracy or general performance comparisons (§10.4).

### 3.4 C4 — the state and the books (reported; gates nothing)

**The smallest channel V_mid_in on any iterate is 0.0**: each attempt's iterate 0, by construction. Every later iterate
is positive.

**At k\*'s accepted iterate:**

| | Σ accepted | Σ inflow | V_end |
|---|---|---|---|
| FO | 0.398223 | 0.398223 | 0 |
| RC | 0.199189 | 0.199189 | 0 |

The accepted exchange equals the inflow, and the network ends empty: **the water-limited signature.**
*Review 2026-10-12:* in volume, 1.38263 L (FO) and 0.691585 L (RC) were accepted, each exactly the chunk-start pending
volume. The proposal was reduced by 3.37409 L and 4.70848 L. So the flux-wall correction is central to the booked soil
state, not a small adjustment, and M28's closure establishes its balance, not the distribution (§10.4).

**M28's C_sub passes:** E = 9.5e-14 m³ (FO) and 2.9e-17 m³ (RC).

**The coupler ledger's residual** is −4.83e-4 m³ (FO) and −2.31e-4 (RC), against I's −1.98e-4 and −1.82e-4. The spans
differ (one full chunk against three quarter-chunks), so these are reported, not compared. The size is host books at
factor 1, of the kind W4b-2n measured.
*Review 2026-10-12:* that is 2.32 % (FO) and 1.11 % (RC) of the chunk's rain, and 35 % and 33 % of the accepted exchange.
It is not an allocation or an error bar. It is why this package supports no short-window recharge claim (§10.4).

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

*Review 2026-10-12:* the title's "exactly" and the general claims in items 1, 2 and 5 are narrowed in §10.2:
- apart from FO's second ratio (0.0134), the ratios are 1 − ω to within 3.9e-7 (FO) and 4.6e-10 (RC), not exactly;
- this is observed local contraction along the loop's path near the corner, not a bound on the interface Jacobian or
  a guarantee for every ω < 1.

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
  *Review 2026-10-12:* too strong. The total is fixed, but its layer placement (the wet fraction moves with the trial V),
  the capture and the other host forcing need not be. Observed: the far output varies little along this path.
- **So the update contracts the residual by (1 − ω)(1 + O(1e-3)).** The fixed point is x\* = (0⁺, Ψ_out at the corner).
  Each update moves V_mid to (1 − ω) of its value and Ψ to within (1 − ω) of x\*.
  *Review 2026-10-12:* x\* is a one-sided limit of the head branch, not a fixed point of the present map: at a real-valued
  V = 0 the rule selects no-flow. A residual approaching zero does not remove the discontinuity (§10.2).

**3. Why ω ≥ 1 fails.** From any head-branch trial, V_mid_out = 0, so V_mid + ω(0 − V_mid) = (1 − ω) V_mid.
- With ω = 1 this is exactly 0, and with ω > 1 it is negative. Either way the update returns the iterate to the no-flow
  branch.
- That is F4's observation (every return came from ω ≥ 1; the smallest 1.00000003), now with its mechanism.
- *Review 2026-10-12:* confirmed. On every C iterate the channel update equals V + ω(V_out − V) to the last bit
  (`W4b2e_review.json`), and V_out is exactly 0 on every head iterate.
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
  *Review 2026-10-12:* overgeneralized. For 0 < ω < 1 a positive trial stays positive, because the output is ≥ 0. That
  does not establish convergence of the coupled far map for every such ω, or within 8 evaluations. Observed:
  contraction at ≈ 1 − ω for ω = 0.95 along these two paths (§10.2).
- **The step-4 candidate can now be specified** (W4b-2n record §13.3), as one of two treatments of the same corner:
  *Review 2026-10-12:* they are not interchangeable. The physics-side extension is the candidate. The 0.95 clamp stays a
  diagnostic comparator (§10.2, §10.7).
  - **physics side:** an explicit water-limited contact at V = 0 with supply (accepted = supply, V = 0 an admissible
    state). It needs §13.3's full specification: the m³ balance, signed against directional exchange, the within-chunk
    onset and depletion, and the capacity's dependencies;
  - **solver side:** a projected or strictly under-relaxed interface update (ω < 1, or a projection of V onto V ≥ 0⁺).
    *Review 2026-10-12:* the projection is withdrawn as stated.
    - Projection onto V ≥ 0 lands on the no-flow branch.
    - A negative scalar has no nearest strictly positive point, so "V ≥ 0⁺" needs either a floor (a scale) or a
      retained branch label (a selection rule).
    - Strict under-relaxation avoids crossing zero, but it does not make the zero-volume limit an admissible state
      (§10.2).
    It changes no physics. This package shows it converts these two chunks, but not that it holds over the rest of the
    first wetting, rain-off or rewetting. A clamp of 0.95 forgoes Aitken's acceleration wherever ω > 0.95 helped.
- **Either way, the flux distribution over the contact is a physical choice to defend:** 0.443 of the wall, the fringe
  included, with the accepted supply spread as a flux wall.
- **What a candidate's registration should test first:**
  - the rest of D_fo / D_rc's first wetting to their stop rules (where the W4b-2n loop flagged 3 consecutive chunks);
  - the transition out of the corner (the first chunk where the soil can no longer take the supply);
  - the wet-loam and clay runs' bit-identity where no iterate reaches the corner (T1-style).
    *Review 2026-10-12:* wrong for a global clamp. It changes any run whose registered Aitken weight exceeded 0.95,
    whether or not it nears the corner. Bit identity is the test only where a candidate leaves both the contact and the
    iteration path untouched; elsewhere, prospective accuracy and cost comparisons apply (§10.7).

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
- *(added 2026-10-12)* That the retained state is a fixed point at V = 0: it is a one-sided limit (§10.2).
- *(added 2026-10-12)* The accuracy of the booked recharge, or the distribution of the corrected flux over the contact
  (§10.4).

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

## 10. Codex review integration (2026-10-12)

**The review.** `validation/sanity/W4b-2e_critical_review__2026-10-12.md`, written at `2aae3fa`. Like every review file,
it is untracked.
- **What it checked independently:**
  - both six-clause identities and all 144 complete replay decks;
  - M0 / M1 / M2, reconstructed from `probe_records.json`;
  - the comparator traces, the post-hoc ratios, M28 and the ledger.

  It also reran `test_w4b2e.py` and `test_w4b2n.py` (76 passed). No native solve and no archive write.
- **Its assessment:** a successful, bounded diagnosis of the two first-failing chunks.
  - Proceed to one explicitly specified water-limited contact candidate.
  - Do not adopt the clamp as a completed physical or numerical repair.
  - W4b-2 remains unpassed and W5-i unreadable.

**How it was integrated.**
- **A read-only review stage.** `w4b2e.py --stage review` recomputed every number below from the archives. It wrote
  `W4b2e_review.json` and `logs/review.log` in 0.15 s; no native solver ran.
- **The two tool defects** (review §3, §4) were reproduced at `2aae3fa` and fixed, tests first.
  - `test_w4b2e.py` gained 6 tests (7 cases), and one test's label was updated, so it now has 36 cases.
  - Suites: network 420 passed, 3 skipped, 2 xfailed; `parflow/cases` 207 passed.
- **Nothing registered changed:** no gate, reading, prediction or cited archive.
  - With the fixes, M1 and M2 recomputed from each window's `probe_records.json` equal `W4b2e_M.json`.
  - The summary recomputed from the stage JSONs (`summary_of`, factored out of the summary stage) equals
    `W4b2e_gates.json`. Both are a test.

**Disposition.** Every value the review cites reproduces, and no finding is rejected.

| review | finding | reproduced | disposition |
|---|---|---|---|
| §1 | The central result holds: gate I, M1 / M2, C, M28 | yes (`W4b2e_review.json`) | accepted |
| §1 | The comparators read two deck keys, not the complete deck; the record's wording is stronger | yes; the complete decks are 72 / 72 per window, M0 2 / 2 | accepted. Wording marked (§0, §1, §2.1); §10.1 |
| §1 | Six related predictions, not six independent demonstrations | — | accepted (§0 marker) |
| §2 | The retained state is a positive trial beside a discontinuity: a one-sided limit, not a fixed point at V = 0 | yes: trials 1.56e-9 to 2.90e-9 m³ (FO), 2.6e-13 to 5.7e-11 m³ (RC); outputs 0 | accepted (§10.2) |
| §2 | "Projection onto V ≥ 0⁺" is not well posed | — | accepted. Withdrawn (§7 marker) |
| §2 | "Any ω < 1", "exactly 0.05" and the host response "not depending on the iterate" overgeneralize | yes: late ratios 0.04999961 (FO), 0.0500000004 (RC) | accepted. Narrowed (§5, §7 markers; §10.2) |
| §2 | Keep the clamp as a diagnostic comparator; prefer an explicit extension at exact zero | — | accepted (§10.7) |
| §3 | "ponded root" asserts a root that its aggregate test cannot establish | yes: at `2aae3fa` the asymmetric counterexample read "ponded root" | fixed: renamed "aggregate non-depletion", test first (§10.3) |
| §4 | The probe leaves the host advanced after a failed evaluation | yes: clock 0.006944 d against the chunk start 0.003472 d | fixed, tests first (§10.5) |
| §5 | The flux-wall correction is central; the host / coupler residual is 35 % / 33 % of the accepted exchange; C and D differ in forcing rate | yes, every value | accepted (§10.4) |
| §6 | One implementation candidate with a bounded acceptance sequence; the bit-identity condition matched to the implementation | — | accepted (§10.7; §7 marker) |

### 10.1 The identity and the deck wording (review §1)

- **What the comparators read.** Gate I's clause 2 (`n2.deck_identity`) and M0's reported comparison
  (`_native_equal`) read two deck keys (`TimingInfo.StopTime`, `ICPressure.FileName`) and the `press.00001.pfb` bytes.
  The record said "decks … byte-equal".
- **The complete decks, compared afterwards** (read only, `full_decks_equal`): every one is byte-equal against D's
  same-named deck.
  - `I_fo` and `I_rc`: 72 of 72 each.
  - M0's host runs: 2 of 2 per window.

  The review found the same for the 144 replay decks.
- **So the wording holds for these archives, but no gate enforced it.** The reusable comparators still don't. A later
  package that needs full-deck identity should register it.

### 10.2 The retained state is a one-sided limit (review §2)

From `W4b2e_review.json` → `windows.<w>.trace` and `retained`, k\*'s attempt 0:

| | FO | RC |
|---|---|---|
| retained iterate | 4 | 5 |
| channel V_mid_in, min to max [m³] | 1.56e-9 to 2.90e-9 | 2.6e-13 to 5.7e-11 |
| Σ channel V_mid_in [m³] | 4.32e-8 | 1.07e-9 |
| channel V_mid_out, max | 0 | 0 |
| channel contacts | head | head (the drywell at V_mid 8.8e-12 m³) |
| resid_max ratios (ω_in) | 0.5000002 (0.5); 0.0134, 0.04999961, 0.04999961 (0.95) | 0.50000001 (0.5); 0.0500000004 four times (0.95) |
| update against V + ω(V_out − V) | identical on every iterate | identical |

**What follows:**
- **The loop accepts a positive trial, and zero is a different branch.** It accepted the head branch because the
  undamped residual at a positive trial fell below tolerance. Evaluating the present rule at V = 0 selects the no-flow
  contact (M1's s = 0 row). So §5.2's x\* = (0⁺, Ψ_out) is a one-sided limiting state, not a fixed point of the existing
  map at a real-valued zero volume.
- **C1 stands.** It met its registered stopping rule on the genuine undamped residual. That is what it establishes.
- **Narrowed:**
  - **Positivity:** for 0 < ω < 1 and V_out ≥ 0, a positive trial stays positive. That is all ω < 1 guarantees. It
    does not give convergence of the coupled far map for every such ω, or within 8 evaluations.
  - **The ratios:** 1 − ω to within 3.9e-7 (FO) and 4.6e-10 (RC), apart from FO's second ratio. Not exactly.
  - **The host's response:** the total accepted flux is fixed, but layer placement, capture and other host forcing need
    not be. A nearly constant response along the observed path does not bound the interface Jacobian.
  - **The wording to use:** "observed local contraction near the corner".
- **The solver-side "projection onto V ≥ 0⁺" is withdrawn.**
  - Projection onto V ≥ 0 lands on the no-flow branch.
  - A negative scalar has no nearest strictly positive point, so the alternatives are a floor (a scale) or a retained
    branch label (a selection rule).
  - Strict under-relaxation avoids crossing zero. It keeps the equations evaluated at each positive trial, but does not
    make their zero-volume limit an admissible state of the contact rule.
- **The clamp's status:** a diagnostic comparator, not adopted. The candidate (§10.7) is an extension that makes the
  water-limited state meaningful at exact zero.

### 10.3 The "ponded root" label (review §3; tests first)

- **The defect.** `m1_reading` labelled a ray "ponded root" when the channel sum V_out(s) ≥ s·U at some sampled s. The
  prereg (§3.2) read that as a positive-volume fixed point on the ray. That inference is invalid for a vector map.
  - The counterexample: u = (1e-5, 1e-5) with T(s u) = (2e-5, 0) at every s.
  - The sums meet at s = 1, but the components need s = 2 and s = 0, so there is no root.
  - At `2aae3fa` the classifier read it "ponded root".
- **Fixed.** The label is now "aggregate non-depletion": a root search is warranted, and no root is established.
  - A local root needs the full fill residual; a coupled root needs the far residual too.
  - `test_m1_aggregate_non_depletion_is_not_a_root` holds the counterexample, and the class test's label is updated.
- **No reading changes.** Neither window took this branch, and M1 and M2 recomputed with the fix equal `W4b2e_M.json`
  (a test).
- **Condition (c)** excludes a root at the sampled points only (§0, §2.2 markers).

### 10.4 The books, the correction and the forcing (review §5)

From `W4b2e_review.json` → `windows.<w>.books`, `retained` and `D_retained`. Volumes in L:

| | FO | RC |
|---|---|---|
| C's chunk [d] | 0.060760 → 0.064232 | 0.059892 → 0.063364 |
| rain | 20.832 | 20.832 |
| pending at the chunk start = accepted exchange | 1.38263 | 0.691585 |
| the sub-models' proposal | 4.75672 | 5.40007 |
| reduced by the correction (the gap) | 3.37409 | 4.70848 |
| gap after the correction [m³] | 5.4e-17 | 1.1e-17 |
| host / coupler residual | −0.483 | −0.231 |
| residual / rain | −2.32 % | −1.11 % |
| \|residual\| / accepted | 35 % | 33 % |
| C's inflow rate (dt 0.003472 d) [m³/d] | 0.398223 | 0.199189 |
| D's retained attempt (attempt 2, dt 0.000868 d) [m³/d] | 1.592892 | 0.796757 |

**What follows (accepted):**
- **The correction sets the booked soil state.** The proposal is cut by 2.4× (FO) and 6.8× (RC) the accepted
  volume.
  - M28's closure (9.5e-14 / 2.9e-17 m³) establishes the correction's balance. It does not validate spreading the
    supply over the 0.44335 contact.
  - So a physical candidate exposes the corrected boundary pressures, per-layer fluxes and soil-storage changes, and
    tests its dry / ponded condition against them.
  - It keeps directional exchange and local ownership separate. The RC drywell's positive proposal
    (0.0632 m³/d) gives it no claim on upstream water, and these windows correctly give it 0.
- **The residual bounds what these books can claim.** The ratios do not allocate the residual to infiltration or give an
  error bar. They show that passing the interface residual and M28 does not support a short-window recharge accuracy
  claim. The common-schedule host-tolerance pair and the event budget continue, independently.
- **The forcing differs.** With no halving, C delivers the same pending volume over a 4× longer chunk.
  - The matched comparison is k\*'s attempt 0, with the same dt and forcing as D's attempt 0. It supports the
    relaxation diagnosis.
  - The window totals and cost ratios are not matched-horizon accuracy or general performance comparisons.

### 10.5 The probe after a failed evaluation (review §4; tests first)

- **The defect.** At `2aae3fa`, `_probe.evaluate` restored the host only after the iterate and its record had both
  succeeded. The outer `finally` restored the sub-models only. Reproduced on the mock (`_FailingHost`, from chunk 1's
  checkpoint at t = 0.003472 d):
  - a record failure after a successful host step left the host clock at 0.006944 d;
  - a failure inside the host's advance left it at 0.005208 d.
- **Fixed** (`coupler.py`, `_probe.evaluate`):
  - A failed host evaluation restores the host (reason "probe"; its run files stay on disk) and re-raises its own
    exception.
  - If that restore also fails, its error is attached to the original exception as a note, not raised in its place.
  - `probe.index` counts every evaluation that reached the iterate, failed ones included.
  - The successful path is unchanged: M0's identity, order and nothing-booked tests pass as before.
- **Tests.** For failures inside the host advance and after it:
  - at the catch, the original exception, the clock, the pressure and the host's restore count (one "probe" restore);
  - a later evaluation equals the loop's iterate on M0's coupled fields, bit for bit;
  - the restore-failure note.
- **The archives are unaffected.** Every archived probe evaluation succeeded.

### 10.6 My errors (named by the review)

1. **"Exactly 1 − ω" and "any ω < 1"** (§5, §7). In my session report I also said every ratio was "exactly 0.0500",
   and that "any ω < 1 converges, at rate 1 − ω". The ratios are within 3.9e-7 / 4.6e-10 of 0.05, and nothing proved
   the general claim.
2. **x\* called a fixed point** (§5.2), although §5.5 said correctly that the corner is approached from above.
3. **"Projection onto V ≥ 0⁺"** (§7): not a defined operation.
4. **The bit-identity regression** (§7): a global clamp does not give it.
5. **"Decks byte-equal"** (§0, §1, §2.1): stronger than the comparators. It is true, but it was checked only
   afterwards.
6. **"ponded root"** (prereg §3.2, my registration): a label and an interpretation that its test could not support.
7. **The probe's restoration contract** (the build): the docstring promised it, but it held on the successful path
   only.

None of these changed a gate, a reading or a prediction.

### 10.7 Next (the review's §6 pathway; Arik's call)

1. **Done here:** the tool repairs and the narrowed interpretation.
2. **Register one water-limited contact candidate (prereg first).** It makes the water-limited state meaningful at
   exact zero, with no hidden positive storage floor. It specifies:
   - the local volume balance in m³ over the chunk, on the actual discretisation;
   - the capacity, evaluated from the restored soil state over the chosen interval;
   - the exact-zero branch selection;
   - the flux correction. Reusing the solver's cap and `_correct`'s flux wall is allowed; a wholesale replacement
     solver is not called for;
   - within-chunk depletion and ponding onset;
   - directional transfers, each booked once, and local ownership: no chain-wide redistribution and no double-counted
     soil supply.

   Re-evaluating the retained state must reproduce its contact and flux.
3. **Cheap transition tests on the mock:**
   - empty with no supply, and empty with supply below and above capacity;
   - initially ponded depletion, and soil-to-fill gain;
   - supply interruption and rewetting;
   - asymmetric linked segments.

   Evidence: nonnegative storage, local conservation, an admissible contact, reproducible re-evaluation.
4. **Native checkpoint tests on both k\* chunks,** with the 0.95 clamp as the diagnostic reference.
   - Evidence: at the retained state, the undamped full residual and contact admissibility; the component books; the
     layer fluxes; a bounded cost.
   - Pending delivery and the host settings stay unchanged.
   - Any subdivision is registered separately, with forcing-preserving delivery and the undelivered volume carried
     conservatively.
5. **A short continuation:** several subsequent chunks, plus controlled transitions out of water limitation, rain-off
   and rewetting, compared at registered common physical endpoints. Evidence: no repeated empty-branch failure, an
   acceptable cost, and integrated transfers stable under a tighter interface tolerance.
6. **A physical check, then the ladder.** First a small resolved first-wetting comparison: the flux distribution and the
   onset and depletion timing, within prospective tolerances. Then the complete dry-loam FO / RC runs and a temporal
   refinement.

**The regression rule:** bit identity only where the candidate leaves both the contact and the iteration path
untouched. Elsewhere, prospective accuracy and cost comparisons apply, and an expected solver difference is not a
physical regression.

**Independent of these:**
- the factor-0.1 / 0.01 common-schedule host test and the archived event budget;
- W5's common-footprint accounting and routing checks. This package does not establish dense / sparse comparability.
