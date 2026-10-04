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

   > **Review 2026-10-04 (§11.5, §11.6):** M23 removes only part of the double count: the loam below the top cell on
   > the 19 sump rows (42.7 L static at L4). A residual double count of 14.1 L remains, in the sump's top cells and in
   > rows 19–20. The −41.6 L is the effect of a compound intervention.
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

   > **Review 2026-10-04 (§11.1, §11.5):** narrowed. K1 meets the rainless development criterion, with no held-out
   > test. The table above compared different interfaces. On the layers K covers (below the top cell), the resolved
   > filling flux is a +10.8 L loss, the same sign as K1 / K2. The matched above-fringe target is −7.1 L, not −25.7 L.
   > V2b's +82 L against the resolved gain is not matched either: the resolved gain sits in the top layer
   > (−75.7 L dense), and layers 6–14 read −12.8 L.
5. **M24 + M25 make the partition chunk-converged without the sliver artifact.**
   - The rain-off chunk is never shorter than 0.53 of its predecessors.
   - Its spill rate is at most 1.15× theirs.
   - The arrest is unchanged (−0.03 L).
   - The binned hydrograph's largest excess (2.40 / 2.46 / 2.48 m³/d at 0.150–0.165 d) matches the resolved
     reference's (2.58 m³/d, the same bin). The base run without M23 gives 1.10.

   > **Review 2026-10-04 (§11.2):** narrowed to the end arrest and the binned metric. The 0.2-d reduction (−4.6 L from
   > L2 to L4) and the storm exchange (+3.0 L) are not chunk-converged. M25 bounds the per-chunk spike (11.8 m³/d at
   > L1) but does not remove it. The represented curve runs 28.5 L below the reference at 0.129 d.

**Bearing.** The two errors of size are now separated:
- **The footprint double count**, about 42 L on V2b, is fixed by M23.
- **A remaining excess** of about 12–15 L, of the same sign, is still unexplained. The leading candidate is the storm
  wall exchange's sign: the represented fill loses 82 L into the loam where the resolved fill gains 69 L. That
  attribution is a hypothesis, not established here.

> **Review 2026-10-04 (§11.6):** this leading hypothesis is withdrawn. Over matched control volumes the end storage
> excess (+10.5 L at L4) is a residual footprint double count (+14.0 L), partly offset by recession redistribution
> (−3.6 L). At rain-off the soil outside the footprint is saturated on both sides, so the storm exchange's sign does
> not enter rain-off storage on this event.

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

> **Review 2026-10-04 (§11.1):** the dry-face comparison above is withdrawn as unmatched. The −25.7 L included −20.8 L
> in the top layer, which K does not model. On K's layers and K's fringe split, the resolved C1-on filling flux reads
> −7.087 L above the fringe (K1 0, K2 −3.517) and +17.850 L in the fringe or submerged (K1 +27.127, K2 +20.760). Net it
> is +10.763 L, the same sign as K1 and K2. "Depth resolution fixes the rainless contact" → K1 meets the rainless
> development criterion. K's registered reading stands.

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

> **Review 2026-10-04 (§11.3, §11.1):** C3′ L1 has one flagged booked chunk: index 8, ending 0.025172 d, scaled
> residual 3.216. L2, L4 and every D run have none. "Wrong sign in filling" compared against the all-layer meter; below
> the top cell the resolved filling flux is a +10.8 L loss.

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

> **Review 2026-10-04 (§11.4):** the corrected table is `W4b1g_D_A1_v2.json`. It compares against T′'s meter (end-gap
> discrepancy 14.696 L, where the superseded column read 4.252 L), with storage components and the whole-curve gap.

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

> **Review 2026-10-04 (§11):** narrowed and revised.
> - T′ is a named finite-resolution reference (§11.4).
> - M23's correction is partial (§11.6).
> - K1 meets the rainless development criterion; it does not "fix" the contact.
> - "Neither K1 nor K2 reproduces the storm's dry-face gain" compared unmatched interfaces (§11.1).
> - Not established, revised: the identifiable part of the remaining excess is footprint accounting, not the storm
>   exchange's sign (§11.6).
> - The choices are revised in §11.7.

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

## 11. Codex review integration (2026-10-04)

**The review.** `validation/sanity/W4b-1g_critical_review__2026-10-04.md` (untracked, like every review file).

