"""W4b-2h (prereg docs/plans/2026-10-30-W4b-2h-host-step-prereg.md, as amended §9-7): the runs' arguments (U1), the three states of a
registered comparison (U2), the candidate table (U3), the signed comparisons, the split, the rectangle and the carried sets (U4), the
events behind strict M43 on both members (U5), the order (U6), the power gate, `main` and the provenance (U7), the predictions (U8);
the landing diagnosis (U9, U10); the review integration (U11-U15: brackets behind a passing strict M43, both members' acceptance, complete
solver blocks and every tolerance, the exact one-iteration count and the full residual, the supplement's step attribution; U16: the stopping norms rebuilt from the meter).

Synthetic inputs, W4b-2j's synthetic dense series, and synthetic stage records; no ParFlow. Written before the code."""
import copy
import hashlib
import json
import os
import sys

import numpy as np
import pytest

import test_w4b2i as I
import test_w4b2j as JT
from test_w4b_extensions import _ladder                                  # noqa: E402

B_ = 0.01


def _h():
    _ladder()
    import w4b2h
    return w4b2h


def _item(arm, key, val, b=B_, W=0.0, comparable=True, why=None):
    qid, level, row, e = key
    return dict(id=qid, level=level, row=row, e=e, comparable=comparable, tau=0.09, b=b, W=W, values={arm: val},
                contrib={arm: dict(e=(None if val is None else abs(val - W)), why=why)})


def _items(arm, vals, **kw):
    return [_item(arm, k, x, **kw) for k, x in vals.items()]


def _acc(**over):
    h = _h()
    a = dict(ran=True, acceptance="accepted", reached_t_b=True, flagged=[], rung2_chunks=[], reads={str(e): None for e in h.ENDPOINTS})
    a.update(over)
    return a


KEYS = [("x", "total", None, "0.1"), ("y", "row", 0, "0.1"), ("y", "row", 1, "0.2")]


# ---- U1. the runs' arguments ----------------------------------------------------------------------------------------------------------
def test_U1_each_runs_arguments_are_Js_with_exactly_its_registered_settings(tmp_path, monkeypatch):
    h = _h()
    import w4b2j as j
    import w4b_ladder as w
    got = []

    def rec(*a, **k):
        got.append((a, k))
        raise RuntimeError("recorded, not run")
    monkeypatch.setattr(w, "run_coupled", rec)
    j._arm_run(str(tmp_path / "j"), "J", log=lambda *x: None)
    b_a, b_k = got[-1]
    orig = (j._arm_record, j.PREREG, dict(j.CHANGE))
    want = dict(H16=(1.0 / 128, 1.0 / 16, 40), H32=(1.0 / 128, 1.0 / 32, 40))
    runs = [(k, x) for k, x in want.items()] + [("K", (1.0 / 256, 1.0 / 32, 80)), ("K", (1.0 / 256, 1.0 / 64, 80)), ("K", (1.0 / 512, 1.0 / 32, 160))]
    for n_, (arm, st) in enumerate(runs):
        out = str(tmp_path / f"h{n_}")
        r_, wd = h._arm_run(out, arm, st, log=lambda *x: None)
        a_, k_ = got[-1]
        assert repr(a_[:3]) == repr(b_a[:3]) and os.path.basename(a_[3]) == arm and os.path.dirname(os.path.abspath(a_[3])) == os.path.abspath(out)
        ch = {"submodel_dt_frac", "host_max_step_frac", "network_substeps"}
        apart = {"log", "log_header", "wall_cap_s"} | ch
        js = lambda d: json.dumps({kk: vv for kk, vv in d.items() if kk not in apart}, sort_keys=True, default=repr)
        assert js(k_) == js(b_k) and set(k_) == set(b_k), arm
        assert (k_["submodel_dt_frac"], k_["host_max_step_frac"], k_["network_substeps"]) == st, arm
        assert type(k_["network_substeps"]) is int
        assert k_["network_record"] is True and k_["substep_record"] is True and k_["final_checkpoint"] is True
        assert k_["wall_cap_s"] == h.CAP_MIN[arm] * 60.0
        assert k_["log_header"]["prereg"] == h.PREREG and k_["log_header"]["arm"] == arm
        assert r_["arm"] == arm and r_["prereg"] == h.PREREG and r_["base"] == dict(prereg=j.PREREG, run="J") and r_["cap_min"] == h.CAP_MIN[arm]
        assert (r_["submodel_dt_frac"], r_["host_max_step_frac"], r_["network_substeps"]) == st
        assert r_["infeasible"] == "stalled: recorded, not run"
        assert (j._arm_record, j.PREREG, dict(j.CHANGE)) == orig, "W4b-2j's globals restored"
    assert h.CAP_MIN == dict(H16=120, H32=180, K=240)
    assert h.STAGE_JSON["H16"] == "W4b2h_H16" and h._m_key("K") == "W4b2h_M_K" and h.OUT.endswith("parflow-runs/w4b2h")


