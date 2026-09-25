# W3 (ParFlow side) — key verification on native ParFlow v3.15.0 — RECORD (2026-09-23)

**Plan:** rev. 3 §3.7 (the UNVERIFIED keys), §3.4 (sump), W3; the W3-Mac record's §5 list.
**Machine:** this Mac, native build (`parflow/LOCAL-MAC.md`). **Deck:** `parflow/cases/w3_keys_toy.py`
(4 × 4 × 6 loam box, 1 m × 0.25 m cells, analytic Jacobian, tol 1e-6, PFMG; each run 0.1–0.3 s) plus
the pit variants run inline (§3). Full output: appended in §5.

## 1. Verdict

Every key the sidecar needs exists and does what the manual says, with three conventions learned
the hard way (§2). One design finding changes the plan's surface link (§3): **the diffusive overland
routing the plan chose for sump overtopping leaks water through the domain perimeter on depth
gradients and its outflow is not booked in `overlandsum`; the kinematic routing the records were
validated with keeps every drop but can never release water from a pit.** The sump design must pick
one and pay its price; the record proposes kinematic + a sidecar spill rule (§3.3) for Arik's decision.

## 2. Key table

| Key (plan §3.7) | Test | Result | Convention learned |
|---|---|---|---|
| `Patch.z_upper.BCPressure.Type = OverlandFlowPFB` + `.alltime.FileName` | rain −0.5 m/d on one column from a 3-D pfb | 0.0250 m³ entered, 0.0249 under that column, 7.6e-5 elsewhere; books close to 3e-6 (the Ss term) | 3-D field on the domain grid, top-layer values used; negative = into the domain, like `OverlandFlow.Value` |
| `Solver.EvapTransFile = True` + `Solver.EvapTrans.FileName` | +0.4 /d in one cell for 0.05 d | stored 0.005005 m³ vs expected q·V·t = 0.005; `evaptranssum` output = 0.005 | units [1/T] per cell volume, positive = source; one complete file per chunk (the transient `.00000` numbering is not needed with restarts) |
| `Mannings.Type = PFBFile` + `Mannings.FileName` | same-as-Constant field, then 100× on one column | identical to Constant (max ΔP = 0); rough column ponds 8.1 vs 0.55 mm, edge outflow 0.163 vs 0.193 m³ | **2-D field (nz = 1)** like the slope files; a 3-D file is silently read wrong (no effect) |
| `TopoSlopesX.Type = PFBFile` + `.FileName` | pit slopes from a file | routing follows the file (§3) | 2-D field; with `SlopeUpwindFormulation = Upwind` the value of cell i is the slope of its +x face |
| `Solver.Nonlinear.FlowBarrierZ = True`, `FBz.Type = PFBFile`, **`Geom.domain.FBz.FileName`** | 1e-6 multiplier under one column, rain 0.1 d | multiplier in cell k = 4 blocks: top layer S = 1.00 and 0.25 mm pond above it, layer 4 stays at the initial 0.563 (0.629 without the barrier); multiplier in the top cell (k = 5) does nothing | the FileName key is per geometry (`Geom.<name>.FBz.FileName`, not `FBz.FileName`); the value in cell k scales the face between k and k + 1 |
| `ICPressure.Type = PFBFile` restart + `TimeStep.InitialStep` carried | 2 × 0.05 d chunks vs one 0.1 d run | end state within 5e-6 m (pressure) / 1.5e-6 (saturation) of monolithic; dt carried 0.00170 d read from the `.out.log` step table | `TimingInfo.BaseUnit` must divide StopTime, DumpInterval AND InitialStep — use a fine fixed base unit (1e-6 d) and round the carried step to it. Overhead 1.7× at this toy size is process start-up. **At the G0 horizontal grid** (26 × 40 × 24 uniform 0.125 m layers, dry loam, 0.6 d storm + 0.3 d recession, MaxStep pinned at 0.015 d in both, `w3_restart_overhead.py`, machine under load): monolithic 7.3 s vs nine 0.1 d chunks 8.8 s → **ratio 1.20** (plan §7 bar: ≤ 3×); end-state max \|ΔP\| 0.97 m at the wetting front of the −150 m column (different accepted-step sequences; water-content agreement to be quantified in W4) |
| `Patch.z_upper.BCPressure.Type = OverlandDiffusive` (+ `Solver.OverlandDiffusive.Epsilon`, `Solver.TerrainFollowingGrid.SlopeUpwindFormulation = Upwind`) | runs on the box; pit tests §3 | runs; see §3 | face-centred slopes; `overlandsum` NOT populated (0 vs 0.19 m³ for `OverlandFlow` on the same case); perimeter leaks (§3) |

