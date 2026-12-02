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


# ==== T6: the screen gates (§3.3, §11-3, §11-4, §11-5, §12-2) ================================================================================
def test_T6a_the_book_tolerances_are_the_registered_values():
    b = _b3()
    assert abs(b.TOL_BOOKS["V8"] - 3.4615e-4) < 1e-15 and abs(b.TOL_BOOKS["V4"] - 1.33505e-2) < 1e-15
    assert b.WINDOWS["V8"] == ((0.0, 0.5), (0.5, 1.0), (0.0, 1.1)) and b.WINDOWS["V4"] == ((0.0, b.w.T_END),)
    assert b.TOL_NET == 1e-8 and b.GAP_MAX == 0.01


def _rows(dts, resid):
    t, out = 0.0, []
    for dt_, r_ in zip(dts, resid):
        out.append(dict(t0=t, dt=dt_, resid_ss=r_))
        t = round(t + dt_, 9)
    return out


def test_T6b_the_books_per_decision_window():
    b = _b3()
    rows = _rows([0.25, 0.25, 0.25, 0.25, 0.1], [1e-4, 2e-4, -1e-4, 1e-4, 3e-5])
    got = b.books_windows(rows, ((0.0, 0.5), (0.5, 1.0), (0.0, 1.1)), 3.4615e-4)
    assert got["pass_"] and abs(got["windows"]["0-0.5"]["value"] - 3e-4) < 1e-18 and abs(got["windows"]["0-1.1"]["value"] - 3.3e-4) < 1e-18
    at = _rows([0.25, 0.25], [3.4615e-4 - 1e-4, 1e-4])                        # at the tolerance: passes
    assert b.books_windows(at, ((0.0, 0.5),), 3.4615e-4)["pass_"]
    over = _rows([0.25, 0.25], [3.4615e-4, 1e-9])
    assert not b.books_windows(over, ((0.0, 0.5),), 3.4615e-4)["pass_"]
    off = _rows([0.3, 0.3], [0.0, 0.0])                                        # 0.5 is not a chunk boundary
    r_ = b.books_windows(off, ((0.0, 0.5),), 1.0)
    assert not r_["pass_"] and r_["windows"]["0-0.5"]["value"] is None
    nan = _rows([0.25, 0.25], [float("nan"), 0.0])
    assert not b.books_windows(nan, ((0.0, 0.5),), 1.0)["pass_"]
    assert not b.books_windows([], ((0.0, 0.5),), 1.0)["pass_"]


def test_T6c_the_exchange_gap():
    b = _b3()
    assert b.gap_gate(0.0, 0.0)["pass_"] and b.gap_gate(0.01, 1.0)["pass_"] and b.gap_gate(-0.01, -1.0)["pass_"]
    assert not b.gap_gate(0.0100001, 1.0)["pass_"] and not b.gap_gate(1e-12, 0.0)["pass_"]
    assert not b.gap_gate(float("nan"), 1.0)["pass_"] and not b.gap_gate(0.0, float("inf"))["pass_"] and not b.gap_gate(None, 1.0)["pass_"]


@pytest.mark.parametrize("case,n_parts,n_dw", [("rc_loam_dry", 83, 43), ("rc_fo_loam_dry", 38, 0), ("v8_open", 42, 0), ("v8_amp", 38, 0)])
def test_T6d_the_part_inventory_from_the_construction(case, n_parts, n_dw):
    b = _b3()
    names = b.expected_parts(case)
    assert len(names) == n_parts and sum(x.startswith("dw:") for x in names) == n_dw and len(set(names)) == len(names)


def test_T6e_C_sub_over_the_complete_inventory():
    b = _b3()
    names = ["wet:0", "dry:0", "dw:1:0", "dw:1:1"]
    rng = np.random.default_rng(3)
    Q, F, S = (rng.normal(size=(5, 4)) * 1e-3 for _ in range(3))
    dS = Q - F + S
    Z = dict(part_names=np.array(names, dtype=object), part_dS=np.vstack([np.zeros(4), dS]), part_Q=np.vstack([np.zeros(4), Q]),
             part_F=np.vstack([np.zeros(4), F]), part_src=np.vstack([np.zeros(4), S]))
    assert b.c_sub(Z, names)["pass_"]
    assert not b.c_sub(Z, names + ["dw:1:2"])["pass_"]                     # a missing part fails
    assert not b.c_sub(Z, names[::-1])["pass_"]                            # the inventory in the constructed order
    Z2 = dict(Z, part_dS=Z["part_dS"].copy())
    Z2["part_dS"][3, 2] += 2e-6                                            # E above 1 mL + 1e-8 G
    assert not b.c_sub(Z2, names)["pass_"]
    Z3 = dict(Z, part_Q=Z["part_Q"].copy())
    Z3["part_Q"][2, 1] = float("nan")
    assert not b.c_sub(Z3, names)["pass_"]


@pytest.mark.parametrize("case", ["v8_open", "v8_amp", "rc_loam_dry", "rc_clay_wet", "rc_fo_loam_dry", "rc_fo_clay_wet", "FOw"])
def test_T6f_G_M26_as_built(case):
    """§11-4, §12-2: C_top as built = W4b-2 §2.2 / §2.4's values to 1e-6 m^3; on RC the channel's V_max = S_eff, the drywell's = S_dw and
    the total their sum (1e-9 m^3); elsewhere sum V_max = S_eff."""
    b = _b3()
    r_ = b.gm26(case)
    assert r_["pass_"], r_["why"]
    assert set(r_["checks"]) == ({"C_top", "channel", "drywell", "total"} if case.startswith("rc_") and not case.startswith("rc_fo") else {"C_top", "total"})


def test_T6g_G_M26_fails_on_a_wrong_registered_value(monkeypatch):
    b = _b3()
    monkeypatch.setitem(b.C_TOP_REG, "rc_loam_dry", b.C_TOP_REG["rc_loam_dry"] + 2e-6)
    assert not b.gm26("rc_loam_dry")["pass_"]


def _ev_ok(rung="V4", rc=True):
    b = _b3()
    t_end = b.w.T_END if rung == "V4" else 1.1
    win = b.WINDOWS[rung]
    rows = _rows([t_end / 2, t_end - t_end / 2], [1e-5, -1e-5]) if rung == "V4" else _rows([0.25, 0.25, 0.25, 0.25, 0.1], [1e-5] * 5)
    bw = b.books_windows(rows, win, b.TOL_BOOKS[rung])
    return dict(rung=rung, t_end=t_end, reached=t_end, stopped=None, terminated=False, error=None, n_flagged=0, flagged=[],
                iters_mean=3.2, iters_max=6, host_restores=4, books=bw, network_closure_m3=1e-12,
                c_sub=dict(pass_=True, E=1e-9, bound=1e-6), m26=dict(pass_=True),
                control=dict(books=b.books_windows(rows, ((0.0, t_end),), b.TOL_BOOKS[rung]), schedule_identity=True, complete=True),
                m47=dict(pass_=True, why=[]), m49=dict(pass_=True, why=[]), drywell=(dict(pass_=True, why=[]) if rc else None),
                gap=b.gap_gate(1e-4, 1.0))


MUT = [("reached", "S1", lambda e: e.update(reached=e["t_end"] - 1e-3)), ("stopped", "S1", lambda e: e.update(stopped=dict(reason="flagged"))),
       ("terminated", "S1", lambda e: e.update(terminated=True)), ("error", "S1", lambda e: e.update(error="RuntimeError()")),
       ("reached_none", "S1", lambda e: e.update(reached=None)),
       ("flag", "S2", lambda e: e.update(n_flagged=1, flagged=[7])), ("flag_none", "S2", lambda e: e.update(n_flagged=None)),
       ("books", "S3", lambda e: e.update(books=dict(e["books"], pass_=False))), ("net", "S3", lambda e: e.update(network_closure_m3=1.1e-8)),
       ("net_nan", "S3", lambda e: e.update(network_closure_m3=float("nan"))), ("csub", "S3", lambda e: e.update(c_sub=dict(pass_=False))),
       ("m26", "S3", lambda e: e.update(m26=dict(pass_=False))), ("ctl_none", "S3", lambda e: e.update(control=None)),
       ("ctl_books", "S3", lambda e: e["control"].update(books=dict(e["control"]["books"], pass_=False))),
       ("ctl_ident", "S3", lambda e: e["control"].update(schedule_identity=False)), ("ctl_complete", "S3", lambda e: e["control"].update(complete=False)),
       ("m47", "S4", lambda e: e.update(m47=dict(pass_=False, why=["x"]))), ("m49", "S4", lambda e: e.update(m49=dict(pass_=False, why=["x"]))),
       ("m49_none", "S4", lambda e: e.update(m49=None)), ("drywell", "S4", lambda e: e.update(drywell=dict(pass_=False, why=["x"]))),
       ("gap", "S5", lambda e: e.update(gap=dict(pass_=False))), ("gap_none", "S5", lambda e: e.update(gap=None))]


def test_T6h_the_screen_passes_on_a_complete_run():
    b = _b3()
    for rung, rc in (("V4", True), ("V4", False), ("V8", False)):
        s_ = b.screen(_ev_ok(rung, rc))
        assert s_["pass_"] and all(s_[k_]["pass_"] for k_ in ("S1", "S2", "S3", "S4", "S5")), s_


@pytest.mark.parametrize("name,gate,mut", MUT, ids=[m_[0] for m_ in MUT])
def test_T6i_each_clause_fails_alone(name, gate, mut):
    b = _b3()
    ev = _ev_ok("V4", True)
    mut(ev)
    s_ = b.screen(ev)
    assert not s_["pass_"] and not s_[gate]["pass_"]
    assert all(s_[k_]["pass_"] for k_ in ("S1", "S2", "S3", "S4", "S5") if k_ != gate), (name, s_)


def test_T6j_an_RC_run_without_its_drywell_report_fails_S4():
    b = _b3()
    ev = _ev_ok("V4", True)
    ev["drywell"] = None
    assert not b.screen(ev, rc=True)["S4"]["pass_"]
    assert b.screen(_ev_ok("V4", False), rc=False)["S4"]["pass_"]


def _m47_Z(n_seg=21, n=6, seed=5):
    rng = np.random.default_rng(seed)
    R = np.vstack([np.zeros(n_seg), np.abs(rng.normal(size=(n, n_seg))) * 1e-3])
    R[:, -1] = 0.0                                                           # the drywell captures nothing
    C = np.zeros((n + 1, n_seg))
    A = np.zeros_like(R)
    for k_ in range(1, n + 1):
        A[k_] = np.maximum(R[k_] + C[k_ - 1], 0.0)
        C[k_] = C[k_ - 1] + R[k_] - A[k_]
    return dict(seg_capture=R, seg_delivered=A, seg_carry=C, network_inflow=np.concatenate([[0.0], A[1:].sum(axis=1)]),
                fb_flag=np.zeros(n + 1, bool)), dict(pending=float(C[-1].sum()), pending0=float(C[0].sum()))


def test_T6k_M47s_books_on_a_21_segment_network():
    b = _b3()
    Z, led = _m47_Z()
    assert b.d.m47_books(Z, led)["pass_"]
    Z2 = copy.deepcopy(Z)
    Z2["seg_carry"][3, 20] += 1e-12
    assert not b.d.m47_books(Z2, led)["pass_"]


# ==== T7: A0's readings (§3.2, §11-2, §12-1) ==================================================================================================
def _need_archive(*paths):
    for p_ in paths:
        if not os.path.exists(p_):
            pytest.skip(f"archive absent: {p_}")


@pytest.fixture(scope="module")
def g2_d160_items():
    b = _b3()
    _need_archive(os.path.join(b.G2_DIR, "coupled.npz"), os.path.join(b.g.SRC_D, "D160", "coupled.npz"))
    PG = b.g.part_g2(b.g.OUT, "G2")
    PD = b.d.part_d(b.g.SRC_D, "D160")
    return PG["P"]["items"], PD["P"]["items"]


