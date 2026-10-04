# W4b-1h — the footprint's complete accounting, the trench interface, and where the contact errs (2026-10-04)

**Prereg.** `docs/plans/2026-10-04-W4b-1h-footprint-interface-contact-location-prereg.md` (`08c61b8`, before any build or
run). §7 has one deviation (`43639c9`).

**Authority.** Arik's "proceed" (2026-10-04) on the W4b-1g record's revised order (§11.7).

**Archive.** `~/parflow-runs/w4b1h/`. `W4b1h_gates.json` holds every gate and registered prediction. The per-stage JSONs
are `W4b1h_I1.json`, `W4b1h_I2.json`, `W4b1h_I2_M26.json`, `W4b1h_L.json`, `W4b1h_C3pp_<lv>.json`, `W4b1h_D_<run>.json`,
`W4b1h_D_storage.json` and `W4b1h_D_A1.json`. W4b-1g's archives were read only.

**Units.** Volumes in L (1 L = 1e-3 m³). Wall fluxes + = fill → soil. The represented exchange + = network → host.

## 0. Verdict

1. **M26 completes the footprint, and V2b's end arrest now lands on the reference.** M26 does two things: it seals the
   sump column's rows 19–20 below the top cell, and it deducts the 21 open top cells' loam capacity (9.625 L) from V_max.
   - V2b's gap arrest is **149.744 / 149.790 / 149.904 L** at L1 / L2 / L4: a spread of 0.161 L, down 13.8–14.1 L from
     W4b-1g.
   - That is inside T′ [142.8, 155.1] and the registered [146.7, 152.7] at every level, 0.94 L above the dense
     reference (148.961 L) at L4.
   - All lanes: 140.753 L against the reference's 141.934 L.
   - Attribution at L4: the tail seal −5.10 L, the capacity deduction −8.66 L.
   - Every D prediction holds. The rain-off storage excess at L4 is +0.83 L (it was +14.93 L).
   > **Review 2026-10-04 (§10.2):** scoped. M26 completes the footprint **at full storage**. The 21 top cells
   > saturate by 0.05 d while the vessel is still filling, and the scalar deduction removes C_top only when the vessel
   > is full. M26 is not a general storage law for partial filling, drying or repeated events.
2. **The contour box confirms it on a geometry M26 was not derived from.**
   - Its remaining footprint term is the 10 top cells' loam: +4.47 L at every level, equal to their capacity (4.468 L).
     It is 111–126 % of C3′'s excess.
   - With M26, C3″'s end storage P is 69.211 / 68.903 / 68.723 L against the resolved 69.531 L (−0.5 / −0.9 / −1.2 %).
     `overlandsum` is within +1.6 %.
3. **The interface's pathways are wrong even where the storage is right** (I-2, the storm at L4).
   - The resolved fill takes 140.6 L from the surface and **gains 75.7 L laterally in its top layer** from the soaked
     topsoil. Below the top layer it gains 12.8 L in the contact's depth range and loses 19.0 L through the deeper walls.
   - The represented network takes 291.9 L net from the surface (capture − return) and **loses 82.2 L in the band**. It
     has no top-layer lateral pathway (−0.5 L) and no deeper pathway.
   - The storage agrees at rain-off only because the soil outside the footprint is saturated on both sides.
   - Both models circulate water along the trench. The resolved fill carries about 655 L across the face between rows 18
     and 19 and discharges 621 L at rows 19–20. The represented network returns 1,279 L at the exit.
   > **Review 2026-10-04 (§10.3):** the comparison mixes boundaries. "291.9 L net from the surface" is the net transfer
   > into the network, a below-top position. At like positions, the surface intake is 303.4 vs 140.6 L and the transfer
   > below the top layer is 291.9 vs 191.7 L. The band values include the trench end (+2.9 L each). On the side walls
   > alone, the storm's layers 6–14 gain 15.7 L and layers 0–5 lose 16.1 L. The sign problem survives.
4. **K1's C1 error is located by the replay, but the registered reading is "mixed", not the predicted "soil
   column".** The registered prediction is not held.
   - Without rain (C1-off), imposing the resolved fill's own head at the wall reproduces the resolved walls closely:
     filling 74.18 vs 74.77 L, drain-down 39.29 vs 39.14 L. K1's residual there is its wall: above the fill's fringe it
     shuts a face the resolved unsaturated fill still wets through.
   - With rain (C1-on), the replay makes filling worse (share −0.32). Over filling plus "full" it removes nothing. The
     "full" phase's 0.28 share is carry-over from the replay's wetter filling.
   - The wall-adjacent soil's vertical flux convergence in the top layers reaches +2.1 /d during filling. A horizontal
     column has no such supply.
   > **Review 2026-10-04 (§10.1):** "located" is withdrawn. On C1-off filling the replay's close total (−0.59 L)
   > hides a depth error larger than K1's: Σ|layer error| is 14.81 L against K1's 9.61 L. Layers 12–14 carry
   > 10.85 L against the resolved 3.97 L. The replay's +13.9 L above the fringe is six times the resolved +2.32 L
   > there. The registered readings stand ("mixed", "nothing to locate").