# ---- U2. the three states ------------------------------------------------------------------------------------------------------------
def test_U2_a_registered_comparison_is_pass_exceeds_or_incomplete():
    h = _h()
    s = h.SETTLED_FRAC * B_
    Y = _items("H16", {k: 0.0 for k in KEYS})
    X = _items("H32", {KEYS[0]: s, KEYS[1]: -s, KEYS[2]: 0.0})
    g = h.compare(X, _acc(), "H32", Y, _acc(), "H16", KEYS)
    assert g["state"] == "pass" and g["n"] == 3 and g["max_over_b"] == pytest.approx(1.0 / 3.0) and g["why"] == []
    assert [r["d"] for r in g["rows"]] == [s, -s, 0.0]                                    # signed, unrounded
    Xe = _items("H32", {KEYS[0]: float(np.nextafter(s, np.inf)), KEYS[1]: 0.0, KEYS[2]: 0.0})
    g = h.compare(Xe, _acc(), "H32", Y, _acc(), "H16", KEYS)
    assert g["state"] == "exceeds" and [tuple(x["key"]) for x in g["exceed"]] == [KEYS[0]]

    def bad(name):
        Xb, Yb, ax, ay, keys = copy.deepcopy(X), copy.deepcopy(Y), _acc(), _acc(), list(KEYS)
        if name == "missing key":
            Yb = Yb[:2]
        elif name == "duplicate key":
            Xb.append(copy.deepcopy(Xb[0]))
        elif name == "comparable set (one fewer)":
            Yb[1]["comparable"] = False
        elif name == "comparable set (one more)":
            Xb.append(_item("H32", ("z", "total", None, "0.1"), 0.0))
        elif name == "unread item":
            Xb[1]["contrib"]["H32"]["why"] = "cap"
        elif name == "NaN":
            Xb[1]["values"]["H32"] = float("nan")
        elif name == "b zero":
            Xb[0]["b"] = Yb[0]["b"] = 0.0
        elif name == "b unequal":
            Xb[0]["b"] = 2 * B_
        elif name == "endpoint not read":
            ax["reads"][str(h.ENDPOINTS[-1])] = "cap"
        elif name == "endpoint missing":
            ax["reads"].pop(str(h.ENDPOINTS[0]))
        elif name == "not accepted":
            ay["acceptance"] = "not accepted (A6)"
        elif name == "flags resolved":
            ay["acceptance"] = "accepted (flags resolved)"
        elif name == "flag":
            ax["flagged"] = [3]
        elif name == "rung 2":
            ay["rung2_chunks"] = [5]
        elif name == "t_b not reached":
            ax["reached_t_b"] = False
        elif name == "not run":
            ax["ran"] = False
        elif name == "no keys":
            keys = []
        return h.compare(Xb, ax, "H32", Yb, ay, "H16", keys)
    for name in ("missing key", "duplicate key", "comparable set (one fewer)", "comparable set (one more)", "unread item", "NaN", "b zero",
                 "b unequal", "endpoint not read", "endpoint missing", "not accepted", "flags resolved", "flag", "rung 2", "t_b not reached",
                 "not run", "no keys"):
        g = bad(name)
        assert g["state"] == "incomplete" and g["why"], name
    # an exceedance on the part read is reported, and the state stays incomplete
    Xp = [x for x in copy.deepcopy(Xe) if (x["id"], x["level"], x["row"], x["e"]) != KEYS[2]]
    g = h.compare(Xp, _acc(), "H32", Y, _acc(), "H16", KEYS)
    assert g["state"] == "incomplete" and len(g["exceed"]) == 1
    # complete runs
    assert h.run_complete(_acc())[0] is True
    assert h.run_complete(_acc(flagged=None))[0] is False


# ---- U3. the candidate table ---------------------------------------------------------------------------------------------------------
def test_U3_the_candidate_table_K_and_the_incomplete_row():
    h = _h()
    rows = {("pass", "pass"): ("H16", (1 / 128, 1 / 16, 40), (1 / 256, 1 / 32, 80)),
            ("exceeds", "pass"): ("H32", (1 / 128, 1 / 32, 40), (1 / 256, 1 / 64, 80)),
            ("pass", "exceeds"): ("J2", (1 / 256, 1 / 16, 80), (1 / 512, 1 / 32, 160))}
    for (host, rn), (C, cs, ks) in rows.items():
        c = h.candidate(host, rn)
        assert c["C"] == C and tuple(c["C_settings"]) == cs and tuple(c["K"]) == ks, (host, rn)
        assert c["provisional"] is True and "provisional" in c["reading"] and c["untested"]
        assert tuple(h.k_settings(h.SETTINGS_OF[C])) == ks and type(h.k_settings(h.SETTINGS_OF[C])[2]) is int
    assert "/16" in h.candidate("exceeds", "pass")["untested"] and "1/128" in h.candidate("pass", "exceeds")["untested"]
    c = h.candidate("exceeds", "exceeds")
    assert c["C"] is None and c["K"] is None and c["reading"] == "no candidate"
    for st in (("incomplete", "pass"), ("pass", "incomplete"), ("incomplete", "exceeds"), ("exceeds", "incomplete"), ("incomplete", "incomplete")):
        c = h.candidate(*st)
        assert c["C"] is None and c["K"] is None and c["reading"] == "incomplete (screen)", st
    with pytest.raises(ValueError):
        h.candidate("settled", "pass")
    assert h.SETTINGS_OF["J2"] == (1 / 256, 1 / 16, 80) and h.SETTINGS["H16"] == (1 / 128, 1 / 16, 40) and h.SETTINGS["H32"] == (1 / 128, 1 / 32, 40)


