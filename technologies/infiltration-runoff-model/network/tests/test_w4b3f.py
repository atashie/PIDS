"""W4b-3f (prereg docs/plans/2026-12-13-W4b-3f-capture-tail-prereg.md, amended §10 and §11): the driver's tests, written before the code.
The driver is `parflow/cases/w4b3f.py`. The trend labels and the oscillating flag (§11-1); the extrapolation's domain (§11-3); the series'
validation against the header (§11-4); the scale's availability (§11-4); the capture change with its clipping report and the pond scale
(§11-5); KINSOL per piece (§11-2); the controls' selection and window (§10-3, §10-6, §11-3); the scoring (§10-7, §11-1); B's skip and
outcome checks (§11-6). Synthetic data; the archive test checks the populations' counts only."""
import json
import math
import os

import numpy as np
import pytest

from test_w4b_extensions import _ladder                                    # noqa: E402
from test_w4b3e import _attempt, _write                                    # noqa: E402

SRCE = os.path.expanduser("~/parflow-runs/w4b3e")


def _m():
    _ladder()
    import w4b3f
    return w4b3f


def _E(f):
    """A 32-evaluation E series (index 1..32 as a dict) from a function of the evaluation number."""
    return {i: float(f(i)) for i in range(1, 33)}


# ==== G1: the trend labels and the oscillating flag (§11-1) =================================================================================
@pytest.mark.parametrize("name, f, want", [
    ("constant", lambda i: 2e-7, "stationary"),
    ("increasing", lambda i: 1e-7 * (1 + 0.05 * i), "growing"),
    ("rebound", lambda i: 1e-6 * (10 - (i - 17) * 9 / 7) / 10 if i <= 24 else 1e-6 * (1 + (i - 24) / 8) / 10, "late rebound"),
    ("slow", lambda i: 5e-7 * 0.97 ** i, "slow"),
    ("contracting", lambda i: 5e-5 * 0.9 ** i, "contracting"),
    ("flat", lambda i: 3e-7 * 0.995 ** i, "flat"),
    ("plateau", lambda i: (5e-7 * 0.9 ** (min(i, 24) - 17)), "late plateau"),
])
def test_G1_the_trend_labels(name, f, want):
    m = _m()
    T = m.tail(_E(f))
    assert T["label"] == want, (name, T)


def test_G1b_zero_or_nonfinite_is_not_read_and_oscillation_is_a_separate_flag():
    m = _m()
    E = _E(lambda i: 3e-7 * 0.97 ** i)
    E[20] = 0.0
    assert m.tail(E)["label"] == "not read"
    E[20] = float("nan")
    assert m.tail(E)["label"] == "not read"
    osc = _E(lambda i: 3e-7 * 0.97 ** i * (1.3 if i % 2 else 1.0))
    T = m.tail(osc)
    assert T["oscillating"] is True and T["n_rev"] >= 4 and T["label"] in ("slow", "late plateau", "flat", "contracting")


# ==== G2: the extrapolation's domain (§11-3) ==================================================================================================
def test_G2_the_extrapolation_only_inside_its_domain():
    m = _m()
    T = m.tail(_E(lambda i: 5e-7 * 0.97 ** (i - 17)))
    assert T["n_star"] == math.ceil(math.log(1e-7 / T["E32"]) / math.log(T["rho_late"]))
    assert m.tail(_E(lambda i: 2e-7))["n_star"] == "no finite crossing"                  # rho_late = 1
    assert m.tail(_E(lambda i: 5e-8 * 0.97 ** i))["n_star"] == "unavailable"             # already below the tolerance


# ==== G3: the series validated against the header (§11-4) =====================================================================================
def _rec(it, A, T, R=None, r=0.5):
    n = len(A)
    gap = max(abs(a - t) for a, t in zip(A, T))
    return dict(it=it, k=0, attempt=0, resid_max=r, m47=dict(delivered_m3=list(A), target_m3=list(T), capture_m3=list(R if R is not None else T),
                                                            carry_in_m3=[0.0] * n, plan_m3=list(A), cap_resid_m3=gap))