def test_T7a_the_own_schedule_reader_reproduces_W4b2gs_G2_items(g2_d160_items):
    """§11-2: A0b's reader (W4b-2h's acceptance through this package's adapter, carry-aware, then W4b-2i's items) on G2's archive equals
    W4b-2g's E2 items for G2, value, budget and read status, item by item."""
    b = _b3()
    Xa, items = b.obs_items(b.g.OUT, "G2", b.g.STAGE_JSON["G2"], "W4b2g_M2_G2", os.path.join(b.g.OUT, "M2_G2_meter.npz"))
    want = {b.obs_key(x): x for x in g2_d160_items[0]}
    got = {b.obs_key(x): x for x in items}
    assert set(got) == set(want) and len(got) == 1800
    for k_, x in want.items():
        y_ = got[k_]
        assert (y_["b"], y_["comparable"], y_["values"]) == (x["b"], x["comparable"], x["values"]), k_
    assert Xa["accepted"] and Xa["A"]["A5"]["pass_"]


def test_T7b_the_comparison_reproduces_G2_minus_D160_on_the_frozen_population(g2_d160_items):
    b = _b3()
    iG, iD = g2_d160_items
    pop = b.obs_population(iG, "G2", iD, "D160")
    assert len(pop) == b.A0B_N == 1640
    r_ = b.obs_distance(iG, "G2", iD, "D160", pop)
    assert r_["complete"] and r_["n"] == 1640 and r_["max_over_b"] == b.A0B_MAX == 2.606604330443991 and r_["n_exceed"] == b.A0B_COUNT == 109
    assert r_["at"] == ["depth_mm", "row", 8, "0.29164999999999996"]
    assert b.pop_sha(pop) == b.pop_sha(b.obs_population(iG, "G2", iD, "D160"))


def _items(arm, vals, b_=1.0):
    return [dict(id="V", level="row", row=j_, e="0.1", b=b_, comparable=True, values={arm: v_}) for j_, v_ in enumerate(vals)]


def test_T7c_A0bs_reading_at_the_thresholds():
    """§11-2: A0b passes when max |A0b - G2| / b <= 2.606604330443991 with <= 109 items above b, and the same against D160; a key A0b does
    not read fails (incomplete)."""
    b = _b3()
    n = 200
    base = [0.0] * n
    pop = b.obs_population(_items("G2", base), "G2", _items("D160", base), "D160")
    ok = [b.A0B_MAX if j_ == 0 else (1.5 if j_ <= 108 else 0.5) for j_ in range(n)]
    dG = b.obs_distance(_items("A0b", ok), "A0b", _items("G2", base), "G2", pop)
    dD = b.obs_distance(_items("A0b", ok), "A0b", _items("D160", base), "D160", pop)
    assert dG["n_exceed"] == 109 and dG["max_over_b"] == b.A0B_MAX
    assert b.a0b_reading(dG, dD)["pass_"]
    hi = list(ok)
    hi[0] = b.A0B_MAX * (1 + 1e-12)
    assert not b.a0b_reading(b.obs_distance(_items("A0b", hi), "A0b", _items("G2", base), "G2", pop), dD)["pass_"]
    assert not b.a0b_reading(dG, b.obs_distance(_items("A0b", hi), "A0b", _items("D160", base), "D160", pop))["pass_"]
    many = list(ok)
    many[150] = 1.2
    assert not b.a0b_reading(b.obs_distance(_items("A0b", many), "A0b", _items("G2", base), "G2", pop), dD)["pass_"]
    miss = _items("A0b", ok)
    miss[7]["values"]["A0b"] = None
    dm = b.obs_distance(miss, "A0b", _items("G2", base), "G2", pop)
    assert not dm["complete"] and not b.a0b_reading(dm, dD)["pass_"]
    r_ = b.a0b_reading(dG, dD)
    assert r_["dense"] == "not read (schedule-bound reader)"


def test_T7d_the_schedule_difference_report():
    b = _b3()
    ref = [0.1, 0.1, 0.05, 0.05, 0.2]
    t = np.concatenate([[0.0], np.cumsum([0.1, 0.1, 0.1, 0.2])])
    r_ = b.schedule_diff(t, ref)
    assert r_["chunks"] == 4 and r_["chunks_ref"] == 5 and r_["first_diff"] == 2
    assert r_["only_ref"] == [0.25] and r_["only_new"] == [] and r_["differing"][0] == [2, 0.1, 0.05]
    assert b.schedule_diff(np.concatenate([[0.0], np.cumsum(ref)]), ref)["first_diff"] is None


def _arch(dirp, m44=False, exports=False, wall=1.0, extra=None, hdr_cap=14400.0, header_more=None):
    """A minimal archive: coupled.npz (times, V_seg, the ledger with its wall time, m49_pieces, optional m44_*), iterates.json and iterates.jsonl
    with one retained record carrying M47's capture_m3 and the M49 record, one checkpoint."""
    os.makedirs(dirp, exist_ok=True)
    m49 = dict(mode="refresh", m=2, scale=1.0, cells=[[0, 6]], pieces=[dict(d=0.5, W_start_m=[0.1], top_m_d=[-0.2]) for _ in range(2)])
    if exports:
        m49["cap_m_d"] = [0.3]
        for pc in m49["pieces"]:
            pc.update(removed_m3=[0.01], capture_m3=[0.01])
    rec = dict(k=0, retained=True, m47=dict(capture_m3=[0.02], delivered_m3=[0.02]), m49=m49)
    arrs = dict(times=np.array([0.0, 0.1]), V_seg=np.array([[0.0], [0.5]]), ledger=json.dumps(dict(resid=1e-9, wall_s=wall)),
                m49_pieces=json.dumps([m49]))
    if m44:
        arrs["m44_host_cap"] = np.array([0.003])
    arrs.update(extra or {})
    np.savez(os.path.join(dirp, "coupled.npz"), **arrs)
    json.dump(dict(names=["fill:0"], sids=[0], schema=3, records=[rec]), open(os.path.join(dirp, "iterates.json"), "w"))
    hdr = dict(settings=dict(kind="rc_fo", stop=dict(stop_flagged=3, wall_cap_s=hdr_cap)), caller=dict(prereg="p", arm="a", change="c", window="fo"),
               created="now")
    hdr.update(header_more or {})
    with open(os.path.join(dirp, "iterates.jsonl"), "w") as f_:
        f_.write(json.dumps(hdr) + "\n" + json.dumps(dict(event="iterate", record=rec)) + "\n")


def test_T7e_A0as_frozen_schema_excludes_only_m44_and_the_M49_exports(tmp_path):
    b = _b3()
    r_, n_ = str(tmp_path / "G2"), str(tmp_path / "A0a")
    _arch(r_, m44=True, exports=False, wall=5.0)
    _arch(n_, m44=False, exports=True, wall=7.0, hdr_cap=None)
    for part in (b.a0a_series, b.a0a_records, b.a0a_stream):
        assert part(n_, r_)["pass_"], part.__name__
    n2_ = str(tmp_path / "A0a_m44")
    _arch(n2_, m44=True, exports=True, hdr_cap=None)
    assert not b.a0a_series(n2_, r_)["pass_"]                                 # the new run has no m44 arrays
    n3_ = str(tmp_path / "A0a_V")
    _arch(n3_, exports=True, hdr_cap=None, extra=dict(V_seg=np.array([[0.0], [0.5000000001]])))
    assert not b.a0a_series(n3_, r_)["pass_"]
    n4_ = str(tmp_path / "A0a_hdr")
    _arch(n4_, exports=True, hdr_cap=None, header_more=dict(start=dict(t=0.1)))
    assert not b.a0a_stream(n4_, r_)["pass_"]


def test_T7f_the_M49_normalization_keeps_M47s_capture(tmp_path):
    """capture_m3 is also M47's per-segment record: only the M49 record's exports are dropped."""
    b = _b3()
    r_, n_ = str(tmp_path / "G2"), str(tmp_path / "A0a")
    _arch(r_, m44=True)
    _arch(n_, exports=True, hdr_cap=None)
    J = json.load(open(os.path.join(n_, "iterates.json")))
    J["records"][0]["m47"]["capture_m3"] = [0.03]
    json.dump(J, open(os.path.join(n_, "iterates.json"), "w"))
    assert not b.a0a_records(n_, r_)["pass_"]


def test_T7g_the_controls_audit_on_G2s_archive_and_a_wrong_cap(monkeypatch):
    """§12-1: the realized controls from the run's own evidence -- every booked native deck's MaxStep = rnd(chunk / 32), every booked sub-model
    march's cap = chunk / 128 with its steps within it, 40 network substeps per chunk (M43)."""
    b = _b3()
    _need_archive(os.path.join(b.G2_DIR, "coupled.npz"))
    r_ = b.controls_audit(b.G2_DIR)
    assert r_["pass_"], r_["why"]
    assert r_["decks"] == 160 and r_["chunks"] == 80                         # the booked natives: 80 chunks x 2 pieces
    real = b.pf_logs.read_pfidb

    def bad(p_):
        d_ = real(p_)
        if os.path.basename(p_).startswith("c0005"):
            d_ = dict(d_, **{"TimeStep.MaxStep": "0.000109"})
        return d_
    monkeypatch.setattr(b.pf_logs, "read_pfidb", bad)
    assert not b.controls_audit(b.G2_DIR)["pass_"]


def test_T7h_the_exported_cap_equals_the_coarse_cap_recomputed_from_the_chunks_state(dw_run):
    b, c, net, info, host, res, cks, _e = dw_run
    ret = [r_ for r_ in c.fb_iterates if r_["retained"]]
    recs = [r_["m49"] for r_ in ret]
    acc = [r_["accepted"] for r_ in ret]
    chk = b.cap_check(recs, acc, np.asarray(res.V_seg), np.asarray(res.times), net, c.seg_sump, host.area)
    assert chk["pass_"], chk["why"]
    bad = copy.deepcopy(recs)
    bad[1]["cap_m_d"][2] *= 1 + 1e-9
    assert not b.cap_check(bad, acc, np.asarray(res.V_seg), np.asarray(res.times), net, c.seg_sump, host.area)["pass_"]


# ==== the M2 meters on the FO runs (§11-5, §12-3) =============================================================================================
def test_TM1_the_meter_geometry_follows_the_FO_soil():
    """W4b-2q's rep_geom is FO loam; the clay FO runs need their own porosity, the region and faces unchanged."""
    b = _b3()
    q = b.u.q
    _cfg, g0, reg0 = q.rep_geom()
    gL, regL = b.meter_geom("rc_fo_loam_dry")
    assert b.v.s._deep_eq(gL, g0) and b.v.s._deep_eq(regL, reg0)
    gF, _r = b.meter_geom("FOw")
    assert b.v.s._deep_eq(gF, g0)
    gC, regC = b.meter_geom("rc_fo_clay_wet")
    assert b.v.s._deep_eq(regC, reg0) and not b.v.s._deep_eq(gC, g0)
    with pytest.raises(ValueError):
        b.meter_geom("rc_loam_dry")                                         # the meter reader is FO-fixed (§12-3)


def test_TM2_the_source_to_sump_mapping_on_G2s_archive():
    """§12-3: the native source field is never nonzero in R's sealed cells, and in the top layer only on the sump top cells."""
    b = _b3()
    _need_archive(os.path.join(b.G2_DIR, "coupled.npz"))
    r_ = b.source_mapping(b.G2_DIR, b.case_spec("FOw")["cfg"])
    assert r_["pass_"] and r_["files"] == 545 and r_["sealed_nonzero"] == 0 and r_["top_outside"] == []


def _meter_npz(path, srcR, infil):
    keep = {}
    for q_, (s_, i_) in enumerate(zip(srcR, infil)):
        keep[f"c{q_:04d}_cls_src_R"] = np.asarray(s_, float)
        keep[f"c{q_:04d}_cls_infil"] = np.asarray(i_, float)
        keep[f"c{q_:04d}_dt"] = np.full(np.asarray(s_).shape[0], 1e-4)
    np.savez(path, **keep)


def _link_case(tmp_path, n_chunks=3, m=2, nrow=3):
    rng = np.random.default_rng(11)
    cells = [[j_, 6] for j_ in range(nrow)]
    recs, srcR, infil, rows = [], [], [], []
    R = np.zeros((n_chunks + 1, nrow))
    for c_ in range(n_chunks):
        pcs = []
        for p_ in range(m):
            cap = np.abs(rng.normal(size=nrow)) * 1e-4
            steps = rng.dirichlet(np.ones(4), size=nrow).T                  # (4 steps, nrow), each column sums to 1
            srcR.append(-steps * cap[None, :])
            infil.append(steps * cap[None, :] * 1.01)
            pcs.append(dict(d=0.5, capture_m3=[float(x) for x in cap]))
            rows.append(dict(chunk=c_, piece=p_, name=f"c{c_:04d}p{p_}a0"))
            R[c_ + 1] += cap
        recs.append(dict(cells=cells, pieces=pcs))
    p = str(tmp_path / "pieces_meter.npz")
    _meter_npz(p, srcR, infil)
    return recs, rows, R, p


