"""W4b-2l (prereg docs/plans/2026-11-13-W4b-2l-localization-prereg.md, amended §12): the localization of W4b-2u's coupling-led change
from the archive. Written before the code.

The fixtures are a toy coupled system written in the real archive schema (prereg F1): six arms on the K_fo parent schedule split 1, 2 or
4 ways, `coupled.npz` with the host rows, one checkpoint per fine boundary, `iterates.json`, R_h's piece rows and its piece-0 pressure
outputs (real pfb files). The toy follows the coupler's booking rule (prereg §12-3): each chunk's capture is the sump pond at its start,
booked as the next boundary's `removed_prev` and delivered in the next chunk. The tests run the complete stage paths G, Z, L and S on the
fixtures (review 2026-11-13 §12); the stage B record is written by the same function that stage B uses after its test run. Read-only
integration on the real W4b-2u archive where it exists. No ParFlow."""
import copy
import hashlib
import json
import math
import os
import shutil
import sys

import numpy as np
import pytest

from test_w4b_extensions import _ladder                                  # noqa: E402

quiet = lambda *a, **k: None                                             # noqa: E731
SRC_U = os.path.expanduser("~/parflow-runs/w4b2u")
ARCH = all(os.path.isdir(os.path.join(SRC_U, a_)) for a_ in ("Cid", "H", "Rh", "Q", "QK", "QT")) and \
    os.path.exists(os.path.join(SRC_U, "W4b2u_review.json"))
KFO_UNITS = [3472] * 62 + [1736] + [3472] * 5 + [1736] + [3472] * 4 + [4066, 20833, 16767, 20833, 20833, 20833, 20833]
DURS = [n * 1e-6 for n in KFO_UNITS]
AREA, NR, SC, NY, NX = 0.05, 19, 6, 20, 12
T_OFF = sum(KFO_UNITS[:73]) * 1e-6                                       # the rain stops at boundary 73
ENDP = [24, 36, 48, 60, 73, 76, 78, 80]                                  # prereg F6: the OBS endpoints are these parent boundaries
M_ARM = dict(Cid=1, H=2, Rh=1, Q=4, QK=4, QT=4)
NSUB = dict(Cid=40, H=40, Rh=40, Q=40, QK=80, QT=40)
N_F, SEG_W, SEG_L = 0.3, 0.25, 1.0


def _u():
    _ladder()
    import w4b2u
    return w4b2u


def _l():
    _ladder()
    import w4b2l
    return w4b2l


def _pt():
    return [sum(KFO_UNITS[:p]) * 1e-6 for p in range(81)]


# ==== the toy archive ===================================================================================================================
def toy_storage(h_ref, h_k):
    return float(h_k["S_toy"]) - float(h_ref["S_toy"])


def toy_cfg():
    return dict(area=AREA, sump_cells=[(r, SC) for r in range(NR)], durs=list(DURS), storage_fn=toy_storage, nsub=dict(NSUB),
                n_f=N_F, seg_w=SEG_W, seg_l=SEG_L)


def _write_pfb(path, arr):
    from parflow.tools.io import write_pfb
    write_pfb(path, np.asarray(arr, float), dist=False)


def toy_arm(root, arm, J0=0.6, kappa=0.2, lam=1.0, lam_out=1.0, arr_extra=0.0, runoff_shift=0.0, R0=6.0, rho=0.01, pieces=False,
            sh=None, scale_at=None, cap_at=None, spill_at=None):
    """One arm in the archive schema. J0: the total arrival rate at the sumps (m³/d, split over the rows); kappa: the exchange rate;
    lam: the downstream link rate; lam_out: the outlet rate of row 18 (all 1/d); arr_extra: extra arrival (m³/d) taken from the host soil,
    or from the runoff when runoff_shift equals it; sh: (chunk, m³) a removal-to-capture booking discrepancy."""
    u = _u()
    m = M_ARM[arm]
    fine = u.fine_schedule(DURS, m)
    dts = [f_["dt"] for f_ in fine]
    n = len(dts)
    t = np.concatenate([[0.0], np.cumsum(dts)])
    Jr = np.array([J0 * (1.0 + 0.05 * r_) for r_ in range(NR)]) / sum(1.0 + 0.05 * r_ for r_ in range(NR))
    Xr = np.full(NR, arr_extra / NR)
    W = np.zeros((n + 1, NR)); P = np.zeros((n + 1, NR)); V = np.zeros((n + 1, NR))
    seg_wet = np.zeros((n + 1, NR)); link = np.zeros((n + 1, NR - 1)); outl = np.zeros(n + 1); inflow = np.zeros(n + 1)
    rows, host = [], dict(X=0.0, B=0.0, R=0.0, S=0.0)
    hosts = [dict(host)]
    for k_ in range(n):
        dt = dts[k_]
        on = t[k_] < T_OFF - 1e-12
        arr = (Jr + Xr) * dt if on else np.zeros(NR)
        cap = W[k_].copy()
        W[k_ + 1] = arr
        P[k_ + 1] = cap
        ex = kappa * V[k_] * dt
        lk = lam * V[k_, :-1] * dt
        ot = lam_out * V[k_, -1] * dt
        V[k_ + 1] = V[k_] + P[k_] - ex - np.concatenate([lk, [0.0]]) + np.concatenate([[0.0], lk])
        V[k_ + 1, -1] -= ot
        seg_wet[k_ + 1] = ex / dt; link[k_ + 1] = lk; outl[k_ + 1] = ot; inflow[k_ + 1] = P[k_].sum()
        rain = R0 * dt if on else 0.0
        run = (rho * rain - (runoff_shift * dt if on else 0.0))
        X = ex.sum()
        dS = rain - arr.sum() - run + X
        dev = -cap.sum()
        if sh is not None and k_ == sh[0]:                               # the host removes sh more than the network books: from the soil
            dev -= sh[1]
            dS -= sh[1]
        dPond = (W[k_ + 1] - W[k_]).sum()
        row = dict(chunk=k_, t0=float(t[k_]), dt=float(dt), attempt=0, name=f"c{k_:04d}", net_top_in=rain + dev, deviation_in=dev, source_in=X,
                   source_booked=X + dev, dS=0.99 * dS, dS_ss=0.01 * dS, dPond=dPond, overland_out=run, base_rain=(0.5 if on else 0.0),
                   over_total=0.0, dS_sump_soil=0.0, sump_soil=0.0)
        row["resid"] = row["net_top_in"] + row["source_in"] - row["dS"] - row["dPond"] - row["overland_out"]
        row["resid_ss"] = row["resid"] - row["dS_ss"]
        rows.append(row)
        host = dict(X=host["X"] + X, B=host["B"] + X + dev, R=host["R"] + run, S=host["S"] + dS)
        hosts.append(dict(host))
    d = os.path.join(root, arm)
    os.makedirs(os.path.join(d, "checkpoints"), exist_ok=True)
    for j_ in range(n + 1):
        pond = np.zeros((NY, NX))
        pond[:NR, SC] = W[j_] / AREA
        ck = dict(t=float(t[j_]), V=V[j_].copy(), removed_prev={r_: float(P[j_, r_]) for r_ in range(NR)},
                  q_hat={(r_, SC): 0.0 for r_ in range(NR)},
                  host=dict(pond=pond, press=np.zeros((2, NY, NX)), satur=(None if j_ == 0 else np.ones((2, NY, NX))),
                            source_total=hosts[j_]["X"], source_booked=hosts[j_]["B"], runoff_out=hosts[j_]["R"], S_toy=hosts[j_]["S"]))
        np.savez(os.path.join(d, "checkpoints", f"c{j_ + 1:04d}.npz"), ck=np.array(ck, dtype=object))
    N = NSUB[arm] // m
    mt, mv, off = [], [], []
    for k_ in range(n):
        off.append(len(mt))
        for s_ in range(N + 1):
            mt.append(t[k_] + dts[k_] * s_ / N)
            mv.append(V[k_] + (V[k_ + 1] - V[k_]) * s_ / N)
    off.append(len(mt))
    arrays = dict(times=t, V_seg=V, network_inflow=inflow, seg_wet=seg_wet, seg_dry=np.zeros((n + 1, NR)), exchange_rate=seg_wet.sum(axis=1),
                  link_vol=link, outlet_vol=outl, spill=np.zeros(n + 1), return_seg=np.zeros((n + 1, NR)), network_full=np.zeros(n + 1, bool),
                  pond_sump=W.sum(axis=1), m43_t=np.array(mt), m43_V=np.array(mv), m43_off=np.array(off, int))
    if spill_at is not None:
        arrays["spill"][spill_at] = 1e-6
    prs = []
    if pieces:
        for k_, row in enumerate(rows):
            units = int(round(row["dt"] / 1e-6))
            d0 = units // 2
            a_ = d0 / units
            for pc, f_ in ((0, a_), (1, 1.0 - a_)):
                pr = {kk: (row[kk] * f_ if isinstance(row[kk], float) and kk not in ("t0", "dt", "base_rain") else row[kk]) for kk in row}
                pr.update(chunk=k_, piece=pc, name=f"c{k_:04d}p{pc}", dt=(d0 if pc == 0 else units - d0) * 1e-6,
                          t0=row["t0"] + (0.0 if pc == 0 else d0 * 1e-6))
                prs.append(pr)
            Wh = W[k_] * (1.0 - a_) + W[k_ + 1] * a_                       # the drain at a constant rate, the arrival at a constant rate
            press = -np.ones((2, NY, NX))
            press[-1, :NR, SC] = Wh / AREA
            _write_pfb(os.path.join(d, f"c{k_:04d}p0.out.press.00001.pfb"), press)
        arrays["piece_rows"] = np.array(json.dumps(prs))
    np.savez(os.path.join(d, "coupled.npz"), rows=np.array(json.dumps(rows)), **arrays)
    recs = [dict(k=k_, attempt=0, retained=True, host=dict(scale_index=(1 if scale_at == k_ else 0),
                                                          cap_bound=[bool(cap_at == k_)] + [False] * (NR - 1))) for k_ in range(n)]
    with open(os.path.join(d, "iterates.json"), "w") as f_:
        json.dump(dict(schema=2, records=recs), f_)
    return dict(V=V, P=P, W=W, t=t, rows=rows)


