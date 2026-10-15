#!/usr/bin/env python3
"""W4b-2r (docs/plans/2026-10-14-W4b-2r-resolved-first-wetting-prereg.md, §7 deviation 1): the resolved first-wetting comparison on
the free-outlet dry-loam window -- W4b-2c's K run (WL + M34, read only) against the banked free-outlet deck re-run under the same
forcing on [0, t_b], with free water, the fill's matrix water, the exchange by side layer and bottom, and onset / depletion
measured per trench row on both sides.

    B        tests/test_w4b2r.py (G-K inside), the network and cases suites, G-K1 - G-K6 on the archive        -> W4b2r_B.json
    R        R1 / R2 / R3: the deck feature_trench_tiltedv.py (unchanged) in fresh R<n>/, in parallel             -> W4b2r_R.json
    E        the meters on R1 - R3 and K_fo, G-R1 - G-R3, the gated and the measured quantities                   -> W4b2r_E.json
    summary  the combined reading and the predictions                                                         -> W4b2r_gates.json
    review   Codex's review of 2026-10-14 (record §12): the reviewed values from the archives, read only         -> W4b2r_review.json

The W4b-2c archive and the banked reference are read only. Every run directory is fresh (an existing one is moved aside, never
overwritten); a JSON once written is not rewritten, and a stage refuses to run over one. Stops (prereg §1): B fails -> nothing
native; R1 incomplete -> stop; a G-K identity fails -> stop; R2 or R3 incomplete -> every gated quantity "unreadable".

    PARFLOW_DIR=~/parflow/install caffeinate -s -i .venv/bin/python parflow/cases/w4b2r.py --stage R --out ~/parflow-runs/w4b2r
"""
import argparse
import glob
import json
import os
import subprocess
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "network")))

import w4b_ladder as w                                             # noqa: E402
import w4b2 as w2                                                  # noqa: E402
import w4b2c as c                                                  # noqa: E402
import w4b2n as n2                                                 # noqa: E402
import w4b1f_loam as fl                                            # noqa: E402
from pids_network.sidecar import parflow_host as ph                # noqa: E402

PREREG = "docs/plans/2026-10-14-W4b-2r-resolved-first-wetting-prereg.md"
OUT = os.path.expanduser("~/parflow-runs/w4b2r")
SRC_K = os.path.join(c.OUT, "K_fo")                                # W4b-2c's K run on FO (read only)
K_JSON = os.path.join(c.OUT, "W4b2c_K_fo.json")
BANKED = "loam_feat_w0.3_td0.3_fo_toe0.35_ic-150_sd0.6_h3_g48x20x48"
BANKED_ROOT = os.path.expanduser("~/parflow-runs/trench_v1/runs")
DECK = os.path.join(HERE, "feature_trench_tiltedv.py")
PHASES = ("storm", "rec")

# §2.4: the window, the endpoints (W4b-2c's eight to t_b) and the represented quantization
T_A, T_B = c.T_A, c.T_B
ENDPOINTS = tuple(float(e) for e in c.ENDPOINTS if e <= T_B + 1e-12)
REC_DUR = round(T_B - T_A, 6)
T_ON_REP = 0.107632                                                # F1: the represented onset chunk's end (P6)
EPS_T = 1e-9

# §2.1: the resolved runs
RUNS = dict(R1=dict(fm=9), R2=dict(fm=18), R3=dict(fm=9, tol="1e-8"))
CAP_MIN = dict(R=45, E=60)                                         # §5, soft

# §2.2: the resolved fill (columns 22-25, rows 0-19, layers 43-47) and its bins
FILL_C0, FILL_C1, FILL_K0, FILL_K1 = 22, 25, 43, 47
NROW, OUTLET_ROW = 19, 19
BINS = ("L47", "L46", "L45", "L44", "L43", "bottom")
BIN_LAYERS = (47, 46, 45, 44, 43)
BIN_DEPTH = (0.03125, 0.09375, 0.15625, 0.21875, 0.28125, 0.3125)
NEAR_C = (16, 31)                                                  # x 1.0-2.0 m
# §2.3: the represented construction
REP_COL, REP_NEAR, REP_BAND, REP_TOP = w.SUMP_COL, (4, 7), (43, 44, 45, 46), 47
N_F = w2.v4_capacities(-150.0)["n_f"]                              # the FILL's drainable porosity (the resolved F's); the
SEG_W, SEG_L, SEG_D = 0.25, 0.2, w.RC_D                            # represented channel's is 0.316670 (§12.1: rep_coefficient)
V_THR = N_F * SEG_W * SEG_L * 1e-3                                 # 1 mm of resolved free water in a row [m^3]; 1.216 mm represented
BOX_AREA = 12 * 0.25 * 20 * 0.2                                    # the rain-catching top surface [m^2]

# §3.3: the tolerances (prospective)
TOL_T4, TOL_T5 = 0.10, 0.0625
T6A_MIN, T6B_MIN_ROWS = 17, 3
A_MIN = 0.010
ONSET_MIN_ROWS = 10
GR2_REL = GR3_REL = 0.01
TOL_V = 1e-12


def tol_T1(t_res):
    return 0.10 * t_res + 0.003472


def tol_T2(A_res):
    return 0.10 * A_res


def tol_T3(F_res):
    return max(0.10 * F_res, 0.002)


def tol_T6b(t_res):
    return 0.10 * (t_res - T_A) + 0.020833


# ---- the runs' environments ------------------------------------------------------------------------------------------------
def run_env(key):
    """§2.1: the banked tag's environment (run_reference_set.env_from_tag) + PF_SUBSTEPS 20, one thread, and the run's knobs."""
    import run_reference_set as rrs
    env = rrs.env_from_tag(BANKED)
    env.update(PF_STORM_DUR=f"{T_A:g}", PF_REC_DUR=f"{REC_DUR:g}", PF_FRAME_MULT=str(RUNS[key]["fm"]), PF_SUBSTEPS="20", OMP_NUM_THREADS="1")
    if RUNS[key].get("tol"):
        env["PF_TOL"] = RUNS[key]["tol"]
    return env


def run_tag(key):
    """The deck's own tag for the run (its _sd / _rd / _tol / _fm suffixes, in the deck's order)."""
    i, j = BANKED.index("_sd0.6"), BANKED.index("_h3")
    tol = RUNS[key].get("tol")
    return BANKED[:i] + f"_sd{T_A:g}_rd{REC_DUR:g}" + (f"_tol{tol}" if tol else "") + f"_fm{RUNS[key]['fm']}" + BANKED[j:]


# ---- the resolved meters (pure) --------------------------------------------------------------------------------------------
def free_depth(p_b, dz, D):
    """§2.2: the free-water depth of a fill column from its bottom cell's pressure head, hydrostatic within the fill."""
    return np.clip(np.asarray(p_b, float) + 0.5 * dz, 0.0, D)


def frame_meter(press, satur, velx, vely, velz, g):
    """One frame's resolved meters (§2.2). press / satur (nz, ny, nx); velx (nz, ny, nx+1), vely (nz, ny+1, nx), velz (nz+1, ny, nx),
    + along each axis; g: dx, dy, dz, dzs, por, ss, vol. Per row j (all ny rows): the fill storage Wc (layers 43-47) and Wb (43-46),
    Wtheta (Wc's phi S part), the free water F; the exchange rates [m^3/d] by bin (BINS; + = out of the fill), net and split by sign
    per face cell; the along-fill rates y_j (face j | j+1, fill layers); the land-surface intake top_in and the face below layer 47
    in47 (+ = down, into the band). Scalars: the band's and the fill's y = 0 faces, the band's and all layers' face 18 | 19, the soil
    storage outside the fill (all, near strip), the pond (fill strip, elsewhere)."""
    p, s = np.asarray(press, float), np.asarray(satur, float)
    dx, dy, dz = float(g["dx"]), float(g["dy"]), float(g["dz"])
    dzs = np.asarray(g["dzs"], float)
    cells = (s * g["por"] + g["ss"] * s * p) * g["vol"]
    theta = s * g["por"] * g["vol"]
    cs, ks, kb = slice(FILL_C0, FILL_C1 + 1), slice(FILL_K0, FILL_K1 + 1), slice(FILL_K0, FILL_K1)
    fill = np.zeros(p.shape, bool)
    fill[ks, :, cs] = True
    near = np.zeros(p.shape, bool)
    near[:, :, NEAR_C[0]:NEAR_C[1] + 1] = True
    d = free_depth(p[FILL_K0, :, cs], dz * dzs[FILL_K0], SEG_D)
    ax = dy * dz * dzs
    lo = -np.asarray(velx, float)[:, :, FILL_C0] * ax[:, None]
    hi = np.asarray(velx, float)[:, :, FILL_C1 + 1] * ax[:, None]
    ny = p.shape[1]
    q_net, q_pos, q_neg = np.zeros((ny, 6)), np.zeros((ny, 6)), np.zeros((ny, 6))
    for b, k in enumerate(BIN_LAYERS):
        q_net[:, b] = lo[k] + hi[k]
        q_pos[:, b] = np.maximum(lo[k], 0.0) + np.maximum(hi[k], 0.0)
        q_neg[:, b] = np.minimum(lo[k], 0.0) + np.minimum(hi[k], 0.0)
    vz = np.asarray(velz, float)
    bot = -vz[FILL_K0, :, cs] * dx * dy
    q_net[:, 5], q_pos[:, 5], q_neg[:, 5] = bot.sum(axis=1), np.maximum(bot, 0.0).sum(axis=1), np.minimum(bot, 0.0).sum(axis=1)
    yf = np.asarray(vely, float)[:, :, cs] * (dx * dz * dzs)[:, None, None]
    pt = np.maximum(p[-1], 0.0) * dx * dy
    strip = np.zeros(pt.shape, bool)
    strip[:, cs] = True
    return dict(Wc=cells[ks, :, cs].sum(axis=(0, 2)), Wb=cells[kb, :, cs].sum(axis=(0, 2)), Wtheta=theta[ks, :, cs].sum(axis=(0, 2)),
                F=N_F * (dx * dy * d).sum(axis=1), q_net=q_net, q_pos=q_pos, q_neg=q_neg,
                top_in=(-vz[FILL_K1 + 1, :, cs] * dx * dy).sum(axis=1), in47=(-vz[FILL_K1, :, cs] * dx * dy).sum(axis=1),
                y=yf[ks, 1:, :].sum(axis=(0, 2)), y_band18=float(yf[kb, OUTLET_ROW, :].sum()), y0_band=float(yf[kb, 0, :].sum()),
                y0_fill=float(yf[ks, 0, :].sum()), y18_all=float(yf[:, OUTLET_ROW, :].sum()),
                S_soil=float(cells[~fill].sum()), S_near=float(cells[near & ~fill].sum()),
                pond_strip=float(pt[strip].sum()), pond_else=float(pt[~strip].sum()),
                vel_any=bool(np.any(velx) or np.any(vely) or np.any(velz)))