def test_G3_a_vector_off_the_headers_length_or_a_nonfinite_capture_is_not_read():
    m = _m()
    ok = m.series_point(_rec(0, [0.01, 0.0105], [0.01, 0.01]), n_sids=2)
    assert ok["E"] == pytest.approx(5e-4) and ok["seg"] == 1
    assert m.series_point(_rec(0, [0.01, 0.0105], [0.01, 0.01]), n_sids=3)["E"] is None
    assert m.series_point(_rec(0, [0.01, 0.0105], [0.01, 0.01], R=[0.01, float("nan")]), n_sids=2)["E"] is None


# ==== G4: the scale's availability (§11-4) ======================================================================================================
@pytest.mark.parametrize("E, H, ratio, label", [
    (5e-7, 1e-8, 50.0, "E > 10 H"), (5e-7, 1e-7, 5.0, "H < E <= 10 H"), (5e-7, 1e-6, 0.5, "E <= H"),
    (5e-7, 0.0, None, "E > 10 H"), (5e-7, None, None, "not read"), (5e-7, float("nan"), None, "not read")])
def test_G4_the_scale_label_and_its_ratio(E, H, ratio, label):
    m = _m()
    S = m.scale_label(E, H)
    assert S["label"] == label and (S["ratio"] == pytest.approx(ratio) if ratio is not None else S["ratio"] is None)


# ==== G5: the capture change and its clipping report (§11-5) =================================================================================
def test_G5_the_capture_change_over_the_within_window_transitions():
    m = _m()
    evs = []
    for it in range(32):
        R = [0.01, 0.002 + 1e-6 * it]
        evs.append(dict(it=it, m47=dict(capture_m3=R, carry_in_m3=[0.0, -0.001], target_m3=[max(R[0], 0.0), max(R[1] - 0.001, 0.0)])))
    C = m.capture_change(evs, seg=1)
    assert len(C["changes"]) == 15 and C["changes"][0] == pytest.approx(1e-6) and C["clipped"] is False
    evs[25]["m47"]["target_m3"][1] = 0.0                                                    # a clipped target in the window
    assert m.capture_change(evs, seg=1)["clipped"] is True


# ==== G6: the pond scale per piece (§11-5) ======================================================================================================
def test_G6_the_pond_volume_per_piece_through_the_M49_cells():
    m = _m()
    rec = dict(m49=dict(cells=[[0, 5], [0, 6], [1, 5]], pieces=[dict(W_start_m=[0.01, 0.02, 0.03]), dict(W_start_m=[0.0, 0.0, 0.04])]))
    P = m.pond_scale(rec, cells=[(0, 6), (1, 5)], area=2.0, E=1e-7)
    assert P["volumes"] == pytest.approx([0.1, 0.08]) and P["ratios"] == pytest.approx([1e-6, 1.25e-6])
    assert m.pond_scale(rec, cells=[], area=2.0, E=1e-7)["label"] == "no sump cells"
    assert m.pond_scale(dict(), cells=[(0, 6)], area=2.0, E=1e-7)["label"] == "not read"


# ==== G7: KINSOL per piece (§11-2) =============================================================================================================
def test_G7_kinsol_is_read_per_piece():
    m = _m()
    pr = [dict(piece=1, native=dict(nni_total=7, failures=0, steps=3, fnorm=[1e-3, 1e-9], ret=[1, 1])),
          dict(piece=0, native=dict(nni_total=5, failures=1, steps=2, fnorm=[1e-2, 2e-9], ret=[1, 3]))]
    K = m.kinsol_pieces(pr)
    assert [k_["piece"] for k_ in K] == [0, 1] and K[0]["fnorm_last"] == 2e-9 and K[0]["ret_last"] == 3 and K[1]["nni_total"] == 7


