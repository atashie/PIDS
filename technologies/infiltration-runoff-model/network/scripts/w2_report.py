#!/usr/bin/env python3
"""W2 gate report (pre-registration docs/plans/2026-09-23-W2-wall-exchange-prereg.md §3): prints every
gate number for the record. Run: cd network && ../.venv/bin/python scripts/w2_report.py"""
import sys, time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pids_network.exchange.vg import VanGenuchten
from pids_network.exchange.radial import RadialRichards
from pids_network.exchange.sorptivity import F_cylindrical, parlange_sorptivity, rel_l2, sorptive_clock

DATA = Path(__file__).resolve().parents[1] / "tests" / "data"
R_W, R_OUT = 0.05, 0.55
SOILS = {
    "SAND": VanGenuchten(theta_r=0.045, theta_s=0.43, alpha=14.5, n=2.68, Ks=7.13, h_s=-0.02),
    "LOAM": VanGenuchten(theta_r=0.078, theta_s=0.43, alpha=3.6, n=1.56, Ks=0.25, h_s=-0.02),
    "SILT": VanGenuchten(theta_r=0.034, theta_s=0.46, alpha=1.6, n=1.37, Ks=0.06, h_s=-0.02),
    "CLAY": VanGenuchten(theta_r=0.068, theta_s=0.38, alpha=0.8, n=1.09, Ks=0.048, h_s=-0.02),
    "GRAVEL": VanGenuchten(theta_r=0.030, theta_s=0.38, alpha=20.0, n=3.00, Ks=500.0, h_s=-0.02),
    "TIGHTCLAY": VanGenuchten(theta_r=0.100, theta_s=0.45, alpha=0.50, n=1.10, Ks=1.0e-3, h_s=-0.02),
}
PF_CLAY = VanGenuchten(theta_r=0.098, theta_s=0.459, alpha=1.50, n=1.25, Ks=0.148, h_s=0.0)


def run_I(soil, psi_i, psi_wall, times, n=400, geometry="cylindrical", r_out=R_OUT):
    m = RadialRichards(soil, r_w=R_W, r_out=r_out, n=n, geometry=geometry)
    m.set_initial(psi_i)
    out = []
    t0 = time.perf_counter()
    for t in times:
        m.advance_to(t, wall=("head", psi_wall), far=("dirichlet", psi_i))
        out.append(m.dS_per_wall)         # the references' I(t) = domain storage change per wall area
    return np.array(out), m, time.perf_counter() - t0


def clock(soil, psi_i, t):
    S = parlange_sorptivity(soil, psi_i, 0.0)
    dth = abs(float(soil.theta(0.0) - soil.theta(psi_i)))
    return sorptive_clock(t, S, dth, R_W, F_cylindrical), S, dth


