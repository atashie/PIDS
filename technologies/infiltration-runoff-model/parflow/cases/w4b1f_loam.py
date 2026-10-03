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


def phase_meter(frames, box, geom, rel=METER_REL, source=0.0):
    """A2 on one phase's frames (dicts t, press, satur, velx, vely, velz). `geom`: dx, dy, dz, dzs, por, ss, vol
    (cell volumes), zc (true cell-centre elevations), psi0 (the run's initial pressure, for the band above / below the
    initial water table). Frames whose velocity files are all zero (ParFlow's initial frame: no flux is computed at the
    IC, §7 deviation 1) take the next frame's rates. `source` = a prescribed in-box source volume over the phase [m^3]
    (§7 deviation 7: C1-off's EvapTrans supply), in the closure and the gross intake. Returns the phase's integrals [m^3]
    and the meter's closure."""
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
    out["source"] = float(source)
    out["resid"] = out["dS"] - (out["top"] - out["W"] - out["bottom"] + out["source"])
    out["gross_intake"] = out.pop("top_abs") + abs(out["source"])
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

    def __init__(self, tag, root=REF_RUNS, name=None):
        self.tag, self.name = tag, (RES_RUNS[tag] if name is None else name)      # W4b-1g: `name` for a rerun of the same deck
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
    fixed chunks of `dt` (cut at the supply switch and the end). `law` = 'existing' | 'M24' (the axial-outflow cap,
    §2.5; built on B's reading 'existing law fails', W4b1f_B.json)."""
    if law not in ("existing", "M24"):
        raise ValueError("law must be existing|M24")
    spec = B_CASES[case]
    host = SupplyHost(spec["supply"])
    net = b_network(case)
    C = _b_coupler_class()
    sw = sorted({b for _a, b, _r in spec["supply"] if b < spec["t_end"] - 1e-12})
    c = C(host, net, {0: [SUMP_B], 1: []}, {0: [SUMP_B], 1: [SUMP_B]}, {0: 0.0, 1: 0.0}, submodel=None, dt_h=dt, substeps=20,
          spill_to={SUMP_B: EXIT_B}, d_s=B_RIM, d_s_full=0.0, return_to={0: EXIT_B, 1: EXIT_B}, switch_times=sw,
          drain_q_hat_weight=0.0, capacity_law=("axial" if law == "M24" else "registered"))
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


def stage_B_M24(out, log=print):
    """M24 on B's matrix (4 cases x 3 intervals; the reference reused from W4b1f_B.json's run) -> W4b1f_B_M24.json;
    B's reading 'M24 justified' iff the existing law failed a case and M24 passes every case and the books."""
    t0 = time.perf_counter()
    prev = _load_json(out, "W4b1f_B")
    if prev is None or prev["readings"]["reading"] != "existing law fails":
        raise SystemExit("M24 runs only after B read 'existing law fails' (W4b1f_B.json)")
    runs, refs = {}, {}
    for case in B_CASES:
        runs[case] = {d: run_B_coupler(case, d, law="M24") for d in B_INTERVALS}
        refs[case] = {d: b_reference(case, d) for d in B_DELTAS}
        for d in B_DELTAS:
            if abs(refs[case][d]["totals"]["captured"] - prev["reference"][case][str(d)]["captured"]) > 1e-15:
                raise RuntimeError(f"{case}: the reference does not reproduce W4b1f_B.json")
        log(f"  B/M24 {case}: captured " + " / ".join(f"{runs[case][d]['totals']['captured'] / L:.3f}" for d in B_INTERVALS)
            + f" L (reference {refs[case][B_DELTAS[-1]]['totals']['captured'] / L:.3f} L)")
    rd = b_readings(runs, refs)
    m24_all = rd["reading"] == "existing law adequate"             # every KL case + the books, now under M24
    reading = "M24 justified" if m24_all else "unresolved"
    res = dict(prereg=PREREG, law="M24", readings=rd, B_reading=reading, wall_s=time.perf_counter() - t0, Q_a=Q_A,
               runs={c: {str(d): {k: v for k, v in r.items()} for d, r in rr.items()} for c, rr in runs.items()})
    _save_json(out, "W4b1f_B_M24", res)
    log(f"  B/M24: KL cases {'all pass' if m24_all else 'fail ' + str(rd['failed_cases'])}; B's reading '{reading}'")
    return res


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


# ======================================================================================================================
# C -- the loam contact under matched physical conditions: the contour box (§2.3; contour_box.py; §7 deviation 6)
# ======================================================================================================================
C_LEVELS = {"L1": 1.0, "L2": 0.5, "L4": 0.25}
C_TOL = dict(integrability=1e-12, still_psi=1e-3, still_S=1e-6, zero_head=1e-3)
C_RULE = dict(agree=0.25, fail=0.5, head_rms=0.05, reduction=0.10)
C_HEAD_TOL = 0.005                                               # §7 deviation 6: the 'full' phase = within 5 mm of the max head
RES_BOX_C = (0, 9, 20, 23)                                       # the resolved contour fill box (rows, columns)
C_STORM = [("storm", 0.6, 0.015, 0.5, 0.0), ("rec", 0.3, 0.0075, 0.0, 0.0)]          # C1-on / C3: 0.5 m/d x 0.6 d, then 0.3 d dry
C_SUPPLY = [("supply", 0.3, 0.0075, 0.0, 0.5), ("rest", 0.6, 0.015, 0.0, 0.0)]       # C1-off: 0.5 m^3/d into the fill's top, 0.3 d
C_STILL = [("still", 0.1, 0.01, 0.0, 0.0)]


class FieldHost:
    """The contact harness's host (§2.3 C1, §4): the represented contour twin's configuration and a represented-grid
    pressure field `press` (nz, ny, nx) set per frame; the readers the coupler's layer mapping and M9 use, a no-op chunk
    (HydrostaticHost's interface)."""

    def __init__(self, cfg, press):
        from pids_network.sidecar import parflow_host as ph
        self._ph = ph
        self.cfg, self.band = cfg, cfg.band_layers()
        self.press = np.array(press, float)
        self.nx, self.ny, self.area = cfg.nx, cfg.ny, cfg.area
        self.pond = np.zeros((cfg.ny, cfg.nx)); self.removed = np.zeros((cfg.ny, cfg.nx))
        self.runoff_out = self.subsurf_out = 0.0
        self.t = 0.0
        self.vconv = np.zeros((cfg.nz, cfg.ny, cfg.nx))          # W4b-1g K2: set per frame by the harness

    def storage(self):
        return 0.0

    def pond_volume(self):
        return 0.0

    def run_chunk(self, dt, top, src):
        self.t += dt

    def psi_at(self, cells, depths):
        return self._ph.psi_at_depths(self.cfg, self.press, cells, depths)

    def psi_kernel(self, cells):
        return np.array([float(self.press[self.band, j, i].mean()) for (j, i) in cells])

    def psi_band(self, cells, weights="thickness"):
        w = self.cfg.thick_k()[self.band] if weights == "thickness" else np.ones(self.band.size)
        w = w / w.sum()
        return np.array([float((self.press[self.band, j, i] * w).sum()) for (j, i) in cells])

    def psi_layers(self, cells):
        return np.array([self.press[self.band, j, i] for (j, i) in cells]).mean(axis=0)


def represent_field(p_res, res_dx, rep_nx, rep_dx):
    """The represented-grid pressure (nz, ny, rep_nx): per layer and row, the mean of the resolved cells inside each
    represented cell's footprint (§2.3 C1)."""
    f = int(round(rep_dx / res_dx))
    nz, ny, nx = p_res.shape
    if f * rep_nx != nx:
        raise ValueError("the grids do not nest")
    return p_res.reshape(nz, ny, rep_nx, f).mean(axis=3)


def fill_heads(press, zc, box):
    """The fill head per row [m] (true elevation): the mean of z + psi over the box's saturated cells of that row (NaN
    where none is saturated)."""
    r0, r1, c0, c1 = box
    out = np.full(r1 - r0 + 1, np.nan)
    for j in range(r0, r1 + 1):
        p = press[:, j, c0:c1 + 1]
        m = p >= 0.0
        if m.any():
            out[j - r0] = float((zc[:, j, c0:c1 + 1] + p)[m].mean())
    return out


def volumes_of_heads(heads, net, z_wt):
    """V per segment from the fill heads: the bed at the water table, V = n_f w L clip(h - z_wt, 0, D)."""
    out = np.zeros(net.n)
    for k, s in enumerate(net.segments):
        h = heads[k]
        d = 0.0 if not np.isfinite(h) else min(max(h - z_wt, 0.0), s.D)
        out[k] = d * s.n_f * s.plan_area
    return out


def contact_harness(coupler, host, times, fields, V_series, dts=None, vconv=None):
    """The represented contact driven by prescribed histories (§2.3 C1): per interval [t_i, t_i+1] the host's field is
    the frame-i field, V = V_series[i], and the coupler's own contacts(V) + _advance_submodels(dt, V, cts) advance every
    sub-model (the sequential convention: the chunk-start state). `dts` = the interval lengths when they are not the
    differences of `times` to the bit (a coupled run's own chunk lengths). Returns E, Ew, Ed per interval and segment
    [m^3/d]."""
    n = len(times) - 1
    dts = np.diff(np.asarray(times, float)) if dts is None else np.asarray(dts, float)
    E = np.zeros((n, coupler.net.n)); Ew = np.zeros_like(E); Ed = np.zeros_like(E)
    for i in range(n):
        host.press = np.asarray(fields[i], float)
        if vconv is not None:                                    # W4b-1g K2: the frame's vertical convergence (represented grid)
            host.vconv = np.asarray(vconv[i], float)
        V = np.asarray(V_series[i], float)
        cts = coupler.contacts(V)
        e, ew, ed, _F, _st, _w = coupler._advance_submodels(float(dts[i]), V, cts)
        E[i], Ew[i], Ed[i] = e, ew, ed
    return dict(E=E, Ew=Ew, Ed=Ed)


def resolved_vconv(frames, cfg, res_dx):
    """W4b-1g K2: per frame the represented-grid vertical flux convergence [1/d] from the resolved velz -- per resolved cell
    (velz[k] - velz[k+1]) / dz_k, then the mean over each represented cell's footprint; a frame without velocities (ParFlow's
    initial frame, W4b-1f §7 deviation 1) takes the next frame's."""
    out, nxt = [None] * len(frames), None
    for i in range(len(frames) - 1, -1, -1):
        vz = np.asarray(frames[i]["velz"], float)
        if not np.any(vz) and nxt is not None:
            out[i] = nxt
            continue
        dz = cfg.thick_k()[:, None, None]
        out[i] = represent_field((vz[:-1] - vz[1:]) / dz, res_dx, cfg.nx, cfg.dx)
        nxt = out[i]
    return out


def phases_of_heads(times, H, tol=C_HEAD_TOL):
    """§7 deviation 6: the C1 phases from the resolved mean fill head H(t): filling = [t_0, t_a] with t_a the first frame
    within `tol` of the maximum; full = [t_a, t_b] with t_b the last such frame; drain-down = [t_b, t_end]. Frame indices."""
    H = np.asarray(H, float)
    Hm = np.nanmax(H)
    idx = np.flatnonzero(np.isfinite(H) & (H >= Hm - tol))
    a, b = int(idx[0]), int(idx[-1])
    out = {}
    if a > 0:
        out["filling"] = (0, a)
    if b > a:
        out["full"] = (a, b)
    if b < len(H) - 1:
        out["drain-down"] = (b, len(H) - 1)
    return out


def c1_rule(phase_E, phase_W, phase_U, agree=C_RULE["agree"], fail=C_RULE["fail"]):
    """C1's reading on one run (§2.3): per phase the harness's integral E [m^3] against the metered W and the meter's
    uncertainty U. 'contact holds' iff every phase with |W| > 2U agrees in sign and every phase's |E - W| <= 0.25 max(|W|,
    2U); 'contact fails' iff any such phase disagrees in sign or any phase's error > 0.5 max(|W|, 2U); else 'partial'."""
    rows, holds, fails = {}, True, False
    for ph_name in phase_W:
        e, w_, u = float(phase_E[ph_name]), float(phase_W[ph_name]), float(phase_U[ph_name])
        scale = max(abs(w_), 2 * u)
        err = abs(e - w_)
        signed = abs(w_) > 2 * u
        sign_ok = (not signed) or (np.sign(e) == np.sign(w_))
        rows[ph_name] = dict(E=e, W=w_, U=u, scale=scale, error=err, rel=err / scale if scale > 0 else float("inf"), sign_read=signed,
                             sign_agrees=bool(sign_ok), marginal=_marginal(err / scale, agree) if scale > 0 else False)
        holds &= bool(sign_ok and err <= agree * scale)
        fails |= bool((not sign_ok) or err > fail * scale)
    verdict = "contact fails" if fails else ("contact holds" if holds else "partial")
    return dict(phases=rows, verdict=verdict)


def reading_C(c0_pass, c1_on, c1_off, c2_holds, c3_holds):
    """C's reading (§2.3, completed by §7 deviation 6): 'construction' > 'contact' > 'vertical wetting' > 'level
    evolution' > 'consistent'; a C1 'partial' that no registered outcome covers -> 'none (C1 partial)'."""
    if not c0_pass:
        return "construction"
    if c1_off == "contact fails":
        return "contact"
    if c1_off == "contact holds" and c1_on == "contact fails":
        return "vertical wetting"
    if c1_off == "contact holds" and c1_on == "contact holds":
        if c2_holds is None or c3_holds is None:
            return "pending"
        return "consistent" if (c2_holds and c3_holds) else "level evolution"
    return "none (C1 partial)"


def _cb():
    import contour_box
    return contour_box


def _rep_cfg(sumps=True):
    import w4b_ladder as w
    return w.box("contour", "loam", 0.25, sumps=sumps, liner=True, velocities=True)


def c0_integrability():
    cb = _cb()
    sx_r, sy_r = cb.slope_fields(cb.RES["nx"], cb.RES["ny"])
    cfg = _rep_cfg()
    sx_p, sy_p = (f[0] for f in cfg.slope_fields())
    cfg_c = _rep_cfg(sumps=False)
    sx_c, sy_c = (f[0] for f in cfg_c.slope_fields())
    vals = dict(resolved=float(np.abs(cb.loop_sums(sx_r, sy_r, cb.RES["dx"], cb.DY)).max()),
                represented=float(np.abs(cb.loop_sums(sx_p, sy_p, cfg.dx, cfg.dy)).max()),
                represented_control=float(np.abs(cb.loop_sums(sx_c, sy_c, cfg_c.dx, cfg_c.dy)).max()))
    return dict(max_loop_sum=vals, passes=bool(max(vals.values()) <= C_TOL["integrability"]))


def rep_ic(cfg):
    """The represented twin's (or control's) flat-water-table IC in its own discrete frame (the pit included)."""
    cb = _cb()
    sx = cfg.slope_fields()[0][0]
    return cb.flat_wt_field(sx, cfg.dx, nz=cfg.nz, dz=cfg.H / cfg.nz)


def c0_still(out, log=print):
    """C0 (ii): no rain, no supply, 0.1 d on both twins and both controls; max |dpsi| <= 1 mm, |dS| <= 1e-6 m^3."""
    import w4b1dd_diag as dd
    from pids_network.sidecar import parflow_host as ph
    cb = _cb()
    res = {}
    for tag, feature in (("C0_res_feat", True), ("C0_res_base", False)):
        dd._fresh_dir(out, tag)
        wd = os.path.join(out, tag)
        names, walls = cb.run_resolved(wd, tag, feature, C_STILL, log=log)
        n = names[0]
        from parflow.tools.io import read_pfb
        p0 = np.asarray(read_pfb(os.path.join(wd, f"{n['name']}.out.press.00000.pfb")))
        p1 = np.asarray(read_pfb(os.path.join(wd, f"{n['name']}.out.press.{n['frames'] - 1:05d}.pfb")))
        s0 = np.asarray(read_pfb(os.path.join(wd, f"{n['name']}.out.satur.00000.pfb")))
        s1 = np.asarray(read_pfb(os.path.join(wd, f"{n['name']}.out.satur.{n['frames'] - 1:05d}.pfb")))
        por = np.asarray(read_pfb(os.path.join(wd, f"{n['name']}.out.porosity.pfb")))
        vol = cb.RES["dx"] * cb.DY * cb.DZ
        res[tag] = dict(dpsi_max=float(np.abs(p1 - p0).max()), dS=storage(p1, s1, por, cb.SS, vol) - storage(p0, s0, por, cb.SS, vol),
                        ic_vs_frame0=float(np.abs(p0 - cb.flat_wt_field(cb.slope_fields(cb.RES["nx"], cb.RES["ny"])[0], cb.RES["dx"])).max()), wall_s=walls[0])
    for tag, sumps in (("C0_rep_twin", True), ("C0_rep_ctl", False)):
        dd._fresh_dir(out, tag)
        wd = os.path.join(out, tag)
        cfg = _rep_cfg(sumps)
        ic = rep_ic(cfg)
        host = ph.ParFlowHost(cfg, wd, ic=("field", ic))
        S0 = host.storage()
        t0 = time.perf_counter()
        ph.drive_schedule(host, np.linspace(0.0, 0.1, 6), lambda t: 0.0)
        res[tag] = dict(dpsi_max=float(np.abs(host.press - ic).max()), dS=host.storage() - S0, wall_s=time.perf_counter() - t0,
                        ic_check=host.ic_check)
        log(f"    {tag}: max |dpsi| {res[tag]['dpsi_max'] * 1e3:.4f} mm, dS {res[tag]['dS']:.2e} m^3")
    passes = all(v["dpsi_max"] <= C_TOL["still_psi"] and abs(v["dS"]) <= C_TOL["still_S"] for v in res.values())
    return dict(runs=res, passes=bool(passes))


def c0_zero_head(S_drain_guess=0.11, chunks=60):
    """C0 (iii): the represented contact at the hydrostatic state (V = 0: the bed at the water table), 60 chunks of the
    storm rule's 5 min (the existing criterion's procedure, test_w4b_extensions.py:394-401); |E| <= 1e-3 m^3/d per segment
    read on the last chunk; the maximum over all chunks reported. n_f does not enter at V = 0."""
    import w4b_ladder as w
    cfg = _rep_cfg()
    host = FieldHost(cfg, rep_ic(cfg))
    c, net, info, _rain, _dd = w.coupler_for(cfg, "contour", S_drain_guess, host, mapping="layers", elevation=True, profile="discrete")
    V = np.zeros(net.n)
    Es = []
    for _ in range(chunks):
        E, Ew, Ed, F, *_ = c._advance_submodels(w.DT_STORM, V, c.contacts(V))
        Es.append(E.copy())
    Es = np.array(Es)
    last = Es[-1]
    return dict(E_last=last.tolist(), E_last_max=float(np.abs(last).max()), E_max_any=float(np.abs(Es).max()),
                passes=bool(np.abs(last).max() <= C_TOL["zero_head"]))


def resolved_series(wd, names, box=RES_BOX_C):
    """The concatenated frames of a resolved contour run (every phase's frames, each later phase's frame 0 dropped: it is
    the previous phase's last state, with no velocity); per frame: t, press, satur, velocities."""
    cb = _cb()
    frames, t_off = [], 0.0
    for q, n in enumerate(names):
        for i in range(n["frames"]):
            if q > 0 and i == 0:
                continue
            b = os.path.join(wd, f"{n['name']}.out")
            frames.append(dict(t=t_off + i * n["dump"], press=_read_pfb(f"{b}.press.{i:05d}.pfb"), satur=_read_pfb(f"{b}.satur.{i:05d}.pfb"),
                               velx=_read_pfb(f"{b}.velx.{i:05d}.pfb"), vely=_read_pfb(f"{b}.vely.{i:05d}.pfb"), velz=_read_pfb(f"{b}.velz.{i:05d}.pfb")))
        t_off += n["duration"]
    return frames


def resolved_geom(wd, names, feature=True):
    cb = _cb()
    por = _read_pfb(os.path.join(wd, f"{names[0]['name']}.out.porosity.pfb"))
    sx = cb.slope_fields(cb.RES["nx"], cb.RES["ny"])[0]
    zc = cb.true_elevation(sx, cb.RES["dx"])
    vol = np.full(por.shape, cb.RES["dx"] * cb.DY * cb.DZ)
    return dict(dx=cb.RES["dx"], dy=cb.DY, dz=cb.DZ, dzs=np.ones(cb.NZ), por=por, ss=np.full(por.shape, cb.SS), vol=vol, zc=zc)


def edge_rate(press, n_pf, slope, width):
    """The Manning reconstruction of the x = L edge outflow [m^3/d] from one pressure field (feature_analysis's formula on
    the last column)."""
    d = np.maximum(np.asarray(press)[-1, :, -1], 0.0)
    return float(np.sum((np.sqrt(slope) / n_pf) * d ** (5.0 / 3.0)) * width)


def phase_integrals(times, rate_series, ph_idx):
    """{phase: trapezoid integral over the frames [a, b]} of a per-frame rate series."""
    t = np.asarray(times, float); r = np.asarray(rate_series, float)
    return {k: trap(t[a:b + 1], r[a:b + 1]) for k, (a, b) in ph_idx.items()}


def c1_run(out, label, phases_spec, S_drain=None, log=print):
    """C1 on one resolved run: the resolved feature run (fresh), then `c1_analyze`."""
    import w4b1dd_diag as dd
    cb = _cb()
    tag = f"C1_{label}"
    dd._fresh_dir(out, tag)
    wd = os.path.join(out, tag)
    names, walls = cb.run_resolved(wd, tag, True, phases_spec, log=log)
    return c1_analyze(wd, names, label, phases_spec, S_drain=S_drain, walls=walls, log=log)


def _source_volume(phases_spec, t0, t1):
    """The prescribed fill supply's volume [m^3] over [t0, t1] from a run's phase list (label, dur, dump, rain, supply)."""
    sched, ta = [], 0.0
    for _lab, dur, _dump, _rain, sup in phases_spec:
        if sup:
            sched.append((ta, ta + dur, sup))
        ta += dur
    return supply_volume(sched, t0, t1)


def c1_analyze(wd, names, label, phases_spec, S_drain=None, walls=None, log=print, contact="lumped"):
    """C1's analysis of a resolved run directory: the wall meter by phase (the prescribed source in the closure, §7
    deviation 7), the fill heads, the far field on the represented ring footprint, the contact harness -> E vs W by
    phase and C1's rule. `S_drain` None (C1-on): measured from this run's own fill box (the n_f,eff of every represented
    C run, fixed here before any represented run)."""
    import w4b_ladder as w
    cb = _cb()
    frames = resolved_series(wd, names)
    g = resolved_geom(wd, names)
    g["psi0"] = frames[0]["press"]
    S_series = None
    if S_drain is None:
        S_drain, S_series = s_drain_of(frames, g)
        log(f"  C1-{label}: S_drain = {S_drain / L:.3f} L -> n_f,eff for every represented C run")
    times = np.array([f["t"] for f in frames])
    heads = np.array([fill_heads(f["press"], g["zc"], RES_BOX_C) for f in frames])     # (frames, rows)
    H = np.array([np.nanmean(hh) if np.isfinite(hh).any() else np.nan for hh in heads])
    ph_idx = phases_of_heads(times, H)
    meter = {k: phase_meter(frames[a:b + 1], RES_BOX_C, g, source=_source_volume(phases_spec, times[a], times[b])) for k, (a, b) in ph_idx.items()}
    whole = phase_meter(frames, RES_BOX_C, g, source=_source_volume(phases_spec, times[0], times[-1]))
    cfg = _rep_cfg()
    host = FieldHost(cfg, rep_ic(cfg))
    c, net, info, _rain, _dd = w.coupler_for(cfg, "contour", S_drain, host, mapping="layers", elevation=True, profile="discrete",
                                             contact=contact)         # W4b-1g K: the contact model under test ('lumped' = W4b-1f)
    fields = [represent_field(f["press"], cb.RES["dx"], cfg.nx, cfg.dx) for f in frames]
    Vs = [volumes_of_heads(hh, net, cb.Z_WT) for hh in heads]
    vc = resolved_vconv(frames, cfg, cb.RES["dx"]) if contact == "K2" else None
    hz = contact_harness(c, host, times, fields, Vs, vconv=vc)
    E_tot = hz["E"].sum(axis=1)                                      # per interval [m^3/d]
    dts = np.diff(times)
    E_ph = {k: float((E_tot[a:b] * dts[a:b]).sum()) for k, (a, b) in ph_idx.items()}
    rule = c1_rule(E_ph, {k: m["W"] for k, m in meter.items()}, {k: m["U"] for k, m in meter.items()})
    S_fill = np.array([float((f["satur"] * g["por"] * g["vol"])[box_mask(f["press"].shape, RES_BOX_C)].sum()) for f in frames])
    res = dict(run=names, wd=wd, wall_s=walls, phases={k: [float(times[a]), float(times[b])] for k, (a, b) in ph_idx.items()},
               phase_index={k: [int(a), int(b)] for k, (a, b) in ph_idx.items()}, head_max=float(np.nanmax(H)),
               meter={k: {q: v for q, v in m.items() if q not in ("W_series", "times")} for k, m in meter.items()},
               meter_whole={q: v for q, v in whole.items() if q not in ("W_series", "times")},
               E_by_phase=E_ph, Ew_total=float((hz["Ew"].sum(axis=1) * dts).sum()), Ed_total=float((hz["Ed"].sum(axis=1) * dts).sum()),
               Ew_by_phase={k: float((hz["Ew"].sum(axis=1)[a:b] * dts[a:b]).sum()) for k, (a, b) in ph_idx.items()},
               Ed_by_phase={k: float((hz["Ed"].sum(axis=1)[a:b] * dts[a:b]).sum()) for k, (a, b) in ph_idx.items()},
               rule=rule, times=times.tolist(), H_mean=H.tolist(), E_series=E_tot.tolist(), W_series=whole["W_series"],
               S_fill_rise=(S_fill - S_fill[0]).tolist(), n_f_eff=float(info["n_f_eff"]), S_drain_used=S_drain,
               S_drain_measured=(None if S_series is None else S_drain))
    log(f"  C1 {label}: phases {res['phases']}; E {E_ph} vs W { {k: m['W'] for k, m in meter.items()} } -> {rule['verdict']}")
    return res


def c1_reread(out, log=print):
    """§7 deviation 7: C1 re-read from the existing run directories with the corrected meter -> W4b1f_C_C1r.json."""
    first = _load_json(out, "W4b1f_C_C1")
    on = c1_analyze(first["on"]["wd"], first["on"]["run"], "on", C_STORM, S_drain=None, walls=first["on"]["wall_s"], log=log)
    if abs(on["S_drain_used"] - first["S_drain"]) > 0.0:
        raise RuntimeError("the re-read's S_drain differs from the first pass's")
    off = c1_analyze(first["off"]["wd"], first["off"]["run"], "off", C_SUPPLY, S_drain=on["S_drain_used"], walls=first["off"]["wall_s"], log=log)
    r = dict(S_drain=on["S_drain_used"], on=on, off=off, deviation=7, first_pass="W4b1f_C_C1.json")
    _save_json(out, "W4b1f_C_C1r", r)
    return r


def s_drain_of(frames, g, box=RES_BOX_C):
    """The resolved fill's drainable storage: max_t of the box's storage rise (theta = satur x porosity), the way V2b's
    S_drain was measured (feature_analysis.vessel_drainable_storage)."""
    m = box_mask(frames[0]["press"].shape, box)
    S = np.array([float((f["satur"] * g["por"] * g["vol"])[m].sum()) for f in frames])
    return float((S - S[0]).max()), S - S[0]


def _phase_volume(times, per_chunk_rate, window):
    """The integral [m^3] over `window` of a per-chunk rate series on chunk boundaries `times` (rate[k] over chunk k)."""
    t = np.asarray(times, float)
    r = np.asarray(per_chunk_rate, float)
    a, b = window
    ov = np.clip(np.minimum(t[1:], b) - np.maximum(t[:-1], a), 0.0, None)
    return float((r * ov).sum())


def c2_coupler(cfg, S_drain, host, refine, supply_spec=((0.0, 0.3, 0.5),)):
    """C2's coupler (§2.3, §7 deviation 6): the represented twin's registered construction (coupler_for's settings: the
    layers mapping, M9, the discrete profile, the two-part wall, the exchange correction, FEEDBACK_1D, sub-model step
    1/64, R_out 0.5, the ring far rule) with NO sump cells (no drain, no capture, no spill) and the C1-off supply
    delivered straight into the network, equal per segment; chunks = the storm rule's while the supply runs, then the
    recession rule's, times `refine`; the switch at the supply's end."""
    import w4b_ladder as w
    from pids_network.sidecar import parflow_host as ph
    from pids_network.sidecar.coupler import Coupler
    net, seg_sump, seg_kernel, z_rim, _spill_to, far_field, info, return_to = w.chain(cfg, "contour", S_drain, profile="discrete")
    sub = dict(soil=ph.vg_of(cfg), n=w.N_SUB, r_out=w.R_OUT)
    t_off = max(b for _a, b, _r in supply_spec)
    n = net.n
    supply = lambda t0, t1: np.full(n, supply_volume(supply_spec, t0, t1) / n)
    c = Coupler(host, net, {k: [] for k in seg_sump}, seg_kernel, z_rim, submodel=sub, dt_h=ph.rnd(w.DT_STORM * refine), return_to=return_to,
                dt_h_fn=lambda t: ph.rnd((w.DT_STORM if t < t_off - 1e-12 else w.DT_REC) * refine), switch_times=[t_off],
                drain_q_hat_weight=0.0, d_s_full=0.0, far_field=far_field, entry_gate=True, exchange_correction=True, mapping="layers",
                submodel_dt_frac=1.0 / 64, elevation=True, feedback=dict(w.FEEDBACK_1D), supply=supply)
    return c, net, info


def _coupled_arrays(res):
    return dict(times=res.times, V_seg=res.V_seg, exchange_rate=res.exchange_rate, exchange_wet=res.exchange_wet, exchange_dry=res.exchange_dry,
                return_seg=res.return_seg, network_inflow=res.network_inflow, outlet_vol=res.outlet_vol, seg_head=res.seg_head,
                seg_psi_far=res.seg_psi_far, seg_wet=res.seg_wet, seg_dry=res.seg_dry, fb_flag=res.fb_flag, fb_iters=res.fb_iters,
                spill=res.spill, runoff_rate=res.runoff_rate)


def stage_C2(out, c1, log=print):
    """C2 (§2.3): the represented coupled twin under C1-off's supply at L1 and L4 against the C1-off resolved run."""
    import w4b1dd_diag as dd
    from pids_network.sidecar import parflow_host as ph
    cb = _cb()
    S_drain = float(c1["S_drain"])
    off = c1["off"]
    t_res = np.array(off["times"]); H_res = np.array(off["H_mean"])
    out_r = {}
    for lv in ("L1", "L4"):
        tag = f"C2_{lv}"
        dd._fresh_dir(out, tag)
        wd = os.path.join(out, tag)
        cfg = _rep_cfg()
        host = ph.ParFlowHost(cfg, wd, ic=("field", rep_ic(cfg)))
        c, net, info = c2_coupler(cfg, S_drain, host, C_LEVELS[lv])
        t0 = time.perf_counter()
        res = c.run(T_END, rain=lambda t: 0.0)
        wall = time.perf_counter() - t0
        host.save(os.path.join(wd, "coupled.npz"), coupler_ledger=json.dumps(res.ledger), **_coupled_arrays(res))
        times = res.times
        d = res.V_seg / np.array([s.n_f * s.plan_area for s in net.segments])[None, :]
        h_rep = cb.Z_WT + d.mean(axis=1)                              # the mean fill head (the bed at the water table)
        h_at = np.interp(t_res, times, h_rep)
        rms = {k: float(np.sqrt(np.mean((h_at[a:b + 1] - H_res[a:b + 1]) ** 2))) for k, (a, b) in off["phase_index"].items()}
        E_ph = {k: _phase_volume(times, res.exchange_rate[1:], tuple(off["phases"][k])) for k in off["phases"]}
        rule = c1_rule(E_ph, {k: m["W"] for k, m in off["meter"].items()}, {k: m["U"] for k, m in off["meter"].items()})
        led = res.ledger
        holds = bool(rule["verdict"] == "contact holds" and all(v <= C_RULE["head_rms"] for v in rms.values()))
        out_r[lv] = dict(wall_s=wall, chunks=int(times.size - 1), ledger=led, host_resid=host.ledger()["resid"], head_rms=rms, E_by_phase=E_ph,
                         rule=rule, holds=holds, V_end=float(res.V_seg[-1].sum()), V_peak=float(res.V_seg.sum(axis=1).max()),
                         S_fill_res_peak=float(max(off["S_fill_rise"])), books_network_closure=float(led["resid"]),
                         flagged=int(res.fb_flag[1:].sum()))
        log(f"  C2 {lv}: {out_r[lv]['chunks']} chunks, {wall:.0f} s; head RMS {rms}; E {E_ph} -> {rule['verdict']}; resid {led['resid']:.2e} m^3")
    return dict(levels=out_r, holds=bool(all(v["holds"] for v in out_r.values())), S_drain=S_drain)


def stage_C3(out, c1, log=print):
    """C3 (§2.3): the full forcing on both twins -- the resolved feature (= C1-on) + the resolved control; the
    represented coupled at L1 / L2 / L4 + matched controls (the current footprint convention: A read 'not readable', so
    M23 is not run)."""
    import w4b1dd_diag as dd
    import w4b_ladder as w
    from pids_network.sidecar import parflow_host as ph
    cb = _cb()
    S_drain = float(c1["S_drain"])
    on = c1["on"]
    # the resolved control
    tag = "C3_res_base"
    dd._fresh_dir(out, tag)
    wd_b = os.path.join(out, tag)
    names_b, walls_b = cb.run_resolved(wd_b, tag, False, C_STORM, log=log)
    fb_ = resolved_series(wd_b, names_b)
    ff_ = resolved_series(on["wd"], on["run"])
    gf, gb = resolved_geom(on["wd"], on["run"]), resolved_geom(wd_b, names_b)
    tr = np.array([f["t"] for f in ff_])
    rf = np.array([edge_rate(f["press"], cb.N_PF, cb.SLOPE, cb.DY) for f in ff_])
    rb = np.array([edge_rate(f["press"], cb.N_PF, cb.SLOPE, cb.DY) for f in fb_])
    cum_f, cum_b = cumtrap(tr, rf), cumtrap(tr, rb)
    i6 = int(np.argmin(np.abs(tr - STORM)))
    xc, yc = (np.arange(cb.RES["nx"]) + 0.5) * cb.RES["dx"], (np.arange(cb.RES["ny"]) + 0.5) * cb.DY
    zr = zone_masks_resolved(ff_[0]["press"].shape, xc, yc, (cb.TRENCH_X[0], cb.TRENCH_X[1], 0.0, cb.W), box=RES_BOX_C)

    def st(f, g):
        return dict(total=storage(f["press"], f["satur"], g["por"], g["ss"], g["vol"]), pond=pond_volume(f["press"], cb.RES["dx"], cb.DY),
                    zones={z: storage(f["press"], f["satur"], g["por"], g["ss"], g["vol"], m) for z, m in zr.items()})
    resolved = {}
    for k, i in (("rain_off", i6), ("end", len(tr) - 1)):
        a0, a1, b0, b1 = st(ff_[0], gf), st(ff_[i], gf), st(fb_[0], gb), st(fb_[i], gb)
        P = (a1["total"] + a1["pond"] - a0["total"] - a0["pond"]) - (b1["total"] + b1["pond"] - b0["total"] - b0["pond"])
        resolved[k] = dict(P=P, manning_reduction=float(cum_b[i] - cum_f[i]),
                           zones={z: dict(feature=a1["zones"][z] - a0["zones"][z], control=b1["zones"][z] - b0["zones"][z]) for z in zr})
    resolved["strip_control_end"] = resolved["end"]["zones"]["fill"]["control"]
    resolved["walls_s"] = walls_b
    # the represented pairs
    rep = {}
    ic_of = lambda cfg: ("field", rep_ic(cfg))
    for lv, refine in C_LEVELS.items():
        tag = f"C3_{lv}"
        for t_ in (tag, tag + "_ctl"):
            dd._fresh_dir(out, t_)
        cfg = _rep_cfg()
        d = w.pair(out, tag, cfg, "contour", S_drain, log, ic_of=ic_of, refine=refine, submodel_dt_frac=1.0 / 64, mapping="layers",
                   elevation=True, profile="discrete", feedback=dict(w.FEEDBACK_1D))
        rc = RepresentedRun(os.path.join(out, tag), "coupled.npz")
        rk = RepresentedRun(os.path.join(out, tag + "_ctl"), "control.npz")
        zones = zone_masks_represented((rc.nz, rc.ny, rc.nx), sump_col=5, rows=tuple(range(10)), kernel=(4, 6), ring=(3, 7))
        rc.st, rk.st = rc.storages(zones), rk.storages(zones)
        V, pend = _network_terms(rc.z)
        times = rc.times
        mr = []
        for R in (rc, rk):
            rates = [edge_rate(R.state(i)[0], cb.N_PF, cb.SLOPE, cb.DY) for i in range(times.size)]
            mr.append(cumtrap(times, rates))
        row = {}
        for k in ("rain_off", "end"):
            i = rc.st[k]["index"]
            feat = dict(dS_host=rc.st[k]["total"] - rc.st["t0"]["total"], dV_network=float(V[i] - V[0]), pending=float(pend[i]),
                        dPond=rc.st[k]["pond"] - rc.st["t0"]["pond"])
            ctl = dict(dS_host=rk.st[k]["total"] - rk.st["t0"]["total"], dPond=rk.st[k]["pond"] - rk.st["t0"]["pond"])
            row[k] = dict(t=float(times[i]), P=paired_P(feat, ctl), manning_reduction=float(mr[1][i] - mr[0][i]), feature=feat, control=ctl,
                          lane_reduction=float(np.interp(times[i], *np.asarray(rk.z["lane_all"])) - np.interp(times[i], *np.asarray(rc.z["lane_all"]))),
                          zones={z: dict(coupled=rc.st[k]["zones"][z] - rc.st["t0"]["zones"][z], control=rk.st[k]["zones"][z] - rk.st["t0"]["zones"][z])
                                 for z in zones})
        ex = np.asarray(rc.z["exchange_rate"], float)[1:]
        E_ph = {k: _phase_volume(times, ex, tuple(on["phases"][k])) for k in on["phases"]}
        rule = c1_rule(E_ph, {k: m["W"] for k, m in on["meter"].items()}, {k: m["U"] for k, m in on["meter"].items()})
        red_rep, red_res = row["end"]["manning_reduction"], resolved["end"]["manning_reduction"]
        within = bool(abs(red_rep - red_res) <= C_RULE["reduction"] * abs(red_res))
        led = _json(rc.z, "coupler_ledger")
        rep[lv] = dict(pair={k: v for k, v in d.items() if k != "coupled" and k != "control"}, coupled_summary={k: d["coupled"][k] for k in ("wall_s", "chunks", "resid_over_rain") if k in d["coupled"]},
                       control_summary={k: d["control"][k] for k in ("wall_s", "chunks", "resid_over_rain", "schedule_identity") if k in d["control"]},
                       states=row, E_by_phase=E_ph, rule=rule, reduction_within_10pct=within, holds=bool(within and rule["verdict"] == "contact holds"),
                       network_closure=float(led["resid"]), host_resid_over_rain=float(d["coupled"].get("resid_over_rain", float("nan"))),
                       Ex_vs_strip=dict(Ex=row["end"]["P"] - resolved["end"]["P"], strip=resolved["strip_control_end"]),
                       V_rain_off=float(V[rc.st["rain_off"]["index"]]), V_end=float(V[-1]),
                       S_fill_res_rain_off=float(on["S_fill_rise"][i6]), S_fill_res_end=float(on["S_fill_rise"][-1]))
        log(f"  C3 {lv}: reduction (Manning) rep {red_rep / L:.1f} L vs res {red_res / L:.1f} L (within 10 %: {within}); P rep "
            f"{row['end']['P'] / L:.1f} vs res {resolved['end']['P'] / L:.1f} L; E {E_ph} -> {rule['verdict']}")
    return dict(resolved=resolved, represented=rep, holds_L4=bool(rep["L4"]["holds"]), S_drain=S_drain)


def stage_C(out, parts="C0,C1,C2,C3", log=print):
    """C0 -> C1 -> C2 -> C3 (§2.3); each part -> W4b1f_C_<part>.json (written once)."""
    t0 = time.perf_counter()
    parts = [x for x in parts.split(",") if x]
    if "C0" in parts:
        r = dict(integrability=c0_integrability(), zero_head=c0_zero_head())
        r["still"] = c0_still(out, log=log)
        r["passes"] = bool(r["integrability"]["passes"] and r["still"]["passes"])
        r["zero_head_note"] = "(iii) reported; a failure is a construction finding (§2.3), not a C0 gate"
        _save_json(out, "W4b1f_C_C0", r)
        log(f"  C0: integrability {r['integrability']['passes']}, still {r['still']['passes']}, zero-head {r['zero_head']['passes']} "
            f"(last max |E| {r['zero_head']['E_last_max']:.2e} m^3/d)")
    if "C1" in parts:
        c0 = _load_json(out, "W4b1f_C_C0")
        if c0 is None or not c0["passes"]:
            raise SystemExit("C1 runs only after C0 passes")
        on = c1_run(out, "on", C_STORM, S_drain=None, log=log)
        off = c1_run(out, "off", C_SUPPLY, S_drain=on["S_drain_used"], log=log)
        _save_json(out, "W4b1f_C_C1", dict(S_drain=on["S_drain_used"], on=on, off=off))
    if "C1r" in parts:
        c1_reread(out, log=log)
    if "C2" in parts or "C3" in parts:
        c1 = _load_json(out, "W4b1f_C_C1r") or _load_json(out, "W4b1f_C_C1")
        if c1 is None:
            raise SystemExit("C2 / C3 need C1 (S_drain)")
    if "C2" in parts:
        _save_json(out, "W4b1f_C_C2", stage_C2(out, c1, log=log))
    if "C3" in parts:
        _save_json(out, "W4b1f_C_C3", stage_C3(out, c1, log=log))
    log(f"  C ({','.join(parts)}): {time.perf_counter() - t0:.0f} s")


# ======================================================================================================================
# D -- one confirmation on V2b with the frozen candidate set (§2.4; §7 deviation 8)
# ======================================================================================================================
D_CANDIDATES = ("M24",)                                          # frozen in §7 deviation 8 (A 'not readable', B 'M24 justified', C 'contact')
D_BAND = (0.157, 0.167)                                          # V2b's arrest band [m^3] (plan §5; unchanged)
D_REFINE = {"L1": 1.0, "L2": 0.5, "L4": 0.25}
G_HOST, G_NET = 1e-3, 1e-8                                       # G-C / G-D: host resid / rain; the network closure [m^3]


def stage_D(out, levels=LEVELS, log=print):
    """V2b at each level with the frozen candidate set and a fresh matched control (the W4b-1d construction + M24) ->
    W4b1f_D_<level>.json."""
    import w4b1dd_diag as dd
    import w4b_ladder as w
    import w4b1e_timing as tm
    if D_CANDIDATES != ("M24",):
        raise SystemExit("the D driver runs the frozen set of §7 deviation 8")
    for lv in levels:
        tag = f"D_V2b_{lv}"
        if _load_json(out, f"W4b1f_D_{lv}") is not None:
            continue
        for t_ in (tag, tag + "_ctl"):
            dd._fresh_dir(out, t_)
        t0 = time.perf_counter()
        d = w.pair(out, tag, w.box("pad", "loam", 0.25, sumps=True, velocities=True), "pad", 0.210, log, refine=D_REFINE[lv],
                   submodel_dt_frac=1.0 / 64, mapping="layers", elevation=True, profile="discrete", feedback=dict(w.FEEDBACK_1D),
                   capacity_law="axial")
        z = _npz(os.path.join(out, tag, "coupled.npz"))
        led = _json(z, "coupler_ledger")
        b = tm.books(z, led)
        part = tm.storm_partition(z, led)
        res = dict(level=lv, candidates=list(D_CANDIDATES), wall_s=time.perf_counter() - t0, dQ_gap_m3=d["dQ_gap_m3"], dQ_all_m3=d["dQ_all_m3"],
                   inside_band=bool(D_BAND[0] <= d["dQ_gap_m3"] <= D_BAND[1]), band=list(D_BAND),
                   host_resid_over_rain=float(d["coupled"]["resid_over_rain"]), control_resid_over_rain=float(d["control"]["resid_over_rain"]),
                   network_closure=tm.network_closure(z, led), schedule_identity=bool(d["control"]["schedule_identity"]),
                   storm_exchange_wet=float(b["storm"]["exchange_wet"]), storm_exchange=float(b["storm"]["exchange"]),
                   recession_exchange=float(b["recession"]["exchange"]), partition=part, ledger=led,
                   coupled={k: v for k, v in d["coupled"].items() if not isinstance(v, (list, dict))},
                   control={k: v for k, v in d["control"].items() if not isinstance(v, (list, dict))})
        _save_json(out, f"W4b1f_D_{lv}", res)
        log(f"  D {lv}: arrest {d['dQ_gap_m3'] / L:.3f} L (band [157, 167]: {res['inside_band']}); all lanes {d['dQ_all_m3'] / L:.3f} L; "
            f"storm exchange {res['storm_exchange'] / L:+.3f} L; host resid/rain {res['host_resid_over_rain']:.2e}; network closure {res['network_closure']:.2e} m^3")


def A1_for(out, prefix, ctl_suffix="_ctl", levels=LEVELS, root=REF_RUNS, series_dir=REF_SERIES):
    """A1's table on a set of V2b runs `<prefix><lv>` (+ `_ctl`) -- the D runs."""
    meters, storages = {}, {}
    for tag in ("amp864", "base"):
        m, run, fs, fr = meter_resolved(tag, root, series_dir)
        storages[tag] = resolved_storage(run, dict(storm=fs, rec=fr), zone_masks_resolved((run.nz, run.ny, run.nx), run.xc, run.yc, m["box_xy"]))
        meters[tag] = m
    rep, rep_ctl = {}, {}
    for lv in levels:
        rc = RepresentedRun(os.path.join(out, f"{prefix}{lv}"), "coupled.npz")
        rk = RepresentedRun(os.path.join(out, f"{prefix}{lv}{ctl_suffix}"), "control.npz")
        zones = zone_masks_represented((rc.nz, rc.ny, rc.nx))
        rc.st, rk.st = rc.storages(zones), rk.storages(zones)
        rep[lv], rep_ctl[lv] = rc, rk
    return table_A1(rep, rep_ctl, None, meters, storages, series_dir)


def host_resid_scaled(path):
    """The host's own ledger residual over the run's external input: the rain, or for the rainless C2 the supplied
    volume (§7 deviation 9)."""
    z = _npz(path)
    H, C = _json(z, "ledger"), _json(z, "coupler_ledger")
    scale = C["rain"] if C["rain"] > 0 else C.get("supplied", float("nan"))
    return float(H["resid"]) / scale


def network_closure_npz(path):
    import w4b1e_timing as tm
    z = _npz(path)
    return tm.network_closure(z, _json(z, "coupler_ledger"))


def evaluate(out):
    """The gates and readings of the package -> W4b1f_gates.json (written once)."""
    A = _load_json(out, "W4b1f_A")
    B, BM = _load_json(out, "W4b1f_B"), _load_json(out, "W4b1f_B_M24")
    C0, C1, C2, C3 = (_load_json(out, f"W4b1f_C_{p}") for p in ("C0", "C1r", "C2", "C3"))
    Dl = {lv: _load_json(out, f"W4b1f_D_{lv}") for lv in LEVELS}
    g = dict(prereg=PREREG)
    g["A"] = dict(reading=A["reading"]["reading"], G_A=dict(meter_validated_storm=A["reading"]["meter_validated_storm"],
                                                            identity_closes=A["reading"]["identity_closes"]),
                  clauses=A["reading"]["clauses"], prediction_held=A["reading"]["prediction_held"],
                  identity={"represented": {lv: A["A3"]["represented"][lv]["identity"] for lv in LEVELS},
                            "resolved": {t: A["A3"]["resolved"][t]["identity"] for t in A["A3"]["resolved"]}},
                  W_storm_amp864=A["A2"]["amp864"]["storm"]["W"], W_storm_amp86_4=A["A2"]["amp86.4"]["storm"]["W"])
    g["B"] = dict(G_B=B["readings"]["gate"]["passes"], existing=B["readings"]["reading"], failed=B["readings"]["failed_cases"],
                  M24=BM["B_reading"] if BM else None, M24_failed=BM["readings"]["failed_cases"] if BM else None,
                  prediction_held=bool("KL-c" in B["readings"]["failed_cases"] and BM is not None and BM["B_reading"] == "M24 justified"))
    c_net, c_host = {}, {}
    for name in ([f"C2_{lv}" for lv in ("L1", "L4")] + [f"C3_{lv}" for lv in C_LEVELS]):
        pth = os.path.join(out, name, "coupled.npz")
        if os.path.exists(pth):
            c_net[name], c_host[name] = network_closure_npz(pth), host_resid_scaled(pth)
    host_ok = [abs(v) <= G_HOST for v in c_host.values()]
    g["C"] = dict(G_C0=C0["passes"], zero_head=C0["zero_head"], C1_on=C1["on"]["rule"]["verdict"], C1_off=C1["off"]["rule"]["verdict"],
                  C2_holds=C2["holds"] if C2 else None, C3_holds_L4=C3["holds_L4"] if C3 else None, network_closure=c_net,
                  host_resid_scaled=c_host, G_C_by_run={k: bool(abs(c_net[k]) <= G_NET and abs(c_host[k]) <= G_HOST) for k in c_net},
                  G_C=bool(all(abs(v) <= G_NET for v in c_net.values()) and all(host_ok)),
                  reading=reading_C(C0["passes"], C1["on"]["rule"]["verdict"], C1["off"]["rule"]["verdict"],
                                    C2["holds"] if C2 else None, C3["holds_L4"] if C3 else None),
                  predictions=dict(C0_i_ii=bool(C0["integrability"]["passes"] and C0["still"]["passes"]),
                                   C1_off_holds=C1["off"]["rule"]["verdict"] == "contact holds",
                                   C1_on_holds_or_partial=C1["on"]["rule"]["verdict"] in ("contact holds", "partial")))
    if all(Dl.values()):
        g["D"] = dict(candidates=list(D_CANDIDATES), arrest={lv: Dl[lv]["dQ_gap_m3"] for lv in LEVELS}, band=list(D_BAND),
                      inside_L4=Dl["L4"]["inside_band"], dQ_all={lv: Dl[lv]["dQ_all_m3"] for lv in LEVELS},
                      storm_exchange={lv: Dl[lv]["storm_exchange"] for lv in LEVELS},
                      host_resid_scaled={lv: host_resid_scaled(os.path.join(out, f"D_V2b_{lv}", "coupled.npz")) for lv in LEVELS},
                      G_D=bool(all(abs(host_resid_scaled(os.path.join(out, f"D_V2b_{lv}", "coupled.npz"))) <= G_HOST and abs(Dl[lv]["network_closure"]) <= G_NET
                                   and Dl[lv]["schedule_identity"] for lv in LEVELS)),
                      books={lv: dict(host=Dl[lv]["host_resid_over_rain"], network=Dl[lv]["network_closure"], schedule=Dl[lv]["schedule_identity"]) for lv in LEVELS},
                      prediction="'with M23, V2b's end arrest in [157, 167] L at L4' -- not testable: M23 was not triggered (A 'not readable')")
    _save_json(out, "W4b1f_gates", g)
    return g


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", default="A")
    ap.add_argument("--out", default=OUT)
    ap.add_argument("--parts", default="")
    ap.add_argument("--levels", default="")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    log = lambda m: print(m, flush=True)
    for st in a.stage.split(","):
        if st == "A":
            stage_A(a.out, log=log)
        elif st == "B":
            stage_B(a.out, log=log)
        elif st == "B_M24":
            stage_B_M24(a.out, log=log)
        elif st == "C":
            stage_C(a.out, a.parts or "C0,C1,C2,C3", log=log)
        elif st == "D":
            stage_D(a.out, tuple(x for x in (a.levels or "L1,L2,L4").split(",") if x), log=log)
        elif st == "D_A1":
            _save_json(a.out, "W4b1f_D_A1", A1_for(a.out, "D_V2b_"))
        elif st == "W4b1f_summary":
            evaluate(a.out)
        else:
            raise SystemExit(f"unknown stage {st}")


if __name__ == "__main__":
    main()
