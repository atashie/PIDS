"""STRIP-9 (chain registration 48e5bd2 §2.1, §2.2): nine units in one domain, x in [0, 9] m, a fill in each, on the unchanged
model and solver (model.py, solver.py, curves.py, meters.py are not changed).

StripMesh tiles one unit's mesh nine times in x (the planes x = 1, ..., 8 are mesh lines; each fill is the unit's fill
shifted by k m); it offers what model.Model uses (dx, dz, zc, nx, nz, ncell, fill_mask), so Model builds the strip's
material map, faces and surface unknowns as for one unit. Interior faces, the planes included, keep the ordinary coupling;
the sides and base are closed; the surface is closed at x = 0 (no run-on) with the kinematic outlet at x = 9 m.

StripMeters: from the residual's own flows at each accepted step's end, per unit as meters.py does for one unit (C, I, the
four exchange parts and net X, the surface water passed on, S_f with its Ss part, psi_b), per plane (the surface flow and
the subsurface flow each way across x = 0, ..., 9 m), and the balances: the whole domain; every fill (C - net X - change of
its pore and Ss storage); every unit as a region (rain on it, plus the surface and subsurface flows through both planes,
minus the change of its storage and pond). Volumes per metre of channel [m^2], read in L/m.

The slope (registration 68de303 §2.1, §2.2): slope and sheet_slope go to the model, whose x is the strip's (0 to 9 m); the
start is the constant-Phi state over the strip's x. The defaults are the level soil and the sheet at 0.02.
"""
import argparse
import csv
import json
import os
import sys
import time

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "parflow", "cases"))
import case  # noqa: E402
import curves as cv  # noqa: E402
import series_runon as sr  # noqa: E402
import unitmesh_marks as mm  # noqa: E402  (read, not changed: the trial's t95 rule)
from model import Model  # noqa: E402
from solver import Settings  # noqa: E402

L = 1000.0
S_TARGET = 28.57


class StripMesh:
    """n copies of a unit mesh side by side in x."""

    def __init__(self, unit, n=9):
        self.unit, self.n_units, self.nxu = unit, n, unit.nx
        self.dx, self.dz = np.tile(unit.dx, n), np.asarray(unit.dz, float)
        self.xe = np.concatenate([[0.0], np.cumsum(self.dx)])
        self.ze = np.concatenate([[0.0], np.cumsum(self.dz)])
        self.xc, self.zc = 0.5 * (self.xe[:-1] + self.xe[1:]), 0.5 * (self.ze[:-1] + self.ze[1:])
        self.nx, self.nz = len(self.dx), len(self.dz)
        self.ncell = self.nx * self.nz
        self.name = f"STRIP{n}x{unit.name}"

    def idx(self, i, j):
        return j * self.nx + i

    def unit_cols(self, k):
        return np.arange(k * self.nxu, (k + 1) * self.nxu)

    def fill_cols(self, k=0):
        return self.unit.fill_cols() + k * self.nxu

    def fill_layers(self):
        return self.unit.fill_layers()

    def fill_mask(self):
        m = np.zeros((self.nz, self.nx), bool)
        for k in range(self.n_units):
            m[np.ix_(self.fill_layers(), self.fill_cols(k))] = True
        return m

    def base_center_cols(self, k=0):
        il, ir = self.unit.base_center_cols()
        return il + k * self.nxu, ir + k * self.nxu

    def plane_faces(self, model, k):
        """The x faces of the plane x = k m (1 <= k < n), bottom to top."""
        return np.where(model.f_is_x & (model.fa % self.nx == k * self.nxu - 1))[0]


