#!/usr/bin/env python3
"""W4b-1f (docs/plans/2026-10-03-W4b-1f-loam-physics-prereg.md): the loam physics package.

    A   archives only: A1 the decision table (outcome vs internal; spread, discrepancy, budget), A2 the resolved wall
        meter (face fluxes through the fill box of the loam pad references, validated by the box's closure), A3 the
        zone storage decomposition (the footprint test) -> W4b1f_A.json and A's reading
    B   capture / capacity on a mock host (no ParFlow): SupplyHost + a two-segment chain, the KL cases at three
        communication intervals against an independent fine-step reference -> W4b1f_B.json and B's reading
    C   the contour box (a planar slope, a trench across it): C0 construction, C1 the contact harness on the resolved
        histories (rain on / off), C2 the released fill, C3 the full forcing -> W4b1f_C.json
    D   V2b at L1 / L2 / L4 with the frozen candidate set -> W4b1f_D.json
    W4b1f_summary   the gates and readings -> W4b1f_gates.json

Every run directory is fresh (an existing one is moved aside, never overwritten); a JSON once written is not rewritten.

    .venv/bin/python parflow/cases/w4b1f_loam.py --stage A --out ~/parflow-runs/w4b1f
"""
import argparse
import glob
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "network")))

PREREG = "docs/plans/2026-10-03-W4b-1f-loam-physics-prereg.md"
OUT = os.path.expanduser("~/parflow-runs/w4b1f")
OUT_1D = os.path.expanduser("~/parflow-runs/w4b1d")                # the W4b-1d archives (V2b_<lv>, V2b_<lv>_ctl)
OUT_1E = os.path.expanduser("~/parflow-runs/w4b1e")                # the W4b-1e storm partition (F2)
REF_RUNS = os.path.expanduser("~/parflow-runs/trench_v1/runs")     # the loam pad references' raw frames (§0)
REF_SERIES = os.path.normpath(os.path.join(HERE, "..", "..", "validation", "sanity", "reference_series"))
RES_RUNS = {"amp864": "loam_feat_w0.3_sb3_pad_ps0.1_sd0.6_g48x24x16",
            "amp86.4": "loam_feat_w0.3_sb3_ks86.4_pad_ps0.1_sd0.6_g48x24x16",
            "base": "loam_base_pad_ps0.1_sd0.6_g48x24x16"}
LEVELS = ("L1", "L2", "L4")
STORM = 0.6
T_END = 0.9
STORM_EDGE = STORM + 1e-9                                         # W4b-1e §8-4: the rain-off boundary
HORIZONS = (0.1, 0.2, 0.3, 0.6, 0.9)
L = 1e-3                                                          # 1 L = 1e-3 m^3

# ---- A2: the resolved fill box = the vessel meter's box (feature_analysis.py:265-274): rows 0-20, columns 22-25 ----
FILL_BOX = (0, 20, 22, 25)                                        # (r0, r1, c0, c1), inclusive, all layers
METER_REL = 0.05                                                  # A2: |closure| <= 5 % of the phase's gross intake
# ---- A3: zones ----
SUMP_COL, SUMP_ROWS = 6, tuple(range(19))                         # the represented sump line (w4b_ladder.SUMP_COL / SUMP_ROWS)
KERNEL_NB, RING = (5, 7), (4, 8)
IDENTITY_REL = 0.05                                               # A3: P vs the metered all-lanes reduction, <= 5 %
# ---- A's reading (§2.1) ----
FOOT_REL = 0.25                                                   # (a) and (b): within 25 %
GAIN_CONTACT = 0.021                                              # 'contact': a soil -> fill gain of at least 21 L [m^3]
GAIN_PREDICTED = 0.015                                            # the registered prediction: W_storm <= 15 L soil -> fill
MARGINAL = 0.05                                                   # §3: within 5 % of a threshold -> 'marginal'
# ---- A1 budgets, fixed from the claims (§2.1) ----
BUDGET_ARREST = 1.25 * L                                          # V2b's arrest: a quarter of the band's half-width
BUDGET_PP = 0.005                                                 # W5's partition: 0.5 pp (of the rain to date)
BUDGET_DELIVERY = 0.025                                           # W5's network delivery: 2.5 %


def _save_json(out, name, entry):
    """Write <out>/<name>.json once; an archive once written is never overwritten."""
    path = os.path.join(out, f"{name}.json")
    if os.path.exists(path):
        raise SystemExit(f"{path} exists; archives are not overwritten")
    with open(path, "w") as f:
        json.dump(entry, f, indent=1, default=float)
    return path


def _load_json(out, name):
    p = os.path.join(out, f"{name}.json")
    return json.load(open(p)) if os.path.exists(p) else None


def _npz(path):
    return np.load(path, allow_pickle=True)


def _json(z, k):
    return json.loads(str(z[k]))


# ======================================================================================================================
# A2 -- the resolved wall meter (pure; tested on synthetic boxes)
# ======================================================================================================================
def face_rates(velx, vely, velz, box, dx, dy, dz, dzs):
    """Volumetric rates [m^3/d] through the faces of `box` = (r0, r1, c0, c1) (inclusive, all layers) from ParFlow's
    face fluxes: velx (nz, ny, nx+1), vely (nz, ny+1, nx), velz (nz+1, ny, nx), + along the axis. The walls and the
    bottom are signed + = OUT of the box (fill -> soil); `top_in` is + = INTO the box. Per face cell:
    side_lo / side_hi (nz, nrows), end_lo / end_hi (nz, ncols), bottom / top_in (nrows, ncols)."""
    r0, r1, c0, c1 = box
    dzs = np.asarray(dzs, float)
    ax = (dy * dz * dzs)[:, None]
    ay = (dx * dz * dzs)[:, None]
    nz = velz.shape[0] - 1
    rs, cs = slice(r0, r1 + 1), slice(c0, c1 + 1)
    return dict(side_lo=-velx[:, rs, c0] * ax, side_hi=velx[:, rs, c1 + 1] * ax,
                end_lo=-vely[:, r0, cs] * ay, end_hi=vely[:, r1 + 1, cs] * ay,
                bottom=-velz[0, rs, cs] * dx * dy, top_in=-velz[nz, rs, cs] * dx * dy)


WALLS = ("side_lo", "side_hi", "end_lo", "end_hi")


def wall_cells(box):
    """The box cell adjacent to each wall face cell: {part: (k-index broadcast, row index array, col index array)}
    in the layout of `face_rates` -- for the wet / dry and band split by the inside cell."""
    r0, r1, c0, c1 = box
    rows, cols = np.arange(r0, r1 + 1), np.arange(c0, c1 + 1)
    return dict(side_lo=(rows, np.full(rows.size, c0)), side_hi=(rows, np.full(rows.size, c1)),
                end_lo=(np.full(cols.size, r0), cols), end_hi=(np.full(cols.size, r1), cols))


def box_mask(shape, box):
    r0, r1, c0, c1 = box
    m = np.zeros(shape, bool)
    m[:, r0:r1 + 1, c0:c1 + 1] = True
    return m


def storage(press, satur, por, ss, vol, mask=None):
    """Subsurface storage [m^3] = sum (phi S + Ss S p) V over `mask` (all cells if None) -- ParFlow's storage terms."""
    s = (satur * por + ss * satur * press) * vol
    return float(s.sum() if mask is None else s[mask].sum())


def pond_volume(press, dx, dy, mask2d=None):
    """Surface storage [m^3] = sum max(p_top, 0) dx dy (over `mask2d` if given)."""
    p = np.maximum(np.asarray(press)[-1], 0.0) * dx * dy
    return float(p.sum() if mask2d is None else p[mask2d].sum())


def fill_head(press, zc, box):
    """The fill head [m]: the mean of z + psi over the box's saturated cells (p >= 0); None when none is saturated."""
    m = box_mask(press.shape, box) & (press >= 0.0)
    return float((zc + press)[m].mean()) if m.any() else None


def trap(times, y):
    """Trapezoid integral of a per-frame series over the frames."""
    t = np.asarray(times, float)
    y = np.asarray(y, float)
    return float(np.sum(0.5 * (y[1:] + y[:-1]) * np.diff(t)))