def main():
    disp = np.load(DATA / "m4_phase1b_disperse_refs.npz")
    drain = np.load(DATA / "m4_phase1c_drain_refs.npz")
    ext = np.load(DATA / "m4_extended_range_refs.npz")
    print("== W2-disperse / W2-drain / W2-range: sub-model (N=400) vs resolved refs; clock for context ==")
    print(f"{'case':>22s} {'sub-model':>10s} {'clock':>8s} {'N48 vs N400':>12s} {'steps':>6s} {'fails':>5s} {'ledger':>8s} {'s':>6s}")
    for name in ("SAND", "LOAM", "SILT", "CLAY"):
        t, Iref = disp[f"{name}_t"], disp[f"{name}_tunnel_I"]
        I, m, sec = run_I(SOILS[name], -1.0, 0.0, t)
        I48, _, _ = run_I(SOILS[name], -1.0, 0.0, t, n=48)
        Ic, _, _ = clock(SOILS[name], -1.0, t)
        print(f"{name+' disperse':>22s} {rel_l2(I, Iref):>9.2%} {rel_l2(Ic, Iref):>8.2%} {rel_l2(I48, I):>11.2%} "
              f"{m.n_steps:>6d} {m.n_fail:>5d} {m.max_ledger_error:>8.1e} {sec:>6.1f}   closure {m.ledger_closure:.1e}  far-field share of wall flux {m.I_far/max(m.I_wall,1e-30):.3f}")
    for name in ("SAND", "LOAM", "SILT", "CLAY"):
        t, Iref = drain[f"{name}_t"], drain[f"{name}_tunnel_I"]
        I, m, sec = run_I(SOILS[name], 0.0, -1.0, t)
        I48, _, _ = run_I(SOILS[name], 0.0, -1.0, t, n=48)
        print(f"{name+' drain':>22s} {rel_l2(-I, Iref):>9.2%} {'n/a':>8s} {rel_l2(I48, I):>11.2%} "
              f"{m.n_steps:>6d} {m.n_fail:>5d} {m.max_ledger_error:>8.1e} {sec:>6.1f}   closure {m.ledger_closure:.1e}  far-field share of wall flux {m.I_far/max(abs(m.I_wall),1e-30):.3f}")
    for name in ("GRAVEL", "TIGHTCLAY"):
        t, Iref = ext[f"{name}_t"], ext[f"{name}_tunnel_I"]
        I, m, sec = run_I(SOILS[name], -1.0, 0.0, t)
        Ic, _, _ = clock(SOILS[name], -1.0, t)
        print(f"{name+' disperse':>22s} {rel_l2(I, Iref):>9.2%} {rel_l2(Ic, Iref):>8.2%} {'':>12s} "
              f"{m.n_steps:>6d} {m.n_fail:>5d} {m.max_ledger_error:>8.1e} {sec:>6.1f}   closure {m.ledger_closure:.1e}")

    print("\n== W2-philip: planar LOAM, psi_i=-1 -> wall 0: I/sqrt(t) vs Parlange S ==")
    S = parlange_sorptivity(SOILS["LOAM"], -1.0, 0.0)
    t = np.geomspace(1e-5, 2e-3, 8)
    I, m, _ = run_I(SOILS["LOAM"], -1.0, 0.0, t, geometry="planar", r_out=R_W + 0.3)
    print("  t [d]        I/sqrt(t)/S")
    for tt, ii in zip(t, I):
        print(f"  {tt:9.2e}   {ii/np.sqrt(tt)/S:8.4f}")

    print("\n== V7: dry clay psi_i=-150 m, wall 0, r_w=0.05, R_out=1 m ==")
    for name, soil in (("CP_CLAY (a0.8 n1.09 Ks0.048, h_s=-0.02)", SOILS["CLAY"]),
                       ("PF_CLAY (a1.5 n1.25 Ks0.148, plain vG)", PF_CLAY)):
        for t_end in (1.0, 10.0):
            t = np.geomspace(1e-4, t_end, 16)
            I48, m48, s48 = run_I(soil, -150.0, 0.0, t, n=48, r_out=1.0)
            I400, m400, s400 = run_I(soil, -150.0, 0.0, t, n=400, r_out=1.0)
            I96, _, _ = run_I(soil, -150.0, 0.0, t, n=96, r_out=1.0)
            Ic, S, dth = clock(soil, -150.0, t)
            print(f"  {name} t_end={t_end:g} d: N48 vs N400 {rel_l2(I48, I400):.2%}, N96 vs N400 {rel_l2(I96, I400):.2%}; "
                  f"clock vs N400 {rel_l2(Ic, I400):.2%} (end ratio {Ic[-1]/I400[-1]:.3f}); "
                  f"I(t_end)={I400[-1]:.4f} m, S={S:.4f}, dtheta={dth:.4f}; N48 {m48.n_steps} steps {s48:.2f} s, "
                  f"N400 {m400.n_steps} steps {s400:.1f} s; far-field share {m400.I_far/max(m400.I_wall,1e-30):.1e}")
    print("\n== R_out sensitivity (PF_CLAY, N=48, t_end=1 d): I(1 d) at R_out = 0.5 / 1 / 2 m ==")
    t = np.geomspace(1e-4, 1.0, 16)
    vals = [run_I(PF_CLAY, -150.0, 0.0, t, n=48, r_out=r)[0][-1] for r in (0.5, 1.0, 2.0)]
    print("  " + "  ".join(f"{v:.5f}" for v in vals) + f"  (spread {100*(max(vals)-min(vals))/max(vals):.2f} %)")


if __name__ == "__main__":
    main()
