"""Part B of the supplements (registration 2026-12-23-slope-supplements §3), written before the reader: the column rules
(zones, the base table resolved, extrapolated or below the base, upper zones, a saturated column), the checks of §3.2,
and the classifications B1-B3 with their thresholds (1e-3 L/m, 1e-6 m)."""
import os
import sys

import numpy as np
import pytest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "reading_slope"))
import read_supp_b as rb  # noqa: E402

import case  # noqa: E402
import mesh as ms  # noqa: E402
from model import Model  # noqa: E402
from strip9 import StripMesh  # noqa: E402

S = 0.10
C = np.sqrt(1.0 - S * S)


def _strip_start():
    sm = StripMesh(ms.family("F", 1), 9)
    mod = Model(sm, "clay", True, "inhouse", 5e-4, slope=S, sheet_slope=S)
    return sm, case.initial_state(mod)


def test_the_registered_start_reads_as_its_table():
    """§3.2: at the start (constant Phi) every resolved or extrapolated Phi_wt equals the start's Phi to 1e-9 m; between the
    table's meeting with the base (x = 1.0175 m) and the first column whose lowest cell is wet (x = 2.494 m) the columns read
    "extrapolated" at the analytic height; upslope of the meeting they read "below the base"."""
    sm, u = _strip_start()
    cols = rb.columns(u[:sm.ncell], sm, S)
    phi0 = case.Z_WT * C - 4.5 * S
    table = lambda x: case.Z_WT + (x - 4.5) * S / C                         # noqa: E731
    z1 = sm.zc[0]
    x_meet, x_wet = 4.5 - case.Z_WT * C / S, 4.5 + (z1 - case.Z_WT) * C / S
    assert x_meet == pytest.approx(1.0175, abs=1e-4) and x_wet == pytest.approx(2.494, abs=1e-3)
    for k, col in enumerate(cols):
        x = sm.xc[k]
        if col["flag"] in ("resolved", "extrapolated"):
            assert col["phi_wt"] == pytest.approx(phi0, abs=1e-9) and col["z_wt"] == pytest.approx(table(x), abs=1e-9)
        if x < x_meet:
            assert col["flag"] == "below the base"
        elif x < x_wet:
            assert col["flag"] == "extrapolated"
        else:
            assert col["flag"] == "resolved"
        assert col["upper_zones"] == []


def test_a_table_parallel_to_the_base():
    sm = StripMesh(ms.family("F", 1), 3)
    z = np.repeat(sm.zc, sm.nx)
    p = C * (1.234 - z)
    for col in rb.columns(p, sm, S):
        assert col["flag"] == "resolved" and col["z_wt"] == pytest.approx(1.234, abs=1e-9)


def test_constructed_columns():
    zc = np.array([0.1, 0.3, 0.5, 0.7, 0.9])
    # a dry lowest cell under an upper zone: the zone is listed; the base table is extrapolated (or below the base)
    c = rb.column(np.array([-0.05, -0.2, 0.1, 0.2, -0.1]), zc, S, 0.0)
    assert c["flag"] == "extrapolated" and c["z_wt"] == pytest.approx(0.1 - 0.05 / C, abs=1e-12)
    assert len(c["upper_zones"]) == 1 and c["upper_zones"][0]["lower"] == pytest.approx(0.3 + 0.2 / 0.3 * 0.2)
    assert c["upper_zones"][0]["upper"] == pytest.approx(0.7 + 0.2 / 0.3 * 0.2)
    c = rb.column(np.array([-0.5, -0.2, 0.1, 0.2, -0.1]), zc, S, 0.0)
    assert c["flag"] == "below the base" and c["z_wt"] is None and c["phi_wt"] is None
    # a wet top cell over a separate base zone: two zones; the upper reaches the top cell; the base table resolved
    c = rb.column(np.array([0.3, 0.1, -0.2, -0.3, 0.05]), zc, S, 0.0)
    assert c["flag"] == "resolved" and c["z_wt"] == pytest.approx(0.3 + 0.1 / 0.3 * 0.2)
    assert len(c["zones"]) == 2 and c["zones"][0]["lower"] == "base" and c["zones"][1]["upper"] == "reaches the top cell"
    assert len(c["upper_zones"]) == 1
    # a saturated column
    c = rb.column(np.array([0.5, 0.4, 0.3, 0.2, 0.1]), zc, S, 0.0)
    assert c["flag"] == "column saturated" and c["z_wt"] is None and c["phi_wt"] is None