**How it was integrated.**
- Every number in the review was recomputed from the archives by two new read-only stages:
  `w4b1g.py --stage review` and `--stage review_storage`.
- They wrote three new files beside the cited ones: `W4b1g_review.json`, `W4b1g_D_A1_v2.json` and
  `W4b1g_review_storage.json`.
- No gate, registered reading, target, prediction or cited archive changed. No native solver ran.
- Corrections to the text above are marked in place ("Review 2026-10-04"), with the original wording kept.

**Disposition.** No pushback on the facts.

| # | review finding | reproduced | disposition |
|---|---|---|---|
| 1 | the contact comparison included the top layer, which K1 / K2 exclude | yes, every value | accepted. K's registered FAIL stays. "Opposite sign" and the −25.7 L dry-face target are withdrawn (§11.1) |
| 2 | the end arrest is converged; the storm response is not | yes | accepted. §0 item 5 narrowed (§11.2) |
| 3 | C3′ L1 has an undisclosed interface flag | yes | accepted, and disclosed (§11.3) |
| 4 | T′ is justified as a finite-resolution reference; A1's resolved column is superseded | yes | accepted. `W4b1g_D_A1_v2.json` written (§11.4) |
| 5 | the M23 and K1 claims are broader than the evidence | yes (incl. the barrier counts) | accepted. Wording narrowed (§11.5) |
| 6 | the next package: interface accounting before any new contact | — | accepted, and sharpened by a matched storage decomposition (§11.6, §11.7) |

### 11.1 The contact comparison (review §1)

**The resolved walls by layer** (`W4b1g_review.json` → `contact`, `pad`):
- Volumes in L; + = fill → soil.
- The all-layer column reproduces the published meter to 1e-12 m³.

| reference / interval | all layers | top layer | below the top cell |
|---|---|---|---|
| contour C1-on, filling | −10.052 | −20.815 | **+10.763** |
| contour C1-on, full | −1.959 | −1.124 | −0.835 |
| contour C1-on, drain-down | +0.291 | −0.020 | +0.311 |
| contour C1-off, filling | +75.065 | +0.296 | +74.769 |
| contour C1-off, drain-down | +39.143 | +0.003 | +39.140 |
| pad amp864, archived storm | −68.880 | −73.884 | +5.003 |
| pad amp86.4, archived storm | −15.586 | −41.658 | +26.072 |
| pad amp864, dense storm | −69.585 | −75.721 | +6.136 |

- **K1 and K2 model only the layers below the top cell** (`coupler.py`: `_kK = np.arange(cfg.nz - 1)`).
  - On that interface the resolved C1-on filling flux is a **+10.763 L loss**. That is the **same sign** as K1's
    +27.127 L and K2's +17.243 L.
  - K1 over-predicts it by 16.4 L, K2 by 6.5 L.
  - §0 item 4 and §4 called the contacts' sign wrong in the storm's filling. That compared them with a total that
    includes the top layer's −20.815 L gain. **Withdrawn.**
