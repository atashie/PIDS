"""Stage 0/1 spike (plan docs/plans/2026-06-28-pids-feature-overland-coupling.md): GENUINE coupled PIDS
embedded feature(s) on the operator-split convergent-overland host, with a CAPACITY-CAPPED exchange +
feature OVERFLOW (the physics fix from the Stage-1 pilot diagnostic).

The production paths do NOT give genuine conveyance: CoupledProblem.add_embedded_exchange is a
prescribed-rate ridge source (coupling.py:593-596), SequentialCoupledProblem defers features
(sequential_coupling.py:66,123-125). This lifts the blocked [psi, H_f...] Newton (conveyance + storage +
exchange) onto the FULL operator-split host (Richards + Manning routing + GHB/inlet/drain + the conserving
ledger) on a convergent tilted-V, with one or more features (channel + tunnel together).

THE EXCHANGE (capacity-capped, physically grounded -- fixes the pilot's H_f-explosion / soil
over-pressurization):
  exch_density = eff * (2*pi*Ks) * w(psi) * (H_f - psi)          [per unit ridge length]
  * (2*pi*Ks) is the SATURATED cylindrical wall conductance (a derived scale, not an ad-hoc sigma).
  * eff in [0,1] is the wall EFFICIENCY / lining factor (feat.sigma; 0 = clay-lined / sealed).
  * w(psi) is the DIRECTIONAL capacity throttle: DISPERSE (H_f>psi) is limited by the soil's remaining
    AIR capacity (theta_s-theta)/(theta_s-theta_r) -> 0 as the soil SATURATES (the no-Ss storage cap, so
    the feature cannot over-pressurize saturated soil); DRAIN (H_f<psi) is limited by mobility kr(psi)
    -> 0 as the soil dries. Sign-paired host/feature on the SAME edges -> conserves to machine precision.
FEATURE OVERFLOW: the surface->feature feed is capped at the feature's headroom (H_f mean <= h_max); the
un-captured pond STAYS on the surface (-> routes/runs off). Together the throttle bounds psi and the feed
cap bounds H_f -- a soakaway fills, the soil around it saturates, and the excess overflows (the real
behaviour the diagnostic showed missing).

Linear-in-(H_f-psi) with the Ks scale -> magnitude is PHYSICALLY GROUNDED but still approximate (the full
sorptive-Kirchhoff closure is the deferred refinement). Serial-only.
"""
from __future__ import annotations

import numpy as np
import ufl
from dolfinx import fem
from dolfinx import mesh as dmesh
from dolfinx.fem.petsc import NonlinearProblem
from mpi4py import MPI
from petsc4py import PETSc

from pids_forward.physics.sequential_coupling import SequentialCoupledProblem


