"""W4b-2p (prereg docs/plans/2026-11-13-W4b-2p-pathway-prereg.md, amended §13 on Codex's prereg review): the pathway of the coupling-led
change inside the chunks, from the W4b-2u archive. Written before the code.

Three kinds of tests (prereg §13-12), named apart:
- **unit** tests of a pure rule (the fate, the carry test, the labels, the decision table, the populations, the classifier of opened files);
- **stage-path** tests on a toy archive in the real schema (prereg F1): six arms on the K_fo parent schedule split 1, 2 or 4 ways; M43 built
  by the solver's own rule (backward Euler with the cap min(E_proposal, max(V_n / dt + I, 0)), links and outlet at the step's end state);
  retained records with `inflow`, `E_proposal`, `accepted` and the contact books; per-step meters with the sump pond's balance; R_h's
  pieces meter and piece-0 outputs (real pfb files); host states with press and satur on a small grid, read by the real storage functions
  (`parflow_host.storage_of`, `specific_storage_change`, `w4b2a.rep_rows`); an E record with each arm's class values. These run G, Z, L
  and S. They replace one reader only, W4b-2u's comparison reader (it reads ParFlow logs, decks and meter records), with a fixture whose
  schema TI checks against the real reader's output (the relaxation of W4b-2l §12-12, stated in prereg §13-12);
- **integration** tests (TI) on the real W4b-2u archive, read only, all six arms, with the real reader; TI-F changes the real data in
  memory only. No ParFlow."""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import types

import numpy as np
import pytest

from test_w4b_extensions import _ladder                                  # noqa: E402

quiet = lambda *a, **k: None                                             # noqa: E731
ROOT_REAL = os.path.expanduser("~/parflow-runs")
SRC_U = os.path.join(ROOT_REAL, "w4b2u")
ARCH = all(os.path.isdir(os.path.join(SRC_U, a_)) for a_ in ("Cid", "H", "Rh", "Q", "QK", "QT")) and \
    os.path.exists(os.path.join(SRC_U, "W4b2u_review.json"))
KFO_UNITS = [3472] * 62 + [1736] + [3472] * 5 + [1736] + [3472] * 4 + [4066, 20833, 16767, 20833, 20833, 20833, 20833]
DURS = [n * 1e-6 for n in KFO_UNITS]
AREA, NR, SC, NY, NX, NZ, TOP = 0.05, 19, 6, 20, 12, 2, 1
DX, DY = 0.25, 0.2
THICK = np.array([0.5, 0.05])
T_OFF = sum(KFO_UNITS[:73]) * 1e-6                                       # the rain stops at boundary 73
ENDP = [24, 36, 48, 60, 73, 76, 78, 80]                                  # the OBS endpoints are these parent boundaries
M_ARM = dict(Cid=1, H=2, Rh=1, Q=4, QK=4, QT=4)
NSUB = dict(Cid=40, H=40, Rh=40, Q=40, QK=80, QT=40)
METERS = dict(Cid="M_Cid_meter.npz", H="M_H_meter.npz", Rh="M2_Rh_meter.npz", Q="M2_Q_meter.npz", QK="M_QK_meter.npz", QT="M2_QT_meter.npz")
N_F, SEG_W, SEG_L = 0.3, 0.25, 1.0
STEP_FR = (0.1, 0.2, 0.3, 0.4)                                           # the host steps of a fine chunk (fractions of its dt)
S_IC, P_IC = 0.4, -1.0                                                   # the toy host's initial saturation and pressure
CLASS_TERMS = ("rain", "sx_in", "sx_out", "sy_in", "sy_out", "s_down_in", "s_down_out", "sbnd_out", "infil", "ii_in", "ii_out",
               "iii_in", "iii_out", "iv_in", "iv_out", "v_in", "v_out", "y0_in", "y0_out", "yN_in", "yN_out", "c_R", "dS_R", "dSs_R",
               "dPond_R", "src_R")


def _p():
    _ladder()
    import w4b2p
    return w4b2p


def _u():
    _ladder()
    import w4b2u
    return w4b2u


def _pt():
    return [sum(KFO_UNITS[:p]) * 1e-6 for p in range(81)]


# ==== the toy host: the real storage functions on a small grid =======================================================================
def toy_host_cfg():
    return types.SimpleNamespace(soil="loam", frac_soil=None, thick_k=lambda: THICK.copy(), area=AREA, dx=DX, dy=DY)


def _por():
    from pids_network.sidecar import parflow_host as ph
    return float(ph.SOILS["loam"]["theta_s"])


def _ss():
    from pids_network.sidecar import parflow_host as ph
    return float(ph.SS)


def _sealed():
    m = np.zeros((NZ, NY, NX), bool)
    m[0, :NR, SC] = True
    return m


def toy_storage(h0, h1):
    from pids_network.sidecar import parflow_host as ph
    hc = toy_host_cfg()
    return float(ph.storage_of(hc, np.asarray(h1["satur"], float)) - ph.storage_of(hc, np.asarray(h0["satur"], float))
                 + ph.specific_storage_change(hc, h0["press"], h0["satur"], h1["press"], h1["satur"]))


def toy_ic_satur(press):
    return np.full(np.shape(press), S_IC)


def toy_tau(st0, st, V, pending):
    """R's soil storage per row (the sump cell and the sealed cell) from t = 0, by W4b-2a's own function."""
    import w4b2a as a_
    geom = a_.rep_geom_of(dict(shape=(NZ, NY, NX), dx=DX, dy=DY, thick=THICK, por=_por(), ss=_ss(), col=SC, sealed=_sealed()))
    rr = a_.rep_rows(st, st0, geom, V, pending)
    return np.asarray(rr["top"], float) + np.asarray(rr["sealed"], float)


class ToyNet:
    """The toy chain's flow laws at a state (the solver's backward Euler uses the step's end head): link r -> r + 1 = lam V_r, the
    outlet of row 18 = lam_out V_18 (heads equal volumes)."""

    def __init__(self, lam, lam_out):
        self.lam, self.lam_out = float(lam), float(lam_out)
        self.n, self.outlets = NR, [(NR - 1, None)]

    def h_of_V_ext(self, V):
        return np.asarray(V, float).copy()

    def link_flows(self, h):
        return self.lam * np.asarray(h, float)[:-1], None, None

    def outlet_flows(self, h):
        return np.array([self.lam_out * float(np.asarray(h, float)[-1])]), None


def toy_share(frac):
    return 0.05 * np.asarray(frac, float)


def toy_cfg(lam=1.0, lam_out=1.0):
    return dict(area=AREA, sump_cells=[(r, SC) for r in range(NR)], durs=list(DURS), storage_fn=toy_storage, nsub=dict(NSUB), n_f=N_F,
                seg_w=SEG_W, seg_l=SEG_L, net=ToyNet(lam, lam_out), share_fn=toy_share, tau_fn=toy_tau, ic_satur_fn=toy_ic_satur,
                meters=dict(METERS), pieces_meter="M2_Rh_pieces_meter.npz",
                applicability=dict(drain_q_hat_weight=0.0, supply=False, supply_default_none=True, on_limit="flag", hold_rate=False))


def _write_pfb(path, arr):
    from parflow.tools.io import write_pfb
    write_pfb(path, np.asarray(arr, float), dist=False)


def _backward_euler(Vn, I, e, dt, lam, lam_out):
    """(Id - dt A) V = Vn + dt (I - e), A the toy chain's linear routing."""
    A = np.zeros((NR, NR))
    for r_ in range(NR - 1):
        A[r_, r_] -= lam
        A[r_ + 1, r_] += lam
    A[NR - 1, NR - 1] -= lam_out
    return np.linalg.solve(np.eye(NR) - dt * A, Vn + dt * (I - e))


def _state(Wj, dj):
    """The toy host state at a boundary: the pressure P_IC with the sump ponds in the top layer, a uniform saturation S_IC + dj."""
    press = np.full((NZ, NY, NX), P_IC)
    press[-1, :NR, SC] = np.asarray(Wj, float) / AREA
    return press, np.full((NZ, NY, NX), S_IC + dj)


def _stor(press0, satur0, press1, satur1):
    from pids_network.sidecar import parflow_host as ph
    hc = toy_host_cfg()
    return (float(ph.storage_of(hc, satur1) - ph.storage_of(hc, satur0)), float(ph.specific_storage_change(hc, press0, satur0, press1, satur1)))


