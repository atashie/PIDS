"""TDD for pad_geometry -- the SINGLE SOURCE OF TRUTH for the A0 outlet-pad construction
(design + registrations: docs/plans/2026-07-02-A0-conveyance-outlet-spike.md §2).

Shared by the deck (slope-box emission, eff_width) and the analysis (lane masks, metering plane),
so the two can never disagree about geometry. Pure numpy; no ParFlow imports.

Conventions pinned here (deck idiom):
  * TopoSlopes sign: value -s => surface DESCENDS in +axis (routes +axis); +s => ascends (blocks).
  * Column membership is CENTER-IN-BOX (matches ParFlow's geometry assignment + the deck's por mask).
  * v1 default (pad_on=False) is a PASSTHROUGH: w_total=4.0, no extra boxes -- the deck's v1 slope
    block stays untouched (byte-identical v1 npzs by construction).

Run (WSL): /root/miniforge3/envs/pids-fem/bin/python -m pytest test_pad_geometry.py -q
"""
import numpy as np
import pytest

import pad_geometry as pg

NX, DX, DY = 48, 3.0 / 48, 0.2


def test_default_off_passthrough():
    g = pg.build(nx=NX, dy=DY, pad_on=False)
    assert g["pad_on"] is False
    assert g["w_total"] == pytest.approx(4.0)
    assert g["ny_total"] == 20
    assert g["slope_x_boxes"] == []
    assert g["slope_y_boxes"] == []
    assert g["meter_jpair"] is None
    assert g["gap_cols"] is None


def test_pad_strips_tile_exactly():
    g = pg.build(nx=NX, dy=DY, pad_on=True)
    assert g["w_total"] == pytest.approx(4.8)
    assert g["ny_total"] == 24
    names = [s[0] for s in g["strips"]]
    assert names == ["catchment", "diversion", "berm", "pad"]
    # strips tile [0, w_total] with no overlap or gap
    y = 0.0
    for _, y0, y1 in g["strips"]:
        assert y0 == pytest.approx(y)
        assert y1 > y0
        y = y1
    assert y == pytest.approx(4.8)
    # boundaries land exactly on row faces
    for _, y0, y1 in g["strips"]:
        assert abs(y0 / DY - round(y0 / DY)) < 1e-9
        assert abs(y1 / DY - round(y1 / DY)) < 1e-9


def test_slope_boxes_left_gap():
    g = pg.build(nx=NX, dy=DY, pad_on=True)   # defaults: sx=0.05, sy=0.02, berm_sy=0.05, gap left
    assert g["default_sx"] == 0.0
    assert g["default_sy"] == pytest.approx(-0.02)
    bx = {b[0]: b for b in g["slope_x_boxes"]}
    # V restricted to the catchment reach; deck sign convention (-sx left routes +x toward XC)
    assert bx["catch_left"] == ("catch_left", 0.0, 1.5, 0.0, 3.8, pytest.approx(-0.05))
    assert bx["catch_right"] == ("catch_right", 1.5, 3.0, 0.0, 3.8, pytest.approx(0.05))
    # diversion strip routes -x toward the left gap (positive slope = descends in -x)
    assert bx["div_main"] == ("div_main", 0.5, 3.0, 3.8, 4.0, pytest.approx(0.05))
    by = {b[0]: b for b in g["slope_y_boxes"]}
    # diversion: SY=0 (pure -x routing); berm: +berm_sy kinematic wall; gap corridor keeps default -sy
    assert by["div_main"] == ("div_main", 0.5, 3.0, 3.8, 4.0, pytest.approx(0.0))
    assert by["berm_main"] == ("berm_main", 0.5, 3.0, 4.0, 4.2, pytest.approx(0.05))


def test_slope_boxes_right_gap_mirror():
    g = pg.build(nx=NX, dy=DY, pad_on=True, gap_side="right")
    bx = {b[0]: b for b in g["slope_x_boxes"]}
    # diversion routes +x toward the right gap (negative slope = descends in +x)
    assert bx["div_main"] == ("div_main", 0.0, 2.5, 3.8, 4.0, pytest.approx(-0.05))
    by = {b[0]: b for b in g["slope_y_boxes"]}
    assert by["berm_main"] == ("berm_main", 0.0, 2.5, 4.0, 4.2, pytest.approx(0.05))
    assert list(g["gap_cols"]) == list(range(40, 48))