def cumulate(t, q, rule):
    """The cumulative integral of a per-frame rate series (frames on axis 0) from the first frame: 'right' = sum q(t_n) dt_n (exact
    for one implicit step a frame), 'trap' = the trapezoid."""
    t, q = np.asarray(t, float), np.asarray(q, float)
    dt = np.diff(t).reshape((-1,) + (1,) * (q.ndim - 1))
    if rule == "right":
        inc = q[1:] * dt
    elif rule == "trap":
        inc = 0.5 * (q[1:] + q[:-1]) * dt
    else:
        raise ValueError(f"unknown rule {rule!r}")
    out = np.zeros_like(q)
    out[1:] = np.cumsum(inc, axis=0)
    return out


def frame0(q):
    """§7 deviation 1 (e): ParFlow writes no flux at the initial frame; it takes frame 1's rates (w4b1f_loam.phase_meter)."""
    q = np.array(q, float, copy=True)
    q[0] = q[1]
    return q


def _rate(q, rule):
    return q if rule == "right" else frame0(q)


def _stack(frames):
    if isinstance(frames, dict):
        return frames
    keys = [k for k in frames[0] if k != "vel_any"]
    return {k: np.array([f[k] for f in frames]) for k in keys}


def band_closure(times, frames, rule="right"):
    """G-R2 (§3.2): the fill's band layers 43-46 over rows 0-18 on interior faces only -- in through the face below layer 47, out
    through the band sides, the bottom and the face 18 | 19, and the y = 0 face (no flow). resid = dW - (in - out), cumulative."""
    M, rows = _stack(frames), slice(0, NROW)
    Wb = M["Wb"][:, rows].sum(axis=1)
    qi = M["in47"][:, rows].sum(axis=1)
    qo = M["q_net"][:, rows, 1:6].sum(axis=(1, 2)) + M["y_band18"] - M["y0_band"]
    cin, cout = cumulate(times, _rate(qi, rule), rule), cumulate(times, _rate(qo, rule), rule)
    return dict(resid=(Wb - Wb[0]) - (cin - cout), inflow=cin, out=cout, dW=Wb - Wb[0])


def fill_closure(times, frames, rule="right"):
    """G-R3 (§3.2): the whole fill over rows 0-18, the land surface included: dW - (top_in - sides - bottom - y_18 + y_0)."""
    M, rows = _stack(frames), slice(0, NROW)
    Wc = M["Wc"][:, rows].sum(axis=1)
    qi = M["top_in"][:, rows].sum(axis=1)
    qo = M["q_net"][:, rows, :].sum(axis=(1, 2)) + M["y"][:, NROW - 1] - M["y0_fill"]
    cin, cout = cumulate(times, _rate(qi, rule), rule), cumulate(times, _rate(qo, rule), rule)
    return dict(resid=(Wc - Wc[0]) - (cin - cout), inflow=cin, out=cout, dW=Wc - Wc[0])


# ---- the comparison arithmetic (pure) ---------------------------------------------------------------------------------------
def distribution(a_rep, a_res):
    """§2.4: D = 1/2 sum_j |a_rep,j / A_rep - a_res,j / A_res|."""
    a_rep, a_res = np.asarray(a_rep, float), np.asarray(a_res, float)
    return float(0.5 * np.abs(a_rep / a_rep.sum() - a_res / a_res.sum()).sum())


def centroid(pos_bins):
    """§2.4: the depth centroid of the gross outward exchange over BINS."""
    a = np.asarray(pos_bins, float)
    return float((np.asarray(BIN_DEPTH) * a).sum() / a.sum()) if a.sum() > 0 else None


def events(times, V, thr, t_a, t_b):
    """§2.4 on a (times, rows) series: per row the onset (first time V >= thr, at or before t_a), the state at t_a, the depletion
    (first time after t_a with V < thr, given V >= thr at t_a), V >= thr at t_b, and the label."""
    t, V = np.asarray(times, float), np.asarray(V, float)
    ia = int(np.flatnonzero(np.abs(t - t_a) <= EPS_T)[0])
    ib = int(np.flatnonzero(np.abs(t - t_b) <= EPS_T)[0])
    out = dict(onset=[], depletion=[], state_ta=[], ponded_tb=[], label=[])
    for j in range(V.shape[1]):
        hit = np.flatnonzero(V[:ia + 1, j] >= thr)
        out["onset"].append(float(t[hit[0]]) if hit.size else None)
        wet_a = bool(V[ia, j] >= thr)
        out["state_ta"].append("ponded" if wet_a else "dry")
        dep = np.flatnonzero(V[ia + 1:ib + 1, j] < thr) if wet_a else np.array([], int)
        out["depletion"].append(float(t[ia + 1 + dep[0]]) if dep.size else None)
        out["ponded_tb"].append(bool(V[ib, j] >= thr))
        out["label"].append("dry at t_a" if not wet_a else ("depleted" if dep.size else "ponded at t_b"))
    return out