def phase_meter(frames, box, geom, rel=METER_REL):
    """A2 on one phase's frames (dicts t, press, satur, velx, vely, velz). `geom`: dx, dy, dz, dzs, por, ss, vol
    (cell volumes), zc (true cell-centre elevations), psi0 (the run's initial pressure, for the band above / below the
    initial water table). Frames whose velocity files are all zero (ParFlow's initial frame: no flux is computed at the
    IC, §7 deviation 1) take the next frame's rates. Returns the phase's integrals [m^3] and the meter's closure."""
    walls = wall_cells(box)
    times = [f["t"] for f in frames]
    rates = []
    for f in frames:
        ok = bool(np.any(f["velx"]) or np.any(f["vely"]) or np.any(f["velz"]))
        rates.append(face_rates(f["velx"], f["vely"], f["velz"], box, geom["dx"], geom["dy"], geom["dz"], geom["dzs"]) if ok else None)
    missing = [i for i, r in enumerate(rates) if r is None]
    for i in reversed(range(len(rates))):
        if rates[i] is None:
            if i + 1 >= len(rates) or rates[i + 1] is None:
                raise ValueError(f"frame {i}: no velocity field and no later frame to take it from")
            rates[i] = rates[i + 1]
    nz = frames[0]["press"].shape[0]
    above0 = geom["psi0"] < 0.0                                     # the band above the initial water table
    series = {k: [] for k in ("W", "W_out", "W_in", "W_wet", "W_dry", "W_above", "W_below", "W_sides", "W_end", "top", "top_abs", "bottom")}
    heads = []
    for f, r in zip(frames, rates):
        h = fill_head(f["press"], geom["zc"], box)
        heads.append(h)
        acc = dict.fromkeys(series, 0.0)
        for part in WALLS:
            q = r[part]                                             # (nz, n)
            jj, ii = walls[part]
            zc = geom["zc"][:, jj, ii]
            wet = (zc < h) if h is not None else np.zeros_like(zc, bool)
            ab = above0[:, jj, ii]
            acc["W"] += q.sum()
            acc["W_out"] += q[q > 0].sum()
            acc["W_in"] += q[q < 0].sum()
            acc["W_wet"] += q[wet].sum()
            acc["W_dry"] += q[~wet].sum()
            acc["W_above"] += q[ab].sum()
            acc["W_below"] += q[~ab].sum()
            acc["W_sides" if part.startswith("side") else "W_end"] += q.sum()
        acc["top"] = r["top_in"].sum()
        acc["top_abs"] = np.abs(r["top_in"]).sum()
        acc["bottom"] = r["bottom"].sum()
        for k in series:
            series[k].append(float(acc[k]))
    mask = box_mask(frames[0]["press"].shape, box)
    S = [storage(f["press"], f["satur"], geom["por"], geom["ss"], geom["vol"], mask) for f in frames]
    out = {k: trap(times, v) for k, v in series.items()}
    out["dS"] = S[-1] - S[0]
    out["resid"] = out["dS"] - (out["top"] - out["W"] - out["bottom"])
    out["gross_intake"] = out.pop("top_abs")
    out["validated"] = bool(abs(out["resid"]) <= rel * out["gross_intake"])
    out["U"] = abs(out["resid"])
    out.update(t0=float(times[0]), t1=float(times[-1]), frames=len(frames), frames_without_velocity=missing,
               head_first=heads[0], head_max=max((h for h in heads if h is not None), default=None),
               W_series=series["W"], times=[float(t) for t in times], nz=nz)
    return out


# ======================================================================================================================
# A3 -- zones, the paired identity, A's reading (pure)
# ======================================================================================================================
def zone_masks_represented(shape, sump_col=SUMP_COL, rows=SUMP_ROWS, kernel=KERNEL_NB, ring=RING):
    """The represented zones (nz, ny, nx): the sump column over the sump rows, the kernel neighbours, the ring, the
    rest; and the sump column below its top layer (a companion, §7 deviation 2)."""
    nz, ny, nx = shape
    z = {k: np.zeros(shape, bool) for k in ("sump_col", "kernel_nb", "ring")}
    rr = list(rows)
    z["sump_col"][:, rr, sump_col] = True
    for c in kernel:
        z["kernel_nb"][:, rr, c] = True
    for c in ring:
        z["ring"][:, rr, c] = True
    z["rest"] = ~(z["sump_col"] | z["kernel_nb"] | z["ring"])
    z["sump_col_below_top"] = z["sump_col"].copy()
    z["sump_col_below_top"][nz - 1] = False
    return z


def zone_masks_resolved(shape, xc, yc, box_xy, box=FILL_BOX, near=0.25, far=0.75):
    """The resolved zones: the fill box; the soil within `near` of it; within near-far; the rest (plan-view distance from
    a cell centre to the box rectangle `box_xy` = (x0, x1, y0, y1))."""
    nz, ny, nx = shape
    x0, x1, y0, y1 = box_xy
    X, Y = np.meshgrid(np.asarray(xc, float), np.asarray(yc, float))
    ddx = np.maximum(np.maximum(x0 - X, X - x1), 0.0)
    ddy = np.maximum(np.maximum(y0 - Y, Y - y1), 0.0)
    d = np.hypot(ddx, ddy)
    fill = box_mask(shape, box)
    near2 = (d <= near + 1e-12) & ~fill[0]
    far2 = (d > near + 1e-12) & (d <= far + 1e-12) & ~fill[0]
    z = dict(fill=fill, near=np.broadcast_to(near2, shape).copy(), mid=np.broadcast_to(far2, shape).copy())
    z["rest"] = ~(z["fill"] | z["near"] | z["mid"])
    return z


def paired_P(feat, ctl):
    """The storage-based paired difference [m^3]: (dS_host + dV_network + pending + dPond)(feature) - (dS_host +
    dPond)(control); missing terms are 0 (the resolved feature: dS_host includes the fill, no network)."""
    f = sum(float(feat.get(k, 0.0)) for k in ("dS_host", "dV_network", "pending", "dPond"))
    c = sum(float(ctl.get(k, 0.0)) for k in ("dS_host", "dPond"))
    return f - c


def identity_check(P, metered, rel=IDENTITY_REL):
    err = (P - metered) / metered if metered else float("inf")
    return dict(P=P, metered=metered, rel_err=err, closes=bool(abs(err) <= rel))


def _marginal(value, threshold):
    return bool(threshold != 0 and abs(value - threshold) <= MARGINAL * abs(threshold))


def reading_A(col, Ex, dS_strip_base, W_storm, meter_ok, identity_ok):
    """A's reading (§2.1, precedence §7 deviation 2): 'not readable' > 'both' > 'footprint' > 'contact' > 'neither'.
    col = {level: (dS_col coupled, dS_col control)} [m^3]; Ex, dS_strip_base [m^3]; W_storm [m^3], + = fill -> soil."""
    clauses = {}
    a_ok = True
    for lv, (c, k) in col.items():
        ratio = abs(c - k) / abs(k) if k else float("inf")
        clauses[f"a_{lv}"] = dict(paired=c - k, control=k, ratio=ratio, threshold=FOOT_REL, holds=bool(ratio <= FOOT_REL),
                                  marginal=_marginal(ratio, FOOT_REL))
        a_ok &= ratio <= FOOT_REL
    rb = abs(Ex - dS_strip_base) / abs(dS_strip_base) if dS_strip_base else float("inf")
    clauses["b"] = dict(Ex=Ex, dS_strip_base=dS_strip_base, ratio=rb, threshold=FOOT_REL, holds=bool(rb <= FOOT_REL),
                        marginal=_marginal(rb, FOOT_REL))
    footprint = bool(a_ok and rb <= FOOT_REL)
    gain = -W_storm if W_storm is not None else None               # soil -> fill
    contact_gain = bool(gain is not None and gain >= GAIN_CONTACT)
    clauses["gain"] = dict(W_storm=W_storm, gain_soil_to_fill=gain, threshold=GAIN_CONTACT, holds=contact_gain,
                           marginal=_marginal(gain, GAIN_CONTACT) if gain is not None else False)
    if not (meter_ok and identity_ok):
        r = "not readable"
    elif footprint and contact_gain:
        r = "both"
    elif footprint:
        r = "footprint"
    elif contact_gain:
        r = "contact"
    else:
        r = "neither"
    pred = bool(r == "footprint" and gain is not None and gain <= GAIN_PREDICTED)
    return dict(reading=r, footprint=footprint, contact_gain=contact_gain, clauses=clauses, prediction_held=pred,
                prediction="'footprint' with W_storm <= 15 L soil -> fill")


