#!/usr/bin/env python3
"""The unit-cascade test (docs/plans/2026-12-18-unit-cascade-test-registration.md): one closed unit of the repeat-unit strip
(16 x 48 cells; 32 x 96 at half size), run alone, with run-on added to the surface of its first cell.

The deck is the repeat-unit deck of 9b6d13b (unitcell.configure's keys, solver block and tolerance 1e-8) for one unit.
Run-on: a source's passed-on surface water is a series of steps (t0, dt, Q) with Q the volume rate [m^3/d per m] over the
step (Q dt = the volume the source passed on in that step). The receiving unit is run as one ParFlow run per source step,
each restarted from the previous run's final pressure, with the top boundary `OverlandFlowPFB`: -rain on every top cell and
-(rain + Q / (dx dy)) on the first cell, constant over that run. So every source step's volume enters over exactly that
step, and the receiving unit takes the source's own steps (rung 0: InitialStep = MaxStep = the source step). A unit with no
run-on (the cascade's unit 1) is run as the strip was: one ParFlow run per phase with Growth stepping.
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pf_logs  # noqa: E402
import unitcell as uc  # noqa: E402

CAP_CASCADE, CAP_A = 3600.0, 600.0
BASE_UNIT = 1e-9                                                 # ParFlow's TimingInfo.BaseUnit for a fed unit's runs


def snap_source(source):
    """The source steps with their edges snapped to the BASE_UNIT grid and each rate rescaled so that the step's volume
    Q dt is kept exactly. ParFlow rejects a StopTime that is not a multiple of BaseUnit to 1/20 (input_checks.c 47-63);
    a source that recovered on rung 1 has steps of dt/20 x 1.3^k, which are not (tooling failure of 2026-12-18)."""
    edges = np.cumsum([0.0] + [s["dt"] for s in source])
    snapped = np.round(edges / BASE_UNIT) * BASE_UNIT
    out = []
    for n, s in enumerate(source):
        dt = float(snapped[n + 1] - snapped[n])
        out.append(dict(s, dt=dt, Q=float(s["Q"] * s["dt"] / dt), dt_source=s["dt"]))
    return out


def grid(refine=1):
    f = refine
    return dict(nx=16 * f, ny=1, nz=48 * f, dx=uc.DX0 / f, dy=uc.DY, dz=uc.DZ0 / f)


def configure_unit(r, soil, g, rain, precond, ic, runon_file=None):
    """The repeat-unit deck for one unit: unitcell.configure on a 1 m domain with one fill box, then (with run-on) the top
    boundary as OverlandFlowPFB from `runon_file`."""
    n_save = uc.N_UNITS
    uc.N_UNITS = 1                                               # one fill box at [0.375, 0.625] m; domain L = nx dx = 1 m
    try:
        uc.configure(r, uc.SOILS[soil], True, g, rain, precond, ic)
    finally:
        uc.N_UNITS = n_save
    if runon_file is not None:
        r.Patch.z_upper.BCPressure.Type = "OverlandFlowPFB"
        r.Patch.z_upper.BCPressure.alltime.FileName = runon_file


def write_top_flux(path, g, rain, Q):
    """A full-grid PFB whose top layer holds the top flux [m/d, negative = in]: -rain everywhere, -(rain + Q/(dx dy)) on cell 0."""
    from parflow.tools.io import write_pfb
    a = np.zeros((g["nz"], g["ny"], g["nx"]))
    a[-1, 0, :] = -rain
    a[-1, 0, 0] = -(rain + Q / (g["dx"] * g["dy"]))
    write_pfb(path, a, p=1, q=1, r=1, dx=g["dx"], dy=g["dy"], dz=g["dz"], dist=True)


def _run(r, name, wd, timeout_s):
    from parflow.tools import settings
    settings.set_working_directory(wd)
    r.write()
    t0 = time.time()
    p = subprocess.Popen(["sh", os.path.join(os.environ["PARFLOW_DIR"], "bin", "run"), name, "1"], cwd=wd,
                         stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT, start_new_session=True)
    try:
        p.wait(timeout=max(timeout_s, 1.0))
        return time.time() - t0, False
    except subprocess.TimeoutExpired:
        import signal
        os.killpg(p.pid, signal.SIGKILL)
        p.wait()
        return time.time() - t0, True


def _final(wd, name):
    f = sorted((x for x in os.listdir(wd) if x.startswith(f"{name}.out.press.") and x.endswith(".pfb")),
               key=lambda x: int(x.split(".")[-2]))
    return f[-1] if f else None


def run_free(wd, tag, soil, phases, g, rung, dt_max, deadline):
    """A unit with no run-on: one ParFlow run per phase, Growth stepping (the strip's rules). Returns (ok, capped, segs)."""
    from parflow import Run
    ic, segs = None, []
    for pname, rain, dur in phases:
        name = f"{tag}_{pname}"
        r = Run(name, __file__)
        configure_unit(r, soil, g, rain, rung["precond"], ic)
        uc.set_timing(r, dur, rung["substeps"], dt_max)
        wall, capped = _run(r, name, wd, deadline - time.time())
        log = os.path.join(wd, f"{name}.out.log")
        ok = (not capped) and pf_logs.phase_complete(log, dur)
        segs.append(dict(name=name, phase=pname, rain=rain, dur=dur, Q=0.0, wall_s=wall, complete=ok, reached=pf_logs.reached(log)))
        if not ok:
            return False, capped, segs
        ic = _final(wd, name)
    return True, False, segs


def run_fed(wd, tag, soil, source, g, rung, deadline):
    """A unit with run-on: one ParFlow run per source step (phase, rain, dt, Q). Returns (ok, capped, segs)."""
    from parflow import Run
    ic, segs = None, []
    for n, s in enumerate(snap_source(source)):
        name = f"{tag}_s{n:04d}"
        top = f"{name}_top.pfb"
        write_top_flux(os.path.join(wd, top), g, s["rain"], s["Q"])
        r = Run(name, __file__)
        configure_unit(r, soil, g, s["rain"], rung["precond"], ic, runon_file=top)
        dt0 = s["dt"] / rung["substeps_fed"]
        r.TimingInfo.BaseUnit = BASE_UNIT                        # ParFlow checks StopTime and DumpInterval (-1) against it
        r.TimingInfo.StartCount = 0
        r.TimingInfo.StartTime = 0.0
        r.TimingInfo.StopTime = s["dt"]
        r.TimingInfo.DumpInterval = -1
        r.TimeStep.Type = "Growth"
        r.TimeStep.InitialStep = dt0
        r.TimeStep.GrowthFactor = 1.3
        r.TimeStep.MaxStep = s["dt"]
        r.TimeStep.MinStep = dt0 * 1e-3
        if n > 0:
            r.Solver.PrintSubsurfData = False
        wall, capped = _run(r, name, wd, deadline - time.time())
        log = os.path.join(wd, f"{name}.out.log")
        ok = (not capped) and pf_logs.phase_complete(log, s["dt"])
        segs.append(dict(name=name, phase=s["phase"], rain=s["rain"], dur=s["dt"], Q=s["Q"], wall_s=wall, complete=ok,
                         reached=pf_logs.reached(log)))
        if not ok:
            return False, capped, segs
        ic = _final(wd, name)
    return True, False, segs


LADDER = [dict(substeps=5, substeps_fed=1, precond="PFMG"), dict(substeps=20, substeps_fed=20, precond="PFMG"),
          dict(substeps=20, substeps_fed=20, precond="SMG")]


def run_unit(root, tag, soil, storm, refine=1, step_frac=1.0, source=None, cap_s=CAP_A):
    """One unit run with the ladder (each rung restarts from t = 0 in a fresh subdirectory), inside one wall cap."""
    g = grid(refine)
    dt_max = uc.DT_MAX * step_frac
    d = os.path.join(root, tag)
    if os.path.exists(d):
        raise SystemExit(f"{d} exists: every run directory is fresh")
    os.makedirs(d)
    t_start = time.time()
    deadline = t_start + cap_s
    man = dict(tag=tag, soil=soil, storm=storm, refine=refine, step_frac=step_frac, grid=g, dt_max=dt_max, tol=uc.TOL,
               fed=source is not None, source=source, ladder=LADDER, rungs=[], n_units=1,
               driver_sha256=hashlib.sha256(open(__file__, "rb").read()).hexdigest(), git=uc._git_state(),
               phases=uc.STORMS[storm], started=time.strftime("%Y-%m-%d %H:%M:%S"))
    outcome = "stalled"
    for ri, rung in enumerate(LADDER):
        wd = os.path.join(d, f"rung{ri}")
        os.makedirs(wd)
        if source is None:
            ok, capped, segs = run_free(wd, tag, soil, uc.STORMS[storm], g, rung, dt_max, deadline)
        else:
            ok, capped, segs = run_fed(wd, tag, soil, source, g, rung, deadline)
        man["rungs"].append(dict(rung=ri, **rung, segments=segs))
        if ok:
            outcome = "completed"
            break
        if capped or time.time() >= deadline:
            outcome = "capped"
            break
    man.update(outcome=outcome, wall_s=time.time() - t_start, ended=time.strftime("%Y-%m-%d %H:%M:%S"))
    json.dump(man, open(os.path.join(d, "manifest.json"), "w"), indent=1, default=str)
    print(f"{tag}: {outcome} in {man['wall_s']:.0f} s ({len(man['rungs'][-1]['segments'])} ParFlow runs in the last rung)", flush=True)
    return man



# ---- source series ----------------------------------------------------------------------------------------------------
def _step_phases(R):
    """The phase name of every step of a read_run() result."""
    names, k0 = [], 0
    for name, _t, i_end in R["phase_end"]:
        names += [name] * (i_end - k0)
        k0 = i_end
    return names


def strip_plane_series(R, plane):
    """Test A: the strip's surface flow through the plane x = plane m (the plane above unit plane + 1), step by step:
    (phase, rain [m/d], dt [d], Q [m^3/d per m]) with Q dt = the volume that crossed the plane in that step."""
    ph = _step_phases(R)
    return [dict(phase=ph[n], rain=float(R["rain_step_unit"][n] / R["dt"][n]), dt=float(R["dt"][n]),
                 Q=float(R["M_surf"][n, plane] / R["dt"][n])) for n in range(len(R["dt"]))]


def unit_outflow_series(R):
    """Test B: a unit's surface outflow through its downslope edge, step by step, in the same form."""
    ph = _step_phases(R)
    return [dict(phase=ph[n], rain=float(R["rain_step_unit"][n] / R["dt"][n]), dt=float(R["dt"][n]),
                 Q=float(R["Q"][n] / R["dt"][n])) for n in range(len(R["dt"]))]



REF = os.path.expanduser("~/parflow-runs/unitcell")


def ref_tag(soil, storm, refine):
    return f"strip_{soil}_{storm}" + ("_r2" if refine == 2 else "")


def run_A(root, soil, storm, refine=1):
    """Test A: one unit at position 5 under the strip's own plane flow above it (§2), capped at 10 min."""
    import unitcell_read as ur
    R = ur.read_run(os.path.join(REF, ref_tag(soil, storm, refine)))
    tag = f"A_{soil}_{storm}" + ("_r2" if refine == 2 else "")
    return run_unit(root, tag, soil, storm, refine=refine, source=strip_plane_series(R, 4), cap_s=CAP_A)


def run_B(root, soil, storm, refine=1, step_frac=1.0, suffix=""):
    """Test B: nine units in order, unit 1 with no run-on, each next one fed by the outflow of the one before; 1 h in total.
    A unit that stalls through the ladder, or reaches the cap, stops the cascade (§6 rule 1)."""
    import unitcell_read as ur
    base = f"B_{soil}_{storm}" + ("_r2" if refine == 2 else "") + (f"_dt{step_frac:g}" if step_frac != 1.0 else "") + suffix
    d = os.path.join(root, base)
    if os.path.exists(d):
        raise SystemExit(f"{d} exists: every run directory is fresh")
    os.makedirs(d)
    t0 = time.time()
    units, source = [], None
    for k in range(1, 10):
        left = CAP_CASCADE - (time.time() - t0)
        if left <= 0:
            units.append(dict(unit=k, outcome="not run (cap)"))
            break
        m = run_unit(d, f"{base}_u{k}", soil, storm, refine=refine, step_frac=step_frac, source=source, cap_s=left)
        units.append(dict(unit=k, tag=m["tag"], outcome=m["outcome"], wall_s=m["wall_s"]))
        if m["outcome"] != "completed":
            break
        source = unit_outflow_series(ur.read_run(os.path.join(d, m["tag"])))
    cas = dict(base=base, soil=soil, storm=storm, refine=refine, step_frac=step_frac, units=units, wall_s=time.time() - t0,
               outcome=("completed" if len(units) == 9 and all(u["outcome"] == "completed" for u in units) else "stopped"),
               driver_sha256=hashlib.sha256(open(__file__, "rb").read()).hexdigest(), git=uc._git_state())
    json.dump(cas, open(os.path.join(d, "cascade.json"), "w"), indent=1)
    print(f"{base}: {cas['outcome']} in {cas['wall_s']:.0f} s", flush=True)
    return cas


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=["A", "B", "free", "smoke_fed", "smoke_A", "smoke_B2"])
    ap.add_argument("--n-src", type=int, default=0, help="smoke only: the first n source steps")
    ap.add_argument("--refine", type=int, default=1)
    ap.add_argument("soil", choices=list(uc.SOILS))
    ap.add_argument("storm", choices=list(uc.STORMS))
    ap.add_argument("--out", default=os.path.expanduser("~/parflow-runs/unitcascade"))
    ap.add_argument("--tag", default="")
    ap.add_argument("--step-frac", type=float, default=1.0)
    ap.add_argument("--phases", default="")
    ap.add_argument("--n-steps", type=int, default=20)
    ap.add_argument("--Q", type=float, default=0.5)
    a = ap.parse_args()
    if a.phases:
        durs = [float(v) for v in a.phases.split(",")]
        uc.STORMS[a.storm] = [(n, r_, d) for (n, r_, _), d in zip(uc.STORMS[a.storm], durs)]
    if a.what not in ("A", "B"):                                 # (for A and B, --tag is a name suffix, e.g. _rerun1)                                 # smoke and test modes write only under .../smoke
        if not a.tag:
            raise SystemExit("smoke modes need --tag")
        if not a.out.rstrip("/").endswith("smoke"):
            a.out = os.path.join(a.out, "smoke")
    os.makedirs(a.out, exist_ok=True)
    import unitcell_read as ur
    if a.what == "A":
        run_A(a.out, a.soil, a.storm, a.refine)
    elif a.what == "B":
        run_B(a.out, a.soil, a.storm, a.refine, a.step_frac, suffix=a.tag)
    elif a.what == "free":
        run_unit(a.out, a.tag, a.soil, a.storm, refine=a.refine)
    elif a.what == "smoke_A":                                    # the strip's plane flow above unit 5, first n steps
        ref = "strip_loam_long" if a.refine == 1 else "strip_loam_long_r2"
        R = ur.read_run(os.path.expanduser(f"~/parflow-runs/unitcell/{ref}"))
        run_unit(a.out, a.tag, a.soil, a.storm, refine=a.refine, source=strip_plane_series(R, 4)[:a.n_src])
    elif a.what == "smoke_B2":                                   # unit 1 free, then unit 2 fed with unit 1's outflow
        m1 = run_unit(a.out, a.tag + "_u1", a.soil, a.storm, refine=a.refine, cap_s=CAP_CASCADE)
        R1 = ur.read_run(os.path.join(a.out, a.tag + "_u1"))
        run_unit(a.out, a.tag + "_u2", a.soil, a.storm, refine=a.refine, source=unit_outflow_series(R1), cap_s=CAP_CASCADE)
    else:                                                        # a synthetic constant run-on for n steps of 0.0025 d
        src = [dict(phase="storm", rain=uc.RATE, dt=0.0025, Q=a.Q) for _ in range(a.n_steps)]
        run_unit(a.out, a.tag, a.soil, a.storm, source=src)