def test_TM3_the_per_piece_per_row_link_and_its_defects(tmp_path):
    """§12-3: every piece and row, |booked capture + metered source| <= 1e-12 m^3; complete coverage; the chunk-level identity beside it."""
    b = _b3()
    recs, rows, R, p = _link_case(tmp_path)
    r_ = b.piece_meter_link(recs, rows, p, R)
    assert r_["pass_"] and r_["pieces"] == 6 and r_["rows"] == 3 and r_["max_abs_m3"] <= 1e-12 and r_["chunk_level_max_m3"] <= 1e-12
    bad = copy.deepcopy(recs)
    bad[1]["pieces"][0]["capture_m3"][2] += 2e-12
    assert not b.piece_meter_link(bad, rows, p, R)["pass_"]
    z_ = dict(np.load(p))
    z_.pop("c0003_cls_src_R")
    p2 = str(tmp_path / "missing.npz")
    np.savez(p2, **z_)
    assert not b.piece_meter_link(recs, rows, p2, R)["pass_"]               # a missing piece meter
    nocap = copy.deepcopy(recs)
    del nocap[2]["pieces"][1]["capture_m3"]
    assert not b.piece_meter_link(nocap, rows, p, R)["pass_"]


def test_TM4_the_sink_against_infiltration_report(tmp_path):
    """§12-3: per region-row and step, the sump sink (-src_R) against the infiltration out of the pond (cls_infil); labelled, not a cell balance."""
    b = _b3()
    recs, rows, R, p = _link_case(tmp_path)
    r_ = b.sink_report(p, len(rows))
    assert r_["label"] == "sink against infiltration (not a cell balance)"
    assert r_["n_steps_rows"] == 6 * 4 * 3 and r_["n_sink_above_infil"] == 0 and abs(r_["ratio_total"] - 1 / 1.01) < 1e-12
    assert len(r_["sink_by_row_m3"]) == 3 and r_["max_sink_minus_infil_m3"] < 0.0


# ==== T8: A-R, the references' tolerance pair (§3.4, §11-6, §12-7) ===========================================================================
def test_T8a_the_registry_of_reference_chains():
    """§11-6, §12-7: ten references, 24 phase decks (four for each V8 reference, two for each V4), 14 restart-dependent; every archived deck at
    ResidualTol 1e-6; the order (the V8 chains first, then RC loam dry ... FO clay wet); each later phase reads its predecessor's final press."""
    b = _b3()
    assert [r_["ref"] for r_ in b.AR_REFS] == ["v8_open", "v8_amp", "rc_loam_dry", "rc_loam_wet", "rc_clay_dry", "rc_clay_wet", "rc_fo_loam_dry",
                                              "rc_fo_loam_wet", "rc_fo_clay_dry", "rc_fo_clay_wet"]
    _need_archive(b.AR_RUNS)
    reg = b.ar_registry()
    assert reg["pass_"], reg["why"]
    assert reg["decks"] == 24 and reg["restart_dependent"] == 14 and reg["tolerances"] == ["1e-06"]


def test_T8b_the_tightened_deck_changes_ResidualTol_only():
    b = _b3()
    db = {"Solver.Nonlinear.ResidualTol": "1e-06", "TimingInfo.StopTime": "0.3", "Geom.domain.ICPressure.FileName": "x_s1.out.press.00020.pfb"}
    new, ch = b.ar_deck(db)
    assert new["Solver.Nonlinear.ResidualTol"] == "1e-07" and set(ch) == {"Solver.Nonlinear.ResidualTol"}
    assert {k_: v_ for k_, v_ in new.items() if k_ != "Solver.Nonlinear.ResidualTol"} == {k_: v_ for k_, v_ in db.items() if k_ != "Solver.Nonlinear.ResidualTol"}
    assert b.ar_deck_check(db, new)["pass_"]
    assert not b.ar_deck_check(db, dict(new, **{"TimingInfo.StopTime": "0.31"}))["pass_"]
    assert not b.ar_deck_check(db, dict(db))["pass_"]                         # unchanged tolerance fails


@pytest.mark.parametrize("ref", ["v8_open", "rc_loam_dry", "rc_fo_clay_wet"])
def test_T8c_the_summary_rebuilt_from_the_archived_outputs_is_the_archived_summary(ref):
    """§11-6, T8: the summary arrays rebuilt from a chain's outputs (the phases' press, satur x porosity, overland sums, the meter plane) equal
    the archived summary bit for bit; every other entry is the archived construction."""
    b = _b3()
    _need_archive(b.AR_RUNS)
    r_ = b.ar_by_ref(ref)
    S = b.rebuild_summary(os.path.join(b.AR_RUNS, r_["tag"]), r_["tag"], r_["phases"], b.ar_archived_summary(r_["tag"]))
    Z = b.ar_archived_summary(r_["tag"])
    for k_ in b.AR_REBUILT:
        if k_ in Z:
            assert b.v._arr_eq(S[k_], Z[k_]), k_


@pytest.mark.parametrize("ref", ["v8_open", "v8_amp", "rc_loam_dry", "rc_clay_dry"])
def test_T8d_each_reference_meter_reproduces_its_local_series_on_the_archived_output(ref):
    """§11-6: the meter on the archived local output reproduces the banked local series (e.g. RC loam dry 3.4291108977751596 m^3)."""
    b = _b3()
    _need_archive(b.AR_RUNS)
    r_ = b.ar_by_ref(ref)
    base = b.ar_baseline(ref)
    assert base["pass_"], base["why"]
    want = dict(rc_loam_dry=3.4291108977751596, rc_clay_dry=2.7705720292315776)
    if ref in want:
        assert base["q"]["R"] == want[ref]
    else:
        ser = np.load(os.path.join(b.w2.SERIES, r_["series"] + ".npz"), allow_pickle=True)
        assert set(base["q"]) == set(b.AR_Q[ref])
        if ref == "v8_open":
            assert abs(base["q"]["ratio"] - 1.2225) < 5e-5 and abs(base["q"]["s_eq"] - 0.9870) < 5e-5
        else:
            assert abs(base["q"]["gain"] - 0.0166) < 5e-5
        assert ser["times"].size > 0


def test_T8e_a_reference_stands_within_one_third_of_its_smallest_margin():
    """§3.4 with §11-6's unrounded margins from the registered constants: |tight - local| <= margin / 3 per quantity, at equality inclusive."""
    b = _b3()
    assert abs(b.AR_TOL[("rc_loam_dry", "R")] - 0.04450166666666674) < 1e-15
    assert abs(b.AR_TOL[("rc_clay_wet", "R")] - (2.7702 - 2.2541) / 3) < 1e-15
    assert abs(b.AR_TOL[("v8_open", "s_eq")] - (0.9870 - 0.98) / 3) < 1e-15
    assert abs(b.AR_TOL[("rc_fo_loam_wet", "R")] - (3.3921 - 2.4740) / 3) < 1e-15
    tol = b.AR_TOL[("rc_loam_dry", "R")]
    assert b.ar_reading("rc_loam_dry", dict(R=3.0), dict(R=3.0 + tol))["stands"]
    assert not b.ar_reading("rc_loam_dry", dict(R=3.0), dict(R=3.0 + tol * (1 + 1e-9)))["stands"]
    assert not b.ar_reading("v8_open", dict(ratio=1.2, s_eq=0.99), dict(ratio=1.2, s_eq=None))["stands"]
    r_ = b.ar_reading("v8_open", dict(ratio=1.2, s_eq=0.99), dict(ratio=1.21, s_eq=0.9901))
    assert r_["stands"] and set(r_["by_q"]) == {"ratio", "s_eq"}


def _fake_arch(root, tag, phases, ic_tail="00040"):
    import pf_logs as _pl
    d_ = os.path.join(root, tag)
    os.makedirs(d_, exist_ok=True)
    for n_, p_ in enumerate(phases):
        db = {"Solver.Nonlinear.ResidualTol": "1e-06", "TimingInfo.StopTime": "0.3", "TimingInfo.DumpInterval": "0.0075"}
        if n_:
            db.update({"ICPressure.Type": "PFBFile", "Geom.domain.ICPressure.FileName": f"{tag}_{phases[n_ - 1]}.out.press.{ic_tail}.pfb"})
        b = _b3()
        b.u.q.write_db(os.path.join(d_, f"{tag}_{p_}.pfidb"), db)
        open(os.path.join(d_, f"{tag}_{p_}.out.press.{ic_tail}.pfb"), "w").write("archived")
    assert _pl.read_pfidb(os.path.join(d_, f"{tag}_{phases[0]}.pfidb"))["Solver.Nonlinear.ResidualTol"] == "1e-06"
    return d_


def test_T8f_a_chain_runs_its_phases_in_order_each_from_its_tightened_predecessor(tmp_path):
    b = _b3()
    tag, phases = "t_ref", ("storm", "rec")
    _fake_arch(str(tmp_path / "arch"), tag, phases)
    calls = []

    def runner(name, d_, limit_s):
        db = b.pf_logs.read_pfidb(os.path.join(d_, f"{name}.pfidb"))
        icf = db.get("Geom.domain.ICPressure.FileName")
        calls.append((name, db["Solver.Nonlinear.ResidualTol"], None if icf is None else open(os.path.join(d_, icf)).read()))
        open(os.path.join(d_, f"{name}.out.press.00040.pfb"), "w").write(f"tight {name}")
        return dict(rc=0, capped=False, complete=True, wall_s=1.0, limit_s=limit_s)
    rec = b.ar_chain(str(tmp_path / "out"), "x", str(tmp_path / "arch"), tag, phases, runner, deadline_s=100.0)
    assert rec["complete"] and [c_[0] for c_ in calls] == [f"{tag}_storm", f"{tag}_rec"]
    assert all(c_[1] == "1e-07" for c_ in calls) and calls[1][2] == f"tight {tag}_storm"      # the restart is the tightened output
    assert [p_["deck"]["pass_"] for p_ in rec["phases"]] == [True, True] and rec["phases"][1]["restart_sha256"] is not None
    with pytest.raises(SystemExit):
        b.ar_chain(str(tmp_path / "out"), "x", str(tmp_path / "arch"), tag, phases, runner, deadline_s=100.0)   # fresh directory


def test_T8g_an_incomplete_phase_ends_the_chain_incomplete(tmp_path):
    b = _b3()
    tag, phases = "t_ref", ("s1", "gap", "s2", "rec")
    _fake_arch(str(tmp_path / "arch"), tag, phases)
    seen = []

    def runner(name, d_, limit_s):
        seen.append(name)
        ok = not name.endswith("_gap")
        if ok:
            open(os.path.join(d_, f"{name}.out.press.00040.pfb"), "w").write("t")
        return dict(rc=(0 if ok else 1), capped=False, complete=ok, wall_s=1.0, limit_s=limit_s)
    rec = b.ar_chain(str(tmp_path / "out"), "y", str(tmp_path / "arch"), tag, phases, runner, deadline_s=100.0)
    assert not rec["complete"] and seen == [f"{tag}_s1", f"{tag}_gap"] and rec["why"]


# ==== T9: the checkpoint regression against the pre-M49 coupler (§12-5) =======================================================================
def test_T9_the_one_piece_M47_checkpoints_equal_the_pre_M49_fixture(r_c):
    """§12-5: W4b-2d's one-piece M47 mock run (test_w4b2d_coupler._run, handoff 'same') on the current coupler -- every chunk-start checkpoint
    equal, key for key and array for array (types included), to the fixture the coupler at 47be373^ wrote (its sha256 checked first)."""
    import hashlib
    import pickle
    from test_w4b2d_coupler import _run
    b = _b3()
    here = os.path.dirname(os.path.abspath(__file__))
    meta = json.load(open(os.path.join(here, "fixtures", "w4b3_T9_ck_pre_m49.json")))
    raw = open(os.path.join(here, "fixtures", meta["fixture"]), "rb").read()
    assert hashlib.sha256(raw).hexdigest() == meta["sha256"]
    F = pickle.loads(raw)
    c, net, host, res, cks = _run(r_c, handoff="same")
    assert sorted(cks) == sorted(F["cks"]) == list(range(8))
    for k_ in sorted(cks):
        assert sorted(cks[k_]) == sorted(F["cks"][k_]), k_
        for key in cks[k_]:
            assert b.v.s._deep_eq(cks[k_][key], F["cks"][k_][key]), (k_, key)
    assert "drain_pieces" not in cks[0] and "drain_mode" not in cks[0]


