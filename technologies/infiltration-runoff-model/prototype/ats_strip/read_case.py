#!/usr/bin/env python3
"""The reader of one ATS strip run (obs.dat, spec.json, done.json, run.log). Volumes in L per m of width, heads in m, times
in d, the readings and names of registration d4df945 §4 as strip9.py and chain_read.py define them. The outlet goes through
chain_read.end_quantities itself. It applies no marks. With a comparator, one more gate: every reading exists and is
finite, but a crossing time may be "not reached". A run without a row at a reading time gets that gate failed and no
readings.

  read_case.py RUNDIR OUT.json --smoke                 cost, solver behaviour, gates, confirmations; no outflow, no reading
  read_case.py RUNDIR OUT.json --comparator STRIPDIR   the same, the readings, the in-house run's and the differences

OUT.json is never written over."""
import argparse
import hashlib
import json
import os
import re
import shlex
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
UNIT2D = os.path.join(HERE, "..", "unit2d")
sys.path[:0] = [HERE, UNIT2D]
import chain_read  # noqa: E402
import spec as sp  # noqa: E402

L = 1000.0
PHASE_ENDS = {"storm": 0.6, "end": 0.9}                            # [d], as the in-house summaries name them
START_REL, START_SURF_M3, RAIN_REL, BOOKS_REL = 1e-5, 1e-9, 1e-6, 1e-3
SITE_KEYS = ("rain_L", "Q_L", "dW_L", "dSurf_L")
UNIT_FLUXES = ("C", "I", "CI", "Xin", "F", "Xout", "Xnet", "passed_on")
FILL_KEYS = ("Sf_max", "psi_b_max", "t95")
END_KEYS = tuple(f"outlet@{k}" for k in PHASE_ENDS) + ("peak", "t10", "t50", "t90", "final_L")


class NoReadingRow(ValueError):
    pass


def load_obs(path):
    """obs.dat -> name -> column; the time column [s] is 'time'."""
    names, rows = None, []
    with open(path) as f:
        for line in f:
            if line.startswith("#") or not line.strip():
                continue
            if names is None:
                names = shlex.split(line)
                continue
            v = line.split()
            if len(v) != len(names):
                raise ValueError(f"{path}: a row of {len(v)} values under {len(names)} names")
            rows.append([float(x) for x in v])
    if not rows or names[0] != "time [s]" or len(set(names)) != len(names):
        raise ValueError(f"{path}: not an observation file of this case")
    a = np.array(rows)
    out = {n: a[:, i] for i, n in enumerate(names)}
    out["time"] = out.pop("time [s]")
    return out


def _row(t, t_read):
    i = int(np.argmin(np.abs(t - t_read)))
    if not abs(t[i] - t_read) <= 1e-3:
        raise NoReadingRow(f"no row at the reading time {t_read:.0f} s (nearest {t[i]:.3f} s)")
    return i


def unit_readings(s, o):
    """Per unit, as strip9.StripMeters. A column '..._0' of fluxes holds each step's increment [mol]."""
    t = o["time"]
    at = dict(storm=_row(t, sp.T_STORM), end=_row(t, sp.T_END))
    cum = lambda name: np.cumsum(o[name]) * L / sp.NM               # noqa: E731
    zero = np.zeros(len(t))
    out = []
    for k in range(s.n_units):
        top_fill, top_unit = cum(f"top_fill_{k}"), cum(f"top_unit_{k}")          # positive: soil to surface
        C, I = -top_fill, -(top_unit - top_fill)
        xin = cum(f"wall_in_{k}") + cum(f"base_in_{k}") if s.features else zero
        xout = cum(f"wall_out_{k}") + cum(f"base_out_{k}") if s.features else zero
        passed = cum(f"pass_{k + 1}") if k < s.n_units - 1 else cum("outlet")
        series = dict(C=C, I=I, CI=C + I, Xin=xin, F=C + xin, Xout=xout, Xnet=xout - xin, passed_on=passed)
        q = {f"{key}@{tag}": float(v[i]) for key, v in series.items() for tag, i in at.items()}
        if s.features:
            sf = L * sp.FILL["theta_s"] * o[f"sat_fill_{k}"]                     # the fill's pore water, the start included
            p = 0.5 * (o[f"psi_a_{k}"] + o[f"psi_b_{k}"])
            psi = (p - sp.PATM) / (sp.RHO * sp.G) + sp.psi_half(s)
            q.update(Sf_max=float(sf.max()), psi_b_max=float(psi[1:].max()),
                     t95=chain_read.first_time(t / 86400.0, sf, chain_read.S_TARGET))
        out.append(q)
    return out


