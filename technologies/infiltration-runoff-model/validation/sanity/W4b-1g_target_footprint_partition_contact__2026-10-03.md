# W4b-1g — V2b's target, the footprint, the capture partition and the contact model (2026-10-03)

**Prereg.** `docs/plans/2026-10-03-W4b-1g-target-footprint-partition-contact-prereg.md` (`b2cd69e`), with §7
deviations 1–4, each logged before the reading it affects.

**Authority.** Arik's "Yes to a-d" on the W4b-1f record's §6.

**Commits.**
- `bcba709`: T, A′ and deviation 1.
- `2bf590e`: M23, M25, K1, the drivers, the T fallback and deviation 2.
- `e4875af`: K0, K-dev, K2 and deviation 3.
- `0694bb3`: deviation 4, the freeze.

**Driver and code.**
- Driver: `parflow/cases/w4b1g.py`.
- New code:
  - `network/pids_network/exchange/planar_stack.py`;
  - `Coupler(min_chunk_frac=, footprint_sealed=, contact=)`;
  - `HostConfig(seal_footprint=)`, `ParFlowHost.vconv`;
  - the reference deck's `PF_FRAME_MULT`.
- Tests: `network/tests/test_w4b1g.py`.

**Archive.** `~/parflow-runs/w4b1g/`:
- `W4b1g_T.json` (the first pass) and `W4b1g_Tdense.json` (the registered fallback, with the runs in `T_dense/`);
- `W4b1g_A1p.json`;
- `W4b1g_K0.json`, `W4b1g_Kdev.json`, `W4b1g_K2dev.json`;
- `W4b1g_C3p_<lv>.json`;
- `W4b1g_D_<run>.json`, `W4b1g_D_A1.json`;
- `W4b1g_gates.json`;
- one directory per run.

Every number below is read from these unless named otherwise. Volumes are in L (1 L = 1e-3 m³).

## 0. Verdict

| stage | gate | reading | registered prediction |
|---|---|---|---|
| T (c) | G-T **FAIL** on the archived runs (paired residual 3.99 L > 1.25 L) → the registered fallback; G-T **PASS** on the 10× runs (0.92 L) | **"target re-derived": T′ = [142.8, 155.1] L** (arrest_ref′ 148.961 L) | arrest in [145, 155] L **held**; the ≤ 2e-4 closure clause **not held** (first pass 8.1e-4 on base; 10× runs 4.5e-4 on amp864) |
| A′ (a) | G-A′ PASS (+2.86 %) | **"both" → M23** | reading held; the identity within 0.5 % **not held** (2.86 %: the same paired residual) |
| P (d) | — | sliver readings (i) and (ii) hold on all 7 coupled runs; base (M24 + M25) vs W4b-1f D L4: Δarrest −0.03 L | **held** |
| K (b) | G-K0 PASS | K1: C1-off **holds**, C1-on **fails** → K2: C1-on still **fails** → **"no contact candidate"**; K-hold not run | K1's **held**; K2's (holds on both) **not held**; held-out not tested |
| C3′ (contour, {M23, M24, M25}) | G-C, G-M23 PASS | the reduction **within 10 % at every level** (storage +5.8 / +5.3 / +5.1 %; `overlandsum` +7.9 / +7.7 / +7.1 %); exchange "contact fails" | **held** (both clauses) |
| D (V2b, {M23, M24, M25}) | G-D, G-M23 PASS | arrest **163.515 / 163.886 / 163.657 L**: **outside T′** (8.6 L above it at L4), inside the old [157, 167] | M23 lowers the L4 arrest by 40–55 L: **held** (41.6 L). The full set inside T′ at L4: **not held** |

**What the package establishes.**

1. **V2b's target was biased high by its meter.**
   - On a time-refined rerun of the same three references (10× frames, so also up to 10× smaller steps), ParFlow's own
     `overlandsum` closes against storage. The paired residual is 0.92 L.
   - The gap-lane arrest is **148.961 L**. Manning on the same dense frames gives 148.169 L.
   - The banked value was 159.4 L, the Manning reconstruction on 0.015-d snapshots. The archived runs' own `overlandsum`
     reads 146.578 L. Its time-step sensitivity is 2.4 L.
   - V2b's band by its own rule becomes **[142.8, 155.1] L** (the old rule on the old value: [154.3, 164.5]; the plan's
     banked band [157, 167]).