# ==== T10a: the driver's decisions -- deadlines, the proceed table, the criteria's outcomes, the predictions (§3.5, §4.2, §11-8, §11-10, §12-4, §12-6)
def test_T10a_the_deadlines_are_the_cap_or_the_allowance_left():
    """§11-10: a launch's deadline = min(its cap, the allowance left); stage A 30 h, stage B 50 h of native runs; the caps registered."""
    b = _b3()
    assert b.ALLOW_S == dict(A=30 * 3600.0, B=50 * 3600.0)
    assert b.CAP_S["A0a"] == b.CAP_S["A0b"] == 75 * 60.0 and b.CAP_S["A4"] == 3 * 3600.0 and b.CAP_S["A2"] == b.CAP_S["A3"] == 6 * 3600.0
    assert b.CAP_S["A1"] == 2 * 3600.0 and b.AR_DEADLINE_S == 3 * 3600.0
    assert b.cap_of(("rc_fo_clay_wet", "L1")) == 3 * 3600.0 and b.cap_of(("rc_clay_wet", "L1")) == 6 * 3600.0 and b.cap_of(("v8_amp", "L1")) == 2 * 3600.0
    assert b.cap_of(("rc_fo_clay_wet", "L2")) == 6 * 3600.0 and b.cap_of(("rc_loam_dry", "L2")) == 12 * 3600.0 and b.cap_of(("v8_open", "L2")) == 4 * 3600.0
    assert b.deadline_for(3 * 3600.0, "A", 0.0) == 3 * 3600.0
    assert b.deadline_for(3 * 3600.0, "A", 29 * 3600.0) == 3600.0
    assert b.deadline_for(3 * 3600.0, "A", 30 * 3600.0) == 0.0
    assert b.M_DEADLINE_S == dict(L1=30 * 60.0, L2=60 * 60.0)


def _scr(ok=True, flags=()):
    return dict(pass_=ok, S1=dict(pass_=ok), S2=dict(pass_=not flags, flagged=list(flags)), S3=dict(pass_=ok), S4=dict(pass_=ok), S5=dict(pass_=ok))


def test_T10b_stage_As_proceed_table_is_whole_rung():
    """§3.5 with §11-7: V8 proceeds when A0 passes, A1 passes S1-S5 and both V8 references stand; V4 when A0 passes, A2-A4 pass and the eight
    V4 references stand; one failed arm or one reference that does not stand blocks the whole rung."""
    b = _b3()
    v4refs = [r_["ref"] for r_ in b.AR_REFS if not r_["ref"].startswith("v8")]
    ok = dict(A0=dict(pass_=True), screens={a_: _scr() for a_ in ("A1", "A2", "A3", "A4")},
              refs={r_["ref"]: dict(stands=True, complete=True) for r_ in b.AR_REFS})
    t = b.sa_table(**ok)
    assert t["V8"]["proceeds"] and t["V4"]["proceeds"]
    x = copy.deepcopy(ok)
    x["A0"] = dict(pass_=False)
    t = b.sa_table(**x)
    assert t["V8"]["outcome"] == t["V4"]["outcome"] == "not run (screen)"
    x = copy.deepcopy(ok)
    x["screens"]["A3"] = _scr(flags=(4,))
    t = b.sa_table(**x)
    assert t["V8"]["proceeds"] and t["V4"]["outcome"] == "not run (screen)" and "A3" in t["V4"]["failing"]
    x = copy.deepcopy(ok)
    x["refs"][v4refs[5]] = dict(stands=False, complete=True)
    t = b.sa_table(**x)
    assert t["V4"]["outcome"] == "not run (reference)" and t["V8"]["proceeds"]
    x = copy.deepcopy(ok)
    x["refs"]["v8_amp"] = dict(stands=None, complete=False)
    assert b.sa_table(**x)["V8"]["outcome"] == "not run (reference)"
    x = copy.deepcopy(ok)
    x["screens"]["A1"] = None                                               # not attempted: the allowance ran out
    assert b.sa_table(**x)["V8"]["outcome"] == "not run (allowance)"


@pytest.mark.parametrize("q1,q2,readable,want", [
    ((1.2, 1.21), None, True, "pass"),
    ((1.2, 1.4), None, True, "chunk-sensitive"),
    ((1.08, 1.12), None, True, "numerically unresolved"),                 # d = 0.01 at L1: |q1 - q2| 0.04 > 0.01 / 3
    ((1.4, 1.405), None, True, "fail"),                                    # both fail; |q1 - q2| 0.005 <= 0.03 / 3
    ((1.2, 1.21), None, False, "not readable"),
    ((1.07, 1.07), None, True, "pass"),                                    # d = 0 and no change: resolved
    ((1.07, 1.0700001), None, True, "numerically unresolved")])
def test_T10c_a_criterions_outcome_follows_section_12_4s_order(q1, q2, readable, want):
    b = _b3()
    assert b.criterion_outcome("v8_ratio", q1[0], q1[1], readable)["outcome"] == want


def test_T10d_the_criteria_definitions():
    """§12-4's q, pass predicate and distance per criterion; a nonpositive or nonfinite denominator is not readable."""
    b = _b3()
    C = b.CRITERIA
    assert C["v8_ratio"]["passes"](1.07) and C["v8_ratio"]["passes"](1.37) and not C["v8_ratio"]["passes"](1.0699)
    assert abs(C["v8_ratio"]["d"](1.1) - 0.03) < 1e-12 and abs(C["v8_ratio"]["d"](1.3) - 0.07) < 1e-12
    assert C["v8_s_eq"]["passes"](0.98) and abs(C["v8_s_eq"]["d"](0.97) - 0.01) < 1e-12
    assert C["v8_gain"]["passes"](0.05) and not C["v8_gain"]["passes"](0.0501)
    assert C["v4_rc_gt_fo"]["passes"](1e-9) and not C["v4_rc_gt_fo"]["passes"](0.0)
    assert C["v4_clay"]["passes"](0.1) and C["v4_loam"]["passes"](0.0499) and not C["v4_loam"]["passes"](0.05)
    q = b.v4_q(dict(rc_clay_dry=2.0, rc_clay_wet=1.5, rc_loam_dry=3.4, rc_loam_wet=3.3, rc_fo_clay_dry=1.0, rc_fo_clay_wet=1.2,
                    rc_fo_loam_dry=2.6, rc_fo_loam_wet=2.5))
    assert abs(q["v4_clay"] - 0.5) < 1e-12 and abs(q["v4_loam"] - 0.1 / 3.3) < 1e-12 and abs(q["v4_rc_gt_fo:clay_wet"] - 0.3) < 1e-12
    assert b.v4_q(dict(rc_loam_dry=3.4, rc_loam_wet=0.0))["v4_loam"] is None


def test_T10e_the_criteria_of_a_rung_with_their_books():
    """§11-3, §12-4: a criterion is not readable when a contributing run fails S1-S5 or its decision-window books, or (V4) the runs' joint books
    exceed the tolerance; V8 blocked also needs its books over (0, t_max); otherwise §12-4's order on L1 and L2."""
    b = _b3()
    runs = {}
    for c_ in b.V4_CASES:
        for lv in ("L1", "L2"):
            runs[(c_, lv)] = dict(screen=_scr(), books={"0-0.9": 1e-3}, R=dict(rc_clay_dry=2.0, rc_clay_wet=1.5, rc_loam_dry=3.4, rc_loam_wet=3.3,
                                                                               rc_fo_clay_dry=1.0, rc_fo_clay_wet=1.2, rc_fo_loam_dry=2.6,
                                                                               rc_fo_loam_wet=2.5)[c_])
    r_ = b.v4_criteria(runs)
    assert r_["v4_clay"]["outcome"] == "pass" and r_["v4_loam"]["outcome"] == "pass" and r_["v4_rc_gt_fo"]["outcome"] == "pass"
    runs2 = copy.deepcopy(runs)
    for c_ in ("rc_loam_dry", "rc_loam_wet"):
        runs2[(c_, "L1")]["books"] = {"0-0.9": 0.007}                       # each within 1.33505e-2, jointly above it
    assert b.v4_criteria(runs2)["v4_loam"]["outcome"] == "not readable"
    runs3 = copy.deepcopy(runs)
    runs3[("rc_fo_clay_wet", "L2")]["screen"] = _scr(ok=False)
    r3 = b.v4_criteria(runs3)
    assert r3["v4_rc_gt_fo"]["outcome"] == "not readable" and r3["v4_clay"]["outcome"] == "pass"
    v8 = {(c_, lv): dict(screen=_scr(), books={"0-0.5": 1e-5, "0.5-1": 1e-5, "0-1.1": 1e-5, "0-t_max": 1e-5},
                         read=dict(ratio=1.25, s_eq_0p5=0.95, cq_1=1.0, gain_formula=0.02)) for c_ in ("v8_open", "v8_amp") for lv in ("L1", "L2")}
    r8 = b.v8_criteria(v8)
    assert r8["v8_ratio"]["outcome"] == "pass" and r8["v8_s_eq"]["outcome"] == "fail" and r8["v8_gain"]["outcome"] == "pass"
    v8b = copy.deepcopy(v8)
    v8b[("v8_amp", "L2")]["books"]["0-t_max"] = 4e-4
    assert b.v8_criteria(v8b)["v8_gain"]["outcome"] == "not readable" and b.v8_criteria(v8b)["v8_ratio"]["outcome"] == "pass"
    v8c = copy.deepcopy(v8)
    v8c[("v8_open", "L1")]["read"]["cq_1"] = 0.0
    assert b.v8_criteria(v8c)["v8_ratio"]["outcome"] == "not readable"


@pytest.mark.parametrize("name,inp,want", [
    ("P1", dict(A0a="pass", A0b="pass"), "hit"), ("P1", dict(A0a="pass", A0b="fail"), "miss"), ("P1", dict(A0a="pass", A0b=None), "unscored"),
    ("P2", dict(A4=dict(read=True, screen=True)), "hit"), ("P2", dict(A4=dict(read=True, screen=False)), "miss"), ("P2", dict(A4=None), "unscored"),
    ("P3", dict(A2=dict(read=True, screen=True, wall_per_chunk=39.9)), "hit"), ("P3", dict(A2=dict(read=True, screen=True, wall_per_chunk=40.1)), "miss"),
    ("P4", dict(A1=dict(read=True, early_flag=True), A3=dict(read=True, early_flag=True)), "hit"),
    ("P4", dict(A1=dict(read=True, early_flag=True), A3=dict(read=True, early_flag=False)), "miss"),
    ("P4", dict(A1=dict(read=True, early_flag=True), A3=None), "unscored"),
    ("P5", dict(refs=[dict(stands=True, complete=True)] * 8), "hit"), ("P5", dict(refs=[dict(stands=True, complete=True)] * 7 + [dict(stands=False, complete=True)]), "miss"),
    ("P5", dict(refs=[dict(stands=True, complete=True)] * 7 + [dict(stands=None, complete=False)]), "unscored"),
    ("P7", dict(v8_ratio="pass", v8_s_eq="fail"), "hit"), ("P7", dict(v8_ratio="pass", v8_s_eq="chunk-sensitive"), "miss"),
    ("P7", dict(v8_ratio="pass", v8_s_eq="numerically unresolved"), "unscored"), ("P7", dict(v8_ratio="not run (screen)", v8_s_eq="not run (screen)"), "unscored"),
    ("P8", dict(v4_rc_gt_fo="pass", v4_clay="pass", v4_loam="pass"), "hit"), ("P8", dict(v4_rc_gt_fo="pass", v4_clay="fail", v4_loam="pass"), "miss"),
    ("P8", dict(v4_rc_gt_fo="not readable", v4_clay="pass", v4_loam="pass"), "unscored")])
def test_T10f_the_predictions_are_scored_by_section_12_6s_table(name, inp, want):
    b = _b3()
    assert b.score(name, inp) == want


def test_T10g_P4_counts_a_chunk_that_starts_before_t_fill():
    b = _b3()
    t = [0.0, 0.05, 0.08, 0.1]
    assert b.early_flag(t, [False, False, True, False], 0.075)               # the chunk [0.05, 0.08) straddles t_fill
    assert not b.early_flag(t, [False, False, False, True], 0.075)
    assert b.T_FILL == dict(A1=0.075, A3=0.27)


