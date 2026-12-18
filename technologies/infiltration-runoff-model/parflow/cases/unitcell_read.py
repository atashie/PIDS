#!/usr/bin/env python3
"""The repeat-unit test's reader: every meter of registration §3 from ParFlow's own dumps, one per accepted step.

Time summation: the deck dumps after every accepted step (TimingInfo.DumpInterval = -1). ParFlow's Richards step is
backward Euler, so every flux in a step's residual is evaluated at the step's END state; the volume through a face over
step n is therefore exactly (flux at dump n) x dt_n, and the sums below reproduce the solver's own balance to its
tolerance. Subsurface face fluxes are ParFlow's printed velocities (velx, velz: the residual's u / face area, nl_function_eval.c
lines 844-848). Overland face fluxes are rebuilt from the dumped top pressure with ParFlow's kinematic formula and upwinding
(overlandflow_eval.c lines 138-154). The exchange through the soil surface of each top cell is read from the surface
balance (rain + overland in - out - change of pond) and checked against the subsurface balance of the same cell.
Units: m^3 per metre along the channel (DY = 1 m); the record reports L/m.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from unitcell import (CH_D, CH_W, DY, FILL, H, N_PF, N_UNITS, SLOPE, SOIL_A, SOILS, SS, STORMS, UNIT_L,  # noqa: E402
                      DX0, DZ0, Z_WT)
import pf_logs  # noqa: E402

N_D = 0.385                                     # the registration's drainable porosity (Q2b's linear law; W5-i 0.384999)
FULL_STORE = N_D * CH_W * CH_D * DY            # 30.08 L/m


class Layout:
    """Cell indices of the strip at mesh refinement `refine` (1 = 144 x 48, 2 = 288 x 96). x index 0 is the upslope edge."""

    def __init__(self, refine=1, n_units=N_UNITS):
        self.f = refine
        self.n_units = n_units                                     # 9 for the strip, 1 for a unit of the cascade
        self.dx, self.dz, self.dy = DX0 / refine, DZ0 / refine, DY
        self.nx, self.nz = int(round(n_units * UNIT_L / self.dx)), int(round(H / self.dz))
        self.cpu = int(round(UNIT_L / self.dx))                    # cells per unit
        self.n_soil_a, self.n_ch = int(round(SOIL_A / self.dx)), int(round(CH_W / self.dx))
        self.n_fill_z = int(round(CH_D / self.dz))

    def unit_cols(self, k):
        return list(range(k * self.cpu, (k + 1) * self.cpu))

    def fill_cols(self, k):
        a = k * self.cpu + self.n_soil_a
        return list(range(a, a + self.n_ch))

    def soil_top_cols(self, k):
        fc = set(self.fill_cols(k))
        return [c for c in self.unit_cols(k) if c not in fc]

    def fill_layers(self):
        return list(range(self.nz - self.n_fill_z, self.nz))

    def plane_face(self, m):
        """x-face index of the plane x = m (m = 0 ... 9)."""
        return m * self.cpu

    def base_center_cols(self, k):
        fc = self.fill_cols(k)
        return [fc[len(fc) // 2 - 1], fc[len(fc) // 2]]

    def zc(self):
        return (np.arange(self.nz) + 0.5) * self.dz


# ---- arithmetic (tested) --------------------------------------------------------------------------------------------
def theta_vg(psi, p):
    psi = np.asarray(psi, float)
    m = 1.0 - 1.0 / p["n"]
    se = np.where(psi >= 0.0, 1.0, (1.0 + (p["alpha"] * np.abs(psi)) ** p["n"]) ** (-m))
    return p["theta_r"] + (p["theta_s"] - p["theta_r"]) * se


def eq_store(psi_b, n=4001):
    """Equilibrium-profile law: water in the fill's pores [m^3/m] when the pressure head is psi_b at the fill's base and
    hydrostatic above it: w DY integral_0^D theta_fill(psi_b - z) dz (Simpson on n points)."""
    z = np.linspace(0.0, CH_D, n)
    th = theta_vg(psi_b - z, FILL)
    h = z[1] - z[0]
    s = th[0] + th[-1] + 4.0 * th[1:-1:2].sum() + 2.0 * th[2:-1:2].sum()
    return float(s * h / 3.0 * CH_W * DY)


def lin_store(psi_b, s0):
    """Arm A's linear law: the initial water plus drainable porosity 0.385 times the water depth (psi_b clipped to [0, D])."""
    return float(s0 + N_D * CH_W * DY * min(max(psi_b, 0.0), CH_D))