2. **The footprint double count was the dominant error, and M23 removes it on both constructions.**
   - **On the contour box** the represented reduction falls from 28–33 % above the resolved one (W4b-1f C3) to
     5.1–7.9 % above.
   - **On V2b** the arrest falls from 205.2 to 163.7 L (−41.6 L at L4). It is chunk-converged: the spread over
     L1 / L2 / L4 is 0.37 L.
   - The seal holds: the sealed column changed 2.7–2.9e-6 m³ against its control's 0.0427 m³ (ratio 6.4–6.7e-5).
3. **V2b still misses its re-derived target, high.** 163.7 L against [142.8, 155.1] is 14.7 L above the centre and
   8.6 L above the top. The all-lanes reduction is 153.7 L against the resolved 141.9 (`overlandsum`) / 142.9 L
   (storage): +11 to +12 L (+8 %).
4. **The rainless contact is fixed by depth resolution; the storm contact is not.**
   - K1 (per-layer, per-wall planar columns) turns C1-off from 100.0 / 71.4 L into 65.3 / 42.2 L against the metered
     75.1 / 39.1 L, so it holds.
   - In the storm, neither K1 nor K2 reproduces the resolved fill's gain above its water level. In the filling phase:

     | | the dry faces | the wet faces |
     |---|---|---|
     | metered | −25.7 L (a gain) | +15.7 L |
     | K1 | 0 | +27.1 L |
     | K2 | −3.5 L | +20.8 L |

   - V2b's storm wall exchange stays a loss: +72.8 / +79.2 / +82.2 L against the resolved 68.9 L gain.
5. **M24 + M25 make the partition chunk-converged without the sliver artifact.**
   - The rain-off chunk is never shorter than 0.53 of its predecessors.
   - Its spill rate is at most 1.15× theirs.
   - The arrest is unchanged (−0.03 L).
   - The binned hydrograph's largest excess (2.40 / 2.46 / 2.48 m³/d at 0.150–0.165 d) matches the resolved
     reference's (2.58 m³/d, the same bin). The base run without M23 gives 1.10.

**Bearing.** The two errors of size are now separated:
- **The footprint double count**, about 42 L on V2b, is fixed by M23.
- **A remaining excess** of about 12–15 L, of the same sign, is still unexplained. The leading candidate is the storm
  wall exchange's sign: the represented fill loses 82 L into the loam where the resolved fill gains 69 L. That
  attribution is a hypothesis, not established here.

**The target change is a finding about the reference meter.** It is not a retuning, but it does move V2b's target out
of the region the full set reaches. **D is a registered miss.**

## 1. Stage T — V2b's target on the solver's own outflow (`W4b1g_T.json`, `W4b1g_Tdense.json`)

**The meter.** `overlandsum` per cell per dump interval (ParFlow's boundary outflow, accumulated at every solver step
from the end-of-step pressure, reset at each write: `overlandsum.c`, `solver_richards.c:4030`). The lanes are the
y = W edge row's columns, as the reference series defines them: the gap is columns 0–7.

**The first pass (the archived 40 + 40 frames).**

| run | closure (rain − ΔS − ΔPond − Σ`overlandsum`) | of the rain | gap-lane outflow |
|---|---|---|---|
| amp864 | −0.487 L | 1.1e-4 | 3017.032 L |
| amp86.4 | −1.119 L | 2.6e-4 | 3016.924 L |
| base | +3.498 L | 8.1e-4 | 3163.610 L |

- Each run is within 1e-3. The paired residual is **3.99 L > 1.25 L**, so **G-T FAILS**: "meter not validated", as
  registered. Nothing is booked off the edge row.
- **The diagnosis (deviation 1).**
  - The base residual forms in the first 0.15 d, while its surface first saturates and ponds: −1.47 L at 0.075 d, then
    +3.44 L at 0.15 d.
  - It is flat within ±0.05 L afterwards.
  - The storm / recession restart is exact.
  - So this is the reference solver's own mass balance at ponding onset, not the meter.
- **Reported, not read:** the gap arrest 146.578 L; the band [140.2, 153.0] L.

**The registered fallback: 10× frames** (`T_dense/`). `PF_FRAME_MULT=10` gives dumps every 0.0015 / 0.00075 d. Because
the deck sets the max step and the initial step from the dump, these runs are also time-refined by up to 10×
(deviation 1). Each took 70–74 s.