def trench_onsets(onsets):
    """§2.4: (t_on^1, t_on^1/2, rows with onset); the median takes a row without onset as +inf and is defined (not None) when at
    least ONSET_MIN_ROWS rows onset."""
    fin = sorted(x for x in onsets if x is not None)
    n = len(fin)
    t1 = fin[0] if fin else None
    vals = fin + [float("inf")] * (len(onsets) - n)
    th = vals[len(vals) // 2] if n >= ONSET_MIN_ROWS else None
    return t1, th, n


def readable(sigma, tol, rule, gr2):
    """§3.3 readability: the reference spread and (where it applies) the integration-rule difference at most a third of the
    tolerance, and G-R2 holding; a missing spread (R2 or R3 incomplete) is unreadable."""
    if sigma is None or not gr2:
        return False
    lim = tol / 3.0 * (1.0 + 1e-12)
    return bool(sigma <= lim and (rule is None or rule <= lim))


def _label(it):
    return it["id"] if it.get("e") is None else f"{it['id']}@{it['e']}"


def combined(items):
    """§3.5: 'disagrees' (any readable gated quantity outside its tolerance), else 'unreadable' (any unreadable), else 'agrees'."""
    bad = [_label(it) for it in items if it["readable"] and not it["within"]]
    if bad:
        return "disagrees", bad
    unr = [_label(it) for it in items if not it["readable"]]
    if unr:
        return "unreadable", unr
    return "agrees", []


# ---- the resolved reader ---------------------------------------------------------------------------------------------------
class ResRun:
    """A free-outlet deck run's raw frames (`<dir>/<name>_{storm,rec}.out.*`): the phase lengths, dump intervals and the
    recession's offset from the run's own keys."""

    def __init__(self, run_dir, name):
        self.dir, self.name = run_dir, name
        self.keys = {ph_: fl.pftcl_keys(os.path.join(run_dir, f"{name}_{ph_}.out.pftcl")) for ph_ in PHASES}
        self.dur = {ph_: float(self.keys[ph_]["TimingInfo.StopTime"]) for ph_ in PHASES}
        self.dump = {ph_: float(self.keys[ph_]["TimingInfo.DumpInterval"]) for ph_ in PHASES}
        self.offset = dict(storm=0.0, rec=self.dur["storm"])
        self.nframes = {ph_: len(glob.glob(os.path.join(run_dir, f"{name}_{ph_}.out.press.*.pfb"))) for ph_ in PHASES}
        k = self.keys["storm"]
        self.nx, self.ny, self.nz = (int(k[f"ComputationalGrid.N{a}"]) for a in "XYZ")
        self.dx, self.dy, self.dz = (float(k[f"ComputationalGrid.D{a}"]) for a in "XYZ")
        self._g = None

    def index(self):
        """[(phase, frame, t)] over the window: the storm's frames, then the recession's from frame 1 (its frame 0 is the storm's
        last state; §7 deviation 1 (e))."""
        out = [("storm", i, i * self.dump["storm"]) for i in range(self.nframes["storm"])]
        return out + [("rec", i, self.offset["rec"] + i * self.dump["rec"]) for i in range(1, self.nframes["rec"])]

    def geom(self):
        if self._g is None:
            k = self.keys["storm"]
            dzs = np.ones(self.nz)
            if k.get("Solver.Nonlinear.VariableDz", "False") == "True":
                dzs = np.array([float(k[f"Cell.{i}.dzScale.Value"]) for i in range(self.nz)])
            vol = (self.dx * self.dy * self.dz * dzs)[:, None, None] * np.ones((self.nz, self.ny, self.nx))
            rd = lambda f: fl._read_pfb(os.path.join(self.dir, f"{self.name}_storm.out.{f}.pfb"))
            self._g = dict(dx=self.dx, dy=self.dy, dz=self.dz, dzs=dzs, vol=vol, por=rd("porosity"), ss=rd("specific_storage"))
        return self._g

    def frame(self, ph_, i):
        b = os.path.join(self.dir, f"{self.name}_{ph_}.out")
        d = dict(press=fl._read_pfb(f"{b}.press.{i:05d}.pfb"), satur=fl._read_pfb(f"{b}.satur.{i:05d}.pfb"))
        shapes = dict(velx=(self.nz, self.ny, self.nx + 1), vely=(self.nz, self.ny + 1, self.nx), velz=(self.nz + 1, self.ny, self.nx))
        for v, shp in shapes.items():
            f = f"{b}.{v}.{i:05d}.pfb"
            d[v] = fl._read_pfb(f) if os.path.exists(f) else np.zeros(shp)
        return d

    def log(self, ph_):
        return os.path.join(self.dir, f"{self.name}_{ph_}.out.log")


def endpoint_frames(idx, endpoints=ENDPOINTS, strict=True):
    """{endpoint: (phase, frame, t)} with |t - e| <= 1e-9; a missing endpoint raises (strict) or maps to None."""
    t = np.array([x[2] for x in idx])
    out = {}
    for e in endpoints:
        hit = np.flatnonzero(np.abs(t - e) <= EPS_T)
        if not hit.size and strict:
            raise ValueError(f"no frame at {e}")
        out[e] = idx[int(hit[0])] if hit.size else None
    return out


def res_series(run, t_max=None, log=print):
    """The per-frame meters over the run's window (or its frames at t <= t_max), stacked; frames after t = 0 without a velocity
    field are listed."""
    idx = [x for x in run.index() if t_max is None or x[2] <= t_max + EPS_T]
    g = run.geom()
    frames, missing = [], []
    t0 = time.perf_counter()
    for n, (ph_, i, _t) in enumerate(idx):
        f = run.frame(ph_, i)
        m = frame_meter(f["press"], f["satur"], f["velx"], f["vely"], f["velz"], g)
        if i > 0 and not m["vel_any"]:
            missing.append([ph_, i])
        frames.append(m)
        if n and n % 200 == 0:
            log(f"    {run.name}: {n} / {len(idx)} frames ({time.perf_counter() - t0:.0f} s)")
    return dict(t=np.array([x[2] for x in idx]), idx=idx, M=_stack(frames), vel_missing=missing)


def res_at(S, rule):
    """The resolved quantities at every frame under one integration rule: per row W, F, G (rows 0-19), the cumulative exchange
    by bin (net, +, -), y, s; the soil storage change and the pond."""
    t, M = S["t"], S["M"]
    cum = {k: cumulate(t, _rate(M[k], rule), rule) for k in ("q_net", "q_pos", "q_neg", "top_in", "y", "y18_all")}
    W = M["Wc"] - M["Wc"][0]
    return dict(t=t, W=W, F=M["F"], G=W - M["F"], Wtheta=M["Wtheta"] - M["Wtheta"][0], a=cum["q_net"].sum(axis=2), a_bins=cum["q_net"],
                a_pos=cum["q_pos"], a_neg=cum["q_neg"], y=cum["y"], y18_all=cum["y18_all"], s=cum["top_in"],
                dS_soil=M["S_soil"] - M["S_soil"][0], dS_near=M["S_near"] - M["S_near"][0], pond_strip=M["pond_strip"], pond_else=M["pond_else"])


# ---- the represented readers (K_fo, read only) ------------------------------------------------------------------------------
def rep_load(kdir=SRC_K):
    """§2.3 + §7 deviation 1 (a): per chunk n and segment k -- a (seg_wet + seg_dry) dt, s = inflow dt, the retained E and its
    placement per band layer (x dt; layers 43-46 as the records' `band`), V_seg at the chunk boundaries; the chunk totals."""
    z = fl._npz(os.path.join(kdir, "coupled.npz"))
    R = n2._records(kdir)
    ret = c._retained_by_chunk(R["records"])
    t = np.asarray(z["times"], float)
    dt = np.diff(t)
    n = dt.size
    if sorted(ret) != list(range(n)):
        raise ValueError("the retained records do not cover the chunks")
    nseg = np.asarray(z["V_seg"]).shape[1]
    place = np.zeros((n, nseg, len(REP_BAND)))
    w_in, w_out, G = np.zeros((n, nseg)), np.zeros((n, nseg)), np.zeros((n, nseg))
    for k in range(n):
        for j, pl in enumerate(ret[k]["wl"]["placement"]):
            if pl is not None:
                place[k, j] = np.asarray(pl, float) * dt[k]
        bk = ret[k]["wl"]["books"]                                       # §12.6: the booked march's directional volumes [m^3]
        w_in[k] = [0.0 if x is None else float(x) for x in bk["wet_in"]]
        w_out[k] = [0.0 if x is None else float(x) for x in bk["wet_out"]]
        G[k] = [0.0 if x is None else float(x) for x in bk["G"]]
    return dict(z=z, ret=ret, band=list(R["band"]), t=t, dt=dt, w_in=w_in, w_out=w_out, G=G,
                a=(np.asarray(z["seg_wet"], float)[1:] + np.asarray(z["seg_dry"], float)[1:]) * dt[:, None],
                s=np.array([np.asarray(ret[k]["inflow"], float) * dt[k] for k in range(n)]),
                E=np.array([np.asarray(ret[k]["E"], float) for k in range(n)]), place=place, V=np.asarray(z["V_seg"], float),
                A=np.asarray(z["exchange_rate"], float)[1:] * dt, I=np.asarray(z["network_inflow"], float)[1:],
                Q=np.asarray(z["outlet_vol"], float)[1:], Roff=np.asarray(z["runoff_rate"], float)[1:] * dt)


def _ck(kdir, n):
    return np.load(os.path.join(kdir, "checkpoints", f"c{n:04d}.npz"), allow_pickle=True)["ck"].item()


def _ck_end(kdir, i, ret):
    """W4b-2q (prereg §10 deviation 1 (d)): boundary i's pending from the archive without its checkpoint -- the retained record of
    chunk i - 1's `capture_diag_m3` (the read-back's arithmetic on the retained iterate's host state: equal to the checkpoint's
    removed_prev on all 105 K_fo boundaries) and the host's subsurf_out from the previous checkpoint (ParFlowHost never
    increments it)."""
    prev = _ck(kdir, i)
    return dict(removed_prev={int(k): float(v) for k, v in ret[i - 1]["capture_diag_m3"].items()},
                host=dict(subsurf_out=float(prev["host"]["subsurf_out"])), synthetic="capture_diag_m3 of the last retained record")


def _ck_at(kdir, i, ret=None):
    """The chunk-start record of boundary i (checkpoint c<i+1>). A run that ends at its last boundary has no checkpoint there:
    _ck_end reads it (W4b-2q). Every boundary that has a checkpoint reads it, as before."""
    if os.path.exists(os.path.join(kdir, "checkpoints", f"c{i + 1:04d}.npz")):
        return _ck(kdir, i + 1)
    ret = ret if ret is not None else c._retained_by_chunk(n2._records(kdir)["records"])
    if i < 1 or (i - 1) not in ret or i in ret:
        raise FileNotFoundError(f"no checkpoint c{i + 1:04d} in {kdir} and boundary {i} is not the run's last")
    return _ck_end(kdir, i, ret)


def rep_state(kdir, i, z=None):
    """The host state (press, satur, pond) at times[i]: the checkpoint at the start of chunk i (§7 deviation 1 (b)), or
    coupled.npz's final state after the last chunk."""
    n_ck = len(glob.glob(os.path.join(kdir, "checkpoints", "c*.npz")))
    if i < n_ck:
        h = _ck(kdir, i + 1)["host"]
        satur = h["satur"]
        if satur is None:                                              # before the first chunk: the host's _satur_now, from the IC
            satur = ph.saturation_of_pressure(w2.v4_cfg("loam", "rc_fo"), np.asarray(h["press"]))
        return dict(t=float(h["t"]), k=int(h["k"]), press=np.asarray(h["press"]), satur=np.asarray(satur), pond=np.asarray(h["pond"]))
    z = z if z is not None else fl._npz(os.path.join(kdir, "coupled.npz"))
    return dict(t=float(np.asarray(z["times"])[-1]), k=None, press=np.asarray(z["press"]), satur=np.asarray(z["satur"]), pond=np.asarray(z["pond"]))


def _rel_ok(x, y, rel=1e-9, floor=1e-18):
    return abs(float(x) - float(y)) <= rel * abs(float(y)) + floor


def census_V(V, tol=TOL_V):
    """G-K6: onset (V0 <= tol < V_end) and depletion (V0 > tol >= V_end) per chunk and segment from V_seg at the boundaries."""
    out = []
    for k in range(V.shape[0] - 1):
        for j in range(V.shape[1]):
            V0, Ve = V[k, j], V[k + 1, j]
            if V0 <= tol and Ve > tol:
                out.append(("onset", j, k))
            if V0 > tol and Ve <= tol:
                out.append(("depletion", j, k))
    return out


def gk_all(kdir=SRC_K, kjson=K_JSON):
    """G-K1 - G-K6 (§3.1, §7 deviation 1 (a), (b)) on the K_fo archive."""
    X = rep_load(kdir)
    K = json.load(open(kjson))
    t, z = X["t"], X["z"]
    out = {}
    # G-K1: the integrated transfers at the eight endpoints from the per-segment readers
    rows = []
    for e in ENDPOINTS:
        i = int(np.flatnonzero(np.abs(t - e) <= EPS_T)[0])
        mine = dict(A=float(X["a"][:i].sum()), I=float(X["s"][:i].sum()), Q=float(X["Q"][:i].sum()), Roff=float(X["Roff"][:i].sum()),
                    V_tot=float(X["V"][i].sum()))
        arch = K["integrated"][str(e)]
        rows.append(dict(e=e, diff={q: mine[q] - float(arch[q]) for q in mine}))
    worst = max(abs(v) for r in rows for v in r["diff"].values())
    out["G-K1"] = dict(pass_=bool(worst <= TOL_V), max_abs_m3=worst, rows=rows)
    # G-K2 / G-K3: per chunk
    d2 = [abs(X["a"][n].sum() - X["A"][n]) / max(abs(X["A"][n]), 1e-300) for n in range(t.size - 1)]
    out["G-K2"] = dict(pass_=bool(all(_rel_ok(X["a"][n].sum(), X["A"][n]) for n in range(t.size - 1))), max_rel=float(max(d2)))
    d3 = [abs(X["s"][n].sum() - X["I"][n]) / max(abs(X["I"][n]), 1e-300) for n in range(t.size - 1)]
    out["G-K3"] = dict(pass_=bool(all(_rel_ok(X["s"][n].sum(), X["I"][n]) for n in range(t.size - 1))), max_rel=float(max(d3)),
                       chunks_nonzero=int(np.count_nonzero(X["I"])))
    # G-K4: placement sums to E per segment (m^3/d), and against the exchange the archive books (reported)
    pr = X["place"] / X["dt"][:, None, None]
    ok4 = all(_rel_ok(pr[n, j].sum(), X["E"][n, j]) for n in range(pr.shape[0]) for j in range(pr.shape[1]))
    out["G-K4"] = dict(pass_=bool(ok4 and X["band"] == list(REP_BAND)), band=X["band"],
                       max_abs_rate=float(np.abs(pr.sum(axis=2) - X["E"]).max()),
                       vs_seg_wet_dry_max_abs_m3=float(np.abs(X["place"].sum(axis=2) - X["a"]).max()))
    # G-K5a - c: the checkpoints
    cfg = w2.v4_cfg("loam", "rc_fo")
    n_ck = len(glob.glob(os.path.join(kdir, "checkpoints", "c*.npz")))
    a_bad = []
    for n in range(1, n_ck + 1):
        ck = _ck(kdir, n)
        if not (abs(float(ck["t"]) - t[n - 1]) <= 1e-12 and abs(float(ck["host"]["t"]) - t[n - 1]) <= 1e-12 and int(ck["host"]["k"]) == n - 1):
            a_bad.append(n)
    out["G-K5a"] = dict(pass_=bool(n_ck == t.size - 1 and not a_bad), checkpoints=n_ck, bad=a_bad[:20])
    crow = json.loads(str(z["rows"]))
    st = [rep_state(kdir, i, z) for i in range(t.size)]
    worst5 = dict(dS=0.0, dPond=0.0, dS_ss=0.0)
    for n in range(t.size - 1):
        a, b = st[n], st[n + 1]
        got = dict(dS=ph.storage_of(cfg, b["satur"]) - ph.storage_of(cfg, a["satur"]),
                   dPond=float(b["pond"].sum() * cfg.area) - float(a["pond"].sum() * cfg.area),
                   dS_ss=ph.specific_storage_change(cfg, a["press"], a["satur"], b["press"], b["satur"]))
        for q in worst5:
            worst5[q] = max(worst5[q], abs(got[q] - float(crow[n][q])))
    chunk_ok = all(int(crow[n]["chunk"]) == n and abs(float(crow[n]["t0"]) - t[n]) <= 1e-12 for n in range(t.size - 1))
    out["G-K5b"] = dict(pass_=bool(chunk_ok and len(crow) == t.size - 1 and max(worst5.values()) <= TOL_V), max_abs_m3=worst5,
                        rows_match_chunks=bool(chunk_ok))
    led = fl._json(z, "coupler_ledger")
    sdS = float(sum(float(r_["dS"]) for r_ in crow))
    out["G-K5c"] = dict(pass_=bool(_rel_ok(sdS, led["dS_host"], floor=0.0)), sum_dS=sdS, ledger_dS_host=float(led["dS_host"]))
    # G-K6: the V > 0 census against K3's onset and depletion events
    mine = sorted(census_V(X["V"]))
    k3 = K["K3"]
    theirs = sorted((x["kind"], int(x["seg"]), int(x["k"])) for x in k3["events"] if x["kind"] in ("onset", "depletion"))
    complete = len(k3["events"]) < 2000
    counts_ok = all(sum(1 for x in mine if x[0] == kind) == int(k3["counts"].get(kind, 0)) for kind in ("onset", "depletion"))
    out["G-K6"] = dict(pass_=bool(counts_ok and (mine == theirs if complete else True)), mine=len(mine), k3=len(theirs), counts_ok=counts_ok,
                       k3_events_complete=complete)
    out["pass_"] = all(v["pass_"] for v in out.values())
    return out


def directional_place(place, i):
    """§12.6 (Codex review 2026-10-14): the placement (chunk, seg, layer) [m^3] over chunks 0..i-1 split by sign PER CHUNK, then
    summed: (out of the fill, into it). The reader at 49b842a summed first, so a reversal across chunks cancelled in both."""
    p = np.asarray(place, float)[:i]
    return np.maximum(p, 0.0).sum(axis=0), np.minimum(p, 0.0).sum(axis=0)


def layer_bins(pl):
    """(seg, band layer 43..46) -> (seg, BINS): the represented construction places nothing in L47 or the bottom."""
    pl = np.asarray(pl, float)
    b = np.zeros((pl.shape[0], len(BINS)))
    for li, k in enumerate(REP_BAND):
        b[:, BIN_LAYERS.index(k)] = pl[:, li]
    return b


def directional_books(w_in, w_out, G, i):
    """§12.6: the booked march's directional volumes per segment over chunks 0..i-1 [m^3] -- within-chunk reversals included:
    (fill -> soil = the wet model's gross into the soil, soil -> fill = minus its gross out of it and the dry part's)."""
    return np.asarray(w_in, float)[:i].sum(axis=0), -(np.asarray(w_out, float)[:i] + np.asarray(G, float)[:i]).sum(axis=0)


def rep_at(kdir=SRC_K, endpoints=ENDPOINTS):
    """The represented quantities at each endpoint (§2.3): per segment V, a, a by band layer, s; A, I, Q, Roff; the host's soil
    storage change (all, near strip), the top cells' gain and pond over the fill, and the pond elsewhere."""
    X = rep_load(kdir)
    t, z = X["t"], X["z"]
    cfg = w2.v4_cfg("loam", "rc_fo")
    shape = np.asarray(z["press"]).shape
    vol = cfg.dx * cfg.dy * np.asarray(cfg.thick_k(), float)[:, None, None] * np.ones(shape)
    por, ss = np.full(shape, ph.vg_of(cfg).theta_s), np.full(shape, ph.SS)
    soil = w2.v4_soil_mask(cfg, "rc_fo")
    near = np.zeros(shape, bool)
    near[:, :, REP_NEAR[0]:REP_NEAR[1] + 1] = True
    top = np.zeros(shape, bool)
    top[REP_TOP, :NROW, REP_COL] = True
    tmask = np.zeros(shape[1:], bool)
    tmask[:NROW, REP_COL] = True
    S = lambda st, m: fl.storage(st["press"], st["satur"], por, ss, vol, m)
    st0 = rep_state(kdir, 0, z)
    base = dict(soil=S(st0, soil), near=S(st0, soil & near), top=S(st0, top))
    out = {}
    for e in endpoints:
        i = int(np.flatnonzero(np.abs(t - e) <= EPS_T)[0])
        st = rep_state(kdir, i, z)
        pos, neg = directional_place(X["place"], i)                      # §12.6: split per chunk, then summed (seg, layer 43..46)
        b_pos, b_neg = layer_bins(pos), layer_bins(neg)
        bins = b_pos + b_neg
        s_out, s_in = directional_books(X["w_in"], X["w_out"], X["G"], i)
        out[e] = dict(i=i, V=X["V"][i].tolist(), a=X["a"][:i].sum(axis=0).tolist(), a_bins=bins.tolist(),
                      a_pos_bins=b_pos.sum(axis=0).tolist(), a_neg_bins=b_neg.sum(axis=0).tolist(),
                      a_pos_sub=s_out.tolist(), a_neg_sub=s_in.tolist(),
                      s=X["s"][:i].sum(axis=0).tolist(), A=float(X["a"][:i].sum()), I=float(X["s"][:i].sum()), Q=float(X["Q"][:i].sum()),
                      Roff=float(X["Roff"][:i].sum()), V_tot=float(X["V"][i].sum()),
                      dS_soil=S(st, soil) - base["soil"], dS_near=S(st, soil & near) - base["near"], top_gain=S(st, top) - base["top"],
                      pond_top=float(st["pond"][tmask].sum() * cfg.area), pond_else=float(st["pond"][~tmask].sum() * cfg.area))
    ev = events(t, X["V"], V_THR, T_A, T_B)
    ev_gt0 = events(t, X["V"], TOL_V * (1 + 1e-9), T_A, T_B)
    return dict(at=out, events=ev, events_gt0=ev_gt0, onsets=trench_onsets(ev["onset"][:NROW]))


# ---- the comparison ----------------------------------------------------------------------------------------------------------
def _res_quantities(S, endpoints=ENDPOINTS):
    """One resolved run's gated inputs and measured series at the endpoints, under both rules (right is primary)."""
    Q = dict(rules={})
    ix = {e: int(np.flatnonzero(np.abs(S["t"] - e) <= EPS_T)[0]) for e in endpoints}
    for rule in ("right", "trap"):
        r = res_at(S, rule)
        Q["rules"][rule] = {e: dict(a=r["a"][n, :NROW].tolist(), A=float(r["a"][n, :NROW].sum()),
                                    a_pos_bins=r["a_pos"][n, :NROW].sum(axis=0).tolist(), a_neg_bins=r["a_neg"][n, :NROW].sum(axis=0).tolist(),
                                    a_net_bins=r["a_bins"][n, :NROW].sum(axis=0).tolist(), s=float(r["s"][n, :NROW].sum()),
                                    y18=float(r["y"][n, NROW - 1]), y18_all=float(r["y18_all"][n]),
                                    row19=dict(W=float(r["W"][n, OUTLET_ROW]), F=float(r["F"][n, OUTLET_ROW]), G=float(r["G"][n, OUTLET_ROW]),
                                               a=float(r["a"][n, OUTLET_ROW])))
                            for e, n in ix.items()}
    r = res_at(S, "right")
    Q["state"] = {e: dict(F=r["F"][n, :NROW].tolist(), F_sum=float(r["F"][n, :NROW].sum()), W_sum=float(r["W"][n, :NROW].sum()),
                          G_sum=float(r["G"][n, :NROW].sum()), W_all=float(r["W"][n].sum()), Wtheta_all=float(r["Wtheta"][n].sum()),
                          dS_soil=float(r["dS_soil"][n]), dS_near=float(r["dS_near"][n]), pond_strip=float(r["pond_strip"][n]),
                          pond_else=float(r["pond_else"][n])) for e, n in ix.items()}
    Q["events"] = events(S["t"], r["F"][:, :NROW], V_THR, T_A, T_B)
    Q["onsets"] = trench_onsets(Q["events"]["onset"])
    hit = np.flatnonzero(np.abs(S["t"] - T_ON_REP) <= EPS_T)
    Q["G_at_rep_onset"] = float(r["G"][int(hit[0]), :NROW].sum()) if hit.size else None
    cl = {rule: dict(band=band_closure(S["t"], S["M"], rule), fill=fill_closure(S["t"], S["M"], rule)) for rule in ("right", "trap")}
    Q["closure"] = {rule: {e: dict(band_resid=float(v["band"]["resid"][n]), band_in=float(v["band"]["inflow"][n]),
                                   fill_resid=float(v["fill"]["resid"][n]), fill_in=float(v["fill"]["inflow"][n])) for e, n in ix.items()}
                    for rule, v in cl.items()}
    Q["GR2"] = {e: bool(abs(x["band_resid"]) <= GR2_REL * abs(x["band_in"])) for e, x in Q["closure"]["right"].items()}
    Q["GR3"] = {e: bool(abs(x["fill_resid"]) <= GR3_REL * abs(x["fill_in"])) for e, x in Q["closure"]["right"].items()}
    return Q


def _spread(vals):
    """sigma_ref = max(|R2 - R1|, |R3 - R1|); None when R2 or R3 is missing; inf when the quantity exists on one run only."""
    v1, v2, v3 = vals
    if v2 is _MISSING or v3 is _MISSING:
        return None
    out = 0.0
    for v in (v2, v3):
        if (v is None) != (v1 is None):
            return float("inf")
        if v is not None:
            out = max(out, abs(v - v1))
    return out


_MISSING = object()


def compare(res, rep):
    """§3.3: the gated items (id, e, values, tolerance, sigma, rule difference, readable, within) from the resolved runs' quantities
    {R1, R2, R3} (R2 / R3 may be None = incomplete) and the represented ones."""
    R1 = res["R1"]
    get = lambda f: [f(res[k]) if res.get(k) is not None else _MISSING for k in ("R1", "R2", "R3")]
    gr2 = R1["GR2"]
    items = []
    # T1a / T1b
    on_rep = rep["onsets"]
    win_a = all(gr2[e] for e in ENDPOINTS if e <= T_A + EPS_T)
    for tid, pos in (("T1a", 0), ("T1b", 1)):
        vals = get(lambda Q: Q["onsets"][pos])
        t_res, t_rep = vals[0], on_rep[pos]
        if tid == "T1b" and (on_rep[2] < ONSET_MIN_ROWS or R1["onsets"][2] < ONSET_MIN_ROWS):
            items.append(dict(id=tid, e=None, defined=False, rep=t_rep, res=t_res, readable=None, within=None))
            continue
        tol = tol_T1(t_res) if t_res is not None else None
        within = bool(t_res is not None and t_rep is not None and abs(t_rep - t_res) <= tol)
        sig = _spread(vals)
        items.append(dict(id=tid, e=None, defined=True, rep=t_rep, res=t_res, tol=tol, sigma=sig,
                          readable=bool(tol is not None and readable(sig, tol, None, win_a)), within=within))
    # T2 / T3 at each endpoint
    for e in ENDPOINTS:
        A_res = R1["rules"]["right"][e]["A"]
        if A_res >= A_MIN:
            tol = tol_T2(A_res)
            sig = _spread(get(lambda Q: Q["rules"]["right"][e]["A"]))
            rd = abs(R1["rules"]["trap"][e]["A"] - A_res)
            A_rep = rep["at"][e]["A"]
            items.append(dict(id="T2", e=e, rep=A_rep, res=A_res, tol=tol, sigma=sig, rule=rd, readable=readable(sig, tol, rd, gr2[e]),
                              within=bool(abs(A_rep - A_res) <= tol)))
        F_res = R1["state"][e]["F_sum"]
        tol = tol_T3(F_res)
        sig = _spread(get(lambda Q: Q["state"][e]["F_sum"]))
        V_rep = rep["at"][e]["V_tot"]
        items.append(dict(id="T3", e=e, rep=V_rep, res=F_res, tol=tol, sigma=sig, readable=readable(sig, tol, None, gr2[e]),
                          within=bool(abs(V_rep - F_res) <= tol)))
    # T4 / T5 at t_a and t_b
    for e in (T_A, T_B):
        a_rep = np.asarray(rep["at"][e]["a"][:NROW])
        Dv = lambda Q, rule="right": distribution(a_rep, Q["rules"][rule][e]["a"])
        D1 = Dv(R1)
        sig = _spread(get(Dv))
        rd = abs(Dv(R1, "trap") - D1)
        items.append(dict(id="T4", e=e, rep=None, res=D1, D=D1, tol=TOL_T4, sigma=sig, rule=rd, readable=readable(sig, TOL_T4, rd, gr2[e]),
                          within=bool(D1 <= TOL_T4)))
        z_rep = centroid(rep["at"][e]["a_pos_bins"])
        zv = lambda Q, rule="right": centroid(Q["rules"][rule][e]["a_pos_bins"])
        z1 = zv(R1)
        sig = _spread(get(zv))
        rd = abs(zv(R1, "trap") - z1) if z1 is not None and zv(R1, "trap") is not None else None
        ok = z_rep is not None and z1 is not None
        items.append(dict(id="T5", e=e, rep=z_rep, res=z1, tol=TOL_T5, sigma=sig, rule=rd, readable=bool(ok and readable(sig, TOL_T5, rd, gr2[e])),
                          within=bool(ok and abs(z_rep - z1) <= TOL_T5)))
    # T6a: the row state at t_b
    pt_rep = rep["events"]["ponded_tb"][:NROW]
    pt = get(lambda Q: Q["events"]["ponded_tb"])
    same = sum(1 for a, b in zip(pt_rep, pt[0]) if a == b)
    diff = None if any(x is _MISSING for x in pt) else max(sum(1 for a, b in zip(pt[0], x) if a != b) for x in pt[1:])
    items.append(dict(id="T6a", e=T_B, rep=pt_rep, res=pt[0], same_rows=same, sigma_rows=diff,
                      readable=bool(diff is not None and diff <= 1 and gr2[T_B]), within=bool(same >= T6A_MIN)))
    # T6b: the depletion times on rows depleting on both sides
    dep_rep, dep = rep["events"]["depletion"][:NROW], get(lambda Q: Q["events"]["depletion"])
    rows = [j for j in range(NROW) if dep_rep[j] is not None and dep[0][j] is not None]
    win_b = all(gr2[e] for e in ENDPOINTS if e > T_A + EPS_T)
    t6b = dict(rows=rows, exercised=len(rows) >= T6B_MIN_ROWS)
    if t6b["exercised"]:
        for j in rows:
            tol = tol_T6b(dep[0][j])
            sig = _spread([x[j] if x is not _MISSING else _MISSING for x in dep])
            items.append(dict(id="T6b", e=f"row{j}", rep=dep_rep[j], res=dep[0][j], tol=tol, sigma=sig, readable=readable(sig, tol, None, win_b),
                              within=bool(abs(dep_rep[j] - dep[0][j]) <= tol)))
    gated = [it for it in items if it.get("defined", True)]
    verdict, lst = combined(gated)
    return dict(items=items, T6b=t6b, reading=verdict, on=lst)


def measured(res, rep, extractor=None, banked=None):
    """§3.4: the measured (not gated) quantities, R1 against K_fo at each endpoint."""
    R1, out = res["R1"], {}
    for e in ENDPOINTS:
        r, st, a = R1["rules"]["right"][e], R1["state"][e], rep["at"][e]
        pos = np.asarray(r["a_pos_bins"])
        out[str(e)] = dict(
            M_G=dict(G_res=st["G_sum"], F_res=st["F_sum"], W_res=st["W_sum"], V_rep=a["V_tot"], V_minus_F=a["V_tot"] - st["F_sum"],
                     V_minus_W=a["V_tot"] - st["W_sum"]),
            M_top=dict(V_plus_top_rep=a["V_tot"] + a["top_gain"], top_gain_rep=a["top_gain"], W_res=st["W_sum"]),
            M_s=dict(s_res=r["s"], I_rep=a["I"], GR3=R1["GR3"][e]),
            M_Q=dict(y18_res=r["y18"], y18_all_res=r["y18_all"], Q_rep=a["Q"]),
            M_Roff=dict(Roff_rep=a["Roff"], edge_res=(extractor or {}).get("edge", {}).get(str(e))),
            M_layer=dict(res_pos=r["a_pos_bins"], res_neg=r["a_neg_bins"], res_net=r["a_net_bins"], rep_pos=a["a_pos_bins"], rep_neg=a["a_neg_bins"],
                         res_shares=(dict(top=float(pos[0] / pos.sum()), band=float(pos[1:5].sum() / pos.sum()), bottom=float(pos[5] / pos.sum()))
                                     if pos.sum() > 0 else None)),
            M_S=dict(dS_soil_res=st["dS_soil"], dS_soil_rep=a["dS_soil"], dS_near_res=st["dS_near"], dS_near_rep=a["dS_near"],
                     d_soil=a["dS_soil"] - st["dS_soil"], d_A=a["A"] - r["A"], rain_to_date=0.5 * BOX_AREA * min(e, T_A)),
            M_pond=dict(strip_res=st["pond_strip"], else_res=st["pond_else"], top_rep=a["pond_top"], else_rep=a["pond_else"]),
            M_row19=r["row19"])
    out["M_G_at_rep_onset"] = dict(t=T_ON_REP, G_res=R1["G_at_rep_onset"])
    out["M_K3"] = dict(onset_gt0=rep["events_gt0"]["onset"][:NROW], onset_thr=rep["events"]["onset"][:NROW])
    out["M_banked"] = banked
    out["extractor"] = extractor
    return out


# ---- the stages ------------------------------------------------------------------------------------------------------------------
# ---- the Codex review of 2026-10-14 (record §12; read only, no native run) ------------------------------------------------
REVIEW = "validation/sanity/W4b-2w-2c-2r_critical_review__2026-10-14.md"
HYDRO_T = (0.083328, 0.156240, T_A, T_B)                           # early wetting, near the resolved onset, rain-off, t_b


def rep_coefficient(kjson=K_JSON):
    """§12.1: the represented channel's n_f as constructed (w4b2.v4_kw -> w4b_ladder.chain: S_eff / (w D L_total), S_eff = S_fo -
    C_top), beside the fill's drainable porosity N_F that the registration used on both sides; the 1 mm threshold in each; the
    archived run's V_max_total as the check (None without the archive)."""
    psi, cfg, S_eff, kw = w2.v4_kw("loam", "dry", "rc_fo", "L1")
    built = w.chain(cfg, "rc_fo", S_eff, profile=kw["profile"])
    net, info = built[0], built[6]
    nfs = {float(sg.n_f) for sg in net.segments}
    if len(nfs) != 1:
        raise ValueError(f"the channels do not share one n_f: {sorted(nfs)}")
    n_f = nfs.pop()
    cap = w2.v4_capacities(psi)
    C = dict(n_f=n_f, n_f_fill=N_F, ratio=n_f / N_F, S_eff=S_eff, S_fo=cap["S_fo"], C_top=cap["S_fo"] - S_eff, w=float(net.segments[0].w),
             D=float(info["D"]), L_total=float(info["L_total"]), V_max_total=float(info["V_max_total"]), V_thr=n_f * SEG_W * SEG_L * 1e-3,
             thr_mm_registered=V_THR / (n_f * SEG_W * SEG_L) * 1e3, check=None)
    if kjson and os.path.exists(kjson):
        arch = float(json.load(open(kjson))["coupled"]["V_max_total_m3"])
        C["check"] = dict(archived_V_max_total=arch, diff=C["V_max_total"] - arch, pass_=bool(abs(C["V_max_total"] - arch) <= 1e-15))
    return C


def zero_crossing_depth(p, zc, D):
    """§12.4: one fill column's free-water depth at its pressure-zero crossing, linear between cell centres (p (nk,) from the
    bottom up, zc the centres' heights above the fill bottom). An unsaturated bottom cell takes the registered bottom
    extrapolation; a column saturated to its top cell takes zc_top + p_top, capped at D."""
    p, zc = np.asarray(p, float), np.asarray(zc, float)
    if p[0] < 0.0:
        return float(free_depth(p[0], 2.0 * zc[0], D))
    neg = np.flatnonzero(p < 0.0)
    if not neg.size:
        return float(min(zc[-1] + p[-1], D))
    k = int(neg[0])
    return float(zc[k - 1] + p[k - 1] / (p[k - 1] - p[k]) * (zc[k] - zc[k - 1]))


def head_spread(p, zc):
    """§12.4: per fill column, max - min over its layers of the head p + z (p (nk, ...), zc (nk,)) [m]."""
    p = np.asarray(p, float)
    H = p + np.asarray(zc, float).reshape((-1,) + (1,) * (p.ndim - 1))
    return H.max(axis=0) - H.min(axis=0)


def prefix_lead(q, sc, h, inflow):
    """§12.5: the soil's cumulative uptake under a wall profile q (per step, model units) x sc over steps h [d], against the
    network's uniform delivery at `inflow` [m^3/d]: the lead per step end, its maximum, when, and the end-of-chunk difference."""
    h = np.asarray(h, float)
    up = np.cumsum(np.asarray(q, float) * float(sc) * h)
    tt = np.cumsum(h)
    lead = up - float(inflow) * tt
    i = int(np.argmax(lead))
    return dict(lead=lead.tolist(), max=float(lead[i]), at=float(tt[i]), i=i, end=float(lead[-1]))


def domain_budget(parts, outflow, rain):
    """§12.3: rain minus every inventory change in `parts` and the external outflow [m^3]."""
    acc = float(sum(parts.values())) + float(outflow)
    return dict(parts={k: float(v) for k, v in parts.items()}, outflow=float(outflow), rain=float(rain), accounted=acc, resid=float(rain) - acc)


def _rain_to(e):
    return sum(rate * max(0.0, min(e, t1) - t0) for (t0, t1, rate) in c.SCHEDULE) * BOX_AREA


def _ix(t, e, tol=EPS_T):
    hit = np.flatnonzero(np.abs(np.asarray(t, float) - e) <= tol)
    if not hit.size:
        raise ValueError(f"no time at {e}")
    return int(hit[0])


def review_free_water(E, C, kdir=SRC_K):
    """§12.1: the represented V against the resolved F as registered and with the represented coefficient (the same depth); the
    represented events at its actual 1 mm against the registered threshold (1.216 mm)."""
    X = rep_load(kdir)
    t = X["t"]
    rows = {}
    for e in ENDPOINTS:
        V = float(X["V"][_ix(t, e)].sum())
        F = float(E["resolved"]["R1"]["state"][str(e)]["F_sum"])
        Fr = F * C["ratio"]
        rows[str(e)] = dict(V_rep=V, F_res=F, F_res_rep_coeff=Fr, V_over_F=(V / F if F > 0 else None), V_over_F_rep_coeff=(V / Fr if Fr > 0 else None),
                            within_T3_tol_registered=bool(abs(V - F) <= tol_T3(F)), within_T3_tol_rep_coeff=bool(abs(V - Fr) <= tol_T3(Fr)))
    ev_reg = events(t, X["V"], V_THR, T_A, T_B)
    ev_1 = events(t, X["V"], C["V_thr"], T_A, T_B)
    return dict(rows=rows, onset_rows_registered=ev_reg["onset"][:NROW], onset_rows_1mm=ev_1["onset"][:NROW],
                onsets_registered=trench_onsets(ev_reg["onset"][:NROW]), onsets_1mm=trench_onsets(ev_1["onset"][:NROW]),
                registered_events_reproduce=bool(_js(ev_reg["onset"][:NROW]) == E["represented"]["events"]["onset"][:NROW]),
                labels_1mm=ev_1["label"][:NROW], labels_same=bool(ev_reg["label"][:NROW] == ev_1["label"][:NROW]),
                depletion_same=bool(ev_reg["depletion"][:NROW] == ev_1["depletion"][:NROW]))


def rep_budget(kdir=SRC_K, endpoints=ENDPOINTS):
    """review_budget's represented part (W4b-2q: a reader given the run directory; the default reads K_fo as before)."""
    X = rep_load(kdir)
    t, z = X["t"], X["z"]
    cfg = w2.v4_cfg("loam", "rc_fo")
    shape = np.asarray(z["press"]).shape
    vol = cfg.dx * cfg.dy * np.asarray(cfg.thick_k(), float)[:, None, None] * np.ones(shape)
    por, ss = np.full(shape, ph.vg_of(cfg).theta_s), np.full(shape, ph.SS)
    soil, sealed = w2.v4_soil_mask(cfg, "rc_fo"), cfg.sealed_mask()
    top = np.zeros(shape, bool)
    top[REP_TOP, :NROW, REP_COL] = True
    if (soil & sealed).any() or (soil & top).any() or (sealed & top).any() or not (soil | sealed | top).all():
        raise ValueError("the represented masks do not partition the host")
    S = lambda st, m: fl.storage(st["press"], st["satur"], por, ss, vol, m)
    st0 = rep_state(kdir, 0, z)
    base = {q: S(st0, m) for q, m in (("soil", soil), ("top", top), ("sealed", sealed))}
    pond0 = float(st0["pond"].sum() * cfg.area)
    rep = {}
    for e in endpoints:
        i = _ix(t, e)
        st = rep_state(kdir, i, z)
        pend = float(sum(_ck_at(kdir, i, X["ret"])["removed_prev"].values()))
        parts = dict(soil=S(st, soil) - base["soil"], network=float(X["V"][i].sum()), top_cells=S(st, top) - base["top"],
                     sealed=S(st, sealed) - base["sealed"], pond=float(st["pond"].sum() * cfg.area) - pond0, pending=pend)
        Q, Ro = float(X["Q"][:i].sum()), float(X["Roff"][:i].sum())
        rep[str(e)] = dict(domain_budget(parts, Q + Ro, _rain_to(e)), Q_outlet=Q, edge_runoff=Ro, I=float(X["s"][:i].sum()),
                           fill_system=parts["network"] + parts["top_cells"] + parts["pending"])
    return rep


def res_budget(run_dir, tag, Eq, endpoints=ENDPOINTS):
    """review_budget's resolved part for one run (W4b-2q: a reader given the run directory); Eq = the run's E quantities
    (W4b2r_E.json's resolved[key], or _res_quantities of its frames)."""
    import w4b1g as g1
    run = ResRun(run_dir, tag)
    edges, O = g1.overland_intervals(run_dir, [(f"{tag}_storm", 0.0, run.dump["storm"]), (f"{tag}_rec", run.offset["rec"], run.dump["rec"])])
    cum = np.concatenate([[0.0], np.cumsum(O.sum(axis=(1, 2)))])
    rr = {}
    for e in endpoints:
        stt = Eq["state"][str(e)]
        rgt = Eq["rules"]["right"][str(e)]
        parts = dict(soil=stt["dS_soil"], fill_rows0_18=stt["W_sum"], toe_row19=stt["W_all"] - stt["W_sum"], pond=stt["pond_strip"] + stt["pond_else"])
        rr[str(e)] = dict(domain_budget(parts, float(cum[_ix(edges, e, 1e-6)]), _rain_to(e)), top_intake=rgt["s"],
                          side_inflow=float(sum(rgt["a_neg_bins"])), gross_out=float(sum(rgt["a_pos_bins"])), row19=rgt["row19"])
    return rr


def review_budget(Rj, E, kdir=SRC_K, endpoints=ENDPOINTS):
    """§12.3: both constructions' domain budgets at every endpoint on explicitly drawn control volumes. Represented: the soil
    (v4_soil_mask), the network V, the M26 top cells, the sealed cells, the pond, the pending (captured, not yet delivered:
    the next chunk's removed_prev), outflow = Q_outlet + edge runoff. Resolved: the soil outside the fill, the fill rows 0-18,
    the toe fill (row 19), the pond, outflow = ParFlow's overlandsum (every boundary cell). Storage includes Ss. (W4b-2q: the
    two parts are rep_budget and res_budget, unchanged.)"""
    rep = rep_budget(kdir, endpoints)
    res = {key: res_budget(Rj["runs"][key]["run_dir"], Rj["runs"][key]["tag"], E["resolved"][key], endpoints) for key in RUNS}
    ta, tb = str(T_A), str(T_B)
    d = {}
    for e in (ta, tb):
        d[e] = {k: dict(soil=res[k][e]["parts"]["soil"] - rep[e]["parts"]["soil"], outflow=rep[e]["outflow"] - res[k][e]["outflow"],
                        resid=rep[e]["resid"] - res[k][e]["resid"], fill=res[k][e]["parts"]["fill_rows0_18"] - rep[e]["fill_system"]) for k in RUNS}
    after = dict(res_side_inflow=res["R1"][tb]["side_inflow"] - res["R1"][ta]["side_inflow"], res_top_intake=res["R1"][tb]["top_intake"] - res["R1"][ta]["top_intake"],
                 rep_I=rep[tb]["I"] - rep[ta]["I"])
    return dict(represented=rep, resolved=res, differences=d, after_rain_off=after)


def review_hydro(Rj, times=HYDRO_T):
    """§12.4: in each fill column (rows 0-18), the head spread over its five layers, the saturated cells' departure from the
    bottom-inferred head, and F at the pressure-zero crossing against the registered bottom extrapolation."""
    out = {}
    cs = slice(FILL_C0, FILL_C1 + 1)
    for key in RUNS:
        g = Rj["runs"][key]
        run = ResRun(g["run_dir"], g["tag"])
        gm = run.geom()
        dzk = run.dz * gm["dzs"][FILL_K0:FILL_K1 + 1]
        zc = np.cumsum(dzk) - 0.5 * dzk
        idx = run.index()
        tt = np.array([x[2] for x in idx])
        A = run.dx * run.dy
        rows = {}
        for e in times:
            ph_, fr, te = idx[_ix(tt, e, 1e-6)]
            f = run.frame(ph_, fr)
            p = f["press"][FILL_K0:FILL_K1 + 1, :NROW, cs]
            sa = f["satur"][FILL_K0:FILL_K1 + 1, :NROW, cs]
            sp = head_spread(p, zc)
            H = p + zc[:, None, None]
            sat = sa > 0.999
            dep = np.abs(H - H[0][None])[sat]
            d_reg = free_depth(p[0], dzk[0], SEG_D)
            d_x = np.array([[zero_crossing_depth(p[:, j, i], zc, SEG_D) for i in range(p.shape[2])] for j in range(p.shape[1])])
            rows[str(e)] = dict(t=float(te), spread_m=[float(sp.min()), float(sp.max())], n_sat=int(sat.sum()), s_max=float(sa.max()),
                                dep_max_m=(float(dep.max()) if dep.size else None), F_reg=float(N_F * A * d_reg.sum()), F_cross=float(N_F * A * d_x.sum()))
        out[key] = rows
    return out


def review_m34(chunk=30, seg=0, kdir=SRC_K):
    """§12.5: the retained chunk's contact march rebuilt from its start checkpoint and retained iterate -- a sub-model march on
    W4b-2c's own coupler construction (a ParFlowHost only for the coupler's geometry, in a temporary directory; no host run):
    the capped wall's c against the archived m34 record, and the soil's uptake under it against the network's delivery."""
    import tempfile
    from pids_network.sidecar.coupler import capped_wall
    ret = c._retained_by_chunk(n2._records(kdir)["records"])[chunk]
    ck = _ck(kdir, chunk + 1)
    psi, cfg, S_eff, kw = w2.v4_kw("loam", "dry", "rc_fo", "L1")
    kw = dict(kw, feedback=c.feedback_of("K"))
    keep = ("refine", "submodel_dt_frac", "mapping", "elevation", "profile", "feedback", "capacity_law", "min_chunk_frac", "contact")
    with tempfile.TemporaryDirectory() as wd:
        host = ph.ParFlowHost(cfg, wd, ic=("const", psi))
        cp, net, _info, _rain, _dd = w.coupler_for(cfg, "rc_fo", S_eff, host, water_limited=True, correction_wall=c.ARMS["K"]["wall"],
                                                   wet_gain_diag=True, **{q: kw[q] for q in keep if q in kw})
        for sid, st in ck["subs"].items():
            cp.subs[sid].restore(st)
        for sid, st in ck["dry"].items():
            cp.dry[sid].restore(st)
        V = np.asarray(ck["V"], float)
        dt = float(ret["dt"])
        far = {int(s_): np.asarray(v, float) for s_, v in ret["Psi_in"].items()}
        cts = cp.contacts(V, far=far, wl={j for j in range(net.n) if V[j] <= 0.0})
        cp._advance_submodels(dt, V, cts)
        pr = cp._prof[seg]
        sg = net.segments[seg]
        wet = float(cts[seg][1])
        bc = [str(x) for x in cts[seg][0]]
    sc = sg.L * wet
    W = float(ret["accepted"][seg]) * dt
    cw = capped_wall(pr["h"], pr["Q"][None, :], [sc], W)
    L = prefix_lead(cw["q"][0], sc, pr["h"], float(ret["inflow"][seg]))
    m = ret["m34"][seg]
    bk = ret["wl"]["books"]
    return dict(chunk=chunk, seg=seg, t0=float(ret["t"]), dt=dt, V0=float(V[seg]), link_in=float(bk["L_in"][seg]), routed_in=float(bk["R_in"][seg]),
                pending_delivered=float(ret["pending_delivered_m3"][seg]), inflow=float(ret["inflow"][seg]), accepted=float(ret["accepted"][seg]),
                contact=bc, wet=wet, W=W, c=cw["c"], c_archived=m["c"], c_equal=bool(cw["c"] == m["c"]), n_capped=cw["n_capped"],
                n_capped_archived=m["n_capped"], n_steps=int(pr["h"].size), first_rate=float(cw["q"][0][0] * sc), lead_max_m3=L["max"],
                lead_at_s=L["at"] * 86400.0, lead_end_m3=L["end"])


def review_reader(E, kdir=SRC_K):
    """§12.6: the fixed directional reader against the registered bins (unchanged when nothing reverses), the books' closure on
    the net exchange, and whether anything reverses in the archive."""
    X = rep_load(kdir)
    rp = rep_at(kdir)
    dmax = 0.0
    close = 0.0
    for e in ENDPOINTS:
        a, reg = rp["at"][e], E["represented"]["at"][str(e)]
        for q in ("a_pos_bins", "a_neg_bins", "a_bins"):
            dmax = max(dmax, float(np.abs(np.asarray(a[q]) - np.asarray(reg[q])).max()))
        close = max(close, abs(sum(a["a_pos_sub"]) + sum(a["a_neg_sub"]) - a["A"]))
    return dict(max_abs_vs_registered_m3=dmax, books_vs_A_max_abs_m3=close, n_negative_placements=int((X["place"] < 0).sum()),
                max_wet_out_m3=float(X["w_out"].max()), max_dry_G_m3=float(X["G"].max()),
                books_vs_a_per_chunk_max_abs_m3=float(np.abs(X["w_in"] - X["w_out"] - X["G"] - X["a"]).max()))


def stage_review(out, log=print):
    """Codex's review of 2026-10-14 (record §12): the reviewed values recomputed from the archives -> W4b2r_review.json. Read
    only: no native run, no archive rewritten; no registered gate, reading or prediction changes (the summary is re-scored)."""
    _refuse(out, STAGE_JSON["review"])
    B, Rj, E, gates = (_need(out, STAGE_JSON[k], f"{k} has not run") for k in ("B", "R", "E", "summary"))
    t0 = time.perf_counter()
    C = rep_coefficient()
    log(f"  review: n_f {C['n_f']:.10f} (registered {N_F:.10f}; ratio {C['ratio']:.10f}); check {C['check']}")
    r = dict(review=REVIEW, prereg=PREREG, coefficient=C, free_water=review_free_water(E, C))
    log(f"  review: onsets registered {r['free_water']['onsets_registered']}, at 1 mm {r['free_water']['onsets_1mm']}")
    r["budget"] = review_budget(Rj, E)
    log(f"  review: budget at t_a {json.dumps(_js(r['budget']['differences'][str(T_A)]))}")
    r["hydro"] = review_hydro(Rj)
    r["m34"] = review_m34()
    log(f"  review: m34 c equal {r['m34']['c_equal']}; lead {r['m34']['lead_max_m3'] * 1e6:.6f} mL at {r['m34']['lead_at_s']:.2f} s")
    r["reader"] = review_reader(E)
    P = _js(score_predictions(B, Rj, E))
    r["unchanged"] = dict(predictions_reproduce=bool(P == gates["predictions"]), reading=gates["reading"], on=gates["on"])
    r["wall_s"] = time.perf_counter() - t0
    fl._save_json(out, STAGE_JSON["review"], _js(r))
    log(f"  review: predictions reproduce {r['unchanged']['predictions_reproduce']}; {r['wall_s']:.1f} s")


STAGE_JSON = dict(B="W4b2r_B", R="W4b2r_R", E="W4b2r_E", summary="W4b2r_gates", review="W4b2r_review")


def _refuse(out, name):
    if os.path.exists(os.path.join(out, name + ".json")):
        raise SystemExit(f"{name}.json exists (immutable): the stage is not re-run")


def _need(out, name, why):
    got = fl._load_json(out, name)
    if got is None:
        raise SystemExit(f"{name}.json is missing: {why}")
    return got


def stage_B(out, log=print):
    """The tests (tests/test_w4b2r.py, G-K inside), the network and cases suites, and G-K1 - G-K6 directly; archived (P1)."""
    import concurrent.futures as cf
    import xml.etree.ElementTree as ET
    _refuse(out, STAGE_JSON["B"])
    os.makedirs(out, exist_ok=True)
    net_dir = os.path.normpath(os.path.join(HERE, "..", "..", "network"))
    t0 = time.perf_counter()

    def suite(key, cwd, args):
        xml = os.path.join(out, f"B_{key}_junit.xml")
        if os.path.exists(xml):
            raise SystemExit(f"{xml} exists (immutable)")
        p = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", f"--junitxml={xml}"] + args, cwd=cwd,
                           capture_output=True, text=True)
        cases = {}
        for tc in ET.parse(xml).getroot().iter("testcase"):
            st = ("failed" if tc.find("failure") is not None or tc.find("error") is not None else
                  ("skipped" if tc.find("skipped") is not None else "passed"))
            cases[f"{tc.get('classname')}::{tc.get('name')}"] = st
        counts = {s: sum(1 for v in cases.values() if v == s) for s in ("passed", "failed", "skipped")}
        return key, dict(returncode=p.returncode, counts=counts, failed=[k for k, v in cases.items() if v == "failed"],
                         tail=p.stdout.splitlines()[-3:], cases=(cases if key == "U" else None), wall_s=time.perf_counter() - t0)

    jobs = (("U", net_dir, ["tests/test_w4b2r.py"]), ("network", net_dir, ["tests"]), ("cases", HERE, ["."]))
    with cf.ThreadPoolExecutor(max_workers=3) as ex:
        res = dict(f.result() for f in [ex.submit(suite, *j) for j in jobs])
    for k, v in res.items():
        log(f"  B {k}: {v['counts']}; rc {v['returncode']}; {v['wall_s']:.0f} s")
    gk = gk_all()
    log("  B G-K: " + ", ".join(f"{k} {v['pass_']}" for k, v in gk.items() if k != "pass_"))
    u = res["U"]
    r = dict(prereg=PREREG, deviation=1, wall_s=time.perf_counter() - t0, results=res, GK=gk,
             u_pass=bool(u["returncode"] == 0 and u["counts"]["failed"] == 0 and u["counts"]["skipped"] == 0 and u["cases"]),
             gk_pass=bool(gk["pass_"]), all_pass=bool(all(v["returncode"] == 0 for v in res.values()) and gk["pass_"]))
    fl._save_json(out, STAGE_JSON["B"], r)
    log(f"  B: U pass {r['u_pass']}; G-K pass {r['gk_pass']}; all pass {r['all_pass']}; {r['wall_s']:.0f} s")
    if not r["all_pass"]:
        raise SystemExit("B failed: nothing native runs (prereg §1)")


