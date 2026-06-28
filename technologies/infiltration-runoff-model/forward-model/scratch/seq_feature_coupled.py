"""Stage 0 spike (plan docs/plans/2026-06-28-pids-feature-overland-coupling.md): GENUINE coupled PIDS
embedded feature on the operator-split convergent-overland host.

The production paths do NOT give genuine conveyance: CoupledProblem.add_embedded_exchange is a
prescribed-rate ridge source (coupling.py:593-596), SequentialCoupledProblem defers features
(sequential_coupling.py:66,123-125). The blocked [psi,H_f] Newton with conveyance + storage +
sign-paired exchange is demonstrated only on a toy host (tests/test_feature_embedding.py,
scratch/m4_impact_experiments.py). THIS lifts it onto the FULL operator-split host (Richards + Manning
routing + GHB/inlet/drain + the conserving ledger) on a convergent tilted-V.

DESIGN (minimal, low-risk override of SequentialCoupledProblem):
  * _finalize_forms: let the parent build rp.F (bulk + pond + GHB + interior) + the routing graph +
    the ledger baseline; then ADD feat.exchange_into_host(rp._v, psi) to rp.F and build a BLOCKED
    NonlinearProblem([rp.F, F_hf], [psi, feat.Hf]); SET rp._problem = the block. Because
    RichardsProblem._ensure_problem only builds when _problem is None (richards.py:250-251), the
    parent's step then solves the BLOCK with NO duplication of its route/retry/ledger logic.
  * step: clean feature entry (Hf := Hf_n), call super().step() (which solves the block), then on
    accept advance Hf_n := Hf + book any external feature discharge; on reject restore Hf.
  * balance/total_water: extend the conserved total with the feature storage + a cum_feature_discharge
    term for EXTERNAL feature flux (the end-BC conveyance discharge; the Stage-0.5 surface feed).

Exchange = the validated LINEAR sign-paired sigma (feature.py exchange_into_*): direction/trend are real
physics, MAGNITUDE is relative/uncalibrated (the honest m4_impact framing). The sorptive-Kirchhoff
closure is the deferred refinement.
"""
from __future__ import annotations

import numpy as np
import ufl
from dolfinx import fem
from dolfinx.fem.petsc import NonlinearProblem
from petsc4py import PETSc

from pids_forward.physics.sequential_coupling import SequentialCoupledProblem


