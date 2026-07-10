# Nested convergence-reach PIDS experiment + coarse↔fine integration — PRE-REGISTRATION rev 3 (2026-07-10)

**Origin.** Offline-nesting path (Arik): ParFlow cannot refine locally (variable dz only; horizontal
grid strictly uniform — [[pids-parflow-grid-constraints]]). So instead of resolving features inside
1 km LW, we build a **fine idealized-realistic convergence reach**, resolve PIDS features in it, and
**integrate it back into the abutting LW watershed model with mass balance** (one-way; no dynamic
feedback — Arik). LW (var_dz ✓, CLM pending) stays the real-watershed reproduction anchor.
**rev 3** hardens the mass-balance ledger, scaling, boundary-artifact defenses, and gates after a
Codex adversarial review of rev 2 (verdict NOT READY → all valid findings addressed below;
disposition table in §10).

**Arik's locked decisions:** (1) idealized-realistic zero-order basin (convergent hollow), not a
literal LW cut; (2) smaller reach with an injected upslope inflow; (3) 10 m deep, **no basal
free-drainage**, subsurface exit = downslope **gradient-outflow** only; (4) integrate the reach into
the watershed model with mass balance.

## 1. Integration feasibility — VERIFIED against real LW output (probes 2026-07-09)

- Handoff is **surface-dominated** (subsurface Darcy flux ~0 at 1 km; convergence is overland).
- LW var_dz is a **steady spin-up** (near-saturated valleys) → do not borrow its state as the reach
  antecedent; drive with the design storm + a physical antecedent.
- **Contributing area / flow width extractable** by flow-accumulation on real LW slopes (convention
  self-calibrated to LW ponding, corr 0.76). Areas are watershed-scale for main stems but **small at
  zero-order-basin / headwater scale** (median 3 cells) — which is the correct scale for a hillslope
  hollow.

## 2. Coarse↔fine mass-balance framework (rev 3 — area-based, attributed, one-way)

Notation: reach footprint `A_r = W_r·L_r` (20·30 = 600 m²); storm depth `P`; representative
headwater flow width `W_eff` and contributing ratio `r`, both from LW flow-accumulation (§10). PIDS
treats area `A_treated = f_treat · A_cellhs` where `A_cellhs` = the LW cell's treatable hillslope area
and `f_treat` ∈ pre-registered bounds.

**H1 — down-scale (LW → reach), inflow [width-scaled, tested].** From an **LW baseline storm run**,
take the overland discharge `Q_head(t)` routed into a representative headwater convergence cell. The
reach's upslope line-inflow = `runon(t) = Q_head(t) · W_r / W_eff` (a per-width share of the LW
convergence flow width — **W_eff from flow-accumulation, NOT 1 km**; Codex 6). Applied as a specified
overland inflow on the high-y face (exact ParFlow BC + units in §5). **Test H1:** `∫runon dt =
∫Q_head dt · W_r/W_eff` to accounting tolerance. Subsurface inflow component = **0** (negligible, §1;
Codex 15).

**H2 — reach closure [whole-domain, DISJOINT buckets].** For every reach run:
`rain·A_r + ∫runon dt = runoff_out + subsurf_out + ΔS_total` (all external fluxes; base is no-flow).
`ΔS_total` is split into **non-overlapping** masks: `ΔS_feature + ΔS_deepsoil + ΔS_rest`
(feature cells / non-feature soil below a fixed depth / remainder). "Recharge" is a *label for
`ΔS_deepsoil`, a subset of storage — NOT a separate additive flux* (Codex 1). Gate verifies the masks
are disjoint and the residual < tol.