def obs_fixture(src):
    """W4b-2u's comparison path, in its schema: S_HC's and S_QH's complete exceedance lists, and E's per-arm OBS values of V_F and depth."""
    u, l_ = _u(), _l()
    pt = _pt()
    vals = {}
    for a_ in ("Cid", "H", "Rh", "Q", "QK", "QT"):
        zp = os.path.join(src, a_, "coupled.npz")
        if not os.path.exists(zp):
            continue
        V = np.load(zp, allow_pickle=True)["V_seg"]
        vv = {}
        for e_, p_ in zip(u.ENDPOINTS, ENDP):
            Vp = V[p_ * M_ARM[a_]]
            vv[("V_F", "total", None, e_)] = float(Vp.sum())
            vv[("depth_mm", "mean", None, e_)] = float(Vp.mean() / (N_F * SEG_W * SEG_L) * 1000.0)
            for r_ in range(NR):
                vv[("V_F", "row", r_, e_)] = float(Vp[r_])
                vv[("depth_mm", "row", r_, e_)] = float(Vp[r_] / (N_F * SEG_W * SEG_L) * 1000.0)
        vals[a_] = vv
    C = {}
    for nm, (x, y_) in (("S_HC", ("H", "Cid")), ("S_QH", ("Q", "H"))):
        ex = []
        if x in vals and y_ in vals:
            for e_ in u.ENDPOINTS:
                for kk in [("V_F", "row", 18, e_), ("depth_mm", "row", 18, e_), ("V_F", "total", None, e_), ("depth_mm", "mean", None, e_)]:
                    dd = vals[x][kk] - vals[y_][kk]
                    b_ = 1e-5 if kk[0] == "V_F" else 1e-3
                    if abs(dd) > b_:
                        ex.append(dict(obs=kk[0], row=(kk[2] if kk[2] is not None else kk[1]), t=e_, over_b=abs(dd) / b_, part="obs", key=list(kk),
                                       d=dd, b=b_))
                ex.append(dict(obs="P", row="total", t=e_, over_b=2.0, part="obs", key=["P", "total", None, e_], d=2e-4, b=1e-4))
            ex.append(dict(obs="V_F", row=18, t=pt[44], over_b=3.0, part="dense", id=[44, 0], d=3e-5, b=1e-5))
        C[nm] = dict(exceed=ex)
    return dict(C=C, values=vals, depth=dict(n_f=N_F, seg_w=SEG_W, seg_l=SEG_L))


def _supplement(src, l_, events=None):
    u = _u()
    ob = obs_fixture(src)
    arms = [a_ for a_ in ("Cid", "H", "Rh", "Q", "QK", "QT") if os.path.isdir(os.path.join(src, a_))]
    for nm, rec in (("W4b2u_B5", dict(all_pass=True, manifest=dict(comparators={}))), ("W4b2u_E", dict(decision=dict(row="incomplete (I)"))),
                    ("W4b2u_A", dict(pass_=True))):
        with open(os.path.join(src, f"{nm}.json"), "w") as f_:
            json.dump(rec, f_)
    with open(os.path.join(src, "M_Cid_meter.npz"), "wb") as f_:
        np.savez(f_, x=np.arange(3))
    inv = u.inventory([os.path.join(src, f_) for f_ in ("W4b2u_B5.json", "W4b2u_E.json", "W4b2u_A.json", "M_Cid_meter.npz")])
    rec = dict(decision=dict(row="too coarse, no trend", complete=True), eligibility=dict(B5=True, A=True, I2=True, N=True, E=True, binding=True),
               audits=[], binding=dict(inventory=dict(pass_=True), digests={a_: u.dir_digest(os.path.join(src, a_)) for a_ in arms}, files=inv),
               exceed_summary={nm: u._exceed_summary(c_) for nm, c_ in ob["C"].items()},
               events_W3=(events if events is not None else
                          {a_: [dict(id="E1_onset", row=0, category="within budget", kind="both observed", state_differs=False, read=True),
                                dict(id="E3_depletion", row=2, category="censoring changes", kind="arm censored", state_differs=True, read=True)]
                           for a_ in arms}))
    p_ = os.path.join(src, "W4b2u_review.json")
    with open(p_, "w") as f_:
        json.dump(rec, f_)
    return hashlib.sha256(open(p_, "rb").read()).hexdigest()


