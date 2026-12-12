"""W4b-3d review finding 6: canonical digests of a chain's outputs, for M52's pinned legacy comparison (no pytest test here)."""
import hashlib
import json

import numpy as np

SER = ("times", "V_seg", "seg_carry", "seg_delivered", "seg_capture", "exchange_rate", "fb_flag", "fb_resid", "fb_iters", "outlet_vol",
       "network_inflow", "pond_sump")


def canon(x):
    """Arrays by dtype, shape and the sha256 of their bytes; floats by repr; mappings by sorted keys; anything else by its type and repr."""
    if isinstance(x, np.ndarray):
        a_ = np.ascontiguousarray(x)
        if a_.dtype == object:
            return ["nd-object", list(a_.shape), [canon(y) for y in a_.ravel().tolist()]]
        return ["nd", str(a_.dtype), list(a_.shape), hashlib.sha256(a_.tobytes()).hexdigest()]
    if isinstance(x, dict):
        return {repr(k_): canon(v) for k_, v in sorted(x.items(), key=lambda kv: repr(kv[0]))}
    if isinstance(x, (list, tuple)):
        return [canon(v) for v in x]
    if isinstance(x, (bool, np.bool_)):
        return bool(x)
    if isinstance(x, (int, np.integer)):
        return int(x)
    if isinstance(x, (float, np.floating)):
        return repr(float(x))
    if x is None or isinstance(x, str):
        return x
    return [type(x).__name__, repr(x)]


def digest(x):
    return hashlib.sha256(json.dumps(canon(x), sort_keys=True).encode()).hexdigest()


def chain_digests(res, iterates, checkpoints, events=None):
    """One chain's digests: each registered series, the evaluation records (discarded ones included), the chunk-start checkpoints, and
    the event stream when given."""
    out = {f"series.{f}": digest(np.asarray(getattr(res, f))) for f in SER}
    out["iterates"] = digest(iterates)
    out["checkpoints"] = digest({int(k_): v for k_, v in checkpoints.items()})
    if events is not None:
        out["events"] = digest(events)
    return out


def m52_digests(fb_extra):
    """The three chains of M52's tests -- the pad chain (_g3c), the RC chain flagged (_rc) and refined with injected capture failures
    (discarded parents) -- under the feedback change fb_extra, as digests."""
    import test_w4b2g_coupler as g
    from test_w4b3c_carry import _g3c, _rc
    from test_w4b3b_coupler import FB
    gg, net0, cfg0 = g._calibrate_g()
    r_c = np.zeros(cfg0.ny)
    for k, rows in enumerate(g.ROWS_SEG["pad"]):
        for j in rows:
            r_c[j] = 2.0 / max(float(gg[k]), 1e-9)
    dt_ = 1 / 48
    inj = lambda t_host, d: (2 * dt_ + 1e-12 < t_host <= 3 * dt_ + 1e-12) and d > 0.75 * dt_   # noqa: E731
    D = {}
    c, res, ev, cks, seen = _g3c(r_c, dict(FB, **fb_extra))
    D["pad"] = chain_digests(res, c.fb_iterates, cks, ev)
    c, res, cks, info = _rc(r_c, dict(on_limit="flag", **fb_extra))
    D["rc_flag"] = chain_digests(res, c.fb_iterates, cks)
    c, res, cks, info = _rc(r_c, dict(on_limit="refine", max_refine=2, **fb_extra), inject=inj)
    D["rc_refine"] = chain_digests(res, c.fb_iterates, cks)
    parents = {r_.get("parent") for r_ in c.fb_iterates if r_.get("parent") is not None}
    D["rc_refine"]["n_discarded_evaluations"] = sum(1 for r_ in c.fb_iterates if r_.get("attempt_id") in parents)
    return D