def end_readings(o, ref_final_L):
    t = o["time"]
    return chain_read.end_quantities(t[1:] / 86400.0, o["outlet"][1:] / sp.NM, np.diff(t) / 86400.0, PHASE_ENDS,
                                     ref_final_L)


def site_totals(o):
    change = lambda name: float((o[name][-1] - o[name][0]) / sp.NM * L)          # noqa: E731
    return dict(rain_L=float(o["rain"].sum() * L), Q_L=float(o["outlet"].sum() / sp.NM * L), dW_L=change("wc_total"),
                dSurf_L=change("swc_total"))


def inhouse_start_water_m3(s):
    """The in-house start on the same unit mesh, pore water and specific storage, built as strip9.run builds it."""
    import case
    from model import Model
    from strip9 import StripMesh
    sm = StripMesh(case.make_mesh(f"F{s.level}"), s.n_units)
    model = Model(sm, s.soil, s.features, "inhouse", 5e-4, slope=sp.S, sheet_slope=sp.S)
    u0 = case.initial_state(model, 9.0 - s.n_units, sp.Z_TABLE)
    pore, ss = model.storage(u0[:model.nc])
    return float(pore.sum() + ss.sum())


def gates(s, o, start_m3, done):
    t = o["time"]
    water, surf = o["wc_total"] / sp.NM, o["swc_total"] / sp.NM
    rain, want = float(o["rain"].sum()), sp.rain_total_m3(s)
    imbalance = rain - float(o["outlet"].sum()) / sp.NM - (water[-1] - water[0]) - (surf[-1] - surf[0])
    rel = (water[0] - start_m3) / start_m3
    rc, capped = (None, None) if done is None else (done.get("rc"), done.get("capped"))
    return dict(
        completed=dict(ok=bool(rc == 0 and capped is False and abs(t[-1] - sp.T_END) <= 1e-3), rc=rc, capped=capped,
                       last_t_s=float(t[-1])),
        start_water=dict(ok=bool(abs(rel) <= START_REL), ats_L=float(L * water[0]), inhouse_L=float(L * start_m3),
                         relative=float(rel), mark=START_REL),
        start_surface_water=dict(ok=bool(abs(surf[0]) <= START_SURF_M3), m3=float(surf[0]), mark=START_SURF_M3),
        rain=dict(ok=bool(abs(rain - want) <= RAIN_REL * want), L=L * rain, want_L=L * want, mark=RAIN_REL),
        books=dict(ok=bool(abs(imbalance) <= BOOKS_REL * rain), imbalance_L=float(L * imbalance),
                   of_rain=float(imbalance / rain) if rain else None, mark=BOOKS_REL),
        series=series_gate(s, o))


def series_gate(s, o):
    """Every column finite at every row, time strictly increasing, every count column at its value at every row. It names
    columns and counts rows; it holds no value of an observation."""
    nonfinite = {n: ~np.isfinite(v) for n, v in o.items()}
    rows = int(np.logical_or.reduce(list(nonfinite.values())).sum())
    back = int((~(np.diff(o["time"]) > 0)).sum())
    wrong = {}
    for n, v in sp.expected_counts(s).items():
        k = int((~(np.abs(o[n] - v) < 0.5)).sum())
        if k:
            wrong[n] = [k, v]                                                    # [rows that are wrong, the count wanted]
    return dict(ok=not (rows or back or wrong), rows=len(o["time"]), columns=len(o),
                not_finite=[n for n, m in nonfinite.items() if m.any()], not_finite_rows=rows, time_not_increasing=back,
                wrong_counts=wrong, counts=len(sp.expected_counts(s)))


