"""W4b-2j (prereg docs/plans/2026-10-30-W4b-2j-joint-inner-arm-prereg.md §2.4): M43 the network's within-chunk storage record (U1,
U2), the located events (U3, U4), the runs' arguments (U5), W'''s identity comparator (U6) and complete gate at every consumer (U7),
the interaction, J2's trigger and 'settled at J' (U8), the power gate at every launch (U9).

Synthetic inputs, W4b-2t's and W4b-2i's mocks, and synthetic archives; no ParFlow. Written before the code."""
import json
import os

import numpy as np
import pytest

import test_w4b2t as U
import test_w4b2w as T
import test_w4b2i as I
from test_w4b_extensions import _ladder                                  # noqa: E402

N_SEG = 19


def _j():
    _ladder()
    import w4b2j
    return w4b2j


def _a():
    _ladder()
    import w4b2a
    return w4b2a


# ---- U1. M43 off and on: bit-identical on W4b-2t's mock ----------------------------------------------------------------------------
def _run_t(rec=None, n=3, mk=None, **run_kw):
    kw = {} if rec is None else dict(network_record=rec)
    with I._coupler_kw(**kw):
        c, net = (mk or U._mk)()
    cks = {}
    res = c.run(t_end=n * T.DT, rain=lambda t: 0.0, V0=net.V_max() * U.F0, on_chunk_start=lambda k, ck: cks.__setitem__(k, ck), **run_kw)
    return dict(c=c, net=net, res=res, cks=cks, recs=json.loads(json.dumps(c.fb_iterates)))


def _paths_match(z, res, substeps):
    """Every booked chunk's recorded path: first sample = the booked V at its start, last = at its end (bit for bit), its time span
    the booked chunk, substeps + 1 samples."""
    off, t = z["m43_off"], np.asarray(res.times, float)
    n = len(t) - 1
    assert len(off) == n + 1 and off[0] == 0 and off[-1] == len(z["m43_t"]) == z["m43_V"].shape[0]
    for k in range(n):
        s, e = int(off[k]), int(off[k + 1])
        assert e - s == substeps + 1, k
        assert z["m43_V"][s].tobytes() == np.asarray(res.V_seg[k], float).tobytes(), k
        assert z["m43_V"][e - 1].tobytes() == np.asarray(res.V_seg[k + 1], float).tobytes(), k
        assert z["m43_t"][s] == t[k] and abs(z["m43_t"][e - 1] - t[k + 1]) <= 1e-12, k


@pytest.fixture(scope="module")
def m43t():
    _j()
    return dict(none=_run_t(None), off=_run_t(False), on=_run_t(True))


def test_U1_M43_off_and_on_are_bit_identical_and_the_path_ends_are_the_booked_storage(m43t):
    a = m43t["none"]
    for key in ("off", "on"):
        b = m43t[key]
        assert I._res_equal(a["res"], b["res"]) == [], key
        assert json.dumps(a["recs"], sort_keys=True) == json.dumps(b["recs"], sort_keys=True), key
        assert sorted(a["cks"]) == sorted(b["cks"]) and all(I._deq(a["cks"][k], b["cks"][k]) for k in a["cks"]), key
        assert I._deq(I._final_states(a["c"]), I._final_states(b["c"])), key
    assert m43t["none"]["c"].m43_arrays() is None and m43t["off"]["c"].m43_arrays() is None
    c, res = m43t["on"]["c"], m43t["on"]["res"]
    z = c.m43_arrays()
    assert sorted(z) == ["m43_V", "m43_off", "m43_t"]
    assert z["m43_t"].dtype == np.float64 and z["m43_V"].dtype == np.float64 and z["m43_V"].shape[1] == N_SEG
    _paths_match(z, res, c.substeps)
    j = _j()
    g = j.m43_check(dict(times=res.times, V_seg=res.V_seg, **z), c.substeps)
    assert g["pass_"] and g["chunks"] == len(res.times) - 1 and g["n_extra"] == 0
    for ck in m43t["on"]["cks"].values():                                            # kept out of the checkpoints
        assert not any(str(k).startswith("m43") or str(k) == "_m43" for k in ck)
    # the check fails on a perturbed sample, a short chunk, a wrong end time
    for what in ("V", "t", "off"):
        y = {k: np.array(x, copy=True) for k, x in z.items()}
        if what == "V":
            y["m43_V"][int(y["m43_off"][1]) - 1, 3] = np.nextafter(y["m43_V"][int(y["m43_off"][1]) - 1, 3], np.inf)
        elif what == "t":
            y["m43_t"][int(y["m43_off"][1]) - 1] += 1e-9
        else:
            y["m43_off"][1] -= 1
        assert not j.m43_check(dict(times=res.times, V_seg=res.V_seg, **y), c.substeps)["pass_"], what