def overland_faces(p_top, lay, inflow=0.0):
    """Overland flux [m^3/d] through the nx + 1 surface faces, + toward +x: ParFlow's kinematic q = sqrt|S|/n max(p, 0)^(5/3)
    per unit width with east-face upwinding ke_i = max(q_i, 0) - max(-q_{i+1}, 0); the outlet carries the last cell's q. The
    slope is uniform and negative (flow toward +x), so every q >= 0. The upslope edge carries `inflow` [m^3/d]: 0 for the
    strip; the run-on of a cascade unit (unit-cascade registration §3, §9), which enters the first cell's surface."""
    q = np.sqrt(SLOPE) / N_PF * np.maximum(np.asarray(p_top, float), 0.0) ** (5.0 / 3.0) * lay.dy
    F = np.zeros(lay.nx + 1)
    F[0] = inflow
    F[1:] = q
    return F


def top_exchange(rain, dt, F, pond0, pond1, lay):
    """Volume through the soil surface of each top cell over one step [m^3], + into the soil: the surface balance."""
    return rain * lay.dx * lay.dy * dt + (F[:-1] - F[1:]) * dt - (np.asarray(pond1) - np.asarray(pond0))


def applied_run_on(soil_side0, rain, dt, F, pond0, pond1, lay):
    """The run-on ParFlow actually took in over one step [m^3]: cell 0's soil-side intake (its storage change plus its outflow
    through its subsurface faces, i.e. ParFlow's own cell equation) minus what the cell's surface balance supplies without
    run-on (rain on the cell - surface flow out to cell 1 - change of its pond). The transfer gate uses it."""
    return float(soil_side0 - (rain * lay.dx * lay.dy * dt - F[1] * dt - (pond1 - pond0)))


def fill_exchange(vx, vz, k, lay, dt):
    """Gross and net flow between unit k's fill and the soil over one step [m^3], outward = fill -> soil."""
    fc, fl = lay.fill_cols(k), lay.fill_layers()
    A_x, A_z = lay.dy * lay.dz, lay.dx * lay.dy
    left = -vx[fl, fc[0]] * A_x                                       # outward = toward -x
    right = vx[fl, fc[-1] + 1] * A_x                                  # outward = toward +x
    base = -vz[fl[0], fc] * A_z                                       # face below the fill's lowest layer; outward = down
    walls = np.concatenate([left, right])
    out = dict(wall_out=float(np.maximum(walls, 0.0).sum() * dt), wall_in=float(np.maximum(-walls, 0.0).sum() * dt),
               base_out=float(np.maximum(base, 0.0).sum() * dt), base_in=float(np.maximum(-base, 0.0).sum() * dt))
    out["net"] = out["wall_out"] + out["base_out"] - out["wall_in"] - out["base_in"]
    return out


def plane_flows(vx, F, lay, dt):
    """Flow through the planes x = 0 ... 9 over one step [m^3], + toward +x: subsurface (all layers) and surface apart."""
    faces = [lay.plane_face(m) for m in range(lay.n_units + 1)]
    sub = np.array([vx[:, j].sum() * lay.dy * lay.dz for j in faces]) * dt
    surf = np.array([F[j] for j in faces]) * dt
    sub[0] = sub[-1] = 0.0                                             # closed subsurface sides (ParFlow prints 0 there too)
    return dict(sub=sub, surf=surf)


def cumulate(per_step):
    """Cumulative sums with a leading zero row: (n_steps, ...) -> (n_steps + 1, ...)."""
    v = np.asarray(per_step, float)
    return np.concatenate([np.zeros((1,) + v.shape[1:]), np.cumsum(v, axis=0)], axis=0)