| run | closure | of the rain | gap-lane outflow | Manning (dense frames) |
|---|---|---|---|---|
| amp864 | −1.963 L | 4.5e-4 | 3017.941 L | 3017.434 L |
| amp86.4 | −1.021 L | 2.4e-4 | 3016.307 L | 3015.615 L |
| base | −1.040 L | 2.4e-4 | 3166.902 L | 3165.603 L |

- The paired residual is **0.92 L ≤ 1.25 L**, so **G-T PASSES** and T reads **"target re-derived"**.
- **The re-derived target.**
  - arrest_ref′ = **148.961 L** (amp86.4: 150.595 L);
  - c′ = 0.709;
  - **T′ = [142.8, 155.1] L.**
- **The meters, side by side.**

  | meter | gap-lane arrest |
  |---|---|
  | dense Manning | 148.169 L |
  | archived `overlandsum` | 146.578 L |
  | archived Manning | 159.405 L |

  - On dense frames the Manning reconstruction agrees with `overlandsum` (0.8 L). The archived Manning's +10 L came
    from sampling a curved hydrograph every 0.015 d.
- **The paired reduction over time** (dense; gap / all lanes): 124.7 / 125.2 L at 0.1 d; 158.0 / 151.1 L at 0.2 d;
  158.5 / 151.2 L at 0.6 d; 149.0 / 141.9 L at 0.9 d. The recession gives back 9.5 L of the storm's reduction.
- **All lanes, end:** `overlandsum` 141.934 L against storage P 142.856 L (the 0.92 L residual).
- **The contour pair** (W4b-1f's resolved C3 sides): the `overlandsum` reduction is 68.348 L against storage 69.531 L.
  The closures are −0.35 / +0.84 L.

## 2. Stage A′ — A re-read on the solver's meter (`W4b1g_A1p.json`)

- **G-A′ passes.** P(storage) is 143.273 L against the `overlandsum` all-lanes reduction of 139.287 L: +2.86 % ≤ 5 %
  (amp86.4: +3.31 %). The represented side is unchanged (≤ 0.21 %), and A2's storm meter is validated.
- **The 2.86 % is G-T's paired residual itself** (P − M = c(base) − c(amp864) = 3.99 L).
- **The reading** is W4b-1f's rule on the archived clause values: **"both"**. That triggers M23.
- **This is a re-reading on a corrected meter, made with the clause values known.** The tests of H-footprint are C3′
  and D, below.

## 3. Stage P — M24 adopted, the sliver rule (M25), the binned hydrograph

- **Every W4b-1g coupled run** uses `capacity_law="axial"` (M24) and `min_chunk_frac=0.5` (M25).
- **(i)** On all 7 coupled runs no chunk ending at the rain switch or at t_end is shorter than half its predecessors.
  The ratios at the switch are 0.57 / 0.96 / 0.64 on D L1 / L2 / L4 and 0.53 / 0.87 / 0.99 on C3′. Under M24 alone
  (W4b-1f D) the sliver was 0.00012 d at L1.
- **(ii)** The rain-off chunk's spill rate is within 1.5× of the three preceding storm chunks' mean on every run.
  The largest ratio is 1.15× (C3′ L2); D L1 gives 3.26 vs 3.36 m³/d.
- **(iii)** The base (M24 + M25) at L4 against W4b-1f's D L4 (M24 alone): Δarrest −0.029 L, Δ storm exchange
  +0.003 L.
- **The binned hydrograph** (the references' frame grid; the OUTCOME metric):
  - **Feature peak** 7.755 / 7.214 / 7.283 m³/d against the control's 7.200, in bin 0.585–0.600 d.
  - **The largest feature − control excess** is +2.40 / +2.46 / +2.48 m³/d at 0.150–0.165 d. The resolved dense
    reference gives +2.58 m³/d in the same bin; its feature peak equals its control's (7.200).
  - The base without M23 gives an excess of +1.10 m³/d.
- **The per-chunk peak (now INTERNAL)** is still 11.8 m³/d at D L1. That is M25's first half-chunk (0.00134 d, 0.57 of
  the nominal): the pond carried from a full chunk is spilled over a shorter chunk. M25 bounds the artifact (×1.8, where
  the sliver gave ×20); it does not remove it. The binned metric does not see it.

## 4. Stage K — the contact model (`W4b1g_K0.json`, `W4b1g_Kdev.json`, `W4b1g_K2dev.json`)

**K1.** Per segment, per side wall, per host layer below the top cell (15 × 2 columns per segment): a planar Richards
column from the wall to its own ring cell, with:
- its own initial state, far pressure (M9) and wall condition — the fill's hydrostatic head where it is submerged or
  in the fill's fringe, a seepage face above;
- no bed contact.

All columns of a run are batched (`PlanarStack`).

**K0 passes (G-K0).**
- **Zero head:** 2.71e-4 m³/d on the contour (≤ 1e-3) and 0 on the flattened pad. The pad's own IC reads 2.00e-3,
  reported (deviation 2: that IC is not still).
- The contour's residual is the represented bed sitting 2.5 mm above the water table (D_eff from the true plane, the
  pit 2.5 mm above it). K1's below-bed columns see it; the lumped contact is closed at V = 0.