def test_U2_M43_keeps_the_booked_solve_over_halved_chunks_and_a_stop_and_refuses_another_path():
    j = _j()
    with I._coupler_kw(network_record=True):
        c, net = I._halving_chain()
    res = c.run(t_end=2 * T.DT, rain=lambda t: 0.0, V0=net.V_max() * U.F0)
    assert res.fb_halvings[1:].max() >= 1                                              # a rejected full-length attempt (not vacuous)
    z = c.m43_arrays()
    _paths_match(z, res, c.substeps)                                                    # each path spans its booked (halved) chunk
    assert j.m43_check(dict(times=res.times, V_seg=res.V_seg, **z), c.substeps)["pass_"]
    with I._coupler_kw(network_record=True):
        c, net = I._halving_chain()
    cks = {}
    res = c.run(t_end=4 * T.DT, rain=lambda t: 0.0, V0=net.V_max() * U.F0, on_chunk_start=lambda k, ck: cks.__setitem__(k, ck),
                final_checkpoint=True, stop_when=lambda k, info: ("test stop" if k == 1 else None))
    assert c.stopped and len(res.times) == 3
    z = c.m43_arrays()
    assert len(z["m43_off"]) == 3
    _paths_match(z, res, c.substeps)
    # M43 is scoped to the interface loop's run path
    from test_w4b1d_stability import _chain
    c, net, cfg, h = _chain("pad", "loam", T.WT, 0.21, host=T._resp(), network_record=True)
    c.dt_h = T.DT
    with pytest.raises(ValueError, match="network_record"):
        c.run(t_end=T.DT, rain=lambda t: 0.0, V0=net.V_max() * U.F0)


# ---- U3, U4. the located events ------------------------------------------------------------------------------------------------------
def _grid():
    a = _a()
    return np.array([0.0, 0.05, 0.1, 0.15, 0.2, a.T_A, 0.3, 0.35, a.T_B])


def _m43_of(tc, sub, fn):
    """M43-shaped arrays from V(t) (rows), each chunk on `sub` equal substeps."""
    ts, Vs, off = [], [], [0]
    for k in range(len(tc) - 1):
        tt = np.linspace(tc[k], tc[k + 1], sub + 1)
        ts.append(tt)
        Vs.append(np.array([fn(x) for x in tt], float))
        off.append(off[-1] + sub + 1)
    return np.concatenate(ts), np.concatenate(Vs), np.array(off, np.int64)


def _fn(shift=0.0, rows=4):
    a = _a()

    def f(t):
        t = t - shift
        up = 10.0 * t + 0.03
        r0 = up if t <= a.T_A else (10.0 * a.T_A + 0.03) - 20.0 * (t - a.T_A)    # rises, ponds at t_a, depletes
        r1 = 0.2                                                                 # never ponds
        r2 = 1.5 if 0.12 < t < 0.13 else 0.2                                     # an excursion inside a chunk only
        r3 = 1.5 if t >= 0.1 else 0.5                                            # ponded at t_b (right-censored depletion)
        return [r0, r1, r2, r3][:rows]
    return f


def test_U3_the_located_crossings_censoring_excursions_and_one_substep():
    j, a = _j(), _a()
    tc, thr = _grid(), (1.0, 2.0)
    mt, mV, off = _m43_of(tc, 20, _fn())
    t, V = j.dense_series(tc, off, mt, mV)
    assert len(t) == 8 * 20 + 1 and t[-1] == tc[-1] and np.all(np.diff(t) > 0)
    assert all(np.any(t == x) for x in tc)                                             # every chunk end on the grid, t_a and t_b included
    bd = a.bracket(t, V, thr)
    bc = a.bracket(tc, np.array([_fn()(x) for x in tc]), thr)
    # row 0: each located crossing lies inside its chunk-end bracket, after the true crossing, within one substep of it
    true = dict(E1_onset=(1.0 - 0.03) / 10.0, E2_onset=(2.0 - 0.03) / 10.0,
                E1_depletion=a.T_A + (10.0 * a.T_A + 0.03 - 1.0) / 20.0, E2_depletion=a.T_A + (10.0 * a.T_A + 0.03 - 2.0) / 20.0)
    for key, tt in true.items():
        ev, kind = key.split("_")
        td, tcoarse = bd[ev][kind][0], bc[ev][kind][0]
        k = int(np.searchsorted(tc, tcoarse)) - 1
        assert tc[k] < td <= tcoarse and tt <= td + 1e-12 and td - tt <= (tc[k + 1] - tc[k]) / 20.0 + 1e-12, key
        assert td < tcoarse, key                                                        # located inside the chunk
    assert bd["E1"]["onset"][1] is None and bd["E1"]["label"][1] == "dry at t_a"
    assert bd["E1"]["depletion"][3] is None and bd["E1"]["label"][3] == "ponded at t_b"
    assert bc["E1"]["onset"][2] is None and bd["E1"]["onset"][2] is not None              # row 2: an excursion
    ex = j.excursions(bd, bc, tc)
    assert [(x["event"], x["kind"], x["row"]) for x in ex] == [("E1", "onset", 2)]
    # one substep: the dense series is the chunk ends, and the reader is W4b-2a's on them
    mt1, mV1, off1 = _m43_of(tc, 1, _fn())
    t1, V1 = j.dense_series(tc, off1, mt1, mV1)
    assert np.array_equal(t1, tc) and json.dumps(a.bracket(t1, V1, thr), sort_keys=True) == json.dumps(bc, sort_keys=True)
    assert j.excursions(a.bracket(t1, V1, thr), bc, tc) == []


