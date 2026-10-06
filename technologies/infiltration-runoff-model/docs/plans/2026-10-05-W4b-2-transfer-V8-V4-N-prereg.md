# W4b-2 — the transfer rungs on the scoped baseline: V8 (two storms, clay pad), N (a non-filling loam pad event) and V4 (the RC drywell, with M5) — PRE-REGISTRATION (2026-10-05)

**Decision.** Arik, 2026-10-05: "proceed with d" — the W4b-1j record's (d): V4 / V8 and the sparse closure on the scoped
baseline, with the limitations restated. Two packages:
- **this one (W4b-2):** V8, V4, and N, the non-filling case the scoped baseline's §5 requires of every transfer case;
- **W5-i:** the sparse closure and the quarter-acre dense-vs-sparse comparison. It is registered separately
  (`docs/plans/2026-10-05-W5-i-dense-vs-sparse-prereg.md`, committed before any W5-i build or run) and runs in parallel,
  per the approved 2026-10-02 re-prioritization.

**Parents.**
- The W4b prereg (`2026-09-28-W4b-coupled-ladder-prereg.md`): §2.2 (the V8 and V4 networks), §2.3 (the drywell's stack
  of radial slices), §3 (M5), §4 (the V8 and V4 criteria and predictions, unchanged here), §5 (standing diagnostics) and
  §6 ("W4b-2 after that review: M5 → V5 → V8 → V4"; V5 is not run here, §6).
- The scoped baseline (`2026-10-04-scoped-baseline-M23-M26.md`), whose construction every run below uses or transfers
  (§2).

Nothing is built or run before this file is committed. Every number in the record will be read from a named archive.
A registered miss stays a miss.

## 0. Facts at registration (each read from its source on 2026-10-05)

### 0.1 The scoped baseline (adopted 2026-10-04)

- **Construction:** {M23, M24, M25, M26} with the lumped contact. That is:
  - `w4b1h.m26_cfg` hosts;
  - the chain on S_drain − C_top;
  - `refine` per level (L1 / L2 / L4 = 1 / 0.5 / 0.25);
  - `submodel_dt_frac` 1/64, `mapping="layers"`, `elevation=True`, `FEEDBACK_1D`, `capacity_law="axial"`,
    `min_chunk_frac=0.5`;
  - matched controls on the same schedule.
- **Scope:** the V2b pad and the contour box, loam, the single storm, end-of-event claims.
- **§4's six named limitations:** transient timing, the contact pathways, storage beyond full capacity, the
  finite-resolution reference, numerics, loam only.
- **§5:** a transfer case "names §4's limitations. Its validation includes a case that does not fully wet the top cells
  or fill the vessel." (V8 and V4 both fill: §0.2, §0.3.)

### 0.2 V8: the two-storm references

`reference_series/bp1_2s_open.npz` and `bp1_2s_amp.npz`, regenerated natively on the Mac (W0 record). They are clay
48 × 24 × 16 pad boxes, hydrostatic IC with the water table at 0.35 m. Rain is 0.5 m/d on [0, 0.3) and [0.5, 0.8) d, to
1.1 d (4.32 m³).

| Quantity | open (sb1: fill y 0–4.6, daylights on the pad) | amputated (sb3: y 0–4.2) |
|---|---|---|
| S_drain (`s_drain`) | 0.2298 m³ | 0.2098 m³ |
| t_fill | 0.075 d | 0.075 d |
| CQ windows (0, 0.5) / (0.5, 1.0) | 0.7454 / 0.9112 m³ → **ratio 1.2225** | — |
| vessel mean saturation at 0.50 (`vessel_S`) | **0.9870** (V/S_drain 0.9734) | 0.9917 (V/S_drain 0.9834) |
| storm-2 gain (S_drain − V(0.50)) / max V[0, 0.50] | — | 0.00348 / 0.20979 = **0.0166** |
| books | −0.42 % | −0.08 % |

The definitions are binding. They come from the B′ record (`bprime_pad_batteries__2026-07-07.md` §3) and its
registration (`2026-07-06-phaseB-pad-reregistration.md` §3.5, D4):
- **CQ:** ParFlow's own y-face Darcy flux through the fill at the meter plane y = 4.2, integrated (`plane_flux_from_vely`).
  Windows are equal length: storm 1 owns (0, 0.50), storm 2 owns (0.50, 1.00), and (1.00, 1.10) is audit only.
- **Vessel:** mean θ/φ_f over the whole fill box. That includes the saturated fill below the water table, so
  vessel_S(0) = 0.535.
- **Gain:** the registered vessel-storage fallback.

Other facts:
- The bare-clay two-storm baseline is **rejected**: it stalls at every lever, and at tol 1e-5 its books close at 13.7 %.
  So no lane-arrest metric exists for V8.
- No loam two-storm reference exists.
- The W4b record (§ on W4b-2) held V8 "until [the storage contract] is decided". The scoped baseline's M26 is the
  contract this package runs on. It is scoped, and V8 tests it outside that scope (§8).

### 0.3 V4: the RC references

The binding record is `coupled_recharge_dry_wet__2026-07-08.md`.

**R is SOIL-ONLY recharge.** It is the θ-integrated moisture gain over the soil, excluding the channel and drywell fill
(`feature_analysis.soil_recharge`), at t_end.

