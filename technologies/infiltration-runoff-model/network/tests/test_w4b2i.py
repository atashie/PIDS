"""W4b-2i (prereg docs/plans/2026-10-29-W4b-2i-inner-integrators-prereg.md §2.5 as amended §9-4): M40 the sub-models' step record
(U1, U2, U12, U16), M41' the host step cap (U3, U9) and its clock (U10), M42 the network substeps (U11), the arms' arguments (U4),
the identity comparator (U5, U13), the per-arm categories and the package reading (U6), the attribution (U7, U15), the M40
reader (U8) and the rung rule (U14). M41 (the step fraction) is withdrawn (§9-2): U3 tests M41' in its place.

Synthetic inputs, W4b-2t's, W4b-2w's and W4b-2c's mocks, and synthetic archives; no ParFlow. Written before the code. U4 reads
K_fo's coupled.npz (the forced schedule), read only."""
import contextlib
import copy
import json
import os

import numpy as np
import pytest

import test_w4b2t as U
import test_w4b2w as T
from test_w4b2w import _mock, _retained, _set_wall
from test_w4b_extensions import _ladder                                  # noqa: E402

N_SEG = 19


def _i():
    _ladder()
    import w4b2i
    return w4b2i


def _v():
    _ladder()
    import w4b2v
    return w4b2v


def _deq(x, y):
    import w4b2s
    return w4b2s._deep_eq(x, y)


@contextlib.contextmanager
def _coupler_kw(**extra):
    """Every Coupler built inside takes `extra` unless given explicitly (the W4b-2w mock does not forward Coupler keywords)."""
    from pids_network.sidecar import coupler as cmod
    orig = cmod.Coupler.__init__

    def init(self, *a, **kw):
        for key, val in extra.items():
            kw.setdefault(key, val)
        orig(self, *a, **kw)
    cmod.Coupler.__init__ = init
    try:
        yield
    finally:
        cmod.Coupler.__init__ = orig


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


def _final_states(c):
    return dict(subs={sid: m.state() for sid, m in c.subs.items()}, dry={sid: m.state() for sid, m in c.dry.items()})


def _cks_list(cks, c):
    """The chunk-start states c_1..c_n and the end state (M39's terminal checkpoint) as one list of n + 1."""
    return [cks[k] for k in sorted(cks)] + [_final_states(c)]


# ---- U1. M40 off and on: bit-identical on W4b-2t's mock --------------------------------------------------------------------------------
def _run_t(rec=None, n=3):
    kw = {} if rec is None else dict(substep_record=rec)
    c, net = U._mk(**kw)
    cks = {}
    res = c.run(t_end=n * T.DT, rain=lambda t: 0.0, V0=net.V_max() * U.F0, on_chunk_start=lambda k, ck: cks.__setitem__(k, ck))
    return dict(c=c, net=net, res=res, cks=cks, recs=json.loads(json.dumps(c.fb_iterates)))


@pytest.fixture(scope="module")
def m40t():
    _i()
    return dict(none=_run_t(None), off=_run_t(False), on=_run_t(True))


def test_U1_M40_off_and_on_are_bit_identical_to_a_run_without_the_keyword(m40t):
    a = m40t["none"]
    for key in ("off", "on"):
        b = m40t[key]
        assert _res_equal(a["res"], b["res"]) == [], key
        assert json.dumps(a["recs"], sort_keys=True) == json.dumps(b["recs"], sort_keys=True), key
        assert sorted(a["cks"]) == sorted(b["cks"]) and all(_deq(a["cks"][k], b["cks"][k]) for k in a["cks"]), key
        assert _deq(_final_states(a["c"]), _final_states(b["c"])), key
    assert m40t["none"]["c"].m40_arrays() is None and m40t["off"]["c"].m40_arrays() is None
    z = m40t["on"]["c"].m40_arrays()
    assert sorted(z) == ["m40_booked", "m40_names", "m40_other", "m40_proposal"]
    n = len(m40t["on"]["res"].times) - 1
    from pids_network.exchange.radial import M40_FIELDS
    assert z["m40_booked"].shape == (n, N_SEG, 2, len(M40_FIELDS)) and z["m40_proposal"].shape == z["m40_booked"].shape
    assert z["m40_booked"].dtype == np.float64 and z["m40_other"].shape[0] == n
    # the hook is kept out of the state, the checkpoints and the controller
    c = m40t["on"]["c"]
    for m in list(c.subs.values()) + list(c.dry.values()):
        assert "steplog" not in m.state()


# ---- U2. M40's counts on a synthetic march ------------------------------------------------------------------------------------------------
def _model(psi=-0.02):
    from pids_network.exchange.radial import RadialRichards
    from pids_network.sidecar import parflow_host as ph
    from test_w4b2 import _rc_cfg
    m = RadialRichards(ph.vg_of(_rc_cfg("loam")), 0.1, 0.12, n=12, geometry="planar")
    m.set_initial(psi)
    return m


