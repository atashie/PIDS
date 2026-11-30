"""W4b-3 (prereg docs/plans/2026-11-23-W4b-3-transfer-rungs-prereg.md, amended §11 and §12): the build's tests, written before the
code. This file: the ladder's matched featureless control under G2's host settings (T3), then the driver `parflow/cases/w4b3.py`
(T1, T4, T6, T7, T8, T10). No ParFlow."""
import copy
import json
import os
import sys

import numpy as np
import pytest

from test_w4b_extensions import _ladder                                  # noqa: E402

quiet = lambda *a, **k: None                                             # noqa: E731


# ==== T3: the matched featureless control under G2's host settings (§2.2) ===================================================================
def test_T3a_the_control_host_receives_the_step_cap_and_the_restart_split(monkeypatch, tmp_path):
    w = _ladder()
    got = []

    class Spy:
        def __init__(self, *a, **kw):
            got.append(kw)
    monkeypatch.setattr(w.ph, "ParFlowHost", Spy)
    cfg = w.box("rc_fo", "loam", 0.25, sumps=False)
    w.control_host(cfg, str(tmp_path), ic=("const", -150.0), host_tol_factor=0.001)
    w.control_host(cfg, str(tmp_path), ic=("const", -150.0), host_tol_factor=0.001, max_step_frac=1 / 32, restart_split=2)
    assert "max_step_frac" not in got[0] and "restart_split" not in got[0]              # off: no keyword (bit-identical)
    assert got[1]["max_step_frac"] == 1 / 32 and got[1]["restart_split"] == 2 and got[1]["tol_factor"] == 0.001
    with pytest.raises(ValueError):
        w.control_host(cfg, str(tmp_path), restart_split=3)


def test_T3b_pair_hands_the_coupled_runs_host_settings_to_its_control(monkeypatch, tmp_path):
    w = _ladder()
    seen = {}

    class Res:
        times = np.array([0.0, 0.1, 0.2])

    def fake_coupled(cfg, kind, S, wd, log=None, ic=None, **kw):
        return dict(gap_m3=0.0, all_m3=0.0), Res(), None

    def fake_control(cfg_c, kind, wd, times, log=None, ic=None, rain_schedule=None, host_tol_factor=1.0, host_max_step_frac=None,
                     host_restart_split=1):
        seen.update(times=list(times), host_tol_factor=host_tol_factor, host_max_step_frac=host_max_step_frac,
                    host_restart_split=host_restart_split, rain_schedule=rain_schedule)
        return dict(all_m3=0.0, gap_m3=0.0)
    monkeypatch.setattr(w, "run_coupled", fake_coupled)
    monkeypatch.setattr(w, "run_control", fake_control)
    cfg = w.box("rc_fo", "loam", 0.25, sumps=True)
    w.pair(str(tmp_path), "x", cfg, "rc_fo", 0.1, quiet, rain_schedule=((0.0, 0.1, 0.5),), host_tol_factor=0.001,
           host_max_step_frac=1 / 32, host_restart_split=2, t_end=0.2)
    assert seen == dict(times=[0.0, 0.1, 0.2], host_tol_factor=0.001, host_max_step_frac=1 / 32, host_restart_split=2,
                        rain_schedule=((0.0, 0.1, 0.5),))
    seen.clear()
    w.pair(str(tmp_path), "y", cfg, "rc_fo", 0.1, quiet, t_end=0.2)
    assert seen["host_max_step_frac"] is None and seen["host_restart_split"] == 1 and seen["host_tol_factor"] == 1.0