def test_phi_at_the_cells():
    zc = np.array([0.1, 0.3, 1.45, 1.6, 2.9])
    p = np.array([0.2, 0.1, -0.3, -0.4, -1.0])
    c = rb.column(p, zc, S, 2.0)
    assert c["phi_low"] == pytest.approx(0.2 + 0.1 * C - 2.0 * S, abs=1e-15)
    assert c["phi_mid"] == pytest.approx(-0.3 + 1.45 * C - 2.0 * S, abs=1e-15)          # the centre nearest z = 1.5 m
    assert c["phi_top"] == pytest.approx(-1.0 + 2.9 * C - 2.0 * S, abs=1e-15)


def test_a_chain_unit_at_x0_8_reads_as_the_strip_s_ninth_metre():
    um = ms.family("F", 1)
    sm = StripMesh(um, 9)
    rng = np.random.default_rng(5)
    p_unit = rng.normal(-0.5, 0.4, um.ncell)
    p_strip = np.zeros(sm.ncell).reshape(sm.nz, sm.nx)
    p_strip[:, 8 * um.nx:] = p_unit.reshape(um.nz, um.nx)
    a = rb.columns(p_unit, um, S, x0=8.0)
    b = rb.columns(p_strip.ravel(), sm, S)[8 * um.nx:]
    for ca, cb in zip(a, b):
        assert ca["flag"] == cb["flag"]
        for k in ("phi_low", "phi_mid", "phi_top", "phi_wt", "z_wt"):
            assert (ca[k] is None and cb[k] is None) or ca[k] == pytest.approx(cb[k], abs=1e-12)


def test_the_reader_does_not_use_the_model_s_gravity_term():
    """columns() takes the mesh's coordinates and S; a model with a corrupted gravity term is never consulted."""
    sm, u = _strip_start()
    mod = Model(sm, "clay", True, "inhouse", 5e-4, slope=S, sheet_slope=S)
    mod.elev, mod.cos = mod.elev + 1.0, 2.0
    a = rb.columns(u[:sm.ncell], sm, S)
    assert all(c["phi_low"] == pytest.approx(case.Z_WT * C - 4.5 * S, abs=1e-12) for c in a)


def test_b1_and_b2_classes():
    assert rb.b1_class(+0.5, +0.01) == "agrees" and rb.b1_class(-0.5, -0.01) == "agrees"
    assert rb.b1_class(+0.5, -0.01) == "disagrees" and rb.b1_class(-0.5, +0.01) == "disagrees"
    assert rb.b1_class(5e-4, 0.01) == "neutral" and rb.b1_class(0.5, 5e-7) == "neutral"
    assert rb.b1_class(0.5, None) == "unavailable"
    # B2 per end, with the registered "no drop" threshold (Codex's read of record draft 1): three classes
    assert rb.b2_row(-0.5, -0.01, +0.02) == dict(start="downslope higher", end="upslope higher")
    assert rb.b2_row(-0.5, -5.55e-17, -1.1e-16) == dict(start="no drop", end="no drop")
    assert rb.b2_row(-0.5, -7e-8, -2e-6) == dict(start="no drop", end="downslope higher")
    assert rb.b2_row(-0.5, 1e-6, -1e-6) == dict(start="upslope higher", end="downslope higher")      # at the threshold: a drop


def test_b3_rise_against_depth():
    r = rb.b3(start_mean=2.0, state_means={"storm": 2.3, "rec": 2.2})
    assert r["depth_at_start_m"] == pytest.approx(1.0) and r["rise_m"] == {"storm": pytest.approx(0.3), "rec": pytest.approx(0.2)}
    assert rb.b3(start_mean=None, state_means={"storm": 2.3}) == "unavailable"


def test_the_unit_mean_is_width_weighted_and_says_what_it_leaves_out():
    cols = [dict(flag="resolved", z_wt=1.0), dict(flag="extrapolated", z_wt=0.2), dict(flag="below the base", z_wt=None),
            dict(flag="column saturated", z_wt=None)]
    dx = np.array([0.1, 0.2, 0.3, 0.4])
    m = rb.unit_mean(cols, dx)
    assert m["resolved"]["mean"] == pytest.approx(1.0) and m["resolved"]["left_out"] == {"extrapolated": [1, 0.2],
                                                                                         "below the base": [1, 0.3],
                                                                                         "column saturated": [1, 0.4]}
    assert m["with_extrapolated"]["mean"] == pytest.approx((0.1 * 1.0 + 0.2 * 0.2) / 0.3)