def toy_arm(root, arm, J0=0.6, R0=0.6, E0=0.08, TW=0.11, kappa=0.4, lam=1.0, lam_out=1.0, arr_extra=0.0, pieces=False, liner_in=1e-6,
            wet_out=0.0, scale_at=None, cap_at=None, frac_scale=1.0, cap_frac=1.0):
    """One arm in the archive schema. J0: the arrival rate at the sumps (m³/d over the rows); E0: the wall's proposal at the start, falling
    to 0 at TW (d), plus kappa V; liner_in: the liners' inflow rate per row (m³/d); wet_out: a fraction of the wall's gross outflow that
    returns (the contact's inward part)."""
    u = _u()
    m = M_ARM[arm]
    fine = u.fine_schedule(DURS, m)
    dts = [f_["dt"] for f_ in fine]
    n = len(dts)
    N = NSUB[arm] // m
    t = np.concatenate([[0.0], np.cumsum(dts)])
    w_ = np.array([1.0 + 0.05 * r_ for r_ in range(NR)])
    Jr = J0 * w_ / w_.sum()
    Xr = np.full(NR, arr_extra / NR)
    W = np.zeros((n + 1, NR)); P = np.zeros((n + 1, NR)); V = np.zeros((n + 1, NR))
    seg_wet = np.zeros((n + 1, NR)); link = np.zeros((n + 1, NR - 1)); outl = np.zeros(n + 1); inflow = np.zeros(n + 1)
    frac = np.zeros((n + 1, NR))
    mt, mv, off, recs, books, ch = [], [], [], [], [], []
    delta = [0.0]
    por = _por()
    T_vol = float(THICK.sum()) * NY * NX * AREA
    for k_ in range(n):                                                  # the network, the capture and the delivery
        dt = dts[k_]
        on = t[k_] < T_OFF - 1e-12
        arr = (Jr + Xr) * dt if on else np.zeros(NR)
        cap = cap_frac * W[k_]
        W[k_ + 1] = arr + (W[k_] - cap)
        P[k_ + 1] = cap
        I = P[k_] / dt
        Ep = E0 * max(0.0, 1.0 - t[k_] / TW) * (1.0 + 0.02 * np.arange(NR)) + kappa * V[k_]
        off.append(len(mt))
        Vn, ex, lk, ot = V[k_].copy(), np.zeros(NR), np.zeros(NR - 1), 0.0
        mt.append(t[k_]); mv.append(Vn.copy())
        tt = t[k_]
        for s_ in range(N):
            sd = dt / N if s_ < N - 1 else t[k_ + 1] - tt
            e_ = np.minimum(Ep, np.maximum(Vn / sd + I, 0.0))
            Vn = _backward_euler(Vn, I, e_, sd, lam, lam_out)
            ex += e_ * sd
            lk += lam * Vn[:-1] * sd
            ot += lam_out * Vn[-1] * sd
            tt = tt + sd
            mt.append(tt); mv.append(Vn.copy())
        V[k_ + 1] = Vn
        acc = ex / dt
        seg_wet[k_ + 1] = acc; link[k_ + 1] = lk; outl[k_ + 1] = ot; inflow[k_ + 1] = P[k_].sum()
        frac[k_ + 1] = np.minimum(1.0, frac_scale * V[k_ + 1] / 0.01)
        w_back = wet_out * ex
        books.append(dict(wet_in=list(ex + w_back), wet_out=list(w_back), G=[0.0] * NR, clip=[0.0] * NR))
        recs.append(dict(k=k_, t=float(t[k_]), dt=float(dt), attempt=0, retained=True, inflow=list(I), E_proposal=list(Ep),
                         E=list(np.where(Ep > acc + 1e-15, acc, Ep)), accepted=list(acc), gap_m3=float(np.abs(Ep - acc).sum() * dt),
                         wl=dict(books=books[-1]),
                         host=dict(scale_index=(1 if scale_at == k_ else 0), cap_bound=[bool(cap_at == k_)] + [False] * (NR - 1))))
        rain = R0 * dt if on else 0.0
        run = 0.01 * rain
        X = float(ex.sum())
        delta.append(delta[-1] + (rain - float(arr.sum()) - run + X) / (por * T_vol))
        ch.append(dict(dt=dt, on=on, arr=arr, cap=cap, rain=rain, run=run, X=X, R0=R0))
    off.append(len(mt))
    states = [_state(W[j_], delta[j_]) for j_ in range(n + 1)]           # the real storage functions on these states
    rows, hosts, meter = [], [dict(X=0.0, B=0.0, R=0.0)], {}
    for k_, c_ in enumerate(ch):
        dt = c_["dt"]
        dS, dS_ss = _stor(*states[k_], *states[k_ + 1])
        dev = -float(c_["cap"].sum())
        dPond = float((W[k_ + 1] - W[k_]).sum())
        row = dict(chunk=k_, t0=float(t[k_]), dt=float(dt), attempt=0, name=f"c{k_:04d}", net_top_in=c_["rain"] + dev, deviation_in=dev,
                   source_in=c_["X"], source_booked=c_["X"] + dev, dS=dS, dS_ss=dS_ss, dPond=dPond, overland_out=c_["run"],
                   base_rain=(0.5 if c_["on"] else 0.0), over_total=0.0, dS_sump_soil=0.0, sump_soil=0.0)
        row["resid"] = row["net_top_in"] + row["source_in"] - row["dS"] - row["dPond"] - row["overland_out"]
        row["resid_ss"] = row["resid"] - row["dS_ss"]
        rows.append(row)
        h_ = hosts[-1]
        hosts.append(dict(X=h_["X"] + c_["X"], B=h_["B"] + c_["X"] + dev, R=h_["R"] + c_["run"]))
        rc = (c_["R0"] / (NY * NX)) if c_["on"] else 0.0
        cls = {q: np.zeros((len(STEP_FR), NR)) for q in CLASS_TERMS}
        for s_, fr in enumerate(STEP_FR):                                # the sump pond gains the rain and the run-on, loses the infiltration;
            sd = fr * dt                                                 # the drain is a sink in the sump cell's soil
            cls["rain"][s_] = rc * sd
            cls["sx_in"][s_] = c_["arr"] / dt * sd - rc * sd
            cls["infil"][s_] = c_["cap"] / dt * sd
            cls["dPond_R"][s_] = cls["rain"][s_] + cls["sx_in"][s_] - cls["infil"][s_]
            cls["src_R"][s_] = -c_["cap"] / dt * sd
            cls["iii_in"][s_] = liner_in * sd
            cls["ii_out"][s_] = 2e-6 * sd
            cls["iv_out"][s_, NR - 1] = 3e-6 * sd
        meter[k_] = dict(cls=cls, t=np.cumsum([fr * dt for fr in STEP_FR]), dt=np.array([fr * dt for fr in STEP_FR]),
                         dom={q: np.array([v_ * fr for fr in STEP_FR]) for q, v_ in
                              dict(dS=dS, dSs=dS_ss, dPond=dPond, osum=c_["run"], rain=c_["rain"], src=c_["X"] + dev).items()})
    d = os.path.join(root, arm)
    os.makedirs(os.path.join(d, "checkpoints"), exist_ok=True)
    for j_ in range(n + 1):
        pond = np.zeros((NY, NX))
        pond[:NR, SC] = W[j_] / AREA
        press, satur = states[j_]
        ck = dict(t=float(t[j_]), V=V[j_].copy(), removed_prev={r_: float(P[j_, r_]) for r_ in range(NR)},
                  q_hat={(r_, SC): 0.0 for r_ in range(NR)},
                  host=dict(t=float(t[j_]), k=j_, pond=pond, press=press, satur=(None if j_ == 0 else satur), source_total=hosts[j_]["X"],
                            source_booked=hosts[j_]["B"], runoff_out=hosts[j_]["R"]))
        np.savez(os.path.join(d, "checkpoints", f"c{j_ + 1:04d}.npz"), ck=np.array(ck, dtype=object))
    arrays = dict(times=t, V_seg=V, network_inflow=inflow, seg_wet=seg_wet, seg_dry=np.zeros((n + 1, NR)), exchange_rate=seg_wet.sum(axis=1),
                  link_vol=link, outlet_vol=outl, spill=np.zeros(n + 1), return_seg=np.zeros((n + 1, NR)), network_full=np.zeros(n + 1, bool),
                  pond_sump=W.sum(axis=1), m43_t=np.array(mt), m43_V=np.array(mv), m43_off=np.array(off, np.int64), seg_wet_frac=frac)
    pm = {}
    if pieces:
        prs = []
        add = ("net_top_in", "deviation_in", "source_in", "source_booked", "dPond", "overland_out", "over_total", "dS_sump_soil")
        for k_, row in enumerate(rows):
            units = int(round(row["dt"] / 1e-6))
            d0 = units // 2
            a_ = d0 / units
            Wh = W[k_] + a_ * (W[k_ + 1] - W[k_])
            ph_, sh_ = _state(Wh, delta[k_] + a_ * (delta[k_ + 1] - delta[k_]))
            dS0, dSs0 = _stor(*states[k_], ph_, sh_)
            p0 = {kk: row[kk] for kk in row}
            p0.update({kk: row[kk] * a_ for kk in add}, dS=dS0, dS_ss=dSs0, sump_soil=row["sump_soil"])
            p0["resid"] = p0["net_top_in"] + p0["source_in"] - p0["dS"] - p0["dPond"] - p0["overland_out"]
            p0["resid_ss"] = p0["resid"] - p0["dS_ss"]
            p1 = {kk: (row[kk] - p0[kk] if kk in add + ("dS", "dS_ss", "resid", "resid_ss") else row[kk]) for kk in row}
            for pc, pr, f_ in ((0, p0, a_), (1, p1, 1.0 - a_)):
                pr.update(chunk=k_, piece=pc, name=f"c{k_:04d}r2p{pc}a0d1", dt=(d0 if pc == 0 else units - d0) * 1e-6,
                          t0=row["t0"] + (0.0 if pc == 0 else d0 * 1e-6))
                prs.append(pr)
                pcls = {q: np.concatenate([meter[k_]["cls"][q].sum(axis=0, keepdims=True) * f_ / 2.0] * 2) for q in CLASS_TERMS}
                pm[2 * k_ + pc] = dict(cls=pcls, t=np.array([0.5, 1.0]) * f_ * row["dt"], dt=np.array([0.5, 0.5]) * f_ * row["dt"],
                                       dom={q: np.array([0.5, 0.5]) * f_ * meter[k_]["dom"][q].sum() for q in meter[k_]["dom"]})
            _write_pfb(os.path.join(d, f"c{k_:04d}r2p0a0d1.out.press.00001.pfb"), ph_)
            _write_pfb(os.path.join(d, f"c{k_:04d}r2p0a0d1.out.satur.00001.pfb"), sh_)
        arrays["piece_rows"] = np.array(json.dumps(prs))
    np.savez(os.path.join(d, "coupled.npz"), rows=np.array(json.dumps(rows)), **arrays)
    with open(os.path.join(d, "iterates.json"), "w") as f_:
        json.dump(dict(schema=2, feedback=dict(max_iter=8, on_limit="flag", max_halvings=2, host=True), records=recs), f_)

    def _save_meter(path, mm):
        keep = {}
        for k_, x in mm.items():
            for q, v_ in x["cls"].items():
                keep[f"c{k_:04d}_cls_{q}"] = v_
            keep[f"c{k_:04d}_t"] = x["t"]
            keep[f"c{k_:04d}_dt"] = x["dt"]
            for q, v_ in x["dom"].items():
                keep[f"c{k_:04d}_dom_{q}"] = v_
            keep[f"c{k_:04d}_vface"] = np.zeros((len(x["t"]), NR - 1))
        np.savez(path, **keep)
    _save_meter(os.path.join(root, METERS[arm]), meter)
    if pieces:
        _save_meter(os.path.join(root, "M2_Rh_pieces_meter.npz"), pm)
    return dict(V=V, P=P, W=W, t=t, rows=rows, books=books, meter=meter, delta=delta, frac=frac, outl=outl, states=states)


# ==== the toy E record: each arm's class values, rebuilt here by direct arithmetic (independent of the driver) ==========================
def _tau_direct(states, j_):
    """R's soil storage per row from t = 0, by direct arithmetic: (por S + Ss S p) vol over the sump cell and the sealed cell."""
    por, ss = _por(), _ss()
    out = np.zeros(NR)
    for jj, sgn in ((j_, 1.0), (0, -1.0)):
        pr, sa = states[jj]
        for r_ in range(NR):
            for kz, vol in ((TOP, THICK[TOP] * AREA), (0, THICK[0] * AREA)):
                s_ = float(sa[kz, r_, SC])
                out[r_] += sgn * (s_ * por + ss * s_ * float(pr[kz, r_, SC])) * vol
    return out


def toy_E(root, arms_built):
    u = _u()
    runs = {}
    for a_, T in arms_built.items():
        m = M_ARM[a_]
        items = []
        for e_, p_ in zip(u.ENDPOINTS, ENDP):
            j_ = p_ * m
            sh = np.array([toy_share(T["frac"][k_ + 1]) for k_ in range(j_)])
            wi = np.array([T["books"][k_]["wet_in"] for k_ in range(j_)])
            wo = np.array([np.asarray(T["books"][k_]["wet_out"]) + np.asarray(T["books"][k_]["G"]) for k_ in range(j_)])
            ms = lambda q: np.sum([T["meter"][k_]["cls"][q].sum(axis=0) for k_ in range(j_)], axis=0)    # noqa: E731
            iii_out = ((1 - sh) * wi).sum(axis=0) + ms("iii_out")
            iii_in = ((1 - sh) * wo).sum(axis=0) + ms("iii_in")
            ii_out = (sh * wi).sum(axis=0) + ms("ii_out")
            ii_in = (sh * wo).sum(axis=0) + ms("ii_in")
            Out = float(T["outl"][1:j_ + 1].sum())
            iv_out = float(ms("iv_out").sum()) + Out
            iv_in = float(ms("iv_in").sum())
            Pr = T["V"][j_] + T["P"][j_] + T["W"][j_] + _tau_direct(T["states"], j_)
            Vr = T["V"][j_]
            dep = Vr / (N_F * SEG_W * SEG_L) * 1000.0
            vals = dict(P=Pr, ii_in=ii_in, ii_out=ii_out, ii_net=ii_in - ii_out, iii_in=iii_in, iii_out=iii_out, iii_net=iii_in - iii_out)
            for q, v_ in vals.items():
                items.append(dict(id=q, level="total", row=None, e=e_, values={a_: float(np.sum(v_))}, b=1e-5, comparable=True))
                for r_ in range(NR):
                    items.append(dict(id=q, level="row", row=r_, e=e_, values={a_: float(v_[r_])}, b=1e-6, comparable=True))
            i_net = ms("rain") + ms("sx_in") - ms("sx_out") + ms("sy_in") - ms("sy_out") - ms("sbnd_out")
            T_c = float((i_net + ii_in + iii_in).sum()) + iv_in
            for q, v_ in dict(iv_in=iv_in, iv_out=iv_out, iv_net=iv_in - iv_out,
                              X_c=float((ii_out + iii_out).sum()) + iv_out, T_c=T_c).items():
                items.append(dict(id=q, level="total", row=None, e=e_, values={a_: float(v_)}, b=1e-5, comparable=True))
            items.append(dict(id="V_F", level="total", row=None, e=e_, values={a_: float(Vr.sum())}, b=1e-5, comparable=True))
            items.append(dict(id="depth_mm", level="mean", row=None, e=e_, values={a_: float(dep.mean())}, b=1e-3, comparable=True))
            for r_ in range(NR):
                items.append(dict(id="V_F", level="row", row=r_, e=e_, values={a_: float(Vr[r_])}, b=1e-6, comparable=True))
                items.append(dict(id="depth_mm", level="row", row=r_, e=e_, values={a_: float(dep[r_])}, b=1e-3, comparable=True))
        runs[a_] = dict(items=items)
    with open(os.path.join(root, "W4b2u_E.json"), "w") as f_:
        json.dump(dict(runs=runs, decision=dict(row="incomplete (I)")), f_)


