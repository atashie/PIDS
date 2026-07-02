"""Gate-logic tests for the E1/E2 probe driver (run_probe_ks_solver.py).

The classification rules are PRE-REGISTERED in docs/plans/2026-07-02-feature-representation-
reassessment.md §5 (post-Codex rev.): K* selection (E1 Ks-saturation), wall-opened (E2), and the
answer-invariance control bands. These decide the Tier-P direction -- tested BEFORE any probe result
exists so the thresholds cannot drift post-hoc.

Run (WSL): /root/miniforge3/envs/pids-fem/bin/python -m pytest test_probe_gates.py -q
"""
import numpy as np
import run_probe_ks_solver as pk


def test_ks_star_basic_saturation():
    # 86.4 and up all within 1 pp of the 864 ref; the top rung (8640) confirms upward insensitivity
    deltas = {0.864: (-2.0, True), 8.64: (-7.5, True), 86.4: (-10.8, True),
              864.0: (-11.0, True), 8640.0: (-11.2, True)}
    ks, why = pk.ks_star(deltas)
    assert ks == 86.4
    assert pk.saturates(ks)


def test_ks_star_no_upward_insensitivity():
    deltas = {86.4: (-10.8, True), 864.0: (-11.0, True), 8640.0: (-14.0, True)}
    ks, why = pk.ks_star(deltas)
    assert ks is None and "upward" in why


def test_ks_star_top_rung_invalid_blocks():
    deltas = {86.4: (-10.9, True), 864.0: (-11.0, True), 8640.0: (float("nan"), False)}
    ks, why = pk.ks_star(deltas)
    assert ks is None


def test_ks_star_invalid_middle_rung_limits_kstar():
    # 86.4 stalled -> cannot certify K*=86.4 even though 864/8640 agree; K* stays at the ref
    deltas = {8.64: (-7.0, True), 86.4: (float("nan"), False), 864.0: (-11.0, True), 8640.0: (-11.3, True)}
    ks, why = pk.ks_star(deltas)
    assert ks == 864.0
    assert not pk.saturates(ks)


def test_ks_star_missing_ref():
    ks, why = pk.ks_star({86.4: (-10.0, True), 8640.0: (-10.5, True)})
    assert ks is None and "ref" in why


def test_wall_opened_full_run():
    times = np.linspace(0.0, 0.5, 41)
    assert pk.wall_opened(times, storm_dur=0.30, t_end=0.5)


def test_wall_opened_truncated_frames():
    times = np.linspace(0.0, 0.5, 41)[:26]
    assert not pk.wall_opened(times, storm_dur=0.30, t_end=0.5)


def test_wall_opened_needs_full_storm():
    times = np.linspace(0.0, 0.075, 41)   # 41 frames but the storm phase never completed
    assert not pk.wall_opened(times, storm_dur=0.30, t_end=0.5)


def test_control_gate_bands():
    assert pk.control_gate(0.7699, 0.7700) == "pass"      # 0.01 pp
    assert pk.control_gate(0.7730, 0.7700) == "flag"      # 0.30 pp
    assert pk.control_gate(0.7770, 0.7700) == "reject"    # 0.70 pp