5. **Not converged:** the mid-storm.
   - The gap reduction at 0.2 d is 173.4 / 164.6 / 160.3 L (dense 158.0), a spread of 13.0 L, as registered.
   - The early storm is a **converged deficit**: at 0.1 d 105.6–106.2 L against 124.7 L, and the largest curve gap is
     31.2–31.8 L, represented below, at 0.129 d at every level.
   > **Review 2026-10-04 (§10.5):** "converged" means insensitive to the tested chunk refinements. There is no spatial
   > convergence result. The deficit is on the feature side. At L4 it is −31.81 L = control +0.27 − feature +32.07 L,
   > and across all lanes −32.39 L.

**Gates:** G-I1, G-I2, G-L, G-M26 (×7), G-C (×3) and G-D (×4) all pass. The suites: network 243 passed + 3 skipped
+ 2 xfailed; cases 207.

## 1. Stage I-1 — the contour's storage over matched volumes (`W4b1h_I1.json`)

Record §11.6's decomposition on W4b-1g's C3′ against W4b-1f's resolved pair (`C1_on`, `C3_res_base`). P_res reproduces
W4b-1f C3's 69.531 L and P_rep reproduces C3′'s, both to 1e-9 m³.

| C3′, end (L) | L1 | L2 | L4 |
|---|---|---|---|
| network − the fill's rise | −3.560 | −3.804 | −3.951 |
| footprint, sealed | +0.001 | +0.001 | +0.001 |
| **footprint, top cells** | **+4.471** | **+4.471** | **+4.470** |
| outside the footprint | +2.990 | +2.984 | +2.980 |
| pond | +0.132 | +0.065 | +0.043 |
| **P_rep − P_res** | **+4.033** | **+3.717** | **+3.543** |

- At rain-off the top-cell term is +4.468 L at every level: the top cells saturate.
- Unlike the pad, the contour's soil outside the footprint is **not** saturated at rain-off (+2.19 L).
- **The registered prediction holds** (top-cell term in [3.5, 4.6] L and ≥ 75 % of the excess).

## 2. Stage I-2 — the pad's interface by face group (`W4b1h_I2.json`; on the M26 run `W4b1h_I2_M26.json`)

**The resolved fill** (the dense amp864 reference): FT is the top layer, FB the layers below it. Every control volume
closes within A2's 5 %. On the storm: FT +0.248 L of 4,235 L gross intake; FB +0.178 L of 2,980 L.
> **Review 2026-10-04 (§10.4):** narrowed to the gated volumes (FT and FB whole, both phases; G-I2 passes). One
> sub-volume fails A2's rule: the recession's FT rows 0–18, −0.385 L on 2.425 L gross intake (−15.9 %).

| storm, L | resolved | represented (W4b-1g full L4) | represented (M26 L4) |
|---|---|---|---|
| surface → the trench footprint | FT `top_in` **140.63** | RT's surface terms 303.40 | 293.49 |
| net into the network / the cut below the top layer | FT → FB 191.73 | captured − return **291.89** (gross 1,570.87, return 1,278.98) | 284.33 |
| top layer, lateral (walls + end) | **−75.72** (a gain) | −0.52 | −0.47 |
| the contact's depth range, layers 6–14 | **−12.84** (a gain) | E **+82.22** (all wet) | +84.24 |
| the deeper walls, layers 0–5 | **+18.98** | none (the bed at the table) | none |
| the trench end (row 20 \| 21, below the top) | +5.79 | tail column walls +4.02, the exchange placed there +6.10 | +0.02, 0 |
| storage | FT +24.37, FB +185.42 (= 209.79) | RT +9.62, network +208.86, tail +4.49 (= 222.97) | RT +9.62, network +199.31, tail −0.01 (= 208.92) |