def test_U4_the_located_paired_bracket_and_its_resolution_check():
    j = _j()
    b = 0.01
    r = j.located_pair(0.2005, 0.0005, 0.2, 0.0005, b)
    assert r["lo"] == pytest.approx(0.0) and r["hi"] == pytest.approx(0.001) and r["width"] == pytest.approx(0.001)
    assert r["reading"] == "within the bracket-based budget"
    assert j.located_pair(0.2200, 0.0005, 0.2, 0.0005, b)["reading"] == "resolved beyond budget"
    assert j.located_pair(0.2100, 0.0005, 0.2, 0.0005, b)["reading"] == "unresolved"            # straddles +b
    wide = j.located_pair(0.2005, 0.002, 0.2, 0.002, b)                                       # within, but wider than b/4
    assert wide["reading"] == "unresolved (localization)"
    assert j.located_pair(0.2005, 0.002, 0.2, 0.002, b, resolution=False)["reading"] == "within the bracket-based budget"
    assert j.located_pair(None, 0.001, 0.2, 0.001, b)["reading"] is None
    # on 19 rows: a shift of 0.001 d is decided on the located brackets; the chunk ends (0.05 d) leave it unresolved
    tc, thr = _grid(), (1.0, 2.0)
    rows = lambda f: (lambda t: (f(t) * 5)[:N_SEG])                                    # the four patterns repeated over 19 rows
    fb, fa = rows(_fn()), rows(_fn(shift=0.001))
    mtb, mVb, offb = _m43_of(tc, 200, fb)
    mta, mVa, offa = _m43_of(tc, 200, fa)
    tb_, Vb = j.dense_series(tc, offb, mtb, mVb)
    ta_, Va = j.dense_series(tc, offa, mta, mVa)
    a = _a()
    Eq = dict(items=[dict(id=f"{ev}_{kind}", row=r_, e=None, tau=0.03) for ev in ("E1", "E2") for kind in ("onset", "depletion")
                     for r_ in range(N_SEG)] + [dict(id=f"{ev}_onset_{nm}", row=None, e=None, tau=0.03) for ev in ("E1", "E2")
                                                for nm in ("first", "median")])
    loc = j.located_events(a.bracket(tb_, Vb, thr), a.bracket(ta_, Va, thr), Eq, None, tb_, ta_, "J")
    assert len(loc) == 80
    y = [x for x in loc if x["id"] == "E1_depletion" and x["row"] == 0][0]
    assert y["kind"] == "both observed" and y["located"] == "within the bracket-based budget" and y["diff"] == pytest.approx(0.001, abs=3e-4)
    coarse = j.located_pair(y["t_arm"], 0.05, y["t_base"], 0.05, y["b"])              # the same pair on 0.05-d chunk brackets
    assert coarse["reading"] != "within the bracket-based budget"
    assert all(x["located"] is None for x in loc if x["kind"] != "both observed")


# ---- U5. the runs' arguments ---------------------------------------------------------------------------------------------------------
def test_U5_each_runs_arguments_are_W_double_primes_with_exactly_its_registered_changes(tmp_path, monkeypatch):
    j = _j()
    import w4b2i as i
    import w4b_ladder as w
    got = []

    def rec(*a, **k):
        got.append((a, k))
        raise RuntimeError("recorded, not run")
    monkeypatch.setattr(w, "run_coupled", rec)
    i._arm_run(str(tmp_path / "i"), "Wpp", log=lambda *x: None)
    b_a, b_k = got[-1]
    want = dict(W3=(1.0 / 64, None, 20), J=(1.0 / 128, 1.0 / 8, 40), J2=(1.0 / 256, 1.0 / 16, 80))
    for arm in j.RUNS:
        r_, _wd = j._arm_run(str(tmp_path / "j"), arm, log=lambda *x: None)
        a_, k_ = got[-1]
        assert repr(a_[:3]) == repr(b_a[:3]) and os.path.basename(a_[3]) == arm, arm
        ch = {"submodel_dt_frac", "host_max_step_frac", "network_substeps"}
        apart = {"log", "log_header", "wall_cap_s", "network_record"} | ch
        js = lambda d: json.dumps({kk: vv for kk, vv in d.items() if kk not in apart}, sort_keys=True, default=repr)
        assert js(k_) == js(b_k) and set(k_) == set(b_k) | {"network_record"}, arm
        assert k_["network_record"] is True and k_["substep_record"] is True and k_["final_checkpoint"] is True, arm
        assert k_["wall_cap_s"] == j.CAP_MIN[arm] * 60.0 and k_["log_header"]["prereg"] == j.PREREG and k_["log_header"]["arm"] == arm
        assert (k_["submodel_dt_frac"], k_["host_max_step_frac"], k_["network_substeps"]) == want[arm], arm
        assert r_["infeasible"] == "stalled: recorded, not run" and r_["arm"] == arm
    assert (b_k["submodel_dt_frac"], b_k["host_max_step_frac"], b_k["network_substeps"]) == want["W3"]
    assert j.CAP_MIN == dict(W3=60, J=120, J2=240)


# ---- U6. W'''s identity comparator --------------------------------------------------------------------------------------------------
def _w3_archive(d, n=4, m43=True):
    dn = I._archive(d, n=n, m40=True)
    if m43:
        z = dict(np.load(os.path.join(dn, "coupled.npz"), allow_pickle=True))
        z.update(m43_t=np.linspace(0.0, 1.0, 3 * n), m43_V=np.zeros((3 * n, 2)), m43_off=np.arange(0, 3 * n + 1, 3))
        np.savez(os.path.join(dn, "coupled.npz"), **z)
    return dn