# ======================================================================================================================
# A1 -- the decision table (pure helpers)
# ======================================================================================================================
def adequacy(values, budget_kind, scale=None):
    """The numerical spread over the levels against the budget: 'arrest' (absolute 1.25 L), 'pp' (0.5 pp of `scale` =
    the rain to date), 'delivery' (2.5 % of |the finest level's value|), 'sign' (the spread must not straddle 0),
    None (no claim). Returns (spread, budget, adequate)."""
    v = np.asarray(values, float)
    spread = float(v.max() - v.min())
    if budget_kind == "arrest":
        b = BUDGET_ARREST
    elif budget_kind == "pp":
        b = BUDGET_PP * float(scale)
    elif budget_kind == "delivery":
        b = BUDGET_DELIVERY * abs(float(v[-1]))
    elif budget_kind == "sign":
        return spread, "sign", bool(v.min() > 0 or v.max() < 0)
    else:
        return spread, None, None
    return spread, b, bool(spread <= b)


def cumtrap(times, y):
    """The cumulative trapezoid integral of a per-frame series, 0 at the first frame."""
    t, y = np.asarray(times, float), np.asarray(y, float)
    return np.concatenate([[0.0], np.cumsum(0.5 * (y[1:] + y[:-1]) * np.diff(t))])


def cum_at(t, cum, h):
    return float(np.interp(h, np.asarray(t, float), np.asarray(cum, float)))


def peak_rate(t, cum):
    """(peak per-interval rate, its interval end time) of a cumulative series."""
    t = np.asarray(t, float)
    r = np.diff(np.asarray(cum, float)) / np.diff(t)
    i = int(np.argmax(r))
    return float(r[i]), float(t[i + 1]), r


# ======================================================================================================================
# A -- readers (archives)
# ======================================================================================================================
def pftcl_keys(path):
    keys = {}
    for line in open(path):
        if line.startswith("pfset "):
            k, _, v = line[6:].strip().partition(" ")
            keys[k] = v.strip().strip('"')
    return keys


def slope_fields_from_keys(keys, nx, ny, dx, dy):
    """The TopoSlopes 'Constant' fields by geometry, centre-in-box, later GeomNames overriding earlier ones."""
    xc, yc = (np.arange(nx) + 0.5) * dx, (np.arange(ny) + 0.5) * dy
    X, Y = np.meshgrid(xc, yc)
    out = []
    for ax in ("X", "Y"):
        f = np.zeros((ny, nx))
        for g in keys[f"TopoSlopes{ax}.GeomNames"].split():
            v = float(keys[f"TopoSlopes{ax}.Geom.{g}.Value"])
            x0, x1 = float(keys[f"Geom.{g}.Lower.X"]), float(keys[f"Geom.{g}.Upper.X"])
            y0, y1 = float(keys[f"Geom.{g}.Lower.Y"]), float(keys[f"Geom.{g}.Upper.Y"])
            m = (X >= x0 - 1e-12) & (X <= x1 + 1e-12) & (Y >= y0 - 1e-12) & (Y <= y1 + 1e-12)
            f[m] = v
        out.append(f)
    return out


def face_jump(sa, sb, dl):
    """ParFlow's terrain-following zero-flux pressure jump (parflow_host.face_jump)."""
    ta, tb = np.arctan(float(sa)), np.arctan(float(sb))
    return float(dl) * (np.sin(ta) + np.sin(tb)) / (np.cos(ta) + np.cos(tb))


def column_offsets(sx, sy, dx, dy, ref=(0, 0)):
    """The surface offset E(j, i) [m] of every column relative to `ref` by the face rule, along ref's column in y then
    along the row in x (parflow_host.discrete_elevation's path)."""
    ny, nx = sx.shape
    j0, i0 = ref
    E = np.zeros((ny, nx))
    for j in range(ny):
        z = 0.0
        step = 1 if j >= j0 else -1
        for jj in range(j0, j, step):
            z += step * face_jump(sy[jj, i0], sy[jj + step, i0], dy)
        for i in range(nx):
            zi, st = z, (1 if i >= i0 else -1)
            for ii in range(i0, i, st):
                zi += st * face_jump(sx[j, ii], sx[j, ii + st], dx)
            E[j, i] = zi
    return E


def _read_pfb(path):
    from parflow.tools.io import read_pfb
    return np.asarray(read_pfb(path))


class ResolvedRun:
    """A loam pad reference's raw frames (`~/parflow-runs/trench_v1/runs/<name>/<name>_{storm,rec}.out.*`)."""

    def __init__(self, tag, root=REF_RUNS):
        self.tag, self.name = tag, RES_RUNS[tag]
        self.dir = os.path.join(root, self.name)
        self.keys = {ph: pftcl_keys(os.path.join(self.dir, f"{self.name}_{ph}.out.pftcl")) for ph in ("storm", "rec")}
        k = self.keys["storm"]
        self.nx, self.ny, self.nz = (int(k[f"ComputationalGrid.N{a}"]) for a in "XYZ")
        self.dx, self.dy, self.dz = (float(k[f"ComputationalGrid.D{a}"]) for a in "XYZ")
        self.dzs = np.ones(self.nz)
        if k.get("Solver.Nonlinear.VariableDz", "False") == "True":
            self.dzs = np.array([float(k[f"Cell.{i}.dzScale.Value"]) for i in range(self.nz)])
        self.vol = (self.dx * self.dy * self.dz * self.dzs)[:, None, None] * np.ones((self.nz, self.ny, self.nx))
        self.por = self._field("storm", "porosity")
        self.ss = self._field("storm", "specific_storage")
        sx, sy = slope_fields_from_keys(k, self.nx, self.ny, self.dx, self.dy)
        self.E = column_offsets(sx, sy, self.dx, self.dy, ref=(FILL_BOX[0], FILL_BOX[2]))
        zk = (np.cumsum(self.dz * self.dzs) - 0.5 * self.dz * self.dzs)
        self.zc = zk[:, None, None] + self.E[None]
        self.xc, self.yc = (np.arange(self.nx) + 0.5) * self.dx, (np.arange(self.ny) + 0.5) * self.dy
        self.dump = {ph: float(self.keys[ph]["TimingInfo.DumpInterval"]) for ph in ("storm", "rec")}
        self.nframes = {ph: len(glob.glob(os.path.join(self.dir, f"{self.name}_{ph}.out.press.*.pfb"))) for ph in ("storm", "rec")}

    def _field(self, ph, f):
        return _read_pfb(os.path.join(self.dir, f"{self.name}_{ph}.out.{f}.pfb"))

    def frame(self, ph, i, velocities=True):
        b = os.path.join(self.dir, f"{self.name}_{ph}.out")
        d = dict(t=(0.0 if ph == "storm" else STORM) + i * self.dump[ph], press=_read_pfb(f"{b}.press.{i:05d}.pfb"),
                 satur=_read_pfb(f"{b}.satur.{i:05d}.pfb"))
        if velocities:
            for v in ("velx", "vely", "velz"):
                d[v] = _read_pfb(f"{b}.{v}.{i:05d}.pfb")
        return d

    def frames(self, ph, velocities=True):
        return [self.frame(ph, i, velocities) for i in range(self.nframes[ph])]

    def geom(self, psi0):
        return dict(dx=self.dx, dy=self.dy, dz=self.dz, dzs=self.dzs, por=self.por, ss=self.ss, vol=self.vol, zc=self.zc, psi0=psi0)


def meter_resolved(tag, root=REF_RUNS, series_dir=REF_SERIES):
    """A2 on one resolved run: the storm and the recession phases, their frame times checked against the reference
    series' own axis."""
    run = ResolvedRun(tag, root)
    fs, fr = run.frames("storm"), run.frames("rec")
    s = _npz(os.path.join(series_dir, f"bp0_loam_{tag}.npz"))
    t_ref = np.asarray(s["times"], float)
    t_frames = np.array([f["t"] for f in fs] + [f["t"] for f in fr[1:]])
    if t_frames.size != t_ref.size or np.abs(t_frames - t_ref).max() > 1e-9:
        raise ValueError(f"{tag}: frame times disagree with the reference series' axis")
    psi0 = fs[0]["press"]
    g = run.geom(psi0)
    out = dict(storm=phase_meter(fs, FILL_BOX, g), recession=phase_meter(fr, FILL_BOX, g),
               state_junction=float(np.abs(fs[-1]["press"] - fr[0]["press"]).max()), box=list(FILL_BOX),
               box_xy=[float(run.xc[FILL_BOX[2]] - run.dx / 2), float(run.xc[FILL_BOX[3]] + run.dx / 2),
                       float(run.yc[FILL_BOX[0]] - run.dy / 2), float(run.yc[FILL_BOX[1]] + run.dy / 2)])
    return out, run, fs, fr