def test_T3c_run_control_passes_the_settings_to_its_host(monkeypatch, tmp_path):
    w = _ladder()
    seen = {}

    def fake_host(cfg, wd, ic=None, host_tol_factor=1.0, max_step_frac=None, restart_split=1):
        seen.update(host_tol_factor=host_tol_factor, max_step_frac=max_step_frac, restart_split=restart_split)
        raise RuntimeError("stop here")
    monkeypatch.setattr(w, "control_host", fake_host)
    cfg = w.box("rc_fo", "loam", 0.25, sumps=False)
    with pytest.raises(RuntimeError, match="stop here"):
        w.run_control(cfg, "rc_fo", str(tmp_path), [0.0, 0.1], host_tol_factor=0.001, host_max_step_frac=1 / 32, host_restart_split=2)
    assert seen == dict(host_tol_factor=0.001, max_step_frac=1 / 32, restart_split=2)


# ==== the driver's core: G2r (§2.1, §11-1) ===================================================================================================
def _b3():
    _ladder()                                                            # the cases directory on the path
    import w4b3
    return w4b3


@pytest.fixture(scope="module")
def g2_call():
    """G2's run_coupled call as W4b-2g launched it (nothing runs)."""
    return _b3().g.capture_call("G2")


def test_T1a_G2rs_controls_on_C_ids_schedule_equal_G2s_M44_controls_chunk_by_chunk(g2_call):
    """T1: the M41' form (host cap rnd(dt x 1/32) as the host computes it, radial 1/128, 40 network steps) equals G2's archived chunk_controls
    at every one of C_id's 80 chunks, exactly."""
    b = _b3()
    sched, ctl = g2_call["kw"]["schedule"], g2_call["kw"]["chunk_controls"]
    assert len(sched) == len(ctl) == 80
    got = b.m41_controls(sched)
    assert got == [dict(radial_frac=float(x["radial_frac"]), host_cap=float(x["host_cap"]), substeps=int(x["substeps"])) for x in ctl]
    assert all(x == dict(radial_frac=1 / 128, host_cap=b.ph.rnd(dt * 0.03125), substeps=40) for x, dt in zip(got, sched))
    assert b.G2R["host_max_step_frac"] == 0.03125 and b.G2R["submodel_dt_frac"] == 1 / 128 and b.G2R["network_substeps"] == 40


def test_T1b_the_controls_equal_G2s_realized_ones_in_its_archive():
    """T1 on the archive (skipped where it is absent): G2's coupled.npz m44_* arrays equal the M41' form on its own times."""
    b = _b3()
    p = os.path.join(b.G2_DIR, "coupled.npz")
    if not os.path.exists(p):
        pytest.skip("G2's archive is absent")
    z_ = np.load(p, allow_pickle=True)
    dts = [b.ph.rnd(float(x)) for x in np.diff(np.asarray(z_["times"], float))]
    got = b.m41_controls(dts)
    assert [x["host_cap"] for x in got] == [float(x) for x in z_["m44_host_cap"]]
    assert [x["radial_frac"] for x in got] == [float(x) for x in z_["m44_radial_frac"]]
    assert [x["substeps"] for x in got] == [int(x) for x in z_["m44_substeps"]]


def test_T1c_G2r_is_G2s_call_less_the_archived_schedule_its_controls_the_header_and_the_soft_cap(g2_call):
    """§2.1, §11-1: every inherited setting is G2's; the FO window's construction keys are G2's; the four excluded keys are the only others."""
    b = _b3()
    kw = copy.deepcopy(g2_call["kw"])
    for k_ in b.G2_EXCLUDED:
        assert k_ in kw
        kw.pop(k_)
    case = {k_: kw.pop(k_) for k_ in b.CASE_KEYS if k_ in kw}
    assert json.dumps(b.z.canon(kw), sort_keys=True) == json.dumps(b.z.canon(b.G2R), sort_keys=True)
    sp = b.case_spec("FOw")
    mine = b.g2r_kw("FOw", "L1")
    assert json.dumps(b.z.canon({k_: mine[k_] for k_ in case if k_ != "ic"}), sort_keys=True) == \
        json.dumps(b.z.canon({k_: v_ for k_, v_ in case.items() if k_ != "ic"}), sort_keys=True)
    assert tuple(case["ic"]) == tuple(sp["ic"]) and "ic" not in mine
    args = g2_call["args"]
    assert json.dumps(b.z.canon(args[0]), sort_keys=True) == json.dumps(b.z.canon(sp["cfg"]), sort_keys=True)
    assert args[1] == sp["kind"] == "rc_fo" and args[2] == sp["S_eff"]