def test_U6_the_identity_is_W_double_prime_plus_exactly_M43s_keys(tmp_path):
    j = _j()
    dr = I._archive(tmp_path / "ref", m40=True)                                          # W'' (M40, no M43)
    g = j.same_identity(_w3_archive(tmp_path / "new"), dr)
    assert g["pass_"], g
    assert g["series"]["exempt"] == sorted(j.M43_KEYS) and g["checkpoints"]["compared"] == 5
    assert not j.same_identity(_w3_archive(tmp_path / "no43", m43=False), dr)["series"]["pass_"]      # W''' must carry M43
    assert not j.same_identity(_w3_archive(tmp_path / "r43"), _w3_archive(tmp_path / "ref43"))["series"]["pass_"]   # the reference has none
    for key, change in (("m43_extra", "add"), ("m40_booked", "alter"), ("m40_other", "drop"), ("V_seg", "alter")):
        dn = _w3_archive(tmp_path / f"k_{key}")
        z = dict(np.load(os.path.join(dn, "coupled.npz"), allow_pickle=True))
        if change == "add":
            z[key] = np.zeros(1)
        elif change == "drop":
            z.pop(key)
        else:
            x = np.asarray(z[key], float).copy()
            x.flat[0] = np.nextafter(x.flat[0], np.inf)
            z[key] = x
        np.savez(os.path.join(dn, "coupled.npz"), **z)
        assert not j.same_identity(dn, dr)["series"]["pass_"], key
    import test_w4b2v as V
    dn = _w3_archive(tmp_path / "nat")
    V._flip(os.path.join(dn, "c0003a1.out.press.00001.pfb"))
    assert not j.same_identity(dn, dr)["natives"]["pass_"]
    dn = _w3_archive(tmp_path / "ck")
    os.remove(os.path.join(dn, "checkpoints", "c0005.npz"))
    assert not j.same_identity(dn, dr)["checkpoints"]["pass_"]


# ---- U7. W'''s complete gate at every consumer ---------------------------------------------------------------------------------------
_DROP = object()


def _w3_rec(**over):
    X = dict(identity=dict(pass_=True), chunks=80, network_substeps=20,
             M40=dict(present=True, reconcile=dict(pass_=True, checked=3040, n_bad=0)), M43=dict(present=True, pass_=True, chunks=80, n_extra=0))
    for path, val in over.items():
        d, keys = X, path.split(".")
        for k in keys[:-1]:
            d = d[k]
        if val is _DROP:
            d.pop(keys[-1])
        else:
            d[keys[-1]] = val
    return X


_W3_BAD = {"identity": {"identity.pass_": False}, "M40 absent": {"M40": dict(present=False)}, "M40 fails": {"M40.reconcile.pass_": False},
           "M40 short": {"M40.reconcile.checked": 3002}, "M43 absent": {"M43": _DROP}, "M43 fails": {"M43.pass_": False},
           "M43 short": {"M43.chunks": 79}}


def test_U7_W_triple_primes_gate_at_the_launches_the_readings_and_the_predictions(tmp_path, monkeypatch):
    j = _j()
    assert j.w3_gate(_w3_rec())["pass_"]
    monkeypatch.setattr(j, "_arm_run", lambda *a, **k: pytest.fail("a run launched behind a failed W''' gate"))
    monkeypatch.setattr(j, "power", lambda: pytest.fail("the power was read behind a failed W''' gate"))
    for name, over in _W3_BAD.items():
        X = _w3_rec(**over)
        assert not j.w3_gate(X)["pass_"], name
        out = str(tmp_path / name.replace(" ", "_"))
        I._jw(out, "W4b2j_B", dict(all_pass=True))
        I._jw(out, "W4b2j_W3", X)
        I._jw(out, "W4b2j_EJ", dict(trigger=dict(fires=True)))
        for arm in ("J", "J2"):
            with pytest.raises(SystemExit, match="W'''"):
                j.stage_run(out, arm, log=lambda m: None)
        I._jw(out, "W4b2j_J", dict(reached=[]))
        with pytest.raises(SystemExit, match="W'''"):
            j.stage_M(out, "J", log=lambda m: None)
        os.remove(os.path.join(out, "W4b2j_EJ.json"))
        j.stage_EJ(out, log=lambda m: None)
        E = json.load(open(os.path.join(out, "W4b2j_EJ.json")))
        assert E["package"]["reading"].startswith("not readable") and E["gate"]["pass_"] is False and "items" not in E, name
        P = j.score_predictions(dict(all_pass=True), X, E, None)
        assert P["P2"]["hit"] is False and P["P3"]["hit"] is not True, name


# ---- U8. the interaction, J2's trigger and 'settled at J' -----------------------------------------------------------------------------
def _it(arm, qid, W, v, tau=0.9, comparable=True, row=None, e="0.1"):
    return dict(id=qid, level=("row" if row is not None else "total"), row=row, e=e, tau=tau, b=tau / 9.0, comparable=comparable, W=W,
                values={arm: v}, contrib={arm: dict(e=(None if v is None else abs(v - W)), why=(None if v is not None else "not run"))})