def test_U2_the_step_log_counts_a_capped_march_its_truncation_and_a_failure():
    from pids_network.exchange.radial import StepLog, M40_FIELDS, march_fields
    F = {f: i for i, f in enumerate(M40_FIELDS)}
    m = _model()
    m.steplog = StepLog()
    m.steplog.role = "contact"
    m.dt = 1.0                                                                 # a carried step far above the cap
    T_ = 0.003472
    m.advance_to(T_, ("flux", 1e-5), ("dirichlet", -150.0), dt_max_frac=1.0 / 64)
    (kind, mar), = m.steplog.events
    assert kind == "march" and mar["role"] == "contact" and mar["dt_in"] == 1.0 and mar["cap"] == pytest.approx(T_ / 64, rel=1e-15)
    x = march_fields([mar])
    st = mar["steps"]
    assert x[F["n_acc"]] == sum(1 for s in st if s[1]) == m.n_steps and x[F["n_fail"]] == 0
    assert x[F["n_cap"]] == sum(1 for s in st if s[1] and s[4] and not s[3]) >= 1           # the first step is capped
    assert st[0][4] is True and st[0][0] == pytest.approx(T_ / 64, rel=1e-15)
    assert x[F["h_sum"]] == pytest.approx(T_, abs=1e-12) and x[F["dt_out"]] == m.dt and x[F["n_sub"]] == 0
    assert x[F["h_min"]] == min(s[0] for s in st if s[1]) and x[F["h_max"]] == max(s[0] for s in st if s[1])
    assert x[F["role"]] == 0 and x[F["n_trunc"]] == sum(1 for s in st if s[1] and s[3])
    # a failed step: counted in n_fail and n_cap_att, not in n_acc or n_cap
    m2 = _model()
    m2.steplog = StepLog()
    m2.dt = 1.0
    orig, state = m2._newton, dict(n=0)

    def newton(*a, **k):
        state["n"] += 1
        if state["n"] == 1:
            psi, Q, it, ok = orig(*a, **k)
            return psi, Q, it, False
        return orig(*a, **k)
    m2._newton = newton
    m2.advance_to(T_, ("flux", 1e-5), ("dirichlet", -150.0), dt_max_frac=1.0 / 64)
    (_, mar2), = m2.steplog.events
    x2 = march_fields([mar2])
    assert x2[F["n_fail"]] == 1 == m2.n_fail and x2[F["n_acc"]] == m2.n_steps
    assert mar2["steps"][0][1] is False and mar2["steps"][0][4] is True
    assert x2[F["n_cap_att"]] == x2[F["n_cap"]] + 1
    assert x2[F["h_sum"]] == pytest.approx(T_, abs=1e-12)
    # a restore is marked; a march with no hook is not recorded
    m.restore(m.state())
    assert m.steplog.events[-1] == ["restore", "restore"]
    m3 = _model()
    m3.advance_to(T_, ("flux", 1e-5), ("dirichlet", -150.0))
    assert m3.steplog is None


def test_U2_a_replay_is_logged_with_its_subdivisions_and_no_cap_reading():
    from pids_network.exchange.radial import StepLog, M40_FIELDS, march_fields
    F = {f: i for i, f in enumerate(M40_FIELDS)}
    m = _model()
    h = [0.001, 0.001, 0.001472]
    st = m.state()
    orig, state = m.step, dict(n=0)

    def step(dt, wall, far):
        state["n"] += 1
        if state["n"] == 2:
            return False, 0
        return orig(dt, wall, far)
    m.step = step
    m.steplog = StepLog()
    m.steplog.role = "replay"
    nsub = m.replay(h, [("flux", 1e-5)] * 3, ("dirichlet", -150.0), 0.003472, carry=7e-5)
    (_, mar), = m.steplog.events
    x = march_fields([mar], cap_src=1.2e-5)
    assert nsub == 1 and x[F["n_sub"]] == 1 == x[F["n_fail"]] and x[F["n_acc"]] == 4 == m.n_steps - st["n_steps"]
    assert np.isnan(x[F["n_cap"]]) and np.isnan(x[F["n_cap_att"]]) and x[F["cap"]] == 1.2e-5
    assert x[F["role"]] == 2 and x[F["dt_out"]] == 7e-5 and x[F["h_sum"]] == pytest.approx(0.003472, abs=1e-15)


# ---- U3, U9. M41': the host step cap's deck keys (M41 withdrawn, §9-2) --------------------------------------------------------------------
def _decks(monkeypatch, tmp_path, frac=None, carry=None, dt=0.003472, rungs_fail=False):
    """Every deck the ladder builds for one chunk, with a recording build_host_run: all rungs and all dump retries (each run
    'completes' with a dump before its last step, or every phase fails, so the ladder walks every branch and then stalls)."""
    w = _ladder()
    from pids_network.sidecar import parflow_host as ph
    cfg = w.box("pad", "clay", 0.25, sumps=True)
    kw = {} if frac is None else dict(max_step_frac=frac)
    host = ph.ParFlowHost(cfg, str(tmp_path), **kw)
    host.dt0 = carry
    got = []

    class _Run:
        def run(self, working_directory=None):
            pass

    def build(name, cfg_, wd, **k):
        got.append(dict(name=name, **{x: k[x] for x in ("dt0", "max_step", "stop", "dump", "tol", "maxfail")}))
        return _Run()
    monkeypatch.setattr(ph, "build_host_run", build)
    monkeypatch.setattr(ph.pf_logs, "phase_complete", lambda log, d: not rungs_fail)
    monkeypatch.setattr(ph.pf_logs, "dump_at", lambda log, d: False)
    monkeypatch.setattr(ph.pf_logs, "dump_time", lambda log: 0.5 * d_)
    d_ = dt
    with pytest.raises(RuntimeError, match="stalled on every ladder rung"):
        host.run_chunk(dt, np.zeros((cfg.ny, cfg.nx)), np.zeros((cfg.ny, cfg.nx)))
    return got, ph


