# W4b-2 — the transfer rungs V8, N and V4 on the scoped baseline (2026-10-05)

**Prereg:** `docs/plans/2026-10-05-W4b-2-transfer-V8-V4-N-prereg.md` (`c3f33e6`, committed before any build or run).
Four §7 deviations were each logged before the reading they affect:
1. `e150ffa`: the junction's area capped;
2. `16611a2`: a full drywell's wall head;
3. `daf282b`: N′, the references at ResidualTol 1e-7;
4. `1405425`: the dry-loam V4 runs stopped on cost.

**Authority:** Arik, 2026-10-05: "proceed with d". The sparse closure half of (d) is W5-i, recorded separately
(`validation/sanity/W5-i_dense_vs_sparse__2026-10-05.md`).

**Archive:** `~/parflow-runs/w4b2/`. Every number below is read from there unless another source is named.
- `W4b2_gates.json`, the registered summary;
- `W4b2_posthoc.json`, labelled post hoc (§3.3);
- per run: `W4b2_V8_<run>.json`, `W4b2_Nref.json`, `W4b2_Nref2.json`, `W4b2_N_<lv>.json`, `W4b2_V4_<run>.json`,
  `W4b2_V4long_<run>.json`;
- the run directories and logs.

The references (`validation/sanity/reference_series/`) and earlier archives were read only.

**Units:** m³ unless stated; L = 1e-3 m³. R is soil-only recharge.

## 0. Verdict

1. **W4b-2 does not pass** (`W4b2_gates.json`: `W4b2_passes` false).
2. **V8 (clay, two storms) FAILS as registered**, read at L1 and L2. L1 and L2 agree to ≤ 0.004 on every reading.
   - The open trench's storm-2 / storm-1 delivery ratio **passes**: 1.2728 / 1.2692 in [1.07, 1.37]; the reference is
     1.2225.
   - The vessel in the gap **fails**: S_eq(0.50) 0.9564 / 0.9563 against ≥ 0.98 (reference 0.9870).
   - The blocked trench's storm-2 gain **fails**: 0.0562 / 0.0560 against ≤ 0.05 (reference 0.0166).
   - Post hoc (§1.3, labelled): the blocked vessel's shortfall is the network's sharp storage law on a sloping chain. The
     volume above the lowest rim is 5.0 % of V_max. The reference's sand holds that water in its capillary fringe.
3. **N (the non-filling loam event) reads "construction failure at L2, L4"** as registered.
   - N's own references gave "no target": G-T's per-run clause failed at 2.1e-3 of rain.
   - N′ (deviation 3, tol 1e-7) gives a valid non-filling target: arrest 72.841 L, band [59.1, 86.6] L, the reference
     vessel peaking at 0.484 S_drain, the fill's top layer at most at saturation 0.337.
   - The represented arrest is **inside the band at every level**: 60.62 / 61.15 / 61.07 L, about 12 L below the target.
     The prediction (below by 3–20 L) held.
   - But G-run fails at L2 (host books −2.6e-3 of rain, i.e. −1.49 L) and at L4 (sub-model closure 4.5e-8), so those two
     levels are not interpreted.
4. **V4 (the RC drywell, M5) is not readable as registered.**
   - **Every completed V4 run fails G-run.** Two reasons:
     - the host books on the 3 m boxes: −0.06 % to −0.59 % of rain, with the matched **featureless** controls at
       −0.09 % to −0.77 %;
     - the relative sub-model closure, which is ~1e17 on the empty drywell's inactive slices (a degenerate meter, §3.2).
   - **The dry-loam runs were stopped on cost** (deviation 4): every chunk ran the interface loop to its limit.
   - **Clay is single-level by the registered probe rule:** the clay-dry L1 coupled run took 61 min, over 45.
   - Post hoc (§3.3, labelled, under the RC record's own ≤ 1 % books standard):
     - coupled R comes within the reference by **+2.4 % (clay dry), +1.8 % (clay wet), −1.6 % (loam wet)**;
     - the free-outlet controls are 8–10 % low;
     - **clay's orderings hold**: coupled > control by +64.7 / +73.2 % (reference +47.9 / +52.7 %); dry > wet by
       +23.7 % (reference +22.9 %).
5. **My registration errors**, which made two rungs unreadable:
   - G-run's books clause, ≤ 1e-3 of rain, was copied from the scoped baseline's pad gate without checking the RC decks'
     own books. The RC references close only to ≤ 0.68 %, and the RC record's standard is ≤ 1 %.
   - The relative clauses do not scale to a 576 L storm. N's references and its L2 books failed on solver errors of 1–1.5 L.
   - The sub-model closure clause was added without checking that its relative meter is defined for an inactive slice.
6. **Findings beyond the gates** (§5):
   - the storage law's level pool (V8);
   - the open trench's over-delivery (+29–34 % CQ);
   - the 3 m hosts' mass-balance error at tol 1e-6;
   - the interface loop's non-convergence at the dry-loam first wetting (shared with W5-i's sparse closure);
   - the degenerate closure meter.