@pytest.mark.parametrize("case", ["FOw", "v8_open", "v8_amp", "rc_loam_dry", "rc_clay_wet", "rc_fo_loam_dry", "rc_fo_clay_wet"])
@pytest.mark.parametrize("lv", ["L1", "L2"])
def test_T1d_each_case_is_its_W4b2_construction_under_G2r(case, lv):
    """§2.3, §2.4, §11-1: the construction is W4b-2's (cfg, S_eff, IC, rain, reading times, the drywell's n_f); `elevation` True on the pad
    and FO, False on RC; refine per level; no schedule, chunk_controls, wall cap or top_cells; every G2r setting otherwise."""
    b = _b3()
    w2 = b.w2
    sp, kw = b.case_spec(case), b.g2r_kw(case, lv)
    for k_ in ("schedule", "chunk_controls", "wall_cap_s", "top_cells", "ic", "log_header"):
        assert k_ not in kw
    assert kw["refine"] == w2.LEVELS[lv]
    for k_, v_ in b.G2R.items():
        assert kw[k_] == v_, k_
    if case.startswith("v8_"):
        which = case[3:]
        S_eff, C = w2.v8_drain(which)
        assert sp["S_eff"] == S_eff and sp["C_top"] == C and sp["kind"] == ("pad_open" if which == "open" else "pad") and sp["ic"] is None
        assert json.dumps(b.z.canon(sp["cfg"]), sort_keys=True) == json.dumps(b.z.canon(w2.v8_cfg(which)), sort_keys=True)
        assert tuple(map(tuple, kw["rain_schedule"])) == w2.V8_SCHEDULE and tuple(kw["extra_switches"]) == w2.V8_EXTRA
        assert kw["t_end"] == w2.V8_T_END and kw["elevation"] is True and "chain_kw" not in kw
        assert sp["readings"] == (0.3, 0.5, 0.8, 1.0)
    elif case == "FOw":
        assert kw["elevation"] is True and kw["t_end"] == b.k.T_B and sp["readings"] == tuple(b.k.ENDPOINTS)
    else:
        kind, soil, ic = b.parse_v4(case)
        psi, cfg, S_eff, kw2 = w2.v4_kw(soil, ic, kind, lv)
        assert sp["S_eff"] == S_eff and tuple(sp["ic"]) == ("const", psi) and sp["kind"] == kind
        assert json.dumps(b.z.canon(sp["cfg"]), sort_keys=True) == json.dumps(b.z.canon(cfg), sort_keys=True)
        assert kw["elevation"] is (kind == "rc_fo") and kw["rain_schedule"] is None and tuple(kw["extra_switches"]) == ()
        assert kw["t_end"] == w2.w.T_END and sp["readings"] == (w2.w.T_END,)
        assert kw.get("chain_kw") == kw2.get("chain_kw")
        if kind == "rc":
            assert kw["chain_kw"] == dict(dw_nf=w2.v4_capacities(psi)["n_f"])


def test_T1e_A0a_is_G2s_call_without_its_chunk_controls_on_C_ids_schedule(g2_call):
    """§11-2, §12-1: A0a = G2r's M41' controls run with schedule= C_id's 80 chunks; its call differs from G2's only in chunk_controls, the
    soft wall cap (removed: the deadline is the process group's) and the stream header."""
    b = _b3()
    kw = b.a0a_kw()
    assert kw["schedule"] == g2_call["kw"]["schedule"] and "chunk_controls" not in kw and "wall_cap_s" not in kw
    ref = {k_: v_ for k_, v_ in g2_call["kw"].items() if k_ not in ("chunk_controls", "wall_cap_s", "log_header", "ic")}
    assert json.dumps(b.z.canon(kw), sort_keys=True) == json.dumps(b.z.canon(ref), sort_keys=True)