def test_U8_the_interaction_the_trigger_and_settled():
    j = _j()
    b = 0.1
    J = [_it("J", "x", 1.0, 1.06), _it("J", "y", 2.0, 2.02), _it("J", "z", 0.0, 0.5, comparable=False), _it("J", "u", 0.0, None)]
    sep = dict(R=[_it("R", "x", 1.0, 1.0), _it("R", "y", 2.0, 2.0)], N=[_it("N", "x", 1.0, 1.05), _it("N", "y", 2.0, 1.98)],
               Q=[_it("Q", "x", 1.0, 1.0), _it("Q", "y", 2.0, 2.0)])
    g = j.interaction(J, sep)
    assert g["n"] == 2 and g["left_out"] == 2
    iota = {x["id"]: x["iota"] for x in g["items"]}
    assert iota["x"] == pytest.approx(0.01) and iota["y"] == pytest.approx(0.04)
    assert g["max_abs_tau"] == pytest.approx(0.04 / 0.9) and g["at"]["id"] == "y"
    assert g["n_over_third_b"] == 1                                                 # |0.04| > b/3 = 0.0333; |0.01| is not
    # the trigger: J's largest comparable e/b above 1/2, or J not within budget
    assert j.j2_trigger(J, "within budget")["fires"] is True                         # x: 0.06 / 0.1 = 0.6
    small = [_it("J", "x", 1.0, 1.04), _it("J", "y", 2.0, 2.02)]
    assert j.j2_trigger(small, "within budget")["fires"] is False
    assert j.j2_trigger(small, "within budget except 1 items")["fires"] is True
    assert j.j2_trigger(small, "within budget")["max_e_over_b"] == pytest.approx(0.4)
    # settled at J: |J2 - J| <= b/3 on every comparable item both read
    J2 = [_it("J2", "x", 1.0, 1.07), _it("J2", "y", 2.0, 2.02), _it("J2", "z", 0.0, 9.0, comparable=False)]
    s = j.settled(J, J2)
    assert s["reading"] == "settled at J" and s["n"] == 2
    Js = [_it("J", "x", 1.0, 1.06), _it("J", "y", 2.0, 2.005)]
    J2b = [_it("J2", "x", 1.0, 1.10), _it("J2", "y", 2.0, 2.005)]
    s = j.settled(Js, J2b)
    assert s["reading"] == "not settled" and [x["id"] for x in s["exceed"]] == ["x"]
    assert s["ratio"]["n"] == 1 and s["ratio"]["median"] == pytest.approx(0.04 / 0.06)   # only x has |J - W| > b/10 (y: 0.005)
    assert j.settled(J, [])["reading"] == "not settled"                              # nothing both read is not a pass


# ---- U9. the power gate at every launch ------------------------------------------------------------------------------------------------
def test_U9_every_launch_refuses_battery_without_a_deviation_and_main_forwards_it(tmp_path, monkeypatch):
    j = _j()
    monkeypatch.setattr(j, "power", lambda: dict(source="battery", text="Now drawing from 'Battery Power'", at="t"))
    calls = []

    def arm_run(out, arm, log=print):
        calls.append(arm)
        raise RuntimeError("launched")
    monkeypatch.setattr(j, "_arm_run", arm_run)
    out, om = str(tmp_path / "o"), str(tmp_path / "om")
    for d in (out, om):
        I._jw(d, "W4b2j_B", dict(all_pass=True))
        I._jw(d, "W4b2j_W3", _w3_rec())
    I._jw(out, "W4b2j_EJ", dict(gate=dict(pass_=True), trigger=dict(fires=True)))
    I._jw(om, "W4b2j_J", dict(reached=[]))
    with pytest.raises(SystemExit, match="AC"):
        j.stage_B(str(tmp_path / "b"), log=lambda m: None)
    assert not os.path.exists(os.path.join(str(tmp_path / "b"), "W4b2j_B.json"))
    for arm in ("W3", "J", "J2"):
        d = out if arm != "W3" else str(tmp_path / "w3")
        if arm == "W3":
            I._jw(d, "W4b2j_B", dict(all_pass=True))
        with pytest.raises(SystemExit, match="AC"):
            j.stage_run(d, arm, log=lambda m: None)
        with pytest.raises(RuntimeError, match="launched"):
            j.stage_run(d, arm, log=lambda m: None, deviation="8-1")
    assert calls == ["W3", "J", "J2"]
    with pytest.raises(SystemExit, match="AC"):
        j.stage_M(om, "J", log=lambda m: None)
    j.stage_M(om, "J", log=lambda m: None, deviation="8-2")
    M = json.load(open(os.path.join(om, "W4b2j_M_J.json")))
    assert M["power"]["deviation"] == "8-2" and M["not_read"]
    seen = []
    import sys
    for stage, fn in (("B", "stage_B"), ("W3", "stage_run"), ("J", "stage_run"), ("J2", "stage_run"), ("M", "stage_M")):
        monkeypatch.setattr(j, fn, lambda *a, deviation=None, **k: seen.append(deviation))
        argv = ["w4b2j.py", "--stage", stage, "--out", str(tmp_path / "m"), "--battery-deviation", f"d-{stage}"] + (["--arm", "J"] if stage == "M" else [])
        monkeypatch.setattr(sys, "argv", argv)
        j.main()
    assert seen == ["d-B", "d-W3", "d-J", "d-J2", "d-M"]


# ---- U10. §8 deviation 8-2: W'''s identity with M40's n_cap_att exempt within [0, n_trunc + n_fail] -------------------------------------
def _m40_pair(d_ref, d_new, n=4):
    """W'' (M40 with real field names) and W''' (the same + M43); returns (dn, dr, F) to perturb W'''s M40 arrays."""
    from pids_network.exchange.radial import M40_FIELDS
    F = {f: k for k, f in enumerate(M40_FIELDS)}
    names = np.array(I._names(), dtype=object)
    b = np.zeros((n, 2, 2, len(M40_FIELDS)))
    b[..., F["n_acc"]] = 64
    b[..., F["n_trunc"]] = 1
    b[..., F["n_cap_att"]] = 3
    p = np.full_like(b, np.nan)
    p[1, 0, 0] = b[1, 0, 0]
    for d, m43 in ((d_ref, False), (d_new, True)):
        dn = _w3_archive(d, n=n, m43=m43)
        z = dict(np.load(os.path.join(dn, "coupled.npz"), allow_pickle=True))
        z.update(m40_booked=b.copy(), m40_proposal=p.copy(), m40_names=names)
        np.savez(os.path.join(dn, "coupled.npz"), **z)
    return str(d_new), str(d_ref), F