# ---- U4. the signed comparisons, the split, the rectangle, the carried sets ---------------------------------------------------------------
def test_U4_the_split_the_cancellation_the_rectangle_and_the_carried_keys():
    h = _h()
    b = B_
    K = [("a", "total", None, "0.1"), ("c", "total", None, "0.1"), ("d", "total", None, "0.1")]
    J = _items("J", {K[0]: 0.0, K[1]: 0.0, K[2]: 0.0})
    H16 = _items("H16", {K[0]: 0.5 * b, K[1]: 0.1 * b, K[2]: 0.0})
    J2 = _items("J2", {K[0]: 0.1 * b, K[1]: 0.2 * b, K[2]: 0.4 * b})
    sp = h.path_split(J, H16, J2, K, named=[K[0], K[2]])
    assert sp["n"] == 3 and sp["left_out"] == 0 and sp["max_residual"] <= 1e-15
    r = {tuple(x["key"]): x for x in sp["rows"]}
    assert r[K[0]]["d_h1"] == pytest.approx(0.5 * b) and r[K[0]]["d_rn"] == pytest.approx(-0.4 * b) and r[K[0]]["total"] == pytest.approx(0.1 * b)
    assert r[K[0]]["opposite"] and r[K[0]]["masked"]                                     # the joint 0.1 b hides a 0.5 b host part
    assert not r[K[1]]["opposite"] and not r[K[2]]["opposite"] and not r[K[2]]["masked"]   # same signs; a zero part has no sign
    assert sp["opposite"] == 1 and sp["masked"] == 1
    assert [tuple(x["key"]) for x in sp["named"]] == [K[0], K[2]]
    J2u = copy.deepcopy(J2)
    J2u[1]["contrib"]["J2"]["why"] = "cap"
    sp = h.path_split(J, H16, J2u, K)
    assert sp["n"] == 2 and sp["left_out"] == 1
    H32 = _items("H32", {K[0]: 0.6 * b, K[1]: 0.1 * b, K[2]: 0.0})
    KK = _items("K", {K[0]: 0.3 * b, K[1]: 0.15 * b, K[2]: 0.3 * b})
    rc = h.rectangle(KK, H32, J2, H16, K)
    r = {tuple(x["key"]): x for x in rc["rows"]}
    assert r[K[0]]["K_H32"] == pytest.approx(-0.3 * b) and r[K[0]]["K_J2"] == pytest.approx(0.2 * b)
    assert r[K[0]]["interaction"] == pytest.approx((0.3 - 0.6 - 0.1 + 0.5) * b)
    assert rc["n"] == 3 and rc["K_H32"]["n_over_third_b"] == 0 and rc["K_J2"]["max_over_b"] == pytest.approx(0.2)
    # the carried sets, exactly
    assert h.SETTLE8 == [("depth_mm", "row", k, "0.166656") for k in range(11, 19)]
    assert h.EXC22 == ([("depth_mm", "row", k, "0.166656") for k in range(19)] + [("depth_mm", "mean", None, "0.166656"),
                       ("iv_out", "total", None, "0.20831999999999998"), ("iv_net", "total", None, "0.20831999999999998")])
    assert h.NAMED_15 == [("E1_depletion", k) for k in range(3)] + [("E2_depletion", k) for k in range(12)]
    cv = h.carried(H16, "H16", [K[0], ("zz", "total", None, "0.1")])
    assert cv[0]["read"] and cv[0]["value"] == pytest.approx(0.5 * b) and cv[0]["e_over_b"] == pytest.approx(0.5)
    assert cv[1]["read"] is False and cv[1]["why"] == "absent"


# ---- U5. the events behind strict M43 on both members --------------------------------------------------------------------------------
def _Eq():
    return dict(items=[dict(id=f"{ev}_{kind}", row=r_, e=None, tau=0.03) for ev in ("E1", "E2") for kind in ("onset", "depletion")
                       for r_ in range(JT.N_SEG)] + [dict(id=f"{ev}_onset_{nm}", row=None, e=None, tau=0.03) for ev in ("E1", "E2")
                                                     for nm in ("first", "median")])


def _ev(**over):
    h = _h()
    out = []
    for n_ in range(80):
        nm = h.NAMED_15[n_] if n_ < 15 else ("E1_onset", n_)
        y = dict(id=nm[0], row=nm[1], kind="both observed", read=True, state_differs=False, located=h.W_IN)
        out.append(y)
    for k, x in over.items():
        out[int(k[1:])].update(x)
    return dict(status="read", events=out)


def test_U5_located_events_need_strict_M43_on_both_members_and_report_all_80_records(tmp_path):
    h, j, a = _h(), JT._j(), JT._a()
    tc, thr = JT._grid(), (1.0, 2.0)
    rows = lambda f: (lambda x: (f(x) * 5)[:JT.N_SEG])
    mtb, mVb, offb = JT._m43_of(tc, 20, rows(JT._fn()))
    mta, mVa, offa = JT._m43_of(tc, 40, rows(JT._fn(shift=0.0007)))
    tb, Vb = j.dense_series(tc, offb, mtb, mVb)
    ta, Va = j.dense_series(tc, offa, mta, mVa)
    locB, locA = dict(br=a.bracket(tb, Vb, thr), t=tb), dict(br=a.bracket(ta, Va, thr), t=ta)
    ev = h.events_between(locB, True, locA, True, _Eq(), None, "H16")
    assert ev["status"] == "read" and len(ev["events"]) == 80
    st = h.event_status(ev)
    assert st["status"] == "read" and st["n"] == 80 and st["n_not_read"] == 0 and st["named"]["n"] == 15
    for okB, okA in ((False, True), (True, False), (False, False)):
        g = h.events_between(None, okB, None, okA, _Eq(), None, "H16")             # no series is touched behind a failed check
        assert g["status"] == "not read (M43)" and g["events"] == [] and g["m43"] == dict(base=okB, arm=okA)
        s = h.event_status(g)
        assert s["status"] == "not read (M43)" and s["all_ok"] is False and s["complete"] is False
    # the strict check on a directory's coupled.npz
    Vs = np.array([rows(JT._fn())(x) for x in tc], float)
    d = tmp_path / "run"
    os.makedirs(d)
    np.savez(d / "coupled.npz", times=tc, V_seg=Vs, m43_t=mtb, m43_V=mVb, m43_off=offb)
    assert h.m43_dir(str(d), 20)["pass_"] is True
    assert h.m43_dir(str(d), 40)["pass_"] is False                                   # the wrong substeps
    mVx = mVb.copy()
    mVx[offb[2] + 3, 1] += 1e-3
    np.savez(d / "coupled.npz", times=tc, V_seg=Vs, m43_t=mtb, m43_V=mVx, m43_off=offb)
    assert h.m43_dir(str(d), 20)["pass_"] is True                                    # an interior sample may move; the path stays valid
    mtx = mtb.copy()
    mtx[offb[2] + 3] = mtx[offb[2] + 4]
    np.savez(d / "coupled.npz", times=tc, V_seg=Vs, m43_t=mtx, m43_V=mVb, m43_off=offb)
    assert h.m43_dir(str(d), 20)["pass_"] is False                                   # a step out of order
    assert h.m43_dir(str(tmp_path / "none"), 20) == dict(present=False, pass_=False, why="no coupled.npz")
    # the ordinary-budget status: all 80 read, no changed censoring, every pair within, the 15 named within
    st = h.event_status(_ev())
    assert st["all_ok"] is True and st["complete"] is True and st["named"] == dict(n=15, within=15)
    assert st["n_bad"] == 0
    for over in (dict(e3=dict(state_differs=True)), dict(e20=dict(located="unresolved (localization)")),
                 dict(e5=dict(kind="neither observed", located=None))):                 # a named depletion no longer a pair
        s = h.event_status(_ev(**over))
        assert s["all_ok"] is False and s["n_bad"] == 1 and s["complete"] is True, over
    s = h.event_status(_ev(e30=dict(read=False, located=None)))
    assert s["complete"] is False and s["n_not_read"] == 1 and s["n_bad"] == 0
    s = h.event_status(dict(status="read", events=_ev()["events"][:79]))
    assert s["complete"] is False                                                      # not all 80 records