def test_T1f_the_arms_and_runs_are_the_registered_ones():
    """§3.1, §4.1, §11-2: stage A's arms (A0a, A0b, A4, A2, A3, A1) and stage B's new runs, each a case and a level."""
    b = _b3()
    assert b.ARM_RUN == dict(A0a=("FOw", "L1"), A0b=("FOw", "L1"), A4=("rc_fo_loam_dry", "L1"), A2=("rc_loam_dry", "L1"),
                             A3=("rc_clay_dry", "L1"), A1=("v8_open", "L1"))
    assert b.ORDER_A == ("A0a", "A0b", "A4", "A2", "A3", "A1")
    v4 = [f"{kd}_{s}_{i}" for kd in ("rc", "rc_fo") for s in ("clay", "loam") for i in ("dry", "wet")]
    assert set(b.B_RUNS["V4"]) == {(c_, "L1") for c_ in v4 if c_ not in ("rc_fo_loam_dry", "rc_loam_dry", "rc_clay_dry")} | {(c_, "L2") for c_ in v4}
    assert len(b.B_RUNS["V4"]) == 13
    assert set(b.B_RUNS["V8"]) == {("v8_amp", "L1"), ("v8_open", "L2"), ("v8_amp", "L2")}
    assert b.CONTROLLED == {"A4", "A2", "A3", "A1"}


# ==== T2: G2r runs (§6 T2) ===================================================================================================================
class _Stop(Exception):
    pass


@pytest.mark.parametrize("case", ["FOw", "v8_open", "rc_loam_dry", "rc_fo_clay_dry"])
@pytest.mark.parametrize("lv", ["L1", "L2"])
def test_T2a_run_coupled_under_G2r_builds_the_host_and_the_coupler_with_the_M41_controls_and_the_adaptive_rule(monkeypatch, tmp_path, case, lv):
    """T2: the host gets the tolerance factor 0.001, the step cap 1/32 and two pieces; the Coupler gets 1/128, 40 network steps, M47, M49 refresh
    at two pieces, on_limit 'flag', the ladder's nominal chunks and adaptive ratio x refine, every rain switch and reading time as a switch."""
    b = _b3()
    w = b.w
    seen = {}

    class Host:
        band = []

        def __init__(self, *a, **kw):
            seen["host"] = kw

    class Cpl:
        def __init__(self, *a, **kw):
            seen["cpl"] = kw
            raise _Stop
    monkeypatch.setattr(w.ph, "ParFlowHost", Host)
    monkeypatch.setattr(w, "Coupler", Cpl)
    sp = b.case_spec(case)
    with pytest.raises(_Stop):
        w.run_coupled(sp["cfg"], sp["kind"], sp["S_eff"], str(tmp_path), ic=sp["ic"], **b.g2r_kw(case, lv))
    h_, c_ = seen["host"], seen["cpl"]
    assert h_["tol_factor"] == 0.001 and h_["max_step_frac"] == 0.03125 and h_["restart_split"] == 2
    assert h_["ic"] == (("hydrostatic", w.Z_WT) if sp["ic"] is None else sp["ic"])
    rf = b.w2.LEVELS[lv]
    assert c_["submodel_dt_frac"] == 1 / 128 and c_["substeps"] == 40 and c_["native_handoff"] == "same"
    assert c_["drain_pieces"] == 2 and c_["drain_mode"] == "refresh" and c_["feedback"]["on_limit"] == "flag"
    assert c_["adaptive_ratio"] == 0.3 * rf and c_["min_chunk_frac"] == 0.5 and "dt_h_min" not in c_      # the Coupler's 1e-4 d floor
    assert c_["chunk_rule_extrapolate"] is True and c_["chunk_rule_margin"] == 0.05
    assert c_["dt_h_fn"](0.0) == w.ph.rnd(w.DT_STORM * rf) and c_["dt_h_fn"](sp["t_end"] - 1e-6) == w.ph.rnd(w.DT_REC * rf)
    assert c_["elevation"] is (sp["kind"] != "rc") and c_["mapping"] == "layers" and c_["capacity_law"] == "axial"
    assert c_["water_limited"] is True and c_["correction_wall"] == "capped" and c_["contact_override"] == "area"
    sw = set(round(x, 9) for x in c_["switch_times"])
    assert {round(x, 9) for x in sp["readings"] if x < sp["t_end"] - 1e-9} <= sw
    assert (c_["drywells"] is not None) is (sp["kind"] == "rc")


