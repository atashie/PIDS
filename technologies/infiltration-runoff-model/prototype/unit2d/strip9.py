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

The strip tool (registration d4df945 §2.2-§2.5, §4): the anchor ("today": x0 = 0; "last_nine": x0 = 9 - N, so that the
last nine units start as the nine-unit strip) and the table height z_table (default Z_WT) set the start; open_end closes
or opens the downslope end, its outside potential the start's own (or open_end_H); features=False is the control
without fills (Model(channels=False)); the largest step is the Settings' dt_max, saved with the settings. The meters keep
the open end's outward and inward volumes apart per face and step (B_out, B_in), take B out of the domain and the last
region, add B_in to the last region's gross inflow, and record per step the largest change of the unknowns over the step
and since the start.

The head-driven surface law (package 1 step A; surface="head"): the flow across a plane is signed (positive down slope), a
unit's gross inflow takes what enters it through either plane, and each step's largest flow up slope at any face is kept
(summary q_up_max, m^2/d per metre). The kinematic law never flows up slope; its keys and numbers are unchanged.

Package 1 step B: fill_sand gives the fill's material, and then settings records it and the fill's cell numbers, each step
the largest Reynolds number in the fill (re) and the largest surface depth (h_surf), and each state file the summed signed
balance error of each cell over its volume (bal). steps_from (the H1 runs) takes a parent run's folder and cuts each of
its accepted steps in two halves, each its own phase; readings and states stay at the storm's own phase ends. surface_end
is the head law's downslope end, and the anchor "middle" puts x = 4.5 m of the nine-unit frame in the strip's middle.

