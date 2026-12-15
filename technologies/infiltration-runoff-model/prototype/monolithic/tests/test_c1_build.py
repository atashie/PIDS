"""pmono.c1: arm A's C1 construction (w4b2.v4_kw, w4b_ladder.chain_rc), read into the monolithic system's layout."""
import numpy as np

from pmono.c1 import C1


def test_construction_is_arm_a_s():
    s = C1()
    cfg = s.cfg
    assert (cfg.soil, cfg.nx, cfg.ny, cfg.nz, cfg.tfg) == ("clay", 12, 20, 48, False)
    assert s.psi_i == -150.0 and abs(s.S_eff - 0.10357007391425524) < 1e-12           # W4b3e_A3.json call.args
    assert len(s.net.segments) == 21 and s.net.segments[20].kind == "drywell"
    ch = s.net.segments[0]
    assert (ch.w, ch.L, ch.D, ch.z_bed) == (0.25, 0.2, 0.3125, 2.6875) and abs(ch.n_f - 0.10357007391425524 / (0.25 * 0.3125 * 4.0)) < 1e-12
    assert s.sumps == [(j, 6) for j in range(19)] and s.exit == (19, 6)
    assert list(s.band) == [43, 44, 45, 46]
    assert all(s.place[k] == [(k, 5), (k, 7)] for k in range(20))
    assert all(sorted(s.ring[k]) == [(k, 4), (k, 8)] for k in range(20))
    assert s.dw["kernel"] == [(19, 5), (19, 7), (18, 6)] and np.allclose(s.dw["weights"], np.array([0.2, 0.2, 0.25]) / 0.65)
    assert list(s.dw["k"]) == list(range(43)) and len(s.dw["ring"]) == 7
    assert abs(s.r_eq - (2 * 0.3125 + 0.25) / (2 * np.pi)) < 1e-15 and abs(s.r_dw - np.sqrt(0.05 / np.pi)) < 1e-15
    b = s.host.box
    assert b.fbz.min() == 1e-6 and b.fbx.min() == 1e-6                                 # the seals are on


def test_layout_is_contiguous_and_square():
    s = C1()
    L = s.layout
    names = ["p", "V", "r", "wet", "dry", "dw", "c", "s", "O"]
    ends = [L[n].stop for n in names]
    assert L["p"].start == 0 and all(L[a].stop == L[b].start for a, b in zip(names[:-1], names[1:]))
    assert s.n == ends[-1] == 11520 + 21 + 21 + 20 * 96 * 2 + 43 * 96 + 19 + 19 + 2


def test_initial_state():
    s = C1()
    x = s.initial()
    L = s.layout
    assert np.all(x[L["p"]] == -150.0) and np.all(x[L["V"]] == 0.0) and np.all(x[L["r"]] == 0.0)
    assert np.all(x[L["wet"]] == -150.0) and np.all(x[L["dry"]] == -150.0) and np.all(x[L["dw"]] == -150.0)
    assert np.all(x[L["c"]] == 0.0) and np.all(x[L["s"]] == 0.0) and np.all(x[L["O"]] == 0.0)