def make_src(root, variant=None, drop=()):
    """The six toy arms. variant: None (the arms differ only in their cadence), 'arrival_soil', 'arrival_runoff', 'outlet', 'flat' (a
    signal far below the floors), or a dict of per-arm keyword arguments."""
    kw = {a_: {} for a_ in M_ARM}
    kw["Rh"]["pieces"] = True
    if variant == "arrival_soil":
        kw["Rh"]["arr_extra"] = 0.03
    elif variant == "arrival_runoff":
        kw["Rh"].update(arr_extra=0.03, runoff_shift=0.03)
    elif variant == "outlet":
        kw["Rh"]["lam_out"] = 3.0
    elif variant == "flat":
        for a_ in kw:
            kw[a_]["J0"] = 1e-5
    elif isinstance(variant, dict):
        for a_, v_ in variant.items():
            kw[a_].update(v_)
    os.makedirs(root, exist_ok=True)
    for a_ in M_ARM:
        if a_ not in drop:
            toy_arm(root, a_, **kw[a_])
    return root


@pytest.fixture(scope="module")
def base_src(tmp_path_factory):
    return make_src(str(tmp_path_factory.mktemp("w4b2l_base") / "w4b2u"))


def _setup(monkeypatch, tmp_path, src, l_=None, sha=None):
    """The stage path's configuration on a toy archive: the toy config and OBS path, the frozen supplement hash, and stage B's record
    (written by `make_B_record`, the function stage B calls after its tests) over a temporary source closure."""
    l_ = l_ or _l()
    os.makedirs(str(tmp_path), exist_ok=True)
    s_ = sha or _supplement(src, l_)
    monkeypatch.setattr(l_, "CONFIG", toy_cfg())
    monkeypatch.setattr(l_, "OBS_FN", obs_fixture)
    monkeypatch.setattr(l_, "SUPPLEMENT_SHA", s_)
    out = str(tmp_path / "w4b2l")
    os.makedirs(out, exist_ok=True)
    clos = tmp_path / "closure.py"
    clos.write_text("# the toy source closure\n")
    l_.make_B_record(out, dict(all_pass=True, results={}), [str(clos)], l_.read_inventory(src, toy_cfg()), log=quiet)
    return l_, out


def _run(l_, out, src, upto="S"):
    for st in ("G", "Z", "L", "S"):
        getattr(l_, f"stage_{st}")(out, src, log=quiet)
        if st == upto:
            break
    return {st: json.load(open(os.path.join(out, f"{l_.STAGE_JSON[st]}.json"))) for st in ("G", "Z", "L", "S")
            if os.path.exists(os.path.join(out, f"{l_.STAGE_JSON[st]}.json"))}


def _copy(base, tmp_path, name="src"):
    d = str(tmp_path / name / "w4b2u")
    shutil.copytree(base, d)
    return d


def _bnd(L, nm, p_):
    return [b_ for b_ in L["comparisons"][nm]["boundaries"] if b_["p"] == p_][0]


# ==== T1. a pure cadence difference reads 'delivery timing' (§4.1, §5, §12-1, §12-10) ===================================================
def test_T1_a_pure_cadence_difference_is_timing_led_and_reads_delivery_timing(monkeypatch, tmp_path, base_src):
    src = _copy(base_src, tmp_path)
    l_, out = _setup(monkeypatch, tmp_path, src)
    R = _run(l_, out, src)
    L, S = R["L"], R["S"]
    hc = L["comparisons"]["L_HC"]
    assert hc["state"] == "read"
    sb = [b_ for b_ in hc["boundaries"] if b_["p"] in l_.S_SET]
    read = [b_ for b_ in sb if b_["labels"]["supply"] != "below the floor"]
    assert len(read) >= 10 and all(b_["labels"]["supply"] == "timing-led" for b_ in read)
    assert all(abs(b_["tot"]["c"]) < 1e-9 for b_ in sb)                     # the same arrival on both arms: c = 0 (L)
    for p_ in (44, 48):
        b_ = _bnd(L, "L_HC", p_)
        assert b_["labels"]["consistent"] is True and b_["rows"]["labels"][18]["supply"] in ("timing-led", "routing-led")
    assert S["decision"]["reading"]["row"] == "delivery timing"
    assert S["decision"]["row"] == "delivery timing"


# ==== T2. an arrival difference reads 'arrival-led' with its source (§4.3, §12-1) ======================================================
@pytest.mark.parametrize("variant,src_label", [("arrival_soil", "host-soil-led"), ("arrival_runoff", "runoff-led")])
def test_T2_an_arrival_difference_reads_arrival_led_with_its_source(monkeypatch, tmp_path, variant, src_label):
    src = make_src(str(tmp_path / "s" / "w4b2u"), variant=variant)
    l_, out = _setup(monkeypatch, tmp_path, src)
    L = _run(l_, out, src, upto="L")["L"]
    late = [_bnd(L, "L_RC", p_) for p_ in (50, 60, 70)]
    assert all(b_["labels"]["supply"] == "arrival-led" for b_ in late)
    assert all(b_["labels"]["arrival"] == src_label for b_ in late)


# ==== T3. equal supply with a changed outlet reads 'supply flat' and 'outlet-carried' (§12-1) =======================================
def test_T3_equal_supply_and_a_changed_outlet_read_supply_flat_and_outlet_carried(monkeypatch, tmp_path):
    src = make_src(str(tmp_path / "s" / "w4b2u"), variant="outlet")
    l_, out = _setup(monkeypatch, tmp_path, src)
    L = _run(l_, out, src, upto="L")["L"]
    b_ = _bnd(L, "L_RC", 60)
    assert abs(b_["tot"]["D"]) < l_.B_F * 1000 and abs(b_["tot"]["dV"]) >= l_.B_F * 1000
    assert b_["labels"]["supply"] == "supply flat" and b_["labels"]["storage"] == "outlet-carried"