| Run | R [m³] | overflow (edge) | | Run (free-outlet control) | R [m³] |
|---|---|---|---|---|---|
| clay dry ref | 2.7702 | 0.8047 | | clay dry ctl | 1.8730 |
| clay wet ref | 2.2541 | 1.3214 | | clay wet ctl | 1.4765 |
| loam dry ref | 3.4282 | 0.1310 | | loam dry ctl | 2.6410 |
| loam wet ref | 3.3921 | 0.1686 | | loam wet ctl | 2.4740 |

Coupled over control: +47.9 / +52.7 / +29.8 / +37.1 %. Clay dry over wet: +22.9 % on the ref storm (+24.6 % long).
Loam dry over wet: +1.1 % (ref), +4.5 % (long). Long-storm R: clay 4.6180 / 3.7057, loam 6.5057 / 6.2267.

**Construction** (`feature_trench_tiltedv.py`; `run_feature_sweep.py` `_RC` / `_RCC`):
- **Box and grid:** a 3 × 4 × 3 m box, 48 × 20 × 48. DX 0.0625, DY 0.2, DZ 0.0625.
- **Terrain:** tilted-V (SX 0.05 to x = 1.5, SY 0.02 to y = W), terrain-following grid **off**.
- **Faces:** every subsurface face closed (`PF_NOGW`); the top is `OverlandFlow`, so overland water leaves at the y = W
  edge.
- **IC:** uniform ψ, −150 m (dry) or −3.3 m (wet).
- **Channel fill** (`feat_box` x 1.35–1.65, y 0–4, z 2.7–3.0): 4 columns × 20 rows × **5 layers** (0.3125 m).
- **Drywell fill** (`well_box` x 1.375–1.625, y 3.8–4.0, z 0–2.7): 4 columns × 1 row × **43 layers** (2.6875 m), under
  the channel's last row against the closed y = W face.
- **Fill:** Ks 864, sand van Genuchten (θr 0.045, θs 0.43, α 14.5, n 2.68).
- **Drainable capacity from the IC** (computed: θ_s − θ(ψ_i) = 0.384999 dry, 0.384420 wet):

  | Fill | dry | wet | Observed full (`s_drain`) |
  |---|---|---|---|
  | channel | 0.120312 m³ | 0.120131 m³ | 0.1203 clay dry, 0.1201 clay wet |
  | drywell | 0.051734 m³ | 0.051656 m³ | — |

**The control is a different construction** (`_RCC`): terrain-following grid **on**, a SeepageFace on y = W, the
0.35 m toe drop on the last row, no drywell. The channel's drainable capacity there is rows 0–18: 0.114297 m³ (dry;
observed 0.1141). The record notes the comparison differs "in two ways — drywell vs free outlet AND closed vs open
subsurface".

**The vessels.** The RC loam channel does **not** fill: mean saturation peaks at 0.902 (dry) and 0.872 → 1.0 (wet at
0.6 d). Edge overflow is 0.13–0.17 m³. The clay channel fills (t_fill 0.27 d dry, 0.15 d wet).

### 0.4 Clay on the coupled loop (status)

- The one clay pad run on `Coupler(feedback=)` is W4b-1d R-E (V2 L1, no M23–M26). It **FAILED** one of five clauses:
  - 4 flagged chunks; three at the dry clay's first wetting (0.0587–0.0611 d), one in the recession;
  - final scaled residuals 1.06 – 88.2.
- W4b-1d-diag found the flags limited by the host's far band-layer pressures. W4b-1d-tol: tightening the host tolerance
  alone does not resolve the first-wetting flag.
- No clay run since. The scoped baseline's §4.6: "Loam only. The clay limitations … are not addressed."

### 0.5 The code at registration

- **`w4b_ladder`:**
  - The storm is single (`rain_of`, `switch_times=[STORM]`, `T_END`, the storm/recession split and `rain_err` all
    hardwired).
  - The pad chain is sb3 only (rows 0–20, `Blocked`).
  - There is no RC host (`box` builds H 1.0 / NZ 16 boxes only) and no V8 / V4 path.
- **`w4b1h.m26_cfg`:** loam only. `m26_capacity` is soil-generic: clay C_top over 21 / 23 top cells = 2.8781 / 3.1522 L.
- **The network:**
  - Kinds `channel | tunnel`; no `drywell`.
  - Links are horizontal Darcy with the upwind wetted area.
  - A full segment's excess is booked as overflow and returned to the host. It cannot back up into another segment.
- **The coupler** assumes, for every segment:
  - a fill from the surface to D (`z_f = D − d`);
  - one host band;
  - one wall head per part;
  - r_eq = (2D + w)/2π (channel) or w/2;
  - x-facing walls for K1.

  None of this holds for a 2.69 m vertical drywell under the channel.
- **Sub-models:** `PlanarStack` is planar only.
- **Seal:** M23's seal (`HostConfig.seal_footprint`) seals the sump columns' **full depth** below the top cell. That is
  right for the pad, whose fill is full-depth. It is wrong under a 0.3125 m channel in a 3 m box.

### 0.6 Costs on this machine

- Scoped-baseline pad pairs (loam): 517 / 811 / 1,276 s at L1 / L2 / L4.
- R-E clay L1 with the feedback loop: 10 min (0.9 d).
- The RC references' native reruns: 2–54 min per column at DX 0.0625. No represented RC run exists.