def resolved_storage(run, frames_by_ph, zones):
    """Zone storage and the pond at t = 0, rain-off (the storm's last frame) and the end (the recession's last)."""
    states = dict(t0=frames_by_ph["storm"][0], rain_off=frames_by_ph["storm"][-1], end=frames_by_ph["rec"][-1])
    out = {}
    for k, f in states.items():
        out[k] = dict(t=f["t"], total=storage(f["press"], f["satur"], run.por, run.ss, run.vol),
                      pond=pond_volume(f["press"], run.dx, run.dy),
                      zones={z: storage(f["press"], f["satur"], run.por, run.ss, run.vol, m) for z, m in zones.items()})
    return out


class RepresentedRun:
    """A W4b-1d V2b run's host states at chunk boundaries: chunk k's start = `c<k>a0.out.{press,satur}.00000.pfb` (the
    accepted end of chunk k - 1, checked at the build), the end = the archive's final fields."""

    def __init__(self, wd, npz_name):
        self.wd = wd
        self.z = _npz(os.path.join(wd, npz_name))
        self.times = np.asarray(self.z["times"], float)
        k = pftcl_keys(os.path.join(wd, "c0000a0.out.pftcl"))
        self.nx, self.ny, self.nz = (int(k[f"ComputationalGrid.N{a}"]) for a in "XYZ")
        self.dx, self.dy, self.dz = (float(k[f"ComputationalGrid.D{a}"]) for a in "XYZ")
        dzs = np.array([float(k.get(f"Cell.{i}.dzScale.Value", 1.0)) for i in range(self.nz)])
        self.vol = (self.dx * self.dy * self.dz * dzs)[:, None, None] * np.ones((self.nz, self.ny, self.nx))
        self.por = _read_pfb(os.path.join(wd, "c0000a0.out.porosity.pfb"))
        self.ss = _read_pfb(os.path.join(wd, "c0000a0.out.specific_storage.pfb"))

    def state(self, i):
        """(press, satur) at times[i]."""
        if i == self.times.size - 1:
            return np.asarray(self.z["press"], float), np.asarray(self.z["satur"], float)
        b = os.path.join(self.wd, f"c{i:04d}a0.out")
        return _read_pfb(f"{b}.press.00000.pfb"), _read_pfb(f"{b}.satur.00000.pfb")

    def index_rain_off(self):
        return int(np.flatnonzero(self.times >= STORM - 1e-9)[0])

    def storages(self, zones):
        out = {}
        for k, i in (("t0", 0), ("rain_off", self.index_rain_off()), ("end", self.times.size - 1)):
            p, s = self.state(i)
            out[k] = dict(t=float(self.times[i]), index=i, total=storage(p, s, self.por, self.ss, self.vol),
                          pond=pond_volume(p, self.dx, self.dy),
                          zones={zn: storage(p, s, self.por, self.ss, self.vol, m) for zn, m in zones.items()})
        return out


def _network_terms(z):
    """(V_network(t), pending(t)) at the represented chunk ends: the inventory from V_seg and the lag pending = the next
    chunk's delivery (the ledger's pending after the last) -- W4b-1e books' rule."""
    V = np.asarray(z["V_seg"], float).sum(axis=1)
    deliv = np.asarray(z["network_inflow"], float)               # [0] is the t = 0 placeholder; [k + 1] = chunk k's delivery
    pend = np.concatenate([[0.0], deliv[2:], [float(_json(z, "coupler_ledger")["pending"])]])
    return V, pend


# ======================================================================================================================
# A -- the stage
# ======================================================================================================================
def stage_A(out, ref_dir=OUT_1D, root=REF_RUNS, series_dir=REF_SERIES, log=print):
    """A1 + A2 + A3 and A's reading -> <out>/W4b1f_A.json."""
    t0 = time.perf_counter()
    res = {}
    # ---- A2 + the resolved storage ----
    meters, storages, runs = {}, {}, {}
    for tag in ("amp864", "amp86.4", "base"):
        m, run, fs, fr = meter_resolved(tag, root, series_dir)
        zr = zone_masks_resolved((run.nz, run.ny, run.nx), run.xc, run.yc, m["box_xy"])
        storages[tag] = resolved_storage(run, dict(storm=fs, rec=fr), zr)
        if tag != "base":
            meters[tag] = m
        runs[tag] = run
        log(f"  A2/A3 resolved {tag}: storm W {m['storm']['W'] / L:+.3f} L (closure {m['storm']['resid'] / L:+.3f} L of "
            f"{m['storm']['gross_intake'] / L:.1f} L), recession W {m['recession']['W'] / L:+.3f} L")
    res["A2"] = meters
    # ---- the represented storages ----
    rep, rep_ctl = {}, {}
    for lv in LEVELS:
        rc = RepresentedRun(os.path.join(ref_dir, f"V2b_{lv}"), "coupled.npz")
        rk = RepresentedRun(os.path.join(ref_dir, f"V2b_{lv}_ctl"), "control.npz")
        if rk.times.size != rc.times.size or np.abs(rk.times - rc.times).max() > 1e-9:
            raise ValueError(f"{lv}: the control's schedule differs from the coupled run's")
        zones = zone_masks_represented((rc.nz, rc.ny, rc.nx))
        rep[lv], rep_ctl[lv] = rc, rk
        rc.st, rk.st = rc.storages(zones), rk.storages(zones)
        log(f"  A3 represented {lv}: storages read")
    # ---- A3: the paired identity and the decomposition ----
    v2b = json.load(open(os.path.join(ref_dir, "W4b1d_V2b.json")))
    A3 = dict(represented={}, resolved={})
    for lv in LEVELS:
        rc, rk = rep[lv], rep_ctl[lv]
        V, pend = _network_terms(rc.z)
        row = {}
        for k in ("rain_off", "end"):
            i = rc.st[k]["index"]
            feat = dict(dS_host=rc.st[k]["total"] - rc.st["t0"]["total"], dV_network=float(V[i] - V[0]), pending=float(pend[i]),
                        dPond=rc.st[k]["pond"] - rc.st["t0"]["pond"])
            ctl = dict(dS_host=rk.st[k]["total"] - rk.st["t0"]["total"], dPond=rk.st[k]["pond"] - rk.st["t0"]["pond"])
            zones = {zn: dict(coupled=rc.st[k]["zones"][zn] - rc.st["t0"]["zones"][zn], control=rk.st[k]["zones"][zn] - rk.st["t0"]["zones"][zn])
                     for zn in rc.st[k]["zones"]}
            for zn in zones:
                zones[zn]["paired"] = zones[zn]["coupled"] - zones[zn]["control"]
            row[k] = dict(t=rc.st[k]["t"], feature=feat, control=ctl, P=paired_P(feat, ctl), zones=zones)
        led_c = _json(rc.z, "coupler_ledger")
        row["ledger_check"] = dict(dS_host_fields=row["end"]["feature"]["dS_host"], dS_host_ledger=float(led_c["dS_host"]),
                                   dV_network_ledger=float(led_c["dS_network"]), pending_ledger=float(led_c["pending"]))
        row["metered_dQ_all"] = float(v2b[lv]["dQ_all_m3"])
        row["metered_dQ_gap"] = float(v2b[lv]["dQ_gap_m3"])
        row["identity"] = identity_check(row["end"]["P"], row["metered_dQ_all"])
        A3["represented"][lv] = row
    sb = _npz(os.path.join(series_dir, "bp0_loam_base.npz"))
    for tag in ("amp864", "amp86.4"):
        sf = _npz(os.path.join(series_dir, f"bp0_loam_{tag}.npz"))
        row = {}
        for k in ("rain_off", "end"):
            f, c = storages[tag], storages["base"]
            feat = dict(dS_host=f[k]["total"] - f["t0"]["total"], dPond=f[k]["pond"] - f["t0"]["pond"])
            ctl = dict(dS_host=c[k]["total"] - c["t0"]["total"], dPond=c[k]["pond"] - c["t0"]["pond"])
            zones = {zn: dict(feature=f[k]["zones"][zn] - f["t0"]["zones"][zn], control=c[k]["zones"][zn] - c["t0"]["zones"][zn])
                     for zn in f[k]["zones"]}
            for zn in zones:
                zones[zn]["paired"] = zones[zn]["feature"] - zones[zn]["control"]
            row[k] = dict(t=f[k]["t"], feature=feat, control=ctl, P=paired_P(feat, ctl), zones=zones)
        row["metered_edge_reduction"] = float(np.asarray(sb["edge_cum"])[-1] - np.asarray(sf["edge_cum"])[-1])
        row["metered_gap_reduction"] = float(np.asarray(sb["edge_gap_cum"])[-1] - np.asarray(sf["edge_gap_cum"])[-1])
        row["identity"] = identity_check(row["end"]["P"], row["metered_edge_reduction"])
        A3["resolved"][tag] = row
    base_strip = storages["base"]["end"]["zones"]["fill"] - storages["base"]["t0"]["zones"]["fill"]
    Ex = A3["represented"]["L4"]["end"]["P"] - A3["resolved"]["amp864"]["end"]["P"]
    A3["Ex"] = Ex
    A3["dS_strip_base"] = base_strip
    A3["dS_strip_base_rain_off"] = storages["base"]["rain_off"]["zones"]["fill"] - storages["base"]["t0"]["zones"]["fill"]
    res["A3"] = A3
    # ---- A's reading ----
    col = {lv: (A3["represented"][lv]["end"]["zones"]["sump_col"]["coupled"], A3["represented"][lv]["end"]["zones"]["sump_col"]["control"])
           for lv in LEVELS}
    col_bt = {lv: (A3["represented"][lv]["end"]["zones"]["sump_col_below_top"]["coupled"],
                   A3["represented"][lv]["end"]["zones"]["sump_col_below_top"]["control"]) for lv in LEVELS}
    W_storm = meters["amp864"]["storm"]["W"]
    meter_ok = bool(meters["amp864"]["storm"]["validated"])
    ident_ok = bool(all(A3["represented"][lv]["identity"]["closes"] for lv in LEVELS) and A3["resolved"]["amp864"]["identity"]["closes"])
    res["reading"] = reading_A(col, Ex, base_strip, W_storm, meter_ok, ident_ok)
    res["reading"]["meter_validated_storm"] = meter_ok
    res["reading"]["identity_closes"] = ident_ok
    res["reading_companion_below_top"] = reading_A(col_bt, Ex, base_strip, W_storm, meter_ok, ident_ok)
    res["reading_sensitivity_amp86.4"] = reading_A(col, A3["represented"]["L4"]["end"]["P"] - A3["resolved"]["amp86.4"]["end"]["P"],
                                                   base_strip, meters["amp86.4"]["storm"]["W"], bool(meters["amp86.4"]["storm"]["validated"]),
                                                   bool(A3["resolved"]["amp86.4"]["identity"]["closes"]))
    # ---- A1: the decision table ----
    res["A1"] = table_A1(rep, rep_ctl, v2b, meters, storages, series_dir)
    res.update(prereg=PREREG, wall_s=time.perf_counter() - t0, units="m^3 unless marked; W + = fill -> soil; exchange + = network -> host")
    _save_json(out, "W4b1f_A", res)
    log(f"  A: reading '{res['reading']['reading']}' (prediction held: {res['reading']['prediction_held']})")
    return res


