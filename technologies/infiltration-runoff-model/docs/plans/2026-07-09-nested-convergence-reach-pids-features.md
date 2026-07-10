# Nested convergence-reach PIDS experiment + coarse↔fine integration — PRE-REGISTRATION rev 2 (2026-07-09)

**Origin.** Offline-nesting path (Arik): ParFlow cannot refine locally (variable dz only; horizontal
grid strictly uniform — [[pids-parflow-grid-constraints]]). So instead of resolving features inside
1 km LW, we build a **fine idealized-realistic convergence reach**, resolve PIDS features in it, and
**integrate it back into the abutting LW watershed model with mass balance** (one-way; no dynamic
feedback — Arik). LW (var_dz ✓, CLM pending) stays the real-watershed reproduction anchor.

**Arik's locked decisions (2026-07-09):**
1. Geometry = idealized-realistic zero-order basin (convergent hollow), not a literal LW cut.
2. Convergence driver = a smaller reach with an **injected upslope inflow** (the contributing area above the cut).
3. Depth = 10 m; **no basal free-drainage**; subsurface exit = downslope **gradient-outflow** only.
4. **Integrate the fine reach into the watershed model with mass balance** — the water infiltrated/
   diverted into subfeatures must be conserved across the coarse↔fine handoff (rev-2 addition).

## 1. Integration feasibility — VERIFIED against the real LW output (probes 2026-07-09)

- **The coarse↔fine handoff is SURFACE-dominated.** Net subsurface lateral Darcy flux at a 1 km
  convergence cell is ~0 (velocities negligible at 1 km / gentle recharge); convergence is an
  **overland** phenomenon (cell ponded 0.90 m, upslope neighbors 0.66–0.86 m feeding it). ⇒ the
  reach's upslope inflow is **overland runon**, not subsurface throughflow.
- **LW var_dz is a steady spin-up, NOT a storm** — its valleys have filled to near-saturation (water
  table ~0.05 m below surface). ⇒ do **not** borrow its state as the reach antecedent; drive the
  integration with the design **storm** and a physical antecedent.