> **Review 2026-10-04 (§10.3):** the "trench end" row is a subset of the two band rows above it, not a separate
> pathway: the bands are integrated over all four walls. All of it crosses the row 20 | 21 face; row 0's face carries
> 0.000. On the side walls only, the storm's bands are −15.716 L (layers 6–14) and +16.067 L (layers 0–5). Rows 1 and
> 2 are at different boundaries: the surface (FT `top_in` vs RT's reconstructed surface terms) and below the top layer
> (FT → FB vs captured − return). The table is a pathway inventory, not a matched contact surface.

**The recession:**
- **Resolved:** the fill gains 10.4 L below its top layer (band −7.0, deeper −3.4) and pushes 15.2 L up through its
  surface.
- **Represented:** the network loses 4.1 L into the band and returns 8.8 L net to the surface.

**Readings.**
- **The deeper walls carry +18.98 L of storm loss** with no represented counterpart. Held.
- **The intake gap.**
  - As written ("capture net of spill and return"): −822.25 L. Not held, because the formula is wrong: the spill is a
    host move inside RT (§7 deviation 1).
  - Corrected (captured − return − FT `top_in`): **+151.26 L**. Held.
  > **Review 2026-10-04 (§10.3):** the deviated reading stands, but it compares a below-top quantity with a surface
  > one. At like positions on the same run the gaps are +162.78 L at the surface and +100.16 L below the top layer.
  > This is post hoc and not a re-gated reading.
- **F6 confirmed.** Under M23 the last segment placed 6.10 L of its exchange into the unsealed tail column, whose loam
  rose 4.49 L (its capacity). The tail's closure, with the placed exchange, is −0.006 L. Under M26 both are zero.
- **The resolved fill is a conduit along the trench.** In the storm about 655 L crosses the face between rows 18 and 19
  inside the fill (71 L in the top layer, 584 L below it). Rows 19–20 discharge 621 L to the surface.
  - That is the resolved counterpart of the represented capture → return circulation (1,279 L).
  - The resolved fill's net intake is about half the represented network's (140.6 vs 291.9 L). The other half is the
    represented band loss plus the top-layer gain the represented side lacks.

## 3. Stage L — where K1 errs on C1 (`W4b1h_L.json`)

**G-L passes:**
- L-K1 reproduces W4b-1g's K-dev E by phase to 1e-9 m³ (every phase on both runs);
- the resolved below-top meter reproduces the review's numbers to 1e-12 m³;
- the ledgers close to ≤ 3e-11.

| phase (layers 0–14, L) | W_b (U) | K1 | replay | e1 | e2 | share |
|---|---|---|---|---|---|---|
| C1-on filling | +10.763 (2.574) | +27.127 | +32.288 (resolved mask: fringe/wet +23.08, above +9.21) | +16.36 | +21.53 | **−0.315** |
| C1-on full | −0.835 (9.457) | +13.046 | +9.148 | +13.88 | +9.98 | **0.281** |
| C1-on drain-down | +0.311 (0.027) | +0.383 | +0.383 | +0.07 | +0.07 | — (K1 agrees) |
| C1-off filling | +74.769 (0.804) | +65.332 | **+74.175** | −9.44 | −0.59 | — (K1 agrees) |
| C1-off drain-down | +39.140 (1.253) | +42.166 | **+39.287** | +3.03 | +0.15 | — (K1 agrees) |

**Readings (registered rule):**
- **C1-on reads "mixed"**: filling's share is ≤ 0.25, full's is not. The registered prediction ("soil column") is **not
  held**. Full's 0.281 is 12 % above the 0.25 bound, so it is not marginal.
- **C1-off reads "nothing to locate".** The replay changes no phase's call (agrees → agrees on both). Held.

**What the profiles show** (post hoc, labelled; `profiles` in the JSON).
- **C1-on "full".** The wall-adjacent soil, the fill side and the ring are hydrostatic and equal to within 1 mm at every
  layer: the table is at the surface. Yet K1 loses 13.0 L and the replay 9.1 L.
  - The columns' interiors are still drier than both of their Dirichlet ends: each started at the IC's far reading and
    wets only through its two ends.
  - The replay's smaller "full" loss follows from its larger filling uptake. Over filling + full together, K1 errs
    +30.25 L and the replay +31.51 L.
- **C1-on filling.** The wall-adjacent soil's mean vertical flux convergence in layers 10–14 is +0.19, +0.36, +0.42,
  +0.76, +2.08 /d: rain supplied from above.
- **C1-off.** With the resolved wall pressure, the horizontal columns reproduce the resolved walls to −0.8 % (filling) and
  +0.4 % (drain-down). The soil column is adequate without rain.
  > **Review 2026-10-04 (§10.1, §10.4):** "adequate" is withdrawn. The totals agree by cancellation across depth. On
  > drain-down, the below-top volume's own closure (+1.82 L, failing A2's rule) is twelve times the replay's 0.15 L
  > discrepancy.
