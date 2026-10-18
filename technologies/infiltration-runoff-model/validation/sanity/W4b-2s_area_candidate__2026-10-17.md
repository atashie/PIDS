# W4b-2s — the area candidate: record

**Date:** 2026-10-17 (all stages ran); written 2026-10-18.
**Prereg:** `docs/plans/2026-10-16-W4b-2s-area-candidate-prereg.md` (94a5d69), with §7 deviations 1–2. Both were logged at B
(96ebf8f), before L or any native run.
**Code:** 96ebf8f (`parflow/cases/w4b2s.py`, `network/tests/test_w4b2s.py`, 18 tests). No coupler, host or ladder change.
**Archive:** `~/parflow-runs/w4b2s/`:
- `W4b2s_B.json`, `W4b2s_L.json`, `W4b2s_W.json`, `W4b2s_F.json`, `W4b2s_M.json`, `W4b2s_E.json`, `W4b2s_gates.json`;
- `W4b2s_E_histories.npz`, `M_W_meter.npz`;
- the run directories `W/` (checkpoints, `iterates.json`, `coupled.npz`, native files) and `M_W/`.

Read only: `~/parflow-runs/w4b2q/` (`C2/`, `W4b2q_C2.json`, `W4b2q_E.json`, `W4b2q_M.json`, `W4b2q_H.json`, `M_C2_meter.npz`) and
K_fo's `coupled.npz` (the forced schedule). Every number below is read from those files.

## 0. Result

**L (the mock): "proceed".** The contract holds (L1a, L1b, L2, L3, L4). The loop reading is "the mock does not resolve a
stall". L5 passes.

**W (the window): t_b reached in 80 chunks with no flagged chunk.** C2 flagged chunks 64, 66 and 71. W-C passes on the
arguments and on the record. W-I1 passes all four clauses.

**The acceptance (§3.4): "accepted".** A1, A2 and A4–A9 pass. A3 and A10 are reported only.

**Predictions: P1–P15 all hit.**

**In one paragraph.**
- **On the mock,** "area" keeps its contract at active and inactive dry walls, through a closure and a reopening:
  - the wet area is continuous across V_thr;
  - a closed dry model exchanges exactly nothing and keeps its water to ≤ 4.5e-17 m³ per chunk;
  - the only jump is the stated dry-exchange switch. On the active prep it is |Ed(V_thr − 1e-10)| = 3.587e-3 m³/d, 0.50 % of E.
    The registered rule's jump there is 6.66e-2 m³/d, 18.6 times larger;
  - M38's identity closes to ≤ 3.6e-17 m³.
- **No mock run stalled, under either rule.** So the mock cannot show that "area" removes a stall.
- **On the native window, "area" removes C2's three flags.** Every chunk converges in 3–4 evaluations: 271 evaluations against
  C2's 289. The run is bit-identical to C2 up to C2's first U ≤ 0 record (chunk 62, attempt 0, iterate 1).
- **The books close as tightly as C2's:**
  - the metered identity ≤ 2.4e-17 m³;
  - the network books ≤ 2.5e-14 m³;
  - M28 E = 1.8e-12 m³;
  - M38 ≤ 1.1e-17 m³.
- **No dry wall carried any exchange on W** (P7). So the stated switch was exactly 0 at all 30 closures and 30 reopenings, and
  it is untested on native states.
- **The sensitivity W − C2:**
  - the physical inventories (P, V_F, depth) move by ≤ 0.09 τ;
  - every item beyond τ is the allocated layer-47 contact out (ii) out. That is an allocation change: the metered host faces
    of (ii) agree to 0.001 L;
  - the subsurface intake is unchanged (|W − C2| ≤ 1.5e-7 m³, 0.15 mL, per item), so the 81.88 L path gap against R4
    persists.

**What it does not establish (prereg §0):**
- that "area" is physically right;
- the switch's effect on native states. W never exercised it: every dry exchange is exactly 0;
- anything about other windows, soils or initial states;
- the numerical error of W or C2 (step 5);
- better physics. The path mismatch against R4 is untouched.