# ---- U6. the order ---------------------------------------------------------------------------------------------------------------------
def _ac(monkeypatch, h):
    monkeypatch.setattr(h, "power", lambda: dict(source="AC", text="Now drawing from 'AC Power'", at="t"))


def _launch(calls):
    def f(out, arm, settings, log=print):
        calls.append((arm, tuple(settings)))
        raise RuntimeError("launched")
    return f


def _E1(C):
    h = _h()
    c = h.candidate(*{None: ("exceeds", "exceeds"), "H16": ("pass", "pass"), "H32": ("exceeds", "pass"), "J2": ("pass", "exceeds"),
                      "incomplete": ("incomplete", "pass")}[C])
    return dict(candidate=c, package=dict(lines=dict(H16="within budget", candidate=c["reading"])))


def test_U6_the_order_no_K_without_E1s_candidate_one_K_and_the_meters_first(tmp_path, monkeypatch):
    h = _h()
    _ac(monkeypatch, h)
    calls = []
    monkeypatch.setattr(h, "_arm_run", _launch(calls))
    out = str(tmp_path / "o")
    os.makedirs(out)
    for arm in ("H16", "H32", "K"):
        with pytest.raises(SystemExit, match="B"):
            h.stage_run(out, arm, log=lambda m: None)
    I._jw(out, "W4b2h_B", dict(all_pass=True))
    for arm in ("H16", "H32"):
        with pytest.raises(RuntimeError, match="launched"):
            h.stage_run(out, arm, log=lambda m: None)
    assert calls == [("H16", h.SETTINGS["H16"]), ("H32", h.SETTINGS["H32"])]
    with pytest.raises(SystemExit, match="E1"):
        h.stage_run(out, "K", log=lambda m: None)
    for C in (None, "incomplete"):
        I._jw(out, "W4b2h_E1", _E1(C))
        with pytest.raises(SystemExit, match="candidate"):
            h.stage_run(out, "K", log=lambda m: None)
    for C, ks in (("H16", (1 / 256, 1 / 32, 80)), ("H32", (1 / 256, 1 / 64, 80)), ("J2", (1 / 512, 1 / 32, 160))):
        I._jw(out, "W4b2h_E1", _E1(C))
        with pytest.raises(RuntimeError, match="launched"):
            h.stage_run(out, "K", log=lambda m: None)
        assert calls[-1] == ("K", ks)
    E = _E1("H32")
    E["candidate"]["K"] = [1 / 256, 1 / 32, 80]                                        # not the table's K for H32
    I._jw(out, "W4b2h_E1", E)
    with pytest.raises(SystemExit, match="table"):
        h.stage_run(out, "K", log=lambda m: None)
    I._jw(out, "W4b2h_E1", _E1("H16"))
    I._jw(out, "W4b2h_K", dict(reached=[]))
    with pytest.raises(SystemExit, match="exists"):                                     # at most one K
        h.stage_run(out, "K", log=lambda m: None)
    # E1 needs both runs and their meters
    o2 = str(tmp_path / "o2")
    I._jw(o2, "W4b2h_B", dict(all_pass=True))
    with pytest.raises(SystemExit, match="H16 has not run"):
        h.stage_E1(o2, log=lambda m: None)
    I._jw(o2, "W4b2h_H16", dict(reached=[0.083328]))
    I._jw(o2, "W4b2h_H32", dict(reached=[]))
    with pytest.raises(SystemExit, match="meter"):
        h.stage_E1(o2, log=lambda m: None)
    # E: no candidate -> written without K; a candidate -> K and its meter first
    o3 = str(tmp_path / "o3")
    I._jw(o3, "W4b2h_E1", _E1(None))
    h.stage_E(o3, log=lambda m: None)
    E = json.load(open(os.path.join(o3, "W4b2h_E.json")))
    assert E["package"]["lines"]["K"] == "not run" and E["package"]["lines"]["confirmation"] == "no candidate"
    o4 = str(tmp_path / "o4")
    I._jw(o4, "W4b2h_E1", _E1("H16"))
    with pytest.raises(SystemExit, match="K has not run"):
        h.stage_E(o4, log=lambda m: None)
    I._jw(o4, "W4b2h_K", dict(reached=[0.083328]))
    with pytest.raises(SystemExit, match="meter"):
        h.stage_E(o4, log=lambda m: None)
    with pytest.raises(SystemExit, match="E1"):
        h.stage_E(str(tmp_path / "o5"), log=lambda m: None)
    # the meter needs B and the run
    o6 = str(tmp_path / "o6")
    I._jw(o6, "W4b2h_B", dict(all_pass=True))
    with pytest.raises(SystemExit, match="has not run"):
        h.stage_M(o6, "H16", log=lambda m: None)