A control has no fill readings (S_f, psi_b, t95). start.npz holds the start. The summary's site
totals (§4): rain, the outflow Q, the change of subsurface water (stor) in all and per unit, the change of surface water,
B_out, B_in and B; with features the sums over units of F and C + I at the last reading.
"""
import argparse
import csv
import hashlib
import io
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
RE_PER_FLUX = 1.1e-3 / (86400.0 * 1e-6)         # Reynolds number per m/d of Darcy flux: grain 1.1 mm, water 1e-6 m^2/s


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
        self.B_out = self.B_in = 0.0                                   # the open end's gross volumes [m^2]
        self.u0 = np.asarray(u0, float).copy()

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
        head = mod.surface == "head"                                   # its flow across a plane has either sign
        if head:
            c["gross_in"] += np.maximum(surf, 0.0)[:-1] + np.maximum(-surf, 0.0)[1:] + pos[:-1] + neg[1:]
        else:
            c["gross_in"] += surf[:-1] + pos[:-1] + neg[1:]
        Qb = fl.get("B")                                               # the open end: per face, outward and inward apart
        bo = float(np.maximum(Qb, 0.0).sum() * dt) if Qb is not None else 0.0
        bi = float(np.maximum(-Qb, 0.0).sum() * dt) if Qb is not None else 0.0
        self.B_out += bo
        self.B_in += bi
        c["gross_in"][n - 1] += bi
        self.outlet += surf[n]
        self.rain_total += rain * n * dt
        st = self._state(u)
        d_unit = (st["stor"] + st["pond"]) - (self.st0["stor"] + self.st0["pond"])
        net_in = c["rain"] + self.pl["surf"][:-1] - self.pl["surf"][1:] + (self.pl["sub_pos"][:-1] - self.pl["sub_neg"][:-1]) \
            - (self.pl["sub_pos"][1:] - self.pl["sub_neg"][1:])
        net_in[n - 1] -= self.B_out - self.B_in
        unit_imb = net_in - d_unit
        d_fill = (st["fill_pore"] + st["fill_ss"]) - (self.st0["fill_pore"] + self.st0["fill_ss"])
        fill_imb = c["C"] - c["Xnet"] - d_fill
        dom_imb = self.rain_total - self.outlet - (self.B_out - self.B_in) - d_unit.sum()
        self.worst["unit"] = np.maximum(self.worst["unit"], np.abs(unit_imb))
        self.worst["fill"] = np.maximum(self.worst["fill"], np.abs(fill_imb))
        self.worst["domain"] = max(self.worst["domain"], abs(dom_imb))
        p = u[:mod.nc]
        psi = np.array([0.5 * (p[a] + p[b]) + self.psi_half for a, b in self.psi])
        row = dict(t=t0 + dt, dt=dt, outlet_step=float(surf[n]), outlet=self.outlet, q_out=float(q[-1]),
                   S_f=st["fill_pore"].tolist(), ss_f=st["fill_ss"].tolist(), psi_b=psi.tolist(),
                   stor=st["stor"].tolist(), pond=st["pond"].tolist(), unit_imb=unit_imb.tolist(), fill_imb=fill_imb.tolist(),
                   domain_imb=dom_imb, B_out=self.B_out, B_in=self.B_in, B_out_step=bo, B_in_step=bi,
                   dp_step_max=float(np.abs(np.asarray(u) - np.asarray(u_old)).max()),
                   dp_start_max=float(np.abs(np.asarray(u) - self.u0).max()), **{k: v.tolist() for k, v in c.items()},
                   **{f"plane_{k}": v.tolist() for k, v in self.pl.items()})
        if head:
            row["q_up"] = float(max(-q.min(), 0.0))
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
        if self.model.open_H is not None:                              # a closed end's readings stay as fa1e52a's
            r["B_out"], r["B_in"] = L * self.B_out, L * self.B_in
        r["t"] = self.t
        self.readings[name] = r
        return r

    def summary(self):
        rows = self.rows
        t = np.array([0.0] + [r["t"] for r in rows])
        units = []
        for k in range(self.n):
            if not self.model.channels:                                # a control: no fill, no fill readings
                units.append({})
                continue
            sf = L * np.array([self.sf0[k]] + [r["S_f"][k] for r in rows])
            psi = np.array([r["psi_b"][k] for r in rows])
            units.append(dict(Sf_max=float(sf.max()), psi_b_max=float(psi.max()), t95=mm.first_time(t, sf, S_TARGET)))
        qs = np.array([r["q_out"] for r in rows])
        stor = np.array(rows[-1]["stor"]) if rows else self.st0["stor"]
        pond = np.array(rows[-1]["pond"]) if rows else self.st0["pond"]
        dw = L * (stor - self.st0["stor"])
        site = dict(rain_L=L * self.rain_total, Q_L=L * self.outlet, dW_L=float(dw.sum()),
                    dSurf_L=float(L * (pond - self.st0["pond"]).sum()), B_out_L=L * self.B_out, B_in_L=L * self.B_in,
                    B_L=L * (self.B_out - self.B_in), dW_unit_L=dw.tolist())
        if self.model.channels and self.readings:                     # exchange totals at the last reading, not a partition
            last = list(self.readings.values())[-1]
            site.update(F_sum_L=float(sum(last["F"])), CI_sum_L=float(sum(last["CI"])))
        return dict(readings=self.readings, units=units, rain_L=L * self.rain_total, site=site,
                    worst_imbalance_L=dict(domain=L * self.worst["domain"], unit=(L * self.worst["unit"]).tolist(),
                                           fill=(L * self.worst["fill"]).tolist()),
                    unit_rain_L=(L * self.cum["rain"]).tolist(), unit_gross_in_L=(L * self.cum["gross_in"]).tolist(),
                    outlet_L=L * self.outlet, outlet_peak_rate=float(qs.max()) if len(qs) else None, steps=len(rows),
                    B_out_L=L * self.B_out, B_in_L=L * self.B_in,
                    **({"q_up_max": max((r["q_up"] for r in rows), default=0.0)} if self.model.surface == "head" else {}))


def anchor_x0(anchor, n_units):
    """The start's offset in x (registration d4df945 §2.2): "today" 0; "last_nine" 9 - N (the last nine units as STRIP-9)."""
    if anchor == "today":
        return 0.0
    if anchor == "last_nine":
        return 9.0 - n_units
    if anchor == "middle":                                           # x = 4.5 m of that frame in the strip's middle
        return case.X_TABLE - 0.5 * n_units
    raise ValueError(anchor)


def half_schedule(parent, phases, tol=1e-9):
    """The H1 phases (package 1 step B registration §3) and the sha256 of the parent's step file. The targets are the end
    times of the parent's accepted steps, those closer than tol one target, the storm's phase ends kept exact. Each interval
    between targets is cut at its middle, each half its own phase with the parent's rain. A half that ends a storm phase
    takes its name; the others are h0, h1, ..."""
    with open(os.path.join(parent, "settings.json")) as f:
        same = json.load(f)["phases"] == [list(p) for p in phases]
    if not same or load_summary(parent)["outcome"] != "completed":
        raise SystemExit(f"{parent}: not a completed run of the same storm")
    with open(os.path.join(parent, "steps.csv"), "rb") as f:
        raw = f.read()
    ends = np.cumsum([d for _n, _r, d in phases])
    targets = []
    for t in sorted(float(r["t"]) for r in csv.DictReader(io.StringIO(raw.decode())) if r["ok"] == "1"):
        near = ends[np.abs(ends - t) < tol]
        t = float(near[0]) if len(near) else t
        if not targets or t - targets[-1] >= tol:
            targets.append(t)
    if not set(ends.tolist()) <= set(targets):
        raise SystemExit(f"{parent}: its steps miss a phase end")
    out, acc = [], 0.0
    for target in targets:
        k = int(np.searchsorted(ends, target))                       # the storm phase that holds the target
        name, rain, _d = phases[k]
        for end in (0.5 * (acc + target), target):
            d = end - acc
            out.append((name if end == ends[k] else f"h{len(out)}", rain, d))
            acc = acc + d                                            # the integrator's and cumsum's own additions
    return out, hashlib.sha256(raw).hexdigest()


