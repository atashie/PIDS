"""Tests of the repeat-unit marks (registration §4 with §8a and §9.5) on synthetic run records."""
import numpy as np
import pytest

import unitcell_marks as mk
import unitcell_read as ur


def _record(n=4, units=9, **over):
    """A synthetic read_run() result: n steps of 0.1 d, one rain phase 'storm' then one dry phase 'rec'."""
    R = dict(tag="t", dt=np.full(n, 0.1), phase_end=[("storm", 0.2, 2), ("rec", 0.4, 4)], outcome="completed",
             rain_step_unit=np.full(n, 0.05), I=np.full((n, units), 0.002), C=np.full((n, units), 0.003),
             X_wall_out=np.full((n, units), 0.001), X_base_out=np.full((n, units), 0.0005),
             X_wall_in=np.zeros((n, units)), X_base_in=np.zeros((n, units)), X_net=np.full((n, units), 0.0015),
             C_direct=np.zeros((n, units)), C_in=np.zeros((n, units)), C_out=np.zeros((n, units)), C_dpond=np.zeros((n, units)),
             run_resid=np.zeros(n), unit_resid=np.zeros((n, units)), stor_u=np.zeros((n + 1, units)),
             pond_u=np.zeros((n + 1, units)))
    R.update(over)
    return R


def test_within_uses_the_floor_and_five_percent():
    assert mk.within(102.9, 100.0)                      # 2.9 L/m: under the 3 L/m floor
    assert mk.within(104.9, 100.0)                      # 4.9 %: under 5 %
    assert not mk.within(105.1, 100.0)
    assert mk.within(2.9, 0.0) and not mk.within(3.1, 0.0)


def test_readings_are_cumulative_litres_at_phase_ends():
    r = mk.readings(_record())
    assert r["C"]["storm"][4] == pytest.approx(6.0)     # 2 steps x 0.003 m3 = 6 L/m
    assert r["C"]["rec"][4] == pytest.approx(12.0)
    assert r["Xout"]["rec"][0] == pytest.approx(6.0)


def test_q1_flags_one_unit_out_of_line():
    R = _record()
    assert mk.q1(R)["ok"]
    C = R["C"].copy()
    C[:, 4] *= 2.0                                      # unit 5 takes twice as much: 24 L/m against a mean near 14
    R2 = _record(C=C)
    out = mk.q1(R2)
    assert not out["ok"] and not out["detail"]["C"]["rec"]["ok"] and out["detail"]["I"]["rec"]["ok"]


def test_gate_balance_fractions():
    R = _record(run_resid=np.array([1e-5, 0.0, 0.0, 0.0]), unit_resid=np.zeros((4, 9)))
    g = mk.gate_balance(R)
    assert g["run_frac"] == pytest.approx(1e-5 / (0.2 * 9)) and g["run_ok"] and g["unit_ok"]


def test_gate_mesh_compares_units_3_to_7_at_the_end():
    a, b = _record(), _record()
    assert mk.gate_mesh(a, b)["ok"]
    I = b["I"].copy()
    I[:, 2] *= 3.0                                      # unit 3 differs by 16 L/m at the end
    assert not mk.gate_mesh(a, _record(I=I))["ok"]
    I = b["I"].copy()
    I[:, 0] *= 3.0                                      # unit 1 is not part of the gate
    assert mk.gate_mesh(a, _record(I=I))["ok"]


def test_q2_one_function_and_the_laws():
    n = 40
    psi = np.concatenate([np.linspace(-0.3, 0.2, n // 2 + 1), np.linspace(0.2, -0.3, n // 2 + 1)[1:]])
    S = np.array([ur.eq_store(p) for p in psi])         # the fill exactly on its equilibrium profile both ways
    R = _record(n=n, phase_end=[("storm", 2.0, n // 2), ("rec", 4.0, n)],
                S_f=np.tile(S[:, None], 9), psi_b=np.tile(psi[:, None], 9))
    out = mk.q2(R)[5]
    assert out["read"] and out["q2a_one_function"] and out["gap_L"] < 1e-9
    assert out["laws"]["eq_filling"]["err_L"] < 1e-9 and out["laws"]["eq_draining"]["ok"]
    assert out["laws"]["lin_filling"]["err_L"] > 0.0


def test_q3b_constant_coefficient_not_ruled_out_when_rate_is_proportional():
    n = 10
    dH = np.linspace(0.1, 0.5, n)
    rate = 2.0 * dH                                     # outward rate = 2 x head difference
    psi = np.concatenate([[0.0], dH])                   # fill head at the base = psi_b + 2.6875
    Hp = np.zeros((n + 1, 10)) + (3.0 - 0.3125)         # mid-spacing heads: the base elevation
    R = _record(n=n, dt=np.full(n, 0.1), phase_end=[("storm", 1.0, n)],
                X_wall_out=np.tile((rate * 0.1)[:, None], 9), X_base_out=np.zeros((n, 9)),
                psi_b=np.tile(psi[:, None], 9), H_plane=Hp)
    out = mk.q3b(R)[5]
    assert out["n"] == n and out["ratio"] == pytest.approx(1.0) and out["constant_ruled_out"] is False


def test_storage_limited():
    stor = np.zeros((2, 9))
    stor[1] = 0.17                                      # 170 mm over each 1 m unit
    out = mk.storage_limited(_record(n=1, stor_u=stor, phase_end=[("storm", 0.1, 1)]), free_mm=208.3)
    assert out["taken_mm"] == pytest.approx(170.0) and out["limited"]