def _run_deck(key, wd, cap_s):
    env = dict(os.environ)
    env.update(run_env(key))
    env["PARFLOW_DIR"] = os.path.expanduser(os.environ.get("PARFLOW_DIR", "~/parflow/install"))
    t0 = time.perf_counter()
    with open(os.path.join(wd, f"{key}.deck.log"), "w") as fh:
        p = subprocess.Popen([sys.executable, DECK], cwd=wd, env=env, stdout=fh, stderr=subprocess.STDOUT)
        try:
            rc = p.wait(timeout=cap_s)
            capped = False
        except subprocess.TimeoutExpired:
            p.kill()
            rc, capped = p.wait(), True
    return dict(rc=rc, wall_s=time.perf_counter() - t0, cost_limited=capped)


def stage_R(out, log=print):
    """R1 - R3 in parallel (one rank each) in fresh R<n>/ (§2.1); G-R1's completeness read here and again in E."""
    import concurrent.futures as cf
    import pf_logs
    import w4b1dd_diag as dd
    _refuse(out, STAGE_JSON["R"])
    B = _need(out, STAGE_JSON["B"], "B has not run")
    if not B["all_pass"]:
        raise SystemExit("B did not pass: nothing native runs (prereg §1)")
    wds = {}
    for k in RUNS:
        moved = dd._fresh_dir(out, k)
        if moved:
            log(f"  {k}: an existing directory moved aside to {moved}")
        wd = os.path.join(out, k)
        os.makedirs(os.path.join(wd, "runs"))
        os.makedirs(os.path.join(wd, "summaries"))
        wds[k] = wd
    t0 = time.perf_counter()
    with cf.ThreadPoolExecutor(max_workers=len(RUNS)) as ex:
        futs = {k: ex.submit(_run_deck, k, wds[k], CAP_MIN["R"] * 60) for k in RUNS}
        got = {k: f.result() for k, f in futs.items()}
    res = {}
    for k, g in got.items():
        tag = run_tag(k)
        rdir = os.path.join(wds[k], "runs", tag)
        g.update(tag=tag, run_dir=rdir, exists=os.path.isdir(rdir), summary=os.path.join(wds[k], "summaries", f"trench_{tag}.npz"))
        if g["exists"]:
            run = ResRun(rdir, tag)
            g["phases"] = {p_: dict(reached=pf_logs.reached(run.log(p_)), duration=run.dur[p_], complete=bool(pf_logs.phase_complete(run.log(p_), run.dur[p_])),
                                    frames=run.nframes[p_]) for p_ in PHASES}
        g["complete"] = bool(g["exists"] and g["rc"] == 0 and all(v["complete"] for v in g["phases"].values()))
        res[k] = g
        log(f"  {k}: rc {g['rc']}, {g['wall_s']:.0f} s, complete {g['complete']} -> runs/{tag}")
    r = dict(prereg=PREREG, wall_s=time.perf_counter() - t0, runs=res, env={k: run_env(k) for k in RUNS})
    fl._save_json(out, STAGE_JSON["R"], r)
    if not res["R1"]["complete"]:
        raise SystemExit("R1 incomplete: stop (prereg §1)")


