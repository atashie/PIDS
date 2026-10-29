"""W4b-2v (prereg docs/plans/2026-10-21-W4b-2v-numerical-qualification-prereg.md §2.4, §8 deviation 1): M39 the terminal
checkpoint (U1-U3), halve (U4), the arms' arguments (U5), the full-archive identity comparator (U6), the contribution, event,
package and S2 readers (U7-U9), the readers on a refined grid (U10), the rung reader (U11), and the predictions' scoring.
Synthetic inputs, W4b-2t's mock and synthetic archives; no ParFlow. Written before the code.

U4 and U5 read K_fo's coupled.npz (the forced schedule), U5 W4b-2q's C2 record, and U11 W4b-2s's W archive, all read only."""
import copy
import json
import os

import numpy as np
import pytest

import test_w4b2t as U
import test_w4b2w as T
from test_w4b1d_stability import _chain
from test_w4b_extensions import _ladder                                  # noqa: E402

N_SEG = 19


def _v():
    _ladder()
    import w4b2v
    return w4b2v


def _deq(x, y):
    import w4b2s
    return w4b2s._deep_eq(x, y)


# ---- U1-U3. M39: the terminal checkpoint on W4b-2t's mock -------------------------------------------------------------------
def _run(final=None, stop=None, n=3, mk=None, schedule=None):
    c, net = (mk or U._mk)()
    cks = {}
    kw = {} if final is None else dict(final_checkpoint=final)
    res = c.run(t_end=n * T.DT, rain=lambda t: 0.0, V0=net.V_max() * U.F0, on_chunk_start=lambda k, ck: cks.__setitem__(k, ck),
                stop_when=stop, schedule=schedule, **kw)
    return dict(c=c, net=net, res=res, cks=cks, recs=json.loads(json.dumps(c.fb_iterates)), stopped=c.stopped)


def _res_equal(a, b):
    import dataclasses
    bad = []
    for f in dataclasses.fields(a):
        x, y = getattr(a, f.name), getattr(b, f.name)
        if isinstance(x, np.ndarray):
            if not (x.shape == y.shape and x.dtype == y.dtype and x.tobytes() == y.tobytes()):
                bad.append(f.name)
        elif json.dumps(x, sort_keys=True, default=repr) != json.dumps(y, sort_keys=True, default=repr):
            bad.append(f.name)
    return bad


@pytest.fixture(scope="module")
def m39():
    _v()
    return dict(none=_run(None), off=_run(False), on=_run(True),
                stop_on=_run(True, stop=lambda k, info: ("test stop" if k == 1 else None)),
                stop_off=_run(False, stop=lambda k, info: ("test stop" if k == 1 else None)))


def test_U1_M39_off_is_bit_identical_to_a_run_without_the_keyword(m39):
    a, b = m39["none"], m39["off"]
    assert _res_equal(a["res"], b["res"]) == []
    assert json.dumps(a["recs"], sort_keys=True) == json.dumps(b["recs"], sort_keys=True)
    n = len(a["res"].times) - 1
    assert n == 3 and sorted(a["cks"]) == sorted(b["cks"]) == list(range(n))
    assert all(_deq(a["cks"][k], b["cks"][k]) for k in range(n))


def test_U2_M39_on_adds_one_checkpoint_at_the_end_state_and_at_a_stop(m39):
    off, on = m39["off"], m39["on"]
    n = len(on["res"].times) - 1
    assert sorted(on["cks"]) == list(range(n + 1))                           # one more: k = n
    assert all(_deq(on["cks"][k], off["cks"][k]) for k in range(n))          # the earlier ones unchanged
    assert _res_equal(on["res"], off["res"]) == []
    assert json.dumps(on["recs"], sort_keys=True) == json.dumps(off["recs"], sort_keys=True)
    ck, c = on["cks"][n], on["c"]
    assert ck["t"] == float(on["res"].times[-1])
    assert np.asarray(ck["V"]).tobytes() == np.asarray(on["res"].V_seg[-1], float).tobytes()
    assert _deq(ck["subs"], {sid: m.state() for sid, m in c.subs.items()})
    assert _deq(ck["dry"], {sid: m.state() for sid, m in c.dry.items()})
    assert _deq(ck["host"], c.host.snapshot())
    # a stopped run: its extra checkpoint is the state at the stop
    so, sf = m39["stop_on"], m39["stop_off"]
    assert so["stopped"]["reason"] == "test stop" and so["stopped"]["chunk"] == 1
    m = len(so["res"].times) - 1
    assert m == 2 and sorted(so["cks"]) == [0, 1, 2] and sorted(sf["cks"]) == [0, 1]
    assert so["cks"][2]["t"] == float(so["res"].times[-1])
    assert _deq(so["cks"][2]["host"], so["c"].host.snapshot())
    assert all(_deq(so["cks"][k], sf["cks"][k]) for k in range(2))


def test_U2_run_coupled_needs_the_checkpoints_and_no_top_cells_for_M39(tmp_path):
    w = _ladder()
    with pytest.raises(ValueError, match="final_checkpoint"):
        w.run_coupled(None, "rc_fo", None, str(tmp_path), final_checkpoint=True)
    with pytest.raises(ValueError, match="final_checkpoint"):
        w.run_coupled(None, "rc_fo", None, str(tmp_path), final_checkpoint=True, checkpoints=True, top_cells=[(0, 0)])


def test_U3_M38_with_the_terminal_checkpoint_covers_every_chunk(m39):
    import w4b2s as s
    off, on = m39["off"], m39["on"]
    n = len(on["res"].times) - 1
    led_off = s.ledger(s.mock_inputs(off["c"], off["res"], off["cks"], off["recs"]))
    led_on = s.ledger(s.mock_inputs(on["c"], on["res"], on["cks"], on["recs"]))
    assert led_off["identity"]["chunks"] == n - 1 and led_on["identity"]["chunks"] == n
    assert led_on["identity"]["max_abs"] <= 1e-12 and led_on["n_ck"] == n + 1
    assert led_on["R"] == led_off["R"]                                      # R needs only the chunk starts
    bad = copy.deepcopy(on["cks"])                                             # the terminal chunk is checked, not assumed
    sid = on["net"].segments[0].sid
    bad[n]["dry"][sid]["psi"] = np.asarray(bad[n]["dry"][sid]["psi"]) + 1e-6
    lb = s.ledger(s.mock_inputs(on["c"], on["res"], bad, on["recs"]))
    assert lb["identity"]["max_abs"] > 1e-12 and lb["identity"]["at"][0] == n - 1