## 1. V8 — the clay two-storm pad

### 1.1 The readings

| Run | Level | Ratio CQ₂/CQ₁ | CQ₁ / CQ₂ [m³] | S_eq(0.50) | V_tot/S (0.50) | Storm-2 gain (formula / literal) | Flags | G-run | Wall |
|---|---|---|---|---|---|---|---|---|---|
| open | L1 | **1.2728** ✓ | 0.9622 / 1.2247 | **0.9564** ✗ | 0.9062 | — | 4 | pass | 756 s |
| open | L2 | **1.2692** ✓ | 0.9680 / 1.2286 | **0.9563** ✗ | 0.9059 | — | 2 | pass | 926 s |
| amp | L1 | — | — | 0.9741 | 0.9442 | **0.0562** ✗ / 0.0504 | 1 | pass | 737 s |
| amp | L2 | — | — | 0.9741 | 0.9443 | **0.0560** ✗ / 0.0509 | 1 | pass | 799 s |
| **reference** | | 1.2225 | 0.7454 / 0.9112 | 0.9870 (open) | 0.9734 / 0.9834 | 0.0166 | | | |

**Construction.**
- S_drain is the references' own (0.229755 / 0.209787).
- C_top (clay, the open top cells over the fill): 3.1522 L (23 cells) and 2.8781 L (21 cells).
- Σ V_max = S_eff to 1e-9.

**Gates.**
- G-run passes on every run: books 2.0e-5 to 7.2e-5 of rain, network closure ≤ 5.5e-10 m³, schedule identity.
- The exchange gap after the correction is ≤ 1.1e-15, so the interpretation condition holds.

**Flags.** Open L1 has one first-wetting flag at 0.0567 d with scaled residual 73.4, in R-E's window. The rest are at the
second rain switch (0.306–0.317 d, ≤ 9.2) or late (0.821 d, 1.3).

**Predictions.** Ratio 1.15–1.35: held. S_eq 0.97–1.0: not held. Gain 0.01–0.03: not held. At least one first-wetting
flag at L1: held on the open run, not on the blocked one (whose L1 flag is at 0.315 d).

### 1.2 What the readings say

- **The represented open trench reproduces the second storm's relative delivery** (+3.8 % on the ratio) but not its
  magnitudes. Each window is +29 % / +34 % above the reference's CQ.
  - The open trench's lane arrest is 2.36 m³ against the matched control; the reference's own base is rejected (§0.2 of
    the prereg), so it has no counterpart.
  - Post hoc: the over-delivery is consistent with the W4b-1e review's "gross capture is throughput". A sump line of pits
    takes every drop that reaches column 6, and an open outlet lets it through instead of returning it.
- **Both vessel readings fail by the same mechanism, which is not the contact** (§1.3).

### 1.3 Post hoc (labelled; not registered): where the gap-time vessel loss goes

Read from the L2 archives (`V8_<run>_L2/coupled.npz`) over the dry gap [0.3, 0.5] d:

| Run | ΔV_net | Inflow (pending captures) | Exchange (+ into soil) | Outlet | Overflow returned |
|---|---|---|---|---|---|
| open | −19.5 L | 9.5 L | −1.6 L | **30.6 L** | 0 |
| amp | −10.5 L | 7.4 L | +2.2 L | 0 | **15.8 L** |

- **Blocked:** the loss is overflow, not the wall.
  - The sb3 chain's segment tops fall 0.998 → 0.926 m down the pad. At rest it holds a level pool just under the lowest
    rim: V_seg/V_max at 0.50 d runs from 0.883 (row 0) to 0.993 (the last segment).
  - The volume above the lowest rim is **0.01028 m³ = 5.0 % of V_max**. That alone nearly spends the registered 0.05.
  - The network's storage law is a sharp drainable porosity with no fringe. The reference's sand (h_ae −0.069 m) holds water
    above its table, so its vessel keeps 0.983 of S_drain. This is W4b-1c's M11 free-water/fringe distinction, here
    determining a gate.