## 1. What ran

| stage | what | wall |
|---|---|---|
| B | `test_w4b2s.py` 18/18; the network suite 635 passed, 2 skipped; the cases suite 207 | 2,771 s |
| L | 4 mock sequences of 18 chunks, 3 sweeps, L5 (M38 on C2's archive) | 240 s |
| W | C2's construction with contact_override "area", t = 0 → t_b, 80 chunks, 271 native evaluations | 646 s (C2: 691 s) |
| F | not run: W flagged no chunk | — |
| M | H1's meter on W's 80 chunks | 21 s |
| E | the readings | 1 s |
| summary | the predictions | — |

All stages ran under `caffeinate -s -i` on AC power, into a fresh directory. No JSON was rewritten.

## 2. B (`W4b2s_B.json`)

B passes on its first reading (P1):
- U: 18 passed, 0 failed, 0 skipped;
- the network suite: 635 passed, 2 skipped (the same skips as before);
- the cases suite: 207 passed.

One test was added at B beyond the registered list (§7 deviation 2 (i)). It checks that E's readers reproduce F2 and F4 on C2's
archive:
- V_thr = 2.8664079e-3 m³;
- all 1,800 OBS values equal `W4b2q_E.json`'s;
- 327 corrected segment-chunks, 41.20 L;
- at t_a: 2.568 L, 138.01 L, 93.83 L and 0.08 L;
- 304.3 mL above V_thr at boundary 69, segment 10;
- 99 U = 0 segment-chunks;
- M28 E = 1.8e-12 m³.

## 3. L — the mock (`W4b2s_L.json`)

The mock settings are §7 deviation 1: q = 0.6 m³/d per segment for 8 chunks, then 0 for 10, from V0 = 0.75 V_max, with FEEDBACK_1D
at on_limit "flag".

### 3.1 L0 (non-vacuity): passes on its first reading (P2)

- **Cycles.** On all four runs, every segment closes, stays closed 9 chunks (2–10), reopens, and stays open 7 chunks (11–17).
  The pattern is the same on every run, both rules and both preps.
- **Active runs.** All 19 segments have Ed < 0 on the open side of the closure and of the reopening:
  - Ed at the closure's open side (chunk 1): −2.07e-3 to −7.62e-3 m³/d;
  - Ed at the reopening (chunk 11): −2.94e-4 to −8.83e-4 m³/d under "area".
- **Inactive runs.** Ed = Ed_proposal = 0 on all 1,558 segment-iterates ("area") and all 1,520 ("registered").
- **Sweep.** On the active and wet/dry preps, segment 0's dry wall is seepage with Ed < 0 at V_thr − 1e-10.

### 3.2 L1 (the sweep, "area"): L1a and L1b hold on every prep

| prep | J_wet / K_wet | J_Ew / K_Ew | \|Ed(−δ1)\| [m³/d] | \|Ed\| / \|E\| | \|J_E − \|Ed\|\| vs K_Ew + K_E | \|J_F − \|F_dry\|\| vs K_Fwet + K_F | J_E registered [m³/d] |
|---|---|---|---|---|---|---|---|
| active | 1.68e-8 / 1.51e-7 | 2.67e-8 / 2.40e-7 | 3.587e-3 | 0.50 % | 2.7e-8 vs 4.8e-7 | 6.2e-10 vs 2.7e-8 | 6.663e-2 |
| inactive | 1.68e-8 / 1.51e-7 | 2.67e-8 / 2.40e-7 | 0 | 0 | 2.7e-8 vs 4.8e-7 | 6.2e-10 vs 8.5e-9 | 6.305e-2 |
| wet/dry | 1.68e-8 / 1.51e-7 | 2.67e-8 / 2.40e-7 | 3.721e-4 | 0.05 % | 2.7e-8 vs 4.8e-7 | 6.2e-10 vs 1.2e-8 | 6.342e-2 |

- **The closed side.** At +δ1 and +δ2 on every prep, the dry wall and far are no-flow, and Ed = F_dry = 0 exactly. L(1 − w)|ΔS_d|
  is ≤ 7.2e-18 m³.
- **The far exchange switches too.** On the active prep, |F_dry(−δ1)| = 2.89e-2 m³/d; on the inactive prep, 2.93e-3 m³/d. Even an
  inactive dry wall has a far exchange while it is open.
- **The reproduction check.** The wet/dry prep reproduces W4b-2t record §8.1's Ed(V_thr − 1e-10) = −3.721382977323e-4 m³/d to
  machine precision.
- **The coupled far response J_Ψ** is 0 under both rules. The mock host's ring response is clipped on both sides of this
  point, so the coupled probe tells nothing about the far jump on the mock.

### 3.3 L2–L4

| run | L2: closed iterates / chunks / intervals | max \|part_dS(dry)\| closed [m³] | L3: reopenings, max L\|ΔS_d\| [m³] | max \|Δψ_d\| closed [m] | L4: M38 identity [m³] | M28 E [m³] |
|---|---|---|---|---|---|---|
| area / active | 848 / 171 / 19, pass | 1.7e-18 | 19, 1.7e-17 | 0.39 | 2.6e-17 | 8.5e-15 |
| area / inactive | 847 / 171 / 19, pass | 5.8e-19 | 19, 1.1e-17 | 0.10 | 3.6e-17 | 7.7e-15 |
| registered / active | — | — | — | — | 2.7e-17 | 7.7e-15 |
| registered / inactive | — | — | — | — | 1.9e-17 | 7.3e-15 |

The parts' consistency is ≤ 1.7e-18 m³ on every run. The closed dry models redistribute their water internally (max |Δψ|
0.10–0.39 m), and they reopen with the storage they closed with.

