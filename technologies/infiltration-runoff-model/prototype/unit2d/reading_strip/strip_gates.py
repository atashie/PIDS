"""The strip tool's run gates (registration d4df945 §4, §5): K0 validity, K4 completion, K5 readings, and a run's validity
for §7 rule 6 (K0, K4 and K5 together). Each reads one run's folder (strip9.py's files) and the cap record beside it
(OUT.cap.json, capped_any.py). Every unit is read, 1 to N: no loop has a fixed length.

K0: the strip's balances of 68de303's J0 (verify_chain/compare.h0_strip's rule), with B: the domain (P - Q - B - dW -
d(surface water)) within 0.1 % of the rain; every unit region (the last losing B, its gross inflow with B_in) and every fill
within 0.1 % of the region's rain plus gross inflow. A control has no fill (§5): its meters' "fill" line is the infiltration
over the fill's footprint columns, reported and not read. A run without rain (K1 d, e, g, h) is read absolutely: 1e-3 L/m per
region and fill, N x 1e-3 L/m for the domain. A capped or stalled run has no K0 reading.
K4: completed under the cap (not capped, exit 0, wall under the cap), and no step under 1e-7 d after a failed attempt.
K5: every reading of §4 for every unit and for the end: the reading arrays of every phase end with N values (planes N + 1),
all finite; per unit with features F, C + I, the water passed on and gross X out at every reading time and S_f max, psi_b
max, t95 (null only as t95's "not reached"); a control has no fill readings; the end's outflow at every reading time, its
peak, t10, t50, t90 against the run's own final outflow (chain_gates.required_end_keys's exemption under 0.5 L/m); the site
totals, with the per-unit change of subsurface water."""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import chain_gates as cg  # noqa: E402
import chain_read as cr  # noqa: E402

REL = 1e-3                      # 68de303's J0 (compare.h0_strip): 0.1 % of the denominator
ABS_REGION_L = 1e-3             # d4df945 §5 K0: no-rain runs, per one-metre region and fill [L/m]
DT_FLOOR = 1e-7                 # K4 [d]
UNIT_ARRAYS = ("C", "I", "Xwall_out", "Xwall_in", "Xbase_out", "Xbase_in", "Xnet", "passed_on", "rain", "gross_in", "Xout",
               "Xin", "F", "CI")
PLANE_ARRAYS = ("plane_surf", "plane_sub_pos", "plane_sub_neg")
READING_SCALARS = ("outlet", "t")
READING_OPEN = ("B_out", "B_in")                                 # with the open end only
SITE_SCALARS = ("rain_L", "Q_L", "dW_L", "dSurf_L", "B_out_L", "B_in_L", "B_L")
SITE_FEATURES = ("F_sum_L", "CI_sum_L")
SERIES = ("t", "dt", "outlet_step", "stor", "pond", "B_out", "B_in", "B_out_step", "B_in_step", "dp_step_max", "domain_imb",
          "unit_imb")


def _load(d):
    p = os.path.join(d, "summary.json")
    s = json.load(open(p)) if os.path.exists(p) else None
    st = json.load(open(os.path.join(d, "settings.json"))) if os.path.exists(os.path.join(d, "settings.json")) else None
    c = d.rstrip("/") + ".cap.json"
    cap = json.load(open(c)) if os.path.exists(c) else None
    return s, st, cap


