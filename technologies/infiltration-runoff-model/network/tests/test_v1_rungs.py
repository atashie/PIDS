"""V1 standalone rungs (plan §5, tolerances committed in rev. 3). They SKIP until W0's archived
series exist (validation/sanity/reference_series/); a synthetic smoke test keeps the builders honest."""
import numpy as np
import pytest

from pids_network import reference as ref


def _need(*keys):
    S = {k: ref.load_series(k) for k in keys}
    if any(v is None for v in S.values()):
        pytest.skip(f"reference series not archived yet (W0 on the WSL box): {keys}")
    return S


def test_v1a_fo7_flat_channel_open_toe_conveyance():
    S = _need("fo7")
    out, _ = ref.run_reference(S["fo7"], "fo")
    assert out["ledger_rel"] < 1e-8
    assert out["ratio_model"] == pytest.approx(12.64, rel=0.10)       # CQ/S_drain, +-10 %


def test_v1b_fo9_one_clay_row_binary_connectivity():
    S = _need("fo9", "fo6")
    o9, _ = ref.run_reference(S["fo9"], "fo")
    o6, _ = ref.run_reference(S["fo6"], "fo")
    assert o9["cq_model"] / o6["cq_model"] < 0.05


@pytest.mark.parametrize("keys,targets", [
    (("a2_ks8.64", "a2_ks86.4", "a2_ks864", "a2_ks8640"), (0.038, 0.208, 1.654, 3.087)),
])
def test_v1c_a2_conductivity_ladder_upper_three_rungs(keys, targets):
    S = _need(*keys)
    cq = [ref.run_reference(S[k], "pad")[0]["cq_model"] for k in keys]
    assert all(b > a for a, b in zip(cq, cq[1:]))                 # monotone in K_f
    for c, tgt in zip(cq[1:], targets[1:]):                        # 86.4 / 864 / 8640: -0.8 / +1.0 / +0.4 % (2026-09-23)
        assert c == pytest.approx(tgt, rel=0.10)


@pytest.mark.xfail(strict=True, reason="V1c weakest rung (K_f = 8.64): -21 % with the declared lumped pad outfall "
                                       "(W1 record §6); a pad-reach chain with a distributed daylight outlet is the "
                                       "registered refinement, to be pre-registered before it is tried")
def test_v1c_a2_weakest_rung_registered_failure():
    S = _need("a2_ks8.64")
    cq = ref.run_reference(S["a2_ks8.64"], "pad")[0]["cq_model"]
    assert cq == pytest.approx(0.038, rel=0.10)


# ---- synthetic smoke: the builders run on a fake series shaped like the extractor's output ----
def _fake_fo(toe=0.35, setback=0):
    ny, dy = 20, 0.2
    y = (np.arange(ny) + 0.5) * dy
    t = np.linspace(0.0, 0.9, 10)
    s = dict(times=t, cq=np.asarray(1.45), s_drain=np.asarray(0.1147),
             vessel_V=np.minimum(0.1147 * t / 0.1, 0.1147), vessel_S=0.06 + 0.9 * np.minimum(t / 0.1, 1),
             intake_cum=0.5 * t,
             meta_y=y, meta_dy=np.asarray(dy), meta_domain_h=np.asarray(1.0), meta_slope_y=np.asarray(0.0),
             meta_feat_box=np.array([1.375, 1.625, 0.0, ny * dy - setback * dy, 0.6875, 1.0]),
             meta_eff_width=np.asarray(0.25), meta_feat_porosity=np.asarray(0.43), meta_feat_Ks=np.asarray(864.0),
             meta_Ks=np.asarray(0.148), meta_toe_drop=np.asarray(toe), meta_toe_rows=np.asarray(1),
             meta_pad_on=np.asarray(False))
    return s


def test_fo_builder_makes_a_chain_with_an_open_toe():
    net, rows = ref.build_fo_network(_fake_fo())
    assert rows == list(range(19)) and net.n == 19 and net.n_outlets == 1
    assert net.outlets[0][1].K is None                          # open toe: fill conductivity
    assert net.segments[0].D == pytest.approx(0.3125)
    assert net.segments[0].n_f == pytest.approx(0.43 * (1 - 0.06))


def test_fo_builder_puts_a_soil_plug_when_the_trench_stops_short():
    net, rows = ref.build_fo_network(_fake_fo(setback=1))
    assert rows == list(range(19)) and net.outlets[0][1].K == pytest.approx(0.148)   # same chain, clay plug


def test_run_reference_executes_and_closes_its_ledger_on_the_fake():
    out, res = ref.run_reference(_fake_fo(), "fo", dt=1e-3)
    assert out["ledger_rel"] < 1e-8
    assert out["cq_model"] > 0 and np.isfinite(out["ratio_model"])
