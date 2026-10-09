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


def closure_meter(dS, Q, F, src=None, eps_abs=EPS_ABS, eps_rel=EPS_REL):
    """dS, Q, F[, src]: (chunks, parts) volumes [m^3]. Returns the per-entry e and g, the run totals and the criterion."""
    dS, Q, F = (np.atleast_2d(np.asarray(a, float)) for a in (dS, Q, F))
    S = np.zeros_like(dS) if src is None else np.atleast_2d(np.asarray(src, float))
    e = dS - (Q - F + S)
    g = np.abs(Q) + np.abs(F) + np.abs(S)
    E, G = float(np.abs(e).sum()), float(g.sum())
    rel = np.where(g > 0.0, np.abs(e) / np.where(g > 0.0, g, 1.0), 0.0)
    bound = float(eps_abs) + float(eps_rel) * G
    return dict(e=e, g=g, E=E, E_net=float(e.sum()), G=G, max_abs=float(np.abs(e).max()) if e.size else 0.0,
                max_rel=float(rel.max()) if rel.size else 0.0, eps_abs=float(eps_abs), eps_rel=float(eps_rel), bound=bound,
                passes=bool(E <= bound), per_part_E=np.abs(e).sum(axis=0), per_part_G=g.sum(axis=0))


def segment_terms(z):
    """Segment resolution from an archived coupled series (rows = chunk boundaries, row 0 the start): dS = seg_dS_sub,
    Q = (seg_wet + seg_dry) dt, F = seg_far dt, per chunk (the parts of a segment summed)."""
    dt = np.diff(np.asarray(z["times"], float))[:, None]
    dS = np.asarray(z["seg_dS_sub"], float)[1:]
    Q = (np.asarray(z["seg_wet"], float)[1:] + np.asarray(z["seg_dry"], float)[1:]) * dt
    F = np.asarray(z["seg_far"], float)[1:] * dt
    return dS, Q, F