def readings_gate(s, ats):
    """Every registered reading of one ATS run. None is a reading only for a crossing time: "not reached"."""
    unit = [f"{k}@{p}" for k in UNIT_FLUXES for p in PHASE_ENDS] + list(FILL_KEYS if s.features else ())
    groups = [("site", ats["site"], SITE_KEYS), ("end", ats["end"], END_KEYS)]
    groups += [(f"unit {k}", u, unit) for k, u in enumerate(ats["units"])]
    missing = [f"unit {k}" for k in range(len(ats["units"]), s.n_units)]
    not_finite, not_reached, number = [], [], 0
    for where, have, want in groups:
        for key in want:
            name = f"{where} {key}"
            if key not in have:
                missing.append(name)
                continue
            number += 1
            if have[key] is None and key in chain_read.TIMES:
                not_reached.append(name)
            elif have[key] is None or not np.isfinite(have[key]):
                not_finite.append(name)
    return dict(ok=not (missing or not_finite), number=number, missing=missing, not_finite=not_finite,
                not_reached=not_reached)


def residuals(s, o):
    """Reported, not gated: the exchange against the soil's storage change, and each fill's balance [L]."""
    total = lambda name: float(o[name].sum() / sp.NM * L)                        # noqa: E731
    change = lambda name: float((o[name][-1] - o[name][0]) / sp.NM * L)          # noqa: E731
    exch = -sum(total(f"top_unit_{k}") for k in range(s.n_units))
    out = dict(exchange_minus_storage_L=exch - change("wc_total"))
    if s.features:
        out["fill_balance_L"] = [-total(f"top_fill_{k}") + total(f"wall_in_{k}") + total(f"base_in_{k}")
                                 - total(f"wall_out_{k}") - total(f"base_out_{k}") - change(f"wc_fill_{k}")
                                 for k in range(s.n_units)]
    return out


def confirmations(s, o):
    """The reviewer's 1 and 2: the surface area and slope ATS uses, and that the outlet's flux is the normal-depth flux of
    its depth (S_eff = (q n / h^(5/3))^2), not the critical flux."""
    rate = sp.rain_table(s)[1][0]
    q, h = o["qrate_out"] / sp.NM, o["h_out"]
    wet = h > 1e-4
    eff = (q[wet] * sp.N_MAN / h[wet] ** (5.0 / 3.0)) ** 2
    some = bool(wet.any())
    return dict(area_from_rain_m2=float(o["rain"].sum() / (rate * sp.T_STORM)), area_surf_m2=float(o["area_surf"][-1]),
                projected_m2=sp.C * s.n_units, along_slope_m2=float(s.n_units),
                slope_magnitude={k: float(o[f"slope_{k}"][-1]) for k in ("mean", "min", "max")},
                tan_theta=sp.S / sp.C, sin_theta=sp.S,
                slope_from_flux=dict(rows=int(wet.sum()), median=float(np.median(eff)) if some else None,
                                     min=float(eff.min()) if some else None, max=float(eff.max()) if some else None),
                froude_median=float(np.median(q[wet] / (np.sqrt(sp.G) * h[wet] ** 1.5))) if some else None)


def cost(o, run_dir, done):
    dt = np.diff(o["time"])
    log = os.path.join(run_dir, "run.log")
    text = open(log, errors="replace").read() if os.path.exists(log) else ""
    calls = [float(c) for c in re.findall(r"^4a: advance step\s+\S+ \(([\d.eE+]+)\)", text, re.M)]
    return dict(wall_s=None if done is None else done.get("wall_s"), accepted=len(dt),
                advance_calls=int(round(max(calls))) if calls else None,
                failure_lines=sum(1 for x in text.splitlines() if "Solve failed" in x or "not admissible" in x),
                dt_s=dict(min=float(dt.min()), median=float(np.median(dt)), max=float(dt.max())) if len(dt) else None)


