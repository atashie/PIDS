"""The meters (registration 5df0baf §2.2 item 9), from the residual's own face flows at each accepted step's end (backward
Euler: a flow at the step's end times dt is that step's volume). Volumes per metre along the channel [m^2], reported in
L/m (x 1000). Definitions are the record's (parflow/cases/unitcell_read.py, unitmesh.py; registration 4d34358 §3, §9.6,
§9.7):

- e per column: the flow into the ground through the soil surface (in-house: the top-face exchange of the residual;
  ParFlow-like: from the surface balance rain + sheet in - sheet out - change of pond, as the record's reader).
- C over the channel's columns, I over the 0.75 m of soil surface. For UNIT-0, I is over the same 0.75 m and the channel's
  position (0.25 m) is I_ch.
- X across every face between fill and soil, outward = fill -> soil, gross out and in taken face by face and step by step;
  walls (x faces) and base (z faces) apart; net.
- Q: the sheet leaving the last column. Run-on: Q_in dt. Pond: sum of dx h.
- Applied run-on (unitcell_read.applied_run_on): the first column's top cell's soil-side intake (its storage change plus dt
  times its outflow through its subsurface faces) minus what the column's surface balance supplies without run-on (rain on
  the column - sheet out of it - change of its pond). The run-on gap is run-on - applied run-on, cumulative; its largest
  |value| over the run is reported. Neither uses the residual's exchange e or the run-on term.
- S_f: pore water phi S V over the fill; its specific-storage part apart. psi_b: the mean pressure of the two cells that
  touch x = 0.5 m in the fill's lowest layer, plus half that layer's thickness.
- Bins: e summed over the 16 bins of 0.0625 m; the first column apart. Regions: storage (pore + Ss) of up, channel, down,
  below.
- Balances: the largest |cumulative imbalance| over the run: the unit (rain + run-on - outflow - change of storage and
  pond) and the fill (C - net X - change of the fill's storage).
- Admissibility (§3): over every accepted state, the smallest and largest S and p, the surface pressure (in-house p_s;
  ParFlow-like the top cell's p), the smallest pond depth, and the largest fall of any cell's p below its start (nothing
  dries the unit), each with its cell and time. The reviewer's B3 (2026-12-18): the largest |p - p_start| in the cells
  whose centre is deeper than 1.53 m (F's graded base cells), with its cell and time.
- Every accepted step's row (the series) has every cumulative volume, the four regions' storage and the state's extremes.
"""
import os
import sys

import numpy as np

import curves as cv

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "parflow", "cases"))
import unitmesh_marks as mm  # noqa: E402  (read, not changed)

L = 1000.0
DEEP_M = 1.53                                                   # the reviewer's B3 depth
H_TOP = 3.0


