# PIDS Embedded-Feature × Convergent-Overland Coupling — Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Demonstrate the effect of genuine PIDS embedded features — a **conveyance channel** (conveyance *down* the feature + distributed exchange with the soil it passes) and an **infiltration tunnel** (disperses water into the soil) — on the runoff/infiltration partition, on a **convergent hillslope**, in a **closed (no lateral drainage)** domain and a **Darcian-draining** domain, across **loam / sand / clay** and a **small / large storm**.

**Architecture:** Extend the validated operator-split coupling (`SequentialCoupledProblem`): keep the explicit Manning routing sweep unchanged; turn the implicit Richards-alone solve into a **blocked `[ψ, H_f]` Newton** that adds the `EmbeddedFeature` residual (conveyance + storage + sign-paired soil exchange). The feature lives in the implicit subsurface solve (its natural home — "embedded features stay implicit"); convergent surface flow is handled by the explicit routing (no galerkin sawtooth, no upwind-monolith-with-an-extra-block). Conservation is extended to `total = ∫θ dV + ∫max(ψ,0) ds_top + feature storage`. Start with the **validated linear sign-paired exchange (constant σ)** — direction/trend real, magnitude relative — deferring the calibrated sorptive-Kirchhoff closure.

**Tech Stack:** DOLFINx 0.10 (P1, lumped), WSL conda env `pids-fem`, serial, BLAS threads pinned. Reuses `pids_forward.physics.{richards, overland_routing, overland_edge_kernel, feature, constitutive}`. Run pattern: `wsl bash -c 'cd .../forward-model && export PATH="/root/miniforge3/envs/pids-fem/bin:$PATH" && export PYTHONPATH=. OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 && python -u ...'`.

---

## STATUS (2026-06-28, updated)

**Stages 0, 0.5, 1 BUILT + COMMITTED on `main`** (`157a586`, `2263886`, `ca545fb`). `FeatureSequentialCoupled`
(`scratch/seq_feature_coupled.py`) solves one+ features in a blocked `[ψ,H_f…]` Newton on the operator-split
host; 11 TDD tests; conserves ~1e-11. **GOAL REAFFIRMED (Arik): hydrologically REALISTIC physics that
accurately describes PIDS impact — realism above all; size/density/placement OPTIMIZATION is FUTURE work.**

**The Stage-1 pilot drove a physics fix (record `validation/sanity/feature_coupled_stage0_review__2026-06-28.md`):**
the first linear-σ exchange was unbounded → over-charged the feature (H_f→+40 m) and over-pressurized no-Ss
saturated soil (ψ→+4 m). REPLACED by a **capacity-capped, physically-grounded exchange** `eff·(2π·Ks)·w(ψ)·
(H_f−ψ)` (w = directional capacity throttle: air-capacity for disperse → 0 at saturation, kr for drain) **+
feature overflow** (feed capped at headroom; excess pond runs off). Bounds H_f and ψ; conserves. **Feature
diameter = 150 mm.** Findings: the draining domain is the realistic setting (sheds ~51%); a single 150 mm
feature is physically undersized (~5% of a hillslope storm) → PIDS value needs a NETWORK. **NEXT: a
comparison HTML — single central channel+tunnel vs a parallel network (channels+tunnels every 1 m).** The
sorptive-Kirchhoff closure is the deferred exchange refinement; Codex review pending the companion restore.

The Stage 0–2 detail below is the original plan; the linear-σ exchange there is superseded by the
capacity-capped form above.

---

## Background & binding constraints (read before starting)

**Why this is a build, not a script** (confirmed in code):
- `CoupledProblem.add_embedded_exchange` (coupling.py:593–596, 717–760) is a **prescribed-rate ridge source** `F_psi −= rate_const·v_ψ·dΓ`; the rate comes from `WellIndexExchange` (a localized well closure, validated only for homogeneous loam/sand disperse, R_out≥40 r_w). **No `H_f` field, no conveyance, no distributed exchange.**
- `SequentialCoupledProblem` **defers** embedded features (sequential_coupling.py:66, 123–125).
- Genuine coupled conveyance is demonstrated only on a **toy linear/bare Richards host** (`tests/test_feature_embedding.py::test_blocked_newton_exchange_conserves_total_water`, `scratch/m4_impact_experiments.py`) — never with overland + convergent topography + drainage.