def test_U3_M41_prime_none_is_todays_deck_and_one_eighth_caps_every_rung(monkeypatch, tmp_path):
    g0, ph = _decks(monkeypatch, tmp_path / "a")
    assert len(g0) == len(ph.LADDER) * (ph.DUMP_RETRIES + 1) == 16
    dt = 0.003472
    for x in g0:                                                                # today's rule, written out
        a = int(x["name"].split("a")[1][0])
        m = int(x["name"].split("d")[1]) if "d" in x["name"] else 0
        d0 = ph.ladder_settings(a, dt / 5.0, 1e-6, 5)[0]
        assert x["max_step"] == dt and x["stop"] == dt and x["dt0"] == max(ph.rnd(d0 * 0.8 ** m), ph.BASE)
    g1, ph = _decks(monkeypatch, tmp_path / "b", frac=1.0 / 8)
    h = ph.rnd(dt / 8)
    assert len(g1) == 16 and all(x["max_step"] == h and x["dt0"] <= h for x in g1)
    first = [x for x in g1 if x["name"].endswith("a0")][0]
    assert first["dt0"] == ph.rnd(min(dt / 5.0, h))                            # the start clamped once, before the ladder


def test_U9_M41_prime_rungs_retries_rounding_and_its_domain(monkeypatch, tmp_path):
    _ladder()
    from pids_network.sidecar import parflow_host as ph0
    real_build = ph0.build_host_run
    dt = 0.003472
    # a carried step above the cap is clamped; one below it is kept
    g, ph = _decks(monkeypatch, tmp_path / "a", frac=1.0 / 8, carry=0.002)
    h = ph.rnd(dt / 8)
    by = {x["name"]: x for x in g}
    assert by["c0000a0"]["dt0"] == h and by["c0000a1"]["dt0"] == ph.rnd(h / 4.0)
    for m in range(1, ph.DUMP_RETRIES + 1):
        assert by[f"c0000a0d{m}"]["dt0"] == max(ph.rnd(ph.rnd(h) * 0.8 ** m), ph.BASE)
    assert all(x["max_step"] == h for x in g)
    g, ph = _decks(monkeypatch, tmp_path / "b", frac=1.0 / 8, carry=1e-5)
    assert {x["name"]: x for x in g}["c0000a0"]["dt0"] == ph.rnd(1e-5)
    # rungs only (every phase fails): rung 2 relaxes the tolerance, rung 3 the failure allowance, MaxStep = h on each
    g, ph = _decks(monkeypatch, tmp_path / "c", frac=1.0 / 8, rungs_fail=True)
    assert [x["name"] for x in g] == ["c0000a0", "c0000a1", "c0000a2", "c0000a3"] and all(x["max_step"] == h for x in g)
    # MinStep is rnd(InitialStep 1e-3) with the BASE floor (the deck builder's rule, unchanged)
    w = _ladder()
    cfg = w.box("pad", "clay", 0.25, sumps=True)
    (tmp_path / "d").mkdir()
    r = real_build("t", cfg, str(tmp_path / "d"), ic=("const", -1.0), stop=dt, dump=dt, dt0=ph.rnd(h), max_step=h)
    assert float(r.TimeStep.MaxStep) == h and float(r.TimeStep.MinStep) == ph.rnd(ph.rnd(h) * 1e-3) == ph.BASE
    # h never below BASE; the domain is (0, 1]
    g, ph = _decks(monkeypatch, tmp_path / "e", frac=1e-9)
    assert all(x["max_step"] == ph.BASE and x["dt0"] == ph.BASE for x in g)
    for bad in (0.0, -0.5, 1.5, float("nan")):
        with pytest.raises(ValueError, match="max_step_frac"):
            ph.ParFlowHost(cfg, str(tmp_path / "f"), max_step_frac=bad)
    ph.ParFlowHost(cfg, str(tmp_path / "g"), max_step_frac=1.0)


# ---- U10. the failure-free host clock (pure) ----------------------------------------------------------------------------------------------
def test_U10_the_clock_reproduces_growth_truncation_the_printed_carry_and_the_cap():
    i = _i()
    from pids_network.sidecar import parflow_host as ph
    # one chunk by hand: InitialStep dt/5 grown before the first step, x1.3, clamped at MaxStep, truncated at the stop
    dt = 1e-3
    tab = i.clock([dt])
    t, h = 0.0, ph.rnd(dt / 5.0)
    want = []
    while t < dt - 1e-15:
        h = min(max(h * 1.3, ph.rnd(ph.rnd(dt / 5.0) * 1e-3)), dt)
        if t + h >= dt:
            h = dt - t
        t += h
        want.append(h)
    assert [x[1] for x in tab[0]] == pytest.approx(want, rel=1e-12) and abs(tab[0][-1][0] - dt) <= 1e-15
    # the carry is the printed last step (7 digits), then min with the next chunk
    tab2 = i.clock([dt, dt])
    carry = min(float(f"{tab[0][-1][1]:e}"), dt)
    h2 = min(max(ph.rnd(carry) * 1.3, ph.rnd(ph.rnd(carry) * 1e-3)), dt)
    assert tab2[1][0][1] == pytest.approx(min(h2, dt), rel=1e-15)
    # the cap: no step above rnd(dt f); the first chunk's start clamped
    cap = i.clock([dt] * 5, max_step_frac=1.0 / 8)
    hh = ph.rnd(dt / 8)
    assert all(x[1] <= hh + 1e-18 for ch in cap for x in ch) and sum(len(c) for c in cap) > sum(len(c) for c in i.clock([dt] * 5))
    assert i.clock_steps(cap) == [len(c) for c in cap]