def table_A1(rep, rep_ctl, v2b, meters, storages, series_dir):
    """A1 (§2.1): one row per quantity, by horizon and phase; the spread over L1 / L2 / L4, the discrepancy L4 - amp864,
    the budget fixed from the claims (§7 deviation 3), adequate or not. OUTCOME / INTERNAL labelled."""
    rain_rate = 0.5 * 3.0 * 4.8                                   # m^3/d over the whole top
    rain_to = lambda h: rain_rate * min(h, STORM)
    sf, sb = _npz(os.path.join(series_dir, "bp0_loam_amp864.npz")), _npz(os.path.join(series_dir, "bp0_loam_base.npz"))
    tr = np.asarray(sf["times"], float)
    res_cum = dict(dQ_gap=np.asarray(sb["edge_gap_cum"]) - np.asarray(sf["edge_gap_cum"]), dQ_all=np.asarray(sb["edge_cum"]) - np.asarray(sf["edge_cum"]),
                   pond_paired=(np.asarray(sf["pond"]) - np.asarray(sf["pond"])[0]) - (np.asarray(sb["pond"]) - np.asarray(sb["pond"])[0]),
                   storage_paired=((np.asarray(sf["W_soil"]) - np.asarray(sf["W_soil"])[0]) - (np.asarray(sb["W_soil"]) - np.asarray(sb["W_soil"])[0])),
                   feature_storage=np.asarray(sf["vessel_V"]))
    ms, mr = meters["amp864"]["storm"], meters["amp864"]["recession"]
    W_cum, W_cum_rec = cumtrap(ms["times"], ms["W_series"]), cumtrap(mr["times"], mr["W_series"])
    tW = np.array(ms["times"] + mr["times"][1:])
    Wc = np.concatenate([W_cum, W_cum[-1] + W_cum_rec[1:]])
    series = {}
    for lv in LEVELS:
        z, zc = rep[lv].z, rep_ctl[lv].z
        t = np.asarray(z["times"], float)
        dts = np.diff(t)
        lg, lgc = np.asarray(z["lane_gap"]), np.asarray(zc["lane_gap"])
        la, lac = np.asarray(z["lane_all"]), np.asarray(zc["lane_all"])
        V, pend = _network_terms(z)
        deliv = np.asarray(z["network_inflow"], float)
        cap = np.concatenate([[0.0], np.cumsum(np.append(deliv[2:], float(_json(z, "coupler_ledger")["pending"])))])
        ex = np.asarray(z["exchange_rate"], float)[1:] * dts
        ret = (np.asarray(z["return_seg"], float)[1:] * dts[:, None]).sum(axis=1)
        sp = np.asarray(z["spill"], float)[1:]
        head_far = np.asarray(z["seg_head"], float) - np.asarray(z["seg_psi_far"], float)
        series[lv] = dict(t=t, dQ_gap=np.interp(t, lgc[0], lgc[1]) - lg[1], dQ_all=np.interp(t, lac[0], lac[1]) - la[1],
                          rate=np.diff(la[1]) / np.diff(la[0]), rate_ctl=np.diff(lac[1]) / np.diff(lac[0]), t_rate=la[0][1:],
                          feature_storage=V + pend, capture=cap, delivered=np.concatenate([[0.0], np.cumsum(deliv[1:])]),
                          exchange=np.concatenate([[0.0], np.cumsum(ex)]), exchange_out=np.concatenate([[0.0], np.cumsum(np.maximum(ex, 0))]),
                          exchange_in=np.concatenate([[0.0], np.cumsum(np.minimum(ex, 0))]), returned=np.concatenate([[0.0], np.cumsum(ret)]),
                          spill=np.concatenate([[0.0], np.cumsum(sp)]), pending=pend, head_far_mid=head_far[:, 9],
                          head_far_all=head_far, dry=np.asarray(z["seg_dry"], float))
    rows = []

    def add(name, label, budget, rep_vals, res_val=None, scale=None, unit="m^3"):
        spread, b, ok = adequacy(rep_vals, budget, scale)
        rows.append(dict(quantity=name, label=label, unit=unit, values={lv: float(v) for lv, v in zip(LEVELS, rep_vals)}, spread=spread,
                         budget_kind=budget, budget=b, adequate=ok, resolved=None if res_val is None else float(res_val),
                         discrepancy=None if res_val is None else float(rep_vals[-1] - res_val)))

    for h in HORIZONS:
        H = f"@{h:g}d"
        add(f"dQ_gap {H}", "OUTCOME", "arrest", [cum_at(series[lv]["t"], series[lv]["dQ_gap"], h) for lv in LEVELS], cum_at(tr, res_cum["dQ_gap"], h))
        add(f"dQ_all {H}", "OUTCOME", "pp", [cum_at(series[lv]["t"], series[lv]["dQ_all"], h) for lv in LEVELS], cum_at(tr, res_cum["dQ_all"], h), scale=rain_to(h))
        add(f"feature storage {H}", "OUTCOME", "delivery", [cum_at(series[lv]["t"], series[lv]["feature_storage"], h) for lv in LEVELS],
            cum_at(tr, res_cum["feature_storage"], h))
        add(f"capture {H}", "INTERNAL", "delivery", [cum_at(series[lv]["t"], series[lv]["capture"], h) for lv in LEVELS])
        add(f"delivered {H}", "INTERNAL", "delivery", [cum_at(series[lv]["t"], series[lv]["delivered"], h) for lv in LEVELS])
        add(f"returned {H}", "INTERNAL", "delivery", [cum_at(series[lv]["t"], series[lv]["returned"], h) for lv in LEVELS])
        add(f"spill {H}", "INTERNAL", "delivery", [cum_at(series[lv]["t"], series[lv]["spill"], h) for lv in LEVELS])
        add(f"wall exchange net {H} (+ = network -> host; resolved W + = fill -> soil)", "INTERNAL", "sign",
            [cum_at(series[lv]["t"], series[lv]["exchange"], h) for lv in LEVELS], cum_at(tW, Wc, h))
        add(f"fill head - far psi, segment 9 {H}", "INTERNAL", "sign", [cum_at(series[lv]["t"], series[lv]["head_far_mid"], h) for lv in LEVELS], unit="m")
    # paired storage / pond at the three states (from the fields, A3)
    for k in ("rain_off", "end"):
        h = STORM if k == "rain_off" else T_END
        add(f"paired storage P {k}", "OUTCOME", "pp", [_P_of(rep, rep_ctl, lv, k) for lv in LEVELS],
            (storages["amp864"][k]["total"] + storages["amp864"][k]["pond"] - storages["amp864"]["t0"]["total"] - storages["amp864"]["t0"]["pond"])
            - (storages["base"][k]["total"] + storages["base"][k]["pond"] - storages["base"]["t0"]["total"] - storages["base"]["t0"]["pond"]), scale=rain_to(h))
        add(f"paired pond {k}", "OUTCOME", "pp", [(rep[lv].st[k]["pond"] - rep[lv].st["t0"]["pond"]) - (rep_ctl[lv].st[k]["pond"] - rep_ctl[lv].st["t0"]["pond"]) for lv in LEVELS],
            (storages["amp864"][k]["pond"] - storages["amp864"]["t0"]["pond"]) - (storages["base"][k]["pond"] - storages["base"]["t0"]["pond"]), scale=rain_to(h))
    # by phase: the exchange gross and net, the internal partition
    for ph_name, sel in (("storm", lambda t: t <= STORM_EDGE), ("recession", lambda t: t > STORM_EDGE)):
        for q, lab in (("exchange", "net"), ("exchange_out", "gross + (network -> host)"), ("exchange_in", "gross - (host -> network)")):
            vals = []
            for lv in LEVELS:
                s = series[lv]
                i = int(np.flatnonzero(s["t"] <= STORM_EDGE)[-1])
                vals.append(s[q][i] - s[q][0] if ph_name == "storm" else s[q][-1] - s[q][i])
            rv = None
            if q == "exchange":
                rv = meters["amp864"][ph_name]["W"]
            elif q == "exchange_out":
                rv = meters["amp864"][ph_name]["W_out"]
            else:
                rv = meters["amp864"][ph_name]["W_in"]
            add(f"wall exchange {lab}, {ph_name}", "INTERNAL", "sign" if q == "exchange" else None, vals, rv)
    # the hydrograph: peak per-chunk rate and its time, the largest per-chunk excess over the control
    tr_rate = np.diff(np.asarray(sf["edge_cum"])) / np.diff(tr)
    tb_rate = np.diff(np.asarray(sb["edge_cum"])) / np.diff(tr)
    add("peak runoff rate, feature (all lanes)", "OUTCOME", None, [float(series[lv]["rate"].max()) for lv in LEVELS], float(tr_rate.max()), unit="m^3/d")
    add("peak runoff rate time, feature", "OUTCOME", None, [float(series[lv]["t_rate"][int(np.argmax(series[lv]["rate"]))]) for lv in LEVELS],
        float(tr[1:][int(np.argmax(tr_rate))]), unit="d")
    add("peak runoff rate, control", "OUTCOME", None, [float(series[lv]["rate_ctl"].max()) for lv in LEVELS], float(tb_rate.max()), unit="m^3/d")
    add("largest per-chunk excess feature - control", "OUTCOME", None, [float((series[lv]["rate"] - series[lv]["rate_ctl"]).max()) for lv in LEVELS],
        float((tr_rate - tb_rate).max()), unit="m^3/d")
    add("dry contact, chunks open (any segment)", "INTERNAL", None, [float((series[lv]["dry"] != 0).any(axis=1).sum()) for lv in LEVELS], unit="chunks")
    return dict(rows=rows, horizons=list(HORIZONS),
                note=("represented = W4b-1d V2b_<lv> + _ctl; resolved = bp0_loam_amp864 / base; cumulative series interpolated linearly at the "
                      "horizons; the represented lanes are the host's lane series, the resolved edge the Manning reconstruction on the last row "
                      "(different meters); the resolved exchange counterpart is A2's W (+ = fill -> soil), the represented exchange + = network -> host "
                      "(both + = out of the feature)"))