# ---- reading a run ---------------------------------------------------------------------------------------------------
def _dump_times(log):
    """{dump index: simulated time} from the step table (the last logged row per dump number)."""
    out, in_table = {}, False
    for line in open(log):
        if line.startswith("Sequence #"):
            in_table = True
            continue
        if in_table:
            parts = line.split()
            if len(parts) >= 5 and parts[0].isdigit() and parts[4].isdigit():
                out[int(parts[4])] = float(parts[1])
            elif parts and not parts[0].isdigit() and not line.startswith("-"):
                break
    return out


def read_run(root):
    """All meters of one run directory written by unitcell.run_case (its completed or last rung)."""
    from parflow.tools.io import read_pfb
    man = json.load(open(os.path.join(root, "manifest.json")))
    rung = man["rungs"][-1]
    wd = os.path.join(root, f"rung{rung['rung']}")
    lay = Layout(man["refine"], man.get("n_units", N_UNITS))
    channels = man.get("construction", "strip") == "strip"
    tag = man["tag"]
    por = None
    t_all, dt_all, E_all, Xs, Mr, Q, stor_u, S_f, ss_f, psi_b, pond_u, sub_chk, phase_end, F_all, dpond, H_plane = ([] for _ in range(16))
    rain_steps, applied = [], []
    # the ParFlow runs of the rung in order: the strip's phases, or a cascade unit's segments (one per phase without run-on,
    # one per source step with run-on; Q = the run-on rate over the segment, m^3/d per m)
    if "segments" in rung:
        segs = [dict(run=g["name"], phase=g["phase"], rain=g["rain"], dur=g["dur"], Q=g["Q"]) for g in rung["segments"]]
    else:
        segs = [dict(run=f"{tag}_{ph['name']}", phase=ph["name"], rain=ph["rain"], dur=ph["dur"], Q=0.0)
                for ph in rung["phases"] if "dur" in ph]
    t_off, first = 0.0, True
    for si, sg in enumerate(segs):
        name, rain, dur, run = sg["phase"], sg["rain"], sg["dur"], sg["run"]
        if not os.path.exists(os.path.join(wd, f"{run}.out.log")):
            break
        if por is None:
            por = np.asarray(read_pfb(os.path.join(wd, f"{run}.out.porosity.pfb")))[:, 0, :]
        vol = lay.dx * lay.dy * lay.dz
        times = _dump_times(os.path.join(wd, f"{run}.out.log"))
        idx = sorted(times)
        prev = None
        for i in idx:
            P = np.asarray(read_pfb(os.path.join(wd, f"{run}.out.press.{i:05d}.pfb")))[:, 0, :]
            S = np.asarray(read_pfb(os.path.join(wd, f"{run}.out.satur.{i:05d}.pfb")))[:, 0, :]
            cell = (por * S + SS * S * P) * vol                                  # ParFlow's storage terms per cell
            pond = np.maximum(P[-1], 0.0) * lay.dx * lay.dy
            if prev is None:
                if first:                                                         # the run's initial state, once
                    t_all.append(0.0)
                    _record_state(lay, channels, P, S, por, cell, pond, stor_u, S_f, ss_f, psi_b, pond_u, H_plane)
                    first = False
                prev = (times[i], P, cell, pond)
                continue
            t0, P0, cell0, pond0 = prev
            dt = times[i] - t0
            vx = np.asarray(read_pfb(os.path.join(wd, f"{run}.out.velx.{i:05d}.pfb")))[:, 0, :]
            vz = np.asarray(read_pfb(os.path.join(wd, f"{run}.out.velz.{i:05d}.pfb")))[:, 0, :]
            F = overland_faces(P[-1], lay, inflow=sg["Q"])
            E = top_exchange(rain, dt, F, pond0, pond, lay)
            # the same exchange from the subsurface side of each top cell: storage change + outflow through its x faces
            # and its bottom face (the top cell's subsurface balance); the difference is the meter's closure
            k = lay.nz - 1
            sub_out = ((vx[k, 1:] - vx[k, :-1]) * lay.dy * lay.dz - vz[k, :] * lay.dx * lay.dy) * dt
            sub_chk.append(float(np.abs(E - (cell[k] - cell0[k] + sub_out)).max()))
            applied.append(applied_run_on(cell[k][0] - cell0[k][0] + sub_out[0], rain, dt, F, pond0[0], pond[0], lay))
            E_all.append(E)
            F_all.append(F * dt)
            dpond.append(pond - pond0)
            Xs.append([fill_exchange(vx, vz, u, lay, dt) for u in range(lay.n_units)] if channels else None)
            Mr.append(plane_flows(vx, F, lay, dt))
            Q.append(F[-1] * dt)
            t_all.append(t_off + times[i])
            dt_all.append(dt)
            rain_steps.append(rain)
            _record_state(lay, channels, P, S, por, cell, pond, stor_u, S_f, ss_f, psi_b, pond_u, H_plane)
            prev = (times[i], P, cell, pond)
        t_off += dur
        if si == len(segs) - 1 or segs[si + 1]["phase"] != name:
            phase_end.append((name, t_off, len(t_all) - 1))
    return _assemble(man, lay, channels, np.array(t_all), np.array(dt_all), E_all, Xs, Mr, Q, stor_u, S_f, ss_f, psi_b,
                     pond_u, sub_chk, phase_end, np.array(F_all), np.array(dpond), np.array(H_plane), np.array(rain_steps),
                     np.array(applied))