def _set(dn, key, fn):
    z = dict(np.load(os.path.join(dn, "coupled.npz"), allow_pickle=True))
    x = np.asarray(z[key], float).copy()
    fn(x)
    z[key] = x
    np.savez(os.path.join(dn, "coupled.npz"), **z)


def test_U10_deviation_8_2_exempts_n_cap_att_only_within_its_bound_and_the_consumers_read_it(tmp_path, monkeypatch):
    j = _j()
    free = j.M40_FREE
    assert free == ("n_cap_att",)
    dn, dr, F = _m40_pair(tmp_path / "r0", tmp_path / "n0")
    assert j.same_identity(dn, dr)["pass_"] and j.same_identity(dn, dr, m40_free=free)["pass_"]
    cases = {"+1 on n_cap_att (the redefinition)": (lambda x: x.__setitem__((0, 1, 0, F["n_cap_att"]), 4.0), True),
             "+2 above n_trunc + n_fail": (lambda x: x.__setitem__((0, 1, 0, F["n_cap_att"]), 5.0), False),
             "-1 on n_cap_att": (lambda x: x.__setitem__((0, 1, 0, F["n_cap_att"]), 2.0), False),
             "another field": (lambda x: x.__setitem__((0, 1, 0, F["n_acc"]), 63.0), False),
             "a NaN pattern": (lambda x: x.__setitem__((2, 1, 1, F["n_cap_att"]), np.nan), False)}
    for k, (name, (fn, ok)) in enumerate(cases.items()):
        dn, dr, F = _m40_pair(tmp_path / f"r{k + 1}", tmp_path / f"n{k + 1}")
        _set(dn, "m40_booked", fn)
        assert not j.same_identity(dn, dr)["series"]["pass_"], name                        # the registered rule fails every change
        assert j.same_identity(dn, dr, m40_free=free)["series"]["pass_"] is ok, name
    dn, dr, F = _m40_pair(tmp_path / "rp", tmp_path / "np")                                  # the proposal array, on its own counts
    _set(dn, "m40_proposal", lambda x: x.__setitem__((1, 0, 0, F["n_cap_att"]), 4.0))
    assert j.same_identity(dn, dr, m40_free=free)["series"]["pass_"]
    # the re-read stage: a new JSON, W4b2j_W3.json untouched; the consumers read the 8-2 gate; P2 stays on the registered record
    out = str(tmp_path / "o")
    os.makedirs(out)
    dn, dr, F = _m40_pair(tmp_path / "ref8", tmp_path / "o" / "W3")
    _set(dn, "m40_booked", lambda x: x.__setitem__((0, 1, 0, F["n_cap_att"]), 4.0))
    monkeypatch.setattr(j, "SRC_I", str(tmp_path))
    os.rename(str(tmp_path / "ref8"), str(tmp_path / "Wpp"))
    X = _w3_rec()
    X["identity"] = j.same_identity(dn, str(tmp_path / "Wpp"))
    X["gate"] = j.w3_gate(X)
    assert X["gate"]["pass_"] is False
    I._jw(out, "W4b2j_B", dict(all_pass=True))
    I._jw(out, "W4b2j_W3", X)
    before = open(os.path.join(out, "W4b2j_W3.json")).read()
    with pytest.raises(SystemExit, match="W'''"):
        j._w3_passed(out)
    j.stage_W3g(out, log=lambda m: None)
    assert open(os.path.join(out, "W4b2j_W3.json")).read() == before
    G = json.load(open(os.path.join(out, "W4b2j_W3_dev2.json")))
    assert G["deviation"] == "8-2" and G["gate"]["pass_"] is True and G["gate_registered"]["pass_"] is False
    assert j._w3_passed(out)["deviation"] == "8-2"
    with pytest.raises(SystemExit, match="exists"):
        j.stage_W3g(out, log=lambda m: None)
    EJ = dict(gate=G["gate"], arms={}, located={}, named={}, interaction={}, trigger=dict(fires=False), excursions={})
    P = j.score_predictions(dict(all_pass=True), X, EJ, None)
    assert P["P2"]["hit"] is False                                                           # the registered gate's miss stays
    assert P["P6"]["hit"] is False                                                           # the rest scoreable under 8-2


# ==== Codex's review of the landed package (2026-10-30): U11-U18 =========================================================================
def test_U11_a_wide_pair_never_decides_not_even_beyond_budget():
    j = _j()
    wide = j.located_pair(0.22, 0.002, 0.20, 0.002, 0.01)                         # width 0.004 > b/4 = 0.0025
    assert wide["reading"] == "unresolved (localization)"
    assert j.located_pair(0.22, 0.002, 0.20, 0.002, 0.01, resolution=False)["reading"] == "resolved beyond budget"
    assert j.located_pair(0.22, 0.001, 0.20, 0.001, 0.01)["reading"] == "resolved beyond budget"   # width b/5: decides