def test_T2b_run_coupled_hands_no_schedule_no_controls_and_the_three_in_a_row_stop(monkeypatch, tmp_path):
    """T2: under G2r the run is on the adaptive rule (schedule None, no chunk_controls) with stop_when = three flagged chunks in a row."""
    b = _b3()
    w = b.w
    seen = {}

    class Net:
        segments = []

        def V_max(self):
            return np.zeros(0)

    class Host:
        band = []

        def __init__(self, *a, **kw):
            pass
    monkeypatch.setattr(w.ph, "ParFlowHost", Host)
    monkeypatch.setattr(w, "coupler_for", lambda *a, **kw: (object(), Net(), {}, (lambda t: 0.0), False))

    def fake_logged(c, ilog, **kw):
        seen.update(kw)
        raise _Stop
    monkeypatch.setattr(w, "run_logged", fake_logged)
    sp = b.case_spec("rc_loam_dry")
    with pytest.raises(_Stop):
        w.run_coupled(sp["cfg"], sp["kind"], sp["S_eff"], str(tmp_path), ic=sp["ic"], log_header=dict(arm="x"), **b.g2r_kw("rc_loam_dry", "L1"))
    assert seen["schedule"] is None and "chunk_controls" not in seen and seen["final_checkpoint"] is True
    rule = seen["stop_when"]
    assert [rule(k_, dict(flagged=f_, t=0.1, wall_s=1.0)) for k_, f_ in enumerate([True, True, False, True, True, True])] == \
        [None, None, None, None, None, "flagged"]


def test_T2c_the_adaptive_rule_on_a_pieced_mock_snaps_to_every_switch_never_halves_and_keeps_the_M41_controls(r_c):
    """T2 on a mock (no ParFlow): the ladder's Coupler under G2r's coupler settings (M47, M49 refresh at two pieces, on_limit 'flag', 1/128, 40
    steps) on a two-piece ponding host, with a short storm and a reading time: every switch and t_end is a chunk boundary, no chunk is halved,
    each chunk is within its nominal length, and the sub-model fraction and network steps hold at every chunk (no M44)."""
    from dataclasses import replace
    from test_w4b2g_coupler import PolicyPieced, Q_ON
    b = _b3()
    w = b.w
    cfg = replace(w.box("pad", "loam", 0.25, sumps=True), sx=0.0, sy=0.0, pad=None)
    host = PolicyPieced(cfg, 0.25, r_c=r_c, kernel_cols=(5, 6, 7), ring_cols=(4, 8), q_on=Q_ON, m=2, p_end=-1.0)   # the ladder's policy: no trip
    kw = b.coupler_kw(b.g2r_kw("v8_open", "L1"))
    kw.update(rain_schedule=((0.0, 0.0125, 0.5),), extra_switches=(0.02,), elevation=False)
    c, net, info, rain, dd = w.coupler_for(cfg, "pad", 0.21, host, **kw)
    t_end = 0.03
    res = c.run(t_end=t_end, rain=rain)
    t = np.asarray(res.times, float)
    for s_ in (0.0125, 0.02, t_end):
        assert np.min(np.abs(t - s_)) < 1e-12, s_
    assert int(np.asarray(res.fb_halvings)[1:].sum()) == 0
    nominal = [w.ph.rnd(w.DT_STORM) if rain(x) > 0 else w.ph.rnd(w.DT_REC) for x in t[:-1]]
    assert all(dt_ <= n_ + 1e-12 for dt_, n_ in zip(np.diff(t), nominal))
    assert c.submodel_dt_frac == 1 / 128 and c.substeps == 40 and c._m44 is None
    assert c.native_handoff == "same" and c.drain_pieces == 2 and c.drain_mode == "refresh"
    assert host.piece_log and {p_[1] for p_ in host.piece_log} == {0, 1}