# ==== the comparison reader's output, in its schema (W4b-2u `_compare`): the OBS and dense exceedance lists =============================
FIX_B = dict(P=1e-5, V_F=1e-5, depth_mm=1e-3, ii_in=1e-6, ii_out=1e-6, ii_net=1e-6, iii_in=1e-6, iii_out=1e-6, iii_net=1e-6, iv_in=1e-6,
             iv_out=1e-6, iv_net=1e-6, X_c=1e-6, T_c=1e-6)


def obs_fixture(src):
    u = _u()
    E = json.load(open(os.path.join(src, "W4b2u_E.json")))
    vals = {a_: {(it["id"], it["level"], it["row"], it["e"]): it["values"][a_] for it in r_["items"]} for a_, r_ in E["runs"].items()}
    C = {}
    for nm, (x, y_) in (("S_HC", ("H", "Cid")), ("S_QH", ("Q", "H"))):
        ex = []
        if x in vals and y_ in vals:
            for kk in sorted(vals[x], key=str):
                if kk not in vals[y_]:
                    continue
                d = vals[x][kk] - vals[y_][kk]
                b_ = FIX_B[kk[0]] * (0.1 if kk[1] == "row" else 1.0)
                if abs(d) > b_:
                    ex.append(dict(obs=kk[0], row=(kk[2] if kk[2] is not None else kk[1]), t=kk[3], over_b=float(abs(d) / b_), part="obs", key=list(kk),
                                   d=float(d), b=float(b_)))
            sx, sy = (_dense(src, a_) for a_ in (x, y_))
            for key in sorted(sy["ids"]):
                if key == (0, 0) or key not in sx["ids"]:
                    continue
                Vx, Vy = sx["ids"][key][1], sy["ids"][key][1]
                tc = u.canonical_time(DURS, key[0], key[1], 40)
                for obs, rk, dd, b_ in [("V_F", r_, Vx[r_] - Vy[r_], 1e-6) for r_ in range(NR)] + [("V_F", "total", Vx[:NR].sum() - Vy[:NR].sum(), 1e-5)] + \
                        [("depth_mm", r_, (Vx[r_] - Vy[r_]) / (N_F * SEG_W * SEG_L) * 1e3, 1e-3) for r_ in range(NR)] + \
                        [("depth_mm", "mean", float(np.mean(Vx[:NR] / (N_F * SEG_W * SEG_L) * 1e3) - np.mean(Vy[:NR] / (N_F * SEG_W * SEG_L) * 1e3)), 1e-3)]:
                    if abs(dd) > b_:
                        ex.append(dict(obs=obs, row=rk, id=list(key), t=float(tc), d=float(dd), b=float(b_), over_b=float(abs(dd) / b_), part="dense"))
        C[nm] = dict(exceed=ex)
    return dict(C=C, values=vals, depth=dict(n_f=N_F, seg_w=SEG_W, seg_l=SEG_L))