def test_U12_m43_check_validates_the_whole_path(m43t):
    j = _j()
    c, res = m43t["on"]["c"], m43t["on"]["res"]
    z = c.m43_arrays()
    base = dict(times=res.times, V_seg=res.V_seg, **z)
    assert j.m43_check(base, c.substeps)["pass_"]
    s1, e1 = int(z["m43_off"][1]), int(z["m43_off"][2])
    for what in ("NaN", "before start", "uneven", "columns", "beyond end"):
        y = {k: np.array(x, copy=True) for k, x in z.items()}
        if what == "NaN":
            y["m43_V"][s1 + 3, 2] = np.nan
        elif what == "before start":
            y["m43_t"][s1 + 2] = y["m43_t"][s1] - 1e-6
        elif what == "uneven":
            y["m43_t"][s1 + 5] += 0.3 * (y["m43_t"][s1 + 6] - y["m43_t"][s1 + 5])
        elif what == "columns":
            y["m43_V"] = y["m43_V"][:, :-1]
        else:
            y["m43_t"][e1 - 2] = y["m43_t"][e1 - 1] + 1e-6
        assert not j.m43_check(dict(times=res.times, V_seg=res.V_seg, **y), c.substeps)["pass_"], what
    # a truncated extra substep (a tiny last step) is reported, not a failure
    t0, t1 = float(res.times[0]), float(res.times[1])
    h = (t1 - t0) / 4
    tt = np.array([t0, t0 + h, t0 + 2 * h, t0 + 3 * h, t1 - 1e-13, t1])
    V = np.vstack([res.V_seg[0]] * 5 + [res.V_seg[1]])
    g = j.m43_check(dict(times=res.times[:2], V_seg=res.V_seg[:2], m43_t=tt, m43_V=V, m43_off=np.array([0, 6])), 4)
    assert g["pass_"] and g["n_extra"] == 1


def test_U13_an_unread_run_and_an_initial_sample_do_not_break_the_located_reader():
    j, a = _j(), _a()
    tc, thr = _grid(), (1.0, 2.0)
    mt, mV, off = _m43_of(tc, 20, _fn())
    t, V = j.dense_series(tc, off, mt, mV)
    assert j.located_bracket(t, V, thr) is not None
    cut = t <= 0.3 + 1e-12                                                          # stopped before t_b
    assert j.located_bracket(t[cut], V[cut], thr) is None
    rows = lambda f: (lambda x: (f(x) * 5)[:N_SEG])
    mtb, mVb, offb = _m43_of(tc, 20, rows(_fn()))
    tb_, Vb = j.dense_series(tc, offb, mtb, mVb)
    Eq = dict(items=[dict(id=f"{ev}_{kind}", row=r_, e=None, tau=0.03) for ev in ("E1", "E2") for kind in ("onset", "depletion")
                     for r_ in range(N_SEG)] + [dict(id=f"{ev}_onset_{nm}", row=None, e=None, tau=0.03) for ev in ("E1", "E2")
                                                for nm in ("first", "median")])
    loc = j.located_events(a.bracket(tb_, Vb, thr), None, Eq, "stop", tb_, None, "J")
    assert len(loc) == 80 and all(not y["read"] and y["located"] is None for y in loc)
    # an onset at the first sample has no preceding interval: no bracket, no negative width
    f0 = lambda x: ([1.5] + _fn()(x)[1:]) * 5
    m0, V0_, o0 = _m43_of(tc, 20, lambda x: f0(x)[:N_SEG])
    t0_, Vv = j.dense_series(tc, o0, m0, V0_)
    loc = j.located_events(a.bracket(t0_, Vv, thr), a.bracket(t0_, Vv, thr), Eq, None, t0_, t0_, "J")
    y = [x for x in loc if x["id"] == "E1_onset" and x["row"] == 0][0]
    assert y["kind"] == "both observed" and y["t_base"] == 0.0 and y["located"] == "initial sample" and y.get("width") is None


def test_U14_the_transition_scan_sees_an_excursion_after_the_first_event():
    j, a = _j(), _a()
    tc, thr = _grid(), (1.0, 2.0)

    def f(x):
        r0 = 1.5 if x >= 0.1 else 0.5                                               # onset at a chunk end
        if 0.16 < x < 0.17:
            r0 = 0.5                                                                # a dip below E1 and back, inside one chunk, before t_a
        return [r0, 0.2]
    mt, mV, off = _m43_of(tc, 20, f)
    t, V = j.dense_series(tc, off, mt, mV)
    bd = a.bracket(t, V, thr)
    assert j.excursions(bd, a.bracket(tc, np.array([f(x) for x in tc]), thr), tc) == []      # the first events agree
    tr = j.transitions(t, V, thr, tc)
    assert [(x["threshold"], x["row"], x["chunk"], x["n"]) for x in tr] == [("E1", 0, 3, 2)]
    mono = lambda x: [10.0 * x, 0.2]
    mt, mV, off = _m43_of(tc, 20, mono)
    t, V = j.dense_series(tc, off, mt, mV)
    assert j.transitions(t, V, thr, tc) == []


def test_U15_the_8_2_exemption_takes_whole_counts_and_old_and_new_n_cap_att_differ_by_the_cap_bound_truncations(tmp_path):
    j = _j()
    free = j.M40_FREE
    cases = {"+0.5": (lambda x, F: x.__setitem__((0, 1, 0, F["n_cap_att"]), 3.5), False),
             "an inf for a finite": (lambda x, F: x.__setitem__((0, 1, 0, F["n_cap_att"]), np.inf), False)}
    for k, (name, (fn, ok)) in enumerate(cases.items()):
        dn, dr, F = _m40_pair(tmp_path / f"r{k}", tmp_path / f"n{k}")
        _set(dn, "m40_booked", lambda x: fn(x, F))
        assert j.same_identity(dn, dr, m40_free=free)["series"]["pass_"] is ok, name
    # a failed truncated cap-bound attempt (n_trunc 0, n_fail 1): +1 is inside the bound
    dn, dr, F = _m40_pair(tmp_path / "rf", tmp_path / "nf")
    for d in (dn, dr):
        _set(d, "m40_booked", lambda x: (x.__setitem__((0, 1, 0, F["n_trunc"]), 0.0), x.__setitem__((0, 1, 0, F["n_fail"]), 1.0)))
    _set(dn, "m40_booked", lambda x: x.__setitem__((0, 1, 0, F["n_cap_att"]), 4.0))
    assert j.same_identity(dn, dr, m40_free=free)["series"]["pass_"]
    # old (before a3546f7) and new march_fields on one march: the difference is the cap-bound truncated attempts
    from pids_network.exchange.radial import M40_FIELDS, march_fields
    G = {f: k for k, f in enumerate(M40_FIELDS)}
    steps = [(0.1, True, 3, False, True), (0.05, True, 3, True, True), (0.05, False, 9, True, True), (0.04, True, 3, True, False),
             (0.02, False, 9, False, True)]
    x = march_fields([dict(role="contact", dt_in=1.0, cap=0.1, dt_out=0.1, steps=steps)])
    old = sum(1 for s in steps if s[4] and not s[3])
    assert x[G["n_cap_att"]] - old == sum(1 for s in steps if s[4] and s[3]) == 2
    assert 0 <= x[G["n_cap_att"]] - old <= x[G["n_trunc"]] + x[G["n_fail"]]