@pytest.fixture(scope="module")
def r_c():
    return _r_c()


def _r_c():
    from test_w4b1d_stability import _calibrate_g
    from test_w4b2d_coupler import ROWS_SEG
    g_, net0, cfg0 = _calibrate_g()
    r = np.zeros(cfg0.ny)
    for k_, rows in enumerate(ROWS_SEG["pad"]):
        for j_ in rows:
            r[j_] = 2.0 / max(float(g_[k_]), 1e-9)
    return r


# ==== T4: V8's top storage from the chunk-boundary checkpoints (§2.3, §11-9) ==================================================================
def _ck_run(r_c, tmp_path, n_chunks=4):
    """A two-piece M47/M49 mock run with run_coupled's checkpoint writer (c<row>.npz, the state at the start of row `row`; M39's end state
    last) beside the top_cells hook's samples (chunk starts, then the end state)."""
    from test_w4b1d_stability import _chain
    from test_w4b2g_coupler import PiecedHost, Q_ON, FB, DT
    b = _b3()
    mk = lambda cfg: PiecedHost(cfg, 0.25, r_c=r_c, kernel_cols=(5, 6, 7), ring_cols=(4, 8), q_on=Q_ON, m=2)   # noqa: E731
    c, net, cfg, host = _chain("pad", "loam", 0.25, 0.21, host=mk, feedback=FB, archive_iterates=True, native_handoff="same",
                               drain_pieces=2, drain_mode="refresh")
    c.dt_h = DT
    cells = tuple(b.w2.v8_top_cells("open")) + tuple((j_, 4) for j_ in range(6))      # the ring cells respond on the mock
    ckdir = tmp_path / "checkpoints"
    ckdir.mkdir()
    hook = []

    def on_start(k_, ck):
        np.savez(str(ckdir / f"c{k_ + 1:04d}.npz"), ck=np.array(ck, dtype=object))
        hook.append((float(ck["t"]), b.w.top_storage(cfg, ck["host"]["press"], ck["host"].get("satur"), cells)))
    res = c.run(t_end=n_chunks * DT, rain=lambda t: 0.0, on_chunk_start=on_start, final_checkpoint=True)
    np.savez(str(tmp_path / "coupled.npz"), times=np.asarray(res.times), press=host.press)
    return b, cfg, cells, res, hook, host


def test_T4a_the_checkpoint_series_equals_the_hooks_samples_with_the_end_once(r_c, tmp_path):
    b, cfg, cells, res, hook, host = _ck_run(r_c, tmp_path)
    got = b.top_series(cfg, str(tmp_path), cells, times=res.times)
    assert got.shape == (len(res.times), 2)
    assert got.tolist() == [list(x) for x in hook]                                       # exact
    assert np.all(np.diff(got[:, 0]) > 0) and abs(got[-1, 0] - res.times[-1]) < 1e-12
    end = b.w.top_storage(cfg, host.press, None, cells)                                 # the top_cells path's end sample (host.press)
    assert got[-1, 1] == end and len(np.unique(got[:, 0])) == got.shape[0]
    assert np.ptp(got[:, 1]) > 0.0                                                       # the series moves on the mock