**The reusable building blocks** (all production, tested):
- `EmbeddedFeature` (feature.py): `conveyance_form(v)`, `storage_form(v,dt)`, `exchange_into_feature(v,ψ)` / `exchange_into_host(w,ψ)` (sign-paired, σ), `hf_residual(v)` (conveyance + off-Γ pin), `pin_bc()`, `stored_water()`, `conveyance_current()`, `host_exchange_flux(ψ)`. **P1-only; feature edges must be INTERIOR (not on the domain boundary) — feature.py:78–80.**
- The blocked solve pattern (m4_impact_experiments.py:57–73): `F_psi = richards_residual + feat.exchange_into_host(w, ψ)`; `F_hf = feat.storage_form(v,dt) + feat.conveyance_form(v) + feat.exchange_into_feature(v,ψ) + feat.Hf*v*feat._dPoff`; `NonlinearProblem([F_psi, F_hf], [psi, feat.Hf], bcs=[feat.pin_bc(), …], kind="mpi")`.
- Operator-split host (sequential_coupling.py): `route_excess` sweep, pond-in-ψ (`max(ψ,0)` on a **lumped vertex** `ds_top` — the load-bearing conservation match), GHB (`add_drainage_bc`), interior drain, the omega-relaxed lateral source, the band dt-controller, the `balance()` ledger.
- Convergent topography (`scratch/_p3_convergent_fixture.py`): `convergent_zb(W,Lx,Ly,Xc,SX,SY) = SY*(Ly−y) + SX*max(|x−Xc|−W/2, 0)`; outlet `add_outflow_bc(lambda x: isclose(x[1],Ly) & |x−Xc|≤W/2, slope=SY)`.

**Non-negotiables:**
1. **Conservation closes** (`balance()` extended with feature storage **and** a `cum_feature_discharge` term for any external feature flux — the end-BC current and the Stage-0.5 feed/discharge) to ~1e-9·input. This is the falsifiable gate (the linear-σ exchange is structurally sign-paired → soil↔feature exchange conserves by construction; the only external feature fluxes are the end-BC discharge and the surface feed, which MUST be booked). **Split the tests:** global-balance tests use a feature with NO external flux (sealed σ=0 *or* σ>0 with H_f free, no end-BC); end-BC/feed tests check direction + local flux + the booked discharge, and only close globally once `cum_feature_discharge` is booked.
2. **Reduce-to-baseline:** with the feature inert (σ=0, no end-BC, no feed), the partition matches plain `SequentialCoupledProblem` to **solver tolerance (~1e-10)** — NOT bit-identical (the blocked `[ψ,H_f]` linear system differs from the single-field solve; with σ=0 the Jacobian is block-diagonal so ψ is unchanged to round-off). The feature must not perturb the host when inert.
3. **Serial-only** (the routing graph + the conveyance_current diagnostic are serial). Guard loudly.
4. **Honesty labels:** the linear-σ exchange gives **relative** magnitude ("direction + trend real, magnitude uncalibrated") — every viz/record says so.
5. **No production destabilization in Stage 0:** build a scratch spike (`scratch/seq_feature_coupled.py`) that SUBCLASSES `SequentialCoupledProblem` and overrides only the form-assembly + the inner solve. Productionizing into `SequentialCoupledProblem.add_embedded_feature` is a later step, only after sign-off.

**Feature geometry (the two PIDS features):**
- **Conveyance channel:** interior horizontal edge-line just below the surface along the valley (`x≈Xc`, `z≈z_top−Δ`), `tangent=(0,1,0)` (toward the outlet at y=Ly), high `K_feat` (granular conduit), discharges at its downslope end (a low-head Dirichlet on `H_f` at `y=Ly`), exchanges with soil along its length.
- **Infiltration tunnel:** interior vertical edge-line under the convergence zone (`x≈Xc`, `y≈y_mid`, full depth minus the boundary cells), `tangent=(0,0,1)`, fed at its top, disperses into soil down its length.

