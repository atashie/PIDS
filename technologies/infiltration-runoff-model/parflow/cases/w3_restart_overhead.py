#!/usr/bin/env python3
"""W3 restart overhead at the G0 horizontal grid (plan §7: chunked restarts must stay <= 3x monolithic).
Loam, dry (psi_i = -150 m), 0.5 m/d x 0.6 d storm + 0.3 d recession on 26 x 40 columns, 24 uniform
0.125 m layers (the toy builder has no graded skin; the restart cost, not the skin, is measured here):
one monolithic run vs N chunks restarted from the previous chunk's pressure with TimeStep.InitialStep
carried from the .out.log step table.  Run: PARFLOW_DIR=~/parflow/install python w3_restart_overhead.py [--chunks 9]
"""
import argparse
import os
import shutil
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import w3_keys_toy as w                      # noqa: E402
from parflow.tools.io import read_pfb        # noqa: E402

NXG, NYG = 26, 40
w.NZ = 24                                   # 24 uniform 0.125 m layers over 3 m (the toy builder reads the module global)
w.DZ = 0.125
w.VCELL = w.DX * w.DY * w.DZ
MAX_STEP = 0.015                            # the G0 deck's storm dump interval = its MaxStep: same time discretisation in both runs


def storm_run(name, out, t0, t1, ic, dt0):
    rate = -0.5 if t0 < 0.6 - 1e-9 else 0.0                     # storm until 0.6 d, then recession
    r = w.build(name, out, top=("OverlandFlow", rate), ic=ic, stop=t1 - t0, dump=t1 - t0, dt0=dt0,
                nx=NXG, ny=NYG, slope_x=-0.05, max_step=MAX_STEP)
    t = time.perf_counter(); r.run(working_directory=out); return time.perf_counter() - t


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--chunks", type=int, default=9)
    ap.add_argument("--out", default=os.path.expanduser("~/parflow-runs/w3_restart"))
    a = ap.parse_args()
    out = a.out; shutil.rmtree(out, ignore_errors=True); os.makedirs(out)
    bounds = np.linspace(0.0, 0.9, a.chunks + 1)
    # monolithic (dumps at every chunk boundary for the comparison)
    r = w.build("mono", out, top=("OverlandFlow", -0.5), ic=("Constant", -150.0), stop=0.6, dump=0.6, dt0=1e-4,
                nx=NXG, ny=NYG, slope_x=-0.05, max_step=MAX_STEP)
    t = time.perf_counter(); r.run(working_directory=out); sec_mono = time.perf_counter() - t
    pf = os.path.basename(w.final_press(out, "mono"))
    r = w.build("mono_rec", out, top=("OverlandFlow", 0.0), ic=("PFBFile", pf), stop=0.3, dump=0.3,
                dt0=w.last_dt(os.path.join(out, "mono.out.log")), nx=NXG, ny=NYG, slope_x=-0.05, max_step=MAX_STEP)
    t = time.perf_counter(); r.run(working_directory=out); sec_mono += time.perf_counter() - t
    P_mono = np.asarray(read_pfb(w.final_press(out, "mono_rec")))
    # chunked
    sec_ch, ic, dt0 = 0.0, ("Constant", -150.0), 1e-4
    for k in range(a.chunks):
        name = f"chunk{k:02d}"
        sec_ch += storm_run(name, out, bounds[k], bounds[k + 1], ic, dt0)
        ic = ("PFBFile", os.path.basename(w.final_press(out, name)))
        dt0 = w.last_dt(os.path.join(out, f"{name}.out.log"))
    P_ch = np.asarray(read_pfb(w.final_press(out, f"chunk{a.chunks - 1:02d}")))
    print(f"grid {NXG}x{NYG}x{w.NZ}; monolithic (storm + recession, 2 runs) {sec_mono:.1f} s; "
          f"{a.chunks} chunks {sec_ch:.1f} s; overhead ratio {sec_ch / sec_mono:.2f}; "
          f"end-state max |dP| {np.abs(P_ch - P_mono).max():.2e} m; last carried dt {dt0:.2e} d")


if __name__ == "__main__":
    main()
