"""The chain package's verification helpers: the alignment of an archive's source step ends to the receiver's phase ends (no
volume changes), and the identity check of the regression and T1 (every array, step and reading; nothing excluded but the
run's wall time, costs, timestamps and kind)."""
import os
import sys

import numpy as np
import pytest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "verify_chain"))
import compare as vc  # noqa: E402

import case  # noqa: E402
import series_runon as sr  # noqa: E402
from solver import Settings  # noqa: E402


def test_alignment_keeps_every_volume():
    edges = [0.1, 0.5999999999999982, 0.7, 0.89999999999999203]
    rates = [0.2, 0.4, 0.1, 0.3]
    vol = np.array(rates) * np.diff(np.concatenate([[0.0], edges]))
    e2, r2, moved = vc.align_to_phase_ends(edges, rates, [0.6, 0.6 + 0.3])
    assert e2[1] == 0.6 and e2[3] == 0.6 + 0.3 and moved == 2
    assert np.allclose(np.array(r2) * np.diff(np.concatenate([[0.0], e2])), vol, rtol=1e-12)
    with pytest.raises(ValueError):
        vc.align_to_phase_ends([0.1, 0.6 + 1e-9, 0.9], [0.1, 0.1, 0.1], [0.6])   # 1e-9 d off is not rounding: refused
    e3, _r3, m3 = vc.align_to_phase_ends([0.1, 0.59, 0.9], [0.1, 0.1, 0.1], [0.6])  # a step spanning the phase end: kept
    assert e3 == [0.1, 0.59, 0.9] and m3 == 0


def test_identity_sees_any_difference(tmp_path):
    ph = [("storm", 0.5, 0.01), ("rec", 0.0, 0.005)]
    a, b = str(tmp_path / "a"), str(tmp_path / "b")
    for d in (a, b):
        case.run(d, "loam", "unit", "long", True, "F0", "inhouse", 5e-4, Settings(), phases_override=ph, kind="test")
    r = vc.identity(a, b)
    assert r["identical"], r
    z = np.load(os.path.join(b, "last_accepted.npz"))
    case.save_atomic(os.path.join(b, "last_accepted.npz"), **{k: (z[k] + (1e-15 if k == "u" else 0)) for k in z.files})
    assert not vc.identity(a, b)["identical"]


def test_identity_compares_the_failed_iterate_where_both_have_one(tmp_path):
    """The reviewer's addition c: failed_iterate.npz is compared where both runs have one; one run with it and one without
    differ."""
    ph = [("storm", 0.5, 0.01), ("rec", 0.0, 0.005)]
    a, b = str(tmp_path / "a"), str(tmp_path / "b")
    for d in (a, b):
        case.run(d, "loam", "unit", "long", True, "F0", "inhouse", 5e-4, Settings(), phases_override=ph, kind="test")
    for d in (a, b):
        case.save_atomic(os.path.join(d, "failed_iterate.npz"), u=np.arange(3.0), t=0.1, dt=0.01, reason="iterations")
    r = vc.identity(a, b)
    assert r["identical"] and r["failed_iterate.npz"]["equal"]
    case.save_atomic(os.path.join(b, "failed_iterate.npz"), u=np.arange(3.0) + 1e-12, t=0.1, dt=0.01, reason="iterations")
    assert not vc.identity(a, b)["identical"]
    os.remove(os.path.join(b, "failed_iterate.npz"))
    assert not vc.identity(a, b)["identical"]


def test_t1_h0_includes_the_transfer(tmp_path):
    """Codex's read of the record draft: T1's H0 must check the transfer against the run's own source.npz."""
    import unitrun
    ph = [("storm", 0.5, 0.01), ("rec", 0.0, 0.005)]
    d = str(tmp_path / "T1")
    unitrun.run(d, "loam", "unit", ph, "F0", "inhouse", 5e-4, Settings(), source=sr.Source.phase_feed(ph, 0.25), kind="test")
    h = vc.h0_with_own_source(d)
    assert h["ok"] and "transfer" in h and h["transfer"]["missing_ends"] == 0 and h["transfer"]["n_ends"] == 2