---

## Stage 0 — the coupled feature solver (scratch spike, TDD)

**Files:**
- Create: `forward-model/scratch/seq_feature_coupled.py` — `FeatureSequentialCoupled(SequentialCoupledProblem)`: adds `add_embedded_feature(feat, *, end_bc=None)` and overrides `_finalize_forms` (build the blocked `[ψ,H_f]` problem) + `step` (blocked solve + feature storage in the ledger).
- Create: `forward-model/tests/test_feature_coupled_seq.py` — the Stage-0 gates.
- Reference: `pids_forward/physics/sequential_coupling.py`, `feature.py`, `scratch/m4_impact_experiments.py`, `scratch/_p3_convergent_fixture.py`.

### Task 0.1: Baseline — plain sequential split on the convergent V conserves

Confirm the *host* works on convergent topography before adding the feature (de-risks the fixture).

**Step 1 — failing test** (`test_feature_coupled_seq.py`):
```python
import numpy as np
from mpi4py import MPI
from dolfinx import mesh as dmesh
from pids_forward.physics.constitutive import VanGenuchten
from pids_forward.physics.sequential_coupling import SequentialCoupledProblem

LOAM = VanGenuchten(theta_r=0.078, theta_s=0.43, alpha=3.6, n=1.56, Ks=0.25)

def _convergent_mesh(nx=12, ny=16, nz=8, Lx=8.0, Ly=10.0, Lz=1.5):
    return dmesh.create_box(MPI.COMM_WORLD, [[0,0,0],[Lx,Ly,Lz]], [nx,ny,nz])

def _zb(Lx, Ly, W, SX, SY, Xc):
    return lambda x: SY*(Ly - x[1]) + SX*np.maximum(np.abs(x[0]-Xc) - 0.5*W, 0.0)

def test_baseline_convergent_conserves():
    Lx, Ly, Lz, W, SX, SY = 8.0, 10.0, 1.5, 2.0, 0.05, 0.02
    Xc = Lx/2
    prob = SequentialCoupledProblem(_convergent_mesh(), LOAM, n_man=0.05, route_substeps=4)
    prob.set_initial_condition(lambda x: 0.8 - x[2])          # water table ~0.8 m
    prob.set_topography(_zb(Lx,Ly,W,SX,SY,Xc))
    prob.add_rain(0.0)
    prob.add_outflow_bc(lambda x: np.isclose(x[1], Ly) & (np.abs(x[0]-Xc) <= 0.5*W+1e-6), slope=SY)
    prob.advance(t_end=0.15, dt=2e-3, storm_dur=0.05, storm_rain=1.0, dt_max=1e-2)
    assert abs(prob.balance()) < 1e-9 * max(prob.cum_rain, 1e-12)
    # PHYSICAL check: water concentrates on the valley line (pond on the floor > pond on the sides),
    # mirroring tests/test_convergent_dualdrain.py -- proves the convergent host routes correctly.
    d = np.maximum(prob.psi.x.array, 0.0)[prob._top_dofs_arr]
    xt = prob._coords[prob._top_dofs_arr, 0]
    on_floor = np.abs(xt - Xc) < 0.5 * W
    on_sides = np.abs(xt - Xc) > 0.5 * W + Lx / 12
    assert d[on_floor].mean() > d[on_sides].mean()
```
**Step 2 — run, expect PASS** (host is production; this validates the convergent fixture choice). Run: `python -u -m pytest tests/test_feature_coupled_seq.py::test_baseline_convergent_conserves -x` in WSL. If it FAILS (convergent + sequential pathology, or no concentration), STOP and report — that changes the plan (may need the upwind monolith host instead). **Also smoke the STIFF cell here** (clay soil, large storm) — clay near-saturation is the historical solver-pain regime; if the *baseline* host can't do clay+large on the convergent V, the feature build inherits that, so surface it now.
**Step 3 — commit** the test file.