# ---- U7. the power gate, main and the provenance -----------------------------------------------------------------------------------------
def test_U7_every_launch_refuses_battery_without_a_deviation_main_forwards_it_and_provenance_is_recorded(tmp_path, monkeypatch):
    h = _h()
    monkeypatch.setattr(h, "power", lambda: dict(source="battery", text="Now drawing from 'Battery Power'", at="t"))
    calls = []
    monkeypatch.setattr(h, "_arm_run", _launch(calls))
    out = str(tmp_path / "o")
    I._jw(out, "W4b2h_B", dict(all_pass=True))
    I._jw(out, "W4b2h_E1", _E1("H16"))
    with pytest.raises(SystemExit, match="AC"):
        h.stage_B(str(tmp_path / "b"), log=lambda m: None)
    assert not os.path.exists(os.path.join(str(tmp_path / "b"), "W4b2h_B.json"))
    for arm in ("H16", "H32", "K"):
        with pytest.raises(SystemExit, match="AC"):
            h.stage_run(out, arm, log=lambda m: None)
        with pytest.raises(RuntimeError, match="launched"):
            h.stage_run(out, arm, log=lambda m: None, deviation="8-1")
    assert [x[0] for x in calls] == ["H16", "H32", "K"]
    om = str(tmp_path / "om")
    I._jw(om, "W4b2h_B", dict(all_pass=True))
    I._jw(om, "W4b2h_H16", dict(reached=[]))
    with pytest.raises(SystemExit, match="AC"):
        h.stage_M(om, "H16", log=lambda m: None)
    h.stage_M(om, "H16", log=lambda m: None, deviation="8-1")
    M = json.load(open(os.path.join(om, "W4b2h_M_H16.json")))
    assert M["power"]["deviation"] == "8-1" and M["not_read"] and M["provenance"]["git_head"]
    # the provenance
    pf = tmp_path / "pf" / "bin"
    os.makedirs(pf)
    (pf / "parflow").write_bytes(b"not a solver")
    monkeypatch.setenv("PARFLOW_DIR", str(tmp_path / "pf"))
    monkeypatch.setenv("OMP_NUM_THREADS", "1")
    p = h.provenance()
    assert p["parflow_sha256"] == hashlib.sha256(b"not a solver").hexdigest() and p["parflow"].endswith("bin/parflow")
    assert len(p["git_head"]) == 40 and isinstance(p["run_path_status"], list) and p["numpy"] == np.__version__
    assert p["threads"]["OMP_NUM_THREADS"] == "1" and p["python"]
    # the run records its power, deviation and provenance
    monkeypatch.setattr(h, "power", lambda: dict(source="AC", text="Now drawing from 'AC Power'", at="t"))
    monkeypatch.setattr(h, "_arm_run", lambda o, arm, st, log=print: (dict(arm=arm, prereg=h.PREREG), os.path.join(o, arm)))
    monkeypatch.setattr(h, "_finish", lambda rec, wd, log=print: None)
    o2 = str(tmp_path / "o2")
    I._jw(o2, "W4b2h_B", dict(all_pass=True))
    h.stage_run(o2, "H16", log=lambda m: None)
    X = json.load(open(os.path.join(o2, "W4b2h_H16.json")))
    assert X["power"]["source"] == "AC" and X["power_end"] and X["provenance"]["parflow_sha256"] == p["parflow_sha256"]
    # main forwards the deviation (last: it replaces the stages)
    seen = []
    for stage, fn in (("B", "stage_B"), ("H16", "stage_run"), ("H32", "stage_run"), ("K", "stage_run"), ("M", "stage_M")):
        monkeypatch.setattr(h, fn, lambda *a, deviation=None, **k: seen.append(deviation))
        argv = ["w4b2h.py", "--stage", stage, "--out", str(tmp_path / "m"), "--battery-deviation", f"d-{stage}"] + (["--arm", "H16"] if stage == "M" else [])
        monkeypatch.setattr(sys, "argv", argv)
        h.main()
    assert seen == ["d-B", "d-H16", "d-H32", "d-K", "d-M"]


# ---- U8. the predictions -----------------------------------------------------------------------------------------------------------------
def _facts(**over):
    f = dict(complete=True, why=[], reached_t_b=True, M40=True, M43=True, M43_chunks=80, accepted_steps=None, obs_complete=True, n_beyond_b=0,
             events=dict(status="read", complete=True, all_ok=True, n_bad=0))
    f.update(over)
    return f


def _E1s(host="pass", rn="pass", h16=None, h32=None, named=None):
    h = _h()
    named = named if named is not None else [dict(key=list(k), read=True, d_rn=0.1 * B_, b=B_) for k in h.SETTLE8]
    return dict(parts=dict(H16=dict(facts=h16 or _facts(accepted_steps=1360)), H32=dict(facts=h32 or _facts(accepted_steps=2737, n_beyond_b=2))),
                screens=dict(host=dict(state=host), rn=dict(state=rn)), candidate=h.candidate(host, rn), split=dict(named=named))