def fill_reynolds(model):
    """The largest Reynolds number in the fill at the last residual: the Darcy flux through every face of a fill cell, the
    top faces included (0 without fills)."""
    fl, fill = model.last_fluxes(), model.fill
    if not fill.any():
        return 0.0
    sel = fill[model.fa] | fill[model.fb]
    q = np.abs(fl["F"][sel] / model.fA[sel]).max()
    top = fill[model.top]
    if top.any():
        q = max(q, np.abs(fl["e"][top] / model.dxc[top]).max())
    return float(RE_PER_FLUX * q)


def start_potential(slope, x0, z_table):
    """The start's constant potential: Phi = z_table sqrt(1 - S^2) - 4.5 S + x0 S (H_N for the anchor last_nine)."""
    S = float(slope)
    return z_table * np.sqrt(1.0 - S * S) - case.X_TABLE * S + x0 * S


def run(out, soil, phases, unit_spec, mode, eps, st, n_units=9, kind="smoke", checkpoint_s=60.0, deadline=None, slope=0.0,
        sheet_slope=cv.SLOPE, anchor="today", z_table=case.Z_WT, open_end=False, open_end_H=None, features=True,
        surface="kinematic", g0=1e-4, surface_end="normal", fill_sand=None, steps_from=None):
    """One STRIP-n run, with case.run's files; series.npz holds the per-unit and per-plane series ((steps, n), (steps, n+1))."""
    man = case.manifest()
    if kind == "read":
        case.check_read(man)
    legs, parent_sha = (phases, None) if steps_from is None else half_schedule(steps_from, phases)
    os.makedirs(out, exist_ok=False)
    t_wall0 = time.time()
    sm = StripMesh(case.make_mesh(unit_spec), n_units)
    x0 = anchor_x0(anchor, n_units)
    H = float(open_end_H) if open_end_H is not None else (start_potential(slope, x0, z_table) if open_end else None)
    model = Model(sm, soil, features, mode, eps, slope=slope, sheet_slope=sheet_slope, open_end_H=H, surface=surface,
                  surface_end=surface_end, g0=g0, fill=fill_sand)
    u0 = case.initial_state(model, x0, z_table)
    settings = dict(soil=soil, unit_mesh=sm.unit.name, n_units=n_units, mesh=sm.name, nx=sm.nx, nz=sm.nz, cells=sm.ncell,
                    unknowns=model.n, mode=mode, eps=eps, krmean=model.krmean, delta=model.delta, solver=st.asdict(),
                    phases=phases, slope=model.slope, sheet_slope=model.sheet_slope, anchor=anchor, x0=x0,
                    z_table=float(z_table), open_end_H=H, features=bool(features), kind=kind, checkpoint_s=checkpoint_s,
                    git=man,
                    started=time.strftime("%Y-%m-%d %H:%M:%S"), pid=os.getpid())
    if surface == "head":                                            # the downslope end of the surface: normal depth
        settings.update(surface=surface, g0=model.g0, surface_end=model.end)
    if fill_sand is not None:                                        # package 1 step B
        settings.update(fill_sand=dict(fill_sand), fill_cells=np.where(model.mat == 1)[0].tolist())
    if steps_from is not None:
        settings["steps_from"] = dict(folder=os.path.realpath(steps_from), sha256=parent_sha, n_phases=len(legs))
    with open(os.path.join(out, "settings.json"), "w") as f:
        json.dump(settings, f, indent=1)
    case.save_atomic(os.path.join(out, "start.npz"), u=u0)
    model.residual(u0, u0, 1e-6, 0.0, 0.0, jac=False)
    met = StripMeters(model, sm, u0)
    ends = np.cumsum([d for _n, _r, d in legs])
    read_names = {n for n, _r, _d in phases}                         # readings and states at the storm's own phase ends
    bal = np.zeros(model.nc)                                         # summed signed balance error over volume, per cell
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
        name, rain, _d = legs[k]
        tm = time.perf_counter()
        R, _none = model.residual(u, u_old, dt, rain, Qin, jac=False)
        met.accept(t0, dt, u_old, u, rain)
        if fill_sand is not None:
            bal[:] += R[:model.nc] / model.V
            met.rows[-1].update(re=fill_reynolds(model), h_surf=float(model.pond_depth(u).max()))
        timer["meters"] += time.perf_counter() - tm
        step_row(row_of(t0, dt, 1, iters, "", block, int(landing), norm, info))
        series_f.write(json.dumps(met.rows[-1]) + "\n")
        series_f.flush()
        if name in read_names and abs(t0 + dt - ends[k]) < 1e-12:
            met.reading(name)
            extra = {} if fill_sand is None else dict(bal=bal)
            case.save_atomic(os.path.join(out, f"state_{name}.npz"), u=u, t=t0 + dt, **extra)

    def on_fail(t0, dt, u_try, reason, iters, block, norm=None, info=None):
        step_row(row_of(t0, dt, 0, iters, reason, block, 0, norm, info))
        case.save_atomic(os.path.join(out, "failed_iterate.npz"), u=np.asarray(u_try), t=t0, dt=dt, reason=reason)

    def on_tick(t, u, info=None, dt=None):
        if time.time() - ck["t"] >= checkpoint_s:
            ck["n"] += 1
            case.save_atomic(os.path.join(out, "checkpoint.npz"), u=u, t=t, n=ck["n"], wall=time.time() - t_wall0)
            ck["t"] = time.time()

    on_tick(0.0, u0)
    outcome, t_end, u_end = sr.integrate_series(model, u0, legs, None, st, on_accept, on_fail, deadline=deadline,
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
    if model.surface == "head":
        summ["surface_solve"] = model.head_stats
    if fill_sand is not None:
        summ.update(re_max=max((r["re"] for r in rows), default=0.0),
                    h_surf_max=max((r["h_surf"] for r in rows), default=0.0))
    with open(os.path.join(out, "summary.json"), "w") as f:
        json.dump(summ, f, indent=1)
    print(f"{os.path.basename(out)}: {outcome} at t = {t_end:.6f} d; {summ['accepted']} steps, {summ['failed']} failed; "
          f"wall {wall:.1f} s", flush=True)
    return summ


def load_summary(d):
    return json.load(open(os.path.join(d, "summary.json")))


def main(argv=None):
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
    ap.add_argument("--anchor", choices=["today", "last_nine", "middle"], default="today",
                    help="the start's anchor (d4df945 §2.2; middle: package 1 step B)")
    ap.add_argument("--z-table", type=float, default=case.Z_WT, help="the start table's height above the base at x = 4.5 m of the nine-unit frame (x = N - 4.5 m with last_nine)")
    ap.add_argument("--open-end", action="store_true", help="open the downslope end at the start's potential (§2.3)")
    ap.add_argument("--open-end-H", type=float, default=None, help="open the downslope end at this outside potential")
    ap.add_argument("--no-features", action="store_true", help="the control without fills (§2.4)")
    ap.add_argument("--dt-max", type=float, default=None, help="the largest step [d], saved with the settings")
    ap.add_argument("--surface", choices=["kinematic", "head"], default="kinematic", help="the surface law (package 1 step A)")
    ap.add_argument("--g0", type=float, default=1e-4, help="the head law's smoothing of the square root")
    ap.add_argument("--surface-end", choices=["normal", "closed"], default="normal", help="the head law's downslope end")
    ap.add_argument("--fill-sand", type=float, nargs=5, default=None, metavar=("THETA_R", "THETA_S", "ALPHA", "N", "KS"),
                    help="the fill's material (package 1 step B)")
    ap.add_argument("--steps-from", default=None, help="the parent run whose accepted steps are cut in two (step B, H1)")
    a = ap.parse_args(argv)
    if a.steps_from is not None and a.dt_max is not None:
        ap.error("--steps-from sets the step: give no --dt-max")
    st = Settings(dt_max=Settings.dt_max if a.dt_max is None else a.dt_max)
    if a.steps_from is not None:                                     # package 1 step B registration §3
        st = Settings(dt_max=0.00125, dt_start=0.00125)
    sand = None if a.fill_sand is None else dict(zip(("theta_r", "theta_s", "alpha", "n", "Ks"), a.fill_sand))
    run(a.out, a.soil, case.STORMS[a.storm], a.unit_mesh, a.mode, 5e-4, st, n_units=a.n_units,
        kind=a.kind, slope=a.slope, sheet_slope=a.sheet_slope, anchor=a.anchor, z_table=a.z_table, open_end=a.open_end,
        open_end_H=a.open_end_H, features=not a.no_features, surface=a.surface, g0=a.g0, surface_end=a.surface_end,
        fill_sand=sand, steps_from=a.steps_from)


if __name__ == "__main__":
    main()