class FeatureSequentialCoupled(SequentialCoupledProblem):
    """SequentialCoupledProblem + ONE genuine embedded feature solved in a blocked [psi, H_f] Newton."""

    # blocked ponding solve: 'basic' linesearch (bt/cp stall on ponding onset -- the parent's rationale)
    # + MUMPS direct on the [psi,H_f] block.
    _BLK_PETSC = {
        "snes_type": "newtonls", "snes_linesearch_type": "basic",
        "snes_rtol": 1e-9, "snes_atol": 1e-11, "snes_max_it": 40,
        "ksp_type": "preonly", "pc_type": "lu", "pc_factor_mat_solver_type": "mumps",
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._feat = None
        self._feat_end_bc = None      # optional list of (locator, value) Dirichlet on H_f (feature ends)
        self._blk_problem = None
        self._feat_stored0 = None     # feature storage at the IC (ledger baseline)
        self.cum_feature_discharge = 0.0   # cumulative EXTERNAL feature flux (end-BC discharge; + = out)
        self.last_feature_discharge = 0.0
        self._feeds = []              # surface->feature feeds: (footprint_top_dofs, intake Constant)
        self.cum_feature_feed = 0.0   # cumulative pond->feature transfer [m^3] (INTERNAL; diagnostic only)
        self.last_feature_feed = 0.0

    # -- feature registration -------------------------------------------------
    def add_embedded_feature(self, feat, *, end_bc=None):
        """Register ONE EmbeddedFeature (conveyance + storage + sign-paired sigma exchange) into the
        blocked solve. ``end_bc`` = optional LIST of ``(locator, value)`` Dirichlet specs on ``H_f``
        (e.g. ``[(low_end, h_out)]`` for a conveyance discharge end, or ``[(top_end, h_in)]`` for a
        charged inlet end, or both ends to impose a head drop)."""
        if self._feat is not None:
            raise NotImplementedError("FeatureSequentialCoupled currently supports ONE feature.")
        self._feat = feat
        self._feat_end_bc = list(end_bc) if end_bc else None
        self._built = False
        return feat

    def _end_bc_list(self):
        if not self._feat_end_bc:
            return []
        bcs = []
        for loc, val in self._feat_end_bc:
            dofs = fem.locate_dofs_geometrical(self._feat.V, loc)
            if dofs.size == 0:
                raise ValueError("add_embedded_feature: end_bc locator matched no H_f dof.")
            bcs.append(fem.dirichletbc(PETSc.ScalarType(float(val)), dofs, self._feat.V))
        return bcs

    def add_feature_feed(self, locator, coeff):
        """SURFACE -> FEATURE feed: capture ponded runoff at the top-surface footprint matched by
        ``locator`` (``q = coeff * d`` [m/day], ``d = max(psi,0)``, like a grate inlet) and transfer the
        captured VOLUME into the feature's stored head H_f (uniformly over Gamma -- conveyance then
        redistributes it). This is how the feature acts on RUNOFF: pond -> feature -> (conveyance +
        dispersal) soil/discharge. INTERNAL to the conserved total (pond down == feature storage up, to
        machine precision), so it does NOT enter cum_feature_discharge. ``coeff`` [1/day] (Constant or
        float). Footprint = the TOP dofs matched by ``locator``."""
        if self._feat is None:
            raise RuntimeError("add_feature_feed requires a feature (call add_embedded_feature first).")
        top = self._top_dofs_arr
        sel = top[locator(self._coords[top].T)]
        if sel.size == 0:
            raise ValueError("add_feature_feed: locator matched no TOP-surface node.")
        C = coeff if isinstance(coeff, fem.Constant) else fem.Constant(
            self.mesh, PETSc.ScalarType(float(coeff)))
        if not float(C.value) >= 0.0:
            raise ValueError(f"add_feature_feed requires coeff >= 0 [1/day]; got {coeff!r}")
        self._feeds.append((np.sort(sel).astype(np.int64), C))
        return C

    def _apply_feature_feed(self, dt):
        """Transfer captured pond into H_f, CONSERVING (pond removed == feature storage added). Called on
        an accepted step AFTER the parent's surface update, on the post-Richards pond. dHf uniform over
        Gamma: phi*A*dHf*|Gamma| == V_removed, so the conserved total is invariant under the feed."""
        feat = self._feat
        psi = self._rp.psi.x.array
        v_tot = 0.0
        for (dofs, C) in self._feeds:
            d_post = np.maximum(psi[dofs], 0.0)
            coeff = float(C.value)
            remove = np.minimum(coeff * d_post * dt, d_post)        # depth removed (clamped to the pond)
            psi[dofs] -= remove
            V = float(np.sum(remove * self._A_i[dofs]))             # volume captured [m^3]
            if V > 0.0:
                dHf = V / (feat.porosity * feat.area * feat.length)  # uniform over Gamma
                feat.Hf.x.array[feat._gamma_dofs] += dHf
                v_tot += V
        if self._feeds:
            self._rp.psi.x.scatter_forward()
            feat.Hf.x.scatter_forward()
        self.last_feature_feed = v_tot / dt if dt > 0 else 0.0
        self.cum_feature_feed += v_tot

    # -- form assembly: wrap the parent then build the blocked problem --------
    def _finalize_forms(self):
        super()._finalize_forms()          # builds rp.F, routing graph, ledger baseline; rp._problem=None
        if self._feat is None:
            return
        rp = self._rp
        feat = self._feat
        v_f = ufl.TestFunction(feat.V)
        # couple the feature into the psi residual (sign-paired with the feature block -> conservative)
        rp.F = rp.F + feat.exchange_into_host(rp._v, rp.psi)
        # the H_f residual: storage + 1-D conveyance + exchange-into-feature + the off-Gamma pin allocation
        F_hf = (feat.storage_form(v_f, rp.dt) + feat.conveyance_form(v_f)
                + feat.exchange_into_feature(v_f, rp.psi) + feat.Hf * v_f * feat._dPoff)
        self._blk_problem = NonlinearProblem(
            [rp.F, F_hf], [rp.psi, feat.Hf], bcs=[feat.pin_bc()] + self._end_bc_list(),
            petsc_options_prefix="featseq_", petsc_options=self._BLK_PETSC, kind="mpi")
        rp._problem = self._blk_problem    # the parent's step solves THIS block (richards.py:250-251)
        if self._feat_stored0 is None:
            self._feat_stored0 = feat.stored_water()

    # -- external feature flux (booked into cum_feature_discharge) -------------
    def _feature_discharge_rate(self):
        """Net EXTERNAL feature flux [m^3/day], SIGNED so + = water LEAVES the system via the feature
        end-BC (a conveyance discharge), - = water ENTERS (a charged inlet) -- matching cum_outflow /
        cum_drainage (positive sinks subtracted in balance()). From the feature water balance
        d(stored)/dt = (soil -> feature) - Q_end, with (soil -> feature) = -host_exchange_flux
        (host_exchange_flux is + INTO the host), so Q_end = -host_exchange_flux - d(stored)/dt. Returns 0
        with no end-BC (the soil<->feature exchange is internal to the conserved total)."""
        if self._feat_end_bc is None:
            return 0.0
        feat = self._feat
        d_stored = (feat.stored_water() - self._feat_stored_prev) / self._last_dt if self._last_dt else 0.0
        host_exch = feat.host_exchange_flux(self._rp.psi)   # + = into the host (feature loses to soil)
        return -host_exch - d_stored                        # Q_end: + = leaves the system via the end-BC

    # -- time stepping: feature retry-safety + ledger around the parent step ---
    def step(self, dt: float):
        if self._feat is None:
            return super().step(dt)
        feat = self._feat
        self._ensure_built()
        # clean per-step entry: the feature iterate restarts from the accepted t_n reference.
        feat.Hf.x.array[:] = feat.Hf_n.x.array
        feat.Hf.x.scatter_forward()
        Hf_entry = feat.Hf.x.array.copy()
        self._feat_stored_prev = feat.stored_water()
        self._last_dt = dt
        conv, it = super().step(dt)        # solves the blocked [psi, H_f] problem
        if conv:
            # 1. book the EXTERNAL end-BC discharge from the SOLVED state (before the feed, which is an
            #    internal pond->feature transfer that must NOT be counted as discharge).
            disch = self._feature_discharge_rate()
            self.cum_feature_discharge += dt * disch
            self.last_feature_discharge = disch
            # 2. apply the surface->feature feed (pond -> H_f, conserving); re-sync references after.
            self._apply_feature_feed(dt)
            self._rp.psi_n.x.array[:] = self._rp.psi.x.array
            self._rp.psi_n.x.scatter_forward()
            feat.Hf_n.x.array[:] = feat.Hf.x.array
            feat.Hf_n.x.scatter_forward()
        else:
            feat.Hf.x.array[:] = Hf_entry
            feat.Hf.x.scatter_forward()
        return conv, it

    # -- ledger: include the feature storage + external discharge --------------
    def total_water(self) -> float:
        base = super().total_water()
        return base + (self._feat.stored_water() if self._feat is not None else 0.0)

    def balance(self) -> float:
        self._ensure_built()
        feat0 = self._feat_stored0 or 0.0
        dtotal = self.total_water() - (self._w0 + self._surf0 + feat0)
        return dtotal - (self.cum_rain - self.cum_outflow - self.cum_drainage
                         - self.cum_feature_discharge + self.cum_handoff_imbalance)