## 1. Questions

- **Q-V8.** On the scoped construction transferred to clay, does the represented pad reproduce two-storm re-wetting?
  The quantities are the storm-2 / storm-1 delivery ratio (open), the vessel in the gap (open), and the blocked
  trench's storm-2 gain.
- **Q-N.** On the scoped baseline's own construction (loam pad, sb3), with a storm that fills neither the vessel nor the
  fill's top layer, does the end-of-event arrest stay inside the target band? This is M26 outside the regime it was
  derived in.
- **Q-V4.** With the drywell segment (M5), does the scoped construction transferred to the RC box reproduce the
  references' recharge orderings?
  - R_coupled > R_control (all four);
  - clay dry > clay wet;
  - loam dry ≈ wet.

## 2. Construction (fixed here; every value from the construction, none fitted)

### 2.1 Common to every run

- **The coupler:** the scoped baseline's, as in `w4b1h.stage_D`:
  - `refine` = 1 / 0.5 / 0.25 at L1 / L2 / L4;
  - `submodel_dt_frac` 1/64, `mapping="layers"`, `feedback=FEEDBACK_1D`, `capacity_law="axial"`,
    `min_chunk_frac=0.5`, `contact="lumped"` for every channel segment;
  - `entry_gate`, `exchange_correction`, the drain policy, the adaptive chunk rule with the 5 % margin, `d_s` 0.05 /
    `d_s_full` 0;
  - N 96, the M4 ring far field.
- `elevation=True` on every terrain-following host. On the RC host (terrain-following grid off), the M9 face rule's jumps
  are zero by construction, so `elevation=False` there is the same rule (§4 B7 tests the equivalence).
- **Matched featureless controls** on the coupled run's chunk schedule (`pair`), with identity checked.
- **Chunk nominals:** 5 min raining, 30 min dry, × refine. **Every rain switch is a schedule boundary.**
- **Archives:** every run in a fresh directory under `~/parflow-runs/w4b2/` (an existing one is moved aside);
  `W4b2_<stage>_<run>.json`, written once.

### 2.2 V8 (clay, the pad)

**Hosts.** `w4b_ladder.box("pad", "clay", 0.25, sumps=True, velocities=True)` with `seal_footprint=True` (M23) and
M26 (a) `seal_extra`:
- **sb3:** ((19, 6), (20, 6)), as the baseline;
- **sb1:** ((19, 6), (20, 6), (21, 6), (22, 6)). The open fill also occupies pad rows 21–22 to its full depth.

**Networks.**
- **Common:** `profile="discrete"`, D_eff 0.65, w 0.25, K_f 864, n_f,eff = S_eff / (w D_eff L_total), sumps on rows
  0–18, spill to the exit cell (19, 6).