- **Batched = per column** to 7.0e-15. **Ledgers** ≤ 1.4e-11.

**K-dev on C1's histories** (the lumped harness reproduces `W4b1f_C_C1r.json` exactly first):

| run, phase | lumped (W4b-1f) | K1 | K2 | metered W (U) |
|---|---|---|---|---|
| C1-off, filling | +100.009 | **+65.332** | +64.763 | +75.065 (0.804) |
| C1-off, drain-down | +71.406 | **+42.166** | +42.026 | +39.143 (1.253) |
| **C1-off rule** | fails | **holds** | **holds** | |
| C1-on, filling | +23.913 | +27.127 | +17.243 | **−10.052** (2.574) |
| C1-on, full | −0.669 | +13.046 | +0.223 | −1.959 (9.457) |
| C1-on, drain-down | +0.578 | +0.383 | +0.383 | +0.291 (0.027) |
| **C1-on rule** | fails | **fails** | **fails** | |

- **K1** reads "vertical wetting under K1", so K2 is built (deviation 3).
- **K2** is K1 plus the ring cells' vertical flux convergence as a source in the seepage-face columns.
- **The final K reading is "no contact candidate"** (deviation 4). K-hold is not run: it is registered only for a
  candidate that holds on dev. No contact change enters C3′ or D.

**What K shows.**
- **Depth resolution fixes the rainless contact.** The lumped model's over-prediction (+33 % / +82 %) becomes −13 % / +8 %.
- **In the storm the resolved fill gains from rain-wetted soil above its water level:**

  | filling phase | the wet faces | the dry faces |
  |---|---|---|
  | metered | +15.7 L | −25.7 L |
  | K1 | +27.1 L | 0 |
  | K2 | +20.8 L | −3.5 L |

  - A horizontal column reaching 0.375 m to a ring cell does not carry that.
  - K2's source makes the near-wall soil follow the ring cell's vertical wetting, but at 0.375 m the soil's own
    lateral drainage keeps it drier than the fill's air entry for most of the storm.
- **Not established:** what would carry the dry-face gain. Candidates (none registered): the near-wall soil's own
  surface infiltration; a nearer far boundary for the dry layers; a 2-D near-wall model.

## 5. Stage C3′ — the contour box with {M23, M24, M25} (`W4b1g_C3p_<lv>.json`)

| | L1 | L2 | L4 | resolved | W4b-1f C3 (current convention), L4 |
|---|---|---|---|---|---|
| storage P, end | 73.564 L | 73.248 L | 73.074 L | 69.531 L | 92.823 L |
| `overlandsum` reduction, end | 73.755 L | 73.643 L | 73.180 L | 68.348 L | 93.064 L |
| within 10 % (both meters) | yes | yes | yes | — | no (+28–33 %) |
| E_x (storage / `overlandsum`) vs the strip 24.92 | +4.03 / +5.41 | +3.72 / +5.30 | +3.54 / +4.83 | — | +23.29 / — |
| exchange: filling / full / drain-down | +13.34 / +33.00 / +6.70 | +14.97 / +34.00 / +6.51 | +15.64 / +34.41 / +6.22 | W −10.05 / −1.96 / +0.29 | +22.01 / +33.05 / +4.73 |
| C1's rule | fails | fails | fails | — | fails |
| sealed column: coupled vs control (G-M23) | 1.35e-6 vs 0.0205 m³ | 1.32e-6 vs 0.0205 | 1.25e-6 vs 0.0205 | — | — |
| host resid / rain; network closure | 8.1e-5; 0 | −2.0e-4; 0 | −1.2e-5; 0 | — | — |
| binned peak vs control (m³/d) | 3.175 vs 3.000 | 3.016 vs 3.000 | 3.000 vs 3.000 | 3.000 vs 3.000 | — |