def test_U8_the_predictions_score_only_on_complete_evidence():
    h = _h()
    B = dict(all_pass=True)
    P = h.score_predictions(B, _E1s(), dict(confirmation=dict(state="pass")))
    assert all(P[k]["hit"] is True for k in ("P1", "P2", "P3", "P4", "P5", "P6", "P7", "P8", "P9")), P
    # P2, P3: per run
    assert h.score_predictions(B, _E1s(h16=_facts(accepted_steps=1360, M43_chunks=79)), None)["P2"]["hit"] is False
    assert h.score_predictions(B, _E1s(h32=_facts(accepted_steps=2738, n_beyond_b=1)), None)["P3"]["hit"] is False
    assert h.score_predictions(B, _E1s(h32=_facts(accepted_steps=2000, reached_t_b=False, complete=False, why=["cap"])), None)["P3"]["hit"] is None
    # P4: H16 incomplete or a row unread -> not scoreable; one row above b/6 -> miss
    assert h.score_predictions(B, _E1s(h16=_facts(complete=False, why=["flag"], accepted_steps=1360)), None)["P4"]["hit"] is None
    nm = [dict(key=list(k), read=True, d_rn=0.1 * B_, b=B_) for k in h.SETTLE8]
    nm[3]["read"] = False
    assert h.score_predictions(B, _E1s(named=nm), None)["P4"]["hit"] is None
    nm = [dict(key=list(k), read=True, d_rn=0.1 * B_, b=B_) for k in h.SETTLE8]
    nm[5]["d_rn"] = -0.2 * B_
    assert h.score_predictions(B, _E1s(named=nm), None)["P4"]["hit"] is False
    # P5, P6 on the states
    for st, hit in (("pass", True), ("exceeds", False), ("incomplete", None)):
        P = h.score_predictions(B, _E1s(rn=st, host=st), None)
        assert P["P5"]["hit"] is hit and P["P6"]["hit"] is hit, st
    # P7
    assert h.score_predictions(B, _E1s(), dict(confirmation=dict(state="exceeds")))["P7"]["hit"] is False
    assert h.score_predictions(B, _E1s(), dict(confirmation=dict(state="incomplete")))["P7"]["hit"] is None
    assert h.score_predictions(B, _E1s(), None)["P7"]["hit"] is None
    assert h.score_predictions(B, _E1s(host="exceeds"), None)["P7"]["hit"] is False             # C = H32
    assert h.score_predictions(B, _E1s(host="incomplete"), None)["P7"]["hit"] is None
    # P8: H32's OBS beyond b, only on complete coverage
    assert h.score_predictions(B, _E1s(h32=_facts(accepted_steps=2737, n_beyond_b=0)), None)["P8"]["hit"] is False
    assert h.score_predictions(B, _E1s(h32=_facts(accepted_steps=2737, n_beyond_b=3, obs_complete=False)), None)["P8"]["hit"] is None
    assert h.score_predictions(B, _E1s(h32=_facts(accepted_steps=2737, n_beyond_b=3, complete=False, why=["rung"])), None)["P8"]["hit"] is None
    # P9: a miss is a miss; unread events are not scoreable
    bad = _facts(accepted_steps=1360, events=dict(status="read", complete=True, all_ok=False, n_bad=1))
    unread = _facts(accepted_steps=2737, n_beyond_b=1, events=dict(status="not read (M43)", complete=False, all_ok=False, n_bad=0))
    assert h.score_predictions(B, _E1s(h16=bad), None)["P9"]["hit"] is False
    assert h.score_predictions(B, _E1s(h32=unread), None)["P9"]["hit"] is None
    assert h.score_predictions(B, _E1s(h16=bad, h32=unread), None)["P9"]["hit"] is False
    part = _facts(accepted_steps=1360, events=dict(status="read", complete=False, all_ok=False, n_bad=1))   # a read pair outside: a miss
    assert h.score_predictions(B, _E1s(h16=part), None)["P9"]["hit"] is False
    part = _facts(accepted_steps=1360, events=dict(status="read", complete=False, all_ok=False, n_bad=0))
    assert h.score_predictions(B, _E1s(h16=part), None)["P9"]["hit"] is None
    # no E1: only P1 scores
    P = h.score_predictions(B, None, None)
    assert P["P1"]["hit"] is True and all(P[f"P{n}"]["hit"] is None for n in range(2, 10))


# ==== the landing diagnosis (post hoc, archive only, gating nothing): U9 ===================================================================
def test_U9_the_host_balance_by_chunk_and_the_signed_descriptive_difference():
    h = _h()
    nat = lambda s, n: dict(steps=s, nni_total=n, nni_max=(1 if n == s else 2))
    rows = [dict(resid=1e-6, native=nat(10, 25)), dict(resid=-4e-5, native=nat(20, 20)), dict(resid=-2e-5, native=nat(20, 20)),
            dict(resid=3e-6, native=nat(10, 12))]
    t = np.array([0.0, 0.1, 0.2, 0.3, 0.4])
    g = h.host_balance(rows, t, ends=(0.2, 0.4))
    assert g["chunks"] == 4 and g["steps"] == 60 and g["nni"] == 77 and g["nni_per_step"] == pytest.approx(77 / 60)
    assert g["one_iteration_chunks"] == [1, 2] and g["n_one_iteration"] == 2
    assert g["resid_total_L"] == pytest.approx(-0.056) and g["resid_one_iteration_L"] == pytest.approx(-0.06) and g["resid_other_L"] == pytest.approx(0.004)
    assert g["n_over_10mL"] == 2                                                        # |r| > 1e-5 m^3
    assert g["cum_L"] == {"0.2": pytest.approx(-0.039), "0.4": pytest.approx(-0.056)}
    # the signed difference without a state (an unaccepted run's values; descriptive only)
    X = _items("H32", {KEYS[0]: 0.5 * B_, KEYS[1]: -0.1 * B_, KEYS[2]: 0.0})
    Y = _items("H16", {k: 0.0 for k in KEYS})
    d = h.signed(X, "H32", Y, "H16", KEYS)
    assert d["n"] == 3 and d["d"]["max_over_b"] == pytest.approx(0.5) and d["d"]["n_over_third_b"] == 1 and "state" not in d
    assert [r_["d"] for r_ in d["rows"]] == [0.5 * B_, -0.1 * B_, 0.0]