def test_cols_in_center_in_box_pins_deck_logic():
    # the deck's por-mask idiom: centers (i+0.5)*dx inside [x0, x1] with 1e-12 slop
    assert list(pg.cols_in(1.35, 1.65, NX, DX)) == [22, 23, 24, 25]
    assert pg.eff_width(1.35, 1.65, NX, DX) == pytest.approx(4 * DX)   # 0.25 m at NX=48
    # 96-grid regression (E1's 10-col effective width 0.3125 m)
    assert pg.eff_width(1.35, 1.65, 96, 3.0 / 96) == pytest.approx(10 * (3.0 / 96))


def test_gap_cols_left():
    g = pg.build(nx=NX, dy=DY, pad_on=True)
    assert list(g["gap_cols"]) == list(range(0, 8))    # x in [0, 0.5] -> 8 columns, face-aligned


def test_meter_face_between_berm_and_pad():
    g = pg.build(nx=NX, dy=DY, pad_on=True)
    assert g["meter_jpair"] == (20, 21)                          # berm row 20, first pad row 21
    sy_a, sy_b = g["meter_sy_pair"]
    assert sy_a == pytest.approx(0.05)                           # berm local slope (ascending)
    assert sy_b == pytest.approx(-0.02)                          # pad local slope (descending)
    # piecewise elevation step between the two cell centers: 0.5*DY*(+0.05) + 0.5*DY*(-0.02)
    assert g["meter_delev"] == pytest.approx(0.5 * DY * 0.05 + 0.5 * DY * (-0.02))


def test_pad_sy_knob_iteration2():
    # spike iteration 2 (doc §11): the pad daylights at a DOWNHILL bank -- its own slope knob
    g = pg.build(nx=NX, dy=DY, pad_on=True, pad_sy=0.10)
    by = {b[0]: b for b in g["slope_y_boxes"]}
    assert by["pad_all"] == ("pad_all", 0.0, 3.0, 4.2, 4.8, pytest.approx(-0.10))
    assert g["meter_sy_pair"][1] == pytest.approx(-0.10)
    assert g["meter_delev"] == pytest.approx(0.5 * DY * 0.05 + 0.5 * DY * (-0.10))


def test_pad_sy_default_matches_catchment_slope():
    g = pg.build(nx=NX, dy=DY, pad_on=True)
    by = {b[0]: b for b in g["slope_y_boxes"]}
    assert by["pad_all"][5] == pytest.approx(-0.02)      # default: same grade as before (iter-1)
    assert g["meter_delev"] == pytest.approx(0.5 * DY * 0.05 + 0.5 * DY * (-0.02))


def test_fine_grid_dy01_tiles():
    # A3 refinement rung (doc §12): 96x48 => dy=0.1; every strip = 2 rows; meter face at the
    # berm/pad boundary rows (41, 42); gap = 16 columns
    g = pg.build(nx=96, dy=0.1, pad_on=True, pad_sy=0.10)
    assert g["ny_total"] == 48
    assert g["meter_jpair"] == (41, 42)
    assert g["meter_delev"] == pytest.approx(0.5 * 0.1 * 0.05 + 0.5 * 0.1 * (-0.10))
    assert list(g["gap_cols"]) == list(range(0, 16))
    y = 0.0
    for _, y0, y1 in g["strips"]:
        assert y0 == pytest.approx(y)
        y = y1
    assert y == pytest.approx(4.8)


def test_misaligned_strips_raise():
    with pytest.raises(ValueError):
        pg.build(nx=NX, dy=0.15, pad_on=True)          # 0.2 m strips don't tile at dy=0.15
    with pytest.raises(ValueError):
        pg.build(nx=NX, dy=DY, pad_on=True, gap_w=0.53)   # gap edge off the column faces


def test_lane_masks_disjoint_and_complete():
    g = pg.build(nx=NX, dy=DY, pad_on=True)
    trench = pg.cols_in(1.35, 1.65, NX, DX)
    gap = np.asarray(g["gap_cols"])
    monitor = pg.monitor_cols(NX, gap, trench)
    allc = np.concatenate([gap, trench, monitor])
    assert len(set(allc.tolist())) == NX               # disjoint
    assert sorted(allc.tolist()) == list(range(NX))    # complete