def _P_of(rep, rep_ctl, lv, k):
    rc, rk = rep[lv], rep_ctl[lv]
    V, pend = _network_terms(rc.z)
    i = rc.st[k]["index"]
    feat = dict(dS_host=rc.st[k]["total"] - rc.st["t0"]["total"], dV_network=float(V[i] - V[0]), pending=float(pend[i]),
                dPond=rc.st[k]["pond"] - rc.st["t0"]["pond"])
    ctl = dict(dS_host=rk.st[k]["total"] - rk.st["t0"]["total"], dPond=rk.st[k]["pond"] - rk.st["t0"]["pond"])
    return paired_P(feat, ctl)


# ======================================================================================================================
# B -- capture / capacity as an interacting subsystem (mock host; no ParFlow) (§2.2)
# ======================================================================================================================
B_FILL = dict(L=1.0, w=0.25, D=0.65, n_f=0.308, K_f=864.0)      # the V2b fill (prereg §2.2)
B_AREA, B_RIM = 1.0, 0.05                                        # the sump cell [m^2] and its rim [m]
SUMP_B, EXIT_B = (0, 0), (0, 1)
B_INTERVALS = (1.0 / 288, 1.0 / 576, 1.0 / 1152)                 # the loam storm rule's 5 / 2.5 / 1.25 min
B_DELTAS = (1e-5, 5e-6)                                          # the reference's steps
Q_A = 864.0 * 0.25 * 0.65 * 0.02 / 1.0                           # KL-c's analytic throughflow, 2.808 m^3/d
B_CASES = {
    "KL-a": dict(dz=0.0, supply=[(0.0, 0.06, 1.0)], t_end=0.10),
    "KL-b": dict(dz=0.0, supply=[(0.0, 0.20, 1.0)], t_end=0.25),
    "KL-c": dict(dz=0.02, supply=[(0.0, 0.40, 4.0)], t_end=0.40),
    "KL-d": dict(dz=0.02, supply=[(0.0, 0.05, 4.0)], t_end=0.20),
}
B_REL = dict(kl_b=0.01, kl_c=0.02, kl_d=0.02, kl_d_ratio=1.5, books=1e-6, ref_resolve=1e-4, ref_exact=1e-9, ref_steady=1e-3)
B_LATE = (0.3, 0.4)                                              # KL-c's late-time window [d]


def supply_volume(schedule, t0, t1):
    """The supplied volume [m^3] over [t0, t1] of a piecewise-constant schedule [(start, end, rate m^3/d)], exactly."""
    return float(sum(r * max(min(t1, b) - max(t0, a), 0.0) for a, b, r in schedule))