def _extractor(summary):
    """The extractor's own series on R1's summary at the endpoints: vessel_V (rows 0-19, theta only), edge_cum, cq_cum."""
    import extract_reference_series as ers
    import feature_analysis as fa
    s = ers.extract(fa.load(summary), "rc")
    t = np.asarray(s["times"], float)
    at = lambda arr: {str(e): float(np.asarray(arr)[int(np.flatnonzero(np.abs(t - e) <= EPS_T)[0])]) for e in ENDPOINTS}
    return dict(vessel_V=at(s["vessel_V"]), edge=at(s["edge_cum"]), cq=at(s["cq_cum"]) if "cq_cum" in s else None, n_frames=int(t.size))


def _banked(S1, log=print):
    """M-banked: the archived banked run (frames 0.015 d apart) at its frames <= 0.24 d against R1 interpolated to them."""
    run = ResRun(os.path.join(BANKED_ROOT, BANKED), BANKED)
    Sb = res_series(run, t_max=0.24, log=log)
    out = {}
    for rule in ("right", "trap"):
        b, r1 = res_at(Sb, rule), res_at(S1, rule)
        tb = Sb["t"]
        rows = []
        for n, t in enumerate(tb):
            rows.append(dict(t=float(t), W_banked=float(b["W"][n].sum()), W_R1=float(np.interp(t, r1["t"], r1["W"].sum(axis=1))),
                             A_banked=float(b["a"][n, :NROW].sum()), A_R1=float(np.interp(t, r1["t"], r1["a"][:, :NROW].sum(axis=1))),
                             y18_banked=float(b["y"][n, NROW - 1]), y18_R1=float(np.interp(t, r1["t"], r1["y"][:, NROW - 1]))))
        out[rule] = rows
    return out