# ---- U11. M42: the network substeps ----------------------------------------------------------------------------------------------------------
def test_U11_M42_none_is_the_coupler_default_and_forty_halves_the_network_step(tmp_path, monkeypatch):
    w = _ladder()
    got = []
    from pids_network.sidecar import coupler as cmod
    orig = cmod.Coupler.__init__

    def init(self, *a, **kw):
        got.append(dict(kw))
        orig(self, *a, **kw)
    monkeypatch.setattr(cmod.Coupler, "__init__", init)
    import w4b2 as w2
    import w4b2c
    kind = w4b2c._win("fo")["kind"]                                        # "rc_fo" (the chain kind, not the window name)
    psi, cfg, S_eff, kw = w2.v4_kw("loam", "dry", kind, "L1")
    from pids_network.sidecar import parflow_host as ph
    host = ph.ParFlowHost(cfg, str(tmp_path / "h"))
    c0 = w.coupler_for(cfg, kind, S_eff, host, **{k: v for k, v in kw.items() if k in ("mapping", "submodel_dt_frac", "far", "r_out")})[0]
    c1 = w.coupler_for(cfg, kind, S_eff, host, substeps=None, **{k: v for k, v in kw.items() if k in ("mapping", "submodel_dt_frac", "far", "r_out")})[0]
    c2 = w.coupler_for(cfg, kind, S_eff, host, substeps=40, **{k: v for k, v in kw.items() if k in ("mapping", "submodel_dt_frac", "far", "r_out")})[0]
    assert "substeps" not in got[0] and "substeps" not in got[1] and got[2]["substeps"] == 40
    assert c0.substeps == c1.substeps == 20 and c2.substeps == 40
    for bad in (0, -1, 2.5, True, "40"):
        with pytest.raises(ValueError, match="network_substeps|substeps"):
            w.coupler_for(cfg, kind, S_eff, host, substeps=bad)
    for bad in (0, 2.5):
        with pytest.raises(ValueError, match="network_substeps"):
            w.run_coupled(cfg, kind, S_eff, str(tmp_path / "r"), network_substeps=bad)


# ---- U4. the arms' arguments ---------------------------------------------------------------------------------------------------------------
def test_U4_each_arms_arguments_are_its_bases_with_one_change(tmp_path, monkeypatch):
    i, v = _i(), _v()
    import w4b_ladder as w
    got = []

    def rec(*a, **k):
        got.append((a, k))
        raise RuntimeError("recorded, not run")
    monkeypatch.setattr(w, "run_coupled", rec)
    base = {}
    for arm in ("Wp", "S2"):
        v._arm_run(str(tmp_path / "v"), arm, log=lambda *x: None)
        base[arm] = got[-1]
    recs = {}
    for arm in i.ARMS:
        recs[arm], _wd = i._arm_run(str(tmp_path / "i"), arm, log=lambda *x: None)
        a_, k_ = got[-1]
        b_a, b_k = base[i.BASE_OF[arm]]
        assert repr(a_[:3]) == repr(b_a[:3]) and os.path.basename(a_[3]) == arm, arm
        new = {"substep_record", "host_max_step_frac", "network_substeps"}
        apart = {"log", "log_header", "final_checkpoint", "wall_cap_s"} | new | set(i.CHANGE_KEYS[arm])
        js = lambda d: json.dumps({kk: vv for kk, vv in d.items() if kk not in apart}, sort_keys=True, default=repr)
        assert js(k_) == js(b_k) and set(k_) == set(b_k) | new, arm
        assert k_["final_checkpoint"] is True and k_["substep_record"] is True and k_["wall_cap_s"] == i.CAP_MIN[arm] * 60.0, arm
        assert k_["log_header"]["arm"] == arm and k_["log_header"]["prereg"] == i.PREREG
        assert recs[arm]["infeasible"] == "stalled: recorded, not run" and recs[arm]["arm"] == arm
        want = dict(host_max_step_frac=None, network_substeps=None)
        if arm == "N":
            want["host_max_step_frac"] = 1.0 / 8
        if arm == "Q":
            want["network_substeps"] = 40
        if arm == "Wpp":
            want["network_substeps"] = 20                                          # the explicit default (§9-4)
        assert {kk: k_[kk] for kk in want} == want, arm
    assert i.CAP_MIN == dict(Wpp=60, R=120, N=180, Q=120, H2=240)
    k = {arm: got[len(got) - len(i.ARMS) + n][1] for n, arm in enumerate(i.ARMS)}
    assert k["R"]["submodel_dt_frac"] == 1.0 / 128 and base["Wp"][1]["submodel_dt_frac"] == 1.0 / 64
    assert k["H2"]["host_tol_factor"] == 0.001 and base["S2"][1]["host_tol_factor"] == 0.01
    assert k["H2"]["schedule"] == base["S2"][1]["schedule"] == v.halve(v.halve(base["Wp"][1]["schedule"]))
    for arm in ("Wpp", "R", "N", "Q"):
        assert k[arm]["schedule"] == base["Wp"][1]["schedule"] and k[arm]["host_tol_factor"] == 0.01
    assert set(i.CHANGE_KEYS["Wpp"]) == set() and set(i.CHANGE_KEYS["R"]) == {"submodel_dt_frac"}
    assert set(i.CHANGE_KEYS["H2"]) == {"host_tol_factor"} and set(i.CHANGE_KEYS["N"]) == set() == set(i.CHANGE_KEYS["Q"])