### Task 0.2: Blocked `[ψ, H_f]` solve — `FeatureSequentialCoupled` skeleton

**Step 1 — failing test:** a sealed conveyance-only feature (σ=0) with a head drop across its ends conserves total water and carries the analytic 1-D Darcy current, embedded in the full operator-split host (no rain, no exchange → the feature is inert to mass but the blocked solve must run + conserve).
```python
def test_blocked_solve_runs_and_conserves_sealed_feature():
    from scratch.seq_feature_coupled import FeatureSequentialCoupled
    from pids_forward.physics.feature import EmbeddedFeature
    Lx, Ly, Lz, W, SX, SY = 8.0, 10.0, 1.5, 2.0, 0.05, 0.02; Xc = Lx/2
    msh = _convergent_mesh()
    prob = FeatureSequentialCoupled(msh, LOAM, n_man=0.05, route_substeps=4)
    prob.set_initial_condition(lambda x: 0.8 - x[2])
    prob.set_topography(_zb(Lx,Ly,W,SX,SY,Xc))
    prob.add_rain(0.0)
    prob.add_outflow_bc(lambda x: np.isclose(x[1],Ly) & (np.abs(x[0]-Xc)<=0.5*W+1e-6), slope=SY)
    # near-surface horizontal channel along the valley (interior edges, sealed σ=0)
    feat = EmbeddedFeature(msh, lambda x: np.isclose(x[0],Xc) & np.isclose(x[2], Lz - Lz/8),
                           tangent=(0.0,1.0,0.0), K_feat=10.0, area=0.02, porosity=0.4, sigma=0.0)
    prob.add_embedded_feature(feat)              # no end_bc -> H_f free, inert
    prob.advance(t_end=0.10, dt=2e-3, storm_dur=0.05, storm_rain=1.0, dt_max=1e-2)
    assert abs(prob.balance()) < 1e-9 * max(prob.cum_rain, 1e-12)
```
**Step 2 — run, expect FAIL** (`FeatureSequentialCoupled` / `add_embedded_feature` missing).
**Step 3 — implement** `FeatureSequentialCoupled`:
- `add_embedded_feature(feat, *, end_bc=None)`: store `self._feat = feat`, `self._feat_end_bc = end_bc` (a `(locator, value)` Dirichlet on `H_f`, or None); set `self._built = False`.
- Override `_finalize_forms`: call `super()._finalize_forms()` (builds `rp.F` with all surface/GHB/interior terms + the routing graph + the ledger baseline). Then **add the feature**: `rp.F = rp.F + feat.exchange_into_host(rp._v, rp.psi)`; build `v_f = ufl.TestFunction(feat.V)`; `F_hf = feat.storage_form(v_f, rp.dt) + feat.conveyance_form(v_f) + feat.exchange_into_feature(v_f, rp.psi) + feat.Hf*v_f*feat._dPoff`; assemble the blocked `NonlinearProblem([rp.F, F_hf], [rp.psi, feat.Hf], bcs=[feat.pin_bc()] + end_bc_list, kind="mpi", petsc_options=…MUMPS…)` and store as `self._blk_problem`. (Do NOT use `rp._problem` — the blocked problem replaces the single-field solve.)
- Override `step`: copy the parent's structure but replace `rp._ensure_problem(); rp._problem.solve()` with `self._blk_problem.solve()` and read the SNES off `self._blk_problem.solver`; advance `feat.Hf_n := feat.Hf` on accept; restore `feat.Hf := feat.Hf_n` on reject (retry-safe).
- Extend the ledger: **override `total_water`** to return `super().total_water() + (self._feat.stored_water() if self._feat else 0.0)`; snapshot `self._feat_stored0` at first build (the feature may be charged at IC). Add a `self.cum_feature_discharge` accumulator for **external** feature flux (the end-BC conveyance current booked in Task 0.3+, and the Stage-0.5 feed/discharge). **Override `balance()`**: `d(total) − (cum_rain − cum_outflow − cum_drainage − cum_feature_discharge + cum_handoff_imbalance)`. With no external feature flux, `cum_feature_discharge=0` and it reduces to the parent closure plus the (invariant) feature storage.
**Step 4 — run, expect PASS.** Debug conservation: the feature storage MUST be in the ledger or the closed-feature test leaks.
**Step 5 — commit.**

