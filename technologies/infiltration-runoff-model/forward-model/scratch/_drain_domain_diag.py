"""Quick check: does the DRAINING domain (Darcian base GHB) unlock the feature effect that the CLOSED
box strangles (local soil saturates -> feature overflows)? loam/large, all 4 configs, closed vs draining."""
import sys

import numpy as np

sys.path.insert(0, "scratch")
from seq_feature_matrix import build, STORMS, RECESS  # noqa: E402

storm = STORMS["large"]; rain, dur = storm["rain"], storm["dur"]; t_end = dur + RECESS


def march(prob):
    prob._ensure_built()
    rain_c = prob._rain_c; ta = prob._top_area; R = rain * ta * dur
    t, dt, ns = 0.0, dur / 40.0, 0
    while t < t_end - 1e-12 and ns < 4000:
        h = min(dt, t_end - t)
        if t < dur - 1e-12 and t + h > dur:
            h = dur - t
        rain_c.value = rain if t < dur - 1e-12 else 0.0
        conv, it = prob.step(h)
        if not conv:
            dt *= 0.5
            if dt < 1e-10:
                print("  collapse"); break
            continue
        t += h; ns += 1
        dt = min(dt * 1.4, t_end / 30.0) if it <= 4 else (dt * 0.7 if it >= 12 else dt)
    sw0 = prob._w0
    return dict(routed=prob.cum_outflow / R, infil=(prob.soil_water() - sw0 + prob.cum_drainage) / R,
                mdrain=prob.cum_drainage / R, feed=getattr(prob, "cum_feature_feed", 0.0),
                ovf=getattr(prob, "cum_feature_overflow", 0.0),
                disch=getattr(prob, "cum_feature_discharge", 0.0) / R,
                psimax=float(prob.psi.x.array.max()), bal=abs(prob.balance()), ns=ns)


for domain in ["closed", "draining"]:
    base_ro = None
    for config in ["none", "channel", "tunnel", "both"]:
        prob, _, _ = build("loam", config, domain)
        r = march(prob)
        if config == "none":
            base_ro = r["routed"]
        dro = (r["routed"] - base_ro) * 100 if base_ro is not None else 0.0
        print(f"{domain:9s} {config:8s}: routed={r['routed']:.3f} ({dro:+.1f}pp) infil={r['infil']:.3f} "
              f"matrix_drain={r['mdrain']:.3f} feat_disch={r['disch']:.3f} feed={r['feed']:.2f} "
              f"ovf={r['ovf']:.2f} psimax={r['psimax']:+.2f} |bal|={r['bal']:.0e}", flush=True)