def _record_state(lay, channels, P, S, por, cell, pond, stor_u, S_f, ss_f, psi_b, pond_u, H_plane):
    vol = lay.dx * lay.dy * lay.dz
    fl = lay.fill_layers()
    stor_u.append([cell[:, lay.unit_cols(u)].sum() for u in range(lay.n_units)])
    pond_u.append([pond[lay.unit_cols(u)].sum() for u in range(lay.n_units)])
    zc = lay.zc()
    hp = []
    for m in range(lay.n_units + 1):                                    # the planes x = 0 ... 9 m: mean total head (psi + z,
        j = lay.plane_face(m)                                       # datum the flat base) of the two cell columns beside the
        cols = [c for c in (j - 1, j) if 0 <= c < lay.nx]           # plane, over the channel's depth layers (Q3b, §9.5)
        hp.append(float(np.mean([P[k, c] + zc[k] for k in fl for c in cols])))
    H_plane.append(hp)
    if channels:
        S_f.append([(por[np.ix_(fl, lay.fill_cols(u))] * S[np.ix_(fl, lay.fill_cols(u))]).sum() * vol for u in range(lay.n_units)])
        ss_f.append([(SS * S[np.ix_(fl, lay.fill_cols(u))] * P[np.ix_(fl, lay.fill_cols(u))]).sum() * vol for u in range(lay.n_units)])
        psi_b.append([P[fl[0], lay.base_center_cols(u)].mean() + 0.5 * lay.dz for u in range(lay.n_units)])