class SupplyHost:
    """B's deterministic mock host (prereg §2.2): a 1 x 2 grid -- the sump cell (0, 0) of area 1 m^2 with a pond, and
    the exit cell (0, 1) that keeps what it receives (spill + return; the meter `runoff_out`). No soil, no rain. A
    prescribed supply q_s(t) [m^3/d] enters the sump pond as run-on within the chunk, integrated exactly; a negative net
    top flux removes min(request dt, pond) at the chunk's end (the PondingHost rule)."""

    def __init__(self, schedule, area=B_AREA):
        self.schedule = [tuple(map(float, x)) for x in schedule]
        self.ny, self.nx, self.area = 1, 2, float(area)
        self.pond = np.zeros((1, 2))
        self.removed = np.zeros((1, 2))
        self.t = 0.0
        self.runoff_out = self.subsurf_out = 0.0
        self.supplied = 0.0

    def run_chunk(self, dt, top, src):
        top = np.asarray(top, float)
        sup = supply_volume(self.schedule, self.t, self.t + dt)
        self.supplied += sup
        self.removed[:] = 0.0
        self.pond[SUMP_B] += sup / self.area
        f = float(top[SUMP_B])
        if f >= 0.0:
            self.pond[SUMP_B] += f * dt
        else:
            rem = min(-f * dt, float(self.pond[SUMP_B]))
            self.pond[SUMP_B] -= rem
            self.removed[SUMP_B] = rem * self.area
        g = float(top[EXIT_B])
        if g < -1e-15:
            raise RuntimeError(f"SupplyHost: a negative flux {g!r} at the exit cell")
        self.runoff_out += max(g, 0.0) * dt * self.area
        self.t += dt

    def storage(self):
        return 0.0

    def pond_volume(self):
        return float(self.pond[SUMP_B]) * self.area


def b_network(case):
    """The two-segment chain (prereg §2.2): segment 0 under the sump, connected 0 -> 1, a Blocked outlet on segment 1;
    KL-c / KL-d with segment 0's bed dz above segment 1's."""
    from pids_network.geometry import Segment
    from pids_network.graph import Network
    from pids_network.outlets import Blocked
    dz = B_CASES[case]["dz"]
    f = B_FILL
    segs = [Segment(sid=0, kind="channel", L=f["L"], w=f["w"], D=f["D"], z_bed=dz, n_f=f["n_f"], K_f=f["K_f"]),
            Segment(sid=1, kind="channel", L=f["L"], w=f["w"], D=f["D"], z_bed=0.0, n_f=f["n_f"], K_f=f["K_f"])]
    net = Network(segs)
    net.connect(0, 1)
    net.add_outlet(1, Blocked())
    return net


def _b_coupler_class():
    from pids_network.sidecar.coupler import Coupler

    class RecordingCoupler(Coupler):
        """The registered Coupler with a RECORDER on `_host_step` (instrumentation only: per chunk the start pond, the
        drain request before the cap, the cap binding and the drain applied)."""
        def __init__(self, *a, **kw):
            super().__init__(*a, **kw)
            self.rec = []

        def _host_step(self, dt, r, V, overflow_rate, exch_rate, Ew, Ed, cts, q_hat, cells_all):
            hs = super()._host_step(dt, r, V, overflow_rate, exch_rate, Ew, Ed, cts, q_hat, cells_all)
            self.rec.append(dict(dt=float(dt), P_before=float(hs["P_before"][SUMP_B]) * self.host.area,
                                 requested=float(hs["P_before"][SUMP_B]) * self.host.area, applied=float(hs["drain"][SUMP_B]) * dt * self.host.area,
                                 cap_bound=bool(hs["cap_bound"][0]), spill=float(hs["spill"][SUMP_B]) * dt * self.host.area, V_post=[float(x) for x in V]))
            return hs
    return RecordingCoupler


def run_B_coupler(case, dt, law="existing"):
    """One B run on the registered coupler path: the lag handoff, the pond-only capacity-capped drain, the rim (d_s 0.05
    m, 0 where the cap binds), the spill and every segment's return to the exit cell, the NetworkSolver at 20 substeps,
    fixed chunks of `dt` (cut at the supply switch and the end). `law` = 'existing' (M24 is built only on B's failure)."""
    if law != "existing":
        raise ValueError("M24 is built only if the existing law fails a KL case (prereg §2.2)")
    spec = B_CASES[case]
    host = SupplyHost(spec["supply"])
    net = b_network(case)
    C = _b_coupler_class()
    sw = sorted({b for _a, b, _r in spec["supply"] if b < spec["t_end"] - 1e-12})
    c = C(host, net, {0: [SUMP_B], 1: []}, {0: [SUMP_B], 1: [SUMP_B]}, {0: 0.0, 1: 0.0}, submodel=None, dt_h=dt, substeps=20,
          spill_to={SUMP_B: EXIT_B}, d_s=B_RIM, d_s_full=0.0, return_to={0: EXIT_B, 1: EXIT_B}, switch_times=sw,
          drain_q_hat_weight=0.0)
    res = c.run(spec["t_end"], rain=lambda t: 0.0)
    led = res.ledger
    times = np.asarray(res.times, float)
    dts = np.diff(times)
    deliv = np.asarray(res.network_inflow, float)[1:]
    cap = np.append(deliv[1:], float(led["pending"]))              # the chunk's capture (the lag rule)
    ret = (np.asarray(res.return_seg, float)[1:] * dts[:, None])
    spill = np.asarray(res.spill, float)[1:]
    V = np.asarray(res.V_seg, float)
    transfer = np.diff(V[:, 1]) + ret[:, 1]                        # segment 1's only inflow is the link from segment 0
    books = host.supplied - (host.pond_volume() + float(V[-1].sum() - V[0].sum()) + float(led["pending"]) + host.runoff_out + float(led["Q_outlet"]))
    return dict(case=case, dt=float(dt), law=law, chunks=int(dts.size), times=times.tolist(), capture=cap.tolist(), delivered=deliv.tolist(),
                returned=ret.sum(axis=1).tolist(), spill=spill.tolist(), transfer=transfer.tolist(), V=V.tolist(),
                cap_bound=[r["cap_bound"] for r in c.rec], requested=[r["requested"] for r in c.rec],
                totals=dict(supplied=host.supplied, captured=float(cap.sum()), delivered=float(deliv.sum()), pending=float(led["pending"]),
                            spill=float(spill.sum()), returned=float(ret.sum()), V_end=float(V[-1].sum()), pond_end=host.pond_volume(),
                            exit=host.runoff_out, books=books, throughput=host.supplied, cap_bound_chunks=int(sum(r["cap_bound"] for r in c.rec))))


def b_reference(case, delta, room="implicit"):
    """The independent monolithic fine-step integrator (prereg §2.2, §7 deviation 5): per step the intake into segment
    0 is min(q_s + P / delta, room); the pond advanced with the rim law (d_s; 0 where the intake is room-limited); the
    network one backward-Euler step with that intake (NetworkSolver.step). room = 'explicit' (as registered):
    (V_max,0 - V_0) / delta + segment 0's net outflow at the step's START head; 'implicit' (deviation 5): the same
    with the step's END head -- the step is taken with the whole available intake and segment 0's overflow (the
    part that does not fit) stays in the pond, so segment 0 never overflows and only segment 1's overflow is a return.
    Returns per-step series and the totals."""
    from pids_network.solver import NetworkSolver
    spec = B_CASES[case]
    net = b_network(case)
    sol = NetworkSolver(net)
    Vmax0 = float(net.V_max()[0])
    V = np.zeros(2)
    P = 0.0
    n = int(round(spec["t_end"] / delta))
    if abs(n * delta - spec["t_end"]) > 1e-12:
        raise ValueError("delta must tile t_end")
    tot = dict(supplied=0.0, captured=0.0, spill=0.0, returned=0.0)
    t_s, cap_s, ret_s, spill_s = np.zeros(n + 1), np.zeros(n), np.zeros(n), np.zeros(n)
    for k in range(n):
        t0, t1 = k * delta, (k + 1) * delta
        sup = supply_volume(spec["supply"], t0, t1)
        h = net.h_of_V(V)
        rates, _q = net.rates(h)
        avail = sup / delta + P / delta
        if room == "explicit":
            rm = (Vmax0 - V[0]) / delta - float(rates[0])           # -rates[0] = segment 0's net outflow at the start head
            intake = max(min(avail, rm), 0.0)
            V_new, _qo, over, _E, _it = sol.step(V, delta, np.array([intake, 0.0]), np.zeros(2))
        else:
            V_new, _qo, over, _E, _it = sol.step(V, delta, np.array([avail, 0.0]), np.zeros(2))
            intake = avail - float(over[0])                       # segment 0 pinned at V_max: its overflow is what did not fit
            over = np.array([0.0, float(over[1])])
        limited = intake < avail * (1 - 1e-12)
        P = P + sup - intake * delta
        rim = 0.0 if limited else B_RIM * B_AREA
        sp = max(P - rim, 0.0)
        P -= sp
        V = V_new
        tot["supplied"] += sup; tot["captured"] += intake * delta; tot["spill"] += sp; tot["returned"] += float(over.sum()) * delta
        t_s[k + 1], cap_s[k], ret_s[k], spill_s[k] = t1, intake * delta, float(over.sum()) * delta, sp
    tot.update(V_end=float(V.sum()), pond_end=P, books=tot["supplied"] - (P + float(V.sum()) + tot["spill"] + tot["returned"]), steps=n, delta=delta,
               room=room)
    return dict(totals=tot, t=t_s, capture=cap_s, returned=ret_s, spill=spill_s)


