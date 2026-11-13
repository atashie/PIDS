"""W4b-2l: the localization of W4b-2u's coupling-led change at C', from the W4b-2u archive (prereg
docs/plans/2026-11-13-W4b-2l-localization-prereg.md, amended §12 on Codex's prereg review). Archive only: no ParFlow run.

The stages (prereg §1, §12-15):
- B: the two test files, then the manifest: the source closure clean in git and its hashes, and the complete read-input inventory found by
  a dry read through the actual reader paths (§12-9).
- G: the binding. W4b-2u's B5 passed; the completed supplement has the frozen hash, is complete, current and without an open audit; its
  producer inventory and directory digests verify; every input of B's inventory is unchanged, none is a symbolic link, and each is checked
  against its historical hash where one exists.
- Z: the identities per arm (Z0-Z3 gate the books; Z4 gates the interpretation "W is the next chunk's capture"; Z5 the applicability).
- L: the localization: the books' differences at the 81 parent boundaries, the supply, storage and arrival-source labels, the increments
  on the constant-rain set, the windows, L_QH at H's fine boundaries, L_HR at the half boundaries (states only), the OBS mapping.
- S: the decision in four fields, the predictions by clause, the carried events and qualifiers, the reconciliation.

Every stage after B verifies B's manifest and git HEAD; every stage after G verifies the hashes of the inputs it reads against G's record.
No stage rewrites a written JSON.

    PARFLOW_DIR=~/parflow/install caffeinate -s -i .venv/bin/python parflow/cases/w4b2l.py --stage B|G|Z|L|S
"""
import argparse
import builtins
import hashlib
import json
import os
import sys
import time
import traceback
from collections import Counter

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "network")))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))

import w4b2u as u                                                  # noqa: E402
import w4b2h as h                                                  # noqa: E402
import w4b1dd_diag as dd                                           # noqa: E402

PREREG = "docs/plans/2026-11-13-W4b-2l-localization-prereg.md"
OUT = os.path.expanduser("~/parflow-runs/w4b2l")
SRC = u.OUT
ARMS = ("Cid", "H", "Rh", "Q", "QK", "QT")
M_ARM = dict(Cid=1, H=2, Rh=1, Q=4, QK=4, QT=4)
COMPARISONS = dict(L_HC=("H", "Cid"), L_HR=("H", "Rh"), L_RC=("Rh", "Cid"), L_QH=("Q", "H"), L_QC=("Q", "Cid"), L_KQ=("QK", "Q"),
                   L_TQ=("QT", "Q"))
LABELLED = ("L_HC", "L_HR", "L_RC", "L_QH", "L_QC")                # L_KQ, L_TQ: reported, never labelled
N_ROWS, N_LINKS, N_PARENT = 19, 18, 80
B_F = (2.0 / 9.0) * 1e-3                                           # §12-8: the exact floors, m³ (2/9 L and 0.1/9 L)
B_R = (0.1 / 9.0) * 1e-3
TOL_CHUNK, TOL_CUM, TOL_REC, TOL_T = 1e-12, 1e-10, 2e-10, 1e-12
WINDOWS = dict(W_32=(32, 33), W_A=(62, 65), W_B=(68, 71), W_C=(73, 76))
S_SET = [p_ for p_ in range(1, 73) if p_ not in (32, 33) and not 62 <= p_ <= 65 and not 68 <= p_ <= 71]   # the constant-rain set (§12-2)
PEAK_ROWS = dict(L_HC=[(44, 18), (48, 18)], L_QH=[(74, 8)])      # §12-10: the named peak rows
OUTLET_PEAK = dict(L_QH=60)
MIN_READ = 10
SUPPLEMENT_SHA = "19ebf8ae3be4ca4bc1d327c4923ea68d3547f7876c08b8af4320f8a24c7c41cf"   # §12-9: W4b2u_review.json, frozen
STAGE_JSON = dict(B="W4b2l_B2", G="W4b2l_G2", Z="W4b2l_Z2", L="W4b2l_L", S="W4b2l_summary")   # §11-2: attempt 2 (W4b2l_B, _G, _Z historical)
TESTS = ("tests/test_w4b2l.py", "tests/test_w4b2u.py")
TEST_HELPERS = ("network/tests/test_w4b_extensions.py", "network/tests/test_w4b2i.py")
ADD_FIELDS = ("net_top_in", "source_in", "dS", "dPond", "overland_out", "resid", "source_booked", "deviation_in", "dS_ss", "resid_ss")
LITRE = 1000.0
CONFIG = None                                                      # the tests set a toy configuration; None: the W4b-2u run's
OBS_FN = None                                                      # the tests set a fixture; None: W4b-2u's own comparison path
_REAL = None
_NOTED = None


# ==== configuration and the read registry =================================================================================================
def real_config():
    """The W4b-2u run's geometry (the RC chain, one sump cell per segment), K_fo's parent lengths, and the host storage with specific
    storage (§12-5 Z3')."""
    global _REAL
    if _REAL is None:
        import w4b2 as w2
        import w4b2c as c2
        import w4b2r as r2
        from pids_network.sidecar import parflow_host as ph
        _psi, cfg, _S, _kw = w2.v4_kw("loam", "dry", c2._win("fo")["kind"], "L1")
        tw = u._twin_side()

        def storage_fn(h0, h1):
            return float(ph.storage_of(cfg, np.asarray(h1["satur"], float)) - ph.storage_of(cfg, np.asarray(h0["satur"], float))
                         + ph.specific_storage_change(cfg, h0["press"], h0["satur"], h1["press"], h1["satur"]))
        _REAL = dict(area=float(cfg.area), sump_cells=[tuple(int(x) for x in c_) for c_ in cfg.sump_cells], durs=[float(x) for x in tw["durs"]],
                     storage_fn=storage_fn, nsub=dict(u.NSUB), n_f=float(tw["n_f"]), seg_w=float(r2.SEG_W), seg_l=float(r2.SEG_L))
    return _REAL


def config():
    return CONFIG if CONFIG is not None else real_config()


def _note(p_):
    if _NOTED is not None:
        _NOTED.add(os.path.abspath(p_))


def _sha(p_):
    hh = hashlib.sha256()
    with open(p_, "rb") as f_:
        for blk in iter(lambda: f_.read(1 << 20), b""):
            hh.update(blk)
    return hh.hexdigest()


def _hashes(paths):
    return {p_: (_sha(p_) if os.path.isfile(p_) else None) for p_ in sorted(paths)}


class _Reads:
    """Records every file the readers open (builtins.open, which np.load and json use, and the paths the readers note themselves)."""

    def __enter__(self):
        global _NOTED
        self.prev, self.real = _NOTED, builtins.open
        _NOTED = set() if self.prev is None else self.prev
        self.seen = _NOTED
        seen, real = self.seen, self.real

        def hook(file, *a, **kw):
            try:
                seen.add(os.path.abspath(os.fspath(file)))
            except TypeError:
                pass
            return real(file, *a, **kw)
        builtins.open = hook
        return self

    def __exit__(self, *exc):
        global _NOTED
        builtins.open = self.real
        _NOTED = self.prev
        return False

    def paths(self, root=None):
        """§11-2: with `root`, only the files under the archive root are inputs (§12-9); a library's own file outside it is not."""
        keep = []
        venv = os.path.join(REPO, ".venv")
        for p_ in self.seen:
            if p_.startswith(REPO + os.sep) or p_.startswith(venv) or p_.startswith(sys.prefix) or p_.startswith("/dev"):
                continue
            if p_.endswith(".py") or "__pycache__" in p_:
                continue
            if root is not None and not p_.startswith(os.path.abspath(root) + os.sep):
                continue
            keep.append(p_)
        return sorted(keep)


# ==== the books of one arm ===============================================================================================================
def _ck(d, j_):
    p_ = os.path.join(d, "checkpoints", f"c{j_ + 1:04d}.npz")
    _note(p_)
    if not os.path.isfile(p_):
        return None
    try:
        return dd.load_ck(p_)
    except Exception:                                              # noqa: BLE001 -- an unreadable checkpoint is missing
        return None


def _rp(rp, r_):
    if rp is None:
        return np.nan
    v_ = rp.get(r_, rp.get(str(r_)))
    return np.nan if v_ is None else float(v_)