### Task 0.3: Conveyance current is correct in the coupled solve

**Step 1 — failing test:** with a low-head Dirichlet at the downslope end (`y=Ly`) and the feature charged elsewhere, `feat.conveyance_current()` ≈ `K_feat·area·ΔH/L` (the same primitive `test_feature_embedding` proves, now inside the coupled host). Tolerance ~few % (the coupled ψ-exchange perturbs the ends slightly; sealed σ=0 → exact to 1e-8).
**Step 2 — run/iterate; Step 3 — commit.**

### Task 0.4: Reduce-to-baseline (the inertness gate)

**Step 1 — failing test:** a feature with `σ=0` and no end-drive produces a partition (`cum_outflow`, `soil_water`) **identical** to plain `SequentialCoupledProblem` on the same case, to ~1e-10. (Proves the feature block doesn't leak into the host when inert.)
**Step 2 — run/iterate** (likely needs the pin + off-Γ allocation correct so H_f decouples cleanly); **Step 3 — commit.**

### Task 0.5: Direction — disperse and drain

**Step 1 — failing tests:**
- **Disperse** (infiltration tunnel): dry soil, feature charged (high `H_f` end-BC), σ>0 → soil water INCREASES near Γ and `feat.host_exchange_flux(ψ) > 0` (into the soil); conserves.
- **Drain:** wet soil, feature low-head outlet, σ>0 → soil water DECREASES near Γ, flux < 0; conserves.
- **Downslope conveyance interaction:** a charged channel sloping toward the outlet wets the DOWNSLOPE soil more than the upslope soil (conveyance carries water down the line before it disperses) — the "downslope interaction" the study targets.
**Step 2 — run/iterate; Step 3 — commit.**

### Task 0.6 — Codex review of Stage 0

Run the full suite (`pytest -q`), then hand Stage 0 to Codex (codex-companion, effort high): the blocked-solve correctness, the conservation-ledger extension (feature storage), the reduce-to-baseline guarantee, the retry-safety of `H_f` on rejected steps, and serial guards. Record to `validation/sanity/feature_coupled_stage0_review__2026-06-28.md`. Fix-then-ship.

**STOP for Arik sign-off before Stage 0.5.**

---

## Stage 0.5 — surface→feature feed (so features act on runoff)

The partition story needs the features to intercept **surface** water. Add a feed that transfers ponded water `max(ψ,0)` at the feature's surface-connected node(s) into `H_f` (conserving): pond ↓, feature storage ↑, then the feature conveys/disperses it.

**Files:** extend `scratch/seq_feature_coupled.py` (`feed_locator`, `feed_coeff`); extend `test_feature_coupled_seq.py`.

- **Task 0.5.1:** `add_feature_feed(locator, coeff)` — in the surface update (mirror `add_surface_inlet`, sequential_coupling.py:721–743), remove `coeff·d·dt` ponded depth at the matched top nodes and add the **same volume** to `feat.Hf` storage (depth-equiv via `φ·area·|Γ_feed|`), booked so `balance()` stays closed. **Test:** pond → feature → (disperse) soil; total conserves; with the channel discharging at the outlet end, captured pond leaves as feature discharge (a new ledger term `cum_feature_discharge`).
- **Task 0.5.2:** **Test** — feature ON vs OFF changes the partition in the expected direction (channel: more captured-to-discharge, less on-slope infiltration; tunnel: more infiltration, less runoff). Conserves.
- **Task 0.5.3 — Codex review** of the feed + the discharge ledger term. Record + fix-then-ship. **STOP for Arik sign-off.**

---

## Stage 1 — pilot (loam, both storms, closed domain, 4 feature configs)

**Files:** `scratch/seq_feature_matrix.py` (the run harness: `run(soil, storm, domain, feature_config)`), `scratch/make_feature_viz_html.py` (extends `make_partition_viz2_html.py` with the feature footprint marked + baseline-vs-feature partition deltas).

- **Feature configs:** `none` (baseline) · `channel` · `tunnel` · `both`.
- **Storms:** small ≈ 40 mm (rain 0.5 m/day × 0.08 d) · large ≈ 160 mm (rain 2.0 × 0.08). Confirm with Arik.
- **Mesh:** the r=3 near-surface package (from the partition work) layered on the convergent box, so the absolute partition is mesh-objective; feature edges sit in the uniform sub-package. (If the package + feature edges conflict, fall back to a moderate uniform vertical mesh for the pilot and note it.)
- **Tasks:** run the 4 configs (loam × small+large × closed) → capture the enriched fields (partition time series, ponding, head/saturation y–z cross-sections, **feature `H_f` + conveyance current + exchange flux along Γ**) → build the HTML → **Arik visual review** (is the effect visible, legible, directionally right?). Each run asserts `balance()` closes.

**STOP for Arik confirmation that the pilot representation + viz are right before the full matrix.**

---

## Stage 2 — full matrix (both domains × 3 soils × 2 storms × 4 configs = 48 runs)

- **Closed domain:** no `add_drainage_bc` (no-flow box).
- **Draining domain:** `add_drainage_bc` on the base (and/or downslope face), GHB external head at a datum (Darcian drainage out of the matrix).
- Run in batches (parallel single-threaded processes), each asserting conservation; clay/large are the stiff/slow cells (budget ~10–30 min each). Label the linear-σ magnitude as **relative**.
- **Deliverable:** a matrix HTML (rows = soil×storm×domain, cols = the 4 feature configs) showing the partition shift (Δrunoff, Δinfiltration, feature-captured, feature-discharge) + representative cross-sections; a short validation record. **Arik review.**

---

## Risks / open questions (flag for Codex + Arik)

1. **Blocked-solve robustness on stiff cells** (clay near-saturation, large storm): the blocked `[ψ,H_f]` MUMPS solve may need the band controller's retry + omega fallback (inherited) — verify it doesn't dt-collapse with the extra block. *Mitigation:* the conveyance/storage/pin block is linear in `H_f`; the nonlinearity stays in ψ.
2. **Feature edges vs the convergent mesh:** edges must be INTERIOR and align with the structured node lines at `x=Xc`. Verify `Xc` is a node plane and the chosen depth is a node level (the r=3 package z-levels). *Mitigation:* pick mesh resolutions so `x=Xc`, the channel depth, and the tunnel column are node-aligned.
3. **σ magnitude:** linear-σ is relative. Choose σ so the feature is neither inert nor dominant (a wall-conductance estimate `σ ≈ Ks·perimeter/r_w`); sweep it in the pilot. The calibrated sorptive-Kirchhoff closure (coupled `Omega` residual) is the documented future upgrade.
4. **Feed conservation:** the surface→feature transfer must book exactly (matched lumped vertex measure), like `add_surface_inlet`.
5. **Productionization:** if the spike validates, the eventual home is `SequentialCoupledProblem.add_embedded_feature` (production, full TDD) — out of scope for this study, noted for later.
6. **The step-override duplication is the main CODE risk.** Subclassing forces re-implementing the intricate parent `step` (route → lat_src → picard-retry → ledger) with `self._blk_problem.solve()` swapped in for `rp._problem.solve()`, plus `feat.Hf` retry-safety (reset to `Hf_n` on a rejected attempt, advance `Hf_n := Hf` on accept) and the feature-storage/discharge ledger. *Mitigation:* keep the override a near-verbatim copy of the parent with the three minimal changes flagged inline; the **reduce-to-baseline (0.4) + conservation (0.2) tests are the guard** — if the duplication drifts from the parent, they fail. NEVER call `rp._ensure_problem()`/`rp._problem` in the override (use `self._blk_problem` exclusively). If duplication proves brittle, fall back to a standalone harness that calls `route_excess` + the forms directly (more code, no inheritance coupling).