- **Open:** the outfall drains the chain toward its lip in the gap. The wall is a small net soil → fill flow.
- **What this means:** V8 fails on the storage law's geometry, not on the contact's pathways (limitation §4.2) or on clay
  (§4.6). A fringe-aware storage law (a new M-number) is the candidate. That is Arik's call.

## 2. N — a non-filling event on the baseline's own construction (loam pad, sb3, 0.08 d storm)

### 2.1 The references

| | N (tol 1e-6) | **N′ (tol 1e-7, deviation 3)** |
|---|---|---|
| arrest_N | 72.833 L | **72.841 L** |
| band (V2b's rule) | [59.1, 86.6] L | **[59.1, 86.6] L** |
| G-T per run (trench / base) | **2.1e-3** ✗ / 6.8e-4 | 1.4e-4 / 6.8e-5 |
| G-T paired | 0.832 L | 0.117 L |
| reading | **no target** | **target** |
| vessel peak / S_drain | 0.483 | 0.484 (at 0.08 d; end 0.396) |
| fill top layer, max mean saturation | 0.337 | 0.337 |

Deck wall time was 69 s per run at 1e-6 and 104–106 s at 1e-7. The tighter tolerance moves the arrest by 0.008 L and the
books by 16×. N's own reading stays **"no target"**.

### 2.2 The represented runs (the scoped baseline exactly; read against N′)

| Level | Arrest | − reference | Inside the band | All-lane reduction | Reduction at rain-off (ref 71.31) | V_tot peak (ref vessel 101.61) | G-run | Wall |
|---|---|---|---|---|---|---|---|---|
| L1 | 60.621 L | −12.220 | yes | 60.658 L | 59.49 | 69.32 L | **pass** | 217 s |
| L2 | 61.154 L | −11.687 | yes | 61.171 L | 60.00 | 71.31 L | **fail**: books −2.59e-3 (−1.49 L) | 338 s |
| L4 | 61.072 L | −11.770 | yes | 61.082 L | 59.60 | 71.81 L | **fail**: sub-model closure 4.5e-8 | 529 s |

- **The reading as registered:** **construction failure at L2, L4.** L1 is inside the band.
- **Prediction:** "below the reference by 3–20 L at every level", and the vessel peak below the reference's. Both held.
- **What the numbers show** (the uninterpreted levels included, and labelled as such):
  - the deficit is set **during the storm**: about −11.8 L at rain-off, unchanged by the end;
  - the recession does not recover it;
  - the represented vessel holds about 30 L less than the reference's at its peak;
  - the miss on N is the early-storm deficit (limitation §4.1) on a non-filling event. It lands just inside V2b's band
    because the band is ±10 % of a large deficit.
- **Lesson** (§0.5): the relative books clause meets a 1–1.5 L solver error on 576 L of rain. W5-i's prereg added an
  absolute floor before its runs.

## 3. V4 — the RC drywell (M5) and the free-outlet control

### 3.1 The runs (ref storm; L1 unless stated)

| Run | R | Reference R | Δ | Overflow / outlet | Books (featureless control) | Closure | Flags | Wall (coupled) |
|---|---|---|---|---|---|---|---|---|
| RC clay dry (probe) | 2.8369 | 2.7702 | +2.4 % | 0.744 / — | −1.91e-3 (−6.30e-3) | 2.0e17 | 4 | **3657 s** |
| RC clay wet | 2.2941 | 2.2541 | +1.8 % | 1.281 / — | −5.6e-4 (−1.71e-3) | 2.2e17 | 1 | 2870 s |
| RC loam wet | 3.3365 | 3.3921 | −1.6 % | 0.254 / — | −3.82e-3 (−7.68e-3) | 3.4e17 | 0 | 2579 s |
| FO clay dry | 1.7223 | 1.8730 | −8.0 % | 0.347 / 1.509 | −3.54e-3 (−5.14e-3) | 4.3e-5 | 2 | 1461 s |
| FO clay wet | 1.3243 | 1.4765 | −10.3 % | 0.405 / 1.843 | −1.02e-3 (−8.8e-4) | 9.4e-10 | 0 | 981 s |
| FO loam wet | 2.2753 | 2.4740 | −8.0 % | 0.255 / 1.068 | −5.87e-3 (−6.63e-3) | 1.3e-6 | 0 | 1020 s |
| FO loam wet L2 | 2.2718 | 2.4740 | −8.2 % | 0.255 / 1.069 | −5.32e-3 (−5.49e-3) | 1.9e-6 | 0 | 1432 s |
| RC loam wet L2 | 3.3418 | 3.3921 | −1.5 % | 0.254 / — | −5.30e-3 (−5.41e-3) | 7.9e17 | 0 | 3440 s |
| RC / FO loam dry, L1 / L2 | stopped (deviation 4) | | | | | | | |

**Every listed run fails G-run.** The exchange gap after the correction is ≤ 5e-15 on every run, and the network closure
is ≤ 4e-12 m³.

In the RC runs the drywell fills: peak = V_max, 0.0517 m³. It ends at 9.4 / 17.1 / 8.8 L. The channel peaks at 103.3,
112.1 and 90.1 L against its 103.6 / 112.3 / 103.6 L.

**The registered reading** (`W4b2_gates.json`): every clay and loam criterion is unreadable or missing, so **V4 does not
pass**. Clay was to be read at L1 alone, because the probe's 61 min exceeded 45.

### 3.2 Why every run fails G-run

1. **The 3 m hosts' own books.**
   - The residual builds steadily through the run (FO loam wet: −0.24 L at 0.01 d, −13 L at 0.3 d, −24 L at 0.9 d on the
     featureless control). It is not an initial-condition offset.
   - It is negative, so the meters account for more water than the rain; it is not an unmetered outflow (`subsurf_out` is
     never metered, but would have the other sign).
   - Featureless and coupled hosts share it, and so do the RC references (≤ 0.68 %). G0 recorded the same kind of error
     at tol 1e-6 on dry 3 m boxes, and that tol 1e-7 cuts it about 21× (G0 record §7.15).
2. **The relative sub-model closure is degenerate on the empty drywell.**
   - It is |dS − (I_wall − I_far)| / max(|dS|, |I_wall|, 1e-30), RadialRichards' own formula.
   - It exceeds 1e-8 only while the drywell is empty and exchanging nothing (V 0, exchange 0, from 0.0035 d), where it
     divides round-off by the floor.
   - The lumped channels' closure is ≤ 1.05e-9 (clay wet) and 1.37e-6 (loam wet).

### 3.3 Post hoc (labelled; not registered): V4 under the RC record's own books standard

`W4b2_posthoc.json`: |books| ≤ 1 % of rain, without the relative closure clause.

| | Coupled / control | Reference | Dry / wet | Reference | Reading |
|---|---|---|---|---|---|
| clay, L1 | **+64.7 %** (dry), **+73.2 %** (wet) | +47.9 %, +52.7 % | **+23.7 %** | +22.9 % | orderings hold |
| loam | not run (dry stopped) | | not run | +1.1 % | — |
| loam wet alone (from the run JSONs; not a registered criterion, so not in `W4b2_posthoc.json`) | +46.6 % at L1 (3.3365 / 2.2753), +47.1 % at L2 (3.3418 / 2.2718) | +37.1 % | — | | the sign holds at both levels |

- **The coupled RC construction reproduces the resolved recharge to 1.6–2.4 %.** That is the drywell (M5) with the scoped
  baseline's rules transferred.
- **The represented free-outlet control is 8–10 % low.** So coupled/control overshoots the reference by 10–20 points:
  above the registered prediction (+20–60 %) on clay.
- **What this does not establish:** a registered V4 reading. Loam's dry-wet ordering, the one tight criterion, was never
  computed.

### 3.4 The long storm (informative; RC coupled, L1; `W4b2_V4long_<run>.json`)

| Run | R | Reference R | Δ | Overflow (reference) | Books (featureless) | Flags | Wall |
|---|---|---|---|---|---|---|---|
| clay dry | 4.7062 | 4.6180 | +1.9 % | 2.471 (2.5446) | −1.28e-3 (−4.18e-3) | 4 | 3997 s |
| clay wet | 3.6800 | 3.7057 | −0.7 % | 3.481 (3.4458) | −3.1e-4 (−1.54e-3) | 19 | 4706 s |
| loam wet | 6.1706 | 6.2267 | −0.9 % | 1.025 (0.927) | −4.00e-3 (−6.48e-3) | 4 | 2932 s |
| loam dry | not run (deviation 4) | 6.5057 | | | | | |

- Every one fails G-run on the drywell's degenerate closure; clay dry and loam wet also fail on books.
- Informative only: clay dry over wet is +27.9 % (reference +24.6 %).
- **Across six RC coupled runs on two storms, R lies within −1.6 % to +2.4 % of the resolved references.**

## 4. Deviations, gates, costs

**Deviations** (prereg §7). Each was logged before its reading:
1. The junction's area is capped at A_v: the switched rule has no root (test).
2. A full drywell's head is the channel's level.
3. N′, the references at tol 1e-7.
4. The dry-loam V4 runs stopped.

**One build fix found at run time:** the first V4 launch stopped at construction on a column-level seal check (`5892584`).
No run had begun.

**Costs:**
- V8: 12–15 min per pair at L1–L2 (≤ 20 / 40 predicted).
- N_ref: 69–106 s.
- N: 4–9 min.
- V4 L1: 16–61 min coupled (≤ 15 predicted: up to 4×, a cost finding).
- Dry loam: 24 host runs per chunk from chunk 18–19, about 19 h projected.
- Overnight 2026-10-05/06 the long runs made almost no progress (§7). The machine slept under `caffeinate -s`,
  which holds only on AC power.

**Suites (final code, 2026-10-06):** network/tests 329 passed, 3 skipped, 2 xfailed; parflow/cases 207 passed. `test_w4b2.py` has 44 tests and `test_w5i.py` 9.

## 5. Findings for the next registration (Arik's call)

1. **The storage law:** a level pool on a sloping chain loses the fill's fringe storage. That decides V8. A
   fringe-aware level law (W4b-1c's M11 operator made constitutive) is the candidate.
2. **The 3 m hosts' books:** ParFlow's mass-balance error at tol 1e-6 on dry 3 m boxes is 0.1–1.6 % of rain, and the
   featureless controls show it. A re-registration of V4 (and W5-i) on hosts at tol 1e-7 is the measured remedy. The books
   standard should be the references' own (≤ 1 %, or an absolute floor).
3. **The interface loop at a dry first wetting:**
   - in dry loam (−150 m), V4's coupled and control runs both hit `FEEDBACK_1D`'s limit every chunk from about chunk 18;
   - W5-i's sparse closure hits it from chunk 0;
   - R-E saw clay's version at L1 with four flags;
   - this is the one obstacle to dry-antecedent runs and must be addressed before V4 loam or any season.
4. **The closure meter:** RadialRichards' and PlanarStack's relative closure needs |I_far| and a floor in its denominator,
   or an absolute form. It is a diagnostic fix.
5. **The open trench's over-delivery** (+29–34 % CQ through the meter plane): the capture's throughput with an open
   outlet. It deserves a delivery-side check on V3-type open rungs.

## 6. What is not established

- A registered V4 reading.
- A loam dry-wet ordering.
- N as a pass.
- Clay on the feedback loop beyond V8's chunk convergence.
- Any spatial-convergence result.
- Any validation of M5's slices beyond R's magnitude (post hoc).

## 7. The runs in flight at close

All registered runs that were not stopped finished: the four ref-storm loam-wet runs at L2, and the three long storms (§3.4).
None changes a registered reading. The loam L2 criteria need the stopped dry-loam runs.

The overnight stall (2026-10-05 18:30 to 2026-10-06 07:56): the in-flight lanes advanced 0–9 chunks in 13 h. They resumed
at full rate on their own. Their wall times above (`perf_counter`) **exclude** it: `perf_counter` does not advance while the Mac
sleeps. That a run spanning the night reports 67 min is itself evidence the machine slept.

## 8. The scoped baseline's limitations (§4), as this package touched them

1. **Transient timing:** N's −12 L is set by rain-off and not recovered. V8's windows pass on the ratio only.
2. **The contact pathways:** not what V8 failed on (§1.3). V4's coupled R is within 2.4 %. This is not a pathway
   validation.
3. **Storage beyond full capacity:** V8 drying and re-wetting fails on the storage law. N is non-filling, and the deficit
   is not M26's.
4. **The reference:** N needed tol 1e-7 to pass G-T. The RC references close to ≤ 0.68 %.
5. **The numerics:** the 3 m hosts' books; the interface loop's dry-soil non-convergence; the degenerate closure meter.
6. **The soil:**
   - V8's clay results are chunk-converged.
   - Clay's V4 ordering holds post hoc.
   - The W4b-1d clay flags appear at first wetting: one flag on V8 open L1, four on V4 clay dry.