- **Where K1's error lies.**
  - Without rain, it is K1's fringe-switched wall. Above the fill's fringe, K1 shuts the face (seepage, soil → fill
    only). But the resolved unsaturated fill there (layers 12–14: −0.13 to −0.17 m, mean over C1-off's filling) still
    wets the drier soil beside it (−0.27 to −0.47 m). The replay's columns above the fringe carry +13.9 L, which K1
    passes as 0.
  - With rain, it is the soil column's missing vertical supply.
  - This is the direction K2 took (W4b-1g: K2's "full"-phase loss 0.2 L against K1's 13.0 L).

> **Review 2026-10-04 (§10.1, §10.4):** narrowed.
> - **Without rain.** What survives is that the resolved unsaturated fill wets the soil above the fringe (+2.32 L on
>   C1-off filling), so a permanently one-way seepage face excludes a real pathway. Its size, whether the horizontal
>   column is adequate, and a predictive wall-pressure rule are open.
> - **With rain.** Missing vertical redistribution is plausible and supported. On C1-on filling, the resolved layers
>   12–14 gain 8.51 L, where K1 loses 3.06 L and the replay 7.32 L. It does not exclude errors in the initial state, the
>   horizontal profile, the far boundary or the forcing.
> - **The replay itself** imposes the resolved history, so it diagnoses but cannot predict.
> - **The U column** is C1's whole-fill uncertainty. It is not a bound for layers 0–14 or for any mask.

## 4. M26 and C3″ — the contour box (`W4b1h_C3pp_<lv>.json`)

**G-M26 passes on every run:**
- the FB fields in the written PFBs equal the configuration's;
- C_top as built = from each run's own t = 0 state, to 1e-12 m³ (pad 9.62479, contour 4.46791 L), and F4's to 1e-6;
- V_max = S_drain − C_top (pad 200.375 L; contour 90.191 L);
- the sealed set's storage change ≤ 7.6e-5 × its control's;
- no source in a sealed cell in any of 492–1,530 source files per run.

| C3″ (contour + M26) | L1 | L2 | L4 | resolved |
|---|---|---|---|---|
| storage P, end | 69.211 L | 68.903 L | 68.723 L | 69.531 L |
| change from C3′ | −4.352 | −4.345 | −4.351 | — |
| `overlandsum` reduction, end | 69.408 L | 69.116 L | 68.752 L | 68.348 L |
| within 3 % (both meters) | yes | yes | yes | — |
| exchange: filling / full / drain-down | +14.19 / +33.64 / +6.49 | +15.74 / +34.55 / +6.28 | +16.63 / +34.85 / +5.93 | W −10.05 / −1.96 / +0.29 |
| C1's rule | fails | fails | fails | — |
| host resid / rain; flags | 8.4e-5; 1 of 191 | −3.0e-4; 0 | −7.6e-6; 0 | — |

- **The registered C3″ predictions hold at every level.**
- **The flag.** C3″ L1's flagged chunk is the same one C3′ L1 had: index 8, ending 0.025172 d, scaled residual 3.233,
  8 iterations, 2 halvings.

## 5. Stage D — V2b with {M23, M24, M25, M26} (`W4b1h_D_<run>.json`, `W4b1h_D_storage.json`, `W4b1h_D_A1.json`)

| | m26 L1 | m26 L2 | m26 L4 | tail-only L4 | W4b-1g full L4 | dense reference |
|---|---|---|---|---|---|---|
| **gap arrest, end** | **149.744 L** | **149.790 L** | **149.904 L** | 158.559 L | 163.657 L | 148.961 L |
| change from W4b-1g | −13.772 | −14.096 | −13.752 | −5.097 | — | — |
| inside T′ [142.8, 155.1] | yes | yes | yes | no | no | — |
| all lanes, end | 141.087 L | 140.777 L | 140.753 L | 149.526 L | 153.695 L | 141.934 L |
| storage P, end | 140.682 L | 140.346 L | 140.200 L | — | 153.384 L | 142.856 L |
| storm wall exchange | +74.78 L | +81.00 L | +84.24 L | +80.84 L | +82.22 L | W −69.59 L |
| recession wall exchange | +4.35 L | +3.94 L | +3.82 L | +3.89 L | +4.14 L | W −11.11 L |
| G-D: host resid / rain; network closure; schedule | −1.9e-5; −2.9e-12; yes | −4.5e-4; 1.4e-9; yes | −1.5e-4; 3.0e-9; yes | −2.4e-4; 3.0e-9; yes | — | — |
| flags | 0 / 252 | 0 / 502 | 0 / 1,001 | 0 / 1,001 | 0 | — |

**Registered predictions — every one holds:**
- the change from W4b-1g is in [−17, −11] L at every level;
- the arrest is in [146.7, 152.7] L ⊂ T′;
- the spread is 0.161 ≤ 1.25 L;
- the L4 rain-off excess is +0.834 L (within ±3);
- the tail seal alone moves the arrest −5.097 L (in [−6, −3]); the capacity deduction moves it −8.655 L;
- the mid-storm stays unconverged (the L2 → L4 shift at 0.2 d is −4.23 L).

**The storage over matched volumes at L4** (§11.6's part definitions, unchanged):

| | rain-off | end |
|---|---|---|
| excess | **+0.834 L** | **−2.656 L** |
| network vs the fill's rise | −9.694 | −18.426 |
| the open top cells' loam | +8.708 (rows 0–18) and +0.910 (rows 19–20) | +8.632 / +0.905 |
| outside the footprint | 0.000 | +6.178 |
| pond | +0.902 | +0.040 |

- At rain-off, the top cells' loam is offset by the network's smaller capacity, as constructed.
- At the end, the represented network holds 18.4 L less than the resolved fill. The soil outside holds 6.2 L more.
- L1 and L2 at rain-off: +15.13 / +3.39 L. Of that, the pond is +10.06 / +2.67 L, from M25's shortened rain-off chunk
  at the coarse levels.

**The A1 table against the dense reference** (`W4b1h_D_A1.json`, L1 / L2 / L4 → dense):

| quantity | L1 | L2 | L4 | dense |
|---|---|---|---|---|
| dQ_gap @ 0.1 d | 105.60 | 106.15 | 105.69 | 124.73 |
| dQ_gap @ 0.2 d | 173.39 | 164.58 | 160.35 | 158.02 |
| dQ_gap @ 0.9 d | 149.74 | 149.79 | 149.90 | 148.96 |
| dQ_gap storm / recession increments | 174.18 / −24.43 | 162.82 / −13.03 | 160.57 / −10.67 | 158.49 / −9.53 |
| largest curve gap (represented − dense) | −31.57 @ 0.129 d | −31.21 @ 0.129 d | −31.81 @ 0.129 d | — |

- **Two transients.**
  - **A converged early-storm deficit:** −19 L at 0.1 d and about −32 L at 0.129 d at every level. W4b-1g's was about
    −28.5 L.
    > **Review 2026-10-04 (§10.5):** this is insensitive to the tested chunk refinements; there is no spatial
    > convergence. It is the feature side's: the represented feature run sheds 32.07 L more by 0.129 d (L4), and the
    > control differs by 0.27 L. The end agreement is not hydrograph validation. The storm increments (174.18 / 162.82
    > / 160.57 vs 158.49 L) unwind in the recession.
  - **A chunk-dependent mid-storm overshoot:** +15.4 / +6.6 / +2.3 L at 0.2 d.
- The end is converged and on the reference.

## 6. Deviations (prereg §7)

1. **I-2's "capture net of spill and return" subtracted the spill**, a host move inside RT that never enters the network.
   The as-written value (−822.25 L) was seen first and is kept. The corrected quantity (captured − return) is read beside
   it, and the matched table is corrected in code. The evaluator recomputes from the archived books; `W4b1h_I2.json`
   stays as written.

## 7. What this establishes, what it does not, and the next choices

**Established:**
- **Footprint accounting.** The network's S_drain is the whole fill box. Every host cell inside its footprint is now
  either sealed (M23 + M26 (a)) or has its loam capacity counted against V_max (M26 (b)).
  - That removes the double count on both geometries: pad 14.1 L, contour 4.47 L.
  - It brings V2b's end arrest onto the dense reference (+0.94 L at L4, converged to 0.16 L).
  - It brings the contour within 1.2 %.
  - The prediction was registered from the construction (F4), not fitted.
  > **Review 2026-10-04 (§10.2):** this is established at full storage. The deduction matches the top cells' storage
  > only once the vessel is full. At a uniform 100 L, M26's vessel also stands 14.9 mm higher than the old law.
- **The represented storm interface has the wrong pathways.**
  - The band loses 82–84 L where the resolved band gains 12.8 L.
  - The represented side has no top-layer lateral gain (−75.7 L resolved) and no deeper loss (+19.0 L).
  - On this event the end outcome is insensitive to them, because the soil saturates.
  > **Review 2026-10-04 (§10.3):** a pathway inventory. On the side walls only, layers 6–14 gain 15.7 L. The trench end
  > (+5.8 L) is inside the band values.
- **K1's error, located (post hoc, on the registered runs).** Without rain it is the wall: the fringe-switched face. The
  replay reproduces C1-off to ≤ 0.8 %. With rain it is the soil column's missing vertical supply: the replay does not help.
  > **Review 2026-10-04 (§10.1):** withdrawn as stated; it moves to "not established". The ≤ 0.8 % is cancellation
  > across depth. The two mechanisms (an over-restrictive unsaturated wall; missing vertical redistribution) remain
  > candidates, not locations.

**Not established:**
- **The registered L reading on C1-on is "mixed".** The "soil column" prediction is a registered miss, and the post-hoc
  account above does not change it.
- **The early-storm deficit's cause.** It is converged (about −32 L at 0.129 d) and is the largest remaining outcome
  error on V2b. Whether it is capture timing, the top-layer lateral pathway the represented side lacks, or the contact
  is not resolved here.
- **That M26 transfers** to events where the soil outside does not saturate. On the contour it does not saturate, and
  M26 still worked there.
  > **Review 2026-10-04 (§10.2):** the untested case is different: a case where the top cells or the vessel do not
  > fill. The contour's top cells saturate too.

**The next choices (Arik's call):**
- **(a)** Adopt {M23, M24, M25, M26} with the binned hydrograph as the **scoped dense baseline** for V2b-type
  constructions. Name its limitations: the early-storm deficit; the storm contact pathways; the mid-storm chunk
  sensitivity; T′ as a finite-resolution reference.
- **(b)** One contact registration on what L located, tested on H1–H5 held out:
  - a near-wall vertical supply (K2's direction, with one owner for the supplied water);
  - or a 2-D (x–z) near-wall column;
  - plus the non-hydrostatic wall pressure where the fill is above its level.
- **(c)** Diagnose the early-storm deficit from the archives first: when the top cells saturate and capture starts,
  against the resolved fill's first intake and its top-layer lateral gain.
- **(d)** Climb: V4 / V8 and the sparse closure on {M23–M26}, with (a)'s limitations named.

> **Review 2026-10-04 (§10.6):** revised. Adopt (a) now with the scope narrowed. Do (c) before any contact candidate,
> extended into one disjoint-budget diagnostic. (b) is narrowed to at most one deployable candidate, on (c)'s evidence.
> (d) may proceed in parallel, with a test case that leaves the top cells and the vessel unfilled.

## 8. Cost and reproduction

**Awake compute (per process):** ≈ 1.6 h against the 4 h ceiling.
- I-1 1 s, I-2 58 s, L 119 s, I-2 on M26 73 s;
- C3″ 202 / 507 / 839 s;
- D 517 / 811 / 1,276 / 1,289 s.

**Wall clock:** the six pairs after C3″ L1 ran in parallel lanes, 15:36–15:57.

```
.venv/bin/python parflow/cases/w4b1h.py --stage I1,I2,L --out ~/parflow-runs/w4b1h
PARFLOW_DIR=~/parflow/install .venv/bin/python parflow/cases/w4b1h.py --stage C3pp --levels L1 --out ~/parflow-runs/w4b1h   # L2, L4 likewise
PARFLOW_DIR=~/parflow/install .venv/bin/python parflow/cases/w4b1h.py --stage D --only m26_L1 --out ~/parflow-runs/w4b1h    # m26_L2, m26_L4, tail_L4
.venv/bin/python parflow/cases/w4b1h.py --stage Dstore,A1,I2m,W4b1h_summary --out ~/parflow-runs/w4b1h
```

## 9. What was built and the suites

- **M26 (a):** `HostConfig(seal_extra=)`. It adds more footprint columns, sealed below the top cell as M23 seals the sump
  cells: FBx / FBy / FBz, with the shared face between sealed cells left open; they are not pits. The coupler's
  placement excludes them.
- **M26 (b):** `open_top_capacity` / `m26_capacity`, and the chain built on S_drain − C_top.
- **`parflow/cases/w4b1h.py`:**
  - the control-volume meter (`cv_rates`, `cv_meter`: the cut, the wet / fringe split, the booked attempt's chunk-end
    faces and source fields);
  - I-1, I-2;
  - L's per-column harness and the replay wall;
  - the C3″ / D drivers with G-M26;
  - D's storage decomposition;
  - the evaluator.
- **`w4b1g.table_A1_v2`** takes `json_prefix` (default unchanged).
- **Suites on the final code:**
  - network 243 passed + 3 skipped + 2 xfailed (the prior 227 + the review's 5 + `test_w4b1h.py` 11);
  - cases 207.

## 10. Codex review integration (2026-10-04)

**The review.** `validation/sanity/W4b-1h_critical_review__2026-10-04.md` (untracked, like every review file).

**How it was integrated.**
- Every number in the review was recomputed from the archives by one new read-only stage, `w4b1h.py --stage review`.
  It wrote `W4b1h_review.json` beside the cited archives in 4 s. No native solver ran.
- Its reproduction checks all pass, each to 1e-12 m³:
  - the C1 resolved layers 0–14 sum to L's W_b;
  - the side / end split sums to I-2's archived bands, ends, sides and FT walls;
  - the C1 below-top volumes' walls equal W_b;
  - the control / feature split reproduces A1's signed curve gap.
- No gate, registered reading, prediction, target or cited archive changed. Corrections to the text above are marked in
  place ("Review 2026-10-04"), with the original wording kept.

**Disposition.** No pushback on the facts. Every value reproduces, and one more failing closure was found (§10.4).

| # | review finding | reproduced | disposition |
|---|---|---|---|
| 1 | the replay's close C1-off total hides larger errors across depth | yes, every value | accepted. "Located" and "the soil column is adequate without rain" are withdrawn. L's registered readings stand (§10.1) |
| 2 | M26 fixes full capacity, not the transient storage–level relation | yes, including the 14.9 mm | accepted. "Completes the footprint" is scoped to full storage (§10.2) |
| 3 | the interface table is not a disjoint budget; the intake comparison mixes boundaries | yes | accepted. The end row is a subset of the bands; like-position comparisons added (§10.3) |
| 4 | the closure and precision claims are broader than the gates | yes, plus one more failing volume | accepted. Narrowed to the gated volumes (§10.4) |
| 5 | the early deficit is robust enough to prioritise; the end is not hydrograph validation | yes | accepted (§10.5) |
| — | the practical next package | — | accepted. §7's choices revised (§10.6) |

### 10.1 The replay's close C1-off total (review §1)

**Per layer below the top** (layers 0–14; model − resolved):
- Source: `W4b1h_review.json` → `contact`. The resolved layers come from `W4b1g_review.json`; K1 and the replay from
  `W4b1h_L.json`.
- Groups: 0–5, 6–11, 12–14.

| C1 phase, model | net error, L | Σ \|layer error\|, L | Σ \|group error\|, L | layers 12–14, model vs resolved, L |
|---|---|---|---|---|
| off filling, K1 | −9.437 | 9.613 | 9.437 | +2.981 vs +3.967 |
| off filling, replay | −0.594 | **14.812** | **14.354** | **+10.847** vs +3.967 |
| off drain-down, K1 | +3.026 | 3.952 | 3.026 | +2.092 vs +0.653 |
| off drain-down, replay | +0.148 | 4.051 | 1.073 | +0.198 vs +0.653 |
| on filling, K1 | +16.364 | 20.144 | 18.903 | +3.056 vs **−8.513** |
| on filling, replay | +21.525 | 25.269 | 24.068 | +7.315 vs −8.513 |
| on full, K1 | +13.881 | 13.881 | 13.881 | +11.247 vs −0.690 |
| on full, replay | +9.983 | 9.983 | 9.983 | +7.793 vs −0.690 |

**The moving fringe masks.** The conventions differ: L uses interval-start masks; the resolved side uses frame masks with
the trapezoid.

| phase and mask, L | resolved | K1 | replay |
|---|---|---|---|
| C1-off filling, above the fringe | +2.320 | 0.000 | +13.939 |
| C1-off filling, fringe or wet | +72.449 | +65.332 | +60.236 |
| C1-on filling, above the fringe | −7.087 (a gain) | 0.000 | +9.209 |
| C1-off drain-down, above the fringe | −0.565 | −0.032 | −1.526 |

**Readings.**
- **C1-off filling: cancellation.** The replay's close total comes from errors that cancel across depth. It overstates the
  upper layers' loss and understates the lower layers'. Its depth error exceeds K1's (Σ|group| 14.35 vs 9.44 L).
- **C1-off drain-down: a genuine improvement.** The replay beats K1 by group too (1.07 vs 3.03 L). The volume's own
  closure there fails A2's rule, though (§10.4).
- **The 13.9 L above the fringe is not an omission measured against K1.** It is six times the resolved +2.32 L on that
  route.
- **What survives without rain:** the resolved unsaturated fill wets the soil above the fringe, so a permanently one-way
  seepage face excludes a real pathway. Three things stay open: that pathway's size, whether the horizontal column is
  adequate, and a predictive wall-pressure rule.
- **With rain (C1-on), missing vertical redistribution is plausible and supported.**
  - During filling the resolved soil above the fringe feeds the fill (−7.09 L), and layers 12–14 gain 8.51 L.
  - There K1 loses 3.06 L and the replay 7.32 L.
  - This does not exclude errors in the initial state, the horizontal profile, the far boundary or the temporal forcing.
- **The replay imposes the resolved pressure history.** It is a diagnostic, not a deployable way to predict those
  pressures.
- **Unchanged:** C1-on reads "mixed" (a registered miss) and C1-off "nothing to locate". These diagnostics are not
  retrospective gates.

### 10.2 M26 at full storage, not along the trajectory (review §2)

**D m26 L4** (`W4b1h_review.json` → `top_storage`). The vessel inventory is V(t) − V(0) without pending. "Removed" is
C_top·V / (S_drain − C_top), the storage M26 (b) takes out of the original vessel law at the same heads.

| t, d | vessel inventory, L | top cells' storage rise, L | removed from the vessel law, L | difference, L |
|---|---|---|---|---|
| 0.050344 | 8.976 | 9.625 | 0.431 | +9.194 |
| 0.100688 | 98.004 | 9.625 | 4.708 | +4.917 |
| 0.129766 | 158.169 | 9.625 | 7.597 | +2.028 |
| 0.200500 | 198.781 | 9.625 | 9.548 | +0.077 |
| 0.900000 | 187.887 | 9.508 | 9.025 | +0.483 |

- **The top cells saturate by 0.05 d, while the vessel is still filling.** The deduction equals C_top only at full
  storage. The difference column is measured against the old vessel law. It is not a resolved-storage error or a
  conservation failure.
- **M26 also changes the hydraulics.** At a uniform 100 L, the M26 vessel stands 14.87 mm higher than the vessel on
  S_drain (w 0.25 m, D 0.65 m, L 4.2 m).
- **The registration excluded a transient correction, so its prediction stands.** But a scalar C_top is not a general
  storage contract for partial filling, drying or repeated wetting.
- **The contour does not test this:** its top cells saturate too.
- **Carried into §10.6:**
  - retain M26;
  - put the actual top-cell storage, the vessel's head and volume, and the resolved fill's storage into the early-storm
    diagnostic;
  - do not change effective porosity again to fit a hydrograph.

### 10.3 The interface table (review §3)

**The resolved walls below the top, by face group** (the dense reference; `W4b1h_review.json` → `pad`). All of the
end-face flow crosses row 20 | 21; row 0's face carries 0.000 L.

| L | storm: side walls | storm: ends | storm: §2's band | recession: side walls | recession: ends |
|---|---|---|---|---|---|
| layers 6–14 | **−15.716** | +2.875 | −12.841 | −7.757 | +0.753 |
| layers 0–5 | **+16.067** | +2.911 | +18.977 | −3.786 | +0.406 |
| below the top | +0.350 | +5.786 | +6.136 | −11.543 | +1.159 |
| the top layer (lateral) | −75.259 | −0.462 | −75.721 | −0.808 | +0.085 |

- **§2's "trench end" row (+5.79 L) is a subset** of the two band rows above it, not a separate pathway.
- **The deeper loss holds on the side walls alone** (+16.07 L ≥ 15 L). The registered reading was taken on the band and
  is unchanged.
- **The sign problem survives:** the side walls in layers 6–14 gain 15.72 L; the represented band loses 82–84 L.
- **The represented contact has its own bed and perimeter.** The table is a pathway inventory, not a matched contact
  surface.

**Like positions** (storm, L; `like_positions`). The represented surface value is reconstructed from RT's balance
(`top_in` + residual), not read from a printed overland face.

| | registered run (W4b-1g full L4) | M26 L4 | resolved |
|---|---|---|---|
| surface → the footprint | 303.40 (gap +162.78) | 293.49 (+152.86) | FT `top_in` 140.63 |
| below the top layer / into the network | 291.89 (+100.16) | 284.33 (+92.60) | FT → FB 191.73 |
| deviation 1's corrected reading (mixed positions) | 291.89 vs 140.63 (+151.26) | 284.33 vs 140.63 (+143.70) | — |

- **Deviation 1's reading stands as recorded** (+151.26 L, held), but it compares a below-top quantity with a surface
  quantity.
- **At like positions the gaps are +162.78 L (surface) and +100.16 L (below the top).** The second is under the
  registered +120 L. That is a post-hoc observation, not a re-gated reading.
- **Neither gap is a pure capture-law error.** The top layer's storage and lateral exchange sit between the two
  boundaries.
- **The next budget will be additive**, with one owner for every face, the top storage, capture, return and any vertical
  supply.

### 10.4 Closure and precision (review §4)

**§2's "every control volume closes within 5 %" is wrong.** One of I-2's 12 resolved volumes fails A2's rule: the
recession's FT rows 0–18, −0.385 L on 2.425 L of gross intake (−15.9 %, `validated` false). G-I2 gates only the whole FT
and FB, and both pass in both phases (recession: FT −2.2 %, FB −1.0 %). G-I2 stands.

**L's U column is C1's whole-fill meter uncertainty**, but W in L covers layers 0–14. The below-top volumes on the new
meter (`closures` → `C1_below_top`):

| C1 phase | closure, L | gross intake, L | relative | A2's 5 % | whole-fill U, L |
|---|---|---|---|---|---|
| on filling | −3.529 | 95.685 | −3.7 % | pass | 2.574 |
| on full | −0.158 | 653.188 | −0.0 % | pass | 9.457 |
| on drain-down | −0.011 | 0.300 | −3.7 % | pass | 0.027 |
| off filling | +1.448 | 147.686 | +1.0 % | pass | 0.804 |
| off drain-down | +1.823 | 5.385 | **+33.9 %** | **fails** | 1.253 |

- **New, beyond the review:** C1-off drain-down's below-top volume fails A2's rule. Its closure (1.82 L) is twelve times
  the replay's net discrepancy there (0.15 L). The replay's sub-litre agreement is not evidence of sub-litre accuracy.
- **Neither the closures nor U are flux-error bounds** for single layers or masks.
- **This package keeps its registered tolerances.**
- **The next registration** specifies matched-volume closure on a useful absolute scale. It assesses the depth and pathway
  quantities used to choose a model separately.

### 10.5 The early deficit and the end (review §5)

| at the largest curve gap (0.129 d), L | L1 | L2 | L4 |
|---|---|---|---|
| paired gap discrepancy (represented − dense) | −31.572 | −31.210 | −31.805 |
| control: represented − resolved runoff | +0.083 | +0.868 | +0.270 |
| feature: represented − resolved runoff | +31.655 | +32.077 | +32.074 |
| all lanes | −32.113 | −31.779 | −32.385 |

- **The deficit is the feature side's.** By 0.129 d the represented feature run sheds about 32 L more than the
  resolved one. It is not a bad control subtraction, and moving water between the gap and the other lanes does not
  explain it.
- **"Converged" means insensitive to the tested chunk refinements** (L1 / L2 / L4). There is no spatial-convergence
  result.
- **The storm / recession split is chunk-sensitive.** The storm increments are 174.18 / 162.82 / 160.57 L against the
  dense 158.49 L. The end values agree within 0.16 L partly because those differences unwind in the recession.
- **A binned hydrograph does not remove the 32 L cumulative error.**
- **The endpoint prediction stands as a success.** It was registered from the construction. At L4 the gap is +0.94 L
  and all lanes are −1.18 L against the finite-resolution reference.
- **The review independently confirmed** identical coupled / control schedules at every level on both geometries.

### 10.6 The next package and the choices (the review's practical next package)

**§7's choices, revised:**
- **(a) Adopt now.** {M23–M26} plus the binned hydrograph as the **scoped baseline** for end-of-event comparisons on these
  constructions.
  - Its limitations are named separately:
    - transient timing (the 32 L feature-side deficit; the chunk-sensitive mid-storm);
    - the contact pathways;
    - extrapolation to incomplete saturation (M26 is a full-capacity correction).
  - No claim about retention across arbitrary storms or antecedent conditions.
- **(c) Before any contact candidate: one bounded archive diagnostic.** At common times (first intake, 0.05, 0.10,
  0.129 and 0.20 d) it shows:
  - disjoint surface / top-layer / below-top budgets, one owner per face;
  - the actual top-cell storage, and the vessel's and the fill's storage and heads;
  - capture, pending, return and spill;
  - the feature and control runoff discrepancies, separately;
  - the C1 errors by depth group beside the totals.
  It is one analysis, not another ladder.
- **(b) Narrowed.** Freeze at most one deployable candidate, and only if (c) justifies it.
  - The candidates: missing vertical redistribution, or an over-restrictive unsaturated wall. The evidence does not
    compel a 2-D near-wall model.
  - The candidate needs a predictive fill-side pressure rule and explicit owners for soil storage and vertical supply.
    Resolved pressure histories may diagnose it but cannot drive it.
  - Develop on C1. Freeze the rule and the matched meters, then test on H1–H5 untouched, with no tuning to their
    results.
  - A successful candidate gets one coupled confirmation, with endpoint, transient and pathway readings.
- **(d) May proceed in parallel on the frozen baseline.**
  - Transfer validation must include a case that does not fully wet the top cells or fill the vessel, and eventually a
    second event without resetting state.
  - Sparse / dense comparisons share forcing, boundaries, horizons and runoff meters before any temporal or spatial
    coarsening.

**Recommended order:** (a) now, then (c); (b) only on (c)'s evidence; (d) in parallel with the stated scope. Arik's call.

### 10.7 Files

- **Code.**
  - `w4b1h.py`: `depth_errors`, `wall_parts_by_layer`, `bands_by_part`, `capacity_law_removed`, `uniform_depth_shift`,
    `paired_components`, and the stage `review`.
  - `test_w4b1h.py`: +4 tests (15 passed); with `test_w4b1g.py`, 42 passed (58 s). Cases: 207 passed.
  - No library code changed.
- **Archives** (new, beside the cited ones): `W4b1h_review.json`, `review.log`.

```
.venv/bin/python parflow/cases/w4b1h.py --stage review --out ~/parflow-runs/w4b1h
```