### 3.4 The loop reading: "the mock does not resolve a stall" (P4)

- **No run stalled, and no chunk was flagged, under either rule.** The crossings are on chunks 2 and 11: 26–27 per run.
- **So the mock cannot show a stall,** and it gives no evidence that "area" removes one.
- **An observation, not a reading.** At the closure chunk (chunk 2), "area" converged on its 8th and last allowed iterate on
  both preps. "Registered" converged on its 6th. The other chunks took 3–6 iterates under both rules.

### 3.5 L5 (M38 on C2's archive): passes (P3)

- **The identity** is 1.0e-17 m³ over chunks 0–78. The parts' consistency is 0.
- **The ledger:**
  - 99 retained U = 0 segment-chunks;
  - 30 closures and 30 reopenings;
  - 60 iterate crossings, on chunks 62–74;
  - every closed interval keeps L|ΔS_d| ≤ 1e-12 m³ per chunk (the A4-like check passes);
  - no dry exchange anywhere (5,491 segment-iterates, 0 active).
- **The unbooked re-weighting R_k on C2** is −27.68 L at t_b (|R| summed: 64.46 L). R_k is reported, never booked (§2.1 (g)).

## 4. W — the window (`W4b2s_W.json`)

**The gates.**
- **W-C** passes on the arguments and on the record. Test 5 confirmed that W's `run_coupled` keywords equal `_c_run`'s for C2,
  apart from contact_override.