# ==== T10b: the evidence from a run's archive (§3.3, §11-3, §11-4, §11-5) =====================================================================
def test_T10h_the_evidence_on_G2s_M47_M49_archive():
    """On G2 (the FO window, M47 + M49 refresh, no control): M47's books, C_sub over the 38 constructed parts and the network closure pass;
    the M49 audit fails on the legacy archive (no exported cap, §11-5); no control, no drywell; the exchange gap read."""
    b = _b3()
    _need_archive(os.path.join(b.G2_DIR, "coupled.npz"))
    rec = json.load(open(os.path.join(b.g.OUT, "W4b2g_G2.json")))
    ev = b.run_evidence(b.G2_DIR, "FOw", rec, ctl_dir=None)
    assert ev["m47"]["pass_"] and ev["c_sub"]["pass_"] and ev["c_sub"]["parts"] == 38
    assert abs(ev["network_closure_m3"]) <= 1e-8 and ev["control"] is None and ev["drywell"] is None
    assert not ev["m49"]["pass_"] and any("cap" in x for x in ev["m49"]["link"]["why"])
    assert ev["m49"]["piece_checks"]["pass_"] and ev["n_flagged"] == 0 and abs(ev["reached"] - b.k.T_B) <= 1e-9
    assert _p(ev["gap"]) or ev["gap"]["ratio"] is not None
    s_ = b.screen(ev, rc=False)
    assert not s_["S3"]["pass_"] and not s_["S4"]["pass_"] and s_["S1"]["pass_"] and s_["S2"]["pass_"]


def _p(x):
    return bool(isinstance(x, dict) and x.get("pass_") is True)


def test_T10i_the_RC_parts_and_the_drywells_books_on_K_rc():
    """W4b-2c's K_rc (RC, the lag handoff): the archived parts are the constructed 83 (43 slices) in order; the drywell's books close below
    V_max; its report fails only for the missing M47 arrays of a lag run."""
    b = _b3()
    p_ = os.path.expanduser("~/parflow-runs/w4b2c/K_rc/coupled.npz")
    _need_archive(p_)
    z_ = np.load(p_, allow_pickle=True)
    names = [str(x) for x in z_["part_names"]]
    assert names == b.expected_parts("rc_loam_dry")
    rep = b.drywell_report(z_, 20, 19, slice(names.index("dw:20:0"), names.index("dw:20:42") + 1), V_max=b._chain_of("rc_loam_dry")[1].V_max()[20])
    assert rep["resid_max_m3"] <= 1e-12 and not rep["pass_"] and any("missing" in x for x in rep["why"])


def _v8_arch(tmp_path, which="open"):
    """A V8-shaped archive: times on the V8 boundaries, V_seg, link_vol, constant host fields in every checkpoint (dS_top = 0), host rows."""
    b = _b3()
    sp = b.case_spec(f"v8_{which}")
    cfg = sp["cfg"]
    t = np.round(np.arange(0.0, 1.1 + 1e-9, 0.05), 9)
    n = t.size - 1
    V = np.zeros((t.size, 21 if which == "open" else 19))
    V[:, 0] = np.concatenate([np.linspace(0, 0.1, 7), np.linspace(0.1, 0.05, 4), np.linspace(0.05, 0.12, 7), np.linspace(0.12, 0.02, 5)])[:t.size]
    lv = np.zeros((t.size, 20))
    lv[1:, 18] = 0.01
    d_ = tmp_path / f"v8_{which}"
    (d_ / "checkpoints").mkdir(parents=True)
    P = np.full((cfg.nz, cfg.ny, cfg.nx), -1.0)
    for k_ in range(t.size):
        np.savez(str(d_ / "checkpoints" / f"c{k_ + 1:04d}.npz"), ck=np.array(dict(t=float(t[k_]), host=dict(press=P, satur=None)), dtype=object))
    rows = [dict(t0=float(t[k_]), dt=float(t[k_ + 1] - t[k_]), resid_ss=1e-6) for k_ in range(n)]
    np.savez(str(d_ / "coupled.npz"), times=t, V_seg=V, link_vol=lv, rows=json.dumps(rows), press=P, satur=np.zeros(0))
    return b, sp, str(d_), t, V, lv


def test_T10j_the_V8_reading_from_its_archive(tmp_path):
    """§2.3: V8's readings (W4b-2's v8_readings with the top storage from the checkpoints), CQ_1, and the books over (0, t_max), t_max the
    sampled time of max V_tot on [0, 0.50]."""
    b, sp, d_, t, V, lv = _v8_arch(tmp_path, "amp")
    r_ = b.v8_run_read(d_, "v8_amp")
    top = b.top_series(sp["cfg"], d_, sp["top_cells"], t)
    want = b.w2.v8_readings("amp", t, V.sum(axis=1), top, lv, sp["S_drain"])
    assert r_["read"]["gain_formula"] == want["gain_formula"] and r_["t_max"] == 0.3
    assert abs(r_["books"]["0-t_max"] - 6e-6) < 1e-18 and abs(r_["books"]["0-0.5"] - 1e-5) < 1e-18
    b2, sp2, d2, t2, V2, lv2 = _v8_arch(tmp_path, "open")
    r2 = b2.v8_run_read(d2, "v8_open")
    assert r2["read"]["ratio"] == b2.w2.v8_readings("open", t2, V2.sum(axis=1), b2.top_series(sp2["cfg"], d2, sp2["top_cells"], t2), lv2, sp2["S_drain"])["ratio"]
    assert r2["read"]["cq_1"] == r2["read"]["storm1"] and "0-t_max" not in r2["books"]


def test_T10k_the_V4_reading_from_its_archive(tmp_path):
    """§2.4: R = the host's storage change over the soil cells (W4b-2's recharge with its IC and soil mask) from coupled.npz's end fields."""
    b = _b3()
    sp = b.case_spec("rc_clay_wet")
    cfg = sp["cfg"]
    p0 = b.ph.initial_pressure_field(cfg, sp["ic"])
    s0 = b.ph.saturation_of_pressure(cfg, p0)
    p1 = p0 + 0.1
    s1 = b.ph.saturation_of_pressure(cfg, p1)
    d_ = tmp_path / "rc"
    d_.mkdir()
    np.savez(str(d_ / "coupled.npz"), times=np.array([0.0, b.w.T_END]), press=p1, satur=s1, rows=json.dumps([dict(t0=0.0, dt=b.w.T_END, resid_ss=0.0)]))
    r_ = b.v4_run_read(str(d_), "rc_clay_wet")
    assert r_["R"] == b.w2.recharge(cfg, p0, s0, p1, s1, b.w2.v4_soil_mask(cfg, "rc")) and r_["R"] > 0.0
    assert r_["books"] == {"0-0.9": 0.0}


# ==== T10c: the stages -- order, write-once, the launch gates, the deadlines, the parent's records (§7, §11-8, §11-10, §12-6) ==================
@pytest.fixture
def drv(tmp_path, monkeypatch):
    """The driver with its gates injectable: AC power, 100 GB free, B passed and its manifest verifying, a launch that records its call."""
    b = _b3()
    out = str(tmp_path / "w4b3")
    os.makedirs(out)
    monkeypatch.setattr(b.d, "POWER_FN", lambda: dict(source="AC", text="AC Power"))
    monkeypatch.setattr(b.d, "FREE_GB_FN", lambda p_: 100.0)
    monkeypatch.setattr(b, "require_manifest", lambda out_, stage: dict(pass_=True, n=1))
    monkeypatch.setattr(b, "provenance", lambda: dict(git_head="x"))
    json.dump(dict(all_pass=True, manifest=dict(pass_=True)), open(os.path.join(out, "W4b3_B.json"), "w"))
    calls = []

    def launch(cmd, deadline_s, **kw):
        calls.append(dict(cmd=cmd, deadline_s=deadline_s))
        return dict(rc=0, killed=False, wall_s=10.0, deadline_s=deadline_s, pid=1)
    monkeypatch.setattr(b, "_launch", launch)
    return b, out, calls


def _put(out, key, rec):
    json.dump(rec, open(os.path.join(out, key + ".json"), "w"))


def test_T10l_the_launch_order_and_the_crash_rule(drv):
    b, out, calls = drv
    with pytest.raises(SystemExit, match="A0a"):
        b.stage_run(out, "A0b")                                              # A0a has not run
    _put(out, "W4b3_A0a", dict(outcome="error: KeyError('x')"))
    with pytest.raises(SystemExit, match="crash"):
        b.stage_run(out, "A0b")                                              # a stage crash stops the sequence (§11-8)
    os.remove(os.path.join(out, "W4b3_A0a.json"))
    _put(out, "W4b3_A0a", dict(outcome="ran"))
    b.stage_run(out, "A0b")
    assert len(calls) == 1 and calls[0]["deadline_s"] == b.CAP_S["A0b"]
    cmd = calls[0]["cmd"]
    assert cmd[:3] == ["caffeinate", "-s", "-i"] and cmd[cmd.index("--stage") + 1] == "child" and cmd[cmd.index("--run") + 1] == "A0b"
    with pytest.raises(SystemExit, match="immutable|exists"):
        b.stage_run(out, "A0a")                                              # A0a's record exists


def test_T10m_the_parent_records_a_termination_and_counts_the_allowance(drv, monkeypatch):
    b, out, calls = drv
    monkeypatch.setattr(b, "_launch", lambda cmd, deadline_s, **kw: dict(rc=-15, killed=True, wall_s=deadline_s, deadline_s=deadline_s, pid=1))
    b.stage_run(out, "A0a")
    X = json.load(open(os.path.join(out, "W4b3_A0a.json")))
    assert X["terminated"] is True and X["outcome"].startswith("terminated") and X["error"] is None
    assert b.used_s(out, "A") == b.CAP_S["A0a"]
    for a_ in ("A0b", "A4", "A2", "A3"):
        _put(out, f"W4b3_{a_}", dict(outcome="ran"))
        _put(out, f"W4b3_launch_{a_}", dict(child=dict(wall_s=6 * 3600.0)))
    assert b.used_s(out, "A") == b.CAP_S["A0a"] + 24 * 3600.0
    b.stage_run(out, "A1")                                                   # 30 h - 25.25 h left: the deadline is the allowance's
    X1 = json.load(open(os.path.join(out, "W4b3_launch_A1.json")))
    assert X1["deadline_s"] == min(b.CAP_S["A1"], 30 * 3600.0 - b.used_s(out, "A") + X1["child"]["wall_s"])


def test_T10n_allowance_exhaustion_is_not_attempted(drv):
    b, out, calls = drv
    _put(out, "W4b3_A0a", dict(outcome="ran"))
    _put(out, "W4b3_launch_A0a", dict(child=dict(wall_s=30 * 3600.0)))
    b.stage_run(out, "A0b")
    X = json.load(open(os.path.join(out, "W4b3_A0b.json")))
    assert X["outcome"] == "not attempted (allowance)" and calls == []


def test_T10o_the_gates_before_a_launch(drv, monkeypatch):
    b, out, calls = drv
    monkeypatch.setattr(b.d, "POWER_FN", lambda: dict(source="Battery", text="Battery Power"))
    with pytest.raises(SystemExit, match="AC"):
        b.stage_run(out, "A0a")
    monkeypatch.setattr(b.d, "POWER_FN", lambda: dict(source="AC", text="AC Power"))
    monkeypatch.setattr(b.d, "FREE_GB_FN", lambda p_: 40.0)
    with pytest.raises(SystemExit, match="GB"):
        b.stage_run(out, "A0a")
    monkeypatch.setattr(b.d, "FREE_GB_FN", lambda p_: 100.0)
    open(os.path.join(out, b.LOCK), "w").write("x")
    with pytest.raises(SystemExit, match="running"):
        b.stage_run(out, "A0a")
    os.remove(os.path.join(out, b.LOCK))
    os.makedirs(os.path.join(out, "A0a"))
    with pytest.raises(SystemExit, match="fresh"):
        b.stage_run(out, "A0a")
    assert calls == []