**H3 — up-scale (reach → LW), ATTRIBUTED retained diversion [area-scaled, sink+source].** The PIDS
benefit is the **water genuinely retained in the ground**, not the surface-runoff drop:
`D_retained = [ΔS_feature + ΔS_deepsoil]_(feature) − [...]_(baseline)`. Separately **decompose**
`ΔRunoff = runoff_out(a) − runoff_out(feature)` into `Δrecharge + Δsubsurf_out + Δstorage + timing_resid`
and REPORT it, to prove where the reduced runoff went (Codex 3); only `D_retained` up-scales. Per-area
`D' = D_retained / A_r`. Watershed retained `= D' · A_treated`. Insert into the **LW with-feature run**
as a **paired mass transfer** at the convergence cell(s): a surface sink `−D'·A_treated` over the
storm **and an equal subsurface storage source `+D'·A_treated`** (Codex 2). **Gate H3:** LW water
balance closes (`sink = source`); the LW outlet reduction equals the *routed* portion of the diverted
volume. `F·f_treat` compounding is gone — the only up-scale factor is the single area `A_treated`
(Codex 4, 5), with the sanity check `D'·A_treated` ≤ total diverted-able water.

## 3. Runs

**LW (coarse):**
- **LW baseline storm** — a storm-forced LW (recharge → design-storm pulse); provides `Q_head(t)`,
  `W_eff`, `r`, and the untreated outlet hydrograph. 1 run.
- **LW with-feature** — the reach-derived sink+source at convergence cells at **2 contributing-area
  quantiles** (pre-registered §10; anti-cherry-pick, Codex 14). 2 runs.

**Reach (fine unit-hollow) — Arik's 5 meta-experiments:**

| # | Construction |
|---|---|
| **a** | baseline (uniform soil, no features) |
| **b** | + PIDS conveyance channel(s) |
| **c** | + conveyance channel(s) + infiltration tunnels |
| **d** | baseline + 0.10 m high-K (~loam) basal layer |
| **e** | high-K basal layer + channel(s) + tunnels |

**Pre-registered sensitivity / controls (artifact defenses):**
- **BC bracket (Codex 7):** runs **a** and **e** at 3 downslope-outflow settings — {no lateral
  outflow, calibrated gradient-outflow, stronger conductance}. Feature conclusions must persist.
- **Basal-pipe control (Codex 8):** run **d** at 2 downslope-BC settings + report lateral-flux exit
  location and residence, to show the basal effect is not short-circuiting to the boundary.
- **Antecedent sensitivity (Codex 13):** run **a** (and **e**) at a shallower water table; bound
  claims to the antecedent range.
- *(Optional, deferred:)* tunnels-only run to isolate drywell physics (Codex 10); until then claims
  are narrowed to "incremental drywell effect given conveyance channels."

Comparisons: b,c,e vs a (feature effect → H3); d vs a (natural basal drain); e vs c (does the
engineered system add value with a natural basal drain); c vs b (tunnels beyond channels).

## 4. Reach model construction (fine ParFlow tilted-V hollow)

Adapt `feature_trench_tiltedv.py`. Convergent hollow: side slopes to a central valley axis
(Sx ≈ 0.10) + downslope grade (Sy ≈ 0.05); water exits the low downslope face. Footprint *(tunable)*
**20 m × 30 m × 10 m**, DX=DY **1 m**, var-dz refined near surface + a **0.10 m** bottom layer; ~12 k
cells. Base soil *(tunable)* **clay**; antecedent *(tunable)* hydrostatic **WT ≈ 7 m below surface**.
Features: conveyance channel (high-K trench ~2 m × 0.3 m along the axis); infiltration tunnels
(vertical high-K drywells from the channel into the unsaturated zone).

## 5. Boundary conditions

- **Top (z_upper):** OverlandFlow; design storm *(~50 mm / 2 h, ~2-yr)* + recession.
- **Upslope (high y):** injected overland runon `runon(t)` (H1). **Implementation:** a specified
  overland-inflow flux on the high-y top edge, units m³/s converted to flux per face length over
  `W_r`; the integral test H1 must pass. No subsurface inflow component (=0).
- **Downslope (low y):** **gradient-outflow** — Dirichlet/general-head continuing the
  one-cell-upslope hydraulic gradient (`DirEquilRefPatch`); the subsurface exit. **Swept** in the BC
  bracket (§3) since it is the controlling knob over a no-flow base (Codex 7).
- **Base (z_lower):** no-flow. **Cross-slope sides (x):** no-flow (hollow ridge divides).

## 6. Metrics

