"""W4b-2n M28 (prereg 2026-10-09 §2.1): the dimensional sub-model closure meter.

Per sub-model part p (a lumped segment's wet or dry model, a drywell slice, a K1 column) and chunk k, from the booked
march, each term a volume [m^3] at the physical weight the coupler books it with:

    e_pk = dS_pk - (Q_pk - F_pk + Src_pk)          the closure error (dS storage change, Q wall exchange into the soil,
    g_pk = |Q_pk| + |F_pk| + |Src_pk|              F far-face outflow, Src the volumetric source; g the chunk-level gross
                                                   turnover, a lower bound on the step-level gross)

Run totals E = sum |e|, E_net = sum e, G = sum g; the criterion E <= eps_abs + eps_rel G (1 mL per run + 1e-8 of the gross).
It replaces the relative |dS - (I_wall - I_far)| / max(|dS|, |I_wall|, 1e-30), which omits the far term and divides
round-off by its floor on an inactive slice."""
import numpy as np

EPS_ABS = 1e-6                                                     # m^3 per run (prereg §2.1)
EPS_REL = 1e-8


def _terms(*arrays):
    out = [np.atleast_2d(np.asarray(a, float)) for a in arrays]
    shape = out[0].shape
    if out[0].ndim != 2 or any(a.shape != shape for a in out):
        raise ValueError(f"closure: the terms must share one (chunks, parts) shape, got {[a.shape for a in out]}")
    if not all(np.isfinite(a).all() for a in out):
        raise ValueError("closure: a non-finite term")
    return out


def closure_meter(dS, Q, F, src=None, eps_abs=EPS_ABS, eps_rel=EPS_REL, allow_empty=False):
    """dS, Q, F[, src]: (chunks, parts) volumes [m^3]. Returns the per-entry e and g, the run totals and the criterion.

    Codex W4b-2n review (2026-10-10) §5, the input contract: the terms share one 2-D shape (no broadcasting), every term
    and both tolerances are finite (the tolerances >= 0), and e, g and the totals stay finite (an overflow raises) -- so
    no invalid input can return `passes`. An inactive part (e = g = 0) passes by construction; an empty series (no
    entry) raises unless `allow_empty`, when it returns E = G = 0 with `n_entries` = 0. Also: the locations (chunk,
    part) of max |e| and of max |e| / g over g > 0 (None when no entry has g > 0), and both maxima per part."""
    dS, Q, F = _terms(dS, Q, F)
    S = np.zeros_like(dS) if src is None else _terms(dS, src)[1]
    for nm, v in (("eps_abs", eps_abs), ("eps_rel", eps_rel)):
        if not (np.isfinite(float(v)) and float(v) >= 0.0):
            raise ValueError(f"closure: {nm} must be finite and >= 0, got {v!r}")
    if dS.size == 0 and not allow_empty:
        raise ValueError("closure: an empty series (pass allow_empty=True to meter it as E = G = 0)")
    with np.errstate(over="ignore", invalid="ignore"):
        e = dS - (Q - F + S)
        g = np.abs(Q) + np.abs(F) + np.abs(S)
        E, G = float(np.abs(e).sum()), float(g.sum())
        bound = float(eps_abs) + float(eps_rel) * G
    if not (np.isfinite(e).all() and np.isfinite(g).all() and np.isfinite([E, G, bound]).all()):
        raise ValueError("closure: a non-finite residual or total (overflow)")
    pos = g > 0.0
    rel = np.where(pos, np.abs(e) / np.where(pos, g, 1.0), 0.0)
    at = lambda a: tuple(int(i) for i in np.unravel_index(int(np.argmax(a)), a.shape))
    return dict(e=e, g=g, E=E, E_net=float(e.sum()), G=G, n_entries=int(e.size),
                max_abs=float(np.abs(e).max()) if e.size else 0.0, max_abs_at=(at(np.abs(e)) if e.size else None),
                max_rel=float(rel.max()) if rel.size else 0.0, max_rel_at=(at(rel) if pos.any() else None),
                eps_abs=float(eps_abs), eps_rel=float(eps_rel), bound=bound, passes=bool(E <= bound),
                per_part_E=np.abs(e).sum(axis=0), per_part_G=g.sum(axis=0),
                per_part_max_abs=(np.abs(e).max(axis=0) if e.shape[0] else np.zeros(e.shape[1])),
                per_part_max_rel=(rel.max(axis=0) if e.shape[0] else np.zeros(e.shape[1])))


def segment_terms(z):
    """Segment resolution from an archived coupled series (rows = chunk boundaries, row 0 the start): dS = seg_dS_sub,
    Q = (seg_wet + seg_dry) dt, F = seg_far dt, per chunk (the parts of a segment summed). The times must be finite and
    strictly increasing, and every series one row per time (Codex W4b-2n review §5)."""
    t = np.asarray(z["times"], float)
    if t.ndim != 1 or not np.isfinite(t).all() or np.any(np.diff(t) <= 0.0):
        raise ValueError("segment_terms: the times must be finite and strictly increasing")
    arr = {k: np.asarray(z[k], float) for k in ("seg_dS_sub", "seg_wet", "seg_dry", "seg_far")}
    shapes = {a.shape for a in arr.values()}
    if len(shapes) != 1 or next(iter(shapes))[0] != t.size:
        raise ValueError(f"segment_terms: one row per time and one shape, got {[a.shape for a in arr.values()]} for {t.size} times")
    dt = np.diff(t)[:, None]
    dS = arr["seg_dS_sub"][1:]
    Q = (arr["seg_wet"][1:] + arr["seg_dry"][1:]) * dt
    F = arr["seg_far"][1:] * dt
    return dS, Q, F