class StripMeters:
    def __init__(self, model, sm, u0):
        self.model, self.sm, self.n = model, sm, sm.n_units
        n, nx = self.n, sm.nx
        col = np.tile(np.arange(nx), sm.nz)                          # every cell's column
        self.cell_unit = col // sm.nxu
        self.col_unit = np.arange(nx) // sm.nxu
        self.last_col = np.array([(k + 1) * sm.nxu - 1 for k in range(n)])
        ch = np.zeros(nx, bool)
        for k in range(n):
            ch[sm.fill_cols(k)] = True
        self.col_ch = ch
        fill = model.fill
        self.fill_unit = np.where(fill, self.cell_unit, -1)
        fx = model.fx_faces
        fcell = np.where(fill[model.fa[fx]], model.fa[fx], model.fb[fx])        # the fill-side cell of each fill face
        self.fx_unit = self.cell_unit[fcell]
        j0 = sm.fill_layers()[0]
        self.psi = [(sm.idx(sm.base_center_cols(k)[0], j0), sm.idx(sm.base_center_cols(k)[1], j0)) for k in range(n)]
        self.psi_half = 0.5 * sm.dz[j0]
        self.planes = [None] + [sm.plane_faces(model, k) for k in range(1, n)] + [None]
        keys = ("C", "I", "Xwall_out", "Xwall_in", "Xbase_out", "Xbase_in", "Xnet", "passed_on", "rain", "gross_in")
        self.cum = {k: np.zeros(n) for k in keys}
        self.pl = {k: np.zeros(n + 1) for k in ("surf", "sub_pos", "sub_neg")}
        self.outlet = 0.0
        self.rain_total = 0.0
        self.st0 = self._state(u0)
        self.worst = dict(domain=0.0, unit=np.zeros(n), fill=np.zeros(n))
        self.rows, self.readings, self.t = [], {}, 0.0
        self.sf0 = self.st0["fill_pore"].copy()

    def _state(self, u):
        mod, n = self.model, self.n
        pore, ss = mod.storage(u[:mod.nc])
        h = mod.pond_depth(u)
        stor = np.bincount(self.cell_unit, weights=pore + ss, minlength=n)
        pond = np.bincount(self.col_unit, weights=self.sm.dx * h, minlength=n)
        sel = self.fill_unit >= 0
        fp = np.bincount(self.fill_unit[sel], weights=pore[sel], minlength=n)
        fs = np.bincount(self.fill_unit[sel], weights=ss[sel], minlength=n)
        return dict(stor=stor, pond=pond, fill_pore=fp, fill_ss=fs)

    def accept(self, t0, dt, u_old, u, rain):
        mod, n, c = self.model, self.n, self.cum
        fl = mod.last_fluxes()
        e, q, F = fl["e"], fl["q"], fl["F"]
        ev = e * dt
        c["C"] += np.bincount(self.col_unit[self.col_ch], weights=ev[self.col_ch], minlength=n)
        c["I"] += np.bincount(self.col_unit[~self.col_ch], weights=ev[~self.col_ch], minlength=n)
        out = mod.fx_sign * F[mod.fx_faces] * dt
        w = mod.fx_wall
        for key, sel, sgn in (("Xwall_out", w, 1), ("Xwall_in", w, -1), ("Xbase_out", ~w, 1), ("Xbase_in", ~w, -1)):
            c[key] += np.bincount(self.fx_unit[sel], weights=np.maximum(sgn * out[sel], 0.0), minlength=n)
        c["Xnet"] += np.bincount(self.fx_unit, weights=out, minlength=n)
        surf = np.zeros(n + 1)
        surf[1:] = q[self.last_col] * dt
        pos, neg = np.zeros(n + 1), np.zeros(n + 1)
        for k in range(1, n):
            fk = F[self.planes[k]] * dt
            pos[k], neg[k] = np.maximum(fk, 0.0).sum(), np.maximum(-fk, 0.0).sum()
        self.pl["surf"] += surf
        self.pl["sub_pos"] += pos
        self.pl["sub_neg"] += neg
        c["passed_on"] += surf[1:]
        c["rain"] += rain * 1.0 * dt
        c["gross_in"] += surf[:-1] + pos[:-1] + neg[1:]
        self.outlet += surf[n]
        self.rain_total += rain * n * dt
        st = self._state(u)
        d_unit = (st["stor"] + st["pond"]) - (self.st0["stor"] + self.st0["pond"])
        net_in = c["rain"] + self.pl["surf"][:-1] - self.pl["surf"][1:] + (self.pl["sub_pos"][:-1] - self.pl["sub_neg"][:-1]) \
            - (self.pl["sub_pos"][1:] - self.pl["sub_neg"][1:])
        unit_imb = net_in - d_unit
        d_fill = (st["fill_pore"] + st["fill_ss"]) - (self.st0["fill_pore"] + self.st0["fill_ss"])
        fill_imb = c["C"] - c["Xnet"] - d_fill
        dom_imb = self.rain_total - self.outlet - d_unit.sum()
        self.worst["unit"] = np.maximum(self.worst["unit"], np.abs(unit_imb))
        self.worst["fill"] = np.maximum(self.worst["fill"], np.abs(fill_imb))
        self.worst["domain"] = max(self.worst["domain"], abs(dom_imb))
        p = u[:mod.nc]
        psi = np.array([0.5 * (p[a] + p[b]) + self.psi_half for a, b in self.psi])
        row = dict(t=t0 + dt, dt=dt, outlet_step=float(surf[n]), outlet=self.outlet, q_out=float(q[-1]),
                   S_f=st["fill_pore"].tolist(), ss_f=st["fill_ss"].tolist(), psi_b=psi.tolist(),
                   stor=st["stor"].tolist(), pond=st["pond"].tolist(), unit_imb=unit_imb.tolist(), fill_imb=fill_imb.tolist(),
                   domain_imb=dom_imb, **{k: v.tolist() for k, v in c.items()},
                   **{f"plane_{k}": v.tolist() for k, v in self.pl.items()})
        self.rows.append(row)
        self.t = t0 + dt

    def reading(self, name):
        c = self.cum
        r = {k: (L * v).tolist() for k, v in c.items()}
        r.update(Xout=(L * (c["Xwall_out"] + c["Xbase_out"])).tolist(), Xin=(L * (c["Xwall_in"] + c["Xbase_in"])).tolist())
        r["F"] = [a + b for a, b in zip(r["C"], r["Xin"])]
        r["CI"] = [a + b for a, b in zip(r["C"], r["I"])]
        r.update({f"plane_{k}": (L * v).tolist() for k, v in self.pl.items()})
        r["outlet"] = L * self.outlet
        r["t"] = self.t
        self.readings[name] = r
        return r

    def summary(self):
        rows = self.rows
        t = np.array([0.0] + [r["t"] for r in rows])
        units = []
        for k in range(self.n):
            sf = L * np.array([self.sf0[k]] + [r["S_f"][k] for r in rows])
            psi = np.array([r["psi_b"][k] for r in rows])
            units.append(dict(Sf_max=float(sf.max()), psi_b_max=float(psi.max()), t95=mm.first_time(t, sf, S_TARGET)))
        qs = np.array([r["q_out"] for r in rows])
        return dict(readings=self.readings, units=units, rain_L=L * self.rain_total,
                    worst_imbalance_L=dict(domain=L * self.worst["domain"], unit=(L * self.worst["unit"]).tolist(),
                                           fill=(L * self.worst["fill"]).tolist()),
                    unit_rain_L=(L * self.cum["rain"]).tolist(), unit_gross_in_L=(L * self.cum["gross_in"]).tolist(),
                    outlet_L=L * self.outlet, outlet_peak_rate=float(qs.max()) if len(qs) else None, steps=len(rows))