def _assemble(man, lay, channels, t, dt, E_all, Xs, Mr, Q, stor_u, S_f, ss_f, psi_b, pond_u, sub_chk, phase_end, Fv, dpond, Hp, rain_steps,
              applied):
    E = np.array(E_all)                                                           # (steps, nx) [m^3 per step]
    out = dict(tag=man["tag"], t=t, dt=dt, phase_end=phase_end, refine=lay.f, outcome=man["outcome"], H_plane=Hp,
               n_units=lay.n_units)
    rate = np.asarray(rain_steps, float)
    out["rain_step_unit"] = rate * UNIT_L * DY * dt                               # m^3 per unit per step
    units = range(lay.n_units)
    out["I"] = np.array([[E[s, lay.soil_top_cols(u)].sum() for u in units] for s in range(len(dt))])
    if channels:
        out["C"] = np.array([[E[s, lay.fill_cols(u)].sum() for u in units] for s in range(len(dt))])
        # C = rain on the channel's top + overland water in at its upslope edge - out at its downslope edge - d(pond over it)
        out["C_direct"] = (rate * CH_W * DY * dt)[:, None] * np.ones(lay.n_units)
        out["C_in"] = np.array([[Fv[s, lay.fill_cols(u)[0]] for u in units] for s in range(len(dt))])
        out["C_out"] = np.array([[Fv[s, lay.fill_cols(u)[-1] + 1] for u in units] for s in range(len(dt))])
        out["C_dpond"] = np.array([[dpond[s, lay.fill_cols(u)].sum() for u in units] for s in range(len(dt))])
        for key in ("wall_out", "wall_in", "base_out", "base_in", "net"):
            out["X_" + key] = np.array([[Xs[s][u][key] for u in units] for s in range(len(dt))])
        out["S_f"] = np.array(S_f)
        out["ss_f"] = np.array(ss_f)
        out["psi_b"] = np.array(psi_b)
    else:
        out["I_chpos"] = np.array([[E[s, lay.fill_cols(u)].sum() for u in units] for s in range(len(dt))])
    out["M_sub"] = np.array([m["sub"] for m in Mr])
    out["M_surf"] = np.array([m["surf"] for m in Mr])
    out["Q"] = np.array(Q)
    out["stor_u"] = np.array(stor_u)
    out["pond_u"] = np.array(pond_u)
    out["sub_chk_max"] = float(max(sub_chk)) if sub_chk else 0.0
    # balances: each unit as a region (rain + net M in - change of subsurface storage and pond) and the run
    Mnet_in = (out["M_sub"][:, :-1] + out["M_surf"][:, :-1]) - (out["M_sub"][:, 1:] + out["M_surf"][:, 1:])
    dS = np.diff(out["stor_u"] + out["pond_u"], axis=0)
    out["unit_resid"] = out["rain_step_unit"][:, None] + Mnet_in - dS               # per step per unit [m^3]
    tot = (out["stor_u"] + out["pond_u"]).sum(axis=1)
    out["run_on"] = out["M_surf"][:, 0]                                          # run-on per step, as injected (0 for the strip)
    out["run_on_applied"] = applied                                               # run-on per step, as ParFlow took it in
    out["run_resid"] = (out["rain_step_unit"] * lay.n_units + out["run_on"] - out["Q"]) - np.diff(tot)
    return out


def summary(R):
    """The balances and the reading-time values in L/m (printed by `python unitcell_read.py <run dir>`)."""
    rain_c = np.cumsum(R["rain_step_unit"]) * R["n_units"]
    run_res = np.cumsum(R["run_resid"])
    unit_res = np.cumsum(R["unit_resid"], axis=0)
    lines = [f"{R['tag']}: outcome {R['outcome']}, {len(R['dt'])} steps, max top-cell meter closure {R['sub_chk_max']:.2e} m3"]
    lines.append(f"  run balance: worst |cum. residual| {np.abs(run_res).max():.3e} m3 against rain {rain_c[-1]:.4f} m3 "
                 f"({100 * np.abs(run_res).max() / max(rain_c[-1], 1e-30):.4f} %)")
    lines.append(f"  unit balance: worst |cum. residual| {1000 * np.abs(unit_res).max():.4f} L/m")
    for name, t_end, i in R["phase_end"]:
        c = lambda key: 1000 * np.cumsum(R[key], axis=0)[i - 1]
        row = f"  t {t_end:.3f} d ({name}): I " + " ".join(f"{v:6.1f}" for v in c("I"))
        if "C" in R:
            row += "\n      C " + " ".join(f"{v:6.1f}" for v in c("C"))
            row += "\n      X out " + " ".join(f"{v:6.1f}" for v in c("X_wall_out") + c("X_base_out"))
            row += "\n      psi_b " + " ".join(f"{v:6.3f}" for v in R["psi_b"][i])
        row += f"\n      Q {1000 * np.cumsum(R['Q'])[i - 1]:.1f}"
        lines.append(row)
    return "\n".join(lines)


if __name__ == "__main__":
    R = read_run(sys.argv[1])
    print(summary(R))