# ---- U5, U13. the identity comparator ----------------------------------------------------------------------------------------------------
def _archive(d, n=4, m40=False, n_ck=None):
    """W4b-2v's U6 archive with its terminal checkpoint (c<n+1>), and M40's four keys when `m40`."""
    import test_w4b2v as V
    V._archive(d, n=n, terminal=True)
    if m40:
        z = dict(np.load(os.path.join(d, "coupled.npz"), allow_pickle=True))
        z.update(m40_booked=np.zeros((n, 2, 2, 13)), m40_proposal=np.full((n, 2, 2, 13), np.nan), m40_other=np.zeros((n, 10)),
                 m40_names=np.array(["march:role"], dtype=object))
        np.savez(os.path.join(d, "coupled.npz"), **z)
    return str(d)


def test_U5_the_identity_passes_on_W_prime_plus_M40_and_fails_on_any_other_change(tmp_path):
    i = _i()
    dr = _archive(tmp_path / "ref")
    mk = lambda nm, **kw: _archive(tmp_path / nm, m40=True, **kw)
    g = i.same_identity(mk("new"), dr)
    assert g["pass_"], g
    assert g["checkpoints"]["compared"] == 5 and g["series"]["exempt"] == sorted(i.M40_KEYS)
    # an archive without the M40 keys fails: W'' must carry its record
    assert not i.same_identity(dr, dr)["series"]["pass_"]
    # one bit in a series, a record, a checkpoint, a native: each fails
    dn = mk("z")
    z = dict(np.load(os.path.join(dn, "coupled.npz"), allow_pickle=True))
    x = np.asarray(z["V_seg"]).copy(); x.flat[1] = np.nextafter(x.flat[1], np.inf); z["V_seg"] = x
    np.savez(os.path.join(dn, "coupled.npz"), **z)
    assert not i.same_identity(dn, dr)["series"]["pass_"]
    dn = mk("rec")
    J = json.load(open(os.path.join(dn, "iterates.json")))
    J["records"][2]["V_mid_in"] = [0.1, float(np.nextafter(0.2, 1.0))]
    json.dump(J, open(os.path.join(dn, "iterates.json"), "w"))
    assert not i.same_identity(dn, dr)["records"]["pass_"]
    import test_w4b2v as V
    dn = mk("nat")
    V._flip(os.path.join(dn, "c0003a1.out.press.00001.pfb"))
    assert not i.same_identity(dn, dr)["natives"]["pass_"]
    dn = mk("ck")
    ck = np.load(os.path.join(dn, "checkpoints", "c0005.npz"), allow_pickle=True)["ck"].item()
    ck["V"] = ck["V"] + 1e-12
    np.savez(os.path.join(dn, "checkpoints", "c0005.npz"), ck=np.array(ck, dtype=object))
    assert not i.same_identity(dn, dr)["checkpoints"]["pass_"]


def test_U13_the_exact_checkpoint_set_and_the_exact_M40_exemption(tmp_path):
    i = _i()
    dr = _archive(tmp_path / "ref")
    mk = lambda nm: _archive(tmp_path / nm, m40=True)
    dn = mk("extra")                                                             # W4b-2v's comparator would want this c0006
    os.link(os.path.join(dn, "checkpoints", "c0005.npz"), os.path.join(dn, "checkpoints", "c0006.npz"))
    g = i.same_identity(dn, dr)["checkpoints"]
    assert not g["pass_"] and g["only_new"] == ["c0006.npz"]
    dn = mk("missing")
    os.remove(os.path.join(dn, "checkpoints", "c0005.npz"))
    g = i.same_identity(dn, dr)["checkpoints"]
    assert not g["pass_"] and g["only_ref"] == ["c0005.npz"]
    v = _v()
    assert not v._id_checkpoints(mk("v"), dr)["pass_"]                         # the old rule fails the equal sets (review §5)
    for key, change in (("extra", "add"), ("m40_booked", "drop"), ("ledger", "alter"), ("ledger_wall", "wall")):
        dn = mk(f"k_{key}")
        z = dict(np.load(os.path.join(dn, "coupled.npz"), allow_pickle=True))
        if change == "add":
            z["m40_extra"] = np.zeros(1)
        elif change == "drop":
            z.pop("m40_booked")
        elif change == "alter":
            z["ledger"] = json.dumps(dict(resid=2e-9, chunks=4, wall_s=12.5))
        else:
            z["ledger"] = json.dumps(dict(resid=1e-9, chunks=4, wall_s=99.0))
        np.savez(os.path.join(dn, "coupled.npz"), **z)
        ok = i.same_identity(dn, dr)["series"]["pass_"]
        assert ok is (change == "wall"), key


# ---- U6. the per-arm categories and the package reading ----------------------------------------------------------------------------------
B_ = 2.0 ** -10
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


def _one(items, qid, level, j, se):
    got = [x for x in items if (x["id"], x["level"], x["row"], x["e"]) == (qid, level, j, se)]
    assert len(got) == 1
    return got[0]