def test_T4b_the_series_refuses_a_missing_checkpoint_or_times_off_the_run(r_c, tmp_path):
    b, cfg, cells, res, hook, host = _ck_run(r_c, tmp_path)
    with pytest.raises(ValueError):
        b.top_series(cfg, str(tmp_path), cells, times=list(res.times[:-1]))
    with pytest.raises(ValueError):
        b.top_series(cfg, str(tmp_path), cells, times=list(res.times[:-1]) + [res.times[-1] + 1e-6])
    os.remove(str(tmp_path / "checkpoints" / "c0002.npz"))
    with pytest.raises(ValueError):
        b.top_series(cfg, str(tmp_path), cells, times=res.times)


def test_T4c_the_end_self_check_reads_the_run_end_fields(r_c, tmp_path):
    """§11-9: the end value from the final checkpoint equals the one from coupled.npz's end fields (A1's native self-check)."""
    b, cfg, cells, res, hook, host = _ck_run(r_c, tmp_path)
    chk = b.top_end_check(cfg, str(tmp_path), cells)
    assert chk["pass_"] and chk["from_checkpoint"] == chk["from_end_fields"]
    np.savez(str(tmp_path / "coupled.npz"), times=np.asarray(res.times), press=host.press + 0.01)
    assert not b.top_end_check(cfg, str(tmp_path), cells)["pass_"]


# ==== T5: the drywell under M47 and M49 (§6 T5, §11-5) ======================================================================================
def _dw_run(r_c, n_chunks=4, fail=None):
    """The RC construction's chain (20 channel segments, the drywell with its 43 slices, the junction, the backing-up rule) under G2r's coupler
    settings on a two-piece ponding mock (a dry host, run-on for 1 h). For speed only: 24 sub-model nodes and a sub-model step of 1/8 chunk
    (the controls are T1's and T2's subject, not T5's)."""
    from test_w4b2g_coupler import PolicyPieced
    b = _b3()
    w = b.w
    sp = b.case_spec("rc_loam_dry")
    cfg = sp["cfg"]
    hk = {} if fail is None else dict(fail_piece=fail[0], fail_chunk=fail[1])
    host = PolicyPieced(cfg, 3.0, r_c=r_c, kernel_cols=(5, 6, 7), ring_cols=(4, 8), q_on=(lambda t: 3.0 if t < 2 / 48 - 1e-12 else 0.0), m=2,
                        p_end=-1.0, **hk)
    kw = b.coupler_kw(b.g2r_kw("rc_loam_dry", "L1"))
    kw.update(elevation=False, submodel_dt_frac=1 / 8)
    saved = w.N_SUB
    w.N_SUB = 24
    try:
        c, net, info, rain, dd = w.coupler_for(cfg, "rc", sp["S_eff"], host, **kw)
    finally:
        w.N_SUB = saved
    c.dt_h_fn, c.dt_h, c.adaptive_ratio = None, 1 / 48, None
    cks = {}
    res = None
    try:
        res = c.run(t_end=n_chunks / 48, rain=lambda t: 0.0, on_chunk_start=lambda k_, ck: cks.__setitem__(k_, ck))
    except RuntimeError as err:
        if fail is None:
            raise
        return b, c, net, info, host, None, cks, err
    return b, c, net, info, host, res, cks, None


def _Z(res):
    return {k_: np.asarray(getattr(res, k_)) for k_ in ("seg_capture", "seg_delivered", "seg_carry", "network_inflow", "fb_flag", "V_seg",
                                                       "link_vol", "part_Q", "part_F", "part_dS", "part_src", "times")}


@pytest.fixture(scope="module")
def dw_run(r_c):
    return _dw_run(r_c)