def test_T10p_stage_B_runs_need_B2_and_a_proceeding_rung(drv):
    b, out, calls = drv
    first_v4, first_v8 = "_".join(b.B_RUNS["V4"][0]), "_".join(b.B_RUNS["V8"][0])
    _put(out, "W4b3_SA", dict(table=dict(V4=dict(proceeds=False, outcome="not run (screen)"), V8=dict(proceeds=True, outcome="proceeds"))))
    with pytest.raises(SystemExit, match="B2"):
        b.stage_run(out, first_v8)
    _put(out, "W4b3_B2", dict(pass_=True))
    with pytest.raises(SystemExit, match="not run"):
        b.stage_run(out, first_v4)
    b.stage_run(out, first_v8)
    assert len(calls) == 1 and calls[0]["deadline_s"] == b.cap_of(b.B_RUNS["V8"][0])
    with pytest.raises(SystemExit):
        b.stage_run(out, "_".join(b.B_RUNS["V8"][2]))                         # its predecessor in stage B's order has not run


def test_T10q_records_are_written_once(tmp_path):
    b = _b3()
    b._save(str(tmp_path), "W4b3_X", dict(a=1))
    with pytest.raises(SystemExit, match="immutable"):
        b._save(str(tmp_path), "W4b3_X", dict(a=2))


def test_T10r_the_run_names_and_their_specs():
    b = _b3()
    assert b.run_spec("A2") == dict(name="A2", case="rc_loam_dry", lv="L1", stage="A", controlled=True, cap_s=6 * 3600.0, fo=False)
    assert b.run_spec("A0a")["controlled"] is False and b.run_spec("A0b")["fo"] is True
    assert b.run_spec("rc_fo_clay_wet_L2") == dict(name="rc_fo_clay_wet_L2", case="rc_fo_clay_wet", lv="L2", stage="B", controlled=True,
                                                   cap_s=6 * 3600.0, fo=True)
    with pytest.raises(SystemExit):
        b.run_spec("rc_loam_dry_L1")                                         # A2's run: not a stage B run


# ==== T10d: A-R, SA, B2, E and S as stages (§7, §11-6, §11-9, §12-7) ===========================================================================
def test_T10s_the_reference_chains_run_after_A1_in_order_within_stage_As_allowance(drv, monkeypatch):
    b, out, calls = drv
    with pytest.raises(SystemExit, match="A1"):
        b.stage_AR(out, "v8_open")
    _put(out, "W4b3_A1", dict(outcome="ran"))
    with pytest.raises(SystemExit, match="v8_open"):
        b.stage_AR(out, "v8_amp")                                            # §12-7's order: the open chain first
    seen = []
    monkeypatch.setattr(b, "ar_chain", lambda out_, key, root, tag, phases, runner=None, deadline_s=None:
                        seen.append((key, deadline_s)) or dict(complete=False, why=["a phase failed"], wall_s=5.0, phases=[], dir=""))
    monkeypatch.setattr(b, "ar_baseline", lambda ref: dict(pass_=True, q=dict(ratio=1.2225, s_eq=0.987), why=[]))
    b.stage_AR(out, "v8_open")
    X = json.load(open(os.path.join(out, "W4b3_AR_v8_open.json")))
    assert seen == [("v8_open", b.AR_DEADLINE_S)] and X["complete"] is False and X["stands"] is None and X["wall_s"] == 5.0
    assert b.used_s(out, "A") == 5.0
    _put(out, "W4b3_launch_A1", dict(child=dict(wall_s=30 * 3600.0)))
    b.stage_AR(out, "v8_amp")
    assert json.load(open(os.path.join(out, "W4b3_AR_v8_amp.json")))["outcome"] == "not attempted (allowance)" and len(seen) == 1


def test_T10t_SA_needs_every_stage_A_record(drv):
    b, out, calls = drv
    for a_ in b.ORDER_A:
        _put(out, f"W4b3_{a_}", dict(outcome="not attempted (allowance)"))
    with pytest.raises(SystemExit, match="AR_"):
        b.stage_SA(out)                                                      # the reference chains' records are missing


def test_T10u_E_needs_every_stage_B_run_of_a_proceeding_rung(drv):
    b, out, calls = drv
    _put(out, "W4b3_SA", dict(table=dict(V4=dict(proceeds=False, outcome="not run (screen)"), V8=dict(proceeds=True, outcome="proceeds"))))
    _put(out, "W4b3_B2", dict(pass_=True))
    with pytest.raises(SystemExit, match="v8_amp_L1"):
        b.stage_E(out)
    with pytest.raises(SystemExit, match="E"):
        b.stage_S(out)


def test_T10v_B2_needs_SA_and_a_proceeding_rung(drv):
    b, out, calls = drv
    with pytest.raises(SystemExit, match="SA"):
        b.stage_B2(out)
    _put(out, "W4b3_SA", dict(table=dict(V4=dict(proceeds=False, outcome="not run (screen)"), V8=dict(proceeds=False, outcome="not run (reference)"))))
    with pytest.raises(SystemExit, match="no rung"):
        b.stage_B2(out)


def test_T10w_the_command_line_names_every_stage():
    b = _b3()
    assert set(b.STAGES) == {"B", "run", "child", "M", "AR", "SA", "B2", "E", "S"}


def test_T10x_the_reported_gap_per_window_and_the_FO_fixed_meter_label():
    """§11-4: the exchange gap per decision window beside the cumulative ratio; §11-5 / §12-3: V8 and RC runs report the sink-against-infiltration
    as 'not available (FO-fixed meter)', FO runs from their M2 meter."""
    b = _b3()
    _need_archive(os.path.join(b.G2_DIR, "coupled.npz"), os.path.expanduser("~/parflow-runs/w4b2c/K_rc/coupled.npz"))
    ev = b.run_evidence(b.G2_DIR, "FOw", json.load(open(os.path.join(b.g.OUT, "W4b2g_G2.json"))))
    z_ = np.load(os.path.join(b.G2_DIR, "coupled.npz"), allow_pickle=True)
    gw = ev["reported"]["gap_by_window_m3"]
    assert set(gw) == {b._wkey(0.0, b.k.T_B)} and abs(gw[b._wkey(0.0, b.k.T_B)] - float(np.asarray(z_["exchange_gap"], float)[1:].sum())) < 1e-15
    assert ev["reported"]["sink_against_infiltration"] == "the M2 meter's record (§12-3)"
    ev2 = b.run_evidence(os.path.expanduser("~/parflow-runs/w4b2c/K_rc"), "rc_loam_dry", None)
    assert ev2["reported"]["sink_against_infiltration"] == "not available (FO-fixed meter)"


# ==== T11 (§14-1): the M40 checkpoint reader on an RC archive -- the drywell's PlanarStack saves no step counters ===========================
_M40_NAMES = (["march:" + f for f in ("role", "n_acc", "n_fail", "n_trunc", "n_cap", "n_cap_att", "h_min", "h_max", "h_sum", "dt_in", "dt_out",
                                      "cap", "n_sub")]
              + ["other:" + f"{r_}_{q_}" for r_ in ("contact", "flux", "replay", "prepass", "diagnostic") for q_ in ("n_acc", "n_fail")])


def _rc_m40_arch(d_, book_drywell=False, drywell_counters=False, drywell=True):
    """An RC-shaped M40 archive: segment 0 a RadialRichards (its counters in every checkpoint, both models), segment 1 the drywell's PlanarStack
    (wet only, no counters unless `drywell_counters`); two chunks, three checkpoints; M40 books segment 0 consistently and segment 1 not at all
    (unless `book_drywell`: a row for it in chunk 0's wet model)."""
    t = np.array([0.0, 0.1, 0.2])
    steps, fails, dts = [0, 5, 9], [0, 1, 1], [0.01, 0.02, 0.03]
    (d_ / "checkpoints").mkdir(parents=True)
    for c_ in range(3):
        rr = dict(psi=np.zeros(3), I_wall=0.0, I_far=0.0, t=float(t[c_]), max_ledger_error=0.0, n_steps=steps[c_], n_fail=fails[c_], dt=dts[c_])
        ps = dict(idx=np.arange(2), psi=np.zeros((2, 3)), I_wall=np.zeros(2), I_far=np.zeros(2), I_src=np.zeros(2), carry=np.full(2, 1e-4),
                  max_ledger_error=np.zeros(2))
        if drywell_counters:
            ps.update(n_steps=0, n_fail=0, dt=1e-4)
        ck = dict(t=float(t[c_]), subs={0: dict(rr), 1: ps}, dry={0: dict(rr)})
        np.savez(str(d_ / "checkpoints" / f"c{c_ + 1:04d}.npz"), ck=np.array(ck, dtype=object))
    F = {nm.split(":", 1)[1]: i for i, nm in enumerate(_M40_NAMES) if nm.startswith("march:")}
    B = np.full((2, 2, 2, len(F)), np.nan)
    for k_ in range(2):
        for mi in range(2):
            row = B[k_, 0, mi]
            row[:] = 0.0
            row[F["role"]] = 0.0
            row[F["n_acc"]], row[F["n_fail"]] = steps[k_ + 1] - steps[k_], fails[k_ + 1] - fails[k_]
            row[F["dt_out"]], row[F["h_sum"]] = dts[k_ + 1], t[k_ + 1] - t[k_]
            row[F["h_min"]], row[F["h_max"]] = 1e-5, 1e-3
    if book_drywell:
        B[0, 1, 0] = B[0, 0, 0]
    P = np.full_like(B, np.nan)
    O = np.zeros((2, len(_M40_NAMES) - len(F)))
    np.savez(str(d_ / "coupled.npz"), times=t, m40_booked=B, m40_proposal=P, m40_other=O, m40_names=np.array(_M40_NAMES),
             rows=json.dumps([dict(t0=float(t[k_]), dt=float(t[k_ + 1] - t[k_])) for k_ in range(2)]),
             part_names=np.array(["wet:0", "dry:0"] + ([] if not drywell else ["dw:1:0", "dw:1:1"]), dtype=object))   # landed review 4
    json.dump(dict(sids=[0, 1], records=[]), open(str(d_ / "iterates.json"), "w"))
    return str(d_)


def test_T11a_the_M40_reader_treats_a_counterless_state_as_absent(tmp_path):
    """§14-1: W4b-2i's reader raises on the drywell's counter-less PlanarStack state (attempt 1's crash); W4b-3's reader treats it as absent and
    reconciles the rest; its summary is W4b-2i's."""
    b = _b3()
    wd = _rc_m40_arch(tmp_path / "rc")
    with pytest.raises(KeyError, match="n_steps"):
        b.i_.m40_of(wd)
    got = b.m40_of(wd)
    assert got["present"] is True and got["reconcile"]["pass_"] is True and got["reconcile"]["checked"] == 4 and got["reconcile"]["bad"] == []
    z_ = np.load(os.path.join(wd, "coupled.npz"), allow_pickle=True)
    assert got["summary"] == b.i_.m40_summary(z_["m40_booked"], z_["m40_proposal"], z_["m40_other"], list(z_["m40_names"]))


def test_T11b_a_booked_row_for_an_absent_state_still_fails_and_full_counters_equal_W4b_2i(tmp_path):
    """§14-1: the reconciliation is unchanged -- a booked M40 row for the counter-less state is 'present' (a failure); where every state has its
    counters, W4b-3's reader equals W4b-2i's exactly."""
    b = _b3()
    got = b.m40_of(_rc_m40_arch(tmp_path / "booked", book_drywell=True))
    assert got["reconcile"]["pass_"] is False and [0, 1, "wet", "present"] in [x[:4] for x in got["reconcile"]["bad"]]
    wd = _rc_m40_arch(tmp_path / "full", drywell_counters=True)
    w2i = lambda x: {k_: x[k_] for k_ in ("present", "summary", "reconcile")}         # noqa: E731 -- W4b-2i's keys (landed review 4 adds three)
    assert w2i(b.m40_of(wd)) == b.i_.m40_of(wd)
    _need_archive(os.path.join(b.G2_DIR, "coupled.npz"))
    got = b.m40_of(b.G2_DIR)
    assert w2i(got) == b.i_.m40_of(b.G2_DIR) and got["pass_"] is True and got["uninstrumented"] == []   # G2 (FO): every state has its counters


