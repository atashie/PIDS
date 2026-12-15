"""pmono.contacts: the lumped channel contact and the drywell slice walls, ported from the coupler as functions of the state, with
derivatives in V. Checked against the coupler's own `layer_weights` and `contacts` formulas (coupler.py:914-975, 630-655)."""
import types

import numpy as np
import pytest

from pids_network import Segment
from pids_network.exchange.gate import H_AE_SAND
from pids_network.sidecar.coupler import Coupler
from pmono import contacts as ct

C_BAND = np.array([0.09375, 0.15625, 0.21875, 0.28125])            # the RC box's band layer centres (depth, k = 46..43)
T_BAND = np.full(4, 0.0625)


def chan():
    return Segment(sid=3, kind="channel", L=0.2, w=0.25, D=0.3125, z_bed=2.6875, n_f=0.3314, K_f=864.0)


def coupler_view():
    return types.SimpleNamespace(_c=C_BAND, _t=T_BAND, h_ae_f=H_AE_SAND)


@pytest.mark.parametrize("frac", [1e-6, 0.05, 0.2, 0.35, 0.5, 0.62, 0.78, 0.9, 0.999, 1.0])
def test_channel_contact_matches_the_coupler(frac):
    seg = chan()
    V = frac * seg.V_max
    view = coupler_view()
    s0, u0, p0 = Coupler.layer_weights(view, seg, V)
    c = ct.channel_contact(seg, V, C_BAND, T_BAND)
    assert np.allclose(c.s, s0, atol=1e-15) and np.allclose(c.u, u0, atol=1e-15) and np.allclose(c.p, p0, atol=1e-15)
    assert np.allclose(c.off_wet, view._off_wet, atol=1e-15) and np.allclose(c.off_dry, view._off_dry, atol=1e-15)
    d = seg.h_of_V(V) - seg.z_bed
    wet = min((2 * min(d - H_AE_SAND, seg.D) + seg.w) / (2 * seg.D + seg.w), 1.0)
    S, U = s0.sum(), u0.sum()
    if S <= 0 and U > 0:
        wet = 0.0
    assert c.wet == pytest.approx(wet, abs=1e-15)
    assert c.dry_closed == bool(U <= 0)
    if S > 0:
        assert c.head == pytest.approx(float((s0 * p0).sum() / S), abs=1e-15)


def test_channel_contact_at_zero_volume_is_the_zero_depth_contact():
    """V = 0: the coupler's water-limited contact (M32: d = 0, wet 0.443 on this channel)."""
    seg = chan()
    c = ct.channel_contact(seg, 0.0, C_BAND, T_BAND)
    assert c.wet == pytest.approx((2 * (0.0 - H_AE_SAND) + seg.w) / (2 * seg.D + seg.w))
    assert abs(c.wet - 0.443) < 1e-3


@pytest.mark.parametrize("frac", [0.05, 0.2, 0.5, 0.78, 0.9])
def test_channel_contact_derivatives_by_differences(frac):
    seg = chan()
    V = frac * seg.V_max
    e = 1e-9 * seg.V_max
    c, cp, cm = (ct.channel_contact(seg, V + x, C_BAND, T_BAND) for x in (0.0, e, -e))
    for name in ("s", "u", "off_wet", "off_dry", "p"):
        fd = (getattr(cp, name) - getattr(cm, name)) / (2 * e)
        assert np.allclose(getattr(c, "d_" + name), fd, rtol=1e-5, atol=1e-6 * max(1.0, np.abs(fd).max())), name
    assert c.d_wet == pytest.approx((cp.wet - cm.wet) / (2 * e), rel=1e-5, abs=1e-6)


def test_drywell_slice_ramp_reduces_to_the_coupler_switch_away_from_the_ramp():
    z = np.array([0.5, 1.0, 1.5, 2.0])
    for h in (0.3, 0.95, 1.6, 2.5):
        f, df = ct.slice_wet(h, z, width=0.0625)
        step = (h - z) >= H_AE_SAND
        far = np.abs(h - H_AE_SAND - z) > 0.0625
        assert np.all(f[far] == step[far].astype(float))
        assert np.all((f >= 0) & (f <= 1))
    f, df = ct.slice_wet(1.0 + H_AE_SAND, np.array([1.0]), width=0.0625)
    assert f[0] == pytest.approx(0.5) and df[0] == pytest.approx(1 / 0.0625)