def test_U6_per_arm_categories_against_the_arms_own_base_and_the_package_part():
    i, v = _i(), _v()
    ses = ("0.083328", "0.166656")
    base = {se: _obs() for se in ses}
    arm = {se: _obs() for se in ses}
    arm[ses[0]]["P"][5] = 2 * B_
    reads = {ses[0]: None, ses[1]: "rung"}
    items = i.arm_items(base, arm, "H2", _taus(ses), reads, closure={})
    assert len(items) == 2 * 225
    x = _one(items, "P", "row", 5, ses[0])
    assert x["category"] == "sensitive (H2)" and x["contrib"] == dict(H2=dict(e=2 * B_, why=None)) and x["values"] == dict(H2=2 * B_)
    assert _one(items, "P", "total", None, ses[0])["category"] == "sensitive (H2)"
    assert _one(items, "P", "row", 4, ses[0])["category"] == "within budget"
    late = [y for y in items if y["e"] == ses[1] and y["comparable"] and y["tau"] is not None]
    assert late and all(y["category"] == "not read (H2)" and y["not_read"] == {"H2": "rung"} for y in late)
    assert v.package_reading(items, [], identity=True)["reading"] == "incomplete (H2)"
    items2 = i.arm_items(base, arm, "H2", _taus(ses), {ses[0]: None, ses[1]: None}, closure={})
    assert v.package_reading(items2, [], identity=True)["reading"] == "within budget except 2 items"
    # the same reader as W4b-2v's items_of for one arm (the others equal to the base and read)
    obs = {"W": base, "T": arm, "I": base, "S1": base}
    rv = {"T": reads, "I": {se: None for se in ses}, "S1": {se: None for se in ses}}
    ref = v.items_of(obs, _taus(ses), rv, {})
    assert len(ref) == len(items)
    for a_, b_ in zip(items, ref):
        assert (a_["id"], a_["level"], a_["row"], a_["e"]) == (b_["id"], b_["level"], b_["row"], b_["e"])
        assert a_["category"] == b_["category"].replace("(T)", "(H2)") and a_["contrib"]["H2"] == b_["contrib"]["T"]
        assert a_["W"] == b_["W"] and a_["b"] == b_["b"] and a_["named"] == b_["named"] and a_["closure_over"] == b_["closure_over"]
    # the closure term is the base's: over tau / 3 labels the item whatever the arm reads
    ck = ("ii_in", "total", None, ses[0])
    items3 = i.arm_items(base, arm, "R", _taus(ses), {ses[0]: None, ses[1]: None}, closure={ck: TAU / 3.0 * 1.0000001})
    y = _one(items3, *ck)
    assert y["category"] == "not within budget on closure" and set(y["contrib"]) == {"R"}


# ---- U7, U15. the attribution ----------------------------------------------------------------------------------------------------------
def _ex(n=4):
    """Synthetic S1 exceptions: W' 0, S1 d_S (signed), each over b."""
    out = []
    for j, d in enumerate([4 * B_, -3 * B_, 10 * B_, -B_ * 1.5][:n]):
        out.append(dict(id="V_F", level="row", row=j, e="0.25", tau=TAU, b=B_, comparable=True, W=0.0, values=dict(S1=d),
                        contrib=dict(S1=dict(e=abs(d), why=None))))
    return out


def test_U7_signed_shares_and_the_remainders_unclipped():
    i = _i()
    ex = _ex()
    vals = {"R": [B_, 0.0, -2 * B_, 3 * B_], "N": [2 * B_, -3 * B_, 0.0, 0.0], "Q": [0.0, B_, 5 * B_, 0.0]}
    obs = {a: {(x["id"], x["level"], x["row"], x["e"]): v for x, v in zip(ex, vs)} for a, vs in vals.items()}
    reads = {a: {"0.25": None} for a in vals}
    at = i.attribution(ex, obs, reads)
    rows = at["items"]
    assert [r_["d_S"] for r_ in rows] == [4 * B_, -3 * B_, 10 * B_, -1.5 * B_]
    r0, r1, r2, r3 = rows
    assert r0["s_R"] == pytest.approx(0.25) and r0["s_N"] == pytest.approx(0.5) and r0["rho"] == pytest.approx(0.25)
    assert r0["rho3"] == pytest.approx(0.25) and r1["s_N"] == pytest.approx(1.0) and r1["rho"] == pytest.approx(0.0)
    assert r2["s_R"] == pytest.approx(-0.2) and r2["rho3"] == pytest.approx(1.2 - 0.5)                   # negative and > 1 kept
    assert r3["s_R"] == pytest.approx(-2.0) and r3["rho"] == pytest.approx(3.0)
    assert r0["d_R"] == B_ and r1["d_N"] == -3 * B_                                                      # the raw differences kept
    assert at["coverage"] == dict(n=4, complete_rho=4, complete_rho3=4, partial=False)
    assert at["median"]["rho"] == pytest.approx(float(np.median([0.25, 0.0, 1.2, 3.0])))
    assert set(at["by"]) and all(k.startswith(("row|", "total|")) for k in at["by"])


def test_U15_missing_inputs_carry_their_cause_and_the_coverage():
    i = _i()
    ex = _ex()
    keys = [(x["id"], x["level"], x["row"], x["e"]) for x in ex]
    obs = {"R": {k: 0.0 for k in keys}, "N": {k: 0.0 for k in keys[:3]}, "Q": {k: 0.0 for k in keys}}
    reads = {"R": {"0.25": None}, "N": {"0.25": None}, "Q": {"0.25": "cap"}}
    at = i.attribution(ex, obs, reads)
    r3 = at["items"][3]
    assert r3["rho"] is None and r3["why"]["N"] == "no value" and r3["s_R"] == 0.0
    assert all(r_["rho3"] is None and r_["why"]["Q"] == "cap" for r_ in at["items"])
    assert at["coverage"] == dict(n=4, complete_rho=3, complete_rho3=0, partial=True)
    assert at["median"]["rho"] == pytest.approx(1.0) and at["median"]["rho3"] is None
    assert i.attribution([], obs, reads)["coverage"]["n"] == 0