def test_T11c_the_childs_record_on_an_RC_arm_with_a_drywell(drv, monkeypatch):
    """§14-1: stage_child's finish on an RC arm (A2) whose archive holds the drywell's counter-less state: the record is written, with M40
    present and reconciled (attempt 1 crashed here)."""
    b, out, calls = drv
    for a_ in ("A0a", "A0b", "A4"):
        _put(out, f"W4b3_{a_}", dict(outcome="ran"))

    def fake_pair(out_, name_, *a, **kw):
        import pathlib
        _rc_m40_arch(pathlib.Path(out_) / name_)
        return dict(coupled=dict(t_end_coupler=0.2, t_end_host=0.2, stopped=None), control=dict(schedule_identity=True))
    monkeypatch.setattr(b.w, "pair", fake_pair)
    monkeypatch.setattr(b.n2, "native_totals", lambda wd: dict(runs=0))
    monkeypatch.setattr(b.v, "rungs", lambda wd, f: dict(pass_=True))
    monkeypatch.setattr(b.v, "_native_failures", lambda wd: [])
    monkeypatch.setattr(b.v, "accepted_steps", lambda rows: dict(chunks=len(rows)))
    monkeypatch.setattr(b.u, "m43_check_u", lambda zz, subs: dict(pass_=True))
    b.stage_child(out, "A2", log=quiet)
    X = json.load(open(os.path.join(out, "W4b3_A2.json")))
    assert X["outcome"] == "ran" and X["chunks"] == 2 and X["error"] is None
    assert X["M40"]["present"] is True and X["M40"]["reconcile"]["pass_"] is True and X["M40"]["reconcile"]["checked"] == 4


# ==== T12 (§14-2): the post hoc reading -- three reader repairs, the PH binding, SA2 / E2 / S2 beside the registered records ===================
def _decks(d_, names, press=b"P"):
    d_.mkdir(parents=True, exist_ok=True)
    for nm in names:
        (d_ / f"{nm}.out.pftcl").write_bytes(b"deck " + nm.encode())
        (d_ / f"{nm}.out.press.00001.pfb").write_bytes(press)
    return str(d_)


def test_T12a_A0as_natives_read_the_piece_named_decks(tmp_path):
    """§14-2 (1): M49's decks carry a piece label; the inherited reader finds none of them, the repaired one compares every deck and press."""
    b = _b3()
    names = ["c0000p0a0", "c0000r1p1a0", "c0076r3p1a0d2"]
    dn, dr = _decks(tmp_path / "n", names), _decks(tmp_path / "r", names)
    assert b.v._id_natives(dn, dr)["compared"] == 0 and b.v._id_natives(dn, dr)["pass_"] is False      # the registered defect
    got = b.a0a_natives(dn, dr)
    assert got["pass_"] is True and got["compared"] == 3 and got["unequal"] == []
    (tmp_path / "n" / "c0000r1p1a0.out.press.00001.pfb").write_bytes(b"Q")
    got = b.a0a_natives(dn, dr)
    assert got["pass_"] is False and got["unequal"] == ["c0000r1p1a0.out.press.00001.pfb"]
    dx = _decks(tmp_path / "x", names[:2])
    got = b.a0a_natives(dx, dr)
    assert got["pass_"] is False and got["only_ref"] == ["c0076r3p1a0d2"]
    assert b.a0a_natives(_decks(tmp_path / "e1", []), _decks(tmp_path / "e2", []))["pass_"] is False   # an empty set does not pass


def test_T12b_A0as_natives_and_logs_on_G2s_archive():
    """§14-2 (1): on G2's archive (against itself) the repaired readers compare its 639 decks and step tables; the inherited ones compare 0."""
    b = _b3()
    _need_archive(os.path.join(b.G2_DIR, "coupled.npz"))
    assert b.u._id_logs(b.G2_DIR, b.G2_DIR)["compared"] == 0
    nat, lg = b.a0a_natives(b.G2_DIR, b.G2_DIR), b.a0a_logs(b.G2_DIR, b.G2_DIR)
    assert nat["pass_"] is True and nat["compared"] == 639 and lg["pass_"] is True and lg["compared"] == 639


def test_T12c_A0as_meter_exempts_no_solve_on_both_sides():
    """§14-2 (2): G2's meter record against itself fails W4b-2g's one-sided exemption on no_solve alone; the repaired rule checks zero use on
    both records (the reference's only when it has the field), then exempts it on both."""
    b = _b3()
    p_ = os.path.join(b.g.OUT, "W4b2g_M2_G2.json")
    npz = os.path.join(b.g.OUT, "M2_G2_meter.npz")
    _need_archive(p_, npz)
    M = json.load(open(p_))
    assert b.g.meter_identity_g(M, M, npz, npz)["record_unequal"] == ["no_solve"]                    # the registered defect
    assert b.a0a_meter(M, M, npz, npz)["pass_"] is True
    used = dict(M, no_solve=dict(n=1, all_ok=True, uses=[3]))
    assert b.a0a_meter(used, M, npz, npz)["pass_"] is False and b.a0a_meter(M, used, npz, npz)["pass_"] is False
    old = {k_: x for k_, x in M.items() if k_ != "no_solve"}                                          # D80's format: no field
    assert b.a0a_meter(M, old, npz, npz)["pass_"] is True


def test_T12d_A0as_identity_uses_the_repaired_parts_only_post_hoc(monkeypatch):
    """§14-2: the registered identity keeps the inherited parts; the post hoc one uses the three repaired ones."""
    b = _b3()
    tag = lambda nm: (lambda *a, **k: dict(pass_=True, who=nm))                                       # noqa: E731
    for mod, nm in ((b, "a0a_records"), (b, "a0a_series"), (b.i_, "_id_checkpoints_same"), (b, "a0a_stream")):
        monkeypatch.setattr(mod, nm, tag(nm))
    for mod, nm in ((b.v, "_id_natives"), (b.u, "_id_logs"), (b.g, "meter_identity_g"), (b, "a0a_natives"), (b, "a0a_logs"), (b, "a0a_meter")):
        monkeypatch.setattr(mod, nm, tag(nm))
    reg = b.a0a_identity("n", "r", {}, {}, "a", "b")["parts"]
    ph = b.a0a_identity("n", "r", {}, {}, "a", "b", repaired=True)["parts"]
    assert (reg["natives"]["who"], reg["logs"]["who"], reg["meter"]["who"]) == ("_id_natives", "_id_logs", "meter_identity_g")
    assert (ph["natives"]["who"], ph["logs"]["who"], ph["meter"]["who"]) == ("a0a_natives", "a0a_logs", "a0a_meter")


def test_T12e_record_keys_are_written_as_strings():
    """§14-2 (3): tuple keys (V4's reference R by (soil, state)) become 'soil_state', at every depth; other keys are unchanged."""
    b = _b3()
    x = {("clay", "dry"): 1.0, "a": {("loam", "wet"): [{("c",): 2}]}, 3: "k"}
    assert b._skeys(x) == {"clay_dry": 1.0, "a": {"loam_wet": [{"c": 2}]}, 3: "k"}
    json.dumps(b._skeys(dict(V4_RC=b.w2.V4_REF_R, V4_FO=b.w2.V4_REF_R_CTL)))


def _ph_ready(b, monkeypatch):
    monkeypatch.setattr(b, "require_ph", lambda out_, stage: dict(pass_=True, n=1))
    monkeypatch.setattr(b, "_end_check_ph", lambda out_: dict(pass_=True))


def test_T12f_E2_with_no_proceeding_rung(drv, monkeypatch):
    """§14-2: E2 reads SA2; with no rung proceeding every criterion takes its rung's SA2 outcome and the record is written (string keys)."""
    b, out, calls = drv
    _ph_ready(b, monkeypatch)
    with pytest.raises(SystemExit, match="SA2"):
        b.stage_E(out, log=quiet, post_hoc=True)
    _put(out, "W4b3_SA2", dict(table=dict(V4=dict(proceeds=False, outcome="not run (screen)"), V8=dict(proceeds=False, outcome="not run (screen)")),
                               predictions=dict(P1="hit")))
    b.stage_E(out, log=quiet, post_hoc=True)
    E2 = json.load(open(os.path.join(out, "W4b3_E2.json")))
    assert set(E2["criteria"]) == {"v4_rc_gt_fo", "v4_clay", "v4_loam", "v8_ratio", "v8_s_eq", "v8_gain"}
    assert all(x["outcome"] == "not run (screen)" for x in E2["criteria"].values()) and E2["package"] == "not PASS"
    assert "clay_dry" in E2["references"]["V4_RC"] and E2["post_hoc"]["deviation"] == "§14-2"
    assert not os.path.exists(os.path.join(out, "W4b3_E.json"))                                    # the registered E is not written


def test_T12g_S2_reads_E2_and_SA2(drv, monkeypatch):
    b, out, calls = drv
    _ph_ready(b, monkeypatch)
    with pytest.raises(SystemExit, match="E2"):
        b.stage_S(out, log=quiet, post_hoc=True)
    _put(out, "W4b3_SA2", dict(table=dict(V4=dict(proceeds=False, outcome="not run (screen)"), V8=dict(proceeds=False, outcome="not run (screen)")),
                               predictions=dict(P1="hit", P2="hit")))
    b.stage_E(out, log=quiet, post_hoc=True)
    b.stage_S(out, log=quiet, post_hoc=True)
    S2 = json.load(open(os.path.join(out, "W4b3_S2.json")))
    assert S2["predictions"] == dict(P1="hit", P2="hit", P7="unscored", P8="unscored") and S2["package"] == "not PASS"


def test_T12h_SA2_uses_the_repaired_A0a_and_leaves_SA_as_written(drv, monkeypatch):
    """§14-2: SA2 needs PH (its own binding); it reads the same stage A records with A0a's repaired identity; SA keeps its registered path."""
    b, out, calls = drv
    for a_ in b.ORDER_A:
        _put(out, f"W4b3_{a_}", dict(outcome="ran"))
    for r_ in b.AR_REFS:
        _put(out, f"W4b3_AR_{r_['ref']}", dict(outcome="ran", complete=True, stands=True))
    monkeypatch.setattr(b, "a0a_reading", lambda out_, repaired=False: dict(pass_=bool(repaired), repaired=bool(repaired)))
    monkeypatch.setattr(b, "a0b_full", lambda out_, B: dict(pass_=True))
    monkeypatch.setattr(b, "_screen_of", lambda out_, a_: (dict(pass_=False), {}))
    monkeypatch.setattr(b, "tightened_tuples", lambda out_: {})
    monkeypatch.setattr(b, "_end_check", lambda out_: dict(pass_=True))
    with pytest.raises(SystemExit, match="PH"):
        b.stage_SA(out, log=quiet, post_hoc=True)
    b.stage_SA(out, log=quiet)
    _ph_ready(b, monkeypatch)
    b.stage_SA(out, log=quiet, post_hoc=True)
    SA, SA2 = (json.load(open(os.path.join(out, f"W4b3_{k_}.json"))) for k_ in ("SA", "SA2"))
    assert SA["A0a"]["repaired"] is False and SA["predictions"]["P1"] == "miss"
    assert SA2["A0a"]["repaired"] is True and SA2["predictions"]["P1"] == "hit" and SA2["post_hoc"]["registered"] == "W4b3_SA"
    with pytest.raises(SystemExit, match="immutable"):
        b.stage_SA(out, log=quiet, post_hoc=True)


def test_T12i_PH_allows_only_the_driver_its_tests_and_the_prereg_to_differ_from_B():
    b = _b3()
    al = sorted(b.PH_ALLOWED)
    assert len(al) == 3 and all(os.path.isfile(p_) for p_ in al)
    base = {"/x/a.py": "1", "/x/b.py": "2", al[0]: "3"}
    assert b.ph_changes(base, dict(base))["pass_"] is True
    assert b.ph_changes(base, dict(base, **{al[0]: "9"}))["pass_"] is True
    bad = b.ph_changes(base, dict(base, **{"/x/a.py": "9"}))
    assert bad["pass_"] is False and bad["changed"] == ["/x/a.py"]
    assert b.ph_changes(base, {k_: x for k_, x in base.items() if k_ != "/x/b.py"})["pass_"] is False      # a file removed
    assert b.ph_changes(base, dict(base, **{"/x/c.py": "5"}))["pass_"] is False                          # a file added


def test_T12j_PH_needs_SA_and_the_post_hoc_stages_are_on_the_command_line(drv):
    b, out, calls = drv
    with pytest.raises(SystemExit, match="SA"):
        b.stage_PH(out, log=quiet)
    assert set(b.POST_HOC_STAGES) == {"PH", "SA2", "E2", "S2"} and not set(b.POST_HOC_STAGES) & set(b.STAGES)


