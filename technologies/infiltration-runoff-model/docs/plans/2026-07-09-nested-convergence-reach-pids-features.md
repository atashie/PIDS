# Nested convergence-reach PIDS experiment + coarse↔fine integration — PRE-REGISTRATION rev 4 (2026-07-10)

> **RETIRED AS A FORWARD PATH (2026-09-23).** Superseded by the represented-network plan
> (`2026-09-23-represented-network-plan.md`, rev. 3, decision §2.3): the reach's resolved-feature
> configuration (0.3 m channel inside a 1 m grid with an mm-scale top cell) is the failure mode that
> plan retires. The deck knobs, `convergence_ledger.py`, `reach_gates.py` and the canonical run
> scripts stay as tooling; the diagnosis record (`validation/sanity/reach_first_matrix_diagnosis__2026-07-10.md`)
> stays as evidence (plan §1). Nothing below is to be resumed.


**Origin.** Offline-nesting path (Arik): ParFlow cannot refine locally (variable dz only; horizontal
grid strictly uniform — [[pids-parflow-grid-constraints]]). So instead of resolving features inside
1 km LW, we build a **fine idealized-realistic convergence reach**, resolve PIDS features in it, and
**integrate it back into the abutting LW watershed model with mass balance** (one-way; no dynamic
feedback — Arik). LW (var_dz ✓, CLM pending) stays the real-watershed reproduction anchor.
Hardened over **three Codex adversarial passes** (rev 2 → rev 3 → rev 4); **rev-4 verdict: READY TO
PROCEED TO BUILD** (Codex, 2026-07-10 — all blockers closed, no new critical/major defects; §10).

**Arik's locked decisions:** (1) idealized zero-order basin (convergent hollow), not a literal LW
cut; (2) smaller reach with injected upslope inflow; (3) 10 m deep, **no basal free-drainage**,
subsurface exit = downslope **gradient-outflow** only; (4) integrate the reach into the watershed
model with mass balance.

## 1. Integration feasibility — VERIFIED against real LW output (probes 2026-07-09)

Handoff is **surface-dominated** (subsurface Darcy flux ~0 at 1 km; convergence is overland). LW
var_dz is a **steady spin-up** (near-saturated valleys) → do not borrow its state as the reach
antecedent. **Contributing area / flow width extractable** by flow-accumulation on real LW slopes
(convention self-calibrated to LW ponding, corr 0.76); small at zero-order-basin scale (median 3
cells) — the right scale for a hillslope hollow.

## 2. Coarse↔fine mass-balance framework (rev 4)

Notation: reach footprint `A_r = W_r·L_r` (20·30 = 600 m²); storm depth `P`; representative headwater
flow width `W_eff` from LW flow-accumulation (§10). PIDS treats area `A_treated = f_treat · A_cell`,
where `A_cell` = the LW convergence-cell planimetric area (1e6 m²) minus its valley-bottom/channel
cells, and `f_treat` = deployment coverage (default **0.10**, bounds 0.05–0.20).