def window_rate(times, vols, window):
    """The mean rate [m^3/d] over `window` of per-interval volumes on `times` (each interval's volume spread uniformly)."""
    t = np.asarray(times, float)
    v = np.asarray(vols, float)
    a, b = window
    ov = np.clip(np.minimum(t[1:], b) - np.maximum(t[:-1], a), 0.0, None)
    return float((v / np.diff(t) * ov).sum() / (b - a))


def b_readings(runs, refs):
    """B's readings (§2.2, fixed): runs[case][dt] = run_B_coupler; refs[case][delta] = b_reference totals (+ series)."""
    out = dict(cases={}, gate=dict())
    V_MAX_TOT = 2 * B_FILL["n_f"] * B_FILL["w"] * B_FILL["L"] * B_FILL["D"]
    # G-B: the reference resolves and reproduces KL-a / KL-b exactly; the coupler's books close on every run
    ref_res = {}
    for case, rr in refs.items():
        a, b = (rr[d]["totals"] for d in B_DELTAS)
        rel = {k: abs(b[k] - a[k]) / max(abs(b[k]), 1e-12) for k in ("captured", "spill", "returned", "V_end")}
        ref_res[case] = dict(rel_change=rel, resolved=bool(all(v <= B_REL["ref_resolve"] or abs(b[k] - a[k]) <= B_REL["ref_exact"] for k, v in rel.items())),
                             books=max(abs(rr[d]["totals"]["books"]) for d in B_DELTAS))
    fine = {case: refs[case][B_DELTAS[-1]] for case in refs}
    ka, kb = fine["KL-a"]["totals"], fine["KL-b"]["totals"]
    exact_a = bool(abs(ka["captured"] - 0.06) <= B_REL["ref_exact"] and abs(ka["V_end"] - 0.06) <= B_REL["ref_exact"] and ka["spill"] <= B_REL["ref_exact"]
                   and ka["returned"] <= B_REL["ref_exact"])
    exact_b = bool(abs(kb["captured"] - V_MAX_TOT) <= B_REL["ref_exact"] and kb["returned"] <= B_REL["ref_exact"] and abs(kb["books"]) <= B_REL["ref_exact"])
    rc = fine["KL-c"]
    steady = dict(capture=window_rate(rc["t"], rc["capture"], B_LATE), returned=window_rate(rc["t"], rc["returned"], B_LATE),
                  spill=window_rate(rc["t"], rc["spill"], B_LATE))
    steady_ok = bool(abs(steady["capture"] / Q_A - 1) <= B_REL["ref_steady"] and abs(steady["returned"] / Q_A - 1) <= B_REL["ref_steady"]
                     and abs(steady["spill"] / (4.0 - Q_A) - 1) <= B_REL["ref_steady"])
    books_max = max(abs(r["totals"]["books"]) / r["totals"]["throughput"] for case in runs for r in runs[case].values())
    out["gate"] = dict(reference=ref_res, exact_KL_a=exact_a, exact_KL_b=exact_b, KL_c_reference_steady=steady, KL_c_reference_steady_ok=steady_ok,
                       coupler_books_max_rel=books_max, books_ok=bool(books_max <= B_REL["books"]),
                       passes=bool(all(v["resolved"] for v in ref_res.values()) and exact_a and exact_b and steady_ok and books_max <= B_REL["books"]))
    # the KL readings
    dts = sorted(runs["KL-a"], reverse=True)
    out["cases"]["KL-a"] = dict(spill={str(d): runs["KL-a"][d]["totals"]["spill"] for d in dts},
                                passes=bool(all(runs["KL-a"][d]["totals"]["spill"] <= 1e-6 for d in dts)))
    kb_rel = {str(d): runs["KL-b"][d]["totals"]["captured"] / V_MAX_TOT - 1 for d in dts}
    out["cases"]["KL-b"] = dict(captured_rel_to_Vmax=kb_rel, passes=bool(all(abs(v) <= B_REL["kl_b"] for v in kb_rel.values())
                                                                          and all(abs(runs["KL-b"][d]["totals"]["books"]) <= B_REL["books"] * runs["KL-b"][d]["totals"]["throughput"] for d in dts)))
    late = {str(d): window_rate(runs["KL-c"][d]["times"], runs["KL-c"][d]["capture"], B_LATE) for d in dts}
    err = [abs(late[str(d)] / Q_A - 1) for d in dts]
    out["cases"]["KL-c"] = dict(late_capture_rate=late, Q_a=Q_A, rel_error=dict(zip(map(str, dts), err)),
                                late_return_rate={str(d): window_rate(runs["KL-c"][d]["times"], runs["KL-c"][d]["returned"], B_LATE) for d in dts},
                                late_spill_rate={str(d): window_rate(runs["KL-c"][d]["times"], runs["KL-c"][d]["spill"], B_LATE) for d in dts},
                                monotone=bool(err[0] > err[1] > err[2]), passes=bool(err[-1] <= B_REL["kl_c"] and err[0] > err[1] > err[2]))
    rd = fine["KL-d"]["totals"]
    kd = {}
    for q in ("captured", "spill", "returned"):
        e = [abs(runs["KL-d"][d]["totals"][q] - rd[q]) / max(abs(rd[q]), 1e-12) for d in dts]
        kd[q] = dict(values={str(d): runs["KL-d"][d]["totals"][q] for d in dts}, reference=rd[q], rel_error=dict(zip(map(str, dts), e)),
                     within=bool(e[-1] <= B_REL["kl_d"]), ratios=[e[0] / e[1] if e[1] else float("inf"), e[1] / e[2] if e[2] else float("inf")],
                     converges=bool(e[-1] <= B_REL["kl_d"] and all((e[i] / e[i + 1] if e[i + 1] else float("inf")) >= B_REL["kl_d_ratio"] for i in range(2))))
    out["cases"]["KL-d"] = dict(quantities=kd, passes=bool(all(v["converges"] for v in kd.values())))
    every = all(v["passes"] for v in out["cases"].values()) and out["gate"]["books_ok"]
    out["reading"] = "existing law adequate" if every else "existing law fails"
    out["failed_cases"] = [c for c, v in out["cases"].items() if not v["passes"]]
    return out


def stage_B(out, log=print):
    """B's run matrix for the existing law (4 cases x 3 intervals) and the reference (4 cases x 2 deltas) -> W4b1f_B.json."""
    t0 = time.perf_counter()
    runs, refs, refs_explicit = {}, {}, {}
    for case in B_CASES:
        runs[case] = {d: run_B_coupler(case, d) for d in B_INTERVALS}
        refs[case] = {d: b_reference(case, d) for d in B_DELTAS}
        refs_explicit[case] = {d: b_reference(case, d, room="explicit")["totals"] for d in B_DELTAS}
        log(f"  B {case}: captured " + " / ".join(f"{runs[case][d]['totals']['captured'] / L:.3f}" for d in B_INTERVALS)
            + f" L (reference {refs[case][B_DELTAS[-1]]['totals']['captured'] / L:.3f} L)")
    rd = b_readings(runs, refs)
    res = dict(prereg=PREREG, readings=rd, wall_s=time.perf_counter() - t0, Q_a=Q_A,
               runs={c: {str(d): {k: v for k, v in r.items()} for d, r in rr.items()} for c, rr in runs.items()},
               reference={c: {str(d): r["totals"] for d, r in rr.items()} for c, rr in refs.items()},
               reference_explicit_as_registered={c: {str(d): r for d, r in rr.items()} for c, rr in refs_explicit.items()})
    _save_json(out, "W4b1f_B", res)
    log(f"  B: gate {'PASS' if rd['gate']['passes'] else 'FAIL'}; reading '{rd['reading']}' (failed: {rd['failed_cases']})")
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", default="A")
    ap.add_argument("--out", default=OUT)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    log = lambda m: print(m, flush=True)
    for st in a.stage.split(","):
        if st == "A":
            stage_A(a.out, log=log)
        elif st == "B":
            stage_B(a.out, log=log)
        else:
            raise SystemExit(f"unknown stage {st}")


if __name__ == "__main__":
    main()