# ==== T13 (Codex's landed review, 2026-12-01): the reader and gate corrections, for reuse =====================================================
def _stream(d_, commits):
    d_.mkdir(parents=True, exist_ok=True)
    with open(d_ / "iterates.jsonl", "w") as f:
        f.write(json.dumps(dict(event="header")) + "\n")
        for k_, t_, fl in commits:
            f.write(json.dumps(dict(event="iterate", k=k_, flagged=not fl)) + "\n")           # an iterate's field is not a commit
            f.write(json.dumps(dict(event="chunk_commit", k=k_, t=t_, dt=0.003, t_end=t_ + 0.003, flagged=fl)) + "\n")
        f.write(json.dumps(dict(event="end", status="exception")) + "\n")
    return str(d_)


def test_T13a_flags_from_the_committed_stream_when_the_archive_has_no_coupled_npz(tmp_path):
    """Finding 1: a run that ends without coupled.npz is read from its committed stream (chunk_commit's top-level `flagged`); no stream is
    unknown (None), never 'no flag'; P4 is unscored for an unknown arm. On A1's archive: chunks 15, 16 and 19, an early flag."""
    b = _b3()
    wd = _stream(tmp_path / "r", [(0, 0.0, False), (1, 0.003, True), (2, 0.08, True)])
    sf = b.stream_flags(wd)
    assert sf["read"] is True and sf["flagged"] == [1, 2] and sf["chunks"] == 3
    assert b.early_flag_of(wd, 0.075) is True and b.early_flag_of(_stream(tmp_path / "late", [(0, 0.08, True)]), 0.075) is False
    assert b.early_flag_of(str(tmp_path / "none"), 0.075) is None
    assert b.score("P4", dict(A1=dict(read=False, early_flag=None), A3=dict(read=True, early_flag=True))) == "unscored"
    a1 = os.path.expanduser("~/parflow-runs/w4b3_a2/A1")
    _need_archive(os.path.join(a1, "iterates.jsonl"))
    assert b.stream_flags(a1)["flagged"] == [15, 16, 19] and b.early_flag_of(a1, b.T_FILL["A1"]) is True
    ev = b.run_evidence(a1, "v8_open", dict(stopped=None, error=None))
    sc = b.screen(ev, rc=False)
    assert ev["flagged"] == [15, 16, 19] and ev["flags_from"] == "stream" and sc["S2"]["pass_"] is False and sc["S2"]["n_flagged"] == 3


def test_T13b_a_readings_inputs_are_traced_and_digested(tmp_path):
    """Finding 2: every file a reading opens for reading (open, np.load) is recorded with its sha256; files it writes are not."""
    b = _b3()
    (tmp_path / "a.json").write_text("{}")
    np.save(str(tmp_path / "x.npy"), np.arange(3))
    with b.traced_inputs() as seen:
        json.load(open(tmp_path / "a.json"))
        np.load(str(tmp_path / "x.npy"))
        open(tmp_path / "w.txt", "w").write("x")
    dg = b.digests(seen)
    assert set(dg) == {os.path.realpath(tmp_path / "a.json"), os.path.realpath(tmp_path / "x.npy")}
    assert all(len(x) == 64 for x in dg.values())


def test_T13c_E_and_S_bind_their_inputs_and_fail_closed(drv, monkeypatch):
    """Finding 2: E records SA's digest and its traced inputs; S verifies E's recorded SA digest and records both; S2 needs PH; a failing exit
    check saves nothing."""
    b, out, calls = drv
    monkeypatch.setattr(b, "_end_check", lambda out_: dict(pass_=True))
    tab = dict(V4=dict(proceeds=False, outcome="not run (screen)"), V8=dict(proceeds=False, outcome="not run (screen)"))
    _put(out, "W4b3_SA", dict(table=tab, predictions=dict(P1="hit")))
    b.stage_E(out, log=quiet)                                                              # the registered E now saves (string keys)
    E_ = json.load(open(os.path.join(out, "W4b3_E.json")))
    assert E_["bound"]["SA"] == b._sha_record(out, "W4b3_SA") and "clay_dry" in E_["references"]["V4_RC"]
    os.remove(os.path.join(out, "W4b3_SA.json"))
    _put(out, "W4b3_SA", dict(table=tab, predictions=dict(P1="miss")))                     # SA changed after E
    with pytest.raises(SystemExit, match="SA"):
        b.stage_S(out, log=quiet)
    assert not os.path.exists(os.path.join(out, "W4b3_S.json"))
    _put(out, "W4b3_SA2", dict(table=tab, predictions=dict(P1="hit")))
    with pytest.raises(SystemExit, match="PH"):
        b.stage_E(out, log=quiet, post_hoc=True)
    monkeypatch.setattr(b, "require_ph", lambda out_, st: dict(pass_=True))
    monkeypatch.setattr(b, "_end_check_ph", lambda out_: dict(pass_=False, why=["changed"]))
    with pytest.raises(SystemExit, match="exit"):
        b.stage_E(out, log=quiet, post_hoc=True)
    assert not os.path.exists(os.path.join(out, "W4b3_E2.json"))
    monkeypatch.setattr(b, "_end_check_ph", lambda out_: dict(pass_=True))
    b.stage_E(out, log=quiet, post_hoc=True)
    called = []
    monkeypatch.setattr(b, "require_ph", lambda out_, st: called.append(st) or dict(pass_=True))
    b.stage_S(out, log=quiet, post_hoc=True)
    S2 = json.load(open(os.path.join(out, "W4b3_S2.json")))
    assert called == ["S2"] and S2["bound"] == dict(SA2=b._sha_record(out, "W4b3_SA2"), E2=b._sha_record(out, "W4b3_E2"))


def test_T13d_the_native_identity_needs_the_recorded_inventory(tmp_path):
    """Finding 3: with the recorded native run count, a deck hidden on both sides, or every press hidden on both sides, fails."""
    b = _b3()
    names = ["c0000p0a0", "c0000p1a0", "c0001p0a0"]
    dn, dr = _decks(tmp_path / "n", names), _decks(tmp_path / "r", names)
    assert b.a0a_natives(dn, dr, n_expected=3)["pass_"] is True
    for d_ in ("n", "r"):
        os.remove(tmp_path / d_ / "c0001p0a0.out.pftcl")
    assert b.a0a_natives(dn, dr)["pass_"] is True                                          # the inventory from the listing alone
    assert b.a0a_natives(dn, dr, n_expected=3)["pass_"] is False
    dn2, dr2 = _decks(tmp_path / "n2", names), _decks(tmp_path / "r2", names)
    for d_ in ("n2", "r2"):
        for nm in names:
            os.remove(tmp_path / d_ / f"{nm}.out.press.00001.pfb")
    assert b.a0a_natives(dn2, dr2, n_expected=3)["pass_"] is False                         # a press on neither side fails
    assert b.a0a_logs(dn, dr, n_expected=3)["pass_"] is False


def test_T13e_M40_admits_an_uninstrumented_state_only_for_a_drywell_with_an_empty_row(tmp_path):
    """Finding 4: a counter-less state is absent only for a drywell segment (the archive's `dw:` parts) and only with its whole M40 row NaN; a
    partial counter set or a counter-less ordinary segment fails."""
    b = _b3()
    assert b.m40_of(_rc_m40_arch(tmp_path / "ok"))["pass_"] is True
    assert b.m40_of(_rc_m40_arch(tmp_path / "nodw", drywell=False))["pass_"] is False
    wd = _rc_m40_arch(tmp_path / "part")
    for f in sorted(os.listdir(os.path.join(wd, "checkpoints"))):
        p_ = os.path.join(wd, "checkpoints", f)
        ck = np.load(p_, allow_pickle=True)["ck"].item()
        ck["subs"][1]["n_steps"] = 0                                                       # a partial counter set
        np.savez(p_, ck=np.array(ck, dtype=object))
    assert b.m40_of(wd)["pass_"] is False
    wd2 = _rc_m40_arch(tmp_path / "row")
    z_ = dict(np.load(os.path.join(wd2, "coupled.npz"), allow_pickle=True))
    F = {nm.split(":", 1)[1]: i for i, nm in enumerate(_M40_NAMES) if nm.startswith("march:")}
    z_["m40_booked"] = z_["m40_booked"].copy()
    z_["m40_booked"][0, 1, 0, F["h_sum"]] = 0.1                                            # a finite field in the drywell's row
    np.savez(os.path.join(wd2, "coupled.npz"), **z_)
    assert b.m40_of(wd2)["pass_"] is False
    a2 = os.path.expanduser("~/parflow-runs/w4b3_a2/A2")
    _need_archive(os.path.join(a2, "coupled.npz"))
    got = b.m40_of(a2)
    assert got["pass_"] is True and got["uninstrumented"] == [20] and got["reconcile"]["checked"] == 2120


def test_T13f_completeness_gates_need_the_whole_population(tmp_path):
    """Finding 5: C_sub needs every chunk's row (the run's times); the meter link needs exactly the M49 records' (chunk, piece) population."""
    b = _b3()
    names = ["wet:0", "dry:0"]
    Q = np.full((5, 2), 1e-3)
    Z = dict(part_names=np.array(names, dtype=object), part_dS=np.vstack([np.zeros(2), Q * 0]), part_Q=np.vstack([np.zeros(2), Q * 0]),
             part_F=np.vstack([np.zeros(2), Q * 0]), part_src=np.vstack([np.zeros(2), Q * 0]))
    assert b.c_sub(Z, names, n_chunks=5)["pass_"] is True
    assert b.c_sub(Z, names, n_chunks=9)["pass_"] is False
    recs, rows, R, p = _link_case(tmp_path)
    assert b.piece_meter_link(recs, rows, p, R)["pass_"] is True
    assert b.piece_meter_link(recs, [], p, R)["pass_"] is False
    assert b.piece_meter_link(recs, rows[:1], p, R)["pass_"] is False
    assert b.piece_meter_link(recs, rows + rows[:1], p, R)["pass_"] is False                # a duplicate piece


def test_T13g_only_an_evidenced_model_failure_is_infeasible(tmp_path):
    """Finding 6: a SystemExit is 'infeasible' only with a ParFlow solver failure in the last chunk's native output; a RuntimeError only with
    a sub-model or host failure message; anything else is a crash."""
    b = _b3()
    wd = tmp_path / "r"
    wd.mkdir()
    (wd / "c0003r1p0a0.out.txt").write_text("Node 0: Error: Time step failed for time   6.7e-04.\n")
    (wd / "c0002p0a0.out.txt").write_text("ok\n")
    assert b.classify_failure(SystemExit(1), str(wd))["kind"] == "infeasible"
    (wd / "c0004p0a0.out.txt").write_text("ok\n")                                          # the last chunk has no failure line
    assert b.classify_failure(SystemExit(1), str(wd))["kind"] == "crash"
    assert b.classify_failure(RuntimeError("dt collapse at t=1e-3 (wall x)"), str(wd))["kind"] == "infeasible"
    assert b.classify_failure(RuntimeError("chunk 4 at t = 0.1 d stalled on every ladder rung"), str(wd))["kind"] == "infeasible"
    assert b.classify_failure(RuntimeError("interface: host clock 1 != coupler clock 2"), str(wd))["kind"] == "crash"
    assert b.classify_failure(SystemExit("A3 refuses: x"), str(wd))["kind"] == "crash"
    a1 = os.path.expanduser("~/parflow-runs/w4b3_a2/A1")
    _need_archive(os.path.join(a1, "iterates.jsonl"))
    got = b.classify_failure(SystemExit(1), a1)
    assert got["kind"] == "infeasible" and got["chunk"] == 20


def test_T13h_unreached_windows_are_unread():
    """Finding 7: a window the run does not cover reports no value (its covered interval beside it); the event budgets are labelled as the
    network terms only."""
    b = _b3()
    a2 = os.path.expanduser("~/parflow-runs/w4b3_a2/A2")
    _need_archive(os.path.join(a2, "coupled.npz"))
    ev = b.run_evidence(a2, "rc_loam_dry", dict(stopped=None, error=None))
    r_ = ev["reported"]
    k_ = b._wkey(0.0, b.case_spec("rc_loam_dry")["t_end"])
    assert r_["gap_by_window_m3"][k_] is None and abs(r_["gap_by_window_covered"][k_][1] - 0.184016) < 1e-9
    assert all(x.get("read") is False for x in r_["event_budgets"].values()) and r_["event_budget_terms"].startswith("network")