def _js(x):
    """JSON-ready (numpy scalars and arrays to Python; float keys to their str)."""
    def d(o):
        if isinstance(o, np.bool_):
            return bool(o)
        if isinstance(o, (np.floating, np.integer)):
            return o.item()
        if isinstance(o, np.ndarray):
            return o.tolist()
        raise TypeError(f"not JSON-ready: {type(o)}")
    return json.loads(json.dumps(x, default=d))


def e_record(gk, gr1, Qs, rep, cmp_, meas, wall_s):
    """E's archived record (pure; the summary reads it back from JSON)."""
    keep = ("onsets", "events", "GR2", "GR3", "closure", "rules", "state", "G_at_rep_onset")
    resq = {k: (None if v is None else {q: v[q] for q in keep}) for k, v in Qs.items()}
    return _js(dict(prereg=PREREG, deviation=1, wall_s=wall_s, GK=gk, GR1=gr1, resolved=resq,
                    represented=dict(at=rep["at"], events=rep["events"], events_gt0=rep["events_gt0"], onsets=rep["onsets"]),
                    compare=cmp_, measured=meas))


def stage_E(out, log=print):
    """The meters on R1 - R3 and K_fo, G-R1 - G-R3, G-K again, the gated and the measured quantities -> W4b2r_E.json."""
    import pf_logs
    _refuse(out, STAGE_JSON["E"])
    R = _need(out, STAGE_JSON["R"], "R has not run")
    t0 = time.perf_counter()
    gk = gk_all()
    log("  E G-K: " + ", ".join(f"{k} {v['pass_']}" for k, v in gk.items() if k != "pass_"))
    if not gk["pass_"]:
        fl._save_json(out, STAGE_JSON["E"], dict(prereg=PREREG, stopped="a G-K identity failed", GK=gk))
        raise SystemExit("a G-K identity failed: stop (prereg §1)")
    S, Qs, gr1 = {}, {}, {}
    for k in RUNS:
        g = R["runs"][k]
        if not g["complete"]:
            gr1[k] = dict(pass_=False, why="incomplete (R)")
            Qs[k] = None
            continue
        run = ResRun(g["run_dir"], g["tag"])
        S[k] = res_series(run, log=log)
        ef = endpoint_frames(S[k]["idx"], strict=False)
        gr1[k] = dict(phases=g["phases"], endpoints_framed=all(v is not None for v in ef.values()), vel_missing=S[k]["vel_missing"][:50],
                      n_vel_missing=len(S[k]["vel_missing"]), frames=int(S[k]["t"].size))
        gr1[k]["pass_"] = bool(all(v["complete"] for v in g["phases"].values()) and gr1[k]["endpoints_framed"] and not gr1[k]["vel_missing"])
        Qs[k] = _res_quantities(S[k]) if gr1[k]["pass_"] else None
        log(f"  E {k}: G-R1 {gr1[k]['pass_']}; {gr1[k]['frames']} frames ({time.perf_counter() - t0:.0f} s)")
    if Qs.get("R1") is None:
        fl._save_json(out, STAGE_JSON["E"], dict(prereg=PREREG, stopped="R1 fails G-R1", GR1=gr1, GK=gk))
        raise SystemExit("R1 fails G-R1: stop (prereg §1)")
    rep = rep_at()
    cmp_ = compare(Qs, rep)
    ext = _extractor(R["runs"]["R1"]["summary"])
    ext["vs_W"] = {str(e): Qs["R1"]["state"][e]["Wtheta_all"] - ext["vessel_V"][str(e)] for e in ENDPOINTS}
    banked = _banked(S["R1"], log=log)
    meas = measured(Qs, rep, extractor=ext, banked=banked)
    r = e_record(gk, gr1, Qs, rep, cmp_, meas, time.perf_counter() - t0)
    fl._save_json(out, STAGE_JSON["E"], r)
    log(f"  E: reading '{cmp_['reading']}' on {cmp_['on']}; {r['wall_s']:.0f} s")