# ==== G8: the controls (§10-3, §10-6, §11-3, §11-4) ==============================================================================================
def test_G8_the_controls_selection(tmp_path):
    m = _m()
    ev = (_attempt(0, 0, 10, aid=0) + _attempt(1, 0, 32, aid=1) + _attempt(2, 0, 8, aid=2) + _attempt(3, 0, 12, aid=3, discard="refine")
          + _attempt(4, 0, 12, aid=4, flagged=True, last_cap=5e-7))
    C = m.controls(_write(tmp_path / "s", ev))
    assert [c_["attempt_id"] for c_ in C["members"]] == [0] and C["valid"] is True
    dup = ev + [dict(event="accept", k=0, attempt=0, it=9, t=0.1, dt=0.001, flagged=False)]
    assert m.controls(_write(tmp_path / "d", dup))["valid"] is False


def test_G8b_the_controls_window_and_rho8():
    m = _m()
    E = {i: 1e-6 * 0.5 ** (i - 8) for i in range(1, 13)}
    R = m.control_report(E, n=12)
    assert len(R["ratios"]) == 4 and R["ratios"][0] == pytest.approx(0.5) and R["rho8"] == pytest.approx(0.5)
    E0 = dict(E)
    E0[12] = 0.0
    assert m.control_report(E0, n=12)["rho8"] == 0.0
    E8 = dict(E)
    E8[8] = 0.0
    assert m.control_report(E8, n=12)["rho8"] is None


# ==== G9: the scoring (§10-7, §11-1) =============================================================================================================
@pytest.mark.parametrize("name, items, want", [
    ("P1", [("slow", False)] * 30 + [("flat", False)] * 9, "hit"), ("P1", [("slow", False)] * 29 + [("growing", False)] * 10, "miss"),
    ("P1", [("slow", False)] * 29 + [("not read", False)] * 10, "unscored"),
    ("P2", [("flat", False)] * 84 + [("slow", False)] * 84, "hit"), ("P2", [("slow", False)] * 85 + [("flat", False)] * 83, "miss"),
    ("P2", [("slow", True)] * 84 + [("slow", False)] * 84, "hit"),                         # the oscillating flag counts as success
    ("P3", ["E > 10 H"] * 30 + ["E <= H"] * 9, "hit"), ("P3", ["E > 10 H"] * 29 + ["H < E <= 10 H"] * 10, "miss"),
    ("P3", ["E > 10 H"] * 29 + ["not read"] * 10, "unscored")])
def test_G9_the_scoring(name, items, want):
    assert _m().score(name, items) == want


# ==== G10: B's skip and outcome checks (§11-6) ===================================================================================================
def test_G10_only_the_frozen_skips_and_every_collected_node_with_an_outcome():
    m = _m()
    cases = {"tests.test_a::t1": "passed", "tests.test_v1_rungs::test_v1c_a2_weakest_rung_registered_failure": "skipped"}
    assert m.suite_ok(cases, collected=2, allowed_skips=m.ALLOWED_SKIPS)["pass_"] is True
    assert m.suite_ok(dict(cases, **{"tests.test_b::t2": "skipped"}), collected=3, allowed_skips=m.ALLOWED_SKIPS)["pass_"] is False
    assert m.suite_ok(cases, collected=3, allowed_skips=m.ALLOWED_SKIPS)["pass_"] is False   # a collected node without an outcome


# ==== G11: the archive's populations (counts only; skips without the archive) ===================================================================
def test_G11_the_populations_reproduce_the_registered_counts():
    m = _m()
    for p_ in ("A3/iterates.jsonl", "A1/iterates.jsonl", "W4b3e_SA_correction.json"):
        if not os.path.exists(os.path.join(SRCE, p_)):
            pytest.skip(f"archive absent: {p_}")
    P = m.populations(SRCE)
    assert (len(P["F3"]), len(P["F1"]), len(P["C3"]), len(P["C1"])) == (39, 168, 59, 179) and len(P["A1_head"]) == 1 and P["pass_"] is True