# ---- U8, U16, U12. the M40 reader and the paths ------------------------------------------------------------------------------------------
def _names():
    from pids_network.exchange.radial import M40_FIELDS
    from pids_network.sidecar.coupler import M40_OTHER
    return [f"march:{f}" for f in M40_FIELDS] + [f"other:{f}" for f in M40_OTHER]


def _syn_m40(n=3, seg=2, steps=64):
    from pids_network.exchange.radial import M40_FIELDS
    F = {f: j for j, f in enumerate(M40_FIELDS)}
    b = np.zeros((n, seg, 2, len(M40_FIELDS)))
    b[..., F["n_acc"]] = steps
    b[..., F["n_cap"]] = 1
    b[..., F["h_sum"]] = 0.01
    b[..., F["dt_out"]] = 1e-4
    p = np.full_like(b, np.nan)
    b[1, 0, 0, F["role"]] = 2                                                 # one replayed wet model, its proposal capped
    b[1, 0, 0, F["n_cap"]] = np.nan
    p[1, 0, 0, :] = b[0, 0, 0, :]
    p[1, 0, 0, F["n_cap"]] = 3
    from pids_network.sidecar.coupler import M40_OTHER
    return b, p, np.zeros((n, len(M40_OTHER))), F


def _syn_cks(b, F, steps=64):
    n, seg = b.shape[:2]
    out = []
    for k in range(n + 1):
        out.append(dict(subs={j: dict(n_steps=k * steps, n_fail=0, dt=1e-4) for j in range(seg)},
                        dry={j: dict(n_steps=k * steps, n_fail=0, dt=1e-4) for j in range(seg)}))
    return out


def test_U8_the_M40_reader_on_W_double_prime_shaped_records():
    i = _i()
    b, p, o, F = _syn_m40()
    s = i.m40_summary(b, p, o, _names())
    assert s["wet"]["segment_chunks"] == 6 and s["wet"]["cap_bound"] == 6 and s["wet"]["roles"] == {"contact": 5, "replay": 1}
    assert s["dry"]["roles"] == {"contact": 6} and s["wet"]["n_acc"] == 6 * 64
    assert s["wet"]["contact_read"] == dict(booked=5, proposal=1, missing=0)


def test_U16_the_reconciliation_and_its_failure_on_a_perturbed_count():
    i = _i()
    b, p, o, F = _syn_m40()
    cks = _syn_cks(b, F)
    g = i.m40_reconcile(b, _names(), [0, 1], cks, [0.01] * 3)
    assert g["pass_"] and g["checked"] == 3 * 2 * 2
    for field, val in (("n_acc", 63), ("n_fail", 1), ("dt_out", 2e-4), ("h_sum", 0.0100001)):
        bb = b.copy()
        bb[2, 1, 1, F[field]] = val
        g = i.m40_reconcile(bb, _names(), [0, 1], cks, [0.01] * 3)
        assert not g["pass_"] and g["bad"][0][:4] == [2, 1, "dry", field], field
    assert not i.m40_reconcile(b, _names(), [0, 1], cks[:-1], [0.01] * 3)["pass_"]          # the terminal state is required


def _rec_run(mk, **kw):
    """A mock run with M40 on and its chunk-start states; returns (c, res, booked, proposal, other, F, cks list)."""
    from pids_network.exchange.radial import M40_FIELDS
    cks = {}
    with _coupler_kw(substep_record=True):
        c, net, res = mk(cks=cks, **kw)
    z = c.m40_arrays()
    return c, res, z, {f: j for j, f in enumerate(M40_FIELDS)}, _cks_list(cks, c)


def _reconciled(c, res, z, cks):
    i = _i()
    sids = [s.sid for s in c.net.segments]
    g = i.m40_reconcile(z["m40_booked"], list(z["m40_names"]), sids, cks, list(np.diff(res.times)))
    assert g["pass_"], g["bad"][:5]
    return g


def test_U12_contact_marches_and_rejected_interface_evaluations():
    c, res, z, F, cks = _rec_run(lambda **kw: _mock(True, **kw))
    _reconciled(c, res, z, cks)
    b, o = z["m40_booked"], z["m40_other"]
    from pids_network.sidecar.coupler import M40_OTHER
    O = {f: j for j, f in enumerate(M40_OTHER)}
    assert res.fb_iters[1:].max() > 1                                          # restored evaluations (not vacuous)
    assert o[:, O["contact_n_acc"]].sum() > 0                                 # their marches are 'other', not booked
    assert np.all(b[:, :, 1, F["role"]] == 0)                                  # every dry model's booked march is a contact march
    c0, net, r0 = _mock(True)
    assert _res_equal(r0, res) == [] and json.dumps(c0.fb_iterates, sort_keys=True, default=repr) == json.dumps(c.fb_iterates, sort_keys=True, default=repr)