- **W-I1** passes. Everything was compared exactly:
  - 210 records (to C2's record 210 = chunk 62, attempt 0, iterate 1, as F4 registered);
  - 43 per-boundary series, rows 0–62, and the ledger rows of chunks 0–61;
  - checkpoints c0001–c0063;
  - 210 native evaluations (decks and press.00001).

**The run.**

| | W | C2 |
|---|---|---|
| chunks / flagged / halvings | 80 / none / 0 | 80 / 64, 66, 71 / 0 |
| evaluations / native steps / Newton iterations | 271 / 1,248 / 3,507 | 289 / 1,327 / 3,734 |
| evaluations on chunks 62–73 | 3–4 every chunk | 8 on 64, 66, 71; 3–4 elsewhere |
| the largest accepted scaled residual | 0.936 (chunk 56, before the threshold: C2's own) | — |
| retained U = 0 segment-chunks | 107, on chunks 62–73 | 99, on chunks 62–73 |
| retained wet fraction at U = 0 | 0.858–0.896 (the geometric formula) | 1.0 (the override) |
| the host residual at each endpoint [L] | −0.025, −0.043, −0.061, −0.067, −0.079, −0.079, −0.080, −0.080 | −0.025 to −0.079 |

## 5. The acceptance (`W4b2s_E.json`, `A`): "accepted"

| item | result |
|---|---|
| A1 completeness | pass: t_b in 80 chunks, the schedule equal, no stop, no infeasibility, 0 native failures |
| A2 flags | pass: 0 flags |
| A3 residuals (reported) | max 0.936 (far limited on 42 chunks, fill on 38) |
| A4 dry closure and storage | pass: 336 closed segment-iterates (no-flow, Ed = Ed_proposal = 0); 107 closed accepted segment-chunks (part_Q = part_F = 0, \|part_dS\| ≤ 4.5e-17 m³); 30 closed intervals, L\|ΔS_d\| ≤ 4.1e-16 m³ |
| A5 meters | pass: M-I1, M-I2; the metered identity ≤ 2.4e-17 m³ |
| A6 closure | pass: the network books ≤ 2.5e-14 m³; every OBS closure term ≤ 3.1e-4 τ; the host domain residual −0.025 to −0.080 L |
| A7 availability | pass: transfer_gap ≤ 3.4e-17 m³, V ≥ 0. 327 corrected segment-chunks, 41.199 L (C2: 327, 41.200 L) |
| A8 C_sub | pass: M28 E = 1.77e-12 m³ (bound 1.0e-6); parts' consistency 1.4e-18 m³ |
| A9 the ledger | pass: M38's identity 1.1e-17 m³ over chunks 0–78. R_k: −21.00 L at t_b, \|R\| 55.31 L (C2: −27.68 L, 64.46 L) |
| A10 transitions (reported) | 30 closures (chunks 62–72), 30 reopenings (64–74); 44 iterate crossings (C2: 60); the switch: max \|Ed_open\| = 0, Σ\|Ed_open\| dt = 0; dry-wall activity 0 of 5,149 segment-iterates |

**The closed intervals** last 1–8 chunks. Inside them, the closed dry models' ψ moves by up to 148.7 m, as they redistribute
from the −150 m initial state. Their storage holds to 4.1e-16 m³.

## 6. The sensitivity W − C2 (`W4b2s_E.json`, `sensitivity`; gating nothing)

### 6.1 The classes

- **OBS items: 1,800 at all 8 endpoints.**
  - 906 identical;
  - 774 ≤ τ/3;
  - 76 between τ/3 and τ: (ii) net in 39 rows and 4 totals, A_net in 21 rows, (ii) out in 12 rows;
  - 44 beyond τ: (ii) out, 40 rows and 4 totals.
- **The endpoints 0.083–0.208 d** read "identical" on every item (P14), as W-I1 implies.
- **Event items:** 57 identical, 23 jointly censored. No onset or depletion moves.

**Totals and means at t_a and t_b** (W − C2, with |Δ|/τ; C2 − R4 at t_a for scale only):

| item | t_a: W − C2 | t_b: W − C2 | C2 − R4 at t_a |
|---|---|---|---|
| P [L] | +0.18 (0.02 τ) | +0.008 (0.00 τ) | −3.15 |
| V_F [L] | +0.34 (0.05 τ) | +0.008 (0.00 τ) | −8.51 |
| depth [mm] | +1.12 (0.07 τ) | +0.03 (0.01 τ) | +8.62 |
| A_net [L] | −2.08 (0.24 τ) | −2.29 (0.16 τ) | +51.40 |
| (i) net [L] | −0.81 (0.03 τ) | −0.83 (0.03 τ) | +89.44 |
| (ii) in [L] | 0.000 | 0.000 | −66.76 |
| (ii) out [L] | −2.31 (1.15 τ) | −2.59 (1.30 τ) | +5.83 |
| (ii) net [L] | +2.31 (0.35 τ) | +2.59 (0.37 τ) | −72.60 |
| (iii) in [L] | −0.000 | −0.000 | −15.11 |
| (iii) out [L] | +0.23 (0.01 τ) | +0.30 (0.01 τ) | −33.09 |
| (iv) out [L] | +1.08 (0.19 τ) | +1.45 (0.22 τ) | +37.83 |
| T_c [L] | −0.81 (0.03 τ) | −0.83 (0.03 τ) | +7.56 |
| X_c [L] | −0.99 (0.04 τ) | −0.84 (0.03 τ) | +10.58 |

**The rows.** No row of P, V_F, depth, (i), (ii) in or (iii) moves beyond 0.09 τ: depth row 0, +1.30 mm at t_a. The largest
row ratios are:
- (ii) out: up to 2.94 τ (row 9, 0.292 d);
- (ii) net: up to 0.82 τ;
- A_net: up to 0.52 τ.

### 6.2 The (ii) change is an allocation change

The allocated contact (§3.5 of the prereg) splits the contact by the run's own weights: (ii) gets `wet_share_L47`, and (iii) gets
the remainder.

| at t_a [L] | W: metered host / allocated contact | C2: metered host / allocated contact |
|---|---|---|
| (ii) out | 3.306 / 0.264 | 3.307 / 2.568 |
| (iii) out | 0.000 / 135.674 | 0.000 / 135.444 |
| (ii) in, (iii) in | 0.065, 0.020 / 0, 0 | 0.064, 0.020 / 0, 0 |

- **What changed.** Under "registered", U = 0 sets wet = 1, and `wet_share_L47(1)` = 1/7. Under "area", the retained wet stays at
  0.858–0.896, so the layer-47 share stays near 0 (the max allocated L47 area is 0.068 m² against C2's 0.35 m²).
- **What did not change.** The metered host faces of (ii) agree to 0.001 L. As §3.5 registers, this is an allocation change, not
  transport through layer 47. On both runs layer 47 receives no exchange. The wet exchange goes to band layers 43–46 (W: 83.1,
  50.8, 34.1, 19.5 L; C2: 83.7, 51.4, 34.7, 20.0 L), and the dry exchange to none.

### 6.3 The trajectory

- **The first difference** is at the end of chunk 62 (boundary 63, t = 0.2170 d).
- **The exchange.** At chunk 62, a segment's accepted E moves by up to 9.36 L/d (C2: 69.8 L/d). That is about the 1/7 wet-area
  difference.
- **The fill.** ΣV moves by at most 0.41 L (boundary 70, t = 0.2396 d), and one row by at most 28.3 mL.
- **Over t = 0 → t_b,** the accepted exchange is 187.61 L (C2: 189.90 L), and the network outlet is 109.56 L (C2: 108.11 L).
- **The U = 0 period** covers the same chunks, 62–73, with 0–15 segments at U = 0 per chunk. W has a few more than C2.

## 7. Predictions (`W4b2s_gates.json`)

| | claim (registered) | result |
|---|---|---|
| P1 | B passes on its first reading | hit |
| P2 | L0 passes on its first reading | hit |
| P3 | L reads "contract holds", and L5 passes | hit |
| P4 | the loop reading is "no stall shown" or "the mock does not resolve a stall" | hit ("the mock does not resolve a stall") |
| P5 | W-C and W-I1 pass | hit |
| P6 | W reaches t_b with no flagged chunk | hit |
| P7 | no dry wall is active on W | hit (0 of 5,149) |
| P8 | A4–A9 pass | hit |
| P9 | the acceptance reads "accepted" | hit |
| P10 | ≥ 99 retained U = 0 segment-chunks, the largest boundary volume above V_thr > 304.3 mL | hit (107; 321.5 mL) |
| P11 | at t_a, the allocated (ii) contact out < 1.284 L | hit (0.264 L) |
| P12 | at t_a, the allocated contact out < 138.01 L and (iv) out > 93.83 L | hit (135.94 L; 94.91 L) |
| P13 | the subsurface intake < 1 L at every endpoint | hit (≤ 0.100 L) |
| P14 | every item at 0.083–0.208 d reads "identical" | hit |
| P15 | at t_a, every comparable total and mean except (ii) out ≤ τ | hit (max 0.35 τ, (ii) net) |

## 8. What the readings establish, and what they do not

**Established:**
- **On these states, "area" is operationally and accounting-wise acceptable.**
  - The window runs to t_b with no flag.
  - Every registered book closes as tightly as C2's.
  - The closed dry models conserve their water to round-off.
  - M38's ledger closes on both runs.
- **"Area" removes the three flags C2 had** at host tolerance ×0.01 on K_fo's schedule, and it costs fewer evaluations. This is
  W4b-2t's X result carried over a whole window.
- **The window's sensitivity to the contact law is small** for every physical inventory (≤ 0.09 τ). It is large only in the
  (ii) allocation, which the registered rule's override set to 1/7.

**Not established:**
- **The stated switch on native states.** No dry wall carried exchange on W, C2 or K_fo. The switch is real on the mock: 0.5 %
  of E on the active prep, together with a far-exchange switch of 2.9e-2 m³/d. It is 0 on this window.
- **Loop robustness at an active dry wall.** No mock run stalled under either rule, so the mock cannot separate them. At the
  mock's closure chunk, "area" took 8 of 8 iterates, against 6 for "registered". That is no margin to the limit, on one mock
  chunk.
- **Physical adequacy.** The subsurface intake is unchanged: |W − C2| ≤ 0.15 mL per item, against C2 − R4 = −66.8 L in (ii) in and
  −15.1 L in (iii) in at t_a. So the path mismatch persists, and this separates numerical robustness from physical adequacy, as
  W4b-2t record §8.7 anticipated.
- **The unbooked re-weighting R_k.** It reaches −21.0 L at t_b on W (−27.7 L on C2), with |R| summed 55.3 L. It is no balance
  error, because the host books its own soil. But the lumped sub-models' weighted inventory moves by tens of litres that no
  ledger carries. The registration keeps it unbooked to avoid double counting (§2.1 (g)). Its meaning for the contact law is
  open.
- **Other windows, soils, initial states, and the numerical error of either run** (step 5).

## 9. Deviations, and their effect on the readings

- **Deviation 1** (the mock's q, n_on and n_off, set from the registered/inactive run's u_sum alone) makes L0 testable. It
  changes no reading. The L1 sweep runs on the L mock (on_limit "flag"), and the W4b-2t §8.1 reproduction confirms that its
  points equal W4b-2t's.
- **Deviation 2** records the build's reading of the registered text. No gate or threshold changed:
  - (a)–(b): W-C's "coupled header", and W-I1 clauses 2 and 4 widened to every series and every evaluation. These made W-C and
    W-I1 stricter, and both passed;
  - (c): the reader's host-free construction. It changes no stored value;
  - (d)–(e): the L0 and stall readers. L0 passes on all 19 segments; no stall exists;
  - (f): A6's nb terms. A5 passed, so every term was read;
  - (g): P13's intake;
  - (h): F's increments. F did not run;
  - (i): the added test.

## 10. Next (each Arik's call)

Prereg §4: on "accepted", the candidate is eligible as the construction for step 5, the numerical qualification gap. It
carries:
- the stated switch, untested on native states (P7);
- the retained band placement;
- R_k, unbooked;
- the layer-47 ownership of §2.1 (e).

The registered contact stays every registered run's default until Arik adopts a construction.

The options:
1. **A Codex review of this record** (recommended first, as for every landed package).
2. **Step 5 with "area" as the construction:** the numerical qualification gap (W4b-2t record §8.7 step 5; W4b-2q record §10.7
   step 3), registered first.
3. **One bounded native test of the switch at an active dry wall,** for example a wetter initial state where dry walls seep.
   This would come before any adoption beyond this window, because the switch is untested natively.

Not on any outcome: the ladder, W5, a placement change, or a joint tuning of capture, storage, contact and outlet.