def test_T5a_the_drywell_fills_only_through_the_junction_and_the_M47_M49_books_hold_on_the_RC_chain(dw_run):
    b, c, net, info, host, res, cks, _e = dw_run
    Z = _Z(res)
    sids = [s_.sid for s_ in net.segments]
    dw = sids.index(20)
    assert len(sids) == 21 and len(net.links) == 20 and info["drywells"] and 20 in info["drywells"]
    m47 = b.d.m47_books(Z, res.ledger)
    assert m47["pass_"], m47["why"]
    for k_ in ("seg_capture", "seg_delivered", "seg_carry"):
        assert np.all(Z[k_][:, dw] == 0.0), k_
    assert not c.seg_sump.get(20)
    rep = b.drywell_report(Z, dw, len(net.links) - 1, c.part_slices[dw], V_max=float(net.V_max()[dw]))
    assert rep["pass_"], rep["why"]
    assert rep["junction_m3"] > 0.0 and Z["V_seg"][-1, dw] > 0.0 and rep["n_full"] == 0
    recs = [r_["m49"] for r_ in c.fb_iterates if r_["retained"]]
    link = b.m49_link(recs, Z["seg_capture"], c.seg_sump, sids, host.area)
    assert link["pass_"], link["why"]
    cells = {tuple(x) for x in recs[0]["cells"]}
    assert cells == set(map(tuple, host.cfg.sump_cells)) and (19, 6) not in cells and len(cells) == 19
    pieces = {(e_[0], e_[1]) for e_ in host.piece_log}
    assert pieces == {(k_, i_) for k_ in range(4) for i_ in (0, 1)}


def test_T5b_a_failure_in_a_piece_restores_the_chunk_start_with_the_carry_on_the_RC_chain(r_c):
    b, c, net, info, host, res, cks, err = _dw_run(r_c, n_chunks=4, fail=(1, 2))
    assert err is not None and res is None
    last = cks[max(cks)]
    assert max(cks) == 2 and abs(host.t - last["t"]) <= 1e-12 and c._m47_carry == last["carry"] and host.atomic_all is True


@pytest.mark.parametrize("how", ["capture", "cap_missing", "cells", "removal", "missing_chunk", "readback_missing", "no_sump_capture"])
def test_T5c_the_piece_link_fails_on_each_defect(dw_run, how):
    b, c, net, info, host, res, cks, _e = dw_run
    sids = [s_.sid for s_ in net.segments]
    recs = copy.deepcopy([r_["m49"] for r_ in c.fb_iterates if r_["retained"]])
    R = np.asarray(res.seg_capture, float).copy()
    if how == "capture":
        recs[1]["pieces"][0]["capture_m3"][3] += 1e-9
    elif how == "cap_missing":
        recs[2]["cap_m_d"] = None
    elif how == "cells":
        recs[0]["cells"][5] = [19, 6]
    elif how == "removal":
        pc = recs[1]["pieces"][1]
        pc["removed_m3"][0] = max(-pc["top_m_d"][0], 0.0) * pc["d"] * host.area * (1 + 1e-9) + 1e-12
    elif how == "missing_chunk":
        recs = recs[:-1]
    elif how == "readback_missing":
        del recs[0]["pieces"][1]["capture_m3"]
    elif how == "no_sump_capture":
        R[1, sids.index(19)] = 1e-9                                      # segment 19 has no sump cell: its capture is zero
    assert not b.m49_link(recs, R, c.seg_sump, sids, host.area)["pass_"]


def test_T5d_the_drywell_report_fails_when_its_books_do_not_close_on_a_chunk_below_V_max(dw_run):
    b, c, net, info, host, res, cks, _e = dw_run
    Z = _Z(res)
    dw = [s_.sid for s_ in net.segments].index(20)
    Z["link_vol"] = Z["link_vol"].copy()
    Z["link_vol"][2, -1] += 1e-9
    assert not b.drywell_report(Z, dw, len(net.links) - 1, c.part_slices[dw], V_max=float(net.V_max()[dw]))["pass_"]
    Z = _Z(res)
    Z["seg_capture"] = Z["seg_capture"].copy()
    Z["seg_capture"][1, dw] = 1e-12
    assert not b.drywell_report(Z, dw, len(net.links) - 1, c.part_slices[dw], V_max=float(net.V_max()[dw]))["pass_"]