def test_U10_the_nonlinear_solver_log_per_step():
    h = _h()
    txt = """
KINSOL starting step for time 0.000108
fnormtol  used:        1e-08
KINSolInit nni=    0  fnorm=      2.5e-05  nfe=     1
KINSol nni=    1 fnorm=       1.2e-07 nfe=     2
KINSol return value 1
KINSOL starting step for time 0.000216
KINSolInit nni=    0  fnorm=      5e-05  nfe=     1
KINSol nni=    1 fnorm=       3e-08 nfe=     2
KINSol nni=    2 fnorm=       1e-10 nfe=     3
KINSol return value 1
"""
    st = h.kinsol_steps(txt)
    assert st == [dict(initial=2.5e-05, final=1.2e-07, nni=1), dict(initial=5e-05, final=1e-10, nni=2)]
    g = h.kinsol_summary(st)
    assert g["steps"] == 2 and g["one_iteration"] == 1 and g["final_sum"] == pytest.approx(1.201e-07)
    assert g["final_median_one"] == pytest.approx(1.2e-07) and g["final_median_more"] == pytest.approx(1e-10)
    assert h.kinsol_steps("") == [] and h.kinsol_summary([])["steps"] == 0


# ---- the review integration (Codex's landed review, 2026-11-02; written before the code) ----------------------------------------------
def _locs():
    j, a = JT._j(), JT._a()
    tc, thr = JT._grid(), (1.0, 2.0)
    rows = lambda f: (lambda x: (f(x) * 5)[:JT.N_SEG])
    out = []
    for n, f in ((20, JT._fn()), (40, JT._fn(shift=0.0007))):
        mt, mV, off = JT._m43_of(tc, n, rows(f))
        t, V = j.dense_series(tc, off, mt, mV)
        out.append(dict(br=a.bracket(t, V, thr), t=t))
    return out


def test_U11_brackets_are_built_only_behind_a_passing_strict_M43(monkeypatch):
    """Review §8 (1): `_located` checked `present`, so a present but failed path was consumed."""
    h = _h()
    calls = []
    monkeypatch.setattr(h.j, "_located_run", lambda d, arm, thr: calls.append(arm) or dict(arm=arm))
    assert h._located("d", "H16", (1.0, 2.0), dict(present=True, pass_=False)) is None
    assert h._located("d", "H16", (1.0, 2.0), dict(present=False, pass_=False)) is None
    assert h._located("d", "H16", (1.0, 2.0), None) is None
    assert calls == []                                                                 # nothing touched behind a failed check
    assert h._located("d", "H16", (1.0, 2.0), dict(present=True, pass_=True)) == dict(arm="H16") and calls == ["H16"]


def test_U12_a_pair_of_events_is_read_only_when_both_members_are_accepted():
    """Review §8 (2): the b/3 comparisons carried only the second member's read status."""
    h = _h()
    locB, locA = _locs()
    ev = h.events_between(locB, True, locA, True, _Eq(), None, "J2", read_base=None)
    assert ev["status"] == "read" and len(ev["events"]) == 80
    g = h.events_between(locB, True, locA, True, _Eq(), None, "J2", read_base="not accepted")
    assert g["status"] == "not read (acceptance)" and g["events"] == [] and g["read_base"] == "not accepted"
    assert h.event_status(g)["complete"] is False and h.events_desc(g)["status"] == "not read (acceptance)"
    assert h.events_between(None, False, None, True, _Eq(), None, "J2", read_base="not accepted")["status"] == "not read (M43)"
    # the stage's two b/3 comparisons: H16 is the base of both
    P = lambda r16, r32: dict(H16=dict(m43=dict(pass_=True), loc=locB, read_tb=r16), H32=dict(m43=dict(pass_=True), loc=locA, read_tb=r32))
    e = h.events_b3(P(None, None), locA, True, None, _Eq())
    assert e["H32_H16"]["status"] == "read" and e["J2_H16"]["status"] == "read"
    e = h.events_b3(P("not accepted", None), locA, True, None, _Eq())
    assert e["H32_H16"]["status"] == "not read (acceptance)" and e["J2_H16"]["status"] == "not read (acceptance)"
    e = h.events_b3(P(None, "not accepted"), locA, True, None, _Eq())
    assert e["J2_H16"]["status"] == "read" and e["H32_H16"]["status"] == "read"           # the arm's status: its events unread
    assert not any(y["read"] for y in e["H32_H16"]["events"])


def test_U13_the_solver_log_requires_complete_successful_blocks_and_every_tolerance():
    """Review §8: `kinsol_steps` took any block; `stage_kinsol` read `fnormtol` from the first chunk only."""
    h = _h()
    ok = "KINSOL starting step for time 0.1\nfnormtol  used:        1e-08\nKINSolInit nni=    0  fnorm=      2e-05  nfe=     1\n" \
         "KINSol nni=    1 fnorm=       3e-09 nfe=     2\nKINSol return value 1\n---KINSOL_SUCCESS\n"
    zero = "KINSOL starting step for time 0.2\nfnormtol  used:        1e-08\nKINSolInit nni=    0  fnorm=      4e-09  nfe=     1\n" \
           "Nonlin. Its.:               0                 3\n"
    assert h.kinsol_steps(ok + zero) == [dict(initial=2e-05, final=3e-09, nni=1), dict(initial=4e-09, final=4e-09, nni=0)]
    cut = "KINSOL starting step for time 0.3\nfnormtol  used:        1e-08\nKINSolInit nni=    0  fnorm=      2e-05  nfe=     1\n" \
          "KINSol nni=    1 fnorm=       3e-07 nfe=     2\n"
    with pytest.raises(ValueError, match="incomplete"):
        h.kinsol_steps(ok + cut)
    with pytest.raises(ValueError, match="returned -6"):
        h.kinsol_steps(ok.replace("return value 1", "return value -6"))
    t = h.kinsol_tols(ok + zero.replace("fnormtol  used:        1e-08\n", "") + ok.replace("1e-08", "1e-09"))
    assert t == dict(values=[1e-09, 1e-08], missing=1)