Manning units: the deck's convention `n_SI / 86400` holds (0.03 s m^-1/3 → 3.5e-7 d m^-1/3); with n = 0.03 in
day units the surface is effectively stagnant (the first pass of tests C/D/G was inconclusive for that reason).

## 3. The pit tests (sump idiom) — the design finding

Five cells in a row, saturated soil, rain 1 m/d for 0.2 d (1.000 m³), slopes from a pfb.

| Pit | Routing | Pond depths i = 0..4 [m] | Water kept of 1.000 m³ | `overlandsum` |
|---|---|---|---|---|
| closed (−,−,+,+,+) | OverlandKinematic | 0.0003 0.0005 **0.998** 0.0005 0.0003 | 1.000 | 0 |
| closed | OverlandDiffusive | 0.0003 0.0005 0.0030 0.0005 0.0003 | **0.005** | 0 |
| closed | OverlandFlow (cell-centred) | 0.0003 0.499 0.499 0.0005 0.0003 | 1.000 | 0 |
| open right (−,−,0,−,−) | OverlandKinematic | 0.0003 0.0005 0.587 0.0003 0.0005 | 0.588 | 0 |
| open right | OverlandDiffusive | 0.0003 0.0005 0.0011 0.0004 0.0006 | **0.003** | 0 |
| open right | OverlandFlow | 0.0003 0.0005 0.586 0.0003 0.0005 | 0.587 | **0.413** |