# ==== T4. the thresholds (§4.1) =========================================================================================================
def test_T4_the_two_thirds_rule_its_sign_and_the_floor():
    l_ = _l()
    f_ = l_.B_F
    assert l_.supply_label(2.0, 1.0, 3.0, f_) == "timing-led"                    # exactly 2/3 is led
    assert l_.supply_label(1.0, 2.0, 3.0, f_) == "arrival-led"
    assert l_.supply_label(3.0, -1.5, 1.5, f_) == "timing-led"
    assert l_.supply_label(1.0, -3.0, -2.0, f_) == "arrival-led"
    assert l_.supply_label(-1.0, 3.0, 2.0, f_) == "arrival-led"
    assert l_.supply_label(1.0, 1.0, 2.0, f_) == "mixed"
    assert l_.supply_label(f_, 0.0, 0.0, f_) == "timing-led"                    # |D| exactly b_f is above the floor
    assert l_.supply_label(f_ * 0.999, 0.0, 0.0, f_) == "below the floor"
    assert l_.storage_label(dict(timing=2.0, arrival=0.0, exchange=-0.5, outlet=-0.5), 1.0, f_) == "timing-carried"
    assert l_.storage_label(dict(timing=2.0, arrival=0.0, exchange=0.0, outlet=-1.0), 1.0, f_) == "timing-carried"
    assert l_.storage_label(dict(timing=1.0, arrival=1.0, exchange=0.0, outlet=0.0), 2.0, f_) == "mixed"


def test_T4b_the_sign_test_a_dominant_term_and_a_storage_change_of_the_other_sign():
    """A term with 2/3 of the absolute sum always has the sign of the sum, so in the supply labels the sign test agrees by construction;
    it bites in the storage label, whose dV is the recorded storage difference (here not the sum of the terms)."""
    l_ = _l()
    assert l_.supply_label(3.0, -1.0, 2.0, l_.B_F) == "timing-led"              # u * D > 0 and 3|u| = 9 >= 2 (|u| + |c|) = 8
    assert l_.supply_label(-3.0, 1.0, -2.0, l_.B_F) == "timing-led"
    assert l_.row_supply_label(-3.0, 0.0, 1.0, 2.0, l_.B_R) == "timing-led"
    assert l_.storage_label(dict(timing=3.0, arrival=0.0, exchange=0.0, outlet=-1.0), -1.0, l_.B_F) == "mixed"


# ==== T5. the row label and the depth rule (§4.2, §12-8) ================================================================================
def test_T5_the_row_label_with_routing_and_the_depth_rule_both_branches(monkeypatch, tmp_path, base_src):
    l_ = _l()
    assert l_.row_supply_label(0.0, 0.0, 3.0, 3.0, l_.B_R) == "routing-led"
    assert l_.row_supply_label(1.0, 0.0, 1.0, 2.0, l_.B_R) == "mixed"
    assert l_.row_supply_label(1e-3, 0.0, 0.0, 0.0, l_.B_R) == "timing-led"
    ok = l_.depth_check(obs_fixture(base_src))
    assert ok["pass_"] is True and ok["max_mm"] < 1e-9
    bad = obs_fixture(base_src)
    bad["values"]["H"][("depth_mm", "row", 3, _u().ENDPOINTS[2])] += 1e-6
    assert l_.depth_check(bad)["pass_"] is False
    tie = obs_fixture(base_src)                                                 # ties are allowed: equal volumes give equal depths
    for a_ in tie["values"]:
        tie["values"][a_][("V_F", "row", 0, _u().ENDPOINTS[0])] = 0.0
        tie["values"][a_][("depth_mm", "row", 0, _u().ENDPOINTS[0])] = 0.0
    assert l_.depth_check(tie)["pass_"] is True


# ==== T6. each identity gate fails on a perturbed archive (§3, §12-5) ===================================================================
def _perturb_ck(d, j_, fn):
    p_ = os.path.join(d, "checkpoints", f"c{j_ + 1:04d}.npz")
    ck = np.load(p_, allow_pickle=True)["ck"].item()
    fn(ck)
    np.savez(p_, ck=np.array(ck, dtype=object))


def _perturb_npz(d, fn):
    p_ = os.path.join(d, "coupled.npz")
    zz = dict(np.load(p_, allow_pickle=True))
    fn(zz)
    np.savez(p_, **zz)


def _perturb_rows(d, fn):
    def g(zz):
        rows = json.loads(str(zz["rows"]))
        fn(rows)
        zz["rows"] = np.array(json.dumps(rows))
    _perturb_npz(d, g)


@pytest.mark.parametrize("which,gate", [("time", "Z0"), ("volume", "Z1"), ("booked", "Z2"), ("pond", "Z3"), ("rain", "Z3c")])
def test_T6_each_identity_gate_fails_on_a_perturbed_archive_and_the_comparison_is_incomplete(monkeypatch, tmp_path, base_src, which, gate):
    src = _copy(base_src, tmp_path)
    d = os.path.join(src, "H")
    if which == "time":
        _perturb_ck(d, 10, lambda ck: ck.__setitem__("t", ck["t"] + 1e-9))
    elif which == "volume":
        _perturb_npz(d, lambda zz: zz["V_seg"].__setitem__((30, 4), zz["V_seg"][30, 4] + 1e-10))
    elif which == "booked":
        _perturb_rows(d, lambda rows: rows[40].__setitem__("source_booked", rows[40]["source_booked"] + 1e-10))
    elif which == "pond":
        _perturb_ck(d, 50, lambda ck: ck["host"]["pond"].__setitem__((19, 0), 1e-9 / AREA))
    elif which == "rain":
        def f_(rows):
            rows[20]["net_top_in"] += 1e-10
            rows[20]["resid"] = rows[20]["net_top_in"] + rows[20]["source_in"] - rows[20]["dS"] - rows[20]["dPond"] - rows[20]["overland_out"]
            rows[20]["resid_ss"] = rows[20]["resid"] - rows[20]["dS_ss"]
        _perturb_rows(d, f_)
    l_, out = _setup(monkeypatch, tmp_path, src)
    R = _run(l_, out, src)
    if gate == "Z3c":
        assert R["Z"]["arms"]["H"]["pass_"] is True
        assert R["L"]["comparisons"]["L_HC"]["state"].startswith("incomplete (Z") and "Z3c" in R["L"]["comparisons"]["L_HC"]["state"]
    else:
        assert R["Z"]["arms"]["H"]["gates"][gate]["pass_"] is False and R["Z"]["arms"]["H"]["pass_"] is False
        assert R["L"]["comparisons"]["L_HC"]["state"].startswith("incomplete (Z: H")
    assert R["L"]["comparisons"]["L_RC"]["state"] == "read"
    assert R["S"]["decision"]["row"] == "incomplete"


def test_T6b_a_booking_discrepancy_fails_Z4_only_and_enters_a_Sh(monkeypatch, tmp_path):
    src = make_src(str(tmp_path / "s" / "w4b2u"), variant={"Rh": dict(sh=(30, 5e-4))})
    l_, out = _setup(monkeypatch, tmp_path, src)
    R = _run(l_, out, src, upto="L")
    z = R["Z"]["arms"]["Rh"]
    assert z["pass_"] is True and z["z4"]["pass_"] is False and z["z4"]["sh_max"] > 1e-12
    b_ = _bnd(R["L"], "L_RC", 40)
    assert R["L"]["comparisons"]["L_RC"]["state"] == "read" and abs(b_["tot"]["aSh"] + 0.5) < 1e-9     # a_Sh = -dSh = -0.5 L
    assert abs(b_["tot"]["rec_c"]) < 2e-7                                              # the recomposition holds (L)


