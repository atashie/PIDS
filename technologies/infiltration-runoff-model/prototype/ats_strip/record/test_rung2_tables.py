"""rung2_tables.py on made-up input. No real run is read."""
import json
import math
import os

import pytest

import rung2_tables as t2

NM = t2.sp.NM
SITE = dict(Q_L=100.0, dW_L=150.0, dSurf_L=2.0)
END = dict(peak=10.0, t10=0.1, t50=0.3, t90=0.55)


def dump(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    json.dump(obj, open(path, "w"))


def obs(path, cols, n=3):
    """cols: name -> (first, last) in L; written in mol."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    names = list(cols)
    with open(path, "w") as f:
        f.write('# made up\n"time [s]" ' + " ".join(f'"{c}"' for c in names) + "\n")
        for i in range(n):
            f.write(" ".join([str(float(i))] + [repr((cols[c][0] + (cols[c][1] - cols[c][0]) * i / (n - 1)) * NM / 1000.0)
                                               for c in names]) + "\n")


def make(tmp, gap=(-1.0, -2.0), nine=(-9.0, -18.0), bad_ats=(), imbalance=None, capped=(), fill=None):
    """gap: one-unit ATS - in-house Q (fills, control); nine: nine-unit gaps (fills, control), the same on F1 and F2."""
    root = str(tmp)
    cfg = dict(r2=root + "/rung2", ats=root + "/ats", rec=root + "/record",
               nine={k: f"{root}/tool/{k}" for k in ("A1", "ctlF1", "SS2", "D1")})
    for code, control in (("U1", False), ("U2", True)):
        run = cfg["ats"] + "/" + t2.RUNS[code]
        obs(run + "/obs.dat", dict(wc_total=(0.0, 1.0 + control)))
        obs(cfg["ats"] + "/" + t2.PILOTS[code] + "/obs.dat", dict(wc_total=(0.0, 1.0 + control)))
        for mesh in ("F1", "F2"):
            d = t2.inhouse_dir(cfg, mesh, control)
            worst = (imbalance or {}).get((mesh, control), 0.01)
            filled = (fill or {}).get((mesh, control), 40.0 if control else 0.01)      # a control: intake, not a gap
            dump(d + "/summary.json", dict(site=SITE, worst_imbalance_L=dict(domain=0.0, unit=[-worst], fill=[filled])))
            dump(d + "/settings.json", dict(unit_mesh=mesh))
            dump(d + ".cap.json", dict(returncode=0, capped=(mesh, control) in capped, wall_s=50.0))
            site = dict(SITE, Q_L=SITE["Q_L"] + gap[control])
            ok = (code, mesh) not in bad_ats
            dump(t2.read_path(cfg, code, mesh), dict(
                mode="full", run=run, spec=t2.ats_spec(control), cost=dict(wall_s=300.0),
                gates=dict(completed=dict(ok=True), books=dict(ok=ok, imbalance_L=0.001)),
                files={**t2.rt.READER_SHA, "obs.dat": t2.sha(run + "/obs.dat"),
                       "comparator/summary.json": t2.sha(d + "/summary.json")},
                ats=dict(site=site, end=END),
                comparator=dict(dir=os.path.abspath(d), unit_mesh=mesh, site=SITE, end=END),
                differences=dict(site={k: site[k] - SITE[k] for k in SITE}, end={k: 0.0 for k in END})))
    for code, control, comps in (("L1", False, ("A1", "SS2")), ("L2", True, ("ctlF1", "D1"))):
        run = cfg["ats"] + "/" + t2.RUNS[code]
        cols = {f"wc_soil_{k}": (5.0, 5.0 + 10.0 + k) for k in range(9)}
        if not control:
            cols.update({f"wc_fill_{k}": (1.0, 3.0) for k in range(9)})
        obs(run + "/obs.dat", cols)
        for comp in comps:
            unit = [10.0] * 9
            dump(cfg["nine"][comp] + "/summary.json", dict(site=dict(dW_unit_L=unit, dW_L=90.0)))
            ats_dW = sum(10.0 + k + (0.0 if control else 2.0) for k in range(9))
            dump(f"{cfg['rec']}/{t2.RUNS[code]}.vs_{comp}.json", dict(
                files={"obs.dat": t2.sha(run + "/obs.dat"),
                       "comparator/summary.json": t2.sha(cfg["nine"][comp] + "/summary.json")},
                differences=dict(site=dict(Q_L=nine[control], dW_L=ats_dW - 90.0))))
    return cfg


@pytest.mark.parametrize("r, want", [(-0.2, "smaller"), (0.49, "smaller"), (0.5, "same"), (1.0, "same"),
                                     (1.5, "same"), (1.51, "more")])
def test_classes(r, want):
    assert t2.klass(r) == want


def test_figures_and_one_class(tmp_path):
    cfg = make(tmp_path)                        # r = 1 for fills and control; H: (-1 - -2) / ((-9 - -18) / 9) = 1
    text, f = t2.build(cfg)
    for m in ("F1", "F2"):
        assert f[m]["failed"] == []
        assert f[m]["fills"]["Q"] == pytest.approx((99.0, 100.0, -1.0, 0.5))      # mark max(2 % of 100, 0.5) = 2
        assert f[m]["control"]["Q"] == pytest.approx((98.0, 100.0, -2.0, 1.0))
        assert f[m]["H"] == pytest.approx((1.0, 0.0, 1.0, 2.0))                   # H mark: 0.5 L
        assert f[m]["nine_ninth"] == pytest.approx(dict(fills=-1.0, control=-2.0, H=1.0))
    assert f["r"] == pytest.approx(dict(fills=1.0, control=1.0, H=1.0))
    assert "All three: " + t2.CLASS_TEXT["same"] in text
    assert "no single reading" not in text
    assert "last, wettest" in text.split("## r")[1].split("| quantity")[0]        # the caveats stand beside r
    assert text.count("identical to the pilot") == 2


def test_different_classes(tmp_path):
    text, f = t2.build(make(tmp_path, gap=(-0.2, -2.0)))
    assert f["r"]["fills"] == pytest.approx(0.2) and f["r"]["H"] == pytest.approx(1.8)
    assert "no single reading" in text


def test_nine_figures_checked_against_the_plan(tmp_path):
    with pytest.raises(SystemExit, match="plan"):
        t2.build(make(tmp_path), plan_nine=t2.PLAN_NINE)


def test_failed_ats_gate_drops_that_mesh_only(tmp_path):
    text, f = t2.build(make(tmp_path, bad_ats={("U2", "F1")}))
    assert f["F1"]["failed"] and "fills" not in f["F1"] and f["r"] is None
    assert f["F2"]["failed"] == [] and "No comparison" in text


@pytest.mark.parametrize("kw", [dict(imbalance={("F1", False): 0.4}), dict(capped={("F1", True)})])
def test_failed_inhouse_gate(tmp_path, kw):
    text, f = t2.build(make(tmp_path, **kw))
    assert f["F1"]["failed"] and f["r"] is None and f["F2"]["failed"] == []


def test_fill_entry_is_gated_with_fills_only(tmp_path):
    text, f = t2.build(make(tmp_path / "a"))                                      # controls carry 40 L: no failure
    assert f["F1"]["failed"] == [] and "(fill entry 40, not gated)" in text and t2.GATE_NOTE in text
    _, f = t2.build(make(tmp_path / "b", fill={("F1", False): 0.4}))
    assert f["F1"]["failed"] and f["F2"]["failed"] == []
    _, f = t2.build(make(tmp_path / "c", imbalance={("F1", True): 0.4}))          # a control's unit entry is gated
    assert f["F1"]["failed"]


def test_read_of_another_file_stops(tmp_path):
    cfg = make(tmp_path)
    dump(t2.inhouse_dir(cfg, "F1", False) + "/summary.json", dict(site=SITE, worst_imbalance_L=dict(domain=0.0)))
    with pytest.raises(SystemExit, match="summary.json"):
        t2.build(cfg)


def test_post_hoc_per_unit(tmp_path):
    text, f = t2.build(make(tmp_path))
    assert f["per_unit"]["F1"]["fills"] == pytest.approx([2.0 + k for k in range(9)])
    assert f["per_unit"]["F2"]["control"] == pytest.approx([float(k) for k in range(9)])
    assert "Post hoc" in text


def test_never_over_an_older_file(tmp_path):
    cfg = make(tmp_path)
    out = str(tmp_path / "t.md")
    t2.write(out, cfg)
    with pytest.raises(FileExistsError):
        t2.write(out, cfg)


def test_not_reached_time():
    assert t2.row("t90", None, 0.5)[2] is None and math.isinf(t2.row("t90", None, 0.5)[3])