def test_U12_the_WL_prepass_is_other_and_the_booked_march_follows_it():
    from pids_network.sidecar.coupler import M40_OTHER
    O = {f: j for j, f in enumerate(M40_OTHER)}

    def prep(c, net):
        for s in net.segments:
            _set_wall(c.dry[s.sid], -0.02)
    c, res, z, F, cks = _rec_run(lambda **kw: _mock(True, q=0.0, prep=prep, n_chunks=1, **kw))
    _reconciled(c, res, z, cks)
    r = _retained(c)[0]
    assert all(r["wl"]["branch"][k] == "wl" and r["wl"]["eligibility"]["Ed_prepass"][k] < 0.0 for k in range(N_SEG))
    assert z["m40_other"][0, O["prepass_n_acc"]] > 0
    # the network accepts nothing (T5: accepted 0 < the proposal), so every wet model is corrected under a flux wall: its booked
    # march is "flux", the WL contact march its proposal; the dry model re-advances under its own wall
    assert all(x > 0 for x in r["E_proposal"]) and all(x == 0.0 for x in r["accepted"])
    assert np.all(z["m40_booked"][0, :, 0, F["role"]] == 1) and np.all(z["m40_proposal"][0, :, 0, F["role"]] == 0)
    assert np.all(z["m40_booked"][0, :, 1, F["role"]] == 0)


def test_U12_corrections_replays_and_a_replay_subdivision_with_their_proposals():
    import test_w4b2c as C
    from pids_network.sidecar import coupler as cmod

    def run(extra=None):
        cks = {}
        with _coupler_kw(substep_record=True):
            c, net, res = C._u4("capped", extra_prep=extra, cks=cks)
        return c, res, c.m40_arrays(), _cks_list(cks, c)
    from pids_network.exchange.radial import M40_FIELDS
    F = {f: j for j, f in enumerate(M40_FIELDS)}
    c, res, z, cks = run()
    _reconciled(c, res, z, cks)
    r = _retained(c)[0]
    b, p = z["m40_booked"][0], z["m40_proposal"][0]
    for k in range(N_SEG):
        path = r["m34"][k]["path"]
        want = {"replay": 2, "mean": 1}[path]
        assert b[k, 0, F["role"]] == want, (k, path)
        assert np.isfinite(p[k, 0, F["n_acc"]]) and p[k, 0, F["role"]] == 0              # the contact march, kept apart
        assert np.isfinite(p[k, 1, F["n_acc"]])                                         # the dry model was restored and re-advanced too
        if path == "replay":
            assert np.isnan(b[k, 0, F["n_cap"]]) and b[k, 0, F["cap"]] == p[k, 0, F["cap"]]
    assert any(r["m34"][k]["path"] == "replay" for k in range(N_SEG))

    def fail_once(c, net):
        m = c.subs[net.segments[0].sid]
        orig, st = m.step, dict(n=0)

        def step(dt, wall, far):
            if wall[0] == "flux" and st["n"] == 0:
                st["n"] = 1
                return False, 0
            return orig(dt, wall, far)
        m.step = step
    c, res, z, cks = run(fail_once)
    _reconciled(c, res, z, cks)
    from pids_network.sidecar.coupler import M40_OTHER
    O = {f: j for j, f in enumerate(M40_OTHER)}
    b0 = z["m40_booked"][0, 0, 0]
    assert b0[F["role"]] == 2 and b0[F["n_sub"]] == b0[F["n_fail"]]
    assert b0[F["n_sub"]] + z["m40_other"][0, O["replay_n_fail"]] == 1                   # the one failure, booked or discarded


def test_U12_the_wet_gain_copies_are_diagnostic_and_change_nothing():
    import test_w4b2c as C
    from pids_network.sidecar.coupler import M40_OTHER
    O = {f: j for j, f in enumerate(M40_OTHER)}

    def prep(c, net):
        for s in net.segments:
            _set_wall(c.subs[s.sid], -0.005)
    cks = {}
    with C._wall("capped", wet_gain_diag=True), _coupler_kw(substep_record=True):
        c1, net, r1 = _mock(True, q=0.0, prep=prep, n_chunks=1, cks=cks)
    with C._wall("capped", wet_gain_diag=True):
        c0, net, r0 = _mock(True, q=0.0, prep=prep, n_chunks=1)
    z = c1.m40_arrays()
    _reconciled(c1, r1, z, _cks_list(cks, c1))
    assert c1.cf_advances > 0 and z["m40_other"][0, O["diagnostic_n_acc"]] > 0
    assert _res_equal(r0, r1) == [] and json.dumps(c0.fb_iterates, sort_keys=True, default=repr) == json.dumps(c1.fb_iterates, sort_keys=True, default=repr)


# ---- U14. the rung rule on every arm -------------------------------------------------------------------------------------------------------
def test_U14_a_rung_2_run_at_or_before_an_endpoint_makes_it_unread_on_every_arm():
    i, v = _i(), _v()
    t = np.array([0.0, 0.05, 0.1, 0.15, 0.2])
    for arm in i.RUN_ARMS:
        X = dict(rungs=dict(rung2_chunks=[1], counts={"0": 3, "2": 1}))
        assert i.rung2_of(X) == [1], arm
        inf = v.arm_info(t, np.zeros(5, bool), i.rung2_of(X), None, None, True, endpoints=(0.05, 0.1, 0.2))
        assert inf["rung2_ends"] == [0.1]
        assert [v.read_status(inf, e) for e in (0.05, 0.1, 0.2)] == [None, "rung", "rung"], arm   # inclusive; no restoration
    assert i.rung2_of(dict(rungs=dict(rung2_chunks=[], counts={"0": 4}))) == []
    assert i.rung2_of(dict()) == []                                                             # no rung record: nothing excluded here
    # only accepted runs count: the rung reader reads `attempts` (one per booked chunk), not the decks on disk
    import inspect
    assert "attempts" in inspect.getsource(v.rungs)