# ==== T7. R_h's pieces and its half boundaries (§12-6) ==================================================================================
def test_T7_R_hs_pieces_and_the_water_on_its_way_at_the_half_for_an_even_and_an_odd_parent(monkeypatch, tmp_path, base_src):
    src = _copy(base_src, tmp_path)
    l_, out = _setup(monkeypatch, tmp_path, src)
    R = _run(l_, out, src, upto="L")
    assert R["Z"]["arms"]["Rh"]["gates"]["pieces"]["pass_"] is True
    hf = R["L"]["half"]
    assert hf["read"] is True and len(hf["rows"]) == 80
    A = l_.load_arm(os.path.join(src, "Rh"), "Rh", toy_cfg())
    for p_ in (73, 74):                                                          # 4,066 (even) and 20,833 (odd) µd
        row = [x for x in hf["rows"] if x["parent"] == p_][0]
        units = KFO_UNITS[p_]
        a_ = (units // 2) / units
        pend = (1 - a_) * A["Pend"][p_].sum() + a_ * A["Pend"][p_ + 1].sum()
        W_h = (1 - a_) * A["W"][p_].sum() + a_ * A["W"][p_ + 1].sum()
        assert abs(row["R"]["Pend"] - 1000 * pend) < 1e-9 and abs(row["R"]["W"] - 1000 * W_h) < 1e-9
        assert row["check_piece0"] < 1e-12
        assert abs(row["m43_offset_d"] - (0.0 if units % 2 == 0 else 5e-7)) < 1e-12
    assert "balance" not in hf["rows"][0]                                           # states only: no network balance at the half


# ==== T8. G fails closed (§12-9) ========================================================================================================
@pytest.mark.parametrize("how", ["digest", "no_B5", "B5_failed", "supplement"])
def test_T8_G_fails_on_a_changed_digest_a_missing_or_failed_B5_and_a_changed_supplement(monkeypatch, tmp_path, base_src, how):
    src = _copy(base_src, tmp_path)
    l_, out = _setup(monkeypatch, tmp_path, src)
    if how == "digest":
        with open(os.path.join(src, "Q", "extra.txt"), "w") as f_:
            f_.write("x")
    elif how == "no_B5":
        os.remove(os.path.join(src, "W4b2u_B5.json"))
    elif how == "B5_failed":
        with open(os.path.join(src, "W4b2u_B5.json"), "w") as f_:
            json.dump(dict(all_pass=False), f_)
    elif how == "supplement":
        rec = json.load(open(os.path.join(src, "W4b2u_review.json")))
        rec["audits"] = []
        rec["note"] = "changed"
        json.dump(rec, open(os.path.join(src, "W4b2u_review.json"), "w"))
    with pytest.raises(SystemExit, match="G fails"):
        l_.stage_G(out, src, log=quiet)
    G = json.load(open(os.path.join(out, f"{l_.STAGE_JSON['G']}.json")))
    assert G["pass_"] is False
    l_.stage_S(out, src, log=quiet)
    S = json.load(open(os.path.join(out, f"{l_.STAGE_JSON['S']}.json")))
    assert S["decision"]["row"] == "not current (binding)"


def test_T8b_a_required_symbolic_link_fails_G(monkeypatch, tmp_path, base_src):
    src = _copy(base_src, tmp_path)
    l_, out = _setup(monkeypatch, tmp_path, src)
    p_ = os.path.join(src, "W4b2u_A.json")
    shutil.move(p_, p_ + ".real")
    os.symlink(p_ + ".real", p_)
    with pytest.raises(SystemExit, match="G fails"):
        l_.stage_G(out, src, log=quiet)
    assert any("symbolic link" in w_ for w_ in json.load(open(os.path.join(out, f"{l_.STAGE_JSON['G']}.json")))["why"])


# ==== T9. missing evidence is missing (§5, §12-10) ======================================================================================
def test_T9_missing_evidence_an_unread_comparison_too_few_boundaries_and_an_absent_window(monkeypatch, tmp_path):
    src = make_src(str(tmp_path / "s" / "w4b2u"), drop=("Q",))
    l_, out = _setup(monkeypatch, tmp_path, src)
    R = _run(l_, out, src)
    assert R["L"]["comparisons"]["L_QH"]["state"].startswith("incomplete")
    dec = R["S"]["decision"]
    assert dec["reading"]["row"] == "delivery timing"                            # a valid L_HC reading stays
    assert dec["completeness"]["complete"] is False and any("L_QH" in w_ for w_ in dec["completeness"]["missing"])
    assert dec["eligibility"]["eligible"] is False
    src2 = make_src(str(tmp_path / "s2" / "w4b2u"), variant="flat")
    l_, out2 = _setup(monkeypatch, tmp_path / "b", src2)
    R2 = _run(l_, out2, src2)
    assert R2["S"]["decision"]["reading"]["row"] == "inadequate signal"
    L = copy.deepcopy(R["L"])
    del L["comparisons"]["L_HC"]["windows"]["W_B"]
    d2 = l_.decision_l(dict(B=True, G=True, Z=R["Z"], L=L, events=R["S"]["carried"]["events"]))
    assert any("W_B" in w_ for w_ in d2["completeness"]["missing"])


# ==== T10. the decision's precedence and the reconciliation (§5, §12-10) ===============================================================
def test_T10_the_decision_rows_in_precedence_order(monkeypatch, tmp_path, base_src):
    src = _copy(base_src, tmp_path)
    l_, out = _setup(monkeypatch, tmp_path, src)
    R = _run(l_, out, src)
    st = dict(B=True, G=True, Z=R["Z"], L=R["L"], events=R["S"]["carried"]["events"])
    assert l_.decision_l(dict(st, B=False))["row"] == "not run"
    assert l_.decision_l(dict(st, G=False))["row"] == "not current (binding)"
    Z2 = copy.deepcopy(R["Z"])
    Z2["arms"]["H"]["pass_"] = False
    L2 = copy.deepcopy(R["L"])
    L2["comparisons"]["L_HC"]["state"] = "incomplete (Z: H, Z1)"
    assert l_.decision_l(dict(st, Z=Z2, L=L2))["row"] == "incomplete"
    d = l_.decision_l(st)
    assert d["row"] == "delivery timing" and set(d) >= {"reading", "completeness", "qualifiers", "eligibility"}
    assert R["S"]["reconciled"]["pass_"] is True and R["S"]["decision"]["row"] == d["row"]


# ==== T11. the predictions' clauses (§6, §12-11) ========================================================================================
def test_T11_the_predictions_are_scored_by_clause_with_unscored_dependents(monkeypatch, tmp_path, base_src):
    src = _copy(base_src, tmp_path)
    l_, out = _setup(monkeypatch, tmp_path, src)
    R = _run(l_, out, src)
    P = R["S"]["predictions"]
    assert set(P) == {f"P{n}" for n in range(1, 9)}
    for v_ in P.values():
        assert set(v_) >= {"clauses", "hit", "novelty", "depends"}
    assert P["P1"]["hit"] is True and P["P3"]["hit"] is True
    Z2 = copy.deepcopy(R["Z"])
    Z2["arms"]["H"]["pass_"] = False
    Z2["arms"]["H"]["gates"]["Z1"]["pass_"] = False
    P2 = l_.score_predictions(Z2, R["L"], l_.decision_l(dict(B=True, G=True, Z=Z2, L=R["L"], events=R["S"]["carried"]["events"])))
    assert P2["P1"]["hit"] is False and P2["P3"]["hit"] is None and P2["P4"]["hit"] is None


# ==== T12. the common fine boundaries (§12-6) ===========================================================================================
def test_T12_L_QH_at_Hs_fine_boundaries_L_HR_at_the_halves_and_L_HC_on_parents_only(monkeypatch, tmp_path, base_src):
    src = _copy(base_src, tmp_path)
    l_, out = _setup(monkeypatch, tmp_path, src)
    L = _run(l_, out, src, upto="L")["L"]
    fq = L["comparisons"]["L_QH"]["fine"]
    assert len(fq) == 161 and [x["j"] for x in fq] == list(range(161))
    assert "fine" not in L["comparisons"]["L_HC"] or not L["comparisons"]["L_HC"]["fine"]
    assert len(L["comparisons"]["L_HC"]["boundaries"]) == 81
    assert L["half"]["read"] is True


# ==== T13. inventory, initial state, mapping and units (§12-5) ==========================================================================
@pytest.mark.parametrize("how,gate", [("missing", "Z0p"), ("order", "Z0p"), ("nan", "Z0p"), ("initial", "Z0pp"), ("mapping", "Z4")])
def test_T13_the_inventory_the_initial_state_and_the_row_mapping(monkeypatch, tmp_path, base_src, how, gate):
    src = _copy(base_src, tmp_path)
    d = os.path.join(src, "Q")
    if how == "missing":
        os.remove(os.path.join(d, "checkpoints", "c0100.npz"))
    elif how == "order":
        def f_(rows):
            rows[5], rows[6] = rows[6], rows[5]
        _perturb_rows(d, f_)
    elif how == "nan":
        _perturb_npz(d, lambda zz: zz["outlet_vol"].__setitem__(7, np.nan))
    elif how == "initial":
        _perturb_ck(d, 0, lambda ck: ck["removed_prev"].__setitem__(3, 1e-6))
    l_, out = _setup(monkeypatch, tmp_path, src)
    if how == "mapping":
        cfg = toy_cfg()
        cfg["sump_cells"] = cfg["sump_cells"][1:] + cfg["sump_cells"][:1]
        monkeypatch.setattr(l_, "CONFIG", cfg)
    R = _run(l_, out, src, upto="Z")
    z = R["Z"]["arms"]["Q"]
    if gate == "Z4":
        assert z["z4"]["pass_"] is False and z["pass_"] is True
    else:
        assert z["gates"][gate]["pass_"] is False and z["pass_"] is False


def test_T13b_the_record_holds_litres(monkeypatch, tmp_path, base_src):
    src = _copy(base_src, tmp_path)
    l_, out = _setup(monkeypatch, tmp_path, src)
    L = _run(l_, out, src, upto="L")["L"]
    cfg = toy_cfg()
    AH, AC = l_.load_arm(os.path.join(src, "H"), "H", cfg), l_.load_arm(os.path.join(src, "Cid"), "Cid", cfg)
    T = l_.terms(l_.book(AH, 96), l_.book(AC, 48))
    b_ = _bnd(L, "L_HC", 48)
    assert abs(b_["tot"]["u"] - 1000 * T["u"]) < 1e-12 and abs(b_["tot"]["dV"] - 1000 * T["dV"]) < 1e-12


# ==== T14. labels that must not be read as storage dominance (§12-1) ====================================================================
def test_T14_timing_led_supply_with_a_loss_dominated_reversal_near_floor_cases_cancellation_and_zero_denominators():
    l_ = _l()
    f_ = l_.B_F
    u_, c_, e_, o_ = 1e-3, 0.0, -1e-2, 0.0
    dV = u_ + c_ + e_ + o_
    assert l_.supply_label(u_, c_, dV, f_) == "timing-led"
    assert l_.storage_label(dict(timing=u_, arrival=c_, exchange=e_, outlet=o_), dV, f_) == "exchange-carried"
    assert l_.storage_consistent(u_ + c_, dV, f_) is False
    assert l_.supply_label(0.21e-3, 0.0, 0.23e-3, f_) == "supply flat"            # |D| < b_f <= |dV|: a threshold state
    assert l_.supply_label(1e-3, -1e-3, 1e-5, f_) == "below the floor"           # cancellation
    r_ = l_.ratios(1e-3, 0.0, 0.0, 0.0)
    assert r_["retained"] is None and r_["retained_why"] and r_["ex_share"] is None and r_["share_why"]
    assert l_.ratios(1e-3, 2e-3, 1e-3, 1e-3)["retained"] == 0.5


# ==== T15. the arrival source, Sh, the drain policy and Z5 (§12-3, §12-4) ===============================================================
def test_T15_residual_limited_precedence_and_the_arrival_source_signs():
    l_ = _l()
    f_ = l_.B_F
    assert l_.arrival_label(1e-3, 1e-3, 0.0, 0.0, 0.0, 0.34e-3, f_) == "residual-limited"
    assert l_.arrival_label(1e-3, 1e-3, 0.0, 0.0, 0.0, 0.2e-3, f_) == "host-soil-led"
    assert l_.arrival_label(1e-3, 0.0, 0.0, 0.0, 1e-3, 0.0, f_) == "shortfall-led"
    assert l_.arrival_label(-1e-3, 0.0, -1e-3, 0.0, 0.0, 0.0, f_) == "surface-led"
    assert l_.arrival_label(1e-3, 0.5e-3, 0.5e-3, 0.0, 0.0, 0.0, f_) == "mixed"
    assert l_.arrival_label(1e-4, 1e-4, 0.0, 0.0, 0.0, 0.0, f_) is None            # below the floor: not read


@pytest.mark.parametrize("kw,z4,z5", [(dict(cap_at=10), False, True), (dict(scale_at=12), False, True), (dict(spill_at=15), True, False)])
def test_T15b_a_binding_cap_with_zero_Sh_a_scale_index_and_a_spill(monkeypatch, tmp_path, kw, z4, z5):
    src = make_src(str(tmp_path / "s" / "w4b2u"), variant={"H": kw})
    l_, out = _setup(monkeypatch, tmp_path, src)
    R = _run(l_, out, src, upto="L")
    z = R["Z"]["arms"]["H"]
    assert z["z4"]["pass_"] is z4 and z["z5"]["pass_"] is z5 and z["z4"]["sh_max"] <= 1e-12
    st = R["L"]["comparisons"]["L_HC"]["state"]
    if not z5:
        assert st.startswith("incomplete (applicability")
    else:
        assert st == "read" and R["L"]["comparisons"]["L_HC"]["z4"] is False


# ==== T16. schedules, odd halves and the M43 identity (§12-6) ===========================================================================
def test_T16_the_complete_schedules_and_an_extra_M43_sample(monkeypatch, tmp_path, base_src):
    src = _copy(base_src, tmp_path)
    l_, out = _setup(monkeypatch, tmp_path, src)
    R = _run(l_, out, src, upto="Z")
    assert {a_: R["Z"]["arms"][a_]["n"] for a_ in M_ARM} == dict(Cid=80, H=160, Rh=80, Q=320, QK=320, QT=320)
    src2 = _copy(base_src, tmp_path, "src2")

    def f_(zz):
        zz["m43_t"] = np.concatenate([zz["m43_t"], [1.0]])
        zz["m43_V"] = np.concatenate([zz["m43_V"], zz["m43_V"][-1:]])
    _perturb_npz(os.path.join(src2, "Rh"), f_)
    l_, out2 = _setup(monkeypatch, tmp_path / "b", src2)
    L = _run(l_, out2, src2, upto="L")["L"]
    assert L["half"]["read"] is False and any("m43" in w_ for w_ in L["half"]["why"])


# ==== T17. windows and increments (§12-2) ===============================================================================================
def test_T17_a_persistent_timing_offset_has_a_near_zero_increment_and_the_windows_hold_their_trajectories(monkeypatch, tmp_path, base_src):
    src = _copy(base_src, tmp_path)
    l_, out = _setup(monkeypatch, tmp_path, src)
    L = _run(l_, out, src, upto="L")["L"]
    hc = L["comparisons"]["L_HC"]
    inc = {x["p"]: x for x in hc["increments"]}
    assert set(inc) == set(l_.S_SET)
    mid = [inc[p_] for p_ in range(40, 60) if p_ in inc]
    assert all(abs(x["tot"]["u"]) < 0.05 * abs(_bnd(L, "L_HC", x["p"])["tot"]["u"]) for x in mid)   # the offset persists, its increment ~ 0
    assert all(_bnd(L, "L_HC", x["p"])["labels"]["supply"] == "timing-led" for x in mid)
    assert 0.0 <= hc["increments_flat_share"] <= 1.0
    for nm, (a_, b_) in l_.WINDOWS.items():
        w_ = hc["windows"][nm]
        assert [x["p"] for x in w_["trajectory"]] == list(range(a_, b_ + 1))
        assert set(w_["entry"]) >= {"Pend", "W", "V"} and set(w_["exit"]) >= {"Pend", "W", "V"} and "extrema" in w_ and "labels" in w_
    d = l_.window_label(dict(u=1e-3, c=-1e-3, dV=0.0, e=0.0, o=0.0), l_.B_F)
    assert d["supply"] == "below the floor"


# ==== T18. the OBS mapping and the recomputed lists (§12-8) =============================================================================
def test_T18_the_OBS_mapping_covers_the_storage_items_and_names_the_rest(monkeypatch, tmp_path, base_src):
    src = _copy(base_src, tmp_path)
    l_, out = _setup(monkeypatch, tmp_path, src)
    L = _run(l_, out, src, upto="L")["L"]
    om = L["obs"]
    assert om["read"] is True and om["lists_match"]["S_HC"] is True
    m_ = om["S_HC"]
    assert m_["n_mapped"] > 0 and m_["unmapped_by_obs"].get("P", 0) == 8
    # each item keeps its own budget, in its own unit (the fixture's: 1e-5 m³ for V_F, 1e-3 mm for depth), beside the floor in L
    # (W4b-2f prereg §5: the inherited tautology `b >= floor or b < floor` replaced)
    assert m_["items"] and all(x["b"] == (1e-5 if x["obs"] == "V_F" else 1e-3) for x in m_["items"])
    assert all(x["floor"] == l_.LITRE * (l_.B_R if x["level"] == "row" else l_.B_F) for x in m_["items"])
    assert set(m_["by_obs"]) >= {"V_F", "depth_mm", "P"} and m_["n_keys"] == len(set(map(tuple, (x["key"] for x in m_["all"]))))
    src2 = _copy(base_src, tmp_path, "src2")
    _supplement(src2, l_)
    rec = json.load(open(os.path.join(src2, "W4b2u_review.json")))
    rec["exceed_summary"]["S_HC"]["obs"] += 1
    json.dump(rec, open(os.path.join(src2, "W4b2u_review.json"), "w"))
    sha = hashlib.sha256(open(os.path.join(src2, "W4b2u_review.json"), "rb").read()).hexdigest()
    l_, out2 = _setup(monkeypatch, tmp_path / "b", src2, sha=sha)
    L2 = _run(l_, out2, src2, upto="L")["L"]
    assert L2["obs"]["lists_match"]["S_HC"] is False and L2["obs"]["S_HC"]["state"] == "unread (lists)"


# ==== T19. the binding through the stages (§12-9) =======================================================================================
@pytest.mark.parametrize("how", ["eligibility", "meter", "inventory_missing"])
def test_T19_inherited_eligibility_a_changed_meter_and_a_missing_inventory_entry_fail_G(monkeypatch, tmp_path, base_src, how):
    src = _copy(base_src, tmp_path)
    l_ = _l()
    sha = _supplement(src, l_)
    if how == "eligibility":
        rec = json.load(open(os.path.join(src, "W4b2u_review.json")))
        rec["eligibility"]["I2"] = False
        json.dump(rec, open(os.path.join(src, "W4b2u_review.json"), "w"))
        sha = hashlib.sha256(open(os.path.join(src, "W4b2u_review.json"), "rb").read()).hexdigest()
    l_, out = _setup(monkeypatch, tmp_path, src, sha=sha)
    if how == "meter":
        with open(os.path.join(src, "M_Cid_meter.npz"), "ab") as f_:
            f_.write(b"x")
    elif how == "inventory_missing":
        os.remove(os.path.join(src, "W4b2u_A.json"))
    with pytest.raises(SystemExit, match="G fails"):
        l_.stage_G(out, src, log=quiet)


def test_T19b_an_input_changed_after_G_makes_Z_refuse(monkeypatch, tmp_path, base_src):
    src = _copy(base_src, tmp_path)
    l_, out = _setup(monkeypatch, tmp_path, src)
    l_.stage_G(out, src, log=quiet)
    _perturb_npz(os.path.join(src, "Cid"), lambda zz: zz.__setitem__("pond_sump", zz["pond_sump"] * 1.0 + 0.0))
    with open(os.path.join(src, "Cid", "iterates.json"), "a") as f_:
        f_.write(" ")
    with pytest.raises(SystemExit, match="changed since G"):
        l_.stage_Z(out, src, log=quiet)


def test_T19c_a_stage_refuses_an_existing_output_and_B_records_its_inventory(monkeypatch, tmp_path, base_src):
    src = _copy(base_src, tmp_path)
    l_, out = _setup(monkeypatch, tmp_path, src)
    B = json.load(open(os.path.join(out, f"{l_.STAGE_JSON['B']}.json")))
    inv = B["manifest"]["inputs"]
    assert any(p_.endswith(os.path.join("Rh", "coupled.npz")) for p_ in inv) and any("checkpoints" in p_ for p_ in inv)
    assert any(p_.endswith("W4b2u_review.json") for p_ in inv) and any(p_.endswith(".pfb") for p_ in inv)
    l_.stage_G(out, src, log=quiet)
    with pytest.raises(SystemExit, match="exists"):
        l_.stage_G(out, src, log=quiet)


# ==== T20. completeness, qualifiers and the reconciliation (§12-10, §12-11, §12-13) ====================================================
def test_T20_a_readable_L_HC_with_an_unread_qualifier_the_carried_fields_and_a_failing_fixture_through_S(monkeypatch, tmp_path):
    src = make_src(str(tmp_path / "s" / "w4b2u"), drop=("QT",))
    l_, out = _setup(monkeypatch, tmp_path, src)
    R = _run(l_, out, src)
    S = R["S"]
    assert S["decision"]["reading"]["row"] == "delivery timing"
    assert S["decision"]["completeness"]["complete"] is False
    assert any("QT" in w_ for w_ in S["decision"]["completeness"]["missing"])
    assert S["predictions"]["P1"]["hit"] is False
    car = S["carried"]
    assert set(car["events"]) >= {"Cid", "H"} and car["events"]["Cid"]["censoring"] and car["events"]["Cid"]["within"]
    q_ = car["qualifiers"]
    assert set(q_) >= {"I_Q", "T_Q", "residual", "restart_arm", "C_prime", "acceptance"}
    assert set(q_["residual"]["Cid"]) >= {"signed", "absolute"} and len(q_["residual"]["Cid"]["signed"]) == 81
    sat = R["L"]["comparisons"]["L_HC"]["boundaries"][40]
    assert set(sat["host"]) >= {"satur_max", "satur_sump_max", "sump_soil"}
    os.remove(os.path.join(src, "W4b2u_B5.json"))
    out3 = str(tmp_path / "w4b2l_3")
    os.makedirs(out3)
    l_.make_B_record(out3, dict(all_pass=True, results={}), [str(tmp_path / "closure.py")], l_.read_inventory(src, toy_cfg()), log=quiet)
    with pytest.raises(SystemExit, match="G fails"):
        l_.stage_G(out3, src, log=quiet)
    l_.stage_S(out3, src, log=quiet)
    S3 = json.load(open(os.path.join(out3, f"{l_.STAGE_JSON['S']}.json")))
    assert S3["decision"]["row"] == "not current (binding)" and S3["reconciled"]["pass_"] is True


# ==== TI. read-only integration on the real W4b-2u archive ==============================================================================
@pytest.mark.skipif(not ARCH, reason="the W4b-2u archive is not on this machine")
def test_TI_the_real_archive_closes_on_every_arm_and_the_supplement_hash_is_the_frozen_one():
    l_ = _l()
    cfg = l_.real_config()
    assert hashlib.sha256(open(os.path.join(SRC_U, "W4b2u_review.json"), "rb").read()).hexdigest() == l_.SUPPLEMENT_SHA
    for a_ in ("Cid", "Rh"):
        A = l_.load_arm(os.path.join(SRC_U, a_), a_, cfg)
        z = l_.z_arm(A, cfg)
        assert z["pass_"] is True and z["z4"]["pass_"] is True and z["z5"]["pass_"] is True, (a_, z["why"])


# ==== T21-T23. prereg §11-2 (Arik's call 2026-11-13: "Fix, rerun as attempt 2") =========================================================
def test_T21_a_file_outside_the_archive_root_is_not_an_input_but_an_unbound_archive_file_still_refuses(monkeypatch, tmp_path, base_src):
    """§11-2: the read registry binds the files under the archive root only (the parent of the W4b-2u archive, §12-9's archive inputs);
    a library's own file (here a stand-in outside the root) is not an input. A file inside the root that G did not bind still refuses."""
    src = _copy(base_src, tmp_path)
    l_, out = _setup(monkeypatch, tmp_path, src)
    outside = tmp_path / "system_file.txt"
    outside.write_text("a library's file")
    later = os.path.join(src, "created_after_B.txt")

    def obs_open(s_):
        with open(str(outside)) as f_:
            f_.read()
        if os.path.exists(later):
            with open(later) as f_:
                f_.read()
        return obs_fixture(s_)
    monkeypatch.setattr(l_, "OBS_FN", obs_open)
    R = _run(l_, out, src, upto="L")
    assert R["L"]["comparisons"]["L_HC"]["state"] == "read"
    out2 = str(tmp_path / "w4b2l_b")
    os.makedirs(out2)
    l_.make_B_record(out2, dict(all_pass=True, results={}), [str(tmp_path / "closure.py")], l_.read_inventory(src, toy_cfg()), log=quiet)
    l_.stage_G(out2, src, log=quiet)
    l_.stage_Z(out2, src, log=quiet)
    with open(later, "w") as f_:
        f_.write("an archive file that G never bound")
    with pytest.raises(SystemExit, match="not bound at G"):
        l_.stage_L(out2, src, log=quiet)


def test_T22_attempt_2_has_its_own_records_and_the_first_attempts_records_do_not_bind(monkeypatch, tmp_path, base_src):
    l_ = _l()
    assert l_.STAGE_JSON == dict(B="W4b2l_B2", G="W4b2l_G2", Z="W4b2l_Z2", L="W4b2l_L", S="W4b2l_summary")
    src = _copy(base_src, tmp_path)
    monkeypatch.setattr(l_, "CONFIG", toy_cfg())
    monkeypatch.setattr(l_, "OBS_FN", obs_fixture)
    monkeypatch.setattr(l_, "SUPPLEMENT_SHA", _supplement(src, l_))
    out = str(tmp_path / "w4b2l")
    os.makedirs(out)
    for nm in ("W4b2l_B", "W4b2l_G", "W4b2l_Z"):                              # the first attempt's records, as they stand in the archive
        json.dump(dict(all_pass=True, pass_=True, manifest=dict(source={}, inputs={}, git_head="x")), open(os.path.join(out, f"{nm}.json"), "w"))
    with pytest.raises(SystemExit, match="B has not passed"):
        l_.stage_G(out, src, log=quiet)


def test_T23_a_refused_stage_leaves_a_structured_attempt_record(monkeypatch, tmp_path, base_src):
    src = _copy(base_src, tmp_path)
    l_, out = _setup(monkeypatch, tmp_path, src)
    with pytest.raises(SystemExit, match="L refuses"):
        l_.run_stage("L", out, src, log=quiet)                              # G has not run: L refuses
    att = [f_ for f_ in os.listdir(out) if f_.startswith("W4b2l_L_attempt_")]
    assert len(att) == 1
    rec = json.load(open(os.path.join(out, att[0])))
    assert rec["outcome"] == "refused" and "refuses" in rec["error"] and rec["stage"] == "L"