def load_arm(d, arm, cfg):
    """§2, §12-3, §12-5: the books of one arm at its fine boundaries j = 0, ..., n, from `coupled.npz`, the rows, the checkpoints and
    `iterates.json` (m³). Missing or unreadable inputs are recorded as problems and leave NaN in the books; they never raise."""
    m = M_ARM[arm]
    A = dict(arm=arm, dir=d, m=m, n_exp=N_PARENT * m, problems=[], ok=False)
    zp = os.path.join(d, "coupled.npz")
    _note(zp)
    if not os.path.isfile(zp):
        A["problems"].append("no coupled.npz")
        return A
    zz = np.load(zp, allow_pickle=True)
    Z = {kk: zz[kk] for kk in zz.files}
    rows = json.loads(str(Z["rows"]))
    t = np.asarray(Z["times"], float)
    n = len(t) - 1
    A.update(Z=Z, rows=rows, t=t, n=n, ok=True)
    area, cells = float(cfg["area"]), [tuple(c_) for c_ in cfg["sump_cells"]]
    nan19 = np.full(N_ROWS, np.nan)
    ckt, ckV, Pend, W, ptot, cnt = (np.full(n + 1, np.nan), np.full((n + 1, N_ROWS), np.nan), np.full((n + 1, N_ROWS), np.nan),
                                    np.full((n + 1, N_ROWS), np.nan), np.full(n + 1, np.nan), np.full((n + 1, 3), np.nan))
    stor = np.full(n + 1, np.nan)
    satur_p, h_ref = {}, None
    n_ck = 0
    for j_ in range(n + 1):
        ck = _ck(d, j_)
        if ck is None:
            A["problems"].append(f"checkpoint {j_} missing or unreadable")
            continue
        n_ck += 1
        hs = ck.get("host") or {}
        ckt[j_] = float(ck.get("t", np.nan))
        ckV[j_] = np.asarray(ck.get("V", nan19), float)
        Pend[j_] = [_rp(ck.get("removed_prev"), r_) for r_ in range(N_ROWS)]
        pond = np.asarray(hs.get("pond"), float) if hs.get("pond") is not None else None
        if pond is not None:
            W[j_] = [pond[c_] * area for c_ in cells[:N_ROWS]]
            ptot[j_] = float(pond.sum()) * area
        cnt[j_] = [float(hs.get(kk, np.nan)) for kk in ("source_total", "source_booked", "runoff_out")]
        if j_ == 1:
            h_ref = hs
        if j_ >= 1 and h_ref is not None and hs.get("satur") is not None:
            try:
                stor[j_] = cfg["storage_fn"](h_ref, hs)
            except Exception as err:                               # noqa: BLE001 -- recorded: the storage state is unread
                A["problems"].append(f"storage at {j_}: {err!r}")
        if j_ % m == 0:
            satur_p[j_ // m] = None if hs.get("satur") is None else np.asarray(hs["satur"], float)
    import glob as _g
    A["n_ck_files"] = len(_g.glob(os.path.join(d, "checkpoints", "c*.npz")))
    A.update(n_ck=n_ck, ckt=ckt, ckV=ckV, Pend=Pend, W=W, ptot=ptot, counters=cnt, stor=stor, satur_p=satur_p)
    dt = np.diff(t)
    V = np.asarray(Z["V_seg"], float)
    ex = (np.asarray(Z["seg_wet"], float) + np.asarray(Z["seg_dry"], float))[1:] * dt[:, None] if n else np.zeros((0, N_ROWS))
    lk = np.asarray(Z["link_vol"], float)[1:]
    ot = np.asarray(Z["outlet_vol"], float)[1:]
    z0 = lambda a_: np.concatenate([np.zeros((1,) + a_.shape[1:]), np.cumsum(a_, axis=0)])    # noqa: E731 -- prefix at the boundaries
    Cap = np.concatenate([np.zeros((1, N_ROWS)), np.cumsum(Pend[1:], axis=0)])
    Del = np.concatenate([np.zeros((1, N_ROWS)), np.cumsum(Pend[:-1], axis=0)])
    Ex, Lk, Out = z0(ex), z0(lk), z0(ot)
    Lnet = np.zeros((n + 1, N_ROWS))
    Lnet[:, 1:] += Lk
    Lnet[:, :-1] -= Lk
    f_ = lambda key: np.array([float(r_.get(key, np.nan)) for r_ in rows])                   # noqa: E731
    hb = dict(Rain=z0(f_("net_top_in") - f_("deviation_in")), Cap_h=z0(-f_("deviation_in")), X=z0(f_("source_in")), B=z0(f_("source_booked")),
              S=z0(f_("dS") + f_("dS_ss")), P=z0(f_("dPond")), R=z0(f_("overland_out")), Res=z0(f_("resid_ss")), Resabs=z0(np.abs(f_("resid_ss"))),
              SS=z0(f_("dS_sump_soil")))
    hb["Sh"] = hb["Cap_h"] - Cap.sum(axis=1)
    A.update(V=V, dt=dt, ex=ex, lk=lk, ot=ot, Cap=Cap, Del=Del, Ex=Ex, Lnet=Lnet, Out=Out, host=hb)
    A["pieces"] = json.loads(str(Z["piece_rows"])) if "piece_rows" in Z else None
    ip = os.path.join(d, "iterates.json")
    _note(ip)
    try:
        with open(ip) as f2:
            A["iterates"] = [r_ for r_ in json.load(f2).get("records", []) if r_.get("retained")]
    except Exception as err:                                       # noqa: BLE001 -- recorded: Z4 unread
        A["iterates"] = None
        A["problems"].append(f"iterates: {err!r}")
    return A


def _mx(a_):
    a_ = np.asarray(a_, float)
    if a_.size == 0:
        return 0.0
    return float(np.max(np.abs(a_))) if np.all(np.isfinite(a_)) else float("nan")


def _g(err, tol):
    return dict(pass_=bool(np.isfinite(err) and err <= tol), max=float(err), tol=tol)


def z_arm(A, cfg):
    """§3, §12-3 to §12-6: the identity gates of one arm. Z0-Z3 (and R_h's pieces) gate the books; Z4 gates the interpretation; Z5 the
    applicability."""
    arm = A["arm"]
    if not A.get("ok"):
        g_ = {kk: dict(pass_=False, why=A["problems"][:3]) for kk in ("Z0", "Z0p", "Z0pp", "Z1", "Z1p", "Z2", "Z3", "Z3p")}
        return dict(arm=arm, n=None, pass_=False, gates=g_, z4=dict(pass_=False, sh_max=None, why=["no archive"]), z5=dict(pass_=False),
                    why=list(A["problems"]))
    n, m, t, Z, rows = A["n"], A["m"], A["t"], A["Z"], A["rows"]
    why = list(A["problems"])
    # Z0, the indices
    pt = np.concatenate([[0.0], np.cumsum(cfg["durs"])])
    z0 = max(_mx(A["ckt"] - t), _mx(t[::m][:len(pt)] - pt[:len(t[::m])]) if len(t[::m]) == len(pt) else float("nan"))
    gates = dict(Z0=_g(z0, TOL_T))
    # Z0', the inventory
    inv = []
    if n != A["n_exp"]:
        inv.append(f"{n} chunks, expected {A['n_exp']}")
    if len(rows) != n:
        inv.append(f"{len(rows)} rows for {n} chunks")
    if A["n_ck"] != n + 1 or A["n_ck_files"] != n + 1:
        inv.append(f"{A['n_ck']} readable checkpoints, {A['n_ck_files']} files, expected {n + 1}")
    shp = dict(V_seg=(n + 1, N_ROWS), seg_wet=(n + 1, N_ROWS), seg_dry=(n + 1, N_ROWS), return_seg=(n + 1, N_ROWS), link_vol=(n + 1, N_LINKS),
               network_inflow=(n + 1,), exchange_rate=(n + 1,), outlet_vol=(n + 1,), spill=(n + 1,), pond_sump=(n + 1,), network_full=(n + 1,))
    for kk, s_ in shp.items():
        if kk not in Z:
            inv.append(f"{kk} missing")
        elif tuple(np.shape(Z[kk])) != s_:
            inv.append(f"{kk} shape {np.shape(Z[kk])}")
        elif Z[kk].dtype != bool and not np.all(np.isfinite(np.asarray(Z[kk], float))):
            inv.append(f"{kk} not finite")
    if [r_.get("chunk") for r_ in rows] != list(range(len(rows))):
        inv.append("the rows' chunk indices are not 0..n-1 in order")
    for r_ in rows:
        bad = [kk for kk in ADD_FIELDS if not np.isfinite(float(r_.get(kk, np.nan)))]
        if bad:
            inv.append(f"row {r_.get('chunk')}: {bad[:3]} not finite")
            break
    for nm in ("ckV", "Pend", "W", "ptot"):
        if not np.all(np.isfinite(A[nm])):
            inv.append(f"{nm} not finite at {int(np.argwhere(~np.isfinite(np.asarray(A[nm]).reshape(n + 1, -1)))[0][0])}")
    if arm == "Rh":
        prs = A["pieces"]
        ids = [(int(x["chunk"]), int(x["piece"])) for x in (prs or [])]
        if not prs or len(ids) != len(set(ids)) or set(ids) != {(k_, p_) for k_ in range(n) for p_ in (0, 1)}:
            inv.append("R_h's piece identities are not unique and complete")
    gates["Z0p"] = dict(pass_=not inv, why=inv)
    # Z0'', the initial state
    gates["Z0pp"] = _g(max(_mx(A["V"][0]), _mx(A["Pend"][0]), _mx(A["W"][0]), abs(float(A["ptot"][0])) if np.isfinite(A["ptot"][0]) else float("nan")),
                       TOL_CHUNK)
    # Z1, the network identity per chunk and row, cumulative; the delivered rows against network_inflow
    V = A["V"]
    lin = np.zeros((n, N_ROWS)); lin[:, 1:] = A["lk"]
    lout = np.zeros((n, N_ROWS)); lout[:, :-1] = A["lk"]
    ol = np.zeros((n, N_ROWS)); ol[:, -1] = A["ot"]
    chunk = (V[1:] - V[:-1]) - (A["Pend"][:-1] - A["ex"] + lin - lout - ol)
    cum = (V - V[0]) - (A["Del"] - A["Ex"] + A["Lnet"] - np.outer(A["Out"], np.eye(N_ROWS)[-1]))
    dl = A["Pend"][:-1].sum(axis=1) - np.asarray(Z["network_inflow"], float)[1:]
    gates["Z1"] = dict(pass_=bool(_g(_mx(chunk), TOL_CHUNK)["pass_"] and _g(_mx(cum), TOL_CUM)["pass_"] and _g(_mx(dl), TOL_CHUNK)["pass_"]),
                       chunk=_mx(chunk), cum=_mx(cum), inflow=_mx(dl))
    # Z1', the checkpoint against the coupled series
    gates["Z1p"] = dict(pass_=bool(_g(_mx(A["ckV"] - V), TOL_CHUNK)["pass_"] and _g(_mx(A["W"].sum(axis=1) - np.asarray(Z["pond_sump"], float)), TOL_CHUNK)["pass_"]),
                        V=_mx(A["ckV"] - V), W=_mx(A["W"].sum(axis=1) - np.asarray(Z["pond_sump"], float)))
    # Z2, the host's booking; Z3, the host
    fr = lambda rs, kk: np.array([float(r_.get(kk, np.nan)) for r_ in rs])                  # noqa: E731

    def z2z3(rs):
        z2 = _mx(fr(rs, "source_booked") - fr(rs, "source_in") - fr(rs, "deviation_in"))
        ident = _mx(fr(rs, "resid") - (fr(rs, "net_top_in") + fr(rs, "source_in") - fr(rs, "dS") - fr(rs, "dPond") - fr(rs, "overland_out")))
        ss = _mx(fr(rs, "resid_ss") - (fr(rs, "resid") - fr(rs, "dS_ss")))
        return z2, max(ident, ss)
    z2, z3i = z2z3(rows)
    gates["Z2"] = _g(z2, TOL_CHUNK)
    exq = _mx(fr(rows, "source_in") - np.asarray(Z["exchange_rate"], float)[1:] * A["dt"])
    pp = _mx(A["host"]["P"] - (A["ptot"] - A["ptot"][0]))
    gates["Z3"] = dict(pass_=bool(exq <= TOL_CHUNK and z3i <= TOL_CHUNK and pp <= TOL_CUM), exchange=exq, row_identity=z3i, pond=pp)
    # Z3', the prefixes against the states (from boundary 1: the checkpoint at t = 0 has no saturation)
    hb, c_ = A["host"], A["counters"]
    sp = _mx(((hb["S"] - hb["S"][1]) - A["stor"])[1:]) if n >= 1 else 0.0
    cx = max(_mx(hb["X"] - (c_[:, 0] - c_[0, 0])), _mx(hb["B"] - (c_[:, 1] - c_[0, 1])), _mx(hb["R"] - (c_[:, 2] - c_[0, 2])))
    gates["Z3p"] = dict(pass_=bool(sp <= TOL_CUM and cx <= TOL_CUM), storage=sp, counters=cx)
    if arm == "Rh":
        prs = A["pieces"] or []
        agg = 0.0
        byk = {}
        for x in prs:
            byk.setdefault(int(x["chunk"]), []).append(x)
        for k_, r_ in enumerate(rows):
            ps = byk.get(k_) or []
            if len(ps) != 2:
                agg = float("nan")
                break
            agg = max(agg, max(abs(float(r_[kk]) - sum(float(p_[kk]) for p_ in ps)) for kk in ADD_FIELDS))
        pz2, pz3 = z2z3(prs) if prs else (float("nan"), float("nan"))
        gates["pieces"] = dict(pass_=bool(np.isfinite(agg) and agg <= TOL_CHUNK and pz2 <= TOL_CHUNK and pz3 <= TOL_CHUNK), aggregate=agg,
                               Z2=pz2, Z3=pz3)
    pass_ = all(g_["pass_"] for g_ in gates.values())
    # Z4, the drain law (an interpretation gate)
    it = A["iterates"]
    z4w = []
    if it is None:
        z4w.append("no iterates")
        cov = False
    else:
        hk = {int(r_["k"]): r_.get("host") for r_ in it if r_.get("host") is not None}
        cov = set(hk) == set(range(n))
        if not cov:
            z4w.append(f"the retained iterates cover {len(hk)} of {n} chunks")
        if any(int((hk[k_] or {}).get("scale_index", 0)) != 0 for k_ in hk):
            z4w.append("a drain-policy scale index above 0")
        if any(any(bool(b_) for b_ in ((hk[k_] or {}).get("cap_bound") or [])) for k_ in hk):
            z4w.append("a binding capacity cap")
    capW = _mx(A["Pend"][1:] - A["W"][:-1])
    shc = _mx(np.diff(hb["Sh"]))
    if not capW <= TOL_CHUNK:
        z4w.append(f"the capture differs from the sump pond at the chunk's start by {capW:.3g} m³")
    if not shc <= TOL_CHUNK:
        z4w.append(f"a removal-to-capture booking discrepancy of {shc:.3g} m³")
    z4 = dict(pass_=not z4w, why=z4w, capture_vs_W=capW, sh_max=shc)
    # Z5, the applicability
    z5w = []
    if _mx(Z["spill"]) != 0.0:
        z5w.append("a nonzero spill")
    if _mx(Z["return_seg"]) != 0.0:
        z5w.append("a nonzero return")
    if bool(np.any(np.asarray(Z["network_full"], bool))):
        z5w.append("a full network")
    z5 = dict(pass_=not z5w, why=z5w)
    why += [f"{kk}: {g_.get('why') or g_}" for kk, g_ in gates.items() if not g_["pass_"]]
    return dict(arm=arm, n=n, pass_=bool(pass_), gates=gates, z4=z4, z5=z5, why=why[:20])


def pair_check(Ax, Ay):
    """Z3c and the parent times of a comparison's two arms (§12-5)."""
    if not (Ax.get("ok") and Ay.get("ok")):
        return dict(pass_=False, why=["an arm is not read"])
    ix, iy = np.arange(N_PARENT + 1) * Ax["m"], np.arange(N_PARENT + 1) * Ay["m"]
    try:
        rain = _mx(Ax["host"]["Rain"][ix] - Ay["host"]["Rain"][iy])
        tt = _mx(Ax["t"][ix] - Ay["t"][iy])
    except IndexError:
        return dict(pass_=False, why=["the parent boundaries are not all present"])
    return dict(pass_=bool(rain <= TOL_CHUNK and tt <= TOL_T), rain=rain, t=tt)


# ==== the terms and the labels ===========================================================================================================
_TOT = ("V", "Pend", "W", "Cap", "Del", "Ex", "Out", "Rain", "Cap_h", "X", "B", "S", "P", "R", "Res", "Resabs", "Sh", "SS", "ptot")


def book(A, j_):
    hb = A["host"]
    tot = dict(V=float(A["V"][j_].sum()), Pend=float(A["Pend"][j_].sum()), W=float(A["W"][j_].sum()), Cap=float(A["Cap"][j_].sum()),
               Del=float(A["Del"][j_].sum()), Ex=float(A["Ex"][j_].sum()), Out=float(A["Out"][j_]), ptot=float(A["ptot"][j_]),
               **{kk: float(hb[kk][j_]) for kk in ("Rain", "Cap_h", "X", "B", "S", "P", "R", "Res", "Resabs", "Sh", "SS")})
    row = dict(V=A["V"][j_].copy(), Pend=A["Pend"][j_].copy(), W=A["W"][j_].copy(), Cap=A["Cap"][j_].copy(), Del=A["Del"][j_].copy(),
               Ex=A["Ex"][j_].copy(), L=A["Lnet"][j_].copy(), Out=float(A["Out"][j_]))
    return dict(tot=tot, row=row)


def terms(bx, by):
    """§2, §12-1, §12-4: the difference terms X - Y (m³). Under Z5, dV = u + c + e + o exactly; c = aS + aO + aR + aRes + aSh + dRain."""
    d = {kk: bx["tot"][kk] - by["tot"][kk] for kk in _TOT}
    u_ = -(d["Pend"] + d["W"])
    c_ = d["Cap"] + d["W"]
    e_, o_ = -d["Ex"], -d["Out"]
    T = dict(dV=d["V"], u=u_, c=c_, D=u_ + c_, dDel=d["Del"], e=e_, o=o_, dEx=d["Ex"], dOut=d["Out"], uW=-d["W"], uP=-d["Pend"], dPend=d["Pend"],
             dW=d["W"], dCap=d["Cap"], aS=-(d["S"] - d["X"]), aO=-(d["P"] - d["W"]), aR=-d["R"], aRes=-d["Res"], aSh=-d["Sh"], dRain=d["Rain"],
             dSS=d["SS"], dResabs=d["Resabs"])
    T["rec_V"] = T["dV"] - (u_ + c_ + e_ + o_)
    T["rec_D"] = T["D"] - T["dDel"]
    T["rec_c"] = c_ - (T["aS"] + T["aO"] + T["aR"] + T["aRes"] + T["aSh"] + T["dRain"])
    X, Y = bx["row"], by["row"]
    dr = {kk: np.asarray(X[kk], float) - np.asarray(Y[kk], float) for kk in ("V", "Pend", "W", "Cap", "Del", "Ex", "L")}
    ur, cr, lr, er = -(dr["Pend"] + dr["W"]), dr["Cap"] + dr["W"], dr["L"], -dr["Ex"]
    orr = np.zeros(N_ROWS)
    orr[-1] = o_
    T["rows"] = dict(dV=dr["V"], u=ur, c=cr, l=lr, e=er, o=orr, D=ur + cr + lr)
    T["rec_rows"] = _mx(dr["V"] - (ur + cr + lr + er + orr))
    return T


def _dom(parts, ref):
    tot = sum(abs(float(v_)) for v_ in parts.values())
    if not tot > 0:
        return None
    for nm, v_ in parts.items():
        if 3.0 * abs(float(v_)) >= 2.0 * tot and float(v_) * float(ref) > 0:
            return nm
    return None


def supply_label(u_, c_, dV, floor):
    """§4.1, §12-1: the supply label (a split of D = dDel; not a statement about what carries dV)."""
    D = u_ + c_
    if abs(D) < floor and abs(dV) < floor:
        return "below the floor"
    if abs(D) < floor:
        return "supply flat"
    return {"timing": "timing-led", "arrival": "arrival-led"}.get(_dom(dict(timing=u_, arrival=c_), D), "mixed")


def row_supply_label(u_, c_, l_, dV, floor):
    D = u_ + c_ + l_
    if abs(D) < floor and abs(dV) < floor:
        return "below the floor"
    if abs(D) < floor:
        return "supply flat"
    return {"timing": "timing-led", "arrival": "arrival-led", "routing": "routing-led"}.get(_dom(dict(timing=u_, arrival=c_, routing=l_), D), "mixed")


def storage_label(parts, dV, floor):
    """§12-1: what carries dV, over every signed term that participates (timing, arrival, exchange, outlet; rows also routing)."""
    if abs(dV) < floor:
        return "below the floor"
    nm = _dom(parts, dV)
    return f"{nm}-carried" if nm else "mixed"


def storage_consistent(D, dV, floor):
    return bool(float(D) * float(dV) > 0 and abs(float(dV)) >= floor)


def arrival_label(c_, aS, aO, aR, aSh, aRes, floor):
    """§4.3, §12-1, §12-10: where c comes from in the host's balance (read only where |c| >= the floor)."""
    if abs(c_) < floor:
        return None
    if 3.0 * abs(aRes) >= abs(c_):
        return "residual-limited"
    nm = _dom(dict(host_soil=aS, surface=aO, runoff=aR, shortfall=aSh), c_)
    return {"host_soil": "host-soil-led", "surface": "surface-led", "runoff": "runoff-led", "shortfall": "shortfall-led"}.get(nm, "mixed")


def ratios(dV, D, dEx, dOut):
    """§4.4, §12-1: the retained share dV / D (signed) and the loss shares; undefined ratios are null with a reason."""
    s_ = abs(dEx) + abs(dOut)
    return dict(retained=(float(dV) / float(D) if D != 0 else None), retained_why=(None if D != 0 else "D = 0"),
                ex_share=(abs(dEx) / s_ if s_ > 0 else None), out_share=(abs(dOut) / s_ if s_ > 0 else None),
                share_why=(None if s_ > 0 else "no exchange or outlet difference"))


def window_label(T, floor):
    """The labels of an increment (a window's or a parent interval's)."""
    lab = dict(supply=supply_label(T["u"], T["c"], T["dV"], floor),
               storage=storage_label(dict(timing=T["u"], arrival=T["c"], exchange=T.get("e", 0.0), outlet=T.get("o", 0.0)), T["dV"], floor))
    if all(kk in T for kk in ("aS", "aO", "aR", "aSh", "aRes")):
        lab["arrival"] = arrival_label(T["c"], T["aS"], T["aO"], T["aR"], T["aSh"], T["aRes"], floor)
    return lab


def labels_at(T, labelled=True):
    if not labelled:
        return None, None
    lab = dict(supply=supply_label(T["u"], T["c"], T["dV"], B_F),
               storage=storage_label(dict(timing=T["u"], arrival=T["c"], exchange=T["e"], outlet=T["o"]), T["dV"], B_F),
               consistent=storage_consistent(T["D"], T["dV"], B_F),
               arrival=arrival_label(T["c"], T["aS"], T["aO"], T["aR"], T["aSh"], T["aRes"], B_F))
    R_ = T["rows"]
    rl = []
    for r_ in range(N_ROWS):
        parts = dict(timing=R_["u"][r_], arrival=R_["c"][r_], routing=R_["l"][r_], exchange=R_["e"][r_])
        if r_ == N_ROWS - 1:
            parts["outlet"] = R_["o"][r_]
        rl.append(dict(supply=row_supply_label(R_["u"][r_], R_["c"][r_], R_["l"][r_], R_["dV"][r_], B_R),
                       storage=storage_label(parts, R_["dV"][r_], B_R), consistent=storage_consistent(R_["D"][r_], R_["dV"][r_], B_R)))
    return lab, rl


_KEYS = ("dV", "u", "c", "D", "dDel", "e", "o", "dEx", "dOut", "uW", "uP", "dPend", "dW", "dCap", "aS", "aO", "aR", "aRes", "aSh", "dRain",
         "dSS", "dResabs", "rec_V", "rec_D", "rec_c")


def _litres(T):
    return {kk: float(LITRE * T[kk]) for kk in _KEYS}


def _sat(Ax, Ay, p_, cells):
    sx, sy = Ax["satur_p"].get(p_), Ay["satur_p"].get(p_)
    if sx is None or sy is None:
        return None, None
    dS = np.abs(sx - sy)
    return float(dS.max()), float(max(np.max(dS[:, jj, ii]) for jj, ii in cells))


def read_comparison(name, Ax, Ay, zx, zy, pair, cfg):
    """§4, §12-1, §12-2, §12-10: the books' differences X - Y at the 81 parent boundaries (litres in the record), their labels, the
    increments on the constant-rain set, the windows and (L_QH) H's fine boundaries."""
    x, y_ = COMPARISONS[name]
    st = "read"
    for a_, z_ in ((x, zx), (y_, zy)):
        if not z_.get("pass_"):
            bad = [kk for kk, g_ in (z_.get("gates") or {}).items() if not g_.get("pass_")]
            st = f"incomplete (Z: {a_}, {', '.join(bad) or 'not read'})"
            break
    if st == "read" and not pair.get("pass_"):
        st = f"incomplete (Z3c: rain or parent times: {pair})"
    if st == "read":
        bad = [a_ for a_, z_ in ((x, zx), (y_, zy)) if not z_["z5"]["pass_"]]
        if bad:
            st = f"incomplete (applicability: {', '.join(bad)})"
    out = dict(name=name, x=x, y=y_, state=st, labelled=name in LABELLED, z4=bool(zx.get("z4", {}).get("pass_") and zy.get("z4", {}).get("pass_")))
    if st != "read":
        return out
    lab_on = name in LABELLED
    cells = [tuple(c_) for c_ in cfg["sump_cells"]]
    Ts, bnd = {}, []
    for p_ in range(N_PARENT + 1):
        T = terms(book(Ax, p_ * Ax["m"]), book(Ay, p_ * Ay["m"]))
        Ts[p_] = T
        lab, rl = labels_at(T, lab_on)
        sm, ssm = _sat(Ax, Ay, p_, cells)
        bnd.append(dict(p=p_, t=float(Ax["t"][p_ * Ax["m"]]), tot=_litres(T), labels=lab, ratios=ratios(T["dV"], T["D"], T["dEx"], T["dOut"]),
                        rows=dict(values={kk: [float(LITRE * v_) for v_ in T["rows"][kk]] for kk in ("dV", "u", "c", "l", "e", "o", "D")},
                                  labels=rl, rec=float(LITRE * T["rec_rows"])),
                        host=dict(satur_max=sm, satur_sump_max=ssm, sump_soil=float(LITRE * T["dSS"])),
                        inv=dict(x={kk: float(LITRE * book(Ax, p_ * Ax["m"])["tot"][kk]) for kk in ("Pend", "W", "V")},
                                 y={kk: float(LITRE * book(Ay, p_ * Ay["m"])["tot"][kk]) for kk in ("Pend", "W", "V")})))
    out["boundaries"] = bnd
    out["recomposition"] = dict(V=max(abs(Ts[p_]["rec_V"]) for p_ in Ts), D=max(abs(Ts[p_]["rec_D"]) for p_ in Ts),
                                c=max(abs(Ts[p_]["rec_c"]) for p_ in Ts), rows=max(Ts[p_]["rec_rows"] for p_ in Ts))
    out["recomposition"]["pass_"] = bool(all(v_ <= TOL_REC for kk, v_ in out["recomposition"].items() if kk != "pass_"))
    dif = lambda a_, b_: {kk: Ts[a_][kk] - Ts[b_][kk] for kk in ("dV", "u", "c", "D", "e", "o", "aS", "aO", "aR", "aRes", "aSh")}   # noqa: E731
    inc = []
    for p_ in S_SET:
        Ti = dif(p_, p_ - 1)
        inc.append(dict(p=p_, tot={kk: float(LITRE * v_) for kk, v_ in Ti.items()}, labels=(window_label(Ti, B_F) if lab_on else None)))
    out["increments"] = inc
    out["increments_flat_share"] = float(np.mean([abs(x_["tot"]["u"]) < LITRE * B_F and abs(x_["tot"]["c"]) < LITRE * B_F for x_ in inc]))
    wins = {}
    for nm, (a_, b_) in WINDOWS.items():
        traj = [dict(p=bb["p"], tot=bb["tot"], labels=bb["labels"]) for bb in bnd if a_ <= bb["p"] <= b_]
        ext = {kk: max(((abs(tr["tot"][kk]), tr["p"]) for tr in traj), default=(None, None)) for kk in ("dV", "u", "c", "e", "o")}
        Td = dif(b_, a_)
        wins[nm] = dict(entry=dict(x=bnd[a_]["inv"]["x"], y=bnd[a_]["inv"]["y"], **{kk: bnd[a_]["inv"]["x"][kk] - bnd[a_]["inv"]["y"][kk] for kk in ("Pend", "W", "V")}),
                        exit=dict(x=bnd[b_]["inv"]["x"], y=bnd[b_]["inv"]["y"], **{kk: bnd[b_]["inv"]["x"][kk] - bnd[b_]["inv"]["y"][kk] for kk in ("Pend", "W", "V")}),
                        trajectory=traj, extrema={kk: dict(max=v_[0], at=v_[1]) for kk, v_ in ext.items()},
                        increment={kk: float(LITRE * v_) for kk, v_ in Td.items()}, labels=(window_label(Td, B_F) if lab_on else None))
    out["windows"] = wins
    if name == "L_QH":                                             # H's 161 fine boundaries are Q's boundaries 2j
        fine = []
        for j_ in range(Ay["n"] + 1):
            T = terms(book(Ax, 2 * j_), book(Ay, j_))
            fine.append(dict(j=j_, t=float(Ay["t"][j_]), tot={kk: float(LITRE * T[kk]) for kk in ("dV", "u", "c", "D", "e", "o", "rec_V")},
                             labels=dict(supply=supply_label(T["u"], T["c"], T["dV"], B_F),
                                         storage=storage_label(dict(timing=T["u"], arrival=T["c"], exchange=T["e"], outlet=T["o"]), T["dV"], B_F))))
        out["fine"] = fine
    return out


# ==== R_h's half boundaries (§12-6): states and the waiting inventory only =================================================================
def _pond_from_press(path, cells, area):
    from parflow.tools.io import read_pfb
    _note(path)
    P = np.asarray(read_pfb(path), float)
    return np.array([max(float(P[-1][c_]), 0.0) * area for c_ in cells[:N_ROWS]])


def half_boundaries(AH, AR, zH, zR, cfg):
    """H at its fine boundary 2p + 1 against R_h at t_p + d0. On R_h: Pend_1/2 = (1 - a) Pend(p) + a Pend(p+1), Cap_1/2 = Cap(p) +
    a Pend(p+1), Del_1/2 = Del(p) + a Pend(p), W_1/2 from piece 0's output pressure, V from the M43 sample (p, N/2)."""
    why = []
    if not (zH.get("pass_") and zR.get("pass_")):
        return dict(read=False, why=["Z fails on H or R_h"], rows=[])
    if not AR.get("pieces"):
        return dict(read=False, why=["R_h has no piece rows"], rows=[])
    Z = AR["Z"]
    N = int(cfg["nsub"]["Rh"])
    mt, mv, off = np.asarray(Z["m43_t"], float), np.asarray(Z["m43_V"], float), np.asarray(Z["m43_off"], int)
    if len(off) != AR["n"] + 1 or off[-1] != len(mt) or len(mt) != len(mv) or np.any(np.diff(off) != N + 1):
        return dict(read=False, why=[f"m43: {len(mt)} samples, offsets {len(off)}, expected {AR['n']} chunks of {N + 1}"], rows=[])
    cells = [tuple(c_) for c_ in cfg["sump_cells"]]
    area = float(cfg["area"])
    p0 = {int(x["chunk"]): x for x in AR["pieces"] if int(x["piece"]) == 0}
    rows = []
    for p_ in range(N_PARENT):
        units = int(round((AR["t"][p_ + 1] - AR["t"][p_]) / 1e-6))
        d0 = units // 2
        a_ = d0 / units
        Pp, Pn = AR["Pend"][p_].sum(), AR["Pend"][p_ + 1].sum()
        pr = p0.get(p_)
        if pr is None:
            why.append(f"no piece 0 at {p_}")
            continue
        try:
            Wh = _pond_from_press(os.path.join(AR["dir"], f"{pr['name']}.out.press.00001.pfb"), cells, area).sum()
        except Exception as err:                                   # noqa: BLE001 -- recorded: this half is unread
            why.append(f"piece 0 output at {p_}: {err!r}")
            continue
        idx = int(off[p_]) + N // 2
        R_ = dict(Pend=(1 - a_) * Pp + a_ * Pn, W=Wh, Cap=AR["Cap"][p_].sum() + a_ * Pn, Del=AR["Del"][p_].sum() + a_ * Pp, V=float(mv[idx].sum()),
                  X=float(AR["host"]["X"][p_] + float(pr["source_in"])), R=float(AR["host"]["R"][p_] + float(pr["overland_out"])))
        jh = 2 * p_ + 1
        H_ = dict(Pend=float(AH["Pend"][jh].sum()), W=float(AH["W"][jh].sum()), Cap=float(AH["Cap"][jh].sum()), Del=float(AH["Del"][jh].sum()),
                  V=float(AH["V"][jh].sum()), X=float(AH["host"]["X"][jh]), R=float(AH["host"]["R"][jh]))
        rows.append(dict(parent=p_, alpha=a_, R={kk: float(LITRE * v_) for kk, v_ in R_.items()}, H={kk: float(LITRE * v_) for kk, v_ in H_.items()},
                         on_way_R_minus_H=float(LITRE * ((R_["Pend"] + R_["W"]) - (H_["Pend"] + H_["W"]))),
                         check_piece0=abs(-float(pr["deviation_in"]) - a_ * Pn),
                         m43_offset_d=float(mt[idx] - (AR["t"][p_] + d0 * 1e-6)), t_H=float(AH["t"][jh])))
    return dict(read=bool(len(rows) == N_PARENT and not why), why=why[:10], rows=rows,
                check_piece0_max=max((x["check_piece0"] for x in rows), default=None))


# ==== the OBS mapping (§4.5, §12-8) ======================================================================================================
def obs_lists_real(src):
    """W4b-2u's own comparison path: S_HC's and S_QH's complete exceedance lists (`_compare`), E's per-arm OBS values of V_F and depth."""
    parts = {a_: u._part_u(src, a_) for a_ in ARMS}
    C = {nm: u._compare(parts, *u.COMPARISONS[nm]) for nm in ("S_HC", "S_QH")}
    vals = {a_: {(it["id"], it["level"], it["row"], it["e"]): (it.get("values") or {}).get(a_) for it in parts[a_]["P"]["items"]
                 if it.get("id") in ("V_F", "depth_mm")} for a_ in parts}
    tw = u._twin_side()
    import w4b2r as r2
    return dict(C={nm: dict(exceed=c_.get("exceed") or []) for nm, c_ in C.items()}, values=vals,
                depth=dict(n_f=float(tw["n_f"]), seg_w=float(r2.SEG_W), seg_l=float(r2.SEG_L)))


def depth_check(ob):
    """§12-8: d_r = V_r / (n_f SEG_W SEG_L), in mm, on every arm and endpoint; the mean against the total over the 19 rows."""
    g_ = ob["depth"]
    k_ = 1000.0 / (float(g_["n_f"]) * float(g_["seg_w"]) * float(g_["seg_l"]))
    worst, n = 0.0, 0
    for a_, vv in (ob.get("values") or {}).items():
        for (oid, lev, row, e_), val in vv.items():
            if oid != "depth_mm" or val is None:
                continue
            ref = vv.get(("V_F", "row", row, e_)) if lev == "row" else vv.get(("V_F", "total", None, e_))
            if ref is None:
                worst = float("inf")
                continue
            exp = ref * k_ if lev == "row" else ref / N_ROWS * k_
            worst = max(worst, abs(float(val) - exp))
            n += 1
    return dict(pass_=bool(n > 0 and worst <= 1e-9), max_mm=float(worst), n=n)


def _norm(x):
    return json.loads(json.dumps(x, default=_jd))


def obs_mapping(ob, comps, sup, depth, cfg):
    """The OBS exceedances of S_HC (on L_HC) and S_QH (on L_QH) that are V_F or depth items, with the labels of that total or row at
    that boundary; the complete lists checked against the supplement's summaries; the counts by observable as new outputs."""
    pt = np.concatenate([[0.0], np.cumsum(cfg["durs"])])
    res, match = {}, {}
    for nm, lc in (("S_HC", "L_HC"), ("S_QH", "L_QH")):
        ex = (ob["C"].get(nm) or {}).get("exceed") or []
        summ = (sup.get("exceed_summary") or {}).get(nm)
        match[nm] = bool(summ is not None and _norm(u._exceed_summary(dict(exceed=ex))) == _norm(summ))
        if not match[nm]:
            res[nm] = dict(state="unread (lists)", why=["the recomputed list does not match the supplement's summary"])
            continue
        cmp_ = comps.get(lc) or {}
        if cmp_.get("state") != "read":
            res[nm] = dict(state=f"unread ({lc}: {cmp_.get('state')})")
            continue
        bnd = {b_["p"]: b_ for b_ in cmp_["boundaries"]}
        obs_ex = [x for x in ex if x["part"] == "obs"]
        items, allk, unm = [], [], Counter()
        for x in obs_ex:
            kk = list(x["key"])
            oid, lev, row, e_ = kk[0], kk[1], kk[2], kk[3]
            p_ = int(np.argmin(np.abs(pt - float(e_))))
            at_b = abs(pt[p_] - float(e_)) <= 1e-9
            mapped = bool(at_b and (oid == "V_F" or (oid == "depth_mm" and depth.get("pass_"))))
            allk.append(dict(key=kk, mapped=mapped))
            if not mapped:
                unm[oid] += 1
                continue
            b_ = bnd[p_]
            if lev == "row":
                lab = b_["rows"]["labels"][int(row)] if b_["rows"]["labels"] else None
                floor = LITRE * B_R
            else:
                lab, floor = b_["labels"], LITRE * B_F
            items.append(dict(key=kk, obs=oid, level=lev, row=row, t=e_, p=p_, b=float(x["b"]), floor=floor, d=float(x["d"]),
                              over_b=float(x["over_b"]), labels=lab))
        res[nm] = dict(state="read", items=items, all=allk, n_mapped=len(items), n_obs=len(obs_ex),
                       n_keys=len({tuple(json.dumps(v_) for v_ in a_["key"]) for a_ in allk}),
                       by_obs=dict(Counter(x["key"][0] for x in obs_ex)), unmapped_by_obs=dict(unm),
                       by_label=dict(Counter((x["labels"] or {}).get("supply") for x in items)),
                       dense_by_obs=dict(Counter(x["obs"] for x in ex if x["part"] == "dense")))
        res[nm]["unique"] = bool(res[nm]["n_keys"] == len(allk))
    res["lists_match"] = match
    res["read"] = bool(all(match.values()) and all((res.get(nm) or {}).get("state") == "read" for nm in ("S_HC", "S_QH")))
    return res


# ==== records, the manifest and the binding ==============================================================================================
def _jd(o):
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return float(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, (set, tuple)):
        return list(o)
    return str(o)


def _path(out, key):
    return os.path.join(out, f"{STAGE_JSON[key]}.json")


def _refuse(out, key):
    if os.path.exists(_path(out, key)):
        raise SystemExit(f"{_path(out, key)} exists (immutable)")


def _save(out, key, rec):
    os.makedirs(out, exist_ok=True)
    p_ = _path(out, key)
    if os.path.exists(p_):
        raise SystemExit(f"{p_} exists (immutable)")
    tmp = p_ + ".tmp"
    with open(tmp, "w") as f_:
        json.dump(rec, f_, default=_jd)
    os.replace(tmp, p_)


def _load(out, key):
    p_ = _path(out, key)
    if not os.path.exists(p_):
        return None
    with open(p_) as f_:
        return json.load(f_)


def _git(*a):
    return h._git(*a).strip()


def provenance(argv=None):
    p_ = dict(git_head=_git("rev-parse", "HEAD"), driver_sha256=_sha(os.path.abspath(__file__)), argv=list(argv if argv is not None else sys.argv),
              python=sys.version.split()[0], numpy=np.__version__, at=time.strftime("%Y-%m-%dT%H:%M:%S"))
    try:
        p_["caffeinate"] = u._caffeinated()
    except Exception as err:                                       # noqa: BLE001 -- recorded
        p_["caffeinate"] = dict(error=repr(err))
    try:
        p_["power"] = u.power()
    except Exception as err:                                       # noqa: BLE001 -- recorded
        p_["power"] = dict(error=repr(err))
    return p_


def source_files():
    """The source closure: the modules under the repo that this process loaded, the test files and their helpers, and this prereg."""
    root = os.path.realpath(REPO) + os.sep
    venv = os.path.join(os.path.realpath(REPO), ".venv") + os.sep
    fs = set()
    for mod in list(sys.modules.values()):
        f_ = getattr(mod, "__file__", None)
        if f_:
            f_ = os.path.realpath(f_)
            if f_.startswith(root) and not f_.startswith(venv) and f_.endswith(".py"):
                fs.add(f_)
    fs |= {os.path.realpath(os.path.join(REPO, "network", t_)) for t_ in TESTS}
    fs |= {os.path.realpath(os.path.join(REPO, t_)) for t_ in TEST_HELPERS}
    fs.add(os.path.realpath(os.path.join(REPO, PREREG)))
    return sorted(fs)


def build_manifest(src_files, inputs):
    """§12-9: the source closure's hashes, clean in git, and the read-input inventory's hashes (an absent input is recorded as None)."""
    src = _hashes(src_files)
    inrepo = [os.path.relpath(p_, REPO) for p_ in src_files if os.path.realpath(p_).startswith(os.path.realpath(REPO) + os.sep)]
    dirty = [x for x in (h._git("status", "--porcelain", "--", *inrepo).splitlines() if inrepo else []) if x.strip()]
    why = ([f"the source closure is not clean in git: {dirty[:5]}"] if dirty else []) + \
          ([f"a source file is missing: {[p_ for p_, s_ in src.items() if s_ is None][:3]}"] if any(s_ is None for s_ in src.values()) else [])
    return dict(pass_=not why, why=why, source=src, inputs=_hashes(inputs), git_head=_git("rev-parse", "HEAD"), dirty=dirty,
                n_source=len(src), n_inputs=len(inputs))


def manifest_verify(mf):
    why = []
    now = _hashes(list((mf or {}).get("source") or {}))
    changed = [p_ for p_, s_ in (mf.get("source") or {}).items() if now.get(p_) != s_]
    if changed:
        why.append(f"{len(changed)} source files changed since B (first {changed[0]})")
    head = _git("rev-parse", "HEAD")
    if head != mf.get("git_head"):
        why.append(f"git HEAD {head} differs from B's {mf.get('git_head')}")
    return dict(pass_=not why, why=why)


def archive_root(src):
    """§11-2: the archive root is the parent directory of the W4b-2u archive (~/parflow-runs/ for the real one)."""
    return os.path.dirname(os.path.abspath(src))


def read_inventory(src, cfg):
    """§12-9: the dry read through the actual reader paths: the six arms (coupled.npz, every checkpoint, iterates.json), R_h's piece-0
    outputs, the W4b-2u records, the supplement, and every input of the OBS path (W4b-2u's `_part_u` and `_compare` with their
    transitive inputs)."""
    with _Reads() as rd:
        for a_ in ARMS:
            A = load_arm(os.path.join(src, a_), a_, cfg)
            if a_ == "Rh" and A.get("pieces"):
                for x in A["pieces"]:
                    if int(x["piece"]) == 0:                       # §11-2: read through the half-boundary reader, not only noted
                        try:
                            _pond_from_press(os.path.join(A["dir"], f"{x['name']}.out.press.00001.pfb"), [tuple(c_) for c_ in cfg["sump_cells"]],
                                             float(cfg["area"]))
                        except Exception:                          # noqa: BLE001 -- noted by the reader; L reports the failure
                            pass
        for nm in ("W4b2u_B5.json", "W4b2u_review.json", "W4b2u_E.json"):
            _note(os.path.join(src, nm))
        try:
            (OBS_FN or obs_lists_real)(src)
        except Exception:                                          # noqa: BLE001 -- the inputs it opened are recorded; L reports the failure
            pass
    return rd.paths(archive_root(src))


def make_B_record(out, tests, src_files, inputs, log=print, deviation=None):
    """Stage B's record after its test run (the tests call this with a synthetic test result)."""
    mf = build_manifest(src_files, inputs)
    rec = dict(prereg=PREREG, stage="B", tests=tests, manifest=mf, all_pass=bool(tests.get("all_pass") and mf["pass_"]), provenance=provenance(),
               deviation=deviation, outcome="complete")
    _save(out, "B", rec)
    log(f"  B: tests {tests.get('all_pass')}; manifest {mf['pass_']} ({mf['n_source']} source, {mf['n_inputs']} inputs; {mf['why']}); "
        f"all pass {rec['all_pass']}")
    return rec


def _require_B(out, stage):
    B = _load(out, "B")
    if B is None or not B.get("all_pass"):
        raise SystemExit(f"{stage} refuses: B has not passed (prereg §1)")
    v_ = manifest_verify(B["manifest"])
    if not v_["pass_"]:
        raise SystemExit(f"{stage} refuses: B's manifest does not verify (§12-9): {v_['why'][:2]}")
    return B


def _require_G(out, stage):
    G = _load(out, "G")
    if G is None or not G.get("pass_"):
        raise SystemExit(f"{stage} refuses: G has not passed (§12-9)")
    return G


def _verify_since_G(G, paths, stage):
    """§12-9: every input this stage read is in G's record and unchanged since G."""
    rec = G.get("hashes") or {}
    unbound = [p_ for p_ in paths if p_ not in rec]
    now = _hashes([p_ for p_ in paths if p_ in rec])
    changed = [p_ for p_, s_ in now.items() if s_ != rec[p_]]
    if unbound or changed:
        raise SystemExit(f"{stage} refuses: {len(changed)} inputs changed since G (first {changed[:1]}), {len(unbound)} not bound at G "
                         f"(first {unbound[:1]})")
    return dict(pass_=True, n=len(paths))


# ==== the stages ==========================================================================================================================
def stage_B(out, log=print, deviation=None):
    import subprocess
    import xml.etree.ElementTree as ET
    _refuse(out, "B")
    os.makedirs(out, exist_ok=True)
    t0 = time.perf_counter()
    xml = os.path.join(out, f"{STAGE_JSON['B']}_tests_junit.xml")
    if os.path.exists(xml):
        raise SystemExit(f"{xml} exists (immutable)")
    p_ = subprocess.run([sys.executable, "-m", "pytest", "-p", "no:cacheprovider", f"--junitxml={xml}"] + list(TESTS),
                        cwd=os.path.join(REPO, "network"), capture_output=True, text=True)
    cases = {}
    for tc in ET.parse(xml).getroot().iter("testcase"):
        s_ = ("failed" if tc.find("failure") is not None or tc.find("error") is not None else ("skipped" if tc.find("skipped") is not None else "passed"))
        cases[f"{tc.get('classname')}::{tc.get('name')}"] = s_
    counts = {x: sum(1 for w_ in cases.values() if w_ == x) for x in ("passed", "failed", "skipped")}
    ok = bool(p_.returncode == 0 and counts["failed"] == 0 and counts["skipped"] == 0 and cases)
    log(f"  B tests: {counts}; rc {p_.returncode}; {time.perf_counter() - t0:.0f} s")
    cfg = config()
    inputs = read_inventory(SRC, cfg)
    rec = make_B_record(out, dict(all_pass=ok, counts=counts, cases=cases, returncode=p_.returncode, tail=p_.stdout.splitlines()[-3:],
                                  wall_s=time.perf_counter() - t0), source_files(), inputs, log=log, deviation=deviation)
    if not rec["all_pass"]:
        raise SystemExit("B failed: nothing runs (prereg §1)")


def stage_G(out, src, log=print):
    """§12-9: the binding."""
    _refuse(out, "G")
    B = _require_B(out, "G")
    t0 = time.perf_counter()
    why = []
    b5 = os.path.join(src, "W4b2u_B5.json")
    try:
        B5 = json.load(open(b5))
    except Exception:                                              # noqa: BLE001
        B5 = None
    if B5 is None:
        why.append("W4b2u_B5.json missing or unreadable")
    elif B5.get("all_pass") is not True:
        why.append("W4b2u B5 did not pass")
    sp = os.path.join(src, "W4b2u_review.json")
    sha = _sha(sp) if os.path.isfile(sp) else None
    sup = None
    if sha != SUPPLEMENT_SHA:
        why.append(f"the supplement's sha256 {sha} is not the frozen {SUPPLEMENT_SHA}")
    else:
        sup = json.load(open(sp))
        if (sup.get("decision") or {}).get("complete") is not True:
            why.append("the supplement's decision is not complete")
        bad = sorted(kk for kk, v_ in (sup.get("eligibility") or {}).items() if v_ is not True)
        if bad or not sup.get("eligibility"):
            why.append(f"the supplement's eligibility records are not all current: {bad}")
        if sup.get("audits"):
            why.append(f"the supplement has open audits: {sup['audits'][:3]}")
    hist_inv, hist_dig = {}, {}
    if sup is not None:
        files = ((sup.get("binding") or {}).get("files") or {})
        iv = u.inventory_verify(files)
        if not iv["pass_"]:
            why.append(f"the supplement's producer inventory: {iv['why'][:2]}")
        hist_inv = dict(files.get("files") or {})
        for p_ in hist_inv:
            if os.path.islink(p_):
                why.append(f"a required input is a symbolic link: {p_}")
        for dname, dg in ((sup.get("binding") or {}).get("digests") or {}).items():
            now = u.dir_digest(os.path.join(src, dname))
            hist_dig[os.path.abspath(os.path.join(src, dname))] = dg
            if (now.get("sha256"), now.get("n"), now.get("bytes")) != (dg.get("sha256"), dg.get("n"), dg.get("bytes")):
                why.append(f"the directory digest of {dname} changed")
    inputs = B["manifest"].get("inputs") or {}
    now = {}
    for p_, s_ in inputs.items():
        if os.path.islink(p_):
            why.append(f"a required input is a symbolic link: {p_}")
        n_ = _sha(p_) if os.path.isfile(p_) else None
        now[p_] = n_
        if n_ != s_:
            why.append(f"an input changed or is missing since B: {p_}")
    comp = ((B5 or {}).get("manifest") or {}).get("comparators") or {}
    by = dict(inventory=0, digest=0, B5=0)
    at_g = []
    for p_, n_ in now.items():
        rp = os.path.realpath(p_)
        if rp in hist_inv or p_ in hist_inv:
            by["inventory"] += 1
            if n_ != hist_inv.get(rp, hist_inv.get(p_)):
                why.append(f"an input differs from its historical hash (supplement inventory): {p_}")
        elif any(p_.startswith(d_ + os.sep) for d_ in hist_dig):
            by["digest"] += 1
        elif p_ in comp or rp in comp:
            by["B5"] += 1
            if n_ != comp.get(p_, comp.get(rp)):
                why.append(f"an input differs from its historical hash (B5's manifest): {p_}")
        else:
            at_g.append(p_)
    rec = dict(prereg=PREREG, stage="G", pass_=not why, why=why[:30], n_why=len(why), supplement_sha=sha, hashes=now, historical=by,
               bound_at_G_only=at_g, provenance=provenance(), wall_s=time.perf_counter() - t0, outcome="complete")
    _save(out, "G", rec)
    log(f"  G: pass {rec['pass_']}; {len(now)} inputs ({by}; {len(at_g)} bound at G only); {why[:3]}")
    if not rec["pass_"]:
        raise SystemExit(f"G fails: {why[:3]}")


def _arms_read(src, cfg):
    with _Reads() as rd:
        As = {a_: load_arm(os.path.join(src, a_), a_, cfg) for a_ in ARMS}
    return As, rd.paths(archive_root(src))


def stage_Z(out, src, log=print):
    """§3, §12-3 to §12-6: the identities per arm and the pairwise checks."""
    _refuse(out, "Z")
    _require_B(out, "Z")
    G = _require_G(out, "Z")
    t0 = time.perf_counter()
    cfg = config()
    As, reads = _arms_read(src, cfg)
    vg = _verify_since_G(G, reads, "Z")
    Zs = {a_: z_arm(A, cfg) for a_, A in As.items()}
    pairs = {nm: pair_check(As[x], As[y_]) for nm, (x, y_) in COMPARISONS.items()}
    rec = dict(prereg=PREREG, stage="Z", arms=Zs, pairs=pairs, verify=vg, pass_all=bool(all(z_["pass_"] for z_ in Zs.values())),
               provenance=provenance(), wall_s=time.perf_counter() - t0, outcome="complete")
    _save(out, "Z", rec)
    log(f"  Z: " + "; ".join(f"{a_} {z_['pass_']} (Z4 {z_['z4']['pass_']}, Z5 {z_['z5']['pass_']})" for a_, z_ in Zs.items()))


def stage_L(out, src, log=print):
    """§2, §4, §12-1, §12-2, §12-6, §12-8: the localization."""
    _refuse(out, "L")
    _require_B(out, "L")
    G = _require_G(out, "L")
    Zr = _load(out, "Z")
    if Zr is None:
        raise SystemExit("L refuses: Z has not run")
    t0 = time.perf_counter()
    cfg = config()
    with _Reads() as rd:
        As = {a_: load_arm(os.path.join(src, a_), a_, cfg) for a_ in ARMS}
        Zs = Zr["arms"]
        comps = {nm: read_comparison(nm, As[x], As[y_], Zs[x], Zs[y_], Zr["pairs"][nm], cfg) for nm, (x, y_) in COMPARISONS.items()}
        half = half_boundaries(As["H"], As["Rh"], Zs["H"], Zs["Rh"], cfg)
        sp = os.path.join(src, "W4b2u_review.json")
        _note(sp)
        sup = json.load(open(sp))
        try:
            ob = (OBS_FN or obs_lists_real)(src)
            dep = depth_check(ob)
            om = obs_mapping(ob, comps, sup, dep, cfg)
        except Exception as err:                                   # noqa: BLE001 -- recorded: the mapping is unread
            dep, om = dict(pass_=False, why=[repr(err)]), dict(read=False, why=[repr(err), traceback.format_exc()[-1500:]], lists_match={})
    vg = _verify_since_G(G, rd.paths(archive_root(src)), "L")
    resid = {a_: dict(signed=[float(LITRE * A["host"]["Res"][p_ * A["m"]]) for p_ in range(N_PARENT + 1)],
                      absolute=[float(LITRE * A["host"]["Resabs"][p_ * A["m"]]) for p_ in range(N_PARENT + 1)])
             for a_, A in As.items() if A.get("ok") and A["n"] == A["n_exp"]}
    rec = dict(prereg=PREREG, stage="L", units="L (litres); labels on m³ with b_f = 2/9 L, b_r = 0.1/9 L", comparisons=comps, half=half,
               obs=om, depth=dep, residual=resid, verify=vg, provenance=provenance(), wall_s=time.perf_counter() - t0, outcome="complete")
    _save(out, "L", rec)
    log("  L: " + "; ".join(f"{nm} {c_['state']}" for nm, c_ in comps.items()) + f"; half {half['read']}; OBS mapping {om.get('read')}; "
        f"depth {dep.get('pass_')}; {rec['wall_s']:.0f} s")


# ==== the decision (§5, §12-10) and the predictions (§6, §12-11) ========================================================================
def _reading(cmp_, peaks):
    bs = {b_["p"]: b_ for b_ in cmp_["boundaries"]}
    read = [bs[p_] for p_ in S_SET if p_ in bs and bs[p_]["labels"]["supply"] != "below the floor"]
    n = len(read)
    if n < MIN_READ:
        return dict(row="inadequate signal", n_read=n)
    cnt = Counter(b_["labels"]["supply"] for b_ in read)
    tc = sum(1 for b_ in read if b_["labels"]["supply"] == "timing-led" and b_["labels"]["consistent"])
    pk = []
    for p_, r_ in peaks:
        b_ = bs[p_]
        rl = b_["rows"]["labels"][r_]
        pk.append(dict(p=p_, row=r_, total=b_["labels"], row_labels=rl,
                       ok=bool(b_["labels"]["supply"] == "timing-led" and b_["labels"]["consistent"] and rl["supply"] in ("timing-led", "routing-led")
                               and rl["consistent"]),
                       arrival=bool(b_["labels"]["supply"] == "arrival-led")))
    if 3 * tc >= 2 * n and all(x["ok"] for x in pk):
        row = "delivery timing"
    elif 3 * cnt["arrival-led"] >= 2 * n and all(x["arrival"] for x in pk):
        row = "arrival amount"
    elif 3 * cnt["supply flat"] >= 2 * n:
        row = "supply flat"
    else:
        row = "mixed"
    return dict(row=row, n_read=n, counts=dict(cnt), timing_consistent=tc, peaks=pk)


def _completeness(Z, L, ev):
    miss = []
    for a_ in ARMS:
        z_ = (Z.get("arms") or {}).get(a_) or {}
        if not z_.get("pass_"):
            miss.append(f"Z: {a_}")
    cs = L.get("comparisons") or {}
    for nm in ("L_QH", "L_HR", "L_RC"):
        st = (cs.get(nm) or {}).get("state")
        if st != "read":
            miss.append(f"{nm}: {st}")
    for nm in ("L_HC", "L_QH"):
        if (cs.get(nm) or {}).get("state") == "read":
            for w_ in WINDOWS:
                if w_ not in ((cs[nm].get("windows")) or {}):
                    miss.append(f"{nm}: {w_}")
            if not cs[nm].get("recomposition", {}).get("pass_"):
                miss.append(f"{nm}: Z6")
    if (cs.get("L_QH") or {}).get("state") == "read" and len(cs["L_QH"].get("fine") or []) != 2 * N_PARENT + 1:
        miss.append("L_QH: fine boundaries")
    if not (L.get("half") or {}).get("read"):
        miss.append(f"half boundaries: {(L.get('half') or {}).get('why')}")
    if not (L.get("obs") or {}).get("read"):
        miss.append("OBS mapping")
    if not ev:
        miss.append("events")
    return dict(complete=not miss, missing=miss)


def decision_l(st):
    """§5, §12-10: the precedence (B, G, Z on L_HC), then four fields: the L_HC reading, the package's completeness, the qualifiers and
    the next-step eligibility."""
    B, G, Z, L, ev = st.get("B"), st.get("G"), st.get("Z") or {}, st.get("L") or {}, st.get("events")
    none = dict(reading=None, completeness=None, qualifiers=None, eligibility=dict(eligible=False, why=["no reading"]))
    if B is not True:
        return dict(none, row="not run")
    if G is not True:
        return dict(none, row="not current (binding)")
    hc = (L.get("comparisons") or {}).get("L_HC") or {}
    if not Z or not L or hc.get("state") != "read":
        return dict(none, row="incomplete", reading=dict(row=f"not read ({hc.get('state') or 'L not run'})"))
    reading = _reading(hc, PEAK_ROWS["L_HC"])
    comp = _completeness(Z, L, ev)
    cs = L["comparisons"]
    q_ = {}
    qh = cs.get("L_QH") or {}
    if qh.get("state") == "read":
        rq = _reading(qh, PEAK_ROWS["L_QH"])
        b60 = [b_ for b_ in qh["boundaries"] if b_["p"] == OUTLET_PEAK["L_QH"]][0]
        rq["outlet_peak"] = dict(p=OUTLET_PEAK["L_QH"], dOut=b60["tot"]["dOut"], supply=b60["labels"]["supply"])
        q_["L_QH"] = rq
    else:
        q_["L_QH"] = dict(row=f"not read ({qh.get('state')})")
    q_["windows"] = {nm: {w_: (cs[nm]["windows"].get(w_) or {}).get("labels") for w_ in WINDOWS} for nm in ("L_HC", "L_QH")
                     if (cs.get(nm) or {}).get("state") == "read"}
    rc = cs.get("L_RC") or {}
    rc_max = None
    if rc.get("state") == "read":
        rc_max = {kk: max(abs(b_["tot"][kk]) for b_ in rc["boundaries"]) for kk in ("dV", "dPend", "dW", "dCap", "dEx", "dOut", "u", "c")}
    q_["L_RC"] = rc_max
    q_["storage_labels"] = dict(Counter(b_["labels"]["storage"] for b_ in hc["boundaries"] if b_["p"] in S_SET))
    q_["arrival_labels"] = dict(Counter(b_["labels"]["arrival"] for b_ in hc["boundaries"] if b_["p"] in S_SET and b_["labels"]["arrival"]))
    q_["Z4"] = {a_: ((Z.get("arms") or {}).get(a_) or {}).get("z4", {}).get("pass_") for a_ in ARMS}
    why = []
    if reading["row"] != "delivery timing":
        why.append(f"the reading is {reading['row']!r}")
    if not comp["complete"]:
        why.append("the package is not complete")
    if not (q_["Z4"].get("Cid") and q_["Z4"].get("H")):
        why.append("Z4 fails on C_id or H")
    if rc_max is None or any(v_ >= LITRE * B_F for v_ in rc_max.values()):
        why.append("L_RC is not below b_f at every parent boundary")
    for x in reading.get("peaks") or []:
        if x["total"] and float(_bnd_tot(hc, x["p"])["dV"]) * float(_bnd_tot(hc, x["p"])["u"]) < 0:
            why.append(f"the peak at {x['p']} has a dV opposed to u")
    elig = dict(eligible=not why, why=why, row=("a timing candidate may be proposed for registration" if not why else "no method-directed step"))
    return dict(row=reading["row"], reading=reading, completeness=comp, qualifiers=q_, eligibility=elig)


def _bnd_tot(cmp_, p_):
    return [b_ for b_ in cmp_["boundaries"] if b_["p"] == p_][0]["tot"]


_CLAIMS = {
    "P1": "Z0-Z3 pass on all six arms, and Z4 finds no shortfall and no binding cap on any arm",
    "P2": "L_RC: |dV|, |dPend|, |dW|, |dCap|, |dEx| and |dOut| below 0.02 L at every parent boundary",
    "P3": "L_HC reads 'delivery timing'",
    "P4": "L_QH is timing-led at >= 2/3 of its S_read and at boundary 60 (amended: and row 8 at boundary 74 on the row rule)",
    "P5": "a window label above the floor and other than 'timing-led' in W_A or W_B (amended)",
    "P6": "where the arrival source is read on L_HC, it is 'host-soil-led' in >= 2/3 of the read cases",
    "P7": "at >= 2/3 of the half boundaries of the parents in S, R_h holds more water on its way than H by more than b_f",
    "P8": "on L_HC, at >= 2/3 of S_read, -dW has u's sign and |dW| >= |u|/3",
}
_NOVELTY = dict(P1="a reproduction (C_id's closures and the reviewer's six-arm diagnostics read before the build)", P2="a consistency forecast (F5)",
                P3="new", P4="new (the row-8 clause added by §12-11)", P5="new (amended)", P6="new",
                P7="a consistency forecast (the reviewer's steady-arrival calculation)", P8="a consistency forecast (F5 and the scheme)")


def score_predictions(Z, L, dec):
    """§6, §12-11: each prediction by clause; a prediction whose dependencies are not read is unscored (None); an observed gate failure is a
    miss of P1."""
    arms = (Z or {}).get("arms") or {}
    cs = (L or {}).get("comparisons") or {}
    zok = lambda *a_: all((arms.get(x) or {}).get("pass_") for x in a_)             # noqa: E731
    z4ok = lambda *a_: all(((arms.get(x) or {}).get("z4") or {}).get("pass_") for x in a_)   # noqa: E731
    rd = lambda nm: (cs.get(nm) or {}).get("state") == "read"                         # noqa: E731
    P = {}

    def put(pid, clauses, depends, ok):
        sc = dict(clauses)
        vals = [v_ for v_ in sc.values() if v_ is not None]
        hit = None if (not ok or not vals) else bool(all(vals))
        P[pid] = dict(claim=_CLAIMS[pid], clauses=sc, depends=depends, depends_ok=bool(ok), hit=hit, novelty=_NOVELTY[pid])
    cl = {}
    for a_ in ARMS:
        z_ = arms.get(a_) or {}
        for g_ in ("Z0", "Z0p", "Z0pp", "Z1", "Z1p", "Z2", "Z3", "Z3p"):
            cl[f"{a_}:{g_}"] = bool(((z_.get("gates") or {}).get(g_) or {}).get("pass_"))
        z4 = z_.get("z4") or {}
        wy = " ".join(z4.get("why") or [])
        cl[f"{a_}:Z4 scale"] = bool(z4) and "scale" not in wy and "iterates" not in wy and "cover" not in wy
        cl[f"{a_}:Z4 cap"] = bool(z4) and "capacity cap" not in wy and "iterates" not in wy
        cl[f"{a_}:Z4 Sh"] = bool(z4) and z4.get("sh_max") is not None and float(z4["sh_max"]) <= TOL_CHUNK
        cl[f"{a_}:Z5"] = bool((z_.get("z5") or {}).get("pass_"))
    for nm, c_ in cs.items():
        if c_.get("state") == "read":
            cl[f"{nm}:Z6"] = bool((c_.get("recomposition") or {}).get("pass_"))
    put("P1", cl, [], True)
    rc = cs.get("L_RC") or {}
    ok2 = zok("Cid", "Rh") and rd("L_RC")
    put("P2", {kk: (all(abs(b_["tot"][kk]) < 0.02 for b_ in rc["boundaries"]) if ok2 else None) for kk in ("dV", "dPend", "dW", "dCap", "dEx", "dOut")},
        ["Z: Cid, Rh"], ok2)
    r_ = (dec or {}).get("reading") or {}
    ok3 = zok("Cid", "H") and rd("L_HC") and (r_.get("n_read") or 0) >= MIN_READ
    pk = {x["p"]: x["ok"] for x in r_.get("peaks") or []}
    put("P3", dict(share=(3 * r_.get("timing_consistent", 0) >= 2 * r_.get("n_read", 1)) if ok3 else None, b44=pk.get(44) if ok3 else None,
                   b48=pk.get(48) if ok3 else None), ["Z: Cid, H", ">= 10 read"], ok3)
    qh = cs.get("L_QH") or {}
    ok4 = zok("H", "Q") and rd("L_QH")
    if ok4:
        bs = {b_["p"]: b_ for b_ in qh["boundaries"]}
        rdq = [bs[p_] for p_ in S_SET if bs[p_]["labels"]["supply"] != "below the floor"]
        ok4 = len(rdq) >= MIN_READ
    if ok4:
        rl = bs[74]["rows"]["labels"][8]
        put("P4", dict(share=3 * sum(1 for b_ in rdq if b_["labels"]["supply"] == "timing-led") >= 2 * len(rdq),
                       b60=bs[60]["labels"]["supply"] == "timing-led",
                       b74_row8_amended=bool(rl["supply"] in ("timing-led", "routing-led") and rl["consistent"])), ["Z: H, Q", ">= 10 read"], True)
    else:
        put("P4", dict(share=None, b60=None, b74_row8_amended=None), ["Z: H, Q", ">= 10 read"], False)
    hc = cs.get("L_HC") or {}
    ok5 = zok("Cid", "H") and rd("L_HC")
    if ok5:
        lw = [(hc["windows"][w_]["labels"] or {}).get("supply") for w_ in ("W_A", "W_B")]
        put("P5", dict(W_A_or_W_B=any(x not in (None, "below the floor", "timing-led") for x in lw)), ["Z: Cid, H"], True)
    else:
        put("P5", dict(W_A_or_W_B=None), ["Z: Cid, H"], False)
    if ok5:
        bs = {b_["p"]: b_ for b_ in hc["boundaries"]}
        cb = [bs[p_]["labels"]["arrival"] for p_ in S_SET if bs[p_]["labels"]["supply"] != "below the floor" and bs[p_]["labels"]["arrival"]]
        cw = [(hc["windows"][w_]["labels"] or {}).get("arrival") for w_ in WINDOWS]
        cw = [x for x in cw if x]
        cls6 = dict(boundaries=(3 * sum(1 for x in cb if x == "host-soil-led") >= 2 * len(cb)) if cb else None,
                    windows=(3 * sum(1 for x in cw if x == "host-soil-led") >= 2 * len(cw)) if cw else None)
        put("P6", cls6, ["Z: Cid, H"], bool(cb or cw))
        P["P6"]["cases"] = dict(boundaries=len(cb), windows=len(cw))
    else:
        put("P6", dict(boundaries=None, windows=None), ["Z: Cid, H"], False)
    hf = (L or {}).get("half") or {}
    ok7 = zok("H", "Rh") and z4ok("H", "Rh") and bool(hf.get("read"))
    if ok7:
        ps = [x for x in hf["rows"] if x["parent"] in S_SET and x["parent"] + 1 in S_SET]
        put("P7", dict(share=3 * sum(1 for x in ps if x["on_way_R_minus_H"] > LITRE * B_F) >= 2 * len(ps) if ps else None), ["Z: H, Rh", "Z4: H, Rh", "half"], bool(ps))
    else:
        put("P7", dict(share=None), ["Z: H, Rh", "Z4: H, Rh", "half"], False)
    ok8 = ok5 and z4ok("Cid", "H")
    if ok8:
        bs = {b_["p"]: b_ for b_ in hc["boundaries"]}
        rd8 = [bs[p_] for p_ in S_SET if bs[p_]["labels"]["supply"] != "below the floor"]
        nz = [b_ for b_ in rd8 if b_["tot"]["u"] != 0]
        good = [b_ for b_ in nz if b_["tot"]["uW"] * b_["tot"]["u"] > 0 and abs(b_["tot"]["dW"]) >= abs(b_["tot"]["u"]) / 3.0]
        put("P8", dict(share=(3 * len(good) >= 2 * len(nz)) if len(nz) >= MIN_READ else None), ["Z: Cid, H", "Z4: Cid, H"], len(nz) >= MIN_READ)
        P["P8"]["excluded_u_zero"] = len(rd8) - len(nz)
    else:
        put("P8", dict(share=None), ["Z: Cid, H", "Z4: Cid, H"], False)
    return P


def _events(sup):
    ev = {}
    for a_, lst in ((sup or {}).get("events_W3") or {}).items():
        lst = list(lst or [])
        ev[a_] = dict(all=lst, censoring=[e_ for e_ in lst if "censor" in str(e_.get("category", "")) or e_.get("state_differs")],
                      within=[e_ for e_ in lst if e_.get("category") == "within budget"])
    return ev


def _qualifiers(L):
    return dict(I_Q="the dense limit at the dry-out: 515 dense exceedances at b/3 in parents 74-75; the inner steps at Q are not settled there",
                T_Q="the tolerance screen holds at Q only; it does not verify x0.0001 at Q_K or under another coupling method",
                residual=(L or {}).get("residual") or {}, restart_arm="the restart-only arm exists at the half only",
                C_prime=dict(rule="M41' (R0), unchanged", radial="dK/128", host_cap="rnd(dK/32)", network_step="dK/40", tolerance="x0.001"),
                acceptance=["W4b-2v: screened, not qualified", "W4b-2z: the post-failure reader correction (§8-2)"])


def stage_S(out, src, log=print):
    """§5, §6, §12-10, §12-11, §12-13: the decision, the predictions, the carried fields and the reconciliation with the records."""
    _refuse(out, "S")
    t0 = time.perf_counter()
    B = _load(out, "B")
    Bok = bool(B and B.get("all_pass") and manifest_verify(B["manifest"])["pass_"])
    G = _load(out, "G")
    Gok = bool(G and G.get("pass_"))
    Zr, Lr = _load(out, "Z"), _load(out, "L")
    sp = os.path.join(src, "W4b2u_review.json")
    sup = json.load(open(sp)) if os.path.isfile(sp) and _sha(sp) == SUPPLEMENT_SHA else None
    if Gok:
        _verify_since_G(G, [os.path.abspath(sp)], "S")
    ev = _events(sup) if sup is not None else {}
    dec = decision_l(dict(B=Bok, G=Gok, Z=Zr, L=Lr, events=ev))
    P = score_predictions(Zr, Lr, dec) if (Bok and Gok and Zr and Lr) else {pid: dict(claim=c_, clauses={}, hit=None, depends=["B, G, Z, L"],
                                                                                         depends_ok=False, novelty=_NOVELTY[pid])
                                                                              for pid, c_ in _CLAIMS.items()}
    elig = dict(B=Bok, G=Gok, Z=(Zr is not None), L=(Lr is not None), supplement=(sup is not None))
    exp = "not run" if not Bok else ("not current (binding)" if not Gok else None)
    recon = dict(pass_=bool(exp is None or dec["row"] == exp), expected=exp, row=dec["row"], records=elig)
    rec = dict(prereg=PREREG, stage="S", decision=dec, predictions=P, carried=dict(events=ev, events_read=sup is not None, qualifiers=_qualifiers(Lr)),
               eligibility=elig, reconciled=recon, provenance=provenance(), wall_s=time.perf_counter() - t0, outcome="complete")
    _save(out, "S", rec)
    log(f"  S: {dec['row']}; complete {(dec.get('completeness') or {}).get('complete')}; eligible {(dec.get('eligibility') or {}).get('eligible')}; "
        f"predictions {{{', '.join(f'{k_}: {v_['hit']}' for k_, v_ in P.items())}}}")


def _attempt(out, stage, err, outcome):
    """§12-14, §11-2: a stage that refuses, fails or raises leaves a structured attempt record under its own name."""
    os.makedirs(out, exist_ok=True)
    base = os.path.join(out, f"{STAGE_JSON[stage]}_attempt_{time.strftime('%Y%m%dT%H%M%S')}")
    p_, n_ = base + ".json", 1
    while os.path.exists(p_):
        n_ += 1
        p_ = f"{base}_{n_}.json"
    with open(p_, "w") as f_:
        json.dump(dict(stage=stage, outcome=outcome, error=str(err), traceback=traceback.format_exc(), provenance=provenance()), f_, default=_jd)
    return p_


def run_stage(stage, out, src, log=print, deviation=None):
    """One stage with its structured outcome: on a refusal or a failure (SystemExit) and on an exception, an attempt record, then raise."""
    try:
        if stage == "B":
            return stage_B(out, log=log, deviation=deviation)
        return getattr(sys.modules[__name__], f"stage_{stage}")(out, src, log=log)
    except SystemExit as err:
        _attempt(out, stage, err, "refused" if "refuses" in str(err) or "exists" in str(err) else "failed")
        raise
    except Exception as err:                                       # noqa: BLE001 -- recorded, then raised
        _attempt(out, stage, err, "exception")
        raise


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--stage", required=True, choices=["B", "G", "Z", "L", "S"])
    ap.add_argument("--out", default=OUT)
    ap.add_argument("--src", default=SRC)
    ap.add_argument("--battery-deviation", default=None)
    a = ap.parse_args()
    out, src = os.path.expanduser(a.out), os.path.expanduser(a.src)
    pw = u.power()
    print(f"  power: {pw['source']}")
    if pw["source"] != "AC" and not a.battery_deviation:
        raise SystemExit("not on AC power: a launch on battery needs a logged W4b-2l §11 deviation first (--battery-deviation, §8)")
    run_stage(a.stage, out, src, deviation=a.battery_deviation)


if __name__ == "__main__":
    main()