class Meters:
    def __init__(self, model, u0):
        m = self.m = model.m
        self.model = model
        self.channels = model.channels
        fc = m.fill_cols()
        self.cols_ch = np.zeros(m.nx, bool)
        self.cols_ch[fc] = True
        self.bins = m.bin_of_col()
        self.regions = {k: v.ravel() for k, v in m.region_masks().items()}
        j0 = m.fill_layers()[0]
        il, ir = m.base_center_cols()
        self.psi_cells = (m.idx(il, j0), m.idx(ir, j0))
        self.psi_half = 0.5 * m.dz[j0]
        self.fill = model.fill if self.channels else None
        self.rows = []
        self.cum = dict(rain=0.0, runon=0.0, Q=0.0, C=0.0, I=0.0, I_ch=0.0, Xout=0.0, Xin=0.0, Xwall_out=0.0, Xwall_in=0.0,
                        Xbase_out=0.0, Xbase_in=0.0, Xnet=0.0, runon_applied=0.0)
        self.bins_cum = np.zeros(16)
        self.col0_cum = 0.0
        self.stor0 = self._storage(u0)
        self.worst = dict(unit=0.0, fill=0.0, runon_gap=0.0)
        # the first column's top cell and its subsurface faces (the applied run-on)
        self.c0 = int(model.top[0])
        self.c0_out, self.c0_in = np.where(model.fa == self.c0)[0], np.where(model.fb == self.c0)[0]
        self.p_start = np.asarray(u0[:model.nc], float).copy()
        self.deep = np.where((H_TOP - model.z) > DEEP_M)[0]
        self.adm = {}
        self.readings = {}
        self.t = 0.0

    def _storage(self, u):
        pore, ss = self.model.storage(u[:self.model.nc])
        out = dict(total=float((pore + ss).sum()), pore=pore, ss=ss)
        if self.channels:
            out["fill_pore"] = float(pore[self.model.fill].sum())
            out["fill_ss"] = float(ss[self.model.fill].sum())
        out["regions"] = {k: float((pore + ss)[v].sum()) for k, v in self.regions.items()}
        return out

    def _pond(self, u):
        return float((self.m.dx * self.model.pond_depth(u)).sum())

    def _cell_storage(self, k, p):
        """Pore plus specific storage of cell k at pressure p [m^2] (the residual's storage term)."""
        mod = self.model
        S = float(mod.cur[mod.mat[k]].S(np.array([float(p)]))[0][0])
        return float(mod.V[k] * (mod.phi[k] * S + cv.SS * S * float(p)))

    def _applied_run_on(self, dt, u_old, u, rain, F, q):
        """unitcell_read.applied_run_on for one step [m^2]: cell 0's soil-side intake minus its surface balance without run-on."""
        mod, k = self.model, self.c0
        d_store = self._cell_storage(k, u[k]) - self._cell_storage(k, u_old[k])
        out = float(F[self.c0_out].sum() - F[self.c0_in].sum())
        soil_side = d_store + dt * out
        h1, h0 = mod.pond_depth(u)[0], mod.pond_depth(u_old)[0]
        dx0 = float(self.m.dx[0])
        return soil_side - (rain * dx0 * dt - q[0] * dt - dx0 * (h1 - h0))

    def _extreme(self, key, value, cell, t, low):
        cur = self.adm.get(key)
        if cur is None or (value < cur["value"] if low else value > cur["value"]):
            self.adm[key] = dict(value=float(value), cell=int(cell), t=float(t))

    def accept(self, t0, dt, u_old, u, rain, Qin, phase, iters, landing):
        """Called with the model's last residual evaluated at the accepted state u."""
        fl = self.model.last_fluxes()
        e, q, F = fl["e"], fl["q"], fl["F"]
        c = self.cum
        c["rain"] += rain * 1.0 * dt                      # rain on the 1 m of surface
        c["runon"] += Qin * dt
        c["Q"] += q[-1] * dt
        ev = e * dt
        if self.channels:
            c["C"] += ev[self.cols_ch].sum()
            c["I"] += ev[~self.cols_ch].sum()
            xf = self.model.fx_faces
            out = self.model.fx_sign * F[xf] * dt
            c["Xout"] += np.maximum(out, 0.0).sum()
            c["Xin"] += np.maximum(-out, 0.0).sum()
            c["Xwall_out"] += np.maximum(out[self.model.fx_wall], 0.0).sum()
            c["Xwall_in"] += np.maximum(-out[self.model.fx_wall], 0.0).sum()
            c["Xbase_out"] += np.maximum(out[~self.model.fx_wall], 0.0).sum()
            c["Xbase_in"] += np.maximum(-out[~self.model.fx_wall], 0.0).sum()
            c["Xnet"] += out.sum()
        else:
            c["I"] += ev[~self.cols_ch].sum()
            c["I_ch"] += ev[self.cols_ch].sum()
        np.add.at(self.bins_cum, self.bins, ev)
        self.col0_cum += ev[0]
        c["runon_applied"] += self._applied_run_on(dt, u_old, u, rain, F, q)
        gap = c["runon"] - c["runon_applied"]
        self.worst["runon_gap"] = max(self.worst["runon_gap"], abs(gap))
        st = self._storage(u)
        pond = self._pond(u)
        d_total = (st["total"] + pond) - (self.stor0["total"] + self._pond0)
        unit_imb = (c["rain"] + c["runon"] - c["Q"]) - d_total
        self.worst["unit"] = max(self.worst["unit"], abs(unit_imb))
        row = dict(t=t0 + dt, dt=dt, phase=phase, iters=iters, landing=landing, Q=q[-1] * dt, pond=pond, Q_cum=c["Q"],
                   C=c["C"], I=c["I"], I_ch=c["I_ch"], rain=c["rain"], runon=c["runon"], runon_applied=c["runon_applied"],
                   runon_gap=gap, unit_imb=unit_imb)
        if self.channels:
            row.update({k: c[k] for k in ("Xout", "Xin", "Xwall_out", "Xwall_in", "Xbase_out", "Xbase_in", "Xnet")})
        row.update(self._state_extremes(t0 + dt, u, st))
        if self.channels:
            d_fill = (st["fill_pore"] + st["fill_ss"]) - (self.stor0["fill_pore"] + self.stor0["fill_ss"])
            fill_imb = (c["C"] - c["Xnet"]) - d_fill
            self.worst["fill"] = max(self.worst["fill"], abs(fill_imb))
            p = u[:self.model.nc]
            row.update(S_f=st["fill_pore"], ss_f=st["fill_ss"], psi_b=float(0.5 * (p[self.psi_cells[0]] + p[self.psi_cells[1]]) + self.psi_half),
                       fill_imb=fill_imb)
        row.update({f"region_{k}": v for k, v in st["regions"].items()})
        self.rows.append(row)
        self.t = t0 + dt

    def _state_extremes(self, t, u, st):
        """The state's extremes for the row, and the run's extremes with their cells and times (self.adm)."""
        mod = self.model
        p = u[:mod.nc]
        S = st["pore"] / (mod.phi * mod.V)
        ps = u[mod.nc:] if mod.ns else p[mod.top]
        h = mod.pond_depth(u)
        under = self.p_start - p
        deep = np.abs(p[self.deep] - self.p_start[self.deep])
        kd = int(self.deep[np.argmax(deep)]) if len(self.deep) else -1
        ext = dict(S_min=(S, np.argmin(S), True), S_max=(S, np.argmax(S), False), p_min=(p, np.argmin(p), True),
                   p_max=(p, np.argmax(p), False), ps_min=(ps, np.argmin(ps), True), ps_max=(ps, np.argmax(ps), False),
                   h_min=(h, np.argmin(h), True), undershoot=(under, np.argmax(under), False))
        row = {}
        for key, (arr, i, low) in ext.items():
            row[key] = float(arr[i])
            self._extreme(key, arr[i], i, t, low)
        row["deep_dp_max"] = float(deep.max()) if len(self.deep) else 0.0
        if len(self.deep):
            self._extreme("deep_dp_max", row["deep_dp_max"], kd, t, False)
        return row

    def start(self, u0):
        self._pond0 = self._pond(u0)

    def reading(self, name):
        """Cumulative values at a reading time (a phase end), in L/m."""
        c = self.cum
        r = {k: L * v for k, v in c.items()}
        if self.channels:
            r["CI"] = r["C"] + r["I"]
        r["bins"] = (L * self.bins_cum).tolist()
        r["col0"] = L * self.col0_cum
        last = self.rows[-1]
        r["runon_gap"] = L * (c["runon"] - c["runon_applied"])
        r["regions_change"] = {k: L * (last[f"region_{k}"] - self.stor0["regions"][k]) for k in self.stor0["regions"]}
        r["t"] = last["t"]
        self.readings[name] = r
        return r

    def summary(self):
        rows = self.rows
        out = dict(readings=self.readings, worst_imbalance_L=dict(unit=L * self.worst["unit"], fill=L * self.worst["fill"]),
                   rain_L=L * self.cum["rain"], runon_L=L * self.cum["runon"], runon_applied_L=L * self.cum["runon_applied"],
                   worst_runon_gap_L=L * self.worst["runon_gap"], steps=len(rows))
        nx = self.m.nx
        where = lambda k: dict(i=int(k % nx), j=int(k // nx), depth_m=float(H_TOP - self.model.z[k]))   # noqa: E731
        adm = {}
        for key, v in self.adm.items():
            if key == "deep_dp_max":
                continue
            d = dict(v)
            if key in ("ps_min", "ps_max", "h_min"):
                d["column"] = d["cell"]
            else:
                d.update(where(d["cell"]))
            adm[key] = d
        out["admissibility"] = adm
        if "deep_dp_max" in self.adm:
            out["deep_dp_max"] = dict(self.adm["deep_dp_max"], depth_m=DEEP_M, **{f"cell_{k}": v for k, v in where(self.adm["deep_dp_max"]["cell"]).items()})
        if self.channels and rows:
            sf = L * np.array([r["S_f"] for r in rows])
            t = np.array([r["t"] for r in rows])
            out["Sf_max"] = float(sf.max())
            out["psi_b_max"] = float(max(r["psi_b"] for r in rows))
            t0 = np.concatenate([[0.0], t])
            s0 = np.concatenate([[L * self.stor0["fill_pore"]], sf])
            out["t95"] = mm.first_time(t0, s0, 28.57)            # the record's rule (linear between step ends)
        return out