Readings:
1. **Kinematic routing traps a pit** (closed: 0.998 m in the pit, nothing released; open: 0.587 m still
   held because the pit's own face is flat). A sump carved as a pit under `OverlandFlow`/`OverlandKinematic`
   captures everything and overtops nothing — exactly the half of §3.4 the sidecar wants (capture inside
   the host's routing, no chunk lag) and exactly not the other half (return by overtopping).
2. **Diffusive routing empties the pit AND the domain**: 99.5–99.7 % of the rain left through the domain
   boundary in both pit variants, with `overlandsum` = 0. On a one-cell-wide strip every cell is a
   perimeter cell; the diffusive BC lets water out wherever a depth gradient to the zero-depth ghost
   exists. On an acre this is the perimeter row, but the ledger meter the records validated
   (`overlandsum` / the Manning edge flux for `OverlandFlow`) does not apply.
3. `overland_bc_flux` files (`PrintOverlandBCFlux`) are written for all BC types; whether they carry the
   perimeter outflow is checked in §4.

### 3.3 Proposal for the plan (Arik's decision; not applied)

Keep the host's overland routing as the records validated it (`OverlandFlow`, cell-centred slopes,
`overlandsum` + Manning edge meters, books closing to ≤ 1 %), carve sumps as kinematic pits (capture is
then exact and lag-free), and let the **sidecar spill**: at each chunk boundary the pond above the rim
d_s in a sump cell is moved to the downslope neighbour as a positive top flux over the next chunk. The
spill lags one chunk (sheet flow would cross in seconds), which the rev. 3 capacity criterion already
bounds (Δt_h · q_in,max / d_s ≲ 0.3), and the W3-Mac drain cap keeps the spilled volume small. The
alternative — `OverlandDiffusive` + face-centred sumps + a perimeter berm row + a new perimeter
meter — is registered as the fallback if the spill lag shows up in V5 (natural daylighting).

### 3.4 Addenda from W4a (2026-09-25)

- **`overlandsum` is NOT populated under `OverlandFlowPFB`** (file written, all zeros; `overlandsum.c` handles
  the `OverlandFlow` BC type only): a per-cell top flux costs the edge meter. The W4a adapter keeps rain as the
  constant `OverlandFlow` BC and applies per-cell surface deviations as `EvapTrans` sinks/sources in the top cell
  (verified: a top-cell sink drains the pond by exactly the requested volume). Key table row A above is therefore
  "flux applied correctly, meter lost".
- **`evaptranssum` with variable dz is scaled by the nominal DZ** (ratio 62.5 at a 2 mm top cell under DZ =
  0.125 m); the applied source uses the true cell volume (identity-verified). Book requested volumes, not the file.

## 4. `overland_bc_flux` as a meter

Not usable: `PrintOverlandBCFlux` writes (1, ny, nx) files that are all zeros for every BC type here
(it is the CLM-to-ParFlow flux array, as its help text says). The perimeter meter for diffusive routing
would have to be reconstructed from depths and face slopes — one more reason for the §3.3 proposal.

## 5. Appendix — toy output (`w3_keys_toy.py`, 2026-09-23)

```
==== W3 key verification (native ParFlow v3.15.0) ====
A OverlandFlowPFB:
                           sec = 0.134036
                        dStore = 0.0250032
                         dPond = 0
                          rain = 0.025
                  overland_out = 0
                     evaptrans = 0
                         resid = -3.24096e-06
        water_in_rained_column = 0.0249271
               water_elsewhere = 7.61404e-05
B EvapTransFile:
                           sec = 0.111572
                        dStore = 0.00500513
                         dPond = 0
                          rain = 0
                  overland_out = 0
                     evaptrans = 0.005
                         resid = -5.1273e-06
               expected_source = 0.005
C Mannings PFBFile:
               max_abs_dP_same = 0
               max_abs_dP_diff = 0.0124295
           pond_rough_col_diff = 0.00806816
          pond_rough_col_const = 0.000547694
            overland_out_const = 0.192603
                   resid_const = 8.47401e-05
             overland_out_diff = 0.162666
D OverlandDiffusive:
                           sec = 0.152303
                        dStore = 0.199669
                         dPond = 0.00753156
                          rain = 0.4
                  overland_out = 0
                     evaptrans = 0
                         resid = 0.1928
        overland_out_kinematic = 0
       max_abs_dP_vs_kinematic = 4.43376e-05
            pond_end_diffusive = 0.000470723
            pond_end_kinematic = 0.000477712
E FlowBarrierZ:
                           sec = 0.239802
           fb@k5: S layer0 col = 0.563412
           fb@k5: S layer1 col = 0.563098
           fb@k5: S layer2 col = 0.563098
           fb@k5: S layer3 col = 0.563422
           fb@k5: S layer4 col = 0.62879
           fb@k5: S layer5 col = 0.961921
               fb@k5: pond col = 0
           fb@k4: S layer0 col = 0.563412
           fb@k4: S layer1 col = 0.563098
           fb@k4: S layer2 col = 0.563097
           fb@k4: S layer3 col = 0.563095
           fb@k4: S layer4 col = 0.562835
           fb@k4: S layer5 col = 1
               fb@k4: pond col = 0.000254993
      no barrier: S layer0 col = 0.563412
      no barrier: S layer1 col = 0.563098
      no barrier: S layer2 col = 0.563098
      no barrier: S layer3 col = 0.563422
      no barrier: S layer4 col = 0.62879
      no barrier: S layer5 col = 0.961921
F restart+InitialStep:
                      sec_mono = 0.123551
                   sec_chunked = 0.212852
                overhead_ratio = 1.72278
                    dt_carried = 0.00170266
                max_abs_dP_end = 5.13424e-06
                max_abs_dS_end = 1.49856e-06
G slopes PFB + sump overtop:
    OverlandKinematic pond depths [m] i=0..4 = 0.0003 0.0005 0.5954 0.4034 0.0003
    OverlandKinematic pit depth / neighbour depth = 0.5954 / 0.0005
    OverlandKinematic overland_out = 0
    OverlandDiffusive pond depths [m] i=0..4 = 0.0003 0.0005 0.0014 0.0018 0.0003
    OverlandDiffusive pit depth / neighbour depth = 0.0014 / 0.0005
    OverlandDiffusive overland_out = 0
```
