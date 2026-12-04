"""W4b-3b (prereg docs/plans/2026-12-02-W4b-3b-refine-on-flag-prereg.md, §11-4, §12-5): the ladder's plumbing, written before the code --
`host_abort_rung` reaches the coupled run's host, the matched control's host and `pair`; the refinement and host-work records are archived
only when their option is on (G2r's archives keep their keys). No ParFlow."""
import json

import numpy as np
import pytest

from test_w4b_extensions import _ladder                                  # noqa: E402

quiet = lambda *a, **k: None                                             # noqa: E731


def test_L1_the_control_host_receives_abort_rung_only_when_on(monkeypatch, tmp_path):
    w = _ladder()
    got = []

    class Spy:
        def __init__(self, *a, **kw):
            got.append(kw)
    monkeypatch.setattr(w.ph, "ParFlowHost", Spy)
    cfg = w.box("rc_fo", "loam", 0.25, sumps=False)
    w.control_host(cfg, str(tmp_path), host_tol_factor=0.001)
    w.control_host(cfg, str(tmp_path), host_tol_factor=0.001, abort_rung=True)
    assert "abort_rung" not in got[0] and got[1]["abort_rung"] is True


def test_L2_pair_hands_host_abort_rung_to_both_runs(monkeypatch, tmp_path):
    w = _ladder()
    seen = {}

    class Res:
        times = np.array([0.0, 0.1, 0.2])

    def fake_coupled(cfg, kind, S, wd, log=None, ic=None, **kw):
        seen["coupled"] = kw.get("host_abort_rung")
        return dict(gap_m3=0.0, all_m3=0.0), Res(), None

    def fake_control(cfg_c, kind, wd, times, log=None, ic=None, rain_schedule=None, host_tol_factor=1.0, host_max_step_frac=None,
                     host_restart_split=1, host_abort_rung=False):
        seen["control"] = host_abort_rung
        return dict(all_m3=0.0, gap_m3=0.0)
    monkeypatch.setattr(w, "run_coupled", fake_coupled)
    monkeypatch.setattr(w, "run_control", fake_control)
    cfg = w.box("rc_fo", "loam", 0.25, sumps=True)
    w.pair(str(tmp_path), "x", cfg, "rc_fo", 0.1, quiet, host_abort_rung=True, t_end=0.2)
    assert seen == dict(coupled=True, control=True)
    w.pair(str(tmp_path), "y", cfg, "rc_fo", 0.1, quiet, t_end=0.2)
    assert seen == dict(coupled=None, control=False)


def test_L3_run_coupled_builds_its_host_with_abort_rung_only_when_on(monkeypatch, tmp_path):
    w = _ladder()
    got = []

    class Stop(Exception):
        pass

    def spy(*a, **kw):
        got.append(kw)
        raise Stop()
    monkeypatch.setattr(w.ph, "ParFlowHost", spy)
    cfg = w.box("rc_fo", "loam", 0.25, sumps=True)
    for on in (False, True):
        with pytest.raises(Stop):
            w.run_coupled(cfg, "rc_fo", 0.1, str(tmp_path / str(on)), host_abort_rung=on)
    assert "abort_rung" not in got[0] and got[1]["abort_rung"] is True


def test_L4_the_extra_records_are_archived_only_when_on():
    w = _ladder()

    class C:
        _refine_on = False
        refine_log, refine_depths = [], []

    class H:
        abort_rung = False
        work_log, caught_aborts = [], []
    assert w.extra_archive(C(), H()) == {}
    c, h = C(), H()
    c._refine_on, c.refine_log, c.refine_depths = True, [dict(t=0.1, L=0.002, L1=0.001, L2=0.001, depth=0)], [0, 1, 1]
    h.abort_rung, h.work_log, h.caught_aborts = True, [dict(name="c0001p0a0", outcome="completed")], []
    x = w.extra_archive(c, h)
    assert set(x) == {"refine_log", "refine_depths", "host_work_log", "host_caught_aborts"}
    assert json.loads(str(x["refine_log"]))[0]["L1"] == 0.001 and list(x["refine_depths"]) == [0, 1, 1]
    assert json.loads(str(x["host_work_log"]))[0]["outcome"] == "completed"