- **The registered C3′ predictions hold:** reading (i) at every level, and the exchange still fails under the lumped
  contact.
- **Paired zones at the end:** the sump column is −20.45 L (sealed, against its control's gain); the kernel neighbours
  +0.52, the ring +0.53, the rest +2.0 L.
- **The remaining excess, 3.5–5.4 L (5–8 %),** comes with an exchange of the wrong sign in filling and a 34 L "full"
  loss where the resolved fill is nearly still.

## 6. Stage D — V2b with {M23, M24, M25} (`W4b1g_D_<run>.json`, `W4b1g_D_A1.json`)

| | full L1 | full L2 | full L4 | base L4 (M24 + M25) | W4b-1f D L4 (M24) |
|---|---|---|---|---|---|
| **arrest (gap lane, end)** | **163.515 L** | **163.886 L** | **163.657 L** | 205.226 L | 205.255 L |
| inside T′ [142.8, 155.1] | no | no | no | no | — |
| inside [157, 167] (reported) | yes | yes | yes | no | no |
| all lanes, end | 154.099 L | 154.115 L | 153.695 L | 196.358 L | 196.392 L |
| storage P, end (A1) | 153.86 L | 153.54 L | 153.38 L | — | — |
| gap reduction @ 0.2 d | 187.35 L | 178.89 L | 174.24 L | 215.78 L | 215.78 L |
| storm wall exchange (+ = loss) | +72.833 L | +79.217 L | +82.221 L | +93.754 L | +93.752 L |
| storm capture @ 0.6 d | 1555.6 L | 1566.2 L | 1570.9 L | — | 1559.4 L |
| binned peak / max excess (m³/d) | 7.755 / 2.398 | 7.214 / 2.455 | 7.283 / 2.484 | 7.279 / 1.096 | — |
| sealed column: coupled vs control | 2.87e-6 vs 0.0427 m³ | 2.82e-6 vs 0.0427 | 2.74e-6 vs 0.0427 | — | — |
| G-D: host resid / rain; network closure m³; schedule | −1.2e-4; −3.7e-13; yes | −4.4e-4; 1.5e-9; yes | −2.3e-4; 3.0e-9; yes | −2.7e-4; 3.0e-9; yes | — |

- **The registered D readings.**
  - **M23 lowers the L4 arrest by 41.569 L** (prediction 40–55 L: held).
  - **The full set's arrest is outside T′ at every level** (prediction: not held): 163.7 L against T′'s top of 155.1 L.
  - The arrest is chunk-converged (spread 0.37 L against A1's 1.25 L budget).
- **The resolved counterparts** (dense, `overlandsum`):
  - arrest 148.961 L;
  - all lanes 141.934 L (storage 142.856 L);
  - gap reduction at 0.2 d 158.02 L;
  - storm wall flux a 68.9 L gain (A2, the archived run);
  - binned max excess +2.575 m³/d at 0.150–0.165 d.
- **The excess over the reference.** At the end it is +14.7 L (gap) and +11.8 L (all lanes). Mid-storm (0.2 d) it is
  +16 to +29 L, and not chunk-converged (spread 13.1 L).
- **The A1 table (`W4b1g_D_A1.json`).** Its "resolved" column is the archived Manning series. The registered comparison
  is with T′, as above.
  - The storm capture, return and spill are within W5's budgets.
  - The mid-storm outcome quantities are not (dQ_gap at 0.2 d: spread 13.1 L against 1.25 L).
  - The dry contact never opens.

## 7. Deviations (prereg §7, summarised)

1. **T's first pass fails G-T.** The diagnosis (the base reference's mass balance at ponding onset). The fallback's
   construction: `PF_FRAME_MULT`, time-refined, a fresh directory.
2. **K1's construction details**:
   - K0 (i) on the flattened pad;
   - the contour's 2.5 mm bed offset;
   - the batched solver;
   - K1's availability correction;
   - the pad harness's V;
   - the lumped-baseline check.
   Also logged there: T's fallback reading.
3. **K-dev's facts and K2's construction details.**
4. **K2-dev's facts; the frozen set {M24, M25, M23}, the contact lumped; D's matrix.**

## 8. What this establishes, what it does not, and the next choices

**Established:**
- The re-derived V2b target T′ = [142.8, 155.1] L (T, on a validated solver meter, after a registered fallback).
- The footprint double count, and M23's correction of it on both constructions (C3′ within 10 %; V2b −41.6 L; the seal
  checked in ParFlow).