def test_U16_M43_is_the_last_solve_of_each_booked_chunk_on_halved_and_corrected_chunks_and_the_terminal_checkpoint_closes_it():
    _j()
    with I._coupler_kw(network_record=True):
        c, net = I._halving_chain()
    sol, marks, orig = [], [], c.solver.run

    def run(V, t_end, dt, **k):
        r = orig(V, t_end=t_end, dt=dt, **k)
        sol.append((np.array(r.times, float), np.array(r.V, float)))
        return r
    c.solver.run = run
    cks = {}
    res = c.run(t_end=2 * T.DT, rain=lambda t: 0.0, V0=net.V_max() * U.F0, final_checkpoint=True,
                on_chunk_start=lambda k, ck: (marks.append(len(sol)), cks.__setitem__(k, ck)))
    n = len(res.times) - 1
    assert res.fb_halvings[1:].max() >= 1 and np.sum(np.asarray(res.exchange_gap)[1:] > 0) >= 1      # halved and corrected chunks
    z = c.m43_arrays()
    off, earlier = z["m43_off"], 0
    for k in range(n):
        win = sol[marks[k]:marks[k + 1]]
        last = win[-1]
        assert z["m43_V"][off[k]:off[k + 1]].tobytes() == last[1].tobytes(), k                  # every sample, bit for bit
        assert np.array_equal(z["m43_t"][off[k]:off[k + 1]], res.times[k] + last[0]), k
        earlier += any(w[1].tobytes() != last[1].tobytes() for w in win[:-1])
    assert earlier >= 1                                                                         # rejected solves were not kept
    assert sorted(cks) == list(range(n + 1)) and cks[n]["t"] == res.times[-1]                    # the terminal checkpoint
    assert cks[n]["V"].tobytes() == np.asarray(res.V_seg[-1], float).tobytes() == z["m43_V"][-1].tobytes()


def test_U17_each_run_brackets_with_its_own_dense_step_on_unequal_grids():
    j, a = _j(), _a()
    tc, thr = _grid(), (1.0, 2.0)
    rows = lambda f: (lambda x: (f(x) * 5)[:N_SEG])
    mtb, mVb, offb = _m43_of(tc, 20, rows(_fn()))
    mta, mVa, offa = _m43_of(tc, 40, rows(_fn(shift=0.0007)))
    tb_, Vb = j.dense_series(tc, offb, mtb, mVb)
    ta_, Va = j.dense_series(tc, offa, mta, mVa)
    Eq = dict(items=[dict(id=f"{ev}_{kind}", row=r_, e=None, tau=0.03) for ev in ("E1", "E2") for kind in ("onset", "depletion")
                     for r_ in range(N_SEG)] + [dict(id=f"{ev}_onset_{nm}", row=None, e=None, tau=0.03) for ev in ("E1", "E2")
                                                for nm in ("first", "median")])
    loc = j.located_events(a.bracket(tb_, Vb, thr), a.bracket(ta_, Va, thr), Eq, None, tb_, ta_, "J")
    both = [y for y in loc if y["kind"] == "both observed" and y["located"] != "initial sample"]
    assert both
    for y in both:
        kb, ka = int(np.searchsorted(tb_, y["t_base"])), int(np.searchsorted(ta_, y["t_arm"]))
        assert y["dt_base"] == pytest.approx(tb_[kb] - tb_[kb - 1], abs=1e-15) and y["dt_arm"] == pytest.approx(ta_[ka] - ta_[ka - 1], abs=1e-15)
        assert y["width"] == pytest.approx(y["dt_base"] + y["dt_arm"], abs=1e-15)
    assert any(abs(y["dt_base"] - 2 * y["dt_arm"]) < 1e-12 for y in both)                      # the two grids differ


def test_U18_the_successive_signs():
    j = _j()
    J = [_it("J", "x", 1.0, 1.06), _it("J", "y", 2.0, 2.005), _it("J", "z", 0.0, 0.0), _it("J", "u", 0.0, 0.5, comparable=False)]
    J2 = [_it("J2", "x", 1.0, 1.08), _it("J2", "y", 2.0, 2.001), _it("J2", "z", 0.0, 0.01), _it("J2", "u", 0.0, 0.1, comparable=False)]
    g = j.successive_signs(J, J2)
    assert g["n"] == 2 and g["reversed"] == 1 and [x["id"] for x in g["items"] if x["reversed"]] == ["y"]   # z: J - W = 0, no sign
    assert g["selected"]["n"] == 1 and g["selected"]["reversed"] == 0                         # |J - W| > b/10 = 0.01: x only
