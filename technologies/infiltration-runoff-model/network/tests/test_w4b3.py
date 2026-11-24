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