def _dense(src, a_):
    u = _u()
    z = np.load(os.path.join(src, a_, "coupled.npz"), allow_pickle=True)
    fine = u.fine_schedule(DURS, M_ARM[a_])
    return u.dense_samples(z["m43_t"], z["m43_V"], z["m43_off"], fine, [NSUB[a_] // M_ARM[a_]] * len(fine), NSUB[a_])


def _supplement(src, events=None):
    u = _u()
    ob = obs_fixture(src)
    arms = [a_ for a_ in M_ARM if os.path.isdir(os.path.join(src, a_))]
    for nm, rec in (("W4b2u_B5", dict(all_pass=True, manifest=dict(comparators={}))), ("W4b2u_A", dict(pass_=True))):
        with open(os.path.join(src, f"{nm}.json"), "w") as f_:
            json.dump(rec, f_)
    files = [os.path.join(src, f_) for f_ in ("W4b2u_B5.json", "W4b2u_E.json", "W4b2u_A.json") + tuple(METERS.values()) + ("M2_Rh_pieces_meter.npz",)
             if os.path.exists(os.path.join(src, f_))]
    rec = dict(decision=dict(row="too coarse, no trend", complete=True), eligibility=dict(B5=True, A=True, I2=True, N=True, E=True, binding=True),
               audits=[], binding=dict(inventory=dict(pass_=True), digests={a_: u.dir_digest(os.path.join(src, a_)) for a_ in arms},
                                       files=u.inventory(files)),
               exceed_summary={nm: u._exceed_summary(c_) for nm, c_ in ob["C"].items()},
               events_W3=(events if events is not None else
                          {a_: [dict(id="E1_onset", row=0, category="within budget", kind="both observed", state_differs=False, read=True,
                                     b=0.007, located="within the bracket-based budget", t_base=0.1212, t_arm=0.1211, diff=-8.68e-05,
                                     dt_arm=8.68e-05, dt_base=1.736e-04, lo=-1.736e-04, hi=8.68e-05, width=2.604e-04),
                                dict(id="E3_depletion", row=2, category="censoring changes", kind="arm censored", state_differs=True, read=True)]
                           for a_ in arms}))
    with open(os.path.join(src, "W4b2u_review.json"), "w") as f_:
        json.dump(rec, f_)


def toy_l2_records(root, src):
    """W4b-2l's landed records on the toy, written by W4b-2l's own readers (the predecessor's producer path)."""
    _ladder()
    import w4b2l as l2
    d = os.path.join(root, "w4b2l")
    os.makedirs(d, exist_ok=True)
    cfg = dict(toy_cfg())
    A = {a_: l2.load_arm(os.path.join(src, a_), a_, cfg) for a_ in M_ARM}
    Z = {a_: l2.z_arm(A[a_], cfg) for a_ in M_ARM}
    comps = {}
    for nm, (x, y_) in l2.COMPARISONS.items():
        comps[nm] = l2.read_comparison(nm, A[x], A[y_], Z[x], Z[y_], l2.pair_check(A[x], A[y_]), cfg)
    recs = dict(W4b2l_L=dict(comparisons=comps, units="L (litres)"), W4b2l_summary=dict(decision=dict(l_hc="mixed", complete=True)),
                W4b2l_Z2=dict(arms={a_: dict(pass_=Z[a_]["pass_"]) for a_ in M_ARM}), W4b2l_B2=dict(all_pass=True), W4b2l_G2=dict(pass_=True),
                W4b2l_B=dict(all_pass=True), W4b2l_G=dict(pass_=True), W4b2l_Z=dict(arms={}))
    for nm, rec in recs.items():
        with open(os.path.join(d, f"{nm}.json"), "w") as f_:
            json.dump(rec, f_, default=l2._jd)
    with open(os.path.join(d, "W4b2l_L_attempt1_refused.log"), "w") as f_:
        f_.write("L refuses: 1 not bound at G (/usr/share/zoneinfo/UTC)\n")


LANDED = "f194d5e"                                                       # W4b-2p's landed driver (W4b-2f prereg §8-2 item 7)
_LANDED_MOD = {}


def _landed():
    """W4b-2p's landed driver, from git, as the module `w4b2p_landed` (in a temporary directory; its file is exempt as a named file and its
    repository constant points at this repository)."""
    if "m" not in _LANDED_MOD:
        import importlib.util
        import tempfile
        repo = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
        src = subprocess.run(["git", "show", f"{LANDED}:technologies/infiltration-runoff-model/parflow/cases/w4b2p.py"], cwd=repo,
                             capture_output=True, text=True, check=True).stdout
        d = os.path.realpath(tempfile.mkdtemp(prefix="w4b2p_landed_"))
        path = os.path.join(d, "w4b2p_landed.py")
        with open(path, "w") as f_:
            f_.write(src)
        _p()                                                                 # the current driver first: the shared readers on the path
        spec = importlib.util.spec_from_file_location("w4b2p_landed", path)
        mod = importlib.util.module_from_spec(spec)
        sys.modules["w4b2p_landed"] = mod
        spec.loader.exec_module(mod)
        mod.REPO = repo
        mod.OS_EXEMPT = tuple(mod.OS_EXEMPT) + (d + os.sep,)
        _LANDED_MOD["m"] = mod
    return _LANDED_MOD["m"]


def make_baseline(root):
    """The toy R2 baseline (W4b-2f prereg §8-2 item 7): W4b-2p's landed driver (f194d5e) runs its own B record, G, Z, L and S on the toy
    archive outside the root, as its own tests did; the records are copied as `w4b2p/attempt3/W4b2p_*`."""
    p_ = _landed()
    mp = pytest.MonkeyPatch()
    try:
        mp.setattr(p_, "CONFIG", toy_cfg())
        mp.setattr(p_, "OBS_FN", obs_fixture)
        mp.setattr(p_, "ROOT", root)
        mp.setattr(p_, "FROZEN_ARCHIVE", _frozen(root))
        mp.setattr(p_, "FROZEN_REPO", {})
        mp.setattr(p_, "POWER_FN", lambda: dict(source="AC Power", asserted=True, why=[]))
        out = root.rstrip("/") + "_baseline_out"
        os.makedirs(out, exist_ok=True)
        clos = root.rstrip("/") + "_baseline_closure.py"
        open(clos, "w").write("# the toy source closure\n")
        p_.make_B_record(out, dict(all_pass=True, counts=dict(passed=1, failed=0, skipped=0)), [clos], p_.discover(os.path.join(root, "w4b2u")),
                         log=quiet)
        for st in ("G", "Z", "L", "S"):
            p_.run_stage(st, out, os.path.join(root, "w4b2u"), log=quiet)
        dst = os.path.join(root, "w4b2p", "attempt3")
        os.makedirs(dst, exist_ok=True)
        for st in ("B", "G", "Z", "L", "S"):
            shutil.copy(os.path.join(out, f"{p_.STAGE_JSON[st]}.json"), os.path.join(dst, f"{p_.STAGE_JSON[st]}.json"))
        shutil.copy(os.path.join(out, p_.ARRAYS), os.path.join(dst, "W4b2p_L_arrays.npz"))
    finally:
        mp.undo()


def make_src(root, variant=None, drop=()):
    """The toy archive root: `w4b2u` (six arms, E, the meters, the supplement) and `w4b2l` (W4b-2l's records). variant: None (the arms
    differ only in their cadence) or a dict of per-arm keyword arguments."""
    kw = {a_: {} for a_ in M_ARM}
    kw["Rh"]["pieces"] = True
    if isinstance(variant, dict):
        for a_, v_ in variant.items():
            kw[a_].update(v_)
    src = os.path.join(root, "w4b2u")
    os.makedirs(src, exist_ok=True)
    built = {a_: toy_arm(src, a_, **kw[a_]) for a_ in M_ARM if a_ not in drop}
    toy_E(src, built)
    _supplement(src)
    toy_l2_records(root, src)
    make_baseline(root)
    return src


@pytest.fixture(scope="module")
def base_root(tmp_path_factory):
    root = str(tmp_path_factory.mktemp("w4b2p_base"))
    make_src(root)
    return root


def _sha(p_):
    return hashlib.sha256(open(p_, "rb").read()).hexdigest()


def _frozen(root):
    rel = ["w4b2u/W4b2u_review.json", "w4b2u/W4b2u_E.json", "w4b2u/W4b2u_B5.json", "w4b2l/W4b2l_L.json", "w4b2l/W4b2l_summary.json",
           "w4b2l/W4b2l_Z2.json", "w4b2l/W4b2l_B2.json", "w4b2l/W4b2l_G2.json", "w4b2l/W4b2l_B.json", "w4b2l/W4b2l_G.json", "w4b2l/W4b2l_Z.json",
           "w4b2l/W4b2l_L_attempt1_refused.log"]
    rel += [f"w4b2p/attempt3/{f_}" for f_ in ("W4b2p_B.json", "W4b2p_G.json", "W4b2p_Z.json", "W4b2p_L.json", "W4b2p_L_arrays.npz",
                                              "W4b2p_summary.json") if os.path.exists(os.path.join(root, "w4b2p", "attempt3", f_))]
    return {r_: _sha(os.path.join(root, r_)) for r_ in rel}


def _copy(base_root, tmp_path, name="root"):
    d = str(tmp_path / name)
    shutil.copytree(base_root, d)
    return d


def _setup(monkeypatch, tmp_path, root, p_=None, frozen=None, cfg=None):
    """The stage path on a toy archive: the toy configuration and comparison reader, the toy root and its frozen hashes, AC power with an
    assertion, and stage B's record (written by `make_B_record`, the function stage B calls) with the discovery of the toy's inputs."""
    p_ = p_ or _p()
    monkeypatch.setattr(p_, "CONFIG", cfg or toy_cfg())
    monkeypatch.setattr(p_, "OBS_FN", obs_fixture)
    monkeypatch.setattr(p_, "ROOT", root)
    monkeypatch.setattr(p_, "FROZEN_ARCHIVE", frozen if frozen is not None else _frozen(root))
    docs = tmp_path / "frozen_docs"                                         # a frozen review document (W4b-2f §8-2 item 7)
    docs.mkdir(parents=True, exist_ok=True)
    (docs / "review.md").write_text("# a toy review\n")
    monkeypatch.setattr(p_, "FROZEN_REPO_ROOT", str(docs))
    monkeypatch.setattr(p_, "FROZEN_REPO", {"review.md": _sha(str(docs / "review.md"))})
    monkeypatch.setattr(p_, "POWER_FN", lambda: dict(source="AC Power", asserted=True, why=[]))
    out = str(tmp_path / "w4b2p")
    os.makedirs(out, exist_ok=True)
    clos = tmp_path / "closure.py"
    clos.write_text("# the toy source closure\n")
    disc = p_.discover(os.path.join(root, "w4b2u"))
    produced = {}                                                           # B's own generated records, bound by B (§9-5)
    for nm, body in ((f"{p_.STAGE_JSON['B']}_discovery.json", json.dumps(disc, default=str)), (f"{p_.STAGE_JSON['B']}_tests_junit.xml", "<testsuites/>")):
        with open(os.path.join(out, nm), "w") as f_:
            f_.write(body)
        produced[nm] = _sha(os.path.join(out, nm))
    p_.make_B_record(out, dict(all_pass=True, counts=dict(passed=1, failed=0, skipped=0)), [str(clos)], disc, log=quiet,
                     closure_check=dict(pass_=True, changed=[], dirty=[], note="toy"), produced=produced)
    return p_, out


def _run(p_, out, root, upto="S"):
    src = os.path.join(root, "w4b2u")
    for st in ("G", "Z", "L", "S"):
        p_.run_stage(st, out, src, log=quiet)
        if st == upto:
            break
    return _recs(p_, out)


def _recs(p_, out):
    return {st: json.load(open(os.path.join(out, f"{p_.STAGE_JSON[st]}.json"))) for st in ("B", "G", "Z", "L", "S")
            if os.path.exists(os.path.join(out, f"{p_.STAGE_JSON[st]}.json"))}


@pytest.fixture(scope="module")
def base_run(base_root, tmp_path_factory):
    """One complete stage path G, Z, L, S on the unchanged toy archive (read by several tests)."""
    mp = pytest.MonkeyPatch()
    tmp = tmp_path_factory.mktemp("w4b2p_run")
    p_, out = _setup(mp, tmp, base_root)
    R = _run(p_, out, base_root)
    R["_out"] = out
    mp.undo()
    return R


# ==== unit: the populations (prereg §5, §13-5) ===========================================================================================
def test_T13_the_populations_are_exact():
    p_ = _p()
    P = p_.populations()
    assert P["S"] == [b_ for b_ in range(1, 73) if b_ not in (32, 33, 62, 63, 64, 65, 68, 69, 70, 71)] and len(P["S"]) == 62
    assert P["CS"] == list(range(0, 31)) + list(range(34, 61)) + [66] and len(P["CS"]) == 59
    assert P["windows"] == dict(W_32=[32], W_A=[62, 63, 64], W_B=[68, 69, 70], W_C=[73, 74, 75])
    assert P["edges"] == [31, 33, 61, 65, 67, 71, 72] and P["dry"] == [76, 77, 78, 79]
    ph = P["phases"]
    assert ph["FW"]["boundaries"] == list(range(14, 32)) and ph["FW"]["chunks"] == list(range(13, 31)) and ph["FW"]["carriers"] == ["Ex"]
    assert ph["filling"]["boundaries"] == list(range(34, 50)) and ph["filling"]["chunks"] == list(range(34, 49))
    assert ph["filling"]["carriers"] == ["V", "Ex"]
    assert ph["outlet"]["boundaries"] == list(range(50, 62)) + [66, 67, 72] and ph["outlet"]["chunks"] == list(range(49, 61)) + [66]
    assert ph["outlet"]["carriers"] == ["Out"]
    assert sorted(set(ph["FW"]["chunks"]) | set(ph["filling"]["chunks"]) | set(ph["outlet"]["chunks"]) | set(range(13))) == P["CS"]
    assert P["interior"] == list(range(1, 40))
    assert P["odd_halves"] == [74, 75, 76, 77, 78, 79]


# ==== unit: the fate, the carry test and the chunk states (§4.2, §13-5, §13-9) ===========================================================
def test_T6_the_fate_and_the_carry_test():
    p_ = _p()
    f = 1.0
    assert p_.fate_state(0.5, 3.0, f) == "below the floor"
    assert p_.fate_state(1.0, 3.0, f) == "fed"                           # exactly at the floor is above it
    assert p_.fate_state(-2.0, 3.0, f) == "opposed"
    assert p_.fate_state(2.0, 0.5, f) == "fed"                          # W4b-2f §9-3 (b): undefined only where D = 0
    assert p_.fate_state(2.0, 0.0, f) == "undefined (no supply difference)"
    assert p_.carry_state(1.0, 3.0, f) == "carries"                      # share exactly 1/3
    assert p_.carry_state(0.9, 3.0, f) == "below the floor"
    assert p_.carry_state(1.2, 6.0, f) == "fed (share below 1/3)"
    assert p_.carry_state(-1.5, 3.0, f) == "opposed"
    assert p_.carry_state(5.0, 0.9, f) == "undefined (supply below the floor)"
    assert p_.carry_state(-1.0, -3.0, f) == "carries"                    # signs agree, share 1/3


def test_T14b_a_chunk_counts_all_39_samples_with_undefined_and_below_floor_against():
    p_ = _p()
    car = ["carries"] * 26 + ["below the floor"] * 13
    assert p_.chunk_state(car) == "carries"                             # 26 of 39 = 2/3
    car2 = ["carries"] * 25 + ["undefined (supply below the floor)"] * 14
    assert p_.chunk_state(car2) == "mixed"
    assert p_.chunk_state(["opposed"] * 30 + ["carries"] * 9) == "opposed"
    assert p_.chunk_state(["below the floor"] * 39) == "below the floor"
    assert p_.chunk_state(["undefined (supply below the floor)"] * 39) == "undefined"
    with pytest.raises(ValueError):
        p_.chunk_state(["carries"] * 38)                                 # the full denominator is 39


# ==== unit: the labels (§4.3, §4.4, §4.5, §13-4, §13-9) ===================================================================================
def test_T7_the_exchange_regime_label():
    p_ = _p()
    assert p_.regime_label(2.0, 0.2, 1.0) == "capped-carried"
    assert p_.regime_label(0.1, 3.0, 1.0) == "uncapped-carried"
    assert p_.regime_label(1.0, 1.0, 1.0) == "mixed"
    assert p_.regime_label(0.3, 0.3, 1.0) == "below the floor"
    assert p_.regime_label(3.0, -1.4, 1.0) == "capped-carried"          # 3 x 3 = 9 >= 2 x 4.4 = 8.8
    assert p_.regime_label(3.0, -1.6, 1.0) == "mixed"                   # 9 < 2 x 4.6 = 9.2: no dominance


def test_T8_the_fill_water_label_has_no_timing_term():
    p_ = _p()
    assert p_.fill_label(dict(arrival=0.1, routing=0.0, exchange=-3.0, outlet=-0.2, cell=0.01), -3.09, 1.0) == "exchange-carried"
    assert p_.fill_label(dict(arrival=2.0, routing=0.1, exchange=-0.1, outlet=0.0, cell=0.0), 2.0, 1.0) == "arrival-carried"
    assert p_.fill_label(dict(arrival=0.0, routing=0.0, exchange=-1.5, outlet=-1.5, cell=0.0), -3.0, 1.0) == "mixed"
    assert p_.fill_label(dict(arrival=0.1, routing=0.0, exchange=-0.2, outlet=0.0, cell=0.0), -0.1, 1.0) == "below the floor"
    with pytest.raises(KeyError):
        p_.fill_label(dict(timing=1.0, arrival=0.0, routing=0.0, exchange=0.0, outlet=0.0, cell=0.0), 1.0, 1.0)


def test_T9_the_in_chunk_storage_label_keeps_delivery_and_routing_apart():
    p_ = _p()
    assert p_.inchunk_label(dict(supply=3.0, exchange=-0.5, outlet=0.0), 2.5, 1.0) == "supply-carried"
    assert p_.inchunk_label(dict(supply=0.0, exchange=-3.0, outlet=-0.1), -3.1, 1.0) == "exchange-carried"
    assert p_.inchunk_label(dict(delivery=0.1, routing=2.0, exchange=0.0), 2.1, 1.0, row=True) == "routing-carried"
    assert p_.inchunk_label(dict(supply=1.0, exchange=-0.2, outlet=0.0), 0.8, 1.0) == "below the floor"
    with pytest.raises(KeyError):
        p_.inchunk_label(dict(supply=1.0, routing=1.0, exchange=0.0), 2.0, 1.0)        # routing is a row term only


def test_T10b_a_directional_class_item_is_labelled_on_its_own_components():
    p_ = _p()
    lab = p_.item_label(dict(contact=-2.0, host=0.1), -1.9, 1.0)
    assert lab == "contact-carried"
    assert p_.item_label(dict(contact=0.05, host=0.04), 0.09, 1.0) == "below the floor"
    assert p_.item_label(dict(contact=1.0, host=-1.0, outlet=3.0), 3.0, 1.0) == "mixed"


# ==== unit: the decision table (§13-5) ====================================================================================================
def _clauses(**over):
    cl = dict(B=dict(state="pass"), G=dict(state="pass"), E1=dict(state="pass", missing=[]),
              **{f"E{i}": dict(state="pass", why=[]) for i in range(2, 9)})
    for kk, v_ in over.items():
        cl[kk] = dict(cl[kk], **v_)
    return cl


def test_T14_the_decision_rows_in_precedence_order():
    p_ = _p()
    assert p_.decide(_clauses())["row"] == "supported"
    assert p_.decide(_clauses(B=dict(state="fail")))["row"] == "not run"
    assert p_.decide(_clauses(G=dict(state="fail"), E3=dict(state="fail")))["row"] == "not current (binding)"
    d = p_.decide(_clauses(E1=dict(state="fail", missing=["the dense mapping"]), E5=dict(state="fail")))
    assert d["row"] == "incomplete" and d["missing"] == ["the dense mapping"]
    for i in range(2, 9):
        d = p_.decide(_clauses(**{f"E{i}": dict(state="fail", why=["x"])}))
        assert d["row"] == "not supported under this rule" and d["failing"] == [f"E{i}"]
    d = p_.decide(_clauses(E4=dict(state="unread", why=["no read half"]), E6=dict(state="fail", why=["y"])))
    assert d["row"] == "not supported under this rule" and d["failing"] == ["E6"] and d["unread"] == ["E4"]
    d = p_.decide(_clauses(E4=dict(state="unread", why=["no read half"])))
    assert d["row"] == "not read" and d["unread"] == ["E4"]


def test_T14c_a_phase_clause_uses_the_full_population():
    p_ = _p()
    units = ["carries"] * 12 + ["below the floor"] * 6                   # 12 of 18 = 2/3
    assert p_.share_clause(units)["pass_"] is True
    units = ["carries"] * 11 + ["below the floor"] * 7
    r_ = p_.share_clause(units)
    assert r_["pass_"] is False and r_["n"] == 18 and r_["k"] == 11
    assert p_.share_clause(["carries"] * 9)["state"] == "unread (too few)"


# ==== unit: the classifier of opened files (§13-7) =======================================================================================
def test_T17b_files_opened_outside_the_root_are_classified_and_others_fail(tmp_path):
    p_ = _p()
    root = str(tmp_path / "root")
    os.makedirs(root)
    clos = [os.path.join(p_.REPO, "parflow", "cases", "w4b2p.py")]
    seen = [os.path.join(root, "w4b2u", "x.json"), "/usr/share/zoneinfo/UTC", os.path.join(sys.prefix, "lib", "x.py"), clos[0],
            os.path.join(p_.REPO, "parflow", "cases", "__pycache__", "w4b2p.cpython-312.pyc")]
    c_ = p_.classify_opened(seen, root, clos)
    assert c_["archive"] == [os.path.join(root, "w4b2u", "x.json")]
    assert c_["os"] == ["/usr/share/zoneinfo/UTC"] and c_["pass_"] is True
    c2 = p_.classify_opened(seen + ["/tmp/elsewhere.dat"], root, clos)
    assert c2["pass_"] is False and c2["other"] == ["/tmp/elsewhere.dat"]
    c3 = p_.classify_opened(seen + [os.path.join(p_.REPO, "docs", "notes.md")], root, clos)
    assert c3["pass_"] is False and c3["repo_not_in_closure"] == [os.path.join(p_.REPO, "docs", "notes.md")]


# ==== stage paths on the toy archive ======================================================================================================
def _perturb_npz(path, fn):
    z = dict(np.load(path, allow_pickle=True))
    fn(z)
    np.savez(path, **z)


def _perturb_json(path, fn):
    x = json.load(open(path))
    fn(x)
    json.dump(x, open(path, "w"))


def _rerun_Z(monkeypatch, tmp_path, root, frozen=None):
    _supplement(os.path.join(root, "w4b2u"))                             # a perturbed toy archive gets its own binding (G binds it)
    p_, out = _setup(monkeypatch, tmp_path, root, frozen=frozen)
    _run(p_, out, root, upto="Z")
    return p_, out, _recs(p_, out)


def test_T1_M46_rebuilds_the_network_inside_each_chunk_and_Z7_passes_on_every_arm(base_run):
    Z = base_run["Z"]
    for a_ in M_ARM:
        z7 = Z["arms"][a_]["z7"]
        assert z7["pass_"] is True, (a_, z7["why"])
        assert z7["exchange_m3"] <= 1e-12 and z7["links_m3"] <= 1e-12 and z7["outlet_m3"] <= 1e-12 and z7["times_d"] <= 1e-12
        assert z7["flowlaw_m3"] <= 1e-12 and z7["eps_prefix_m3"] <= 1e-12
        assert z7["n_capped_rowchunks"] > 0                              # the toy's early wall takes all that arrives
        assert Z["arms"][a_]["z11"]["pass_"] is True


@pytest.mark.parametrize("how,why", [("time", "schedule"), ("nan", "finite"), ("drop", "samples"), ("lower", "exchange")])
def test_T1b_Z7_fails_on_a_moved_interior_time_a_NaN_a_missing_sample_and_a_lowered_proposal(monkeypatch, tmp_path, base_root, how, why):
    root = _copy(base_root, tmp_path)
    zp = os.path.join(root, "w4b2u", "Cid", "coupled.npz")
    ip = os.path.join(root, "w4b2u", "Cid", "iterates.json")
    k_ = 40
    if how == "time":
        _perturb_npz(zp, lambda z: z["m43_t"].__setitem__(int(z["m43_off"][k_]) + 10, z["m43_t"][int(z["m43_off"][k_]) + 10] + 8.68e-6))
    elif how == "nan":
        _perturb_npz(zp, lambda z: z["m43_V"].__setitem__((int(z["m43_off"][k_]) + 5, 3), np.nan))
    elif how == "drop":
        def f(z):
            i_ = int(z["m43_off"][k_]) + 7
            z["m43_t"] = np.delete(z["m43_t"], i_)
            z["m43_V"] = np.delete(z["m43_V"], i_, axis=0)
            z["m43_off"] = np.concatenate([z["m43_off"][:k_ + 1], z["m43_off"][k_ + 1:] - 1])
        _perturb_npz(zp, f)
    else:
        def g(x):
            r_ = [r for r in x["records"] if r["k"] == k_][0]
            r_["E_proposal"] = [0.5 * v_ for v_ in r_["E_proposal"]]
        _perturb_json(ip, g)
    p_, out, R = _rerun_Z(monkeypatch, tmp_path, root)
    z7 = R["Z"]["arms"]["Cid"]["z7"]
    assert z7["pass_"] is False and any(why in w_ for w_ in z7["why"]), z7["why"]
    assert R["Z"]["arms"]["H"]["z7"]["pass_"] is True


def test_T1c_a_raised_proposal_on_a_capped_chunk_changes_no_book_and_is_not_flagged(monkeypatch, tmp_path, base_root):
    root = _copy(base_root, tmp_path)
    ip = os.path.join(root, "w4b2u", "Cid", "iterates.json")
    k_ = 20
    z = np.load(os.path.join(root, "w4b2u", "Cid", "coupled.npz"), allow_pickle=True)
    o_ = z["m43_off"]
    mt, mV = z["m43_t"][o_[k_]:o_[k_ + 1]], z["m43_V"][o_[k_]:o_[k_ + 1]]
    r0 = [r for r in json.load(open(ip))["records"] if r["k"] == k_][0]
    I, Ep = np.array(r0["inflow"]), np.array(r0["E_proposal"])
    always = np.all([Ep > np.maximum(mV[s_] / (mt[s_ + 1] - mt[s_]) + I, 0.0) for s_ in range(len(mt) - 1)], axis=0)
    assert always.sum() >= 10                                            # the toy's first wetting: most rows capped on every substep

    def g(x):
        r_ = [r for r in x["records"] if r["k"] == k_][0]
        r_["E_proposal"] = [2.0 * v_ if always[i_] else v_ for i_, v_ in enumerate(r_["E_proposal"])]
    _perturb_json(ip, g)
    p_, out, R = _rerun_Z(monkeypatch, tmp_path, root)
    assert R["Z"]["arms"]["Cid"]["z7"]["pass_"] is True
    assert R["Z"]["arms"]["Cid"]["z7"]["exchange_m3"] <= 1e-12


def test_T2_the_supply_inside_a_chunk_is_the_uniform_delivery_and_drain(base_root):
    p_, l2 = _p(), __import__("w4b2l")
    cfg = toy_cfg()
    A = l2.load_arm(os.path.join(base_root, "w4b2u", "H"), "H", cfg)
    M = p_.m46_arm(A, p_.load_extras(A, cfg, os.path.join(base_root, "w4b2u")), cfg)
    k_, n_ = 41, 7                                                       # fine chunk 41 of H (parent 20, its second half), local sample 7
    f_ = n_ / 20.0
    b_ = M["chunks"][k_]
    assert abs(b_["Del"][n_].sum() - (A["Del"][k_].sum() + f_ * A["Pend"][k_].sum())) <= 1e-15
    assert abs(b_["Cap"][n_].sum() - (A["Cap"][k_].sum() + f_ * A["Pend"][k_ + 1].sum())) <= 1e-15
    assert abs(b_["Pend"][n_].sum() - ((1 - f_) * A["Pend"][k_].sum() + f_ * A["Pend"][k_ + 1].sum())) <= 1e-15
    assert np.allclose(b_["Del"][n_] - b_["Cap"][n_], -b_["Pend"][n_], atol=1e-15)       # the capture split: D = dCap + (-dPend)


def test_T3_the_meters_pass_Z8_and_a_moved_pond_step_fails_it(monkeypatch, tmp_path, base_root, base_run):
    for a_ in M_ARM:
        assert base_run["Z"]["arms"][a_]["z8"]["pass_"] is True, (a_, base_run["Z"]["arms"][a_]["z8"]["why"])
    root = _copy(base_root, tmp_path)
    _perturb_npz(os.path.join(root, "w4b2u", METERS["Cid"]), lambda z: z["c0030_cls_dPond_R"].__setitem__((1, 4), z["c0030_cls_dPond_R"][1, 4] + 1e-10))
    p_, out, R = _rerun_Z(monkeypatch, tmp_path, root)
    z8 = R["Z"]["arms"]["Cid"]["z8"]
    assert z8["pass_"] is False and any("pond" in w_ for w_ in z8["why"]), z8["why"]
    assert R["Z"]["arms"]["Q"]["z8"]["pass_"] is True


@pytest.mark.parametrize("how,why", [("src", "capture"), ("infil", "balance"), ("missing", "chunk"), ("piece", "pieces")])
def test_T3b_Z8_names_a_changed_drain_a_broken_pond_balance_a_missing_chunk_and_an_unsummed_piece(tmp_path, base_root, how, why):
    p_, l2 = _p(), __import__("w4b2l")
    root = _copy(base_root, tmp_path)
    src = os.path.join(root, "w4b2u")
    arm = "Rh"
    mp = os.path.join(src, METERS[arm]) if how != "piece" else os.path.join(src, "M2_Rh_pieces_meter.npz")
    if how == "src":
        _perturb_npz(mp, lambda z: z["c0030_cls_src_R"].__setitem__((0, 2), z["c0030_cls_src_R"][0, 2] - 1e-10))
    elif how == "infil":
        _perturb_npz(mp, lambda z: z["c0030_cls_infil"].__setitem__((0, 2), z["c0030_cls_infil"][0, 2] + 1e-10))
    elif how == "missing":
        _perturb_npz(mp, lambda z: [z.pop(kk) for kk in [kk for kk in list(z) if kk.startswith("c0031_")]])
    else:
        _perturb_npz(mp, lambda z: z["c0061_cls_dPond_R"].__setitem__((0, 2), z["c0061_cls_dPond_R"][0, 2] + 1e-10))
    cfg = toy_cfg()
    A = l2.load_arm(os.path.join(src, arm), arm, cfg)
    z8 = p_.z8_arm(A, p_.load_extras(A, cfg, src), cfg)
    assert z8["pass_"] is False and any(why in w_ for w_ in z8["why"]), z8["why"]


def test_T4_the_class_identities_reproduce_E_and_a_changed_value_makes_its_family_unread_on_that_arm(monkeypatch, tmp_path, base_root, base_run):
    for a_ in M_ARM:
        z9 = base_run["Z"]["arms"][a_]["z9"]
        assert all(f_["pass_"] for f_ in z9["families"].values()), (a_, z9)
        assert set(z9["families"]) == {"P", "ii", "iii", "iv", "X_c", "T_c"}
    root = _copy(base_root, tmp_path)
    ep = os.path.join(root, "w4b2u", "W4b2u_E.json")

    def g(x):
        it = [i for i in x["runs"]["H"]["items"] if i["id"] == "iii_out" and i["level"] == "row" and i["row"] == 5][2]
        it["values"]["H"] += 1e-9
    _perturb_json(ep, g)
    _supplement(os.path.join(root, "w4b2u"))
    p_, out, R = _rerun_Z(monkeypatch, tmp_path, root)
    assert R["Z"]["arms"]["H"]["z9"]["families"]["iii"]["pass_"] is False
    assert R["Z"]["arms"]["H"]["z9"]["families"]["P"]["pass_"] is True
    assert R["Z"]["arms"]["Cid"]["z9"]["families"]["iii"]["pass_"] is True


def test_T4b_varying_shares_an_inward_contact_part_and_inward_liners_still_reproduce(monkeypatch, tmp_path):
    root = str(tmp_path / "root")
    make_src(root, variant={a_: dict(wet_out=0.2, frac_scale=40.0, liner_in=5e-5) for a_ in M_ARM})
    p_, out, R = _rerun_Z(monkeypatch, tmp_path, root)
    for a_ in M_ARM:
        assert all(f_["pass_"] for f_ in R["Z"]["arms"][a_]["z9"]["families"].values()), a_


def test_T5_the_halves_read_on_even_parents_with_the_full_split_and_the_odd_halves_are_unread(base_run):
    H = base_run["L"]["halves"]
    st = {r_["parent"]: r_ for r_ in H["rows"]}
    assert sorted(st) == list(range(80))
    assert [p for p, r_ in st.items() if r_["state"] == "unread (odd half: no common time)"] == [74, 75, 76, 77, 78, 79]
    assert all(st[p]["state"] == "read" for p in range(74)), [(p, st[p]["why"]) for p in range(74) if st[p]["state"] != "read"]
    for p in (14, 30, 44):
        T = st[p]["tot"]
        assert abs(T["dV"] - (T["u"] + T["c"] + T["e"] + T["o"])) <= 2e-7       # litres (2e-10 m³)
        assert abs(T["c"] - (T["aS"] + T["aO"] + T["aR"] + T["aRes"] + T["aSh"] + T["dRain"])) <= 2e-7
        assert "dX_L" in st[p]


@pytest.mark.parametrize("how,why", [("alloc", "allocation"), ("press", "two sources")])
def test_T5b_a_wrong_piece_allocation_or_disagreeing_pond_sources_make_that_half_unread(monkeypatch, tmp_path, base_root, how, why):
    root = _copy(base_root, tmp_path)
    src = os.path.join(root, "w4b2u")
    zp = os.path.join(src, "Rh", "coupled.npz")
    if how == "alloc":
        def f(z):
            pr = json.loads(str(z["piece_rows"]))
            x = [q for q in pr if q["chunk"] == 20 and q["piece"] == 0][0]
            x["deviation_in"] -= 1e-6
            x["source_booked"] -= 1e-6
            y = [q for q in pr if q["chunk"] == 20 and q["piece"] == 1][0]
            y["deviation_in"] += 1e-6
            y["source_booked"] += 1e-6
            z["piece_rows"] = np.array(json.dumps(pr))
        _perturb_npz(zp, f)
    else:
        from parflow.tools.io import read_pfb
        pf = os.path.join(src, "Rh", "c0020r2p0a0d1.out.press.00001.pfb")
        P = np.asarray(read_pfb(pf), float)
        P[-1, 3, SC] += 1e-6
        _write_pfb(pf, P)
    _supplement(src)
    p_, out = _setup(monkeypatch, tmp_path, root)
    R = _run(p_, out, root, upto="L")
    st = {r_["parent"]: r_ for r_ in R["L"]["halves"]["rows"]}
    assert st[20]["state"].startswith("unread (Z10") and any(why in w_ for w_ in st[20]["why"]), st[20]
    assert st[21]["state"] == "read"


def test_T7b_the_exchange_splits_exactly_into_capped_and_uncapped_substeps(base_run):
    L = base_run["L"]
    for a_ in M_ARM:
        rg = L["regime"][a_]
        assert rg["capped_rowchunks"] > 0
        assert abs(rg["Ex_m3"] - (rg["Ex_cap_m3"] + rg["Ex_unc_m3"])) <= 1e-12
    for nm in ("L_HC", "L_QH"):
        for b_ in L["comparisons"][nm]["boundaries"]:
            rgb = b_["regime"]
            assert abs(b_["tot"]["dEx"] - (rgb["dcap_L"] + rgb["dunc_L"])) <= 1e-9
        assert "mismatch_n" in L["comparisons"][nm]["regime_summary"]


def test_T10_the_OBS_mapping_maps_every_family_with_units_and_names_the_rest(base_run):
    O = base_run["L"]["obs"]
    assert O["lists_match"] == dict(S_HC=True, S_QH=True)
    for nm in ("S_HC", "S_QH"):
        o_ = O[nm]
        assert o_["state"] == "read" and o_["unique"] is True
        assert o_["n_mapped"] + len(o_["unmapped"]) == o_["n_items"]
        fams = {x["family"] for x in o_["items"]}
        assert {"V_F", "depth_mm", "P", "iii", "ii", "iv", "X_c"} >= fams and {"V_F", "P", "iii"} <= fams
        for x in o_["items"]:
            assert x["b_unit"] in ("m3", "mm") and x["floor_unit"] == "L"
            if x["family"] in ("iii", "ii", "iv", "X_c"):
                assert set(x["components"]) and x["label"] and x["fate"]
            if x["family"] == "P":
                assert "timing" not in x["parts"] and x["label"]
        for x in o_["unmapped"]:
            assert x["reason"]


def test_T10c_a_list_that_differs_from_the_supplement_is_unread(monkeypatch, tmp_path, base_root):
    root = _copy(base_root, tmp_path)
    p_, out = _setup(monkeypatch, tmp_path, root)

    def short(src):
        ob = obs_fixture(src)
        ob["C"]["S_HC"]["exceed"] = [x for x in ob["C"]["S_HC"]["exceed"] if x["part"] == "dense"] + \
                                    [x for x in ob["C"]["S_HC"]["exceed"] if x["part"] == "obs"][1:]
        return ob
    monkeypatch.setattr(p_, "OBS_FN", short)
    R = _run(p_, out, root, upto="L")
    assert R["L"]["obs"]["S_HC"]["state"] == "unread (lists)"
    assert R["L"]["obs"]["S_QH"]["state"] == "read"


def test_T11_the_dense_mapping_covers_rows_totals_means_and_endpoint_keys(base_run):
    D = base_run["L"]["dense_map"]
    for nm in ("S_HC", "S_QH"):
        d_ = D[nm]
        assert d_["state"] == "read" and d_["values_match"] is True and d_["max_diff_m3"] <= 1e-15
        assert d_["n_mapped"] + d_["n_unmapped"] == d_["n_items"]
        assert set(d_["by_kind"]) >= {"V_F row", "V_F total", "depth_mm row", "depth_mm mean"}
        assert d_["endpoint_items"] > 0


def test_T11b_a_dense_value_that_differs_from_M46_makes_the_list_unread(monkeypatch, tmp_path, base_root):
    root = _copy(base_root, tmp_path)
    p_, out = _setup(monkeypatch, tmp_path, root)

    def bent(src):
        ob = obs_fixture(src)
        x = [x for x in ob["C"]["S_QH"]["exceed"] if x["part"] == "dense" and x["obs"] == "V_F"][3]
        x["d"] += 1e-9                                                   # a volume (m³): far above its 1e-15 m³ tolerance
        return ob
    monkeypatch.setattr(p_, "OBS_FN", bent)
    R = _run(p_, out, root, upto="L")
    assert R["L"]["dense_map"]["S_QH"]["state"] == "unread (dense values)"


def test_T12_the_windows_hold_every_common_sample_with_increments_extrema_and_the_recomposition(base_run):
    L = base_run["L"]
    P = _p().populations()
    for nm in ("L_HC", "L_QH", "L_HR", "L_RC", "L_QC"):
        for wn, chunks in P["windows"].items():
            w_ = L["comparisons"][nm]["windows"][wn]
            assert len(w_["samples"]) == 40 * len(chunks) + 1
            assert w_["samples"][0] == [chunks[0], 0] and w_["samples"][-1] == [chunks[-1], 40]
            assert len(w_["trajectory"]["dV_L"]) == len(w_["samples"]) == len(w_["increments"]["dV_L"])
            assert w_["increments"]["dV_L"][0] == 0.0
            assert set(w_["extrema"]) >= {"dV_L", "D_L", "e_L", "o_L"}                  # W4b-2f §9-2: signed, cumulative and since the entry
            assert all("at" in w_["extrema"][q]["cumulative"] and "at" in w_["extrema"][q]["increment"] for q in ("dV_L", "D_L", "e_L", "o_L"))
            assert w_["recomposition_m3"] <= 2e-10 and len(w_["trajectory"]["rows_dV_L"][0]) == NR


def test_T15_the_predictions_are_scored_by_clause_and_a_capture_failure_misses_P1(monkeypatch, tmp_path, base_run):
    S = base_run["S"]
    assert set(S["predictions"]) == {f"Q{i}" for i in range(1, 7)}         # W4b-2f §9-8: Q1-Q6 (W4b-2p's P1-P13 are not rescored)
    for kk, pr in S["predictions"].items():
        assert pr["state"] in ("hit", "miss", "unscored") and pr["clauses"], kk
    root = str(tmp_path / "root")
    make_src(root, variant=dict(Cid=dict(cap_frac=0.9)))
    p_, out = _setup(monkeypatch, tmp_path, root)
    R = _run(p_, out, root)
    z4 = R["S"]["predictions"]["Q1"]["clauses"]
    assert z4["Z4 capture-against-W Cid"] == "miss" and R["S"]["predictions"]["Q1"]["state"] == "miss"


# ==== binding, conduct and the output contract ===========================================================================================
@pytest.mark.parametrize("how", ["missing", "digest", "leaf", "ancestor", "missing_hash"])
def test_T16_G_fails_on_a_missing_file_a_changed_digest_a_symbolic_link_and_a_missing_hash(monkeypatch, tmp_path, base_root, how):
    root = _copy(base_root, tmp_path)
    src = os.path.join(root, "w4b2u")
    p_, out = _setup(monkeypatch, tmp_path, root)
    if how == "missing":
        os.remove(os.path.join(src, "Q", "checkpoints", "c0100.npz"))
    elif how == "digest":
        with open(os.path.join(src, "H", "iterates.json"), "a") as f_:
            f_.write(" ")
    elif how == "leaf":
        q_ = os.path.join(src, "Cid", "iterates.json")
        shutil.move(q_, q_ + ".real")
        os.symlink(q_ + ".real", q_)
    elif how == "ancestor":
        shutil.move(os.path.join(src, "QT"), os.path.join(root, "QT_real"))
        os.symlink(os.path.join(root, "QT_real"), os.path.join(src, "QT"))
    else:
        B = json.load(open(os.path.join(out, "W4b2f_B.json")))
        os.remove(os.path.join(out, "W4b2f_B.json"))
        disc = B["discovery"]
        disc["archive"][os.path.join(src, "never_there.json")] = dict(sha256=None, size=None)
        p_.make_B_record(out, B["tests"], list(B["closure"]["files"]), disc, log=quiet, closure_check=B["closure"]["check"],
                         produced=B.get("produced"))                       # B's own records, still bound (W4b-2f §8-2 item 5)
    with pytest.raises(SystemExit):
        p_.run_stage("G", out, src, log=quiet)
    G = json.load(open(os.path.join(out, "W4b2f_G.json")))
    assert G["pass_"] is False
    if how in ("leaf", "ancestor"):
        assert any("symbolic link" in w_ for w_ in G["why"]), G["why"]
    if how == "missing_hash":
        assert any("missing hash" in w_ for w_ in G["why"]), G["why"]


def test_T16c_a_file_without_a_historical_hash_is_named_bound_at_G_only(monkeypatch, tmp_path, base_root):
    p_ = _p()
    root = _copy(base_root, tmp_path)
    src = os.path.join(root, "w4b2u")
    with open(os.path.join(src, "extra_input.json"), "w") as f_:
        json.dump(dict(x=1), f_)

    def reads_extra(s_):
        json.load(open(os.path.join(s_, "extra_input.json")))
        return obs_fixture(s_)
    p_, out = _setup(monkeypatch, tmp_path, root, p_=p_)
    monkeypatch.setattr(p_, "OBS_FN", reads_extra)
    produced = json.load(open(os.path.join(out, "W4b2f_B.json"))).get("produced")
    os.remove(os.path.join(out, "W4b2f_B.json"))
    B_disc = p_.discover(src)
    p_.make_B_record(out, dict(all_pass=True, counts=dict(passed=1, failed=0, skipped=0)), [str(tmp_path / "closure.py")], B_disc, log=quiet,
                     closure_check=dict(pass_=True, changed=[], dirty=[], note="toy"), produced=produced)
    p_.run_stage("G", out, src, log=quiet)
    G = json.load(open(os.path.join(out, "W4b2f_G.json")))
    assert G["pass_"] is True and os.path.join(src, "extra_input.json") in G["bound_at_G_only"]


@pytest.mark.parametrize("key", ["w4b2u/W4b2u_review.json", "w4b2u/W4b2u_E.json", "w4b2l/W4b2l_L.json", "w4b2l/W4b2l_G2.json"])
def test_T16b_each_frozen_hash_binds(monkeypatch, tmp_path, base_root, key):
    root = _copy(base_root, tmp_path)
    fz = _frozen(root)
    fz[key] = "0" * 64
    p_, out = _setup(monkeypatch, tmp_path, root, frozen=fz)
    with pytest.raises(SystemExit):
        p_.run_stage("G", out, os.path.join(root, "w4b2u"), log=quiet)
    G = json.load(open(os.path.join(out, "W4b2f_G.json")))
    assert G["pass_"] is False and any(key in w_ for w_ in G["why"])


def test_T17_the_cold_discovery_sees_an_archive_read_made_at_import_and_each_open_mechanism(tmp_path, base_root):
    p_ = _p()
    src = os.path.join(base_root, "w4b2u")
    mod = tmp_path / "toyreader.py"
    mod.write_text(f"import json\nX = json.load(open({os.path.join(src, 'W4b2u_A.json')!r}))\n")
    outj = str(tmp_path / "disc.json")
    env = dict(os.environ, PYTHONPATH=str(tmp_path) + os.pathsep + os.environ.get("PYTHONPATH", ""))
    r_ = subprocess.run([sys.executable, os.path.join(p_.REPO, "parflow", "cases", "w4b2p.py"), "--discover", outj, "--src", src,
                         "--probe-module", "toyreader", "--probe-only"], capture_output=True, text=True, env=env, cwd=p_.REPO)
    assert r_.returncode == 0, r_.stderr[-2000:]
    D = json.load(open(outj))
    assert os.path.join(src, "W4b2u_A.json") in D["archive"]
    import io
    from parflow.tools.io import read_pfb
    f1, f2, f3, f4 = (os.path.join(src, x) for x in ("W4b2u_B5.json", "W4b2u_E.json", "Cid/coupled.npz", "Rh/c0001r2p0a0d1.out.press.00001.pfb"))
    with p_.recording() as rec:
        open(f1).close()
        io.open(f2).close()
        os.close(os.open(f1, os.O_RDONLY))
        np.load(f3, allow_pickle=True).close()
        read_pfb(f4)
    assert {f1, f2, f3, f4} <= set(rec.seen)


def test_T17c_a_stage_refuses_an_archive_file_outside_B_s_inventory(monkeypatch, tmp_path, base_root):
    root = _copy(base_root, tmp_path)
    src = os.path.join(root, "w4b2u")
    p_, out = _setup(monkeypatch, tmp_path, root)
    _run(p_, out, root, upto="Z")
    with open(os.path.join(src, "late_input.json"), "w") as f_:
        json.dump(dict(x=1), f_)

    def reads_late(s_):
        json.load(open(os.path.join(s_, "late_input.json")))
        return obs_fixture(s_)
    monkeypatch.setattr(p_, "OBS_FN", reads_late)
    with pytest.raises(SystemExit):
        p_.run_stage("L", out, src, log=quiet)
    att = [f_ for f_ in os.listdir(out) if f_.startswith("W4b2f_L_attempt_")]
    assert att and json.load(open(os.path.join(out, att[0])))["outcome"] == "refusal"
    assert not os.path.exists(os.path.join(out, "W4b2f_L.json"))


def test_T18_a_changed_predecessor_record_is_refused_and_a_cross_record_digest_disagreement_is_found(monkeypatch, tmp_path, base_root):
    root = _copy(base_root, tmp_path)
    src = os.path.join(root, "w4b2u")
    p_, out = _setup(monkeypatch, tmp_path, root)
    _run(p_, out, root, upto="Z")
    with open(os.path.join(out, "W4b2f_G.json"), "a") as f_:
        f_.write("\n")
    with pytest.raises(SystemExit):
        p_.run_stage("L", out, src, log=quiet)
    root2 = _copy(base_root, tmp_path, name="root2")
    p_, out2 = _setup(monkeypatch, tmp_path / "b", root2)
    R = _run(p_, out2, root2, upto="L")
    assert set(R["L"]["consumed"]) >= {"W4b2f_B", "W4b2f_G", "W4b2f_Z"}
    with open(os.path.join(out2, "W4b2f_Z.json"), "a") as f_:
        f_.write("\n")
    p_.run_stage("S", out2, os.path.join(root2, "w4b2u"), log=quiet)
    S = json.load(open(os.path.join(out2, "W4b2f_summary.json")))
    assert S["binding"]["pass_"] is False and S["decision"]["row"] == "incomplete"
    assert any("W4b2f_Z" in w_ for w_ in S["binding"]["why"])


def test_T19_a_supplement_changed_between_Z_and_L_makes_L_refuse(monkeypatch, tmp_path, base_root):
    root = _copy(base_root, tmp_path)
    src = os.path.join(root, "w4b2u")
    p_, out = _setup(monkeypatch, tmp_path, root)
    _run(p_, out, root, upto="Z")
    _perturb_json(os.path.join(src, "W4b2u_review.json"), lambda x: x.update(note="changed"))
    with pytest.raises(SystemExit):
        p_.run_stage("L", out, src, log=quiet)


def test_T20_the_required_output_inventory_names_each_missing_output(base_run, base_root):
    """Updated for W4b-2f (§9-1, §9-3 (a)): E1's inventory is the fixed contract (`contract_check`, O1-O16), validated by content;
    W4b-2p's `inventory_check` is withdrawn (it read L's own flags and expected labelled dense readings on L_KQ and L_TQ)."""
    p_ = _p()
    import copy
    L, Z, car = base_run["L"], base_run["Z"], base_run["S"]["carried"]
    A = dict(np.load(os.path.join(base_run["_out"], p_.ARRAYS), allow_pickle=False))
    src = os.path.join(base_root, "w4b2u")
    lists, cfg = obs_fixture(src), toy_cfg()
    was, p_.CONFIG = p_.CONFIG, cfg
    was_root, was_obs = p_.ROOT, p_.OBS_FN
    p_.ROOT, p_.OBS_FN = base_root, obs_fixture                              # R's recount reads W4b-2l's records under the toy root
    try:
        arms = p_.load(src, cfg)
        Zr = p_.gates(arms, cfg, src)
        Lr, Ar = p_.compute_L(arms, Zr, cfg, src)                             # W4b-2f §8-3 item 1: S's recomputation
    finally:
        p_.CONFIG, p_.OBS_FN = was, was_obs
    kw = dict(arms=arms, E=json.load(open(os.path.join(src, "W4b2u_E.json"))), pathway=base_run["S"]["pathway"], R2=base_run["S"]["R2"], Zr=Zr,
              Lr=Lr, Ar=Ar)
    ok = p_.contract_check(L, Z, car, A, lists, cfg, **kw)
    assert ok["complete"] is True, ok["missing"][:5]
    assert not hasattr(p_, "inventory_check")
    for drop, name in ((("comparisons", "L_QC"), "comparison L_QC"), (("windows", "W_B"), "window W_B"), (("dense_map",), "dense mapping"),
                       (("events", "Q"), "events Q")):
        L2, C2 = copy.deepcopy(L), copy.deepcopy(car)
        if drop[0] == "comparisons":
            del L2["comparisons"][drop[1]]
        elif drop[0] == "windows":
            del L2["comparisons"]["L_HC"]["windows"][drop[1]]
        elif drop[0] == "dense_map":
            del L2["dense_map"]
        else:
            del C2["events"][drop[1]]
        r_ = p_.contract_check(L2, Z, C2, A, lists, cfg, **kw)
        assert r_["complete"] is False and any(name in m_ for m_ in r_["missing"]), (name, r_["missing"][:5])
    L3 = copy.deepcopy(L)                                                   # a duplicated OBS item, found by content
    L3["obs"]["S_HC"]["items"].append(copy.deepcopy(L3["obs"]["S_HC"]["items"][0]))
    assert p_.contract_check(L3, Z, car, A, lists, cfg, **kw)["complete"] is False
    A4 = dict(A)                                                            # a recomposition above its tolerance, recomputed from the arrays
    A4["L_RC_dV"] = A4["L_RC_dV"].copy()
    A4["L_RC_dV"][5] += 1e-6
    assert any("L_RC's recomposition" in m_ for m_ in p_.contract_check(L, Z, car, A4, lists, cfg, **kw)["missing"])
    p_.ROOT = was_root


def test_T20b_an_arm_without_carried_events_reaches_S_as_incomplete(monkeypatch, tmp_path, base_root):
    root = _copy(base_root, tmp_path)
    src = os.path.join(root, "w4b2u")
    _supplement(src, events={a_: [dict(id="E1_onset", row=0, category="within budget", kind="both observed", state_differs=False, read=True)]
                             for a_ in M_ARM if a_ != "QT"})
    p_, out = _setup(monkeypatch, tmp_path, root)
    R = _run(p_, out, root)
    assert R["S"]["decision"]["row"] == "incomplete" and any("events QT" in m_ for m_ in R["S"]["decision"]["missing"])


def test_T21_conduct_attempt_records_times_the_closure_guard_and_the_power_rule(monkeypatch, tmp_path, base_root):
    root = _copy(base_root, tmp_path)
    src = os.path.join(root, "w4b2u")
    p_, out = _setup(monkeypatch, tmp_path, root)
    with pytest.raises(SystemExit):
        p_.run_stage("Z", out, src, log=quiet)                           # before G: a refusal
    att = [json.load(open(os.path.join(out, f_))) for f_ in os.listdir(out) if f_.startswith("W4b2f_Z_attempt_")]
    assert att and att[0]["outcome"] == "refusal" and att[0]["start"] and att[0]["end"]
    monkeypatch.setattr(p_, "POWER_FN", lambda: dict(source="Battery Power", asserted=True, why=[]))
    with pytest.raises(SystemExit):
        p_.run_stage("G", out, src, log=quiet)
    att = [json.load(open(os.path.join(out, f_))) for f_ in os.listdir(out) if f_.startswith("W4b2f_G_attempt_")]
    assert att and att[0]["outcome"] == "refusal" and any("power" in w_ for w_ in att[0]["why"])
    for pw in (dict(source=None, asserted=True, why=["pmset unreadable"]), dict(source="AC Power", asserted=False, why=[])):
        monkeypatch.setattr(p_, "POWER_FN", lambda pw=pw: pw)
        with pytest.raises(SystemExit):
            p_.run_stage("G", out, src, log=quiet)
    assert not os.path.exists(os.path.join(out, "W4b2f_G.json"))
    monkeypatch.setattr(p_, "POWER_FN", lambda: dict(source="AC Power", asserted=True, why=[]))
    monkeypatch.setattr(p_, "stage_G", lambda *a, **k: (_ for _ in ()).throw(RuntimeError("boom")))
    with pytest.raises(RuntimeError):
        p_.run_stage("G", out, src, log=quiet)
    att = [json.load(open(os.path.join(out, f_))) for f_ in os.listdir(out) if f_.startswith("W4b2f_G_attempt_")]
    assert any(a_["outcome"] == "exception" for a_ in att)
    f_ = tmp_path / "closure_file.py"
    f_.write_text("x = 1\n")
    g = p_.closure_guard([str(f_)], lambda: f_.write_text("x = 2\n"))
    assert g["pass_"] is False and g["changed"] == [str(f_)]
    assert p_.closure_guard([str(f_)], lambda: None)["pass_"] is True


def _numeric(v_):
    if isinstance(v_, bool) or v_ is None:
        return False
    if isinstance(v_, (int, float)):
        return True
    return isinstance(v_, list) and bool(v_) and all(_numeric(e_) for e_ in v_)


def test_T22_every_numeric_field_of_L_and_S_carries_a_unit(base_run):
    def walk(x, units, path):
        if isinstance(x, dict):
            for kk, v_ in x.items():
                if isinstance(v_, bool) or v_ is None:
                    continue
                if _numeric(v_):
                    assert kk in units, f"{path}/{kk} has no unit"
                else:
                    walk(v_, units, f"{path}/{kk}")
        elif isinstance(x, list):
            for i_, v_ in enumerate(x):
                walk(v_, units, f"{path}[{i_}]")
    for st in ("L", "S"):
        rec = base_run[st]
        assert rec["units"]
        assert _p().units_check(rec) == [], (st, _p().units_check(rec)[:5])


def test_T23_R_reports_a_changed_W4b2l_term_and_the_readings_continue(monkeypatch, tmp_path, base_root):
    root = _copy(base_root, tmp_path)

    def g(x):
        x["comparisons"]["L_HC"]["boundaries"][44]["tot"]["u"] += 0.001
    _perturb_json(os.path.join(root, "w4b2l", "W4b2l_L.json"), g)
    p_, out = _setup(monkeypatch, tmp_path, root)
    R = _run(p_, out, root)
    assert R["L"]["R"]["state"] == "differs" and R["L"]["R"]["where"][0]["comparison"] == "L_HC" and R["L"]["R"]["where"][0]["p"] == 44
    assert "decision" in R["S"]


def test_T24_the_base_toy_reaches_a_decision_through_every_stage(base_run):
    S = base_run["S"]
    assert S["inventory"]["complete"] is True, S["inventory"]["missing"]
    assert S["binding"]["pass_"] is True
    d = S["decision"]
    assert d["row"] in ("supported", "not supported under this rule", "not read")
    assert set(d["clauses"]) == {f"E{i}" for i in range(1, 9)}
    assert base_run["L"]["R"]["state"] == "reproduces"


# ==== the real archive (read only; the real comparison reader; no stage, label or decision) ==========================================
def _real():
    p_ = _p()
    cfg = p_.real_config()
    arms = p_.load(SRC_U, cfg)
    return p_, cfg, arms


@pytest.mark.skipif(not ARCH, reason="the W4b-2u archive is not on this machine")
def test_TI_the_real_archive_passes_every_gate_on_all_six_arms_and_the_real_reader_reproduces_the_supplement():
    p_, cfg, arms = _real()
    Z = p_.gates(arms, cfg, SRC_U)
    for a_ in ("Cid", "H", "Rh", "Q", "QK", "QT"):
        za = Z["arms"][a_]
        assert za["pass_"] is True, (a_, za["why"][:5])
        assert za["z4"]["pass_"] is True and za["z5"]["pass_"] is True and za["z7"]["pass_"] is True and za["z8"]["pass_"] is True
        assert all(f_["pass_"] for f_ in za["z9"]["families"].values()), (a_, za["z9"])
        assert za["z11"]["pass_"] is True, za["z11"]["why"]
    st = {r_["parent"]: r_["state"] for r_ in Z["halves"]["rows"]}
    assert [p for p, s_ in st.items() if s_ != "read"] == [74, 75, 76, 77, 78, 79]
    ob = p_.obs_lists(SRC_U)
    sup = json.load(open(os.path.join(SRC_U, "W4b2u_review.json")))
    chk = p_.lists_check(ob, sup)
    assert chk == dict(S_HC=True, S_QH=True)
    dv = p_.dense_values_check(ob, arms, Z, cfg)
    assert dv["S_HC"]["match"] is True and dv["S_QH"]["match"] is True
    for nm in ("S_HC", "S_QH"):
        real = ob["C"][nm]["exceed"]
        kinds = {x["part"]: set(x) for x in real}
        assert kinds["obs"] == {"obs", "row", "t", "over_b", "part", "key", "d", "b"}
        assert kinds["dense"] == {"obs", "row", "id", "t", "d", "b", "over_b", "part"}


@pytest.mark.skipif(not ARCH, reason="the W4b-2u archive is not on this machine")
def test_TI_F_real_reader_failures_propagate():
    p_, cfg, arms = _real()
    Z = p_.gates(arms, cfg, SRC_U)
    ob = p_.obs_lists(SRC_U)
    sup = json.load(open(os.path.join(SRC_U, "W4b2u_review.json")))
    import copy
    ob1 = copy.deepcopy(ob)
    ob1["C"]["S_HC"]["exceed"] = [x for x in ob1["C"]["S_HC"]["exceed"] if x["part"] == "dense"] + \
                                 [x for x in ob1["C"]["S_HC"]["exceed"] if x["part"] == "obs"][1:]
    assert p_.lists_check(ob1, sup)["S_HC"] is False
    ob2 = copy.deepcopy(ob)
    x = [x for x in ob2["C"]["S_QH"]["exceed"] if x["part"] == "dense" and x["obs"] == "V_F"][100]
    x["d"] += 1e-9
    assert p_.dense_values_check(ob2, arms, Z, cfg)["S_QH"]["match"] is False
    A = dict(arms["Cid"])
    Zz = dict(A["Z"])
    mt = np.array(Zz["m43_t"], float)
    mt[int(Zz["m43_off"][44]) + 10] += 8.68e-6
    Zz["m43_t"] = mt
    A["Z"] = Zz
    M = p_.m46_arm(A, A["extras"], cfg)
    assert M["z7"]["pass_"] is False and any("schedule" in w_ for w_ in M["z7"]["why"])


# ==== §12-3 (Arik's call: "Fix, rerun as attempt 2") ========================================================================================
def _real_like_power():
    return dict(source="AC Power", asserted=True, why=[], pmset=["Now drawing from 'AC Power'"],
                caffeinate=dict(asserted=True, assertion_pids=[1234, 1234], chain=["python w4b2p.py --stage L", "zsh"],
                                numpy_config=dict(blas="accelerate", lapack="accelerate"), cpu_count=10))


def test_T25_the_real_power_record_s_fields_carry_units_in_L_and_S(monkeypatch, tmp_path, base_root):
    root = _copy(base_root, tmp_path)
    p_, out = _setup(monkeypatch, tmp_path, root)
    monkeypatch.setattr(p_, "POWER_FN", _real_like_power)
    R = _run(p_, out, root)
    assert R["L"]["power"]["caffeinate"]["cpu_count"] == 10 and R["S"]["power"]["caffeinate"]["assertion_pids"] == [1234, 1234]
    assert p_.units_check(R["L"]) == [] and p_.units_check(R["S"]) == []
    assert p_.unit_of("power.caffeinate.assertion_pids") and p_.unit_of("power.caffeinate.cpu_count") == "count"


def test_T26_a_units_failure_leaves_no_arrays_file_and_no_L_record(monkeypatch, tmp_path, base_root):
    root = _copy(base_root, tmp_path)
    p_, out = _setup(monkeypatch, tmp_path, root)
    _run(p_, out, root, upto="Z")
    monkeypatch.setattr(p_, "POWER_FN", lambda: dict(source="AC Power", asserted=True, why=[], mystery_n=7))
    with pytest.raises(SystemExit):
        p_.run_stage("L", out, os.path.join(root, "w4b2u"), log=quiet)
    assert not os.path.exists(os.path.join(out, "W4b2f_L.json"))
    assert not os.path.exists(os.path.join(out, p_.ARRAYS))
    att = [json.load(open(os.path.join(out, f_))) for f_ in os.listdir(out) if f_.startswith("W4b2f_L_attempt_")]
    assert att and att[0]["outcome"] == "failure" and any("mystery_n" in w_ for w_ in att[0]["why"])


def test_T27_attempt_2_has_its_own_directory_and_every_record_says_so(base_run):
    p_ = _p()
    assert p_.ATTEMPT == 3 and p_.PACKAGE == "W4b-2f"                    # W4b-2f §9-10; attempt 3 after attempt 2's review (§8-3)
    assert p_.out_dir() == os.path.join(p_.ROOT, "w4b2f", "attempt3")
    for st in ("B", "G", "Z", "L", "S"):
        assert base_run[st]["attempt"] == 3 and base_run[st]["package"] == "W4b-2f", st


# ==== §12-4 (Arik's call: "Fix, rerun as attempt 3") ========================================================================================
def test_T28_S_carries_the_events_with_their_fields_in_days(base_run):
    p_ = _p()
    S = base_run["S"]
    ev = S["carried"]["events"]["Cid"][0]
    assert set(ev) >= {"t_base", "t_arm", "diff", "dt_arm", "dt_base", "lo", "hi", "width", "b"}
    for kk in ("t_base", "t_arm", "diff", "dt_arm", "dt_base", "lo", "hi", "width", "b"):
        assert p_.unit_of(f"carried.events.Cid[].{kk}").startswith("d"), kk
    assert p_.unit_of("obs.S_HC.items[].b").startswith("the item")