def test_U14_the_host_balance_counts_one_iteration_steps_exactly_and_carries_the_full_residual():
    """Review §2, §8: the full residual (with specific storage) beside `resid`; a chunk of 0- and 2-iteration steps is not one-iteration."""
    h = _h()
    rows = [dict(resid=1e-6, dS_ss=2e-6, resid_ss=-1e-6, native=dict(steps=4, nni_total=4, nni_max=2)),      # 0, 2, 1, 1
            dict(resid=-4e-5, dS_ss=1e-6, resid_ss=-4.1e-5, native=dict(steps=3, nni_total=3, nni_max=1))]
    g = h.host_balance(rows, np.array([0.0, 0.1, 0.2]), ends=(0.1, 0.2))
    assert g["one_iteration_chunks"] == [1] and g["n_one_iteration"] == 1
    assert g["resid_total_L"] == pytest.approx(-0.039) and g["dS_ss_total_L"] == pytest.approx(0.003)
    assert g["resid_ss_total_L"] == pytest.approx(-0.042) and g["resid_ss_one_iteration_L"] == pytest.approx(-0.041)
    assert g["cum_ss_L"] == {"0.1": pytest.approx(-0.001), "0.2": pytest.approx(-0.042)}
    g = h.host_balance([dict(resid=1e-6, native=dict(steps=2, nni_total=2, nni_max=1))], np.array([0.0, 0.1]), ends=(0.1,))
    assert g["resid_ss_total_L"] is None and g["dS_ss_total_L"] is None and g["cum_ss_L"] is None


def test_U15_the_review_supplement_step_attribution_reconciliation_and_ranks():
    """Review §2, §3: the meter's per-step closure matched to the solver's per-step iterations (the host balance is -c); the full residual
    against A6 by endpoint; the chunk groups and a rank correlation."""
    h = _h()
    nni, t = [1, 2, 1, 3], [0.1, 0.2, 0.3, 0.4]
    c = [2e-6, -1e-7, 3e-6, 1e-7]
    s = h.step_localise(nni, t, [0.1, 0.2, 0.3, 0.4 + 4e-7], c)
    assert s["ok"] is True and s["n"] == 4 and s["n_one"] == 2
    assert s["balance_one_L"] == pytest.approx(-0.005) and s["balance_other_L"] == pytest.approx(0.0)
    assert h.step_localise(nni, t, t[:3], c[:3])["ok"] is False
    bad = h.step_localise(nni, t, [0.1, 0.2, 0.31, 0.4], c)
    assert bad["ok"] is False and "times" in bad["why"]
    rows = [dict(resid=1e-6, dS_ss=2e-6, resid_ss=-1e-6), dict(resid=-4e-5, dS_ss=1e-6, resid_ss=-4.1e-5)]
    r_ = h.reconcile(rows, np.array([0.0, 0.1, 0.2]), {"0.1": -1e-6, "0.2": -4.2e-5}, ends=(0.1, 0.2))
    assert r_["resid_L"] == pytest.approx(-0.039) and r_["dS_ss_L"] == pytest.approx(0.003) and r_["resid_ss_L"] == pytest.approx(-0.042)
    assert r_["max_abs_vs_A6_m3"] == pytest.approx(0.0, abs=1e-18)
    assert r_["by_endpoint"]["0.2"] == dict(cum_resid_ss_L=pytest.approx(-0.042), A6_L=pytest.approx(-0.042), diff_m3=pytest.approx(0.0, abs=1e-18))
    assert h.reconcile(rows, np.array([0.0, 0.1, 0.2]), None, ends=(0.1, 0.2))["by_endpoint"]["0.1"]["A6_L"] is None
    assert h.spearman([1, 2, 3, 4], [10, 20, 30, 40]) == pytest.approx(1.0)
    assert h.spearman([1, 2, 2, 3], [3, 2, 2, 1]) == pytest.approx(-1.0)                # ties take their average rank
    g = h.chunk_groups([1.0, 0.95, 0.4, 0.6], [-2e-3, -1e-3, -1e-5, 5e-6])
    assert g["hi"] == dict(n=2, L=pytest.approx(-3.0)) and g["lo"] == dict(n=1, L=pytest.approx(-0.01))
    assert g["spearman"] == pytest.approx(h.spearman([1.0, 0.95, 0.4, 0.6], [-2e-3, -1e-3, -1e-5, 5e-6]))


def test_U16_the_stopping_norms_rebuilt_from_the_meters_cell_closure():
    """Review §3: ParFlow prints the L2 norm of its residual and stops on the maximum norm (the scaling vector is ones). The meter's cell
    closure is that residual: its L2 norm reproduces the printed final fnorm, and its maximum norm is what the stopping test compares."""
    h = _h()
    cs = [np.array([3e-9, -4e-9, 0.0]), np.array([[6e-9, 8e-9], [0.0, 0.0]]), np.array([1.2e-8, 0.0])]
    printed = [5e-9, 1e-8, 1.2e-8]
    g = h.norm_check(cs, printed, 1e-8)
    assert g["n"] == 3 and g["max_rel_l2"] == pytest.approx(0.0, abs=1e-12)
    assert g["n_over_tol"] == 1 and g["max_inf_over_tol"] == pytest.approx(1.2)
    assert g["sum_L"] == pytest.approx((3e-9 - 4e-9 + 14e-9 + 12e-9) / 1e-3)
    g = h.norm_check(cs[:2], [5e-9, 2e-8], 1e-8)
    assert g["max_rel_l2"] == pytest.approx(0.5) and g["n_over_tol"] == 0
    with pytest.raises(ValueError):
        h.norm_check(cs, printed[:2], 1e-8)