def load_comparator(path, s):
    """An in-house strip archive of the same case (its unit mesh may differ; it is reported)."""
    st = json.load(open(os.path.join(path, "settings.json")))
    want = dict(soil=s.soil, n_units=s.n_units, slope=sp.S, sheet_slope=sp.S, features=s.features,
                x0=9.0 - s.n_units, z_table=sp.Z_TABLE, phases=[list(p) for p in sp.STORM])
    wrong = {k: (st.get(k), v) for k, v in want.items() if st.get(k) != v}
    if wrong:
        raise ValueError(f"{path} is another case: {wrong}")
    return dict(settings=st, summary=json.load(open(os.path.join(path, "summary.json"))))


def _minus(a, b):
    return None if a is None or b is None else a - b


def _sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def report(run_dir, comparator=None):
    s = sp.Spec.from_dict(json.load(open(os.path.join(run_dir, "spec.json"))))
    o = load_obs(os.path.join(run_dir, "obs.dat"))
    dpath = os.path.join(run_dir, "done.json")
    done = json.load(open(dpath)) if os.path.exists(dpath) else None
    g = gates(s, o, inhouse_start_water_m3(s), done)
    files = {n: _sha(os.path.join(run_dir, n)) for n in ("obs.dat", "spec.json", "done.json", "run.log")
             if os.path.exists(os.path.join(run_dir, n))}
    files.update({n: _sha(os.path.join(HERE, n)) for n in ("read_case.py", "spec.py")})
    files["chain_read.py"] = _sha(os.path.join(UNIT2D, "chain_read.py"))
    out = dict(mode="smoke" if comparator is None else "full", run=os.path.abspath(run_dir), spec=s.to_dict(),
               cost=cost(o, run_dir, done), gates=g, all_gates_ok=None,
               residuals=residuals(s, o), confirmations=confirmations(s, o), files=files)
    if comparator is not None:
        against(out, s, o, comparator)
    out["all_gates_ok"] = all(v["ok"] for v in g.values())
    return out


def against(out, s, o, comparator):
    """Adds the readings gate, and, if the run has its reading times, its readings, the comparator's and the differences."""
    c = load_comparator(comparator, s)
    ref_final = c["summary"]["site"]["Q_L"]
    out["files"].update({f"comparator/{n}": _sha(os.path.join(comparator, n))
                         for n in ("settings.json", "summary.json", "series.npz")})
    try:
        ats = dict(site=site_totals(o), units=unit_readings(s, o), end=end_readings(o, ref_final))
    except NoReadingRow as e:
        out["gates"]["readings"] = dict(ok=False, error=str(e))
        return
    out["gates"]["readings"] = readings_gate(s, ats)
    ref = dict(dir=os.path.abspath(comparator), unit_mesh=c["settings"].get("unit_mesh"),
               site={k: c["summary"]["site"][k] for k in SITE_KEYS},
               units=chain_read.strip_quantities(comparator), end=chain_read.strip_end(comparator, ref_final))
    both = lambda a, b: {k: _minus(a[k], b[k]) for k in a}                       # noqa: E731
    out.update(ats=ats, comparator=ref, differences=dict(
        site=both(ats["site"], ref["site"]), end=both(ats["end"], ref["end"]),
        units=[both(a, b) for a, b in zip(ats["units"], ref["units"], strict=True)]))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("run")
    ap.add_argument("out")
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--smoke", action="store_true")
    mode.add_argument("--comparator")
    a = ap.parse_args(argv)
    if os.path.exists(a.out):
        raise SystemExit(f"{a.out} is there already")
    r = report(a.run, a.comparator)
    with open(a.out, "x") as f:
        json.dump(r, f, indent=1)
    print(f"{a.out}: gates {'all pass' if r['all_gates_ok'] else 'FAILED: ' + ', '.join(k for k, v in r['gates'].items() if not v['ok'])}")


if __name__ == "__main__":
    main()