- M24 + M25's partition, with no sliver spike and the arrest unchanged (P).
- That depth-resolved contacts fix the rainless contact (K1 on C1-off).
- That neither K1 nor K2 reproduces the storm's dry-face gain (K-dev).

**Not established:**
- That V2b can reach T′. With {M23, M24, M25} it is 8.6 L above the band's top.
- What the remaining 12–15 L excess is. The storm exchange's sign is the leading hypothesis, untested here.
- A contact model for the storm.
- Any held-out confirmation of K1. K1's rainless improvement rests on the dev set only.

**The choices that need a registration (Arik's call):**
- **(a) Adopt the re-derived V2b target as plan §5's banked value**, replacing [157, 167]: 148.961 L ± 10 % of the
  deficit → [142.8, 155.1] L. This also implies re-deriving V2's target, and any other target built on the Manning
  snapshot meter, the same way.
- **(b) A storm-contact registration.** The near-wall soil's own surface wetting (the top cell beside the trench
  infiltrating into the dry columns), or a nearer far boundary for the layers above the fill. Test bed: C1-on's
  histories. Held-out: K's registered H1–H5, never run.
- **(c) Adopt M23, M24 and M25 as the dense-mode construction** (the footprint seal, the axial cap, the sliver rule),
  with the binned hydrograph as the hydrograph metric.
- **(d) Climb (the 2026-10-02 order).** V4 / V8 and the sparse-mode closure / W5, with V2b's 12–15 L residual carried as
  a known representation finding.

## 9. Cost and reproduction

**Awake compute (per process):** ≈ 1.6 h against the 8 h ceiling.
- T and A′: analysis.
- T's fallback: 70–74 s per reference (three in parallel); 81 s with its reading.
- K0 182 s, K-dev 116 s, K2-dev 68 s.
- C3′: 284 / 473 / 754 s.
- D: 468 / 772 / 1,213 / 1,199 s.

**Wall clock:** the seven coupled pairs ran in parallel lanes, 16:11–16:32.

```
.venv/bin/python parflow/cases/w4b1g.py --stage T,A1p --out ~/parflow-runs/w4b1g
PARFLOW_DIR=~/parflow/install .venv/bin/python parflow/cases/w4b1g.py --stage Tdense --out ~/parflow-runs/w4b1g
.venv/bin/python parflow/cases/w4b1g.py --stage K0,Kdev,K2dev --out ~/parflow-runs/w4b1g
PARFLOW_DIR=~/parflow/install .venv/bin/python parflow/cases/w4b1g.py --stage C3p --levels L1 --out ~/parflow-runs/w4b1g   # L2, L4 likewise
PARFLOW_DIR=~/parflow/install .venv/bin/python parflow/cases/w4b1g.py --stage D --only full_L1 --out ~/parflow-runs/w4b1g   # full_L2, full_L4, base_L4
.venv/bin/python parflow/cases/w4b1g.py --stage W4b1g_summary --out ~/parflow-runs/w4b1g
```

## 10. What was built and the suites

**Built (tests first):**
- **M23:** `HostConfig(seal_footprint=)` with `fbx_field` / `fby_field` (ParFlow's face convention from
  `nl_function_eval.c`: FB at cell i scales the face i | i+1), the deck keys, and `Coupler(footprint_sealed=)`.
- **M25:** `Coupler(min_chunk_frac=)`.
- **K1 / K2:**
  - `exchange/planar_stack.py`: batched planar Richards, equal per column to `RadialRichards(planar)`; one banded solve
    per Newton; the active-set Newton;
  - `Coupler(contact="K1"|"K2")`, with K1's availability correction and placement;
  - `ParFlowHost.vconv`, `vertical_convergence`;
  - the harness's `resolved_vconv`.
- **The binned hydrograph and P's readings.**
- **`PF_FRAME_MULT`** in the reference deck (default unchanged).
- **The T, A′, K, C3′ and D drivers and the evaluator.**

**Suites on the final code:**
- network: 227 passed, 3 skipped, 2 xfailed (232 collected: the prior 210 + `test_w4b1g.py` 22; 21.9 min);
- cases: 207 passed.