Per reach run: surface runoff at the downslope outlet (hydrograph peak + volume); lateral subsurface
outflow at the gradient BC; the disjoint storage buckets `ΔS_feature/ΔS_deepsoil/ΔS_rest`;
`D_retained`; the `ΔRunoff` decomposition; full water-balance residual. Watershed (LW with vs
without): outlet-hydrograph peak/volume change, domain storage change, LW balance residual.

## 7. Pre-registered gates (with thresholds + attribution — not directional-only, Codex 11)

- **G-massbalance (PRIMARY):** H1 integral test passes; H2 residual < **1 %** of input with disjoint
  masks; H3 `sink = source` and LW balance closes < **1 %**.
- **G-nofill:** reach **a** does not artificially saturate — books close, any overflow is genuine
  saturation-excess; **and must hold across the BC bracket** (else it is a boundary artifact).
- **G-convey:** **b** cuts peak runoff by > **X %** of baseline AND H2 residual < 1 % AND
  `Δsubsurf_out` explains < **Z %** of `ΔRunoff` (retained, not re-routed). *(X, Z fixed at build.)*
- **G-tunnel:** **c** raises `D_retained` over **b** by > a material threshold.
- **G-basal:** **d** shifts partition toward lateral subsurface outflow vs **a**, **and survives the
  basal-pipe control** (not boundary short-circuiting).
- **G-interaction:** **e** vs **c** — engineered value given a natural basal drain (sign + magnitude).
- **G-watershed:** the LW with-feature outlet/recharge change is mass-consistent with `D'·A_treated`
  and holds at both cell quantiles.
- **G-robust:** the feature conclusions (G-convey/tunnel/basal) persist across the BC bracket and the
  antecedent range; else the claim is fenced to the tested conditions.

## 8. Accounting window (Codex 12)

Each reach + LW run continues until the outlet and subsurface fluxes fall below a threshold and the
storage-change rate is small (quasi-steady), OR final storage is carried explicitly in H2/H3 so
delayed runoff is booked as storage, not miscounted as diversion.

## 9. Workflow

TDD for the new metrics (lateral subsurface outflow at the gradient BC; the disjoint-mask H2 ledger;
the `ΔRunoff` decomposition; H1/H3 tests; flow-accumulation `W_eff`/`r`). Pre-registration committed
BEFORE runs → **Codex re-review of rev 3** → build → run → record → Codex review of results →
visualization. Runs in WSL `/root/parflow-runs/` (gitignored).

## 10. Codex rev-2 disposition + pre-registered choices

| Codex finding | Disposition |
|---|---|
| 1 recharge double-count | H2 whole-domain + disjoint buckets; recharge = label for ΔS_deepsoil |
| 2 LW sink no source | H3 paired sink+source mass transfer; G-massbalance gates LW closure |
| 3 ΔRunoff ≠ diversion | up-scale only attributed `D_retained`; ΔRunoff decomposed + reported |
| 4 width vs area | up-scale is area-based (`D'·A_treated`); width only for runon delivery |
| 5 f_treat denominator | fixed: `A_treated = f_treat·A_cellhs`; sanity check bound |
| 6 V-slice non-uniform | runon uses `W_eff` (flow-accum), not 1 km; up-scale by area not slice |
| 7 downslope BC knob | BC bracket sweep; G-nofill + conclusions must persist |
| 8 basal pipe | basal-pipe control (vary BC, report flux location/residence) |
| 9 runon underspecified | exact overland-inflow BC + units + H1 integral test |
| 10 isolation | claims narrowed; tunnels-only optional/deferred |
| 11 tautological gates | thresholds + residual bounds + attribution added |
| 12 window | quasi-steady end criterion / explicit final storage |
| 13 antecedent | antecedent sensitivity run; claims bounded |
| 14 cell cherry-pick | pre-registered selection = 2 contributing-area quantiles |
| 15 negligible subsurface | set to 0 |

**Pre-registered selection & tunables (fixed before runs):** LW convergence cells = the interior
ponded cells nearest the **50th and 90th percentiles** of contributing area; `W_eff`, `r` read from
LW flow-accumulation at those cells; `f_treat` default **0.10** (bounds 0.05–0.20); base soil clay;
reach 20×30×10 m @ 1 m; storm ~50 mm/2 h; WT ~7 m; gate thresholds X, Z fixed at build from the
baseline magnitudes.