- **The wet / dry table (§0 item 4, §4; prereg deviation 4) mixed definitions.**
  - It split the faces at the water level, and its −25.719 L "dry faces" contained −20.824 L in the top layer.
  - Deviation 4's "the contrast is of size, not of definition" is wrong for that reason.
  - On K's own split, below the top cell, C1-on filling reads:

    | part | resolved | K1 | K2 |
    |---|---|---|---|
    | above the fringe (zc > fill head + 1/14.5 m: K's seepage faces) | −7.087 | 0 | −3.517 |
    | in the fringe or submerged (K's head faces) | +17.850 | +27.127 | +20.760 |

  - **The matched dry-face target is −7.1 L, not −25.7 L.** K2 carries half of it.
- **These partitions have no uncertainty attached.**
  - C1's rule takes the whole fill's closure U (2.574 L on C1-on filling) as its tolerance. That is not an error bound
    on a subset of faces.
  - The meter uses the box's mean fill head, while K uses each segment's own. The frame sampling differs too.
  - So these numbers locate the comparison. They do not re-read K. **K stays "no contact candidate"; K1 and K2 fail
    C1's rule as registered.**
- **The rainless comparison (C1-off) is unchanged.** Its top layer carries +0.296 / +0.003 L.
- **The lumped model's band.**
  - The lumped contact places its exchange in layers 6–14 (`cfg.band_layers()`).
  - On the dense pad storm the resolved walls give: layers 0–5 +18.977 L; layers 6–14 −12.841 L; the top layer
    −75.721 L.
  - V2b's lumped storm exchange (+82.221 L at L4, all in layers 6–14) therefore differs in sign from the resolved
    −12.841 L in the same band. But the wall / bed geometry and the trench's length are not matched either.
  - The fill's end face (row 21) passes +5.324 L of the resolved total (dense). The contour's ends are domain
    boundaries.
- **The top layer's inflow (−75.7 L, dense storm)** is where the resolved fill gains from rain-wetted soil.
  - In V2b the sump's top cell is an active host cell that captures through its pond.
  - How much of that inflow the represented capture already carries is not established.
  - Adding the full-wall gain to the contact could count it twice.

### 11.2 What converged (review §2)

Read from `W4b1g_D_full_<lv>.json`, `W4b1g_review.json` and `W4b1g_D_A1_v2.json` (volumes in L):

| | L1 | L2 | L4 | L2 → L4 | dense reference |
|---|---|---|---|---|---|
| arrest, end | 163.515 | 163.886 | 163.657 | −0.229 | 148.961 |
| gap reduction @ 0.2 d | 187.351 | 178.888 | 174.239 | −4.649 | 158.023 |
| gap reduction, recession increment | −17.512 | −16.772 | −11.297 | +5.475 | −9.525 |
| storm wall exchange (+ = loss) | +72.833 | +79.217 | +82.221 | +3.004 | W −69.585 |
| largest \|represented − dense\| gap reduction, on the union of times | 30.852 @ 0.597 d | 27.985 @ 0.129 d | 28.549 @ 0.129 d | — | — |

- **The end arrest is chunk-converged (spread 0.370 L); the storm response is not.**
  - The 0.2-d reduction moves 4.649 L at the last halving, above the registered 1.25 L budget. The storm exchange
    moves 3.0 L.
  - Matching the binned hydrograph's largest excess (§3) does not establish the whole hydrograph. The represented
    reduction runs 28.5 L below the reference at 0.129 d (L4), and 14.7 L above it at the end.
- **The per-chunk peak** at L1 is 11.8 m³/d, in M25's first shortened chunk (§3). M25 bounds that artifact; it does not
  remove it. §0 item 5's "without the sliver artifact" is narrowed to the binned metric.
- **Carried forward:**
  - Report the whole cumulative reduction curve, the storm and recession increments and the storage components beside
    every endpoint (`W4b1g_D_A1_v2.json` does this).
  - The endpoint residual is not a bound at other times or for other storms (V8's second storm).
  - In W5, compare dense and sparse first at a common, sufficiently accurate interval. A longer sparse interval is a
    separate accuracy / cost comparison.

### 11.3 The undisclosed flag (review §3)

- **C3′ L1** (`C3p_L1/coupled.npz`; `W4b1g_review.json` → `runs`) has one flagged booked chunk out of 191:
  - index 8, ending at 0.025172 d;
  - scaled residual 3.216 against a threshold of 1;
  - 8 iterations on the booked attempt, 2 halvings.
- C3′ L2 / L4 and all four D runs have no flags.
- G-C's registered clauses are on the books, so G-C stands. The record does not claim that every interface solve
  converged.
- No replay was run: no conclusion rests on C3′ L1 alone, since L2 and L4 carry the same reading.

### 11.4 The target (review §4)

- **Reproduced** (`W4b1g_review.json` → `target`; `W4b1g_Tdense.json`):
  - the dense closures are −1.963 / −1.021 / −1.040 L (amp864 / amp86.4 / base), and the paired residual is 0.923 L;
  - the arrest moves +2.383 L from the archived runs to the dense ones;
  - amp864's closure grows in magnitude with refinement (−0.487 → −1.963 L).
- **T′ is a named, time-refined reference result** (148.961 L, [142.8, 155.1] L), **not a demonstrated continuum
  target.** One refinement and a mass closure do not bound the remaining error from the time step or the lane
  partition. D's miss (8.557 L above T′'s top at L4) stands.
- **The dense wall meter** (`pad.amp864_dense`):
  - storm: W −69.585 L (archived −68.880), whole-fill closure −0.426 L (archived +9.266 L);
  - recession: W −11.107 L (archived −10.635), closure +0.597 L.
- **`W4b1g_D_A1.json`'s resolved column is the superseded Manning series.** Its end-gap discrepancy reads 4.252 L there
  against 14.696 L on T′'s meter.
  - `W4b1g_D_A1_v2.json` is the corrected table: represented L1 / L2 / L4 against the dense `overlandsum` and storage.
  - It covers 0.1 / 0.2 / 0.3 / 0.6 / 0.9 d, the storm and recession increments, the whole-curve gap, the paired
    storage with its components at rain-off and at the end, and the wall exchange with the dense meter by layer.
  - The archived `overlandsum` and the superseded Manning values are beside each row.
  - The old file is kept as cited.
- **The other Manning-based targets** (V2's among them) need the same meter audit before they judge a construction.

### 11.5 What M23 and K1 establish (review §5)

- **The barrier fields reproduce** (`W4b1g_review.json` → `runs.barriers`):
  - V2b's L4 host: 570 reduced x faces, 15 y faces, 19 liner faces;
  - the contour's L4 host: 300 / 0 / 10.
- **M23 is a compound intervention.**
  - It removes host storage and transport in the sump column below the top cell, and moves the exchange to the
    neighbours.
  - The −41.569 L at L4 is the effect of that intervention, not an independently measured storage error.
  - Full-depth sealing also removes saturated transport through the column. Its equivalence to a permeable fill is not
    established.
  - §11.6 isolates its static part: 42.672 L.
- **K1.** "K1 meets the rainless development criterion (C1-off)" replaces "depth resolution fixes the rainless contact".
  - K1 changed several things together: the initial state, depth resolution, wet / dry state sharing, wall geometry and
    bed treatment.
  - The held-out runs were not run.
- **K0's flattened-pad check** verifies an equilibrium construction, not the physical pad's equilibrium.

### 11.6 New: the paired storage over matched control volumes

**Why.** The review asked for storage components beside the endpoints (§2) and cautioned against assigning the
remainder to the contact (§5).

**What was computed.** `--stage review_storage` → `W4b1g_review_storage.json`:
- The paired storage P (feature − control: host + network + pending + pond) of each D run and of the dense reference.
- P is split over matched volumes.
  - **The resolved fill** is FILL_BOX: the fill cells by permeability, rows 0–20, columns 22–25, all 16 layers
    (0.25 × 4.2 × 1.0 m).
  - **The represented footprint** is column 6. It is split three ways:
    - the sump line's rows 0–18 below the top cell (M23's sealed cells);
    - their top cells;
    - rows 19–20. These lie inside the last segment, which covers rows 18–20, but have no sump cells; row 19 is the
      exit cell.
  - The resolved fill is split the same way.
- Per row, the two footprints hold the same loam: 2.704 L per row in the controls at rain-off.

| term, L (+ = the represented side holds more) | full L4, rain-off | full L4, end | base L4 (no M23), end |
|---|---|---|---|
| network content − the fill's rise | −0.118 | −9.644 | −9.558 |
| footprint below the top cell, rows 0–18 (M23's sealed cells) | +0.001 | +0.003 | +42.672 |
| footprint top cells, rows 0–18 | +8.708 | +8.629 | +8.631 |
| footprint rows 19–20 | +5.408 | +5.410 | +5.410 |
| soil outside the footprint | 0.000 | +6.087 | +6.111 |
| pond | +0.927 | +0.043 | +0.040 |
| **P_rep − P_res** | **+14.927** | **+10.527** | **+53.306** |

**L1 and L2** have the same footprint terms.
- At rain-off the excess is +21.698 / +20.564 L. Of that, the pond is +5.792 / +4.597 L and the network +1.788 /
  +1.849 L, from the pond and the pending capture of M25's shortened rain-off chunk.
- At the end it is +11.003 / +10.685 L.

**What this shows.**
- **At rain-off the soil outside the footprint is saturated on both sides.** Its minimum saturation is 1.0 and the
  outside term is 0.000 L.
  - On this event, the storm's wall exchange, of either sign, does not enter rain-off storage.
  - The rain-off excess (+14.9 L at L4) is the footprint terms (+14.1 L) plus the ponds.
- **M23 did not remove the whole footprint double count.**
  - The network's V_max = S_drain = 0.210 m³ is the rise of the whole fill box: 21 rows, full depth.
  - The represented host still keeps loam storage in two places:
    - the 19 top cells over the sump line (8.7 L);
    - rows 19–20 of the sump column (5.4 L).
  - These are the same kind of term M23 removed (42.7 L). They stay constant through the run (+14.0 L at the end).
- **At the end, dynamic terms partly offset it.**
  - The represented network holds 9.6 L less than the resolved fill.
  - The represented soil outside the footprint holds 6.1 L more.
  - The resolved fill draws water from the soil in the recession (−11.1 L through its walls, dense meter). V2b's
    network loses +4.1 L to the soil.
- **From storage to the arrest** (L4, end). The gap-lane excess of 14.696 L =
  - the storage excess, 10.527 L;
  - plus the two closures, 1.233 L (represented all lanes − P = +0.311 L; resolved −0.922 L);
  - plus the lane split, 2.935 L (gap − all lanes: represented 9.962 L, resolved 7.027 L).
- **What changes.** The "leading hypothesis" of §0 and §8 — the storm wall exchange's sign — is withdrawn.
  - The identifiable part of the end excess is a residual footprint double count, about 14 L.
  - Recession redistribution offsets about 3.6 L of it.
- **Not established:** that removing the double count would bring V2b into T′.
  - Sealing the top cells interacts with capture: the top cell is where the pond drains into the network.
  - Rows 19–20 include the exit cell.
  - Either change is a construction choice for a registration, with the arrest predicted, not fitted.

### 11.7 The next package and the choices (review §6)

**The revised order** (the review's §6, with §11.6):
1. **Interface accounting from the existing archives.** §11.1, §11.4 and §11.6 begin it.
   - Meter, with the same masks and wet / fringe / dry definitions on both sides:
     - the resolved top layer's lateral inflow;
     - the vertical cut below it;
     - the contact's depth range;
     - the deeper faces;
     - the trench end.
   - Close matched control volumes, not only the whole fill.
   - **Add the footprint's complete accounting.** Decide which of the fill's 21 × 16 cells the network's S_drain stands
     for. Those host cells must then hold no loam storage (the top cells, rows 19–20, the exit cell).
2. **Locate the remaining contact error before choosing a new contact.**
   - Compare on C1-on and C1-off:
     - the resolved wall-adjacent and ring pressure profiles;
     - their vertical flux convergence;
     - the fill-side pressures the contact imposes at the same depths.
   - A nearer far boundary only as a measured mapping correction.
3. **Freeze at most one justified correction, then test it on H1–H5.**
   - H1–H5 keep their held-out status, and the old registered failures are retained.
   - Any added rain or vertical supply has one owner in the capture / contact accounting.
4. **Confirm once, then broaden.**
   - One confirmation at L1 / L2 / L4, against endpoint and time-resolved budgets.
   - Otherwise carry {M23, M24, M25} into V4 / V8 as a provisional construction, with its contact, transient, footprint
     and clay limitations named.
   - Test the sparse closure first against the same construction and clock.

**The record's §8 choices, revised:**
- **(a)** Adopt T′ as V2b's target **as a named finite-resolution reference** (148.961 L, [142.8, 155.1] L). Audit the
  other Manning-based targets through the same meter before they judge a construction.
- **(b)** Replaced. No storm-contact registration first: begin with the interface and footprint accounting (steps 1–2).
- **(c)** Adopt {M23, M24, M25} plus the binned hydrograph as the **scoped** dense baseline, not a validated default.
  M23's footprint is incomplete (§11.6).
- **(d)** Climb with the limitations named. The end residual is a footprint finding plus unresolved transients, not a
  12–15 L contact residual.

### 11.8 Files

- **Code.**
  - `w4b1g.py`: `wall_layer_partition`, `curve_gap`, `flag_table`, `barrier_counts`, `table_A1_v2`,
    `paired_decomposition`, and the stages `review` and `review_storage`.
  - `test_w4b1g.py`: +5 tests (27 passed, 55 s). Cases: 207 passed.
  - No library code changed.
- **Archives** (new, beside the cited ones): `W4b1g_review.json`, `W4b1g_D_A1_v2.json`, `W4b1g_review_storage.json`,
  `review.log`, `review_storage.log`.

```
.venv/bin/python parflow/cases/w4b1g.py --stage review,review_storage --out ~/parflow-runs/w4b1g
```