# ---- U4. halve ----------------------------------------------------------------------------------------------------------------
def _k_sched():
    import w4b2q as q
    z = np.load(os.path.join(q.SRC_K, "coupled.npz"), allow_pickle=True)
    return q.k_schedule(np.asarray(z["times"], float))


def test_U4_halve_keeps_every_boundary_on_the_host_clock():
    v = _v()
    from pids_network.sidecar import parflow_host as ph
    base = _k_sched()
    units = [int(round(x / ph.BASE)) for x in base]
    assert len(base) == 80 and [units[k] % 2 for k in range(74, 80)] == [1] * 6
    s1 = v.halve(base)
    assert len(s1) == 160
    u1 = [int(round(x / ph.BASE)) for x in s1]
    for k, n in enumerate(units):
        assert (u1[2 * k], u1[2 * k + 1]) == (n // 2, n - n // 2), k
    assert (u1[2 * 74], u1[2 * 74 + 1]) == (10416, 10417) and (u1[2 * 75], u1[2 * 75 + 1]) == (8383, 8384)
    assert all(float(ph.rnd(x)) == x and x >= ph.BASE for x in s1)
    assert abs(sum(s1) - sum(base)) <= 1e-12 and sum(u1) == sum(units)
    c0, c1 = np.cumsum(base), np.cumsum(s1)
    assert np.abs(c1[1::2] - c0).max() <= 1e-12                               # every original boundary kept
    for b in (24, 36, 48, 60, 73, 76, 78, 80):                               # the endpoints' boundaries
        assert abs(c1[2 * b - 1] - c0[b - 1]) <= 1e-12
    s2 = v.halve(s1)
    u2 = [int(round(x / ph.BASE)) for x in s2]
    assert len(s2) == 320 and sum(u2) == sum(units) and np.abs(np.cumsum(s2)[3::4] - c0).max() <= 1e-12
    assert all(float(ph.rnd(x)) == x for x in s2)
    assert v.halve([ph.rnd(3e-6)]) == [ph.rnd(1e-6), ph.rnd(2e-6)]
    with pytest.raises(ValueError):
        v.halve([ph.BASE])                                                    # one unit cannot be split


# ---- U5. the arms' arguments ---------------------------------------------------------------------------------------------------
def test_U5_each_arms_arguments_are_the_baselines_with_one_change(tmp_path, monkeypatch):
    v = _v()
    import w4b2s as s
    import w4b_ladder as w
    got = []

    def rec(*a, **k):
        got.append((a, k))
        raise RuntimeError("recorded, not run")
    monkeypatch.setattr(w, "run_coupled", rec)
    s._w_run(str(tmp_path / "s"), log=lambda *x: None)
    recs = {}
    for arm in v.ARMS:
        recs[arm], _wd = v._arm_run(str(tmp_path / "v"), arm, log=lambda *x: None)
    (aW, kW), arms = got[0], dict(zip(v.ARMS, got[1:]))
    change = dict(Wp=(), T=("host_tol_factor",), I=("feedback",), S1=("schedule",), S2=("schedule",))
    for arm, (a_, k_) in arms.items():
        assert repr(a_[:3]) == repr(aW[:3]) and os.path.basename(a_[3]) == arm, arm
        apart = {"log", "log_header", "final_checkpoint", "wall_cap_s"} | set(change[arm])
        js = lambda d: json.dumps({kk: vv for kk, vv in d.items() if kk not in apart}, sort_keys=True, default=repr)
        assert js(k_) == js(kW) and set(k_) == set(kW) | {"final_checkpoint"}, arm
        assert k_["final_checkpoint"] is True and k_["wall_cap_s"] == v.CAP_MIN[arm] * 60.0, arm
        assert k_["log_header"]["arm"] == arm and k_["log_header"]["prereg"] == v.PREREG
        assert recs[arm]["infeasible"] == "stalled: recorded, not run" and recs[arm]["arm"] == arm
    assert v.CAP_MIN == dict(Wp=120, T=240, I=180, S1=120, S2=240)
    assert kW["host_tol_factor"] == 0.01 and arms["T"][1]["host_tol_factor"] == 0.001
    fb = dict(kW["feedback"], tol_p=2e-5, max_iter=24)
    assert kW["feedback"]["tol_p"] == 2e-4 and kW["feedback"]["max_iter"] == 8
    assert json.dumps(arms["I"][1]["feedback"], sort_keys=True) == json.dumps(fb, sort_keys=True)
    assert arms["S1"][1]["schedule"] == v.halve(kW["schedule"]) and arms["S2"][1]["schedule"] == v.halve(v.halve(kW["schedule"]))
    assert kW["schedule"] == _k_sched()
    for arm in v.ARMS:                                                       # the records carry the change and the own schedule
        assert recs[arm]["schedule"] == arms[arm][1]["schedule"] and recs[arm]["cap_min"] == v.CAP_MIN[arm]


# ---- U6. the full-archive identity comparator ----------------------------------------------------------------------------------
NAMES = ("c0000a0", "c0000r1a0", "c0001a0", "c0001r1a0", "c0002a0", "c0003a0", "c0003a1")


def _archive(d, n=4, terminal=False):
    d.mkdir(parents=True, exist_ok=True)
    recs = [dict(k=k, attempt=0, it=it, retained=(it == 1), V_mid_in=[0.1 * k + it, 0.2], Ed=[0.0, 0.0], host=dict(run_name=f"c{k:04d}a0"))
            for k in range(n) for it in range(2)]
    json.dump(dict(names=["fill:0", "fill:1"], band=[43, 44], sids=[0, 1], t_start=0.0, feedback=dict(tol_p=2e-4), schema=dict(version=3),
                   records=recs), open(d / "iterates.json", "w"))
    t = np.linspace(0.0, 0.04, n + 1)
    np.savez(str(d / "coupled.npz"), times=t, V_seg=np.arange(2.0 * (n + 1)).reshape(n + 1, 2), fb_flag=np.zeros(n + 1, bool),
             rows=json.dumps([dict(chunk=k, dS=0.1 * k, name=f"c{k:04d}a0", attempt=0, tol_used=1e-8) for k in range(n)]),
             attempts=json.dumps([[k, 0, "carried step"] for k in range(n)]), ledger=json.dumps(dict(resid=1e-9, chunks=n, wall_s=12.5)),
             press=np.ones((2, 2, 2)), part_names=np.array(["wet:0", "dry:0"], dtype=object), coupler_ledger=json.dumps(dict(rain=1.0)))
    ckd = d / "checkpoints"
    ckd.mkdir(exist_ok=True)
    for k in range(n + (1 if terminal else 0)):
        ck = dict(t=0.01 * k, V=np.array([0.1 * k, 0.2]), subs={0: dict(psi=np.full(3, -0.1 * k), t=0.01 * k)}, host=dict(ic=("pfb", "x"), k=k))
        np.savez(str(ckd / f"c{k + 1:04d}.npz"), ck=np.array(ck, dtype=object))
    for nm in NAMES:
        (d / f"{nm}.out.pftcl").write_bytes(f"deck {nm}\n".encode())
        (d / f"{nm}.out.press.00001.pfb").write_bytes(bytes(range(32)) + nm.encode())
    return d


def _flip(p):
    b = bytearray(open(p, "rb").read())
    b[-1] ^= 1
    open(p, "wb").write(bytes(b))


def test_U6_the_identity_passes_on_W_plus_its_terminal_checkpoint_and_fails_on_any_one_bit(tmp_path):
    v = _v()
    dr = str(_archive(tmp_path / "ref"))
    mk = lambda nm: str(_archive(tmp_path / nm, terminal=True))
    g = v.full_identity(mk("new"), dr)
    assert g["pass_"], g
    assert g["natives"]["compared"] == len(NAMES) and g["checkpoints"]["compared"] == 4 and g["checkpoints"]["terminal"] == "c0005"
    # the host ledger's wall time is a clock reading, not a result
    dn = mk("wall")
    z = dict(np.load(os.path.join(dn, "coupled.npz"), allow_pickle=True))
    z["ledger"] = json.dumps(dict(resid=1e-9, chunks=4, wall_s=99.0))
    np.savez(os.path.join(dn, "coupled.npz"), **z)
    assert v.full_identity(dn, dr)["pass_"]
    # no terminal checkpoint, or two
    assert not v.full_identity(dr, dr)["pass_"]
    dn = mk("two")
    os.link(os.path.join(dn, "checkpoints", "c0005.npz"), os.path.join(dn, "checkpoints", "c0006.npz"))
    assert not v.full_identity(dn, dr)["checkpoints"]["pass_"]
    # a record, a header field
    for i, (f, val) in enumerate((("V_mid_in", [0.1, float(np.nextafter(0.2, 1.0))]), ("retained", True), ("Ed", [0.0, -0.0]))):
        dn = mk(f"rec{i}")
        J = json.load(open(os.path.join(dn, "iterates.json")))
        J["records"][2][f] = val                                             # k = 1, it = 0 (not retained)
        json.dump(J, open(os.path.join(dn, "iterates.json"), "w"))
        assert not v.full_identity(dn, dr)["records"]["pass_"], f
    dn = mk("hdr")
    J = json.load(open(os.path.join(dn, "iterates.json")))
    J["feedback"]["tol_p"] = 2e-5
    json.dump(J, open(os.path.join(dn, "iterates.json"), "w"))
    assert not v.full_identity(dn, dr)["records"]["pass_"]
    # every series of coupled.npz, the ledger rows and the attempts
    for key in ("times", "V_seg", "press", "rows", "attempts", "ledger", "coupler_ledger", "extra"):
        dn = mk(f"z_{key}")
        z = dict(np.load(os.path.join(dn, "coupled.npz"), allow_pickle=True))
        if key == "extra":
            z["extra"] = np.zeros(1)
        elif key in ("rows", "attempts", "ledger", "coupler_ledger"):
            z[key] = str(z[key]).replace("0.1", "0.1000001").replace("carried", "Carried").replace("1e-09", "2e-09").replace("1.0", "1.5")
        else:
            x = np.asarray(z[key]).copy()
            x.flat[1] = np.nextafter(x.flat[1], np.inf)
            z[key] = x
        np.savez(os.path.join(dn, "coupled.npz"), **z)
        assert not v.full_identity(dn, dr)["series"]["pass_"], key
    # a checkpoint's content
    dn = mk("ck")
    np.savez(os.path.join(dn, "checkpoints", "c0002.npz"), ck=np.array(dict(t=0.01, V=np.array([0.1, 0.2]), subs={0: dict(psi=np.full(3, -0.1000001), t=0.01)},
                                                                            host=dict(ic=("pfb", "x"), k=1)), dtype=object))
    assert not v.full_identity(dn, dr)["checkpoints"]["pass_"]
    # every deck and press.00001, and the set of evaluations
    for nm in ("c0000a0", "c0003a1"):
        for suffix in (".out.pftcl", ".out.press.00001.pfb"):
            dn = mk(f"n_{nm}{suffix}")
            _flip(os.path.join(dn, nm + suffix))
            assert not v.full_identity(dn, dr)["natives"]["pass_"], (nm, suffix)
    dn = mk("extra_eval")
    (tmp_path / "extra_eval" / "c0002r1a0.out.pftcl").write_bytes(b"an extra evaluation\n")
    assert not v.full_identity(dn, dr)["natives"]["pass_"]
    dn = mk("missing_press")
    os.remove(os.path.join(dn, "c0001a0.out.press.00001.pfb"))
    assert not v.full_identity(dn, dr)["natives"]["pass_"]


# ---- U7. the contribution reader -----------------------------------------------------------------------------------------------
B_ = 2.0 ** -10                                                            # tau / 9 exactly for TAU = 9 * 2^-10
TAU = 9.0 * B_


def _obs(v=0.0):
    import w4b2q as q
    return {qid: np.full(N_SEG, float(v)) for qid in {o[0] for o in q.OBS}}


def _taus(ses, tau=TAU):
    import w4b2q as q
    out = {}
    for se in ses:
        for qid, level, _k, _c, _cmp in q.OBS:
            for j in (range(N_SEG) if level == "row" else [None]):
                out[(qid, level, j, se)] = dict(tau=tau)
    return out


def _item(items, qid, level, j, se):
    got = [x for x in items if (x["id"], x["level"], x["row"], x["e"]) == (qid, level, j, se)]
    assert len(got) == 1
    return got[0]


def test_U7_read_status_per_endpoint():
    v = _v()
    base = dict(accepted=True, reached=[0.1, 0.2, 0.3], flag_ends=[], rung2_ends=[], ended=None)
    assert [v.read_status(base, e) for e in (0.1, 0.2, 0.3)] == [None] * 3
    assert v.read_status(dict(base, accepted=False), 0.1) == "not accepted"
    f = dict(base, flag_ends=[0.2])
    assert [v.read_status(f, e) for e in (0.1, 0.2, 0.3)] == [None, "flag", "flag"]   # a flagged chunk ending at e counts
    rg = dict(base, rung2_ends=[0.25])
    assert [v.read_status(rg, e) for e in (0.1, 0.2, 0.3)] == [None, None, "rung"]
    for why in ("cap", "flag", "stop"):
        st = dict(base, reached=[0.1], ended=why)
        assert [v.read_status(st, e) for e in (0.1, 0.2)] == [None, why]
    assert v.read_status(dict(base, accepted=False, flag_ends=[0.05], rung2_ends=[0.05]), 0.1) == "not accepted"
    assert v.read_status(dict(base, flag_ends=[0.05], rung2_ends=[0.05]), 0.1) == "flag"
    # the arm's info from its series
    t = np.array([0.0, 0.05, 0.1, 0.15, 0.2])
    inf = v.arm_info(t, np.array([False, False, False, True, False]), rung2_chunks=[3], stopped=None, infeasible=None, accepted=True,
                     endpoints=(0.1, 0.2))
    assert inf["reached"] == [0.1, 0.2] and inf["flag_ends"] == [0.15] and inf["rung2_ends"] == [0.2] and inf["ended"] is None
    t2 = t[:3]
    for stopped, infeasible, want in ((dict(reason="flagged"), None, "flag"), (dict(reason="wall_cap"), None, "cap"), (None, "stalled: x", "stop")):
        inf = v.arm_info(t2, np.zeros(3, bool), rung2_chunks=[], stopped=stopped, infeasible=infeasible, accepted=True, endpoints=(0.1, 0.2))
        assert inf["reached"] == [0.1] and inf["ended"] == want


def test_U7_the_contributions_the_budget_and_the_categories():
    v = _v()
    ses = ("0.083328", "0.166656")
    obs = {arm: {se: _obs() for se in ses} for arm in ("W", "T", "I", "S1")}
    reads = {arm: {se: None for se in ses} for arm in ("T", "I", "S1")}
    clo = {}
    items = v.items_of(obs, _taus(ses), reads, clo)
    assert len(items) == 2 * 225
    cats = {x["category"] for x in items}
    assert cats == {"within budget", "not comparable"}
    assert all(x["category"] == "not comparable" for x in items if x["id"] == "A_net")
    x0 = _item(items, "V_F", "total", None, ses[0])
    assert x0["b"] == B_ and x0["sigma"] == 0.0 and x0["contrib"]["T"] == dict(e=0.0, why=None)
    # exactly b is within; one ulp above is sensitive, named with e / tau
    obs["T"][ses[0]]["V_F"][3] = B_
    obs["S1"][ses[0]]["P"][5] = float(np.nextafter(B_, 1.0))
    items = v.items_of(obs, _taus(ses), reads, clo)
    assert _item(items, "V_F", "total", None, ses[0])["category"] == "within budget"
    assert _item(items, "V_F", "row", 3, ses[0])["category"] == "within budget"
    xs = _item(items, "P", "row", 5, ses[0])
    assert xs["category"] == "sensitive (S1)" and xs["sources"][0][0] == "S1" and abs(xs["sources"][0][1] - 1.0 / 9.0) < 1e-12
    assert abs(_item(items, "V_F", "total", None, ses[0])["sigma"] - B_) <= 0.0
    # the closure
    clo[("ii_in", "total", None, ses[1])] = TAU / 3.0 * 1.0000001
    clo[("ii_out", "total", None, ses[1])] = TAU / 3.0
    items = v.items_of(obs, _taus(ses), reads, clo)
    assert _item(items, "ii_in", "total", None, ses[1])["category"] == "not within budget on closure"
    assert _item(items, "ii_out", "total", None, ses[1])["category"] == "within budget"
    # not read, and sensitive before not read
    reads["T"][ses[1]] = "flag"
    obs["I"][ses[1]]["V_F"][0] = 2 * B_
    items = v.items_of(obs, _taus(ses), reads, clo)
    xn = _item(items, "P", "total", None, ses[1])
    assert xn["category"] == "not read (T)" and xn["not_read"] == {"T": "flag"} and xn["sigma"] is None
    xb = _item(items, "V_F", "row", 0, ses[1])
    assert xb["category"] == "sensitive (I)" and xb["not_read"] == {"T": "flag"}
    xc = _item(items, "ii_in", "total", None, ses[1])
    assert xc["category"] == "not within budget on closure" and xc["not_read"] == {"T": "flag"}
    # the named items
    nm = {(x["id"], x["level"], x["e"]) for x in items if x["named"]}
    assert ("V_F", "total", ses[1]) in nm and ("depth_mm", "mean", ses[1]) in nm and ("V_F", "total", ses[0]) not in nm
    assert not any(x["named"] for x in items if x["id"] == "iv_out")       # (iv) out from 0.208 d
    assert v.named("iv_out", "0.20831999999999998") and v.named("iv_out", "0.374982") and not v.named("iv_out", "0.166656")
    # no tau: not comparable
    tz = _taus(ses)
    tz[("P", "total", None, ses[0])] = dict(tau=None)
    assert _item(v.items_of(obs, tz, reads, clo), "P", "total", None, ses[0])["category"] == "not comparable"


# ---- U8. the event reader ------------------------------------------------------------------------------------------------------
def test_U8_the_event_reader_states_budget_and_bracket():
    v = _v()
    tau = 3.0 * 2.0 ** -8                                                   # tau / 3 and tW + tau / 3 exact
    tW = 0.125
    rd = dict(T=None, I=None, S1=None)
    x = v.event_item("onset", (tW, None), dict(T=(tW + tau / 3.0, None), I=(tW, None), S1=(tW - 0.001, None)), tau, rd, dt_base=0.003472)
    assert x["category"] == "within budget" and x["b"] == tau / 3.0
    assert x["arms"]["T"]["e"] == pytest.approx(tau / 3.0) and x["arms"]["I"]["e"] == 0.0
    assert x["arms"]["S1"]["bracket"] == "within W's detection bracket"
    x = v.event_item("onset", (tW, None), dict(T=(tW + tau / 3.0 + 1e-9, None), I=(tW, None), S1=(tW - 0.0036, None)), tau, rd, dt_base=0.003472)
    assert x["category"] == "sensitive (T)" and x["arms"]["S1"]["bracket"] == "outside W's detection bracket"
    assert x["arms"]["T"]["bracket"] is None                                # the label is S1's and S2's only
    x = v.event_item("onset", (tW, None), dict(T=(tW, None), I=(None, None), S1=(tW + 0.001, None)), tau, rd, dt_base=0.003472)
    assert x["category"] == "sensitive (I: state)" and x["arms"]["S1"]["bracket"] == "outside W's detection bracket"
    x = v.event_item("onset", (None, None), dict(T=(None, None), I=(None, None), S1=(None, None)), tau, rd)
    assert x["category"] == "jointly censored"
    x = v.event_item("depletion", (None, "dry at t_a"), dict(T=(None, "dry at t_a"), I=(None, "dry at t_a"), S1=(None, "dry at t_a")), tau, rd)
    assert x["category"] == "no event on either"
    x = v.event_item("depletion", (None, "ponded at t_b"), dict(T=(0.3, "depleted"), I=(None, "ponded at t_b"), S1=(None, "ponded at t_b")), tau, rd)
    assert x["category"] == "sensitive (T: state)"
    x = v.event_item("onset", (tW, None), dict(T=(tW, None), I=(tW, None), S1=(tW, None)), tau, dict(rd, T="flag"))
    assert x["category"] == "not read (T)" and x["arms"]["T"] == dict(read=False, why="flag")
    x = v.event_item("onset", (tW, None), dict(T=(tW, None), I=(tW + 0.5, None), S1=(tW, None)), tau, dict(rd, T="flag"))
    assert x["category"] == "sensitive (I)"
    x = v.event_item("onset", (tW, None), dict(T=(tW, None), I=(tW, None), S1=(tW, None)), None, rd)
    assert x["category"] == "no τ"


# ---- U9. the package reading, S2's trigger and reading, the predictions -------------------------------------------------------
def _it(cat, comparable=True, e_S=0.0, S1_why=None, qid="P", se="0.083328", named=False):
    return dict(id=qid, level="total", row=None, e=se, tau=TAU, b=B_, comparable=comparable, category=cat, named=named,
                not_read=({} if not cat.startswith("not read") else {"T": "flag"}), contrib=dict(S1=dict(e=e_S, why=S1_why)),
                values=dict(S1=0.0), W=0.0)


def test_U9_the_package_reading():
    v = _v()
    ok = [_it("within budget"), _it("not comparable", comparable=False)]
    ev_ok = [dict(category="within budget"), dict(category="jointly censored"), dict(category="no event on either")]
    assert v.package_reading(ok, ev_ok, identity=True)["reading"] == "within budget"
    assert v.package_reading(ok, ev_ok, identity=False)["reading"] == "not readable (identity)"
    ex = ok + [_it("sensitive (S1)", qid="V_F"), _it("not within budget on closure", qid="ii_in", se="0.20831999999999998", named=True)]
    pr = v.package_reading(ex, ev_ok + [dict(category="sensitive (I: state)", id="E1_onset", row=3)], identity=True)
    assert pr["reading"] == "within budget except 3 items" and len(pr["exceptions"]) == 3 and len(pr["named_exceptions"]) == 1
    pr = v.package_reading(ex + [_it("not read (T)")], ev_ok, identity=True)
    assert pr["reading"] == "incomplete (T)"
    assert v.package_reading(ok, ev_ok + [dict(category="not read (S1 | T)", not_read={"T": "cap", "S1": "flag"})], identity=True)["reading"] == "incomplete (S1 | T)"


def test_U9_S2s_trigger_and_reading():
    v = _v()
    items = [_it("within budget", e_S=B_), _it("sensitive (S1)", comparable=False, e_S=2 * B_)]
    assert not v.s2_trigger(items)["triggered"]                              # exactly b, and a non-comparable item
    items.append(_it("sensitive (S1)", e_S=2 * B_, S1_why="flag"))
    assert not v.s2_trigger(items)["triggered"]                              # S1 not read there
    items.append(_it("sensitive (S1)", qid="V_F", e_S=float(np.nextafter(B_, 1.0))))
    tr = v.s2_trigger(items)
    assert tr["triggered"] and tr["n"] == 1 and tr["items"][0]["id"] == "V_F"
    rd = v.s2_reading(e_S=4e-3, s1=1.0, s2=1.001)
    assert rd["reading"] == "decreasing" and rd["ratio"] == pytest.approx(0.25)
    assert v.s2_reading(e_S=4e-3, s1=1.0, s2=1.004)["reading"] == "not decreasing"
    assert v.s2_reading(e_S=4e-3, s1=1.0, s2=None)["reading"] == "not read"


def _E(**kw):
    arm = lambda **x: dict(dict(ran=True, acceptance="accepted", accepted=True, reached_t_b=True, flagged=[], rung2_chunks=[],
                                Ed_zero=True, far_closures=(30, 30), far_reopenings=(30, 30), intake={"0.083328": 0.1e-3, "0.374982": 0.2e-3}), **x)
    E = dict(arms={a: arm() for a in ("Wp", "T", "I", "S1")},
             items=[dict(id="V_F", level="total", row=None, e="0.166656", tau=TAU, b=B_, comparable=True, named=True,
                         contrib=dict(T=dict(e=B_ / 2, why=None), I=dict(e=B_ / 3, why=None), S1=dict(e=2 * B_, why=None)))],
             events=[dict(id="E1_onset", row=0, b=TAU / 3, arms=dict(S1=dict(read=True, state="observed", base_state="observed", e=TAU / 4)))],
             trigger=dict(triggered=True, n=1), s2=dict(ran=True, readings=[dict(reading="decreasing")]))
    E.update(kw)
    return E


def test_U9_the_predictions_are_scored_from_the_readings():
    v = _v()
    B, Wp = dict(all_pass=True), dict(identity=dict(pass_=True), M38=dict(chunks=80, max_abs=1e-15))
    P = v.score_predictions(B, Wp, _E())
    assert [k for k, x in P.items() if x["hit"] is not True] == [], P
    E = _E()
    E["arms"]["T"]["rung2_chunks"] = [40]
    E["arms"]["I"]["flagged"] = [50]
    E["arms"]["S1"]["Ed_zero"] = False
    E["items"][0]["contrib"]["T"]["e"] = 2 * B_
    E["events"][0]["arms"]["S1"]["e"] = TAU / 2
    P = v.score_predictions(B, Wp, E)
    assert {k for k, x in P.items() if x["hit"] is False} == {"P3", "P4", "P6", "P10", "P12"}
    E = _E(trigger=dict(triggered=False, n=0), s2=dict(ran=False))
    E["items"][0]["contrib"]["S1"]["e"] = B_
    P = v.score_predictions(B, Wp, E)
    assert P["P8"]["hit"] is False and P["P9"]["hit"] is False and P["P11"]["hit"] is None
    E = _E()
    E["arms"]["T"]["far_closures"] = (29, 30)
    E["arms"]["I"]["intake"] = {"0.374982": 1.0e-3}
    E["arms"]["S1"].update(far_reopenings=(0, 0))
    P = v.score_predictions(dict(all_pass=False), dict(identity=dict(pass_=True), M38=dict(chunks=79, max_abs=1e-15)), E)
    assert {k for k, x in P.items() if x["hit"] is False} == {"P1", "P2", "P12", "P13"}


# ---- U10. the readers on a refined grid ------------------------------------------------------------------------------------------
def test_U10_endpoints_events_and_the_chunk_count_on_split_chunks(monkeypatch):
    v = _v()
    import w4b2q as q
    import w4b2r as r
    base = _k_sched()
    tW = np.concatenate([[0.0], np.cumsum(base)])
    tS = np.concatenate([[0.0], np.cumsum(v.halve(base))])
    assert q.reached_endpoints(tW) == q.reached_endpoints(tS) == list(q.ENDPOINTS)
    assert [r._ix(tS, e) for e in q.ENDPOINTS] == [2 * r._ix(tW, e) for e in q.ENDPOINTS] == [48, 72, 96, 120, 146, 152, 156, 160]
    assert v.own_schedule_equal(tS, v.halve(base)) and not v.own_schedule_equal(tS, base + base) and not v.own_schedule_equal(tW, v.halve(base))
    # an onset detected one refined boundary earlier, inside the baseline's detection bracket
    ramp = lambda t: np.clip((t - 0.05) / 0.1, 0.0, None)[:, None] * np.ones((1, 2))
    thr = 0.48                                                               # crossed at t = 0.098: in the first half of W's chunk 28
    eW, eS = r.events(tW, ramp(tW), thr, q.T_A, q.T_B), r.events(tS, ramp(tS), thr, q.T_A, q.T_B)
    oW, oS = eW["onset"][0], eS["onset"][0]
    i = r._ix(tW, oW)
    assert oS <= oW and oW - (tW[i] - tW[i - 1]) < oS
    x = v.event_item("onset", (oW, None), dict(T=(oW, None), I=(oW, None), S1=(oS, None)), 0.02, dict(T=None, I=None, S1=None),
                     dt_base=float(tW[i] - tW[i - 1]))
    assert x["arms"]["S1"]["bracket"] == "within W's detection bracket"
    assert abs(v.dt_before(tW, oW) - (tW[i] - tW[i - 1])) <= 0.0
    # the E reader takes the arm's own chunk count (W4b-2s's rep_obs_at caps it at 80)
    seen = {}
    monkeypatch.setattr(q, "rep_books", lambda kdir: dict(t=tS))
    monkeypatch.setattr(q, "meters_from_npz", lambda path, n: seen.setdefault("n", n) and [None] * n)
    monkeypatch.setattr(q, "rep_metered_at", lambda bk, cc, i: (seen.setdefault("i", []).append(i), None)[1])
    monkeypatch.setattr(q, "_obs_rep", lambda at, mt: {})
    at = {str(e): dict(net_rows=None, net_resid_rows=np.zeros(19), cvs=dict(fill_system=dict(resid=0.0), domain=dict(resid=0.0)), T=np.zeros(19))
          for e in q.ENDPOINTS}
    v.obs_at("x", at, "m.npz", True)
    assert seen["n"] == 160 and seen["i"] == [48, 72, 96, 120, 146, 152, 156, 160]


def _mk_flag():
    c, net, cfg, h = _chain("pad", "loam", T.WT, 0.21, host=T._resp(), feedback=dict(host=True, on_limit="flag"), archive_iterates=True,
                            exchange_correction=True, water_limited=True, correction_wall="capped", wet_gain_diag=True)
    c.dt_h = T.DT
    return c, net


def test_U10_M38_on_a_forced_split_schedule_with_the_terminal_checkpoint():
    _v()
    import w4b2s as s
    sched = [T.DT / 2.0] * 4 + [T.DT]
    x = _run(True, n=3, mk=_mk_flag, schedule=sched)
    n = len(x["res"].times) - 1
    assert n == 5 and np.abs(np.diff(x["res"].times) - np.array(sched)).max() <= 1e-15 and sorted(x["cks"]) == list(range(6))
    led = s.ledger(s.mock_inputs(x["c"], x["res"], x["cks"], x["recs"]))
    assert led["identity"]["chunks"] == 5 and led["identity"]["max_abs"] <= 1e-12


# ---- U11. the rung reader --------------------------------------------------------------------------------------------------------
def _pfidb(path, kv):
    lines = [str(len(kv))]
    for k, val in kv.items():
        lines += [str(len(k)), k, str(len(val)), val]
    open(path, "w").write("\n".join(lines) + "\n")


def _rung_archive(d, rungs, factor, deck_tol=None):
    from pids_network.sidecar import parflow_host as ph
    d.mkdir(parents=True, exist_ok=True)
    rows, att = [], []
    for k, a in enumerate(rungs):
        nm = f"c{k:04d}a{a}"
        tol = ph.ladder_settings(a, 1.0, 1e-6, 5, factor)[1]
        rows.append(dict(chunk=k, attempt=a, name=nm, tol_used=tol))
        att.append([k, a, ph.LADDER_NAMES[a]])
        _pfidb(d / f"{nm}.pfidb", {"Solver.Nonlinear.ResidualTol": repr(tol if deck_tol is None or k != 1 else deck_tol)})
    np.savez(str(d / "coupled.npz"), times=np.linspace(0.0, 0.01 * len(rungs), len(rungs) + 1), rows=json.dumps(rows), attempts=json.dumps(att))
    return str(d)


def test_U11_the_rung_reader(tmp_path):
    v = _v()
    g = v.rungs(_rung_archive(tmp_path / "a", [0, 1, 0, 3], 0.001), 0.001)
    assert g["pass_"] and g["rung2_chunks"] == [] and g["counts"] == {"0": 2, "1": 1, "3": 1}
    assert [x["deck_tol"] for x in g["chunks"]] == [1e-9, 1e-9, 1e-9, 1e-9]
    g = v.rungs(_rung_archive(tmp_path / "b", [0, 2, 0, 2], 0.001), 0.001)
    assert g["pass_"] and g["rung2_chunks"] == [1, 3] and g["chunks"][1]["deck_tol"] == pytest.approx(1e-8)
    assert not v.rungs(_rung_archive(tmp_path / "c", [0, 0], 0.001), 0.01)["pass_"]          # the factor is checked
    assert not v.rungs(_rung_archive(tmp_path / "d", [0, 0, 0], 0.001, deck_tol=1e-8), 0.001)["pass_"]   # each deck is read
    dd = _rung_archive(tmp_path / "e", [0, 0, 0], 0.001)
    z = dict(np.load(os.path.join(dd, "coupled.npz"), allow_pickle=True))
    z["attempts"] = json.dumps([[0, 0, "carried step"], [1, 2, "tol 1e-5"], [2, 0, "carried step"]])
    np.savez(os.path.join(dd, "coupled.npz"), **z)
    assert not v.rungs(dd, 0.001)["pass_"]                                   # attempts and rows must agree
    import w4b2s as s
    gW = v.rungs(os.path.join(s.OUT, "W"), 0.01)                             # W4b-2s's W: 80 chunks at rung 0, ResidualTol 1e-8
    assert gW["pass_"] and gW["counts"] == {"0": 80} and gW["rung2_chunks"] == [] and {x["deck_tol"] for x in gW["chunks"]} == {1e-8}


# ==== Codex review 2026-10-29: the reader repair (U12) and the archive supplement's readers (U13-U15). Written before the code. ====
# ---- U12. the package reading sees an unread arm behind a sensitivity (review §5) --------------------------------------------
def test_U12_an_unread_arm_behind_a_sensitivity_makes_the_package_incomplete():
    v = _v()
    it = v.categorize({"T": dict(e=None, why="flag"), "I": dict(e=0.0, why=None), "S1": dict(e=1.0, why=None)}, c_=0.0, tau=0.9,
                      comparable=True, b=0.1)
    assert it["category"] == "sensitive (S1)" and it["not_read"] == {"T": "flag"}          # deviation 1 (c): the label kept
    it.update(id="P", level="total", row=None, e="0.083328", named=False, comparable=True)
    pr = v.package_reading([it], [], identity=True)                          # Codex's counterexample
    assert pr["reading"] == "incomplete (T)" and pr["n_not_read"] == 1 and pr["not_read_arms"] == ["T"]
    assert len(pr["exceptions"]) == 1 and pr["exceptions"][0]["category"] == "sensitive (S1)"      # the sensitivity stays listed
    cl = v.categorize({"T": dict(e=0.0, why=None), "I": dict(e=None, why="cap"), "S1": dict(e=0.0, why=None)}, c_=1.0, tau=0.9,
                      comparable=True, b=0.1)
    assert cl["category"] == "not within budget on closure"
    cl.update(id="ii_in", level="total", row=None, e="0.083328", named=False, comparable=True)
    assert v.package_reading([cl], [], identity=True)["reading"] == "incomplete (I)"
    tau = 3.0 * 2.0 ** -8
    ev = v.event_item("onset", (0.125, None), dict(T=(0.125, None), I=(0.5, None), S1=(0.125, None)), tau, dict(T="flag", I=None, S1=None))
    assert ev["category"] == "sensitive (I)" and ev["not_read"] == {"T": "flag"}
    pr = v.package_reading([], [dict(ev, id="E1_onset", row=0)], identity=True)
    assert pr["reading"] == "incomplete (T)" and len(pr["exceptions"]) == 1
    ok = v.categorize({"T": dict(e=0.0, why=None), "I": dict(e=0.0, why=None), "S1": dict(e=1.0, why=None)}, c_=0.0, tau=0.9,
                      comparable=True, b=0.1)
    ok.update(id="P", level="total", row=None, e="0.083328", named=False, comparable=True)
    assert v.package_reading([ok], [], identity=True)["reading"] == "within budget except 1 items"   # unchanged when every arm is read
    nc = v.categorize({"T": dict(e=None, why="flag"), "I": dict(e=0.0, why=None), "S1": dict(e=0.0, why=None)}, c_=0.0, tau=0.9,
                      comparable=False, b=0.1)
    nc.update(id="A_net", level="total", row=None, e="0.083328", named=False, comparable=False)
    assert v.package_reading([ok, nc], [], identity=True)["reading"] == "within budget except 1 items"   # non-comparable: out of the pool


# ---- U13. the paired detection brackets (review §4) --------------------------------------------------------------------------
def test_U13_the_paired_bracket_bounds_the_signed_difference_and_reads_it_against_the_budget():
    v = _v()
    h = 2.0 ** -8                                                            # exact grid
    x = v.paired_bracket(t_arm=10 * h, dt_arm=h, t_base=12 * h, dt_base=2 * h, b=0.5 * h)
    assert x["lo"] == pytest.approx(9 * h - 12 * h) and x["hi"] == pytest.approx(10 * h - 10 * h)
    assert x["reading"] == "unresolved"                                      # (-3h, 0) overlaps [-b, b]
    x = v.paired_bracket(t_arm=4 * h, dt_arm=h, t_base=12 * h, dt_base=2 * h, b=0.5 * h)
    assert x["hi"] == pytest.approx(-6 * h) and x["reading"] == "resolved beyond budget"
    x = v.paired_bracket(t_arm=16 * h, dt_arm=h, t_base=12 * h, dt_base=2 * h, b=0.5 * h)
    assert x["lo"] == pytest.approx(3 * h) and x["reading"] == "resolved beyond budget"
    x = v.paired_bracket(t_arm=12 * h, dt_arm=0.25 * h, t_base=12 * h, dt_base=0.25 * h, b=0.5 * h)
    assert (x["lo"], x["hi"]) == (pytest.approx(-0.25 * h), pytest.approx(0.25 * h)) and x["reading"] == "within the bracket-based budget"
    x = v.paired_bracket(t_arm=12 * h, dt_arm=0.5 * h, t_base=12 * h, dt_base=0.5 * h, b=0.5 * h)
    assert x["reading"] == "within the bracket-based budget"                 # the open ends: |d| < b
    x = v.paired_bracket(t_arm=12 * h, dt_arm=h, t_base=12 * h, dt_base=2 * h, b=0.5 * h)
    assert x["reading"] == "unresolved"                                      # equal detection times, wider brackets: not proof
    assert v.paired_bracket(t_arm=None, dt_arm=h, t_base=12 * h, dt_base=h, b=h)["reading"] is None
    assert v.paired_bracket(t_arm=12 * h, dt_arm=h, t_base=12 * h, dt_base=h, b=None)["reading"] == "no budget"


# ---- U14. the all-item S2 comparison (review §2) -----------------------------------------------------------------------------
def test_U14_the_all_item_comparison_signs_the_three_differences_and_counts_without_rescoring():
    v = _v()
    se = "0.166656"
    rows = lambda a: np.asarray(a, float)

    def item(qid, level, row, cat, tau=0.9):
        return dict(id=qid, level=level, row=row, e=se, tau=tau, b=(None if tau is None else tau / 9.0), comparable=True, category=cat, named=False)
    oW = {se: dict(P=rows([1.0, 2.0]), V_F=rows([0.0, 0.0]))}
    o1 = {se: dict(P=rows([1.05, 2.5]), V_F=rows([0.06, 0.0]))}
    o2 = {se: dict(P=rows([1.12, 2.6]), V_F=rows([0.11, -0.2]))}
    items = [item("P", "row", 0, "within budget"), item("P", "row", 1, "sensitive (S1)"), item("V_F", "row", 0, "within budget"),
             item("V_F", "row", 1, "within budget"), item("V_F", "total", None, "within budget", tau=None),
             dict(item("P", "total", None, "not comparable"), comparable=False)]
    out = v.s2_all(items, oW, o1, o2)
    X = {(x["id"], x["row"]): x for x in out["items"]}
    assert len(out["items"]) == 4                                            # comparable with a tau only
    p0 = X[("P", 0)]
    assert (p0["d1"], p0["d21"], p0["d2"]) == (pytest.approx(0.05), pytest.approx(0.07), pytest.approx(0.12))
    assert p0["over_W2"] and not p0["over_21"] and not p0["reversal"] and p0["category"] == "within budget"
    assert X[("P", 1)]["reversal"] is False and X[("P", 1)]["over_W2"]
    assert X[("V_F", 1)]["over_21"] and X[("V_F", 1)]["over_W2"] and X[("V_F", 1)]["d1"] == 0.0
    c = out["counts"]
    assert c["passing_over_W2"] == 3 and c["passing_over_21"] == 1 and c["sensitive_reversals"] == 0
    assert c["passing_over_W2_by_id"] == {"P": 1, "V_F": 2}
    o2r = {se: dict(P=rows([1.12, 2.4]), V_F=rows([0.11, -0.2]))}
    assert v.s2_all(items, oW, o1, o2r)["counts"]["sensitive_reversals"] == 1    # S1 -> S2 turns back toward W
    assert [x["category"] for x in out["items"]] == ["within budget", "sensitive (S1)", "within budget", "within budget"]   # no re-scoring


# ---- U15. the accepted native steps (review §3) ------------------------------------------------------------------------------
def test_U15_the_accepted_steps_are_read_from_the_ledger_rows_not_the_evaluations():
    v = _v()
    rows = [dict(dt=0.004, native=dict(steps=3, t=[0.001, 0.0023, 0.004], nni=[2, 2, 1])),
            dict(dt=0.002, native=dict(steps=2, t=[0.0013, 0.002], nni=[2, 2]))]
    a = v.accepted_steps(rows)
    assert a["chunks"] == 2 and a["steps"] == 5 and a["nni"] == 9
    assert a["steps_per_chunk"] == dict(min=2, median=2.5, max=3)
    assert a["h_min"] == pytest.approx(0.0007) and a["h_max"] == pytest.approx(0.0017)
    assert a["first_over_dt"]["median"] == pytest.approx((0.25 + 0.65) / 2) and a["one_step_chunks"] == 0
    import w4b2s as s
    _z, rW = v.q._ledger_rows(os.path.join(s.OUT, "W"))                     # W4b-2s's W: the accepted runs only
    aW = v.accepted_steps(rW)
    assert aW["chunks"] == 80 and aW["steps"] == 366