- **sb3** (= V2 / V2b's chain): rows [0] … [17], [18, 19, 20]; L 4.2 m; `Blocked`; return to (19, 6).
- **sb1:** the sb3 chain + two 0.2 m segments over pad rows 21 and 22 (no sump cells). L_total 4.6 m. Beds = each row's
  discrete surface − 0.65. Links between consecutive segments (L = the mean of their lengths).
  - Each pad segment's overflow returns to its own top cell (21, 6) / (22, 6); the rest return to (19, 6).
  - **The daylight outfall** on the row-22 segment: `FreeOutfall(z_out, L_end = DY, K = K_f)` with z_out = the pad
    surface at the trench's END (y = 4.6) = row 22's discrete surface − pad_sy × DY/2. A lip at the segment's own
    centre surface could never flow (h ≤ the segment's top), which is what the W4b prereg's "the pad surface at the
    trench end" means on this grid.
  - Outfall water leaves the system (`Q_outlet`). It is not returned to the pad surface downstream of the trench end;
    this is a named simplification. It is downstream of the meter plane.
- **M26 (b):** S_eff = S_drain − C_top.
  - S_drain is the V8 references' own: 0.2298 (sb1) and 0.2098 (sb3).
  - C_top = `m26_capacity` over the open top cells over the fill: rows 0–22 (23 cells) for sb1, rows 0–20 (21 cells) for
    sb3, clay, the hydrostatic IC. Computed 3.1522 / 2.8781 L; G-M26's capacity check uses these values to 1e-6 m³.

**Rain.** 0.5 m/d on [0, 0.3) and [0.5, 0.8), t_end 1.1. Schedule boundaries at 0.3, 0.5, 0.8 **and 1.0**, so the CQ
windows end on chunk boundaries.

**Meters.**
- **CQ (open):** the cumulative network link volume through the y = 4.2 plane, i.e. the link from the [18, 19, 20]
  segment to the row-21 segment. It is integrated over the network's sub-steps (§4 B3).
  - CQ_1 = CQ(0.50) − CQ(0), CQ_2 = CQ(1.00) − CQ(0.50); **ratio = CQ_2 / CQ_1.**
- **The vessel, the M26 contract** (the fill's storage = the network + the open top cells' storage gain):
  - V_tot(t) = V_net(t) + ΔS_top(t), with ΔS_top = the top cells' storage change from t = 0 (ParFlow's storage terms on
    the host's pressure and saturation at the chunk boundary t; the boundary 0.50 is exact).
  - The reference's mean-saturation observable is rebuilt from the deficit: **S_eq(t) = 1 − (S_drain − V_tot(t)) /
    P_box**, with P_box = φ_f × the reference fill box = 0.43 × 0.25 × 4.6 × 1.0 = 0.49450 m³ (sb1) and 0.43 × 0.25 × 4.2
    × 1.0 = 0.45150 m³ (sb3).
  - Check on the reference itself: S_drain / (1 − vessel_S(0)) = 0.4942 (sb1) ≈ P_box.
  - V_tot(0.50) / S_drain is reported beside it, against the references' 0.9734 / 0.9834.
- **Storm-2 gain (sb3), the reference's formula:** (S_drain − V_tot(0.50)) / max V_tot[0, 0.50]. Also reported: the
  literal (max V_tot[0.50, 1.10] − V_tot(0.50)) / max V_tot[0, 0.50].

### 2.3 N: a non-filling event on the baseline's own construction (loam pad, sb3)

**Forcing.** 0.5 m/d for **0.08 d**, then 0.3 d recession (t_end 0.38 d). Chosen from `bp0_loam_amp864`:
- at 0.075 d, V/S_drain = 0.43 and the base gap runoff is 62 L (it starts at ≈ 0.04 d);
- at 0.1005 d the resolved fill's top layer is at saturation 0.29–0.47 (W4b-1i review §3).

**Resolved references.**
- The deck `feature_trench_tiltedv.py` through `w4b1g._run_reference_deck` with the reference set's environment for the
  loam sb3 amp864 trench and the loam base, `PF_STORM_DUR=0.08`, `PF_FRAME_MULT=10` (T′'s time-refined method), in a
  fresh `N_ref/`.
- Read by W4b-1g T's meter (`_pad_run_meter`: `overlandsum` gap lanes, the closure) with **G-T unchanged:**
  - |closure| ≤ 1e-3 × rain per run;
  - the paired residual ≤ 1.25 L.
- arrest_N = base gap − trench gap at t_end.
- **The band:** `w4b1g.band_of(arrest_N, S_drain = 0.210)`, i.e. c ± 0.10 (1 − c), the V2b rule.

**Validity of N as the §5 case**, read on the reference before any represented run is read:
- the reference vessel's peak `vessel_drainable_storage` ≤ 0.90 × S_drain;
- the fill's top layer never saturates: the maximum over frames of the mean saturation of the fill's top-layer cells is
  ≤ 0.99.

If either fails, N is recorded as "filled" and is not the §5 case. There is no rerun without a new registration.

**Represented.** The scoped baseline exactly:
- `m26_cfg("pad")`, loam, S_eff = 0.210 − 9.6248e-3, the coupler of §2.1;
- the storm 0.08 d (boundary at 0.08), t_end 0.38;
- L1 / L2 / L4.

**Meters.**
- **The end arrest:** control gap − coupled gap (`overlandsum` lanes).
- **Reported:** the all-lane reduction, the binned hydrograph on the reference's frames, and V_tot(t) = V_net + ΔS_top
  against the reference vessel's V(t) (peak and end).

### 2.4 V4 (the RC box; M5)

**The represented RC host** (B7). `HostConfig`:
- loam or clay, NX 12, NY 20, NZ 48 × 0.0625, L 3.0, W 4.0, H 3.0;
- SX 0.05 toward the apex column 6 (D3), SY 0.02, Manning 0.05;
- **terrain-following grid off**, every subsurface face FluxConst 0, top `OverlandFlow`;
- uniform ψ IC (−150 / −3.3 m);
- sumps = column 6, rows 0–18 (pits, sump Manning); the exit cell (19, 6).

**The seal** (M23 / M26 (a) transferred). The host cells the reference's fill occupies, below the top cell, are sealed:
- column 6, rows 0–18, the four layers 0.0625–0.3125 m below the surface (the channel; **a depth-limited M23**);
- column (19, 6), every layer below the top cell (the channel's last row over the drywell; `seal_extra`).

ParFlow's FBx / FBy / FBz = 1e-6 on every face between a sealed cell and an unsealed cell. Faces between two sealed cells
stay open. B7 implements this as a 3-D mask whose fields equal today's on every existing configuration.

**The network.**
- **Channel:** 20 segments of 0.2 m over rows 0–19, w 0.25, **D 0.3125** (the reference fill's 5 cells), a **flat bed
  at z 2.6875** and the rim at 3.0. The grid is flat with the terrain-following grid off: the reference's fill box is
  level, as is the host's. K_f 864.
  - n_f,eff = (S_ch − C_top) / (w D L) with S_ch = 0.120312 / 0.120131 (dry / wet), L 4.0.
  - C_top = `m26_capacity` over the 20 open top cells (column 6, rows 0–18 sumps + (19, 6)): computed

    | | clay | loam |
    |---|---|---|
    | dry | 16.742 L | 21.353 L |
    | wet | 7.816 L | 16.539 L |

  - Segments 0–18 own their row's sump cell; segment 19 has none. Every segment returns to (19, 6).
- **The drywell segment (M5):** kind `drywell`, plan w 0.25 (x) × L 0.2 (y), D 2.6875, z_bed 0, n_f = θ_s − θ(ψ_i) of the
  fill (0.384999 / 0.384420), K_f 864. V_max 0.051734 / 0.051656 m³.
  - No sump cells, no outlet, no C_top (no open top cell over it: the channel is above it).
- **The junction:** a vertical link from channel segment 19 to the drywell. The vertical interface's area **A_v = w × L =
  0.05 m²** is the upwind area whenever the upwind segment holds water. L_v = the centre distance = 0.5 (0.3125 + 2.6875)
  = **1.5 m**.
- **Backing up:** a full drywell's excess is routed into channel segment 19 inside the same implicit step
  (`overflow_to`), never to the host. The pair then behaves as one vessel with the drywell full and the channel's level
  free.

**M5: the drywell's wall** (W4b prereg §2.3's "stack of radial slices by depth band, each at r_eq of the plan section,
wall head hydrostatic in the fill").

*The slices:*
- One slice per host layer whose centre lies in the drywell's depth band (0.3125–3.0 m): **43 slices**.
- Each is a cylindrical column from r_eq = √(A/π) = **0.126157 m** to R_out 0.5 m, N 96 (first cell ≤ 2 mm). All 43 are
  in one stack (B6: `PlanarStack` gains the cylindrical geometry; one column equals `RadialRichards` to round-off).
- The soil is the host's, and each slice starts at its own far reading.

*The wall:*
- **Wall condition per slice:** the fill's hydrostatic pressure p_k = h_dw − z_k at the slice centre. Where p_k ≥
  h_ae,f (= −1/14.5 m: submerged, or inside the fill's fringe) it is a `head` wall at p_k. Otherwise it is a `seepage`
  face at h_ae,f (soil → fill only, the W4b M2 gate). An empty drywell is all seepage.
- **Wall area:** the slice's exchange is ΔI_wall × 2π r_eq × t_k × **f_wall**, with f_wall = (the soil-contact perimeter
  0.2 + 0.2 + 0.25 = 0.65 m) / 2π r_eq = **0.820018**. The face on the closed y = W boundary is not a contact. This is
  geometric, not fitted.

*Far field and placement:*
- **Far field per slice:** the mean of the layer-k pressures of the ring cells one cell beyond ρ = max(DX, 2 r_eq) =
  0.2523 m: (19, 4), (19, 8), (18, 5), (18, 7), (17, 5), (17, 6), (17, 7). Equal weights; the M4 rule over one layer.
- **Placement:** the slice's accepted exchange goes into layer k of the unsealed kernel cells (19, 5), (19, 7), (18, 6),
  weighted by the face each borders: 0.2 / 0.2 / 0.25 of 0.65.

*In the coupler:*
- **The availability correction:** where the drywell cannot give up what its slices propose, the slices are re-advanced
  under FLUX walls. The head slices carry the accepted net less the seepage part, in proportion to their proposals (K1's
  rule).
- **The interface loop:** the drywell's 43 far pressures are part of FEEDBACK_1D's far-side residual, like a channel's
  band layers.

**The free-outlet control (FO at the RC depth).**
- **Host:** `box("fo")`'s construction (terrain-following grid on, SeepageFace y_upper, toe drop 0.35 m on the last row)
  at H 3.0, NZ 48 × 0.0625, uniform ψ IC; sumps column 6 rows 0–18; the seal depth-limited to the channel's 4 layers; no
  `seal_extra`.
- **Chain:** V3's chain (rows 0–18, `profile="discrete"`, the FreeOutfall over the toe row with its lip at the toe row's
  top-cell centre, L_end DY, K_f), D **0.3125**, n_f,eff = (0.114297 / 0.114125 − C_top) / (w D 3.8).
  - C_top over the 19 sump top cells: clay 15.905 / 7.425 L, loam 20.285 / 15.712 L (dry / wet).
- **Coupler:** §2.1 with `elevation=True`.

**R, the represented meter.**
- **R = the host's storage change** (ParFlow's storage terms, initial vs final fields) **over the soil cells**. Excluded
  are the cells the reference's fill occupies:
  - the sealed cells;
  - the open top cells over the fill (column 6, rows 0–19 for RC; rows 0–18 for the control).
- The sub-models' storage is not host water (the ledger books the accepted exchange into the host), so it is not
  counted.
- The overflow (edge runoff), the network's end storage, and the books are reported beside R.

**Cases.**
- {clay, loam} × {dry, wet}, the ref storm (0.5 m/d × 0.6 d + 0.3 d): coupled and control at **L1 and L2**, each with its
  matched featureless control.
- The long storm (1.2 + 0.3 d): coupled at L1, informative (the references have no long-storm controls).

### 2.5 Standing diagnostics (W4b prereg §5, every run)

- books with `resid_ss`;
- the literal pond peak against 0.065 m;
- rejections and accepted trips;
- the feedback loop's iterates, halvings, restores and flagged chunks, with residuals and times;
- the exchange proposed / accepted / gap before and after the correction;
- sub-model closure;
- far share;
- schedule identity of the control;
- retries;
- wall time.

## 3. Gates, criteria, predictions

### 3.1 Construction gates (per run; a failure is a construction failure, reported, and that run's target reading is not interpreted)

- **G-run:**
  - |host residual| ≤ 1e-3 × rain (the baseline's G-D);
  - the network closure ≤ 1e-8 m³;
  - the control's schedule identity;
  - sub-model closure (including the drywell stack) ≤ 1e-8;
  - no chunk failing the whole retry ladder.
- **G-gap:** the cumulative exchange gap after the correction ≤ 1 % of the cumulative exchange. This is the W4b
  interpretation condition (V8: "interpreted only if the exchange gap ≤ 1 %").
- **G-M26:** C_top built = the values of §2.2 and §2.4 to 1e-6 m³; Σ V_max = S_eff to 1e-9.
- **G-T (N):** as W4b-1g, on the N references.
- **G-M5 (V4, build):** the B6 / B7 tests pass.

### 3.2 Criteria (each reported with its margin, whether or not it passes)

| Rung | Criterion (fixed here) | Levels | Reference | Registered prediction |
|---|---|---|---|---|
| **V8 open** | storm 2 / storm 1 CQ ratio ∈ **[1.07, 1.37]** (1.22 ± 0.15); **S_eq(0.50) ≥ 0.98** | L1 and L2 | 1.2225; 0.9870 | ratio 1.15–1.35; S_eq 0.97–1.0 (W4b §4) |
| **V8 blocked** | storm-2 gain **≤ 0.05** | L1 and L2 | 0.0166 | 0.01–0.03 (W4b §4) |
| **N** | validity (§2.3) on the reference; then the end arrest **inside band_of(arrest_N)** | L1, L2 and L4 | arrest_N (to be read) | the represented arrest **below** arrest_N at every level, by 3–20 L; the vessel's peak V_tot below the reference's |
| **V4** | **R_coupled > R_control** in all four; **clay: R(dry) > R(wet)**; **loam: \|R(dry) − R(wet)\| / R(wet) < 0.05**; magnitudes reported | L1 and L2 | +29.8 – +52.7 %; +22.9 %; +1.1 % | +20–60 %; +15–35 %; < 8 % (W4b §4) |

**Pass rules.**
- A criterion passes when it holds at **every listed level**. A level-dependent reading is reported as
  "chunk-sensitive" and fails.
- **W4b-2 PASS** = V8 and V4 within their criteria (W4b prereg §4).
- N is the scoped baseline's §5 validation. Its reading is its own: PASS / FAIL / "filled" (not the case) / "no target"
  (G-T fails).
- A miss on a banked target is a representation finding. No rerun without a registered change.

**Further predictions.**
- The clay runs flag at least one feedback chunk at L1 in the first wetting (0.0587–0.0611 d in R-E).
- No V4 run exceeds the 0.065 m pond bound.
- The RC loam coupled vessel (channel + drywell) does not fill at L1, as in the reference (§0.3).

## 4. What is built (tests first; mock tests without ParFlow)

- **B1, the rain schedule in `w4b_ladder`:**
  - `rain_schedule` = ((t0, t1, rate), …) through `coupler_for`, `run_coupled`, `run_control` and `pair`;
  - the switch times = every t0 and t1, plus extra registered boundaries;
  - `t_end`; the storm/recession split of the diagnostics by the schedule.

  The default is the single storm, and the switch list and the rain function are equal to today's (test).
- **B2, the open pad chain:**
  - `chain(kind="pad_open")` per §2.2;
  - the daylight outfall's z_out;
  - the pad segments' return cells;
  - sb1's `seal_extra`.

  Tests: the rows, lengths, Σ V_max, z_out = row 22's discrete surface − 0.01, and the returns.
- **B3, the link volumes:**
  - `NetworkSolver.run` accumulates every link's Q·dt per sub-step (`link_cum`);
  - the coupler archives `link_vol` per chunk.

  Test: on a mock chain, the link volume into the last segment = its ΔV + outflow + exchange + overflow to 1e-12.
- **B4, the V8 meters:**
  - the windowed CQ, S_eq, the two gain readings;
  - ΔS_top at chunk boundaries from the host's fields (a `probe_times` hook on the chunk-start snapshot);
  - the reference readers (`cq_cum`, `vessel_S`, `vessel_V`).

  Tests on synthetic series, and the reference values of §0.2 recomputed to 1e-4.
- **B5, N's references:** the deck runs with the `_sd0.08` and `_fm10` tags; the meter and G-T reused; the fill's
  top-layer saturation reader. Test: tag ↔ env, and the reader on a synthetic field.
- **B6, M5:**
  - `Segment(kind="drywell")` (plan w × L, V_max, level, wetted area = plan area when wet);
  - `Link(area=)`;
  - `Network.overflow_to` and the solver's merged balance for a full segment with a target;
  - `PlanarStack(geometry="cylindrical")`;
  - the coupler's drywell contact (slices, wall conditions, far per slice, the correction, the placement, the
    interface-loop pressures, checkpoints).

  Mock tests:
  - **(a)** a drywell under a channel fills before the channel; a full drywell backs up into the channel and books no
    overflow; release when its exfiltration exceeds its inflow; conservation to 1e-12;
  - **(b)** a one-column cylindrical stack equals `RadialRichards(cylindrical)` over a march;
  - **(c)** hydrostatic zero exchange: a host whose layer pressures equal the fill's hydrostatic profile gives slice
    exchange ≤ 1e-12 m³/d;
  - **(d)** the wall conditions switch at h_ae,f by level;
  - **(e)** the slice closure ≤ 1e-8 and the placement sums to the accepted exchange;
  - **(f)** a drywell under the correction books the accepted net.

  Every existing coupler test is unchanged (no drywell segment = today's code paths).
- **B7, the RC host:**
  - `HostConfig.seal_depth` (the sump columns sealed to a depth) and the 3-D seal mask. Tests: the FB fields bit-equal to
    today's on the pad, the contour, the M26 pad and the W4a host; the depth-limited faces on the RC host.
  - `box("rc")` / `box("rc_fo")`; the RC chain + drywell.
  - The R meter. Test: on a synthetic field, exclusion of the sealed and top cells.
  - `elevation` equivalence on a flat grid. Test: the far readings at elevation offsets 0 equal `psi_layers`.
- **B8, the driver** `parflow/cases/w4b2.py --stage V8,Nref,N,V4,V4long,summary --out ~/parflow-runs/w4b2` (lanes via
  `--only`). Gates and readings go to `W4b2_gates.json`.

## 5. Order, cost, stop rules

**Order:**
1. B1–B4 → **V8** (4 pairs: open and blocked at L1 and L2) in background lanes.
2. B5 → **N_ref** (2 deck runs) → read validity and G-T → **N** (3 pairs).
3. B6–B7 → **the V4 cost probe** (clay dry L1 coupled) → V4 L1 (8 pairs) → V4 L2 (8 pairs) → V4 long (4 coupled, L1).
4. Summary → record → plan §12 row → memory → commit → **stop** for Codex and Arik.

**Predicted cost:**
- V8: ≤ 20 min per L1 pair, ≤ 40 min per L2 pair (clay, 1.1 d).
- N_ref: ≤ 10 min per deck run.
- N: ≤ 5 / 8 / 15 min (L1 / L2 / L4).
- V4: ≤ 15 min per RC L1 coupled run (W4b §6), ≤ 30 min at L2.

A run beyond 3× its prediction is a cost finding.

**Stop and cost rules:**
- **If the V4 probe exceeds 45 min,** L2 is run for the loam cases only (the 5 % criterion is the tight one), and clay's
  V4 criteria are read at L1 alone, flagged "single level".
- **A chunk failing the whole retry ladder** stops that run. It is reported; no rerun without a §7 deviation.
- **A construction-gate failure** in V8 or V4 is reported, and the other rungs proceed.
- **Long jobs** run under `caffeinate -s -i`.

## 6. Out of scope

- **W5-i:** the sparse closure, dense-vs-sparse. Separately registered.
- **V5:** informative in W4b. Not run here; it needs the multi-rim daylight return, which this package does not build.
- **M27, the z-refined V2b reference ((e)), any change to {M23–M26} or to the contact.**
- **Clay coupling remedies** (W4b-1d's).
- **Tuning:** no parameter here is fitted to any reference. n_f, C_top, f_wall, r_eq, L_v, A_v, z_out and the storm of N
  all come from the construction or the archived references' timing.

## 7. Deviations (logged as they happen, before the affected reading)

**Deviation 1 (2026-10-05, during B6, before any V4 run): the junction's area is capped, not switched.**

- **What §2.4 registered:** "A_v = w × L = 0.05 m² is the upwind area whenever the upwind segment holds water".
- **Why it is withdrawn:** that area jumps from 0 at d = 0 to 0.05 m² at d = 0+. On the implicit network step the
  channel's row-19 segment then has no root while it is nearly empty: at d = 0+ the drywell takes ≈ 78 m³/d (K_f A_v
  Δh / L_v with an empty drywell), and at d = 0 it takes nothing. The Newton solve would end at its iteration limit on a
  non-zero residual, which is a mass error. B6 test (a) shows the non-convergence.
- **The rule used instead:** the upwind segment's own wetted section **capped at the interface area**:
  A = min(w·d, A_v). It is continuous, zero for an empty channel, and never more than the physical 0.05 m² interface,
  which it reaches at d = 0.2 m.
- **What is unchanged:** L_v = 1.5 m, the backing-up rule, every V4 criterion and prediction.

This changes the junction's construction before any V4 run. It is not a reading.

**Deviation 2 (2026-10-05, during B6, before any V4 run): a full drywell's wall head is the channel's level.**

- **What §2.4 wrote:** p_k = h_dw − z_k.
- **The problem:** the network pins a full segment's level at its top, so a full drywell's h_dw is 2.6875 m whatever the
  channel above it holds.
- **What the registered principle says** (W4b prereg §2.3: "wall head hydrostatic in the fill"): once the drywell is
  full, the fill under the channel's water is one connected column.
- **The rule used:** with the drywell full, p_k = h_ch − z_k, with h_ch the level of the channel segment it backs up
  into. Otherwise p_k = h_dw − z_k, as registered. This raises every slice's head by at most the channel's depth
  (0.3125 m).
- **Seen in B6 (a), the network:** with both segments full, the link passes K_f · A · Δh / L_v ≈ 9 m³/d into the pinned
  drywell and the back-up rule returns it to the channel. That is an internal circulation with zero net flow; the books
  close to 1e-15. It is booked in `routed_cum` and has no other effect.

**Deviation 3 (2026-10-05, after N's G-T reading, before any N′ run and before any represented N run):
N′, the references at a tighter solver tolerance.**

- **N's reading, as registered, is "no target"**, and it stands (`W4b2_Nref.json`):
  - G-T's per-run clause fails on the trench reference: closure 1.224 L = 2.1e-3 of the 576 L of rain, against 1e-3;
  - the base run closes to 0.391 L (6.8e-4), and the paired residual of 0.832 L passes (≤ 1.25 L);
  - the absolute closure is the size W4b-1g's 10× runs had (≈ 1.9 L on 4.32 m³). The relative clause bites because the
    0.08 d storm brings a seventh of the rain.
- **What is known at this point** (disclosed): N's references at 1e-6 read arrest 72.833 L, band [59.1, 86.6] L, vessel
  peak 0.483 S_drain, top-layer saturation max 0.337. They did not fill.
- **N′ (registered now):** the same two decks with the nonlinear ResidualTol **1e-7** (`PF_TOL=1e-7`, tagged
  `_tol1e-7`; the G0 record §7.15 measured a 21× smaller books error at 1e-7), 10× frames. Unchanged: the meter, **G-T**,
  the validity rule, the band rule.
  - If G-T passes and the case is valid, the represented N runs are read against N′. Those runs are §2.3's construction
    exactly, which does not depend on the reference's tolerance, and none has been made.
  - If N′ fails G-T, N remains "no target" and no further reference variant is run in this package.
- **Unchanged:** N's prediction (§3.2) and criterion.

**Deviation 4 (2026-10-05 18:30, during V4, before any V4 reading or the summary): the dry-loam V4 runs are stopped on
cost.**

- **What was measured:** `rc_loam_dry_L1` / `rc_fo_loam_dry_L1` (and their L2 twins):
  - from chunk 19 (L1), every chunk ran `FEEDBACK_1D`'s interface loop to its limit: 8 iterates at the nominal length,
    half and a quarter, i.e. 24 host runs per chunk;
  - each chunk was then accepted flagged at a quarter of its length.
- **Projection:** ≈ 19 h per L1 run and ≈ 38 h per L2 run, against the ≤ 15 / 30 min predicted (§5). The scoped baseline
  never ran loam from a dry (−150 m) state.
- **Decision:**
  - the four dry-loam runs (coupled and control, L1 and L2) are stopped, and the long-storm dry-loam run is not started;
  - the loam criteria that need them (loam coupled > control dry, loam |dry − wet|) are recorded as **not run (cost)**;
  - the runs already finished, and the clay and wet-loam long storms in progress, are kept;
  - the partial run directories are kept as the evidence, with their host runs per chunk.
- **Disclosed:** every completed V4 run had already failed G-run (the host books on the 3 m boxes, and the relative
  closure on the empty drywell's slices), so V4 was not readable as registered before this stop.
- **Unchanged:** every criterion and construction.

## 8. The scoped baseline's limitations (its §4), restated, and what each rung does to them

1. **Transient timing.**
   - V8's windowed ratio is a cumulative-window reading, not an end state. It inherits the early-storm deficit and the
     chunk-sensitive mid-storm.
   - N ends its storm at 0.08 d, inside the deficit's window (t* = 0.129 d). Its end-of-event reading is where the
     deficit would show if the recession does not recover it.
   - V4's R is end-of-event.
2. **The contact pathways.**
   - The lumped contact's storm pathways are wrong (band loss, no top-layer gain, no deeper loss).
   - V4's R is a soil-recharge measure fed by the walls, the most contact-sensitive reading in the ladder.
   - M5's slices are a second, untested contact.
   - A V4 pass would not validate the pathways; a V4 miss cannot be separated from them.
3. **Storage beyond full capacity.** M26 is a full-capacity correction, "untested where the top cells or the vessel do
   not fill, under drying, and over repeated events".
   - V8 is drying + repeated events.
   - N and the RC loam cases are the non-filling events.
   - M26's raised level (lower n_f,eff) acts in all of them.
4. **The reference.**
   - V8 and V4 use the archived 0.0625 m references on their own banked meters (vely CQ, θ-storage). These are not the
     `overlandsum` lane meter G-T failed on.
   - N uses T′'s time-refined method under G-T.
   - None has a spatial-convergence result.
5. **The numerics.**
   - M25 bounds the per-chunk peak artifact and does not remove it.
   - The clay flags (§0.4) are expected in V8 and V4 clay and are reported, not suppressed.
6. **The soil.** V8 is clay and V4 half clay: outside the loam-only baseline, with the W4b-1d clay limitations
   unaddressed. A clay result is transfer evidence carrying that limitation. A clay failure is not separable from it.

**Review status (2026-10-06).** Codex's review (`validation/sanity/W4b-2_W5-i_critical_review__2026-10-06.md`, untracked)
is integrated in the record's §9 (`W4b2_review.json`, no simulation). Nothing registered here changed, and the verdict
stands: W4b-2 does not pass. The record's causal exclusions were narrowed:
- V8's failure is consistent with the storage law, but the contact is not excluded.
- "N's deficit is not M26's" is withdrawn. §8.3 above had already said M26's raised level acts in the non-filling events.
- V4's close totals carry a 15.6–24.7 % overestimate of the RC − free-outlet contrast.

The free-outlet controls also fail §3.1's relative closure clause; the clause's meter is to be replaced, not dropped.