class FeatureSequentialCoupled(SequentialCoupledProblem):
    """SequentialCoupledProblem + embedded feature(s) (capacity-capped exchange + overflow) in a blocked
    [psi, H_f...] Newton."""

    _BLK_PETSC = {
        "snes_type": "newtonls", "snes_linesearch_type": "basic",
        "snes_rtol": 1e-9, "snes_atol": 1e-11, "snes_max_it": 40,
        "ksp_type": "preonly", "pc_type": "lu", "pc_factor_mat_solver_type": "mumps",
    }
    H_MAX_DEFAULT = 0.5      # feature overflow head [m]: feed stops filling above this (excess pond stays)
    H_REF = 0.005            # feature-emptying scale [m]: disperse -> 0 only as H_f -> 0 (conduit empties at 0)
    R_W = 0.075              # feature radius [m] (150 mm diameter)
    R_OUT = 0.5              # disperse far-field radius [m] (~half the 1 m network spacing)
    G_GEO = 2.0 * np.pi / np.log(R_OUT / R_W)   # cylindrical wall conductance per ridge length [-]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._feats = []              # list of dicts: feat, end_bc, h_max, stored0, stored_prev, Hf_entry
        self._feeds = []              # surface->feature feeds: (footprint_top_dofs, intake Constant, feat)
        self._exch_forms = []         # per-feature host-exchange flux scalar form (+ = into the host)
        self._blk_problem = None
        self.cum_feature_discharge = 0.0   # cumulative EXTERNAL feature flux (end-BC; + = leaves system)
        self.last_feature_discharge = 0.0
        self.cum_feature_feed = 0.0   # cumulative pond->feature transfer [m^3] (INTERNAL; diagnostic)
        self.cum_feature_overflow = 0.0    # pond NOT captured because the feature was full [m^3] (diag)
        self.last_feature_feed = 0.0
        self._last_dt = 0.0

    # -- feature registration -------------------------------------------------
    def add_embedded_feature(self, feat, *, end_bc=None, h_max=None):
        """Register an EmbeddedFeature into the blocked solve. ``end_bc`` = optional list of
        ``(locator, value)`` H_f Dirichlets (e.g. a conveyance discharge end). ``h_max`` = the overflow
        head [m] (the feed stops filling the feature above it; default H_MAX_DEFAULT). ``feat.sigma`` is
        the wall EFFICIENCY in [0,1] (0 = sealed)."""
        self._feats.append({"feat": feat, "end_bc": list(end_bc) if end_bc else None,
                            "h_max": float(self.H_MAX_DEFAULT if h_max is None else h_max), "stored0": None})
        self._built = False
        return feat

    def add_feature_feed(self, locator, coeff, feat=None):
        """SURFACE -> FEATURE feed: capture ponded runoff ``q=coeff*d`` at the top-surface footprint and
        transfer the captured VOLUME into ``feat`` (uniform over Gamma), CAPPED at the feature headroom
        (H_f mean <= h_max); the un-captured pond stays on the surface (overflow). INTERNAL to the
        conserved total, so NOT booked as discharge. ``feat`` defaults to the first feature."""
        if not self._feats:
            raise RuntimeError("add_feature_feed requires a feature (call add_embedded_feature first).")
        target = feat if feat is not None else self._feats[0]["feat"]
        top = self._top_dofs_arr
        sel = top[locator(self._coords[top].T)]
        if sel.size == 0:
            raise ValueError("add_feature_feed: locator matched no TOP-surface node.")
        C = coeff if isinstance(coeff, fem.Constant) else fem.Constant(
            self.mesh, PETSc.ScalarType(float(coeff)))
        if not float(C.value) >= 0.0:
            raise ValueError(f"add_feature_feed requires coeff >= 0 [1/day]; got {coeff!r}")
        self._feeds.append((np.sort(sel).astype(np.int64), C, target))
        return C

    def _end_bcs_all(self):
        bcs = []
        for rec in self._feats:
            f = rec["feat"]
            bcs.append(f.pin_bc())
            for (loc, val) in (rec["end_bc"] or []):
                dofs = fem.locate_dofs_geometrical(f.V, loc)
                if dofs.size == 0:
                    raise ValueError("add_embedded_feature: end_bc locator matched no H_f dof.")
                bcs.append(fem.dirichletbc(PETSc.ScalarType(float(val)), dofs, f.V))
        return bcs

    # -- the sorptive (Kirchhoff) capacity-capped exchange ---------------------
    def _exch_density(self, f, psi):
        """Per-length SORPTIVE exchange flux density (+ = feature -> soil/host). Driver = the soil's
        Kirchhoff matric flux potential difference int_psi^Hf K dpsi = Phi(Hf)-Phi(psi): it is LARGE into
        DRY soil (capillary sorptivity -- a saturated wall against dry soil drives a strong flux, so the
        feature wets the surrounding soil across the WHOLE vertical profile, not just where it is already
        wet), -> 0 as the soil saturates (psi->Hf), and BOUNDED (Phi saturates as K->0/Ks, so no
        huge-gradient stiffness -- the failure of the linear kr*(Hf-psi) form). Cylindrical wall
        conductance G_GEO = 2*pi/ln(R_out/r_w). DISPERSE (Hf>psi) is gated by the soil's remaining AIR
        capacity (no-Ss storage cap: stops over-pressuring saturated soil) and by feat_water (the conduit
        empties at Hf=0, can't give water it doesn't hold); DRAIN (Hf<psi) uses the full Kirchhoff (the
        soil mobility is already inside the integral)."""
        s = self.soil
        dPhi = s.kirchhoff_ufl(psi, f.Hf)                          # int_psi^Hf K dpsi = Phi(Hf)-Phi(psi)
        air = ufl.max_value((s.theta_s - s.theta_ufl(psi)) / (s.theta_s - s.theta_r), 0.0)
        feat_water = ufl.max_value(ufl.min_value(f.Hf / self.H_REF, 1.0), 0.0)
        g = ufl.conditional(ufl.gt(f.Hf, psi), air * feat_water, 1.0)   # disperse: air+empty caps; drain: full
        return f.sigma * self.G_GEO * g * dPhi

    # -- form assembly: wrap the parent then build the blocked problem --------
    def _finalize_forms(self):
        super()._finalize_forms()          # builds rp.F, routing graph, ledger baseline; rp._problem=None
        if not self._feats:
            return
        rp = self._rp
        F_hfs, funcs = [], [rp.psi]
        # ONE shared ridge meshtags for the host-exchange terms in F_psi (one subdomain_data per integral
        # type per form). Tag k+1 = feature k's edges.
        edim = self._feats[0]["feat"]._edim
        all_e = np.concatenate([rec["feat"].feat_edges for rec in self._feats])
        all_t = np.concatenate([np.full(rec["feat"].feat_edges.size, k + 1, dtype=np.int32)
                                for k, rec in enumerate(self._feats)])
        if np.unique(all_e).size != all_e.size:
            raise NotImplementedError("features share a ridge edge (overlapping Gamma).")
        order = np.argsort(all_e)
        host_ft = dmesh.meshtags(self.mesh, edim, all_e[order], all_t[order])
        dG_host = ufl.Measure("ridge", domain=self.mesh, subdomain_data=host_ft)
        self._exch_forms = []
        for k, rec in enumerate(self._feats):
            f = rec["feat"]
            v_f = ufl.TestFunction(f.V)
            exch = self._exch_density(f, rp.psi)                 # + = feature -> soil
            rp.F = rp.F - exch * rp._v * dG_host(k + 1)          # source into the host soil
            F_hfs.append(f.storage_form(v_f, rp.dt) + f.conveyance_form(v_f)
                         + exch * v_f * f.dGamma + f.Hf * v_f * f._dPoff)   # sink on H_f (same edges)
            funcs.append(f.Hf)
            self._exch_forms.append(fem.form(exch * dG_host(k + 1)))        # host-exchange flux (+into host)
            if rec["stored0"] is None:
                rec["stored0"] = f.stored_water()
        self._blk_problem = NonlinearProblem(
            [rp.F] + F_hfs, funcs, bcs=self._end_bcs_all(),
            petsc_options_prefix="featseq_", petsc_options=self._BLK_PETSC, kind="mpi")
        rp._problem = self._blk_problem

    # -- external feature flux (booked into cum_feature_discharge) -------------
    def _feature_discharge_rate(self, k):
        """Net EXTERNAL feature flux [m^3/day] for feature k via its end-BC, + = leaves the system. From
        d(stored)/dt = (soil->feature) - Q_end with (soil->feature) = -(host exchange), so
        Q_end = -host_exch - d(stored)/dt. 0 with no end-BC."""
        rec = self._feats[k]
        if not rec["end_bc"]:
            return 0.0
        f = rec["feat"]
        d_stored = (f.stored_water() - rec["stored_prev"]) / self._last_dt if self._last_dt else 0.0
        host_exch = self.mesh.comm.allreduce(fem.assemble_scalar(self._exch_forms[k]), op=MPI.SUM)
        return -host_exch - d_stored

    def _apply_feature_feed(self, dt):
        """Transfer captured pond into each fed feature's H_f, CAPPED at h_max (overflow) and CONSERVING
        (pond removed == feature storage added)."""
        psi = self._rp.psi.x.array
        v_tot = overflow = 0.0
        for (dofs, C, feat) in self._feeds:
            d_post = np.maximum(psi[dofs], 0.0)
            remove_full = np.minimum(float(C.value) * d_post * dt, d_post)   # depth the feed would take
            V_full = float(np.sum(remove_full * self._A_i[dofs]))
            if V_full <= 0.0:
                continue
            cap = feat.porosity * feat.area * feat.length                    # storage per unit head [m^2]
            rec = next(r for r in self._feats if r["feat"] is feat)
            headroom = cap * max(0.0, rec["h_max"] - feat.stored_water() / cap) if cap > 0 else 0.0
            scale = 1.0 if V_full <= headroom else (headroom / V_full if headroom > 0 else 0.0)
            V_t = scale * V_full
            psi[dofs] -= scale * remove_full                                 # remove only the captured pond
            if V_t > 0.0:
                feat.Hf.x.array[feat._gamma_dofs] += V_t / cap
            v_tot += V_t
            overflow += V_full - V_t                                         # left on the surface
        if self._feeds:
            self._rp.psi.x.scatter_forward()
            for rec in self._feats:
                rec["feat"].Hf.x.scatter_forward()
        self.last_feature_feed = v_tot / dt if dt > 0 else 0.0
        self.cum_feature_feed += v_tot
        self.cum_feature_overflow += overflow

    # -- time stepping: feature retry-safety + ledger around the parent step ---
    def step(self, dt: float):
        if not self._feats:
            return super().step(dt)
        self._ensure_built()
        self._last_dt = dt
        for rec in self._feats:
            f = rec["feat"]
            f.Hf.x.array[:] = f.Hf_n.x.array
            f.Hf.x.scatter_forward()
            rec["Hf_entry"] = f.Hf.x.array.copy()
            rec["stored_prev"] = f.stored_water()
        conv, it = super().step(dt)            # solves the blocked [psi, H_f...] problem
        if conv:
            disch = sum(self._feature_discharge_rate(k) for k in range(len(self._feats)))
            self.cum_feature_discharge += dt * disch
            self.last_feature_discharge = disch
            self._apply_feature_feed(dt)
            self._rp.psi_n.x.array[:] = self._rp.psi.x.array
            self._rp.psi_n.x.scatter_forward()
            for rec in self._feats:
                f = rec["feat"]
                f.Hf_n.x.array[:] = f.Hf.x.array
                f.Hf_n.x.scatter_forward()
        else:
            for rec in self._feats:
                f = rec["feat"]
                f.Hf.x.array[:] = rec["Hf_entry"]
                f.Hf.x.scatter_forward()
        return conv, it

    # -- ledger: include the feature storage + external discharge --------------
    def total_water(self) -> float:
        return super().total_water() + sum(rec["feat"].stored_water() for rec in self._feats)

    def balance(self) -> float:
        self._ensure_built()
        feat0 = sum((rec["stored0"] or 0.0) for rec in self._feats)
        dtotal = self.total_water() - (self._w0 + self._surf0 + feat0)
        return dtotal - (self.cum_rain - self.cum_outflow - self.cum_drainage
                         - self.cum_feature_discharge + self.cum_handoff_imbalance)