# ==== G12: the collected-node count in both of pytest's formats (W4b-3f §13-1) ===================================================================
def test_G12_the_collected_count_reads_node_ids_and_per_file_counts():
    m = _m()
    assert m.collected_count("tests/test_a.py::t1\ntests/test_a.py::t2[x]\n\n2 tests collected in 0.1s\n") == 2
    assert m.collected_count("tests/test_a.py: 30\ntests/test_b.py: 2\n\n32 tests collected in 0.4s\n") == 32
    assert m.collected_count("no tests ran\n") == 0


def test_G10b_U11_is_a_frozen_skip_after_the_cleanup():
    m = _m()
    assert "test_U11_the_resolved_budget_reader_given_r3_reproduces_w4b2a_s_r3_budget" in m.ALLOWED_SKIPS and len(m.ALLOWED_SKIPS) == 3


def test_G12b_the_batch_files_read_from_either_format():
    m = _m()
    assert m.collected_files("tests/test_b.py::t1\ntests/test_a.py::t2[x]\ntests/test_a.py::t3\n\n3 tests collected\n") == ["tests/test_a.py", "tests/test_b.py"]
    assert m.collected_files("tests/test_b.py: 30\ntests/test_a.py: 2\n\n32 tests collected in 0.4s\n") == ["tests/test_a.py", "tests/test_b.py"]
    assert m.collected_files("no tests ran\n") == []


# ==== G13, G14: the trace's scope (W4b-3f §13-2) =================================================================================================
def test_G13_the_constructions_reads_are_bound():
    m = _m()
    src = {os.path.realpath(p_) for p_ in m.source_files()}
    bf = set(m.bound_files())
    with m.b3.traced_inputs() as seen:
        for case in sorted(m.ARM_CASE.values()):
            m.d3.construction(case)
    assert any(p_.endswith(os.path.join("reference_series", "bp1_2s_open.npz")) for p_ in seen)   # v8_open's S_eff reads its s_drain
    assert seen <= (bf | src), sorted(seen - bf - src)[:3]


def test_G14_the_seals_are_checked_before_the_trace_and_the_reading_takes_their_verdicts(tmp_path, monkeypatch):
    m = _m()
    order = []
    ok = dict(A3=True, A1=True, correction=True)
    monkeypatch.setattr(m, "require_B", lambda out, stage: dict(pass_=True))

    class _T:
        def __enter__(self):
            order.append("trace")
            return set()

        def __exit__(self, *exc):
            return False
    monkeypatch.setattr(m.b3, "traced_inputs", lambda: _T())
    monkeypatch.setattr(m, "verify_sources", lambda src=None: order.append("seals") or dict(ok))

    def ra(src=None, seals=None):
        order.append(("read", seals))
        raise SystemExit("stop after the reading's call")
    monkeypatch.setattr(m, "read_archive", ra)
    with pytest.raises(SystemExit, match="stop after"):
        m.stage_A(str(tmp_path))
    assert order == ["seals", "trace", ("read", ok)]
    order.clear()
    monkeypatch.setattr(m, "verify_sources", lambda src=None: order.append("seals") or dict(ok, A1=False))
    with pytest.raises(SystemExit, match="seal"):
        m.stage_A(str(tmp_path))
    assert order == ["seals"]                                                              # refused before the trace


def test_G14b_the_populations_take_the_given_verdicts_without_checking_again(monkeypatch):
    m = _m()
    for p_ in ("A3/iterates.jsonl", "A1/iterates.jsonl", "W4b3e_SA_correction.json"):
        if not os.path.exists(os.path.join(SRCE, p_)):
            pytest.skip(f"archive absent: {p_}")

    def boom(*a, **k):
        raise AssertionError("a seal checked inside the reading")
    monkeypatch.setattr(m.e3, "verify_run", boom)
    monkeypatch.setattr(m.e3, "_verify", boom)
    P = m.populations(SRCE, seals=dict(A3=True, A1=True, correction=True))
    assert P["pass_"] is True and P["counts"] == dict(F3=39, F1=168, C3=59, C1=179)
    assert m.populations(SRCE, seals=dict(A3=True, A1=False, correction=True))["pass_"] is False