def _finite(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def k0(d):
    s, st, cap = _load(d)
    if s is None or st is None:
        return dict(ok=False, why="no summary or settings")
    if cap is not None and cap.get("capped"):
        return dict(ok=False, why="capped: no K0 reading")
    if s.get("outcome") != "completed":
        return dict(ok=False, why=f"{s.get('outcome')}: no K0 reading")
    n = st["n_units"]
    w = s["worst_imbalance_L"]
    absolute = s["rain_L"] == 0.0
    if absolute:
        lim_u = [ABS_REGION_L] * n
        dom_lim = n * ABS_REGION_L
    else:
        lim_u = [REL * (a + b) for a, b in zip(s["unit_rain_L"], s["unit_gross_in_L"])]
        dom_lim = REL * s["rain_L"]
    fills = st.get("features", True)                                # a control has no fill: its "fill" line is C, not read
    units = []
    for k in range(n):
        uL, fL = w["unit"][k], w["fill"][k]
        u_ok = bool(_finite(uL) and uL <= lim_u[k])
        f_ok = bool(_finite(fL) and fL <= lim_u[k]) if fills else None
        units.append(dict(unit=k + 1, unit_L=uL, fill_L=fL, limit_L=lim_u[k], unit_ok=u_ok, fill_ok=f_ok,
                          ok=bool(u_ok and (f_ok if fills else True))))
    dom_ok = bool(_finite(w["domain"]) and w["domain"] <= dom_lim)
    ok = bool(len(w["unit"]) == n and len(w["fill"]) == n and dom_ok and all(u["ok"] for u in units))
    return dict(ok=ok, absolute=bool(absolute), fills_read=bool(fills), domain_L=w["domain"], domain_limit_L=dom_lim, domain_ok=dom_ok,
                region_limit_L=(ABS_REGION_L if absolute else None), units=units,
                B_L=s.get("B_out_L", 0.0) - s.get("B_in_L", 0.0), rain_L=s["rain_L"])


def k4(d):
    s, st, cap = _load(d)
    if s is None or cap is None:
        return dict(ok=False, why="no summary or no cap record")
    capped = bool(cap.get("capped"))
    under = bool(_finite(cap.get("wall_s")) and cap["wall_s"] < cap.get("cap_s", 0.0))
    floor = s.get("smallest_step_after_failure")
    ok = bool(cg.h5_one(s.get("outcome"), floor, dt_min=DT_FLOOR, capped=capped) and cap.get("returncode") == 0 and under)
    return dict(ok=ok, outcome=s.get("outcome"), capped=capped, returncode=cap.get("returncode"), wall_s=cap.get("wall_s"),
                cap_s=cap.get("cap_s"), smallest_step_after_failure=floor)


def k5(d, site=None):
    """site: the site totals to read in place of the summary's (an archived run of fa1e52a has none in its summary; the
    reader computes them from its files)."""
    s, st, cap = _load(d)
    if s is None or st is None:
        return dict(ok=False, why="no summary or settings", missing=["summary"], nonfinite=[], size=[], units_read=0)
    n, features = st["n_units"], st.get("features", True)
    names = [p[0] for p in st["phases"]]
    missing, nonfinite, size = [], [], []

    def val(label, v, null_ok=False):
        if v is None:
            if not null_ok:
                missing.append(label)
        elif not _finite(v):
            nonfinite.append(label)
    for name in names:
        r = s.get("readings", {}).get(name)
        if r is None:
            missing.append(f"reading {name}")
            continue
        for key in UNIT_ARRAYS + PLANE_ARRAYS:
            a = r.get(key)
            want = n + 1 if key in PLANE_ARRAYS else n
            if not isinstance(a, list) or len(a) != want:
                size.append(f"{name} {key}")
                continue
            for k, v in enumerate(a):
                val(f"{'p' if key in PLANE_ARRAYS else 'u'}{k + (0 if key in PLANE_ARRAYS else 1)} {key}@{cr.tag(name)}", v)
        for key in READING_SCALARS + (READING_OPEN if st.get("open_end_H") is not None else ()):
            val(f"{name} {key}", r.get(key))
    units = s.get("units", [])
    if len(units) != n:
        size.append(f"units: {len(units)} for {n}")
    for k in range(min(len(units), n)):
        if features:
            for key in cg.UNIT_SCALARS:
                if key not in units[k]:
                    missing.append(f"u{k + 1} {key}")
                else:
                    val(f"u{k + 1} {key}", units[k][key], null_ok=(key == "t95"))
        elif units[k]:
            size.append(f"u{k + 1}: a control has fill readings")
    site = s.get("site") if site is None else site
    if site is None:
        missing.append("site totals")
    else:
        for key in SITE_SCALARS + (SITE_FEATURES if features else ()):
            val(f"site {key}", site.get(key))
        du = site.get("dW_unit_L")
        if not isinstance(du, list) or len(du) != n:
            size.append("site dW_unit_L")
        else:
            for k, v in enumerate(du):
                val(f"u{k + 1} dW", v)
    end = {}
    sp = os.path.join(d, "series.npz")
    if not os.path.exists(sp):
        missing.append("series.npz")
    else:
        z = np.load(sp)
        for key in SERIES + (("S_f",) if features else ()):
            if key not in z.files:
                missing.append(f"series {key}")
            elif len(z[key]) != s.get("accepted"):
                size.append(f"series {key}: {len(z[key])} rows for {s.get('accepted')} steps")
        if not missing and not size:
            end = cr.strip_end(d)
            for key in cg.required_end_keys(end, [cr.tag(x) for x in names]):
                val(f"end {key}", end.get(key))
    ok = not (missing or nonfinite or size)
    return dict(ok=bool(ok), control=not features, units_read=min(len(units), n), missing=missing, nonfinite=nonfinite,
                size=size, end={k: v for k, v in end.items()})


def valid(d):
    """§7 rule 6: the run exists and passes K0, K4 and K5."""
    if not os.path.isdir(d):
        return dict(ok=False, why="missing")
    r = dict(k0=k0(d), k4=k4(d), k5=k5(d))
    r["ok"] = bool(r["k0"]["ok"] and r["k4"]["ok"] and r["k5"]["ok"])
    return r