**H1 — down-scale (LW → reach) inflow [HILLSLOPE-scale, Arik-approved refinement 2026-07-10].**
The reach is a **zero-order hillslope hollow**, so its runon is the flow from its OWN small upslope
contributing area, sized by a **hillslope contributing ratio `r`** (runon volume = `r · P · A_r`,
default `r ≈ 5`, swept `r ∈ {3, 8}` for the G-linearity gate). This replaces the earlier
`runon = Q_head · W_r/W_eff` from the locked LW cells — which turned out to be STREAM cells (36 &
500 km²): a 1% width-share of a 36 km² stream discharge is ~20× the reach rain and would fill any
600 m² hollow (a scale mismatch — a PIDS reach is a hillslope hollow, not a river). **The locked LW
cells (q50/q90) are now the UP-SCALE ANCHORS** (§3, H3) — where the treated hillslopes' reduced
outflow accumulates in the outlet hydrograph — NOT the runon source. **Runon is delivered at the SURFACE** of the upslope (y=0) inlet rows (a spatially-concentrated
overland-inflow flux on the inlet's top face), ON during the storm — so it can pond and route
overland (Hortonian) BEFORE infiltrating, the way a conveyance channel can actually intercept it.
**Superseded 2026-07-11 (Codex CRITICAL):** the earlier top-band PhaseSources *subsurface* source is
RETIRED — it bypassed infiltration (injected below the surface) and produced runoff=0 (the first-run
artifact). **Test H1:** the injected runon volume (measured host-side from the applied inlet flux) =
`r · P · A_r` to tolerance, AND inlet water must be able to become ponding/overland flow.

**H2 — reach closure [whole-domain, EXPLICIT Boolean masks].**
`rain·A_r + ∫runon dt = runoff_out + subsurf_out + ΔS_total`, where **`ΔS_total = ΔS_sub + ΔS_pond`**
(subsurface moisture θ·vol over all cells + surface ponded storage). Subsurface storage is partitioned
by **explicit, provably disjoint + exhaustive** masks (fixed depth `D_deep = 1.0 m` below surface):
- `M_feature` = trench + tunnel cells;
- `M_deepsoil = soil & (z_center < surface − D_deep) & ¬M_feature`;
- `M_rest = domain & ¬(M_feature ∪ M_deepsoil)`  (computed as the exact complement).
**Gate:** pairwise mask ∩ = ∅, `M_feature ∪ M_deepsoil ∪ M_rest = all cells`, and
`ΔS_feature + ΔS_deepsoil + ΔS_rest = ΔS_sub` numerically; H2 residual < **1 %** of input. Recharge =
the *label* for `ΔS_deepsoil` (a storage subset, not an added flux). `ΔS_pond` is transient surface
storage — part of the balance, NOT counted as retained diversion.

**H3 — up-scale (reach → LW), ATTRIBUTED + PERSISTENT retained diversion [area-scaled, sink-only].**
Retained diversion `D_retained = [ΔS_feature + ΔS_deepsoil]_(feature) − [same]_(baseline)`, computed
**only after both runs reach the same quasi-steady recession** (§8) so delayed runoff is not booked as
retention (Codex crit-1). Separately **decompose** `ΔRunoff = Δrecharge + Δsubsurf_out + ΔS_pond_diff +
timing_resid` and REPORT it (proves where reduced runoff went). Per-area `D' = D_retained / A_r`.
**Linearity requirement (Codex crit-3, gate G-linearity):** run the reach at ≥2 runon magnitudes
(50th & 90th `Q_head/W_eff`); up-scale by `A_treated` ONLY if `D'` is intensive within tolerance —
else claims are fenced to the tested unit. Watershed retained `= D' · A_treated`.

**LW coupling semantics = SINK-ONLY + external ledger (Codex crit-2 decision).** In the LW with-feature
run, apply ONLY a surface sink `−D'·A_treated` at the convergence cell (the intercepted runoff never
enters LW routing). Do **NOT** inject a subsurface source — LW's coarse near-saturated valley cells
would remobilize it (defeating retention) and that would be dynamic feedback inside LW. The retained
volume is booked in an **external ledger** (retained in features/deep soil, which a 1 km/6-layer model
cannot faithfully hold). **Global closure:** `LW surface removed = external retained = D'·A_treated`.
The watershed result is reported as TWO separate numbers: (i) LW outlet peak/volume reduction from
interception; (ii) the externally-booked retained/recharge volume — never conflated.

## 3. Runs

**LW (coarse):** LW baseline storm (provides `Q_head`, `W_eff`, untreated outlet); LW with-feature
(sink-only) at **2 contributing-area quantiles** (§10). 3 runs.

**Reach (fine unit-hollow) — Arik's 5 meta-experiments:** a baseline; b +channel(s); c +channel(s)
+tunnels; d baseline +0.10 m high-K (~loam) basal layer; e basal layer +channel(s) +tunnels.

**Pre-registered sensitivity / controls (artifact defenses):**
- **BC bracket** (Codex 7): a & e at {no lateral outflow, calibrated gradient-outflow, stronger
  conductance}; conclusions must persist.
- **No-flow-base diagnostic** (Codex round-2 #7): report bottom-layer saturation/head buildup and show
  `D_retained` is not concentrated against the no-flow base (since basal free-drainage is locked out).
- **Basal-pipe control** (Codex 8): d at 2 downslope-BC settings + lateral-flux exit location/residence.
- **Antecedent sensitivity** (Codex 13): a & e at a shallower water table.
- **Linearity** (Codex crit-3): reach at 2 runon magnitudes (folds into the 2-quantile design).
- **Grid convergence (Codex 2026-07-11, PRIMARY per the first-run over-infiltration finding):** the
  near-surface package must converge the feature DELTAS (b−a, c−b, d−a, e−c) — NOT just baseline
  runoff — across ≥2 packages that BOTH resolve the 0.3 m channel + 0.1 m basal. Baseline runoff is
  highly dz-sensitive (0.01→0.44→0.59), so a converged baseline is necessary but not sufficient; the
  science is the deltas. Plus solver diagnostics (nonlinear iters / dt cuts) once mm cells are in.
- *(Deferred optional:)* tunnels-only; until then claims = "incremental drywell effect given channels."

## 4. Reach construction

Adapt `feature_trench_tiltedv.py`. Convergent hollow: side slopes to a valley axis (Sx ≈ 0.10) +
downslope grade (Sy ≈ 0.05); exit at the low-y face. Footprint **20×30×10 m**, DX=DY **1 m**. **Custom
vertical grid (2026-07-11, over-infiltration fix):** a fine mm-scale near-surface package (thin top
cell, geometric growth) that BOTH converges the infiltration partition AND resolves the 0.3 m channel,
PLUS a thin ~0.10 m BOTTOM cell that resolves the basal layer, at a higher NZ (~24). (The deck's
`ZGROWTH` thins only the top at constant NZ — it worsens the basal — so a bespoke dz profile is
required.) Base soil **clay**; antecedent hydrostatic **WT ≈ 7 m below surface**. Features: conveyance
channel (high-K trench ~2 m × 0.3 m along the axis); infiltration tunnels (vertical high-K drywells).

## 5. Boundary conditions

- **Top:** OverlandFlow; design storm ~50 mm/2 h + recession.
- **Upslope (high y):** injected overland-inflow flux `runon(t)` (H1), m³/s → flux per face length
  over `W_r`; H1 integral test must pass. No subsurface inflow (=0).
- **Downslope (low y):** gradient-outflow (`DirEquilRefPatch` continuing the one-cell-upslope
  gradient) — the swept controlling knob (BC bracket, §3).
- **Base (z_lower):** no-flow. **Cross-slope sides (x):** no-flow (ridge divides).

## 6. Metrics

Per reach run: outlet runoff hydrograph (peak+volume); lateral subsurface outflow at the gradient BC;
disjoint buckets `ΔS_feature/ΔS_deepsoil/ΔS_rest` + `ΔS_pond`; `D_retained` (persistent);
`ΔRunoff` decomposition; H2 residual; bottom-layer buildup diagnostic. Watershed: LW outlet
peak/volume change, LW balance residual, external retained ledger.

## 7. Pre-registered gates (thresholds PINNED, Codex 9/11)

- **G-massbalance (PRIMARY):** H1 test passes; H2 residual < 1 %; masks disjoint+exhaustive; H3 global
  closure `surface-removed = external-retained` < 1 %.
- **G-nofill:** reach a books close, overflow is genuine saturation-excess, **and holds across the BC
  bracket**; bottom-layer buildup diagnostic shows no artificial against-base accumulation.
- **G-convey:** b cuts peak runoff by **≥ 10 %** of baseline peak AND H2 residual < 1 % AND
  `Δsubsurf_out` explains **< 30 %** of `ΔRunoff`.
- **G-tunnel:** `D_retained(c) − D_retained(b)` **≥ 5 %** of storm input volume.
- **G-basal:** d shifts partition toward lateral subsurface outflow vs a by a material margin **and
  survives the basal-pipe control**.
- **G-interaction:** e vs c — sign + magnitude of engineered value given a natural basal drain.
- **G-linearity:** `D'` intensive across the 2 runon magnitudes within **± 20 %**; else fence to unit.
- **G-watershed:** LW balance closes with sink-only; outlet reduction = routed portion of `D'·A_treated`
  at both quantiles.
- **G-robust:** feature conclusions persist across the BC bracket + antecedent range; else fenced.
- **G-gridconv (PRIMARY, Codex 2026-07-11):** the feature DELTAS (b−a, c−b, d−a, e−c on runoff,
  `D_retained`, `Δsubsurf_out`) converge across ≥2 near-surface packages that BOTH resolve the 0.3 m
  channel + 0.1 m basal — a claim stands only on converged deltas, not merely a converged baseline
  runoff. Solver diagnostics (nonlinear iters, dt cuts, any solver failures) reported at mm dz.
- **G-tunnel-BC (Codex 2026-07-11):** the tunnel D_retained sign/magnitude must survive the BC
  bracket (§3) — if negative only under a permissive gradient-outflow, it is a boundary-exit artifact,
  not drywell physics, and is reported as such.

## 8. Accounting window (Codex 12 + crit-1 persistence)

Every reach + LW run continues until outlet and subsurface fluxes fall below **ε = 1 % of peak** and
the storage-change rate is **< 0.5 %/step** (quasi-steady). `D_retained` is differenced only at that
common recession state (or reported as `D_retained(t)` with the persistent post-recession value used).

## 9. Workflow

TDD for new metrics (lateral subsurface outflow; disjoint-mask H2 ledger; `ΔRunoff` decomposition;
H1/H3 tests; `D'` linearity; flow-accumulation `W_eff`). Pre-registration committed BEFORE runs →
Codex re-review of rev 4 → build → run → record → Codex review of results → visualization. Runs in
WSL `/root/parflow-runs/` (gitignored).

## 10. Codex disposition (rounds 1–2) + pinned pre-registered choices

Round-1 (15 findings): all addressed in rev 3. Round-2 verification: 1–4,7–10,12,13,15 RESOLVED;
partials 5,6,11,14 and 4 fresh criticals → closed in rev 4:
- **crit-1 timing artifact →** §8 persistence: difference `D_retained` only at common quasi-steady state.
- **crit-2 sink+source →** §2 **decision: sink-only + external ledger** (no LW subsurface re-injection).
- **crit-3 D′ linearity →** §2 + §7 G-linearity: verify intensive before area up-scaling.
- **mask precision (r2-4/5) →** §2 explicit Boolean masks + numeric exhaustiveness gate incl. ΔS_pond.
- **#5 A_cellhs →** §2 defined: `A_cell` = LW cell area − valley cells; `A_treated = f_treat·A_cell`.
- **#9 thresholds →** §7 pinned (10 %, 30 %, 5 %, ±20 %) now, independent of feature outcomes.
- **#14 quantiles →** two 50th/90th cells are pilot/bracket cases; watershed claim fenced to them.
- unused `r` removed (H1 uses `W_eff` directly).

**Fixed before runs:** LW cells = interior ponded cells nearest the **50th & 90th** contributing-area
percentiles — **LOCKED (2026-07-10, `lw_cell_selection.py`): q50 = (y=14,x=6), A=36 km², W_eff≈2000 m;
q90 = (y=21,x=31), A=500 km², W_eff≈2000 m** (ponded-convergence-cell distribution: median 36, 90th
499, max 689 cells). `Q_head(t)` magnitude from the LW-storm run (topography-fixed selection stable).
`f_treat` 0.10 (0.05–0.20); `D_deep` 1.0 m; base soil clay; reach 20×30×10 m @ 1 m; storm ~50 mm/2 h;
WT ~7 m; gate thresholds as §7.