- **Contributing area is extractable** by flow-accumulation on the real LW slopes (convention
  self-calibrated to LW's ponding network, corr 0.76). Contributing areas are **watershed-scale**
  (median 3 cells, 90th 24, 99th 549, max 692 km²). ⇒ a convergence cell's whole contributing area
  CANNOT be dumped on a 600 m² reach; the reach is a **representative unit-hillslope slice** and mass
  is carried across scales with explicit width/area factors (§3).

## 2. The coarse↔fine mass-balance framework (three handoffs, all one-way)

Let the reach be a fine slice of cross-slope width **W_r** (e.g. 20 m) through a chosen LW convergence
cell of width **W_c = 1000 m**; slice factor **F = W_c / W_r** (=50). PIDS treats a fraction **f_treat**
of the convergence zone's area.

- **H1 — down-scale (LW → reach), inflow.** From an **LW baseline storm run**, extract the overland
  discharge hydrograph **Q_in(t)** routed into the convergence cell. The reach's injected upslope
  inflow = the **per-width** slice: `q_reach(t) = Q_in(t) / W_c · W_r`. Antecedent = a physical
  hydrostatic water table (§5), not LW's saturated spin-up. **Mass check H1:** reach inflow volume =
  `∫Q_in dt · (W_r/W_c)`.
- **H2 — reach closure.** For every reach run a–e: `rain·A_r + ∫q_reach dt = runoff_out + subsurf_out
  + Δstorage + Δrecharge` to < a set tolerance (books close). This is the reach's own conservation.
- **H3 — up-scale (reach → LW), feature effect.** The feature-driven change vs the reach baseline —
  `ΔRunoff = runoff_out(a) − runoff_out(b/c/e)` and the matching `ΔRecharge` — is scaled back to the
  cell: cell-scale diversion `= ΔRunoff · F · f_treat`. This becomes an **effective sink** at the LW
  convergence cell(s); re-run LW (with-feature storm run) and report the **watershed-scale** outlet-
  hydrograph + recharge change. **Mass check H3:** the LW sink volume = the reach diversion volume ×
  F × f_treat; no water created or destroyed — diverted surface water reappears as reach recharge/
  storage, and the LW sink removes exactly that from surface routing.

End-to-end conservation (**G-massbalance**): `Σ(LW delivers to reach) = Σ(reach fate)` at H1/H2, and
`LW-sink = reach-diversion·F·f_treat` at H3, each to tolerance.

## 3. Runs

**LW (coarse, watershed):** (i) **baseline storm** — provides Q_in(t) + context; (ii) **with-feature
storm** — the convergence cell(s) carry the reach-derived effective sink; the Δ vs (i) is the
watershed-scale PIDS result.

**Reach (fine, unit-hillslope) — Arik's 5 meta-experiments:**

| # | Construction |
|---|---|
| **a** | baseline (uniform soil, no features) |
| **b** | + PIDS conveyance channel(s) |
| **c** | + conveyance channel(s) + infiltration tunnels (vertical drywells) |
| **d** | baseline + 0.10 m high-K (~loam) **basal layer** (enhanced-conductivity saprolite/bedrock boundary) |
| **e** | high-K basal layer + channel(s) + tunnels |

Comparisons: b,c,e vs a (feature effect → H3 sink); d vs a (natural basal drain); e vs c (does the
engineered system still add value with a natural basal drain); c vs b (tunnels beyond channels).

## 4. Reach model construction (fine ParFlow tilted-V hollow)

Adapt `feature_trench_tiltedv.py` (already does V geometry + trench/drywell/soil/overland knobs).
- **Geometry** — convergent hollow: side slopes to a central valley axis (Sx ≈ 0.10) + downslope
  grade (Sy ≈ 0.05); water exits the low downslope face.
- **Footprint / res** *(tunable)* — **W_r 20 m (cross) × 30 m (down) × 10 m deep**; DX=DY **1.0 m**;
  var-dz refined near surface + a **0.10 m** bottom layer; ~12 k cells.
- **Base soil** *(tunable)* — **clay** (low-K, runoff-prone → clearest feature value; loam is the
  *basal* high-K reference).
- **Antecedent** *(tunable)* — hydrostatic **water table ≈ 3 m above base (~7 m below surface)**,
  deep unsaturated headroom; physical, NOT LW's saturated spin-up.
- **Features** — conveyance channel: high-K trench along the axis (~2 m wide × 0.3 m deep);
  infiltration tunnels: vertical high-K drywells from the channel into the unsaturated zone.

## 5. Boundary conditions

- **Top (z_upper):** OverlandFlow; design storm *(tunable ~50 mm / 2 h, ~2-yr)* + recession.
- **Upslope face (high y):** injected **overland runon** = `q_reach(t)` from LW (H1), + minor
  subsurface component (negligible per §1). *This makes it a convergence zone.*
- **Downslope face (low y):** **gradient-outflow** — Dirichlet/general-head continuing the
  one-cell-upslope hydraulic gradient (`DirEquilRefPatch`, the deck's existing lateral-GHB pattern);
  interior head rises during the storm → gradient steepens → outflow responds. The anti-fill-up exit.
- **Base (z_lower):** no-flow (no free drainage — Arik).
- **Cross-slope sides (x):** no-flow (ridge divides of the hollow).

## 6. Metrics + gates

**Metrics (per reach run):** surface runoff at the downslope outlet (hydrograph: peak + volume);
lateral subsurface outflow at the gradient BC; recharge (deep soil-moisture gain, feature cells
excluded); storage/saturation (does it fill? saturation-excess?); full water-balance books.
**Watershed metrics (LW with vs without feature-sink):** outlet-hydrograph peak/volume change,
domain recharge/storage change.

**Pre-registered gates:**
- **G-massbalance (PRIMARY, rev-2):** H1/H2/H3 conservation each close to tolerance (§2). The
  integration conserves water across scales.
- **G-nofill:** reach baseline **a** does NOT artificially saturate — books close, any overflow is
  genuine saturation-excess not a boundary artifact (proves the depth + gradient-outflow design).
- **G-convey:** **b** cuts reach peak runoff / raises conveyance vs **a**.
- **G-tunnel:** **c** raises recharge / further cuts runoff vs **b**.
- **G-basal:** **d** shifts the partition toward lateral subsurface outflow (less runoff) vs **a**.
- **G-interaction:** **e** vs **c** — does the engineered system still add value with a natural basal drain.
- **G-watershed (up-scale):** the LW with-feature run shows a mass-consistent outlet-hydrograph /
  recharge change equal to the reach diversion × F × f_treat.

## 7. Workflow

TDD for the new metrics (lateral subsurface outflow at the gradient BC; the H1/H2/H3 mass-balance
ledgers; flow-accumulation contributing area), reusing `feature_analysis.py` / `fo_report.py`.
Pre-registration committed BEFORE runs → **Codex adversarial review of THIS plan before proceeding
(Arik)** → build → run LW-storm baseline + 5 reach runs + LW-storm with-feature → record → Codex
review of results → visualization HTML. Runs in WSL `/root/parflow-runs/` (gitignored).

## 8. Open tunables for Arik sign-off

base soil (**clay**); reach size/res (**20×30×10 m @ 1 m**); storm (**~50 mm/2 h**); water table
(**~7 m below surface**); feature sizes (**2 m channel, drywell tunnels**); the chosen LW convergence
cell + **f_treat** (treated fraction, sets the up-scale magnitude). Locked items per §Origin.