def run(out, soil, phases, unit_spec, mode, eps, st, n_units=9, kind="smoke", checkpoint_s=60.0, deadline=None, slope=0.0,
        sheet_slope=cv.SLOPE):
    """One STRIP-n run, with case.run's files; series.npz holds the per-unit and per-plane series ((steps, n), (steps, n+1))."""
    man = case.manifest()
    if kind == "read":
        case.check_read(man)
    os.makedirs(out, exist_ok=False)
    t_wall0 = time.time()
    sm = StripMesh(case.make_mesh(unit_spec), n_units)
    model = Model(sm, soil, True, mode, eps, slope=slope, sheet_slope=sheet_slope)
    u0 = case.initial_state(model)
    settings = dict(soil=soil, unit_mesh=sm.unit.name, n_units=n_units, mesh=sm.name, nx=sm.nx, nz=sm.nz, cells=sm.ncell,
                    unknowns=model.n, mode=mode, eps=eps, krmean=model.krmean, delta=model.delta, solver=st.asdict(),
                    phases=phases, slope=model.slope, sheet_slope=model.sheet_slope, kind=kind, checkpoint_s=checkpoint_s,
                    git=man,
                    started=time.strftime("%Y-%m-%d %H:%M:%S"), pid=os.getpid())
    with open(os.path.join(out, "settings.json"), "w") as f:
        json.dump(settings, f, indent=1)
    model.residual(u0, u0, 1e-6, 0.0, 0.0, jac=False)
    met = StripMeters(model, sm, u0)
    ends = np.cumsum([d for _n, _r, d in phases])
    steps_f = open(os.path.join(out, "steps.csv"), "w", newline="")
    steps = csv.DictWriter(steps_f, fieldnames=case.STEP_FIELDS)
    steps.writeheader()
    steps_f.flush()
    series_f = open(os.path.join(out, "series.jsonl"), "w")
    log = []
    timer = dict(assembly=0.0, projection=0.0, linear=0.0, meters=0.0, n_assembly=0, n_projection=0, n_linear=0)
    ck = dict(t=-np.inf, n=0)

    def step_row(row):
        log.append(row)
        steps.writerow(row)
        steps_f.flush()

    def row_of(t0, dt, ok, iters, reason, block, landing, norm, info):
        info = info or {}
        return dict(t=t0 + dt if ok else t0, dt=dt, ok=ok, iters=iters, reason=reason, block=block, landing=landing,
                    norm=norm, ptc_iters=info.get("ptc_iters", ""), ptc_norm=info.get("ptc_norm", ""),
                    ls_nonfinite=info.get("ls_nonfinite", ""), ls_nonfinite_first=info.get("ls_nonfinite_first", ""))

    def on_accept(t0, dt, u_old, u, k, iters, landing, block, norm, info, Qin):
        name, rain, _d = phases[k]
        tm = time.perf_counter()
        model.residual(u, u_old, dt, rain, Qin, jac=False)
        met.accept(t0, dt, u_old, u, rain)
        timer["meters"] += time.perf_counter() - tm
        step_row(row_of(t0, dt, 1, iters, "", block, int(landing), norm, info))
        series_f.write(json.dumps(met.rows[-1]) + "\n")
        series_f.flush()
        if abs(t0 + dt - ends[k]) < 1e-12:
            met.reading(name)
            case.save_atomic(os.path.join(out, f"state_{name}.npz"), u=u, t=t0 + dt)

    def on_fail(t0, dt, u_try, reason, iters, block, norm=None, info=None):
        step_row(row_of(t0, dt, 0, iters, reason, block, 0, norm, info))
        case.save_atomic(os.path.join(out, "failed_iterate.npz"), u=np.asarray(u_try), t=t0, dt=dt, reason=reason)

    def on_tick(t, u, info=None, dt=None):
        if time.time() - ck["t"] >= checkpoint_s:
            ck["n"] += 1
            case.save_atomic(os.path.join(out, "checkpoint.npz"), u=u, t=t, n=ck["n"], wall=time.time() - t_wall0)
            ck["t"] = time.time()

    on_tick(0.0, u0)
    outcome, t_end, u_end = sr.integrate_series(model, u0, phases, None, st, on_accept, on_fail, deadline=deadline,
                                                timer=timer, on_tick=on_tick)
    steps_f.close()
    series_f.close()
    case.save_atomic(os.path.join(out, "last_accepted.npz"), u=u_end, t=t_end)
    rows = met.rows
    if rows:
        np.savez_compressed(os.path.join(out, "series.npz"), **{k: np.array([r[k] for r in rows]) for k in rows[0]},
                            S_f0=met.sf0)
    summ = met.summary()
    fails = [r for r in log if not r["ok"]]
    after_fail = [log[i + 1]["dt"] for i in range(len(log) - 1) if not log[i]["ok"]]
    wall = time.time() - t_wall0
    cost = {f"{k}_s": timer[k] for k in ("assembly", "projection", "linear", "meters")}
    cost.update({k: timer[k] for k in ("n_assembly", "n_projection", "n_linear")})
    cost["other_s"] = wall - sum(cost[f"{k}_s"] for k in ("assembly", "projection", "linear", "meters"))
    summ.update(outcome=outcome, t_end=t_end, accepted=sum(r["ok"] for r in log), failed=len(fails),
                failed_by_reason={k: sum(1 for r in fails if case._category(r["reason"]) == k)
                                  for k in sorted({case._category(r["reason"]) for r in fails})},
                smallest_step_after_failure=(min(after_fail) if after_fail else None),
                fallback_uses=sum(1 for r in log if r["ptc_iters"] != ""),
                nonfinite_trial_points=sum(int(r["ls_nonfinite"] or 0) for r in log),
                kind=kind, wall_s=wall, cost=cost, ended=time.strftime("%Y-%m-%d %H:%M:%S"))
    with open(os.path.join(out, "summary.json"), "w") as f:
        json.dump(summ, f, indent=1)
    print(f"{os.path.basename(out)}: {outcome} at t = {t_end:.6f} d; {summ['accepted']} steps, {summ['failed']} failed; "
          f"wall {wall:.1f} s", flush=True)
    return summ


def load_summary(d):
    return json.load(open(os.path.join(d, "summary.json")))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--soil", choices=["loam", "clay"], required=True)
    ap.add_argument("--storm", choices=list(case.STORMS), default="long")
    ap.add_argument("--unit-mesh", required=True)
    ap.add_argument("--mode", choices=["inhouse", "parflow"], default="inhouse")
    ap.add_argument("--n-units", type=int, default=9)
    ap.add_argument("--kind", choices=["read", "smoke", "verify", "test"], default="smoke")
    ap.add_argument("--slope", type=float, default=0.0, help="the soil slope S = sin theta (registration 68de303)")
    ap.add_argument("--sheet-slope", type=float, default=cv.SLOPE, help="the slope in the sheet's coefficient")
    a = ap.parse_args()
    run(a.out, a.soil, case.STORMS[a.storm], a.unit_mesh, a.mode, 5e-4, Settings(), n_units=a.n_units, kind=a.kind,
        slope=a.slope, sheet_slope=a.sheet_slope)