def test_a_strip_and_its_chain_read_end_to_end(tmp_path, monkeypatch):
    """Short runs (F0, S = 0.10): the plane rows (8 planes x (2 intervals + the whole event)), the whole event's flows equal
    the strip summary's own plane readings, B1 counts every plane, interval and end, the soil-water change at the last
    state equals read_slope's, and the figure is written."""
    import json
    import chain9
    import read_slope as rs
    import strip9
    from solver import Settings
    PH = [("storm", 0.5, 0.02), ("rec", 0.0, 0.01)]
    root = tmp_path / "slope"
    monkeypatch.setattr(rb, "ROOT", str(root))
    monkeypatch.setattr(rb, "PAIRS", (("SS5", "SC5"),))
    sd, cd = str(root / rb.slope_runs.read_name("SS5")), str(root / rb.slope_runs.read_name("SC5"))
    strip9.run(sd, "clay", PH, "F0", "inhouse", 5e-4, Settings(), kind="test", slope=S, sheet_slope=S)
    chain9.run_chain(cd, "clay", PH, "F0", "inhouse", Settings(), kind="test", slope=S, sheet_slope=S)
    res = rb.main(str(tmp_path / "out"))["SS5"]
    rows = res["planes"]
    assert len(rows) == 8 * 3 and sum(r["whole_event"] for r in rows) == 8
    end = json.load(open(os.path.join(sd, "summary.json")))["readings"]["rec"]
    for r in (r for r in rows if r["whole_event"]):
        assert r["gross_pos_L"] == pytest.approx(end["plane_sub_pos"][r["plane"]], abs=1e-9)
        assert r["gross_neg_L"] == pytest.approx(end["plane_sub_neg"][r["plane"]], abs=1e-9)
    assert sum(res["counts"]["b1"]["low"].values()) == 8 * 2 * 2
    assert sum(sum(v.values()) for k, v in res["counts"]["b1"].items() if k != "low") == 8 * 2 * 2
    st = res["strip"]["states"]
    assert all(u["soil_water_change_L"] == 0.0 for u in st[0]["units"])
    ref = rs._strip_soil_change(dict(dir=sd))
    assert [u["soil_water_change_L"] for u in st[-1]["units"]] == pytest.approx(ref, abs=1e-9)
    assert len(res["chain"]["units"]) == 9 and res["chain"]["units"][8]["x0"] == 8.0
    um = case.make_mesh("F0")                                         # the chain's fill columns are marked, as the strip's
    fc = set(int(i) for i in um.fill_cols())
    for u in res["chain"]["units"]:
        for col_i, c in enumerate(u["states"][0]["columns"]):
            assert c.get("fill", False) == (col_i in fc)
    sc = res["strip"]["states"][0]["columns"]
    assert sum(1 for c in sc if c.get("fill")) == 9 * len(fc)
    assert len(res["b3"]["strip"]) == 9 and len(res["b3"]["chain"]) == 9
    svg = open(tmp_path / "out" / res["figure"]).read()
    assert svg.startswith("<svg") and svg.rstrip().endswith("</svg>")
    n_chain_wt = sum(1 for u in res["chain"]["units"] for s in u["states"] for c in s["columns"] if c["phi_wt"] is not None)
    assert svg.count('class="chain-wt"') == n_chain_wt > 0                # the chain's Phi_wt is plotted, point by point
    n_strip_wt = sum(1 for s in res["strip"]["states"] for c in s["columns"] if c["phi_wt"] is not None)
    assert svg.count('class="strip-wt"') == n_strip_wt


def test_b1_tallies_keep_unavailable_apart_from_resolved_pairs():
    """The reviewer's change (2026-12-23): the resolved box holds only pairs resolved on both sides; an end with no usable
    base table on a side is tallied in its own box."""
    def end(cls_low, cls_wt, ext):
        return dict(b1_low=cls_low, b1_wt=cls_wt, wt_extrapolated=ext)
    rows = [dict(plane=1, interval="start -> rec", whole_event=False, net_L=0.5,
                 ends=dict(start=end("agrees", "unavailable", False), end=end("agrees", "agrees", False))),
            dict(plane=2, interval="start -> rec", whole_event=False, net_L=-0.5,
                 ends=dict(start=end("disagrees", "disagrees", True), end=end("disagrees", "unavailable", False))),
            dict(plane=1, interval="start -> rec", whole_event=True, net_L=0.5,
                 ends=dict(start=end("agrees", "agrees", False), end=end("agrees", "agrees", False)))]
    b1 = rb.counts(rows)["b1"]
    assert b1["wt_resolved"] == {"agrees": 1}
    assert b1["wt_with_extrapolated"] == {"disagrees": 1}
    assert b1["wt_unavailable"] == {"unavailable": 2}
    assert b1["low"] == {"agrees": 2, "disagrees": 2}