def _f(x):
    return float(x) if x is not None else None


def score_predictions(B, R, E):
    """§3.7: P1 - P13 against the archived readings."""
    cmp_, meas, rep = E["compare"], E["measured"], E["represented"]
    R1 = E["resolved"]["R1"]
    items = cmp_["items"]
    P = {}
    P["P1"] = dict(hit=bool(B["all_pass"] and B["gk_pass"]))
    gr2_max = max(abs(x["band_resid"]) / abs(x["band_in"]) for k, v in E["resolved"].items() if v for x in v["closure"]["right"].values()
                  if abs(x["band_in"]) > 0)
    all_read = all(it["readable"] for it in items if it.get("defined", True))
    P["P2"] = dict(hit=bool(all(v["complete"] for v in R["runs"].values()) and gr2_max <= 0.002 and all_read), gr2_max_rel=gr2_max,
                   all_readable=all_read)
    t1 = R1["onsets"][0]
    on_ = [x for x in R1["events"]["onset"] if x is not None]
    T1a = next(it for it in items if it["id"] == "T1a")
    spread = (max(on_) - min(on_)) if on_ else None
    P["P3"] = dict(hit=bool(t1 is not None and t1 <= 0.094 and not T1a["within"] and spread is not None and spread >= 0.01),
                   t_on1_res=t1, spread=spread, T1a_within=T1a["within"])
    ta = str(T_A)
    F_ta = R1["state"][ta]["F_sum"]
    V_ta = rep["at"][ta]["V_tot"]
    P["P4"] = dict(hit=bool(V_ta < 0.9 * F_ta), V_rep=V_ta, F_res=F_ta)
    early = [str(e) for e in ENDPOINTS[:2]]
    P["P5"] = dict(hit=bool(all(rep["at"][e]["A"] < 0.9 * R1["rules"]["right"][e]["A"] for e in early)),
                   A_rep=[rep["at"][e]["A"] for e in early], A_res=[R1["rules"]["right"][e]["A"] for e in early])
    g_on, g_ta = R1["G_at_rep_onset"], R1["state"][ta]["G_sum"]
    P["P6"] = dict(hit=bool(g_on is not None and 0.005 <= g_on <= 0.025 and 0.005 <= g_ta <= 0.025), G_at_rep_onset=g_on, G_ta=g_ta)
    T4a = next(it for it in items if it["id"] == "T4" and abs(float(it["e"]) - T_A) <= EPS_T)
    P["P7"] = dict(hit=bool(T4a["D"] <= 0.10), D=T4a["D"])
    T5a = next(it for it in items if it["id"] == "T5" and abs(float(it["e"]) - T_A) <= EPS_T)
    sh = meas[ta]["M_layer"]["res_shares"]["bottom"]
    P["P8"] = dict(hit=bool(T5a["res"] > T5a["rep"] and sh >= 0.25 and abs(T5a["res"] - T5a["rep"]) <= TOL_T5), z_res=T5a["res"], z_rep=T5a["rep"],
                   bottom_share=sh)
    T6a = next(it for it in items if it["id"] == "T6a")
    P["P9"] = dict(hit=bool(T6a["within"] and not cmp_["T6b"]["exercised"]), same_rows=T6a["same_rows"], T6b_rows=cmp_["T6b"]["rows"])
    p10 = {e: abs(meas[str(e)]["M_S"]["d_soil"]) / meas[str(e)]["M_S"]["rain_to_date"] for e in ENDPOINTS}
    P["P10"] = dict(hit=bool(all(v <= 0.02 for v in p10.values())), frac={str(k): v for k, v in p10.items()})
    P["P11"] = dict(hit=bool(R1["rules"]["right"][ta]["s"] >= 0.28991), s_res=R1["rules"]["right"][ta]["s"])
    on = cmp_["on"]
    need = ["T1a", "T2@" + str(ENDPOINTS[0]), "T2@" + str(ENDPOINTS[1]), "T3@" + str(T_A)]
    P["P12"] = dict(hit=bool(cmp_["reading"] == "disagrees" and all(x in on for x in need)), reading=cmp_["reading"], on=on, needed=need)
    walls = {k: R["runs"][k]["wall_s"] / 60 for k in RUNS}
    P["P13"] = dict(hit=bool(walls["R1"] <= 10 and walls["R2"] <= 20 and walls["R3"] <= 15 and E["wall_s"] / 60 <= 30), wall_min=walls,
                    E_min=E["wall_s"] / 60)
    return P


def stage_summary(out, log=print):
    _refuse(out, STAGE_JSON["summary"])
    B, R, E = (_need(out, STAGE_JSON[k], f"{k} has not run") for k in ("B", "R", "E"))
    g = dict(prereg=PREREG, reading=E["compare"]["reading"], on=E["compare"]["on"], predictions=score_predictions(B, R, E))
    fl._save_json(out, STAGE_JSON["summary"], g)
    log(json.dumps(dict(reading=g["reading"], on=g["on"], predictions={k: v["hit"] for k, v in g["predictions"].items()}), indent=1))


STAGES = {"B": stage_B, "R": stage_R, "E": stage_E, "summary": stage_summary, "review": stage_review}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True, choices=list(STAGES))
    ap.add_argument("--out", default=OUT)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    STAGES[a.stage](a.out)


if __name__ == "__main__":
    main()
