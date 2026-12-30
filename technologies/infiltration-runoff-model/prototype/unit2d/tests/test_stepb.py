"""Package 1 step B (registration docs/plans/2026-12-29-package1-step-b-registration.md §8): the tests, written before the
code. The tests of addition 1 of the registration (heads reported, level clay stopped, a new run root) were also written
before that code. The stored head-surface run was written from the code of commit 39e274b, before any code change:
python tests/test_stepb.py --write (it refuses to overwrite). The stored settings and summaries of the default runs come from
a checkout of commit 39e274b: this file copied into it, then python tests/test_stepb.py --write-fields."""
import csv
import hashlib
import json
import os
import subprocess
import sys
import tempfile

import numpy as np
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
UNIT2D = os.path.dirname(HERE)
sys.path.insert(0, UNIT2D)
import case  # noqa: E402
import curves as cv  # noqa: E402
import mesh as ms  # noqa: E402
import series_runon  # noqa: E402
import strip9  # noqa: E402
from model import Model  # noqa: E402
from solver import Settings  # noqa: E402

REF = os.path.join(HERE, "stepb_default_reference.npz")
FIELDS = os.path.join(HERE, "stepb_default_fields.json")
VOLATILE = dict(settings=("git", "started", "pid"), summary=("wall_s", "cost", "ended"))     # differ from run to run
LAUNCHER = os.path.join(UNIT2D, "stepb_launch.sh")
SHORT = [("storm", 0.5, 0.012), ("rec", 0.0, 0.008)]
STORM = [["storm", 0.5, 0.6], ["rec", 0.0, 0.3]]
SAND = dict(theta_r=0.017, theta_s=0.34, alpha=18.0, n=5.38, Ks=414.72)     # PNNL-23586 Table 2.4
SUMMARY_KEYS = ("readings", "units", "site", "worst_imbalance_L", "outlet_peak_rate", "accepted", "failed", "outcome",
                "surface_solve")


# ---- defaults unchanged --------------------------------------------------------------------------------------------------
def head_default_run(root):
    d = os.path.join(root, "head")
    strip9.run(d, "clay", [("storm", 0.5, 0.12), ("rec", 0.0, 0.03)], "F0", "inhouse", 5e-4, Settings(), n_units=2,
               kind="test", slope=0.1, sheet_slope=0.1, anchor="last_nine", surface="head")
    out = {f"series_{k}": v for k, v in np.load(os.path.join(d, "series.npz")).items()}
    for name, f in (("end_u", "last_accepted"), ("start_u", "start"), ("storm_u", "state_storm")):
        out[name] = np.load(os.path.join(d, f + ".npz"))["u"]
    s = strip9.load_summary(d)
    out["summary_json"] = np.array(json.dumps({k: s[k] for k in SUMMARY_KEYS}, sort_keys=True))
    return out


def test_the_head_surface_default_is_unchanged_bit_for_bit(tmp_path):
    ref = np.load(REF)
    got = head_default_run(str(tmp_path))
    assert sorted(got) == sorted(ref.files)
    for k in ref.files:
        assert got[k].dtype == ref[k].dtype and got[k].shape == ref[k].shape and got[k].tobytes() == ref[k].tobytes(), k
    assert ref["series_outlet"][-1] > 0.0


def default_fields(root):
    """Every deterministic field of the settings and the summary of one head-surface run and one kinematic run."""
    out = {}
    runs = dict(head=dict(slope=0.1, sheet_slope=0.1, anchor="last_nine", surface="head"), kinematic={})
    for name, kw in runs.items():
        d = os.path.join(root, name)
        strip9.run(d, "clay", [("storm", 0.5, 0.12), ("rec", 0.0, 0.03)], "F0", "inhouse", 5e-4, Settings(), n_units=2,
                   kind="test", **kw)
        for part, drop in VOLATILE.items():
            with open(os.path.join(d, part + ".json")) as f:
                out[f"{name}.{part}"] = {k: v for k, v in json.load(f).items() if k not in drop}
    return out


def test_the_default_settings_and_summaries_are_unchanged(tmp_path):
    with open(FIELDS) as f:
        ref = json.load(f)
    got = default_fields(str(tmp_path))
    assert sorted(got) == sorted(ref)
    for name in ref:
        assert sorted(got[name]) == sorted(ref[name]), name
        for key in ref[name]:
            assert json.dumps(got[name][key], sort_keys=True) == json.dumps(ref[name][key], sort_keys=True), (name, key)


# ---- the sand, the fill input, the anchor --------------------------------------------------------------------------------
def test_the_new_sand():
    assert cv.SAND_1220 == SAND
    c = cv.Curves(cv.SAND_1220, 5e-4)
    p = np.concatenate([np.linspace(-5e-4, 0.0, 200001), np.linspace(-10.0, -5e-4, 2001)])
    for f in (c.S, c.kr):
        assert f(p)[0].max() - 1.0 < 1e-9
        assert np.all(np.diff(f(np.linspace(-10.0, -5e-4, 2001))[0]) >= 0.0)


def test_the_fill_input_changes_fill_cells_only():
    mesh = case.make_mesh("F1")
    old = Model(mesh, "loam", True, "inhouse", 5e-4, surface="head", slope=0.1)
    new = Model(mesh, "loam", True, "inhouse", 5e-4, surface="head", slope=0.1, fill=cv.SAND_1220)
    fill = old.mat == 1
    assert fill.sum() == 192 and np.array_equal(old.mat, new.mat)
    assert np.all(new.phi[fill] == 0.34) and np.array_equal(old.phi[~fill], new.phi[~fill])
    soil = ~fill[old.fa] & ~fill[old.fb]
    assert np.array_equal(old.fT[soil], new.fT[soil]) and np.all(old.fT[~soil] != new.fT[~soil])
    top = old.top_mat == 0
    assert np.array_equal(old.T_top[top], new.T_top[top]) and np.all(old.T_top[~top] != new.T_top[~top])
    p = np.full(mesh.ncell, -0.3)
    s_old, s_new = old.storage(p)[0], new.storage(p)[0]
    assert np.array_equal(s_old[~fill], s_new[~fill]) and np.all(s_old[fill] != s_new[fill])
    assert new.cur[1].Ks == 414.72 and old.cur[1].Ks == 864.0 and new.cur[0].Ks == old.cur[0].Ks
    none = Model(mesh, "loam", False, "inhouse", 5e-4, fill=cv.SAND_1220)
    assert np.all(none.phi == 0.43)


@pytest.mark.parametrize("slope", [0.0, 0.1])
def test_the_middle_anchor(slope):
    assert strip9.anchor_x0("middle", 1) == 4.0 and strip9.anchor_x0("middle", 9) == 0.0
    mesh = case.make_mesh("F1")
    mod = Model(mesh, "loam", True, "inhouse", 5e-4, surface="head", slope=slope, surface_end="closed")
    u = case.initial_state(mod, strip9.anchor_x0("middle", 1), case.Z_WT)
    c = np.sqrt(1.0 - slope * slope)
    table = (u[:mod.nc] + mod.z * c) / c                    # the z at which this cell's column has p = 0
    at = lambda x: float(np.interp(x, mesh.xc, table[:mesh.nx]))                                 # noqa: E731
    assert at(0.5) == pytest.approx(0.35, abs=1e-12)
    assert at(mesh.xc[0]) == pytest.approx(0.35 + (mesh.xc[0] - 0.5) * slope / c, abs=1e-12)
    assert 0.29 < at(mesh.xc[0]) <= 0.35 <= at(mesh.xc[-1]) < 0.41


# ---- the half-step schedule ----------------------------------------------------------------------------------------------
def fake_parent(d, ends, phases=SHORT, outcome="completed"):
    os.makedirs(d)
    with open(os.path.join(d, "steps.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=case.STEP_FIELDS)
        w.writeheader()
        for t, ok in ends:
            w.writerow(dict(t=t, dt=1e-4, ok=ok))
    json.dump(dict(outcome=outcome), open(os.path.join(d, "summary.json"), "w"))
    json.dump(dict(phases=[list(p) for p in phases]), open(os.path.join(d, "settings.json"), "w"))


def test_half_schedule_cuts_each_interval(tmp_path):
    e1, e2 = 0.012, 0.012 + 0.008
    ends = [(1e-4, 1), (2.5e-4, 1), (2.5e-4, 0), (0.005, 1), (0.005 + 4e-10, 1), (e1 - 4e-10, 1), (e1, 1), (0.015, 1),
            (e2, 1)]                                          # one failed try, one close pair, one close to a phase end
    d = str(tmp_path / "p")
    fake_parent(d, ends)
    phases, sha = strip9.half_schedule(d, SHORT)
    assert sha == hashlib.sha256(open(os.path.join(d, "steps.csv"), "rb").read()).hexdigest()
    got = np.cumsum([dur for _n, _r, dur in phases])
    targets = [1e-4, 2.5e-4, 0.005, e1, 0.015, e2]
    prev = [0.0] + targets[:-1]
    want = [v for a, b in zip(prev, targets) for v in (0.5 * (a + b), b)]
    assert len(phases) == 12 and np.allclose(got, want, rtol=0.0, atol=1e-15)
    assert got[7] == e1 and got[-1] == e2                     # the phase ends stay exact
    assert [n for n, _r, _d in phases if n in ("storm", "rec")] == ["storm", "rec"]
    assert phases[7][0] == "storm" and phases[-1][0] == "rec" and len({n for n, _r, _d in phases}) == 12
    assert [r for _n, r, _d in phases] == [0.5] * 8 + [0.0] * 4 and all(dur > 0.0 for _n, _r, dur in phases)
    with pytest.raises(SystemExit):
        strip9.half_schedule(d, [("storm", 0.5, 0.013), ("rec", 0.0, 0.007)])
    fake_parent(str(tmp_path / "q"), ends, outcome="stalled")
    with pytest.raises(SystemExit):
        strip9.half_schedule(str(tmp_path / "q"), SHORT)


def sand_run(d, st=None, steps_from=None, slope=0.1, end="normal", features=True, phases=SHORT, unit="F0"):
    st = st or (Settings(dt_max=0.00125, dt_start=0.00125) if steps_from else Settings())
    return strip9.run(d, "loam", phases, unit, "inhouse", 5e-4, st, n_units=1, kind="test", slope=slope,
                      sheet_slope=slope, anchor="middle", surface="head", surface_end=end, features=features,
                      fill_sand=cv.SAND_1220, steps_from=steps_from)


def ok_ends(d):
    return np.array([float(r["t"]) for r in csv.DictReader(open(os.path.join(d, "steps.csv"))) if r["ok"] == "1"])


def test_an_h1_run_has_each_midpoint_and_target(tmp_path, monkeypatch):
    import stepb_read as sb
    parent, h1 = str(tmp_path / "F1"), str(tmp_path / "H1")
    sand_run(parent)
    t = ok_ends(parent)
    dt = np.diff(np.concatenate([[0.0], t]))
    assert dt.max() > 3.0 * dt.min()                                  # unequal parent steps
    calls, real = [], series_runon.newton

    def once(model, u0, u_old, step, rain, Qin, st, *a):
        calls.append(step)
        if len(calls) == 9:                                           # one forced failed half step
            return False, u0, 20, "forced", "cell", 1.0
        return real(model, u0, u_old, step, rain, Qin, st, *a)
    monkeypatch.setattr(series_runon, "newton", once)
    s = sand_run(h1, steps_from=parent)
    monkeypatch.undo()
    assert s["outcome"] == "completed" and s["failed"] == 1
    got = ok_ends(h1)
    prev = np.concatenate([[0.0], t[:-1]])
    for v in np.concatenate([t, 0.5 * (prev + t)]):
        assert np.abs(got - v).min() <= 1e-9
    assert 0.012 in got and len(got) == 2 * len(t) + 1                # the rain-off time; the failed half became two
    assert sorted(f for f in os.listdir(h1) if f.startswith("state_")) == ["state_rec.npz", "state_storm.npz"]
    assert sorted(s["readings"]) == ["rec", "storm"]
    rec = json.load(open(os.path.join(h1, "settings.json")))["steps_from"]
    assert rec["folder"] == os.path.realpath(parent) and rec["n_phases"] == 2 * len(t)
    assert rec["sha256"] == hashlib.sha256(open(os.path.join(parent, "steps.csv"), "rb").read()).hexdigest()
    sb.check_schedule(parent, h1)
    rows = list(csv.reader(open(os.path.join(h1, "steps.csv"))))
    with open(os.path.join(h1, "steps.csv"), "w", newline="") as f:
        csv.writer(f).writerows(rows[:5] + rows[6:])
    with pytest.raises(SystemExit):
        sb.check_schedule(parent, h1)


def test_what_a_sand_run_records(tmp_path):
    d = str(tmp_path / "s")
    s = sand_run(d)
    st = json.load(open(os.path.join(d, "settings.json")))
    assert st["fill_sand"] == cv.SAND_1220
    assert st["fill_cells"] == np.where(ms.family("F", 0).fill_mask().ravel())[0].tolist()
    ser = np.load(os.path.join(d, "series.npz"))
    assert s["re_max"] == ser["re"].max() and s["re_max"] > 0.0 and s["h_surf_max"] == ser["h_surf"].max() == 0.0  # no pond
    assert strip9.RE_PER_FLUX * 785.0 == pytest.approx(10.0, rel=1e-3)
    end = np.load(os.path.join(d, "state_rec.npz"))
    mod = Model(strip9.StripMesh(case.make_mesh("F0"), 1), "loam", True, "inhouse", 5e-4, surface="head", slope=0.1,
                fill=cv.SAND_1220)
    assert end["bal"].shape == (mod.nc,) and np.abs(end["bal"]).max() > 0.0
    assert abs(float((end["bal"] * mod.V).sum()) + ser["domain_imb"][-1]) < 1e-9      # signed, over every accepted step
    wet = str(tmp_path / "w")                                                        # clay, long enough to pond
    w = strip9.run(wet, "clay", [("storm", 0.5, 0.04), ("rec", 0.0, 0.008)], "F0", "inhouse", 5e-4, Settings(), n_units=1,
                   kind="test", slope=0.1, sheet_slope=0.1, anchor="middle", surface="head", fill_sand=cv.SAND_1220)
    wser = np.load(os.path.join(wet, "series.npz"))
    clay = Model(strip9.StripMesh(case.make_mesh("F0"), 1), "clay", True, "inhouse", 5e-4, surface="head", slope=0.1,
                 fill=cv.SAND_1220)
    assert w["h_surf_max"] == wser["h_surf"].max() > 0.0
    assert wser["h_surf"][-1] == clay.pond_depth(np.load(os.path.join(wet, "last_accepted.npz"))["u"]).max()
    plain = str(tmp_path / "c")
    c = sand_run(plain, features=False, slope=0.0, end="closed")
    cst = json.load(open(os.path.join(plain, "settings.json")))
    assert cst["fill_cells"] == [] and cst["surface_end"] == "closed" and c["re_max"] == 0.0 and c["outlet_L"] == 0.0


def test_the_fill_reynolds_maximum_on_a_dominant_top_face():
    """Water stands on a nearly saturated strip: the largest flux is into the fill's top. Every face is made again here from
    the cell sizes, the conductivities and the heads, without the model's flux terms."""
    sm = strip9.StripMesh(case.make_mesh("F0"), 1)
    mod = Model(sm, "loam", True, "inhouse", 5e-4, surface="head", slope=0.1, fill=cv.SAND_1220)
    p, ps = -0.01, 0.1
    u = np.concatenate([np.full(mod.nc, p), np.full(sm.nx, ps)])
    mod.residual(u, u, 1e-3, 0.0, 0.0, jac=False)
    fill = sm.fill_mask()                                                               # (nz, nx)
    K = np.where(fill, SAND["Ks"], cv.SOILS["loam"]["Ks"])
    kr = np.where(fill, *(float(cv.Curves(m, 5e-4).kr(np.array([p]))[0][0]) for m in (SAND, cv.SOILS["loam"])))
    c = np.sqrt(1.0 - 0.1 ** 2)
    H = p + c * sm.zc[:, None] - 0.1 * sm.xc[None, :]
    hz, hx = 0.5 * sm.dz[:, None] + 0.0 * K, 0.5 * sm.dx[None, :] + 0.0 * K             # half cell sizes
    qz = 0.5 * (kr[1:] + kr[:-1]) * np.abs(H[1:] - H[:-1]) / (hz[1:] / K[1:] + hz[:-1] / K[:-1])
    qx = 0.5 * (kr[:, 1:] + kr[:, :-1]) * np.abs(H[:, 1:] - H[:, :-1]) / (hx[:, 1:] / K[:, 1:] + hx[:, :-1] / K[:, :-1])
    interior = max(qz[fill[1:] | fill[:-1]].max(), qx[fill[:, 1:] | fill[:, :-1]].max())
    into = K[-1] / hz[-1] * ((ps + 3.0 * c - 0.1 * sm.xc) - H[-1])                      # kr = 1 at a ponded surface
    top = float(into[fill[-1]].max())
    assert top > 2.0 * interior > 0.0
    assert strip9.fill_reynolds(mod) == pytest.approx(top / 86400.0 * 1.1e-3 / 1.0e-6, rel=1e-10)


def test_the_cell_balance_is_the_signed_sum_of_each_cell(tmp_path, monkeypatch):
    real, seen = series_runon.integrate_series, dict(signed=0.0, size=0.0)

    def spy(model, u0, legs, source, st, on_accept, *a, **kw):
        def accept(t0, dt, u_old, u, k, *rest):
            R = model.residual(u, u_old, dt, legs[k][1], rest[-1], jac=False)[0][:model.nc] / model.V
            seen["signed"] = seen["signed"] + R
            seen["size"] = seen["size"] + np.abs(R)
            on_accept(t0, dt, u_old, u, k, *rest)
        return real(model, u0, legs, source, st, accept, *a, **kw)
    monkeypatch.setattr(series_runon, "integrate_series", spy)
    d = str(tmp_path / "s")
    sand_run(d)
    bal = np.load(os.path.join(d, "state_rec.npz"))["bal"]
    assert np.array_equal(bal, seen["signed"])
    assert (np.abs(seen["signed"]) < 0.5 * seen["size"]).any()                     # errors of both signs cancel in a cell
    assert not np.allclose(bal, seen["size"], rtol=0.01, atol=0.0)


def test_a_failed_h1_half_under_2e_7_d_stalls(tmp_path, monkeypatch):
    parent, h1, a = str(tmp_path / "F1"), str(tmp_path / "H1"), 0.006
    fake_parent(parent, [(a, 1), (a + 3e-7, 1), (0.012, 1), (0.02, 1)])             # two halves of 1.5e-7 d
    real, small = series_runon.newton, []

    def fail_small(model, u0, u_old, step, *args):
        if step < 2e-7:
            small.append(step)
            return False, u0, 20, "forced", "cell", 1.0
        return real(model, u0, u_old, step, *args)
    monkeypatch.setattr(series_runon, "newton", fail_small)
    s = sand_run(h1, steps_from=parent)
    assert s["outcome"] == "stalled" and small == [pytest.approx(1.5e-7, rel=1e-6)]    # one try under the mark, no other
    assert s["t_end"] == pytest.approx(a, abs=1e-12)
    last = [r for r in csv.DictReader(open(os.path.join(h1, "steps.csv"))) if r["ok"] == "0"][-1]
    assert float(last["t"]) == pytest.approx(a, abs=1e-12) and float(last["dt"]) == pytest.approx(1.5e-7, rel=1e-6)


def test_the_four_f2_cells_of_each_probe_fill_its_f1_cell():
    import stepb_read as sb
    one, two = ms.family("F", 1), ms.family("F", 2)
    where = dict(P1=(0.500, 0.531, 2.688, 2.695), P2=(0.500, 0.531, 2.594, 2.617), P3=(0.313, 0.336, 2.813, 2.844),
                 P4=(0.664, 0.688, 2.813, 2.844), P5=(0.500, 0.531, 1.500, 1.531), P6=(0.938, 0.969, 2.813, 2.844))
    for name, (x0, x1, z0, z1) in where.items():
        (i, j), = sb.probe_cells(name, 1)
        got = (one.xe[i], one.xe[i + 1], one.ze[j], one.ze[j + 1])
        assert np.allclose(got, (x0, x1, z0, z1), rtol=0.0, atol=6e-4), name
        four = sb.probe_cells(name, 2)
        assert len(set(four)) == 4
        assert min(two.xe[a] for a, _b in four) == got[0] and max(two.xe[a + 1] for a, _b in four) == got[1]
        assert min(two.ze[b] for _a, b in four) == got[2] and max(two.ze[b + 1] for _a, b in four) == got[3]
    assert one.fill_mask()[50, 22] and not one.fill_mask()[44, 22]


# ---- the launcher ---------------------------------------------------------------------------------------------------------
def dry(rid):
    r = subprocess.run(["bash", os.path.join(UNIT2D, "stepb_launch.sh"), rid], env=dict(os.environ, DRY="1"),
                       capture_output=True, text=True, check=True)
    lines = r.stdout.split("\n")[:-1]
    return int(lines[0]), lines[1:]


def test_the_run_table_and_the_launcher():
    import stepb_read as sb
    assert sb.SAND == cv.SAND_1220 and len(sb.ORDER) == 24 and sorted(sb.ORDER) == sorted(sb.RUNS)
    assert [r.rsplit("_", 1)[1] for r in sb.ORDER] == (["F1"] * 4 + ["H1"] * 4 + ["F2"] * 4) * 2
    assert all(r.startswith("loam") for r in sb.ORDER[:12]) and all(r.startswith("clay") for r in sb.ORDER[12:])
    assert sb.ORDER[:4] == ["loam_s10_ch_F1", "loam_s10_no_F1", "loam_s0_ch_F1", "loam_s0_no_F1"]
    assert sum(s["cap"] for s in sb.RUNS.values()) == 15.0 * 3600.0 + 1200.0              # 15.3 h
    for rid in sb.ORDER:
        soil, section, ch, kind = rid.split("_")
        cap, cmd = dry(rid)
        want = 600 if (soil, section, kind) == ("clay", "s0", "F1") else 3600 if kind == "F2" else 1800
        assert cap == want == sb.RUNS[rid]["cap"], rid
        opt = lambda name: cmd[cmd.index(name) + 1]                                              # noqa: E731
        assert cmd[1].endswith("strip9.py") and cmd[2].endswith(f"/package1/stepB_round2/{rid}")
        assert opt("--soil") == soil and opt("--unit-mesh") == ("F2" if kind == "F2" else "F1")
        assert opt("--n-units") == "1" and opt("--kind") == "read" and opt("--anchor") == "middle"
        assert float(opt("--slope")) == (0.1 if section == "s10" else 0.0)
        assert opt("--surface-end") == ("normal" if section == "s10" else "closed") and opt("--surface") == "head"
        assert [float(v) for v in cmd[cmd.index("--fill-sand") + 1:][:5]] == [0.017, 0.34, 18.0, 5.38, 414.72]
        assert ("--no-features" in cmd) == (ch == "no")
        if kind == "H1":
            assert opt("--steps-from").endswith(f"/package1/stepB_round2/{soil}_{section}_{ch}_F1")
        else:
            assert "--steps-from" not in cmd
    assert subprocess.run(["bash", os.path.join(UNIT2D, "stepb_launch.sh"), "loam_s10_ch_F3"],
                          env=dict(os.environ, DRY="1"), capture_output=True).returncode != 0


def test_the_launcher_holds_one_lock_to_the_end(tmp_path):
    """The launcher with stand-ins for pmset, git, pgrep and caffeinate on the PATH: no run is started."""
    home, bin_, seen = tmp_path / "home", tmp_path / "bin", tmp_path / "seen"
    bin_.mkdir()
    lock = home / "parflow-runs" / "package1" / "stepB_round2.lock"
    stubs = dict(pmset="echo \"Now drawing from 'AC Power'\"", git="exit 0", pgrep="exit 1",
                 caffeinate=f'[ -d "{lock}" ] && echo held > "{seen}"\nexit 7')
    for name, body in stubs.items():
        (bin_ / name).write_text(f"#!/bin/sh\n{body}\n")
        (bin_ / name).chmod(0o755)
    env = {k: v for k, v in os.environ.items() if k not in ("DRY", "ARIK_OK")}
    env.update(HOME=str(home), PATH=f"{bin_}:{os.environ['PATH']}")

    def launch():
        return subprocess.run(["bash", LAUNCHER, "loam_s10_ch_F1"], env=env, capture_output=True, text=True, timeout=120)
    r = launch()
    assert r.returncode == 7 and seen.read_text() == "held\n" and not lock.exists(), r.stdout + r.stderr
    seen.unlink()
    lock.mkdir()
    r = launch()
    assert r.returncode == 1 and "lock" in r.stdout and lock.is_dir() and not seen.exists(), r.stdout + r.stderr
    lock.rmdir()
    (home / "parflow-runs" / "package1" / "stepB_round2" / "loam_s10_ch_F1").mkdir(parents=True)
    r = launch()
    assert r.returncode == 1 and "exists" in r.stdout and not lock.exists() and not seen.exists(), r.stdout + r.stderr


@pytest.mark.parametrize("rid", ["loam_s10_ch_F1", "loam_s0_no_F1", "clay_s0_ch_H1", "loam_s10_ch_F2"])
def test_the_reader_accepts_what_the_launcher_starts(rid, tmp_path, monkeypatch):
    """The launcher's own arguments through strip9.main: only the storm (made very short) and the kind differ."""
    import stepb_read as sb
    short = [("storm", 0.5, 2e-4), ("rec", 0.0, 1e-4)]
    monkeypatch.setitem(case.STORMS, "long", short)

    def start(r):
        cmd = dry(r)[1][3:]                                  # after python, strip9.py and the run folder
        cmd[cmd.index("--kind") + 1] = "test"
        if "--steps-from" in cmd:
            parent = cmd[cmd.index("--steps-from") + 1].rsplit("/", 1)[1]
            start(parent)
            cmd[cmd.index("--steps-from") + 1] = str(tmp_path / parent)
        strip9.main([str(tmp_path / r)] + cmd)
    start(rid)
    st = json.load(open(tmp_path / rid / "settings.json"))
    assert sb.wrong_settings(st, sb.RUNS[rid]) == ["phases", "kind"]
    assert sb.wrong_settings(dict(st, phases=STORM, kind="read"), sb.RUNS[rid]) == []


# ---- the reader on real short runs -----------------------------------------------------------------------------------------
BOXES = dict(P1=(0.500, 0.531, 2.688, 2.695), P2=(0.500, 0.531, 2.594, 2.617), P3=(0.313, 0.336, 2.813, 2.844),
             P4=(0.664, 0.688, 2.813, 2.844), P5=(0.500, 0.531, 1.500, 1.531), P6=(0.938, 0.969, 2.813, 2.844))


def test_the_reader_reads_real_short_runs(tmp_path, monkeypatch):
    """The launcher's arguments through strip9.main on a very short clay storm, then the reader on the files. Each reading is
    made again here from the states and the model, with cells found by their coordinates, not by the reader's numbers."""
    import stepb_read as sb
    short = [("storm", 0.5, 0.02), ("rec", 0.0, 0.004)]
    monkeypatch.setitem(case.STORMS, "long", short)
    monkeypatch.setattr(sb, "STORM", [list(p) for p in short])
    monkeypatch.setattr(sb, "STATES", (("storm", 0.02, "0.6"), ("rec", 0.02 + 0.004, "0.9")))
    root = str(tmp_path / "r")
    os.makedirs(root)
    ids = ("clay_s10_ch_F1", "clay_s10_no_F1", "clay_s10_ch_H1", "clay_s10_no_H1", "clay_s10_ch_F2")
    for rid in ids:
        cmd = dry(rid)[1][3:]
        cmd[cmd.index("--kind") + 1] = "test"
        if "--steps-from" in cmd:
            cmd[cmd.index("--steps-from") + 1] = os.path.join(root, rid[:-2] + "F1")
        d = os.path.join(root, rid)
        strip9.main([d] + cmd)
        st = json.load(open(os.path.join(d, "settings.json")))
        st["kind"] = "read"
        st["git"]["tree_clean"] = True                               # the tree is not clean while this code is written
        json.dump(st, open(os.path.join(d, "settings.json"), "w"))
        json.dump(dict(cap_s=sb.RUNS[rid]["cap"], wall_s=1.0, capped=False, returncode=0), open(d + ".cap.json", "w"))
    rep = sb.report(root)
    for rid in ids:
        run, d, level = rep["runs"][rid], os.path.join(root, rid), 2 if rid.endswith("F2") else 1
        sm = strip9.StripMesh(case.make_mesh(f"F{level}"), 1)
        mod = Model(sm, "clay", "_ch_" in rid, "inhouse", 5e-4, surface="head", slope=0.1, fill=cv.SAND_1220)
        assert run["passes"], (rid, run["gates"])
        u = {n: np.load(os.path.join(d, f + ".npz"))["u"] for n, f in
             (("start", "start"), ("0.6", "state_storm"), ("0.9", "state_rec"))}
        for label in ("0.6", "0.9"):
            for name, (x0, x1, z0, z1) in BOXES.items():
                inside = (mod.x > x0 - 6e-4) & (mod.x < x1 + 6e-4) & (mod.z > z0 - 6e-4) & (mod.z < z1 + 6e-4)
                assert inside.sum() == (1 if level == 1 else 4)
                want = (u[label][:mod.nc][inside] * mod.V[inside]).sum() / mod.V[inside].sum()
                assert run["values"][f"{name}@{label}"] == pytest.approx(want, rel=1e-12), (rid, name, label)
                if name == "P1":
                    assert np.all(mod.mat[inside] == (1 if "_ch_" in rid else 0))
        for key, label in (("surf06", "0.6"), ("surf09", "0.9")):
            assert run["values"][key] == pytest.approx(1000.0 * (sm.dx * mod.pond_depth(u[label])).sum(), abs=1e-9)
        assert run["values"]["surf06"] > 0.0 and run["values"]["outflow"] > 0.0 and run["values"]["peak"] > 0.0
        pore, ss = mod.storage(u["0.9"][:mod.nc])
        pore0, ss0 = mod.storage(u["start"][:mod.nc])
        assert run["values"]["stored"] == pytest.approx(1000.0 * ((pore + ss).sum() - (pore0 + ss0).sum()), abs=1e-7)
        assert run["values"]["outflow"] == pytest.approx(1000.0 * np.load(os.path.join(d, "series.npz"))["outlet"][-1])
    b = rep["branches"]["clay_s10"]
    assert {r["variant"] for r in b["H1"]} == {"ch", "no", "effect"} and {r["variant"] for r in b["F2"]} == {"ch"}
    assert b["outcome"] == "Not established" and not b["gate_misses"]                 # a storm too short to decide
    head = rep["runs"]["clay_s10_ch_F1"]["head"]
    ok, why = sb.may(root, "clay_s10_no_F2", head)
    assert not ok and "F1 to H1" in why


# ---- the reader on made-up files -------------------------------------------------------------------------------------------
CH = dict(outflow=80.0, stored=170.0, surf06=20.0, surf09=5.0, peak=300.0)
NO = dict(outflow=100.0, stored=150.0, surf06=30.0, surf09=10.0, peak=400.0)


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def fake(root, rid, wall=100.0, capped=False, head_id="a" * 40, knee=0.3, probes=None, bal=None, cut=0, drop_step=None,
         change=None, **values):
    """A made-up run folder with known readings: outflow from `knee`, half at 0.6 d, all at 0.9 d."""
    soil, section, ch, kind = rid.split("_")
    v = dict(CH if ch == "ch" else NO, **values)
    if section == "s0":
        v.update(outflow=0.0, peak=0.0)
    level = 2 if kind == "F2" else 1
    sm = strip9.StripMesh(case.make_mesh(f"F{level}"), 1)
    d = os.path.join(root, rid)
    os.makedirs(d)
    slope = 0.1 if section == "s10" else 0.0
    st = Settings(dt_max=0.00125, dt_start=0.00125) if kind == "H1" else Settings()
    settings = dict(soil=soil, unit_mesh=f"F{level}", n_units=1, mesh=f"STRIP1xF{level}", nx=sm.nx, nz=sm.nz, cells=sm.ncell,
                    unknowns=sm.ncell + sm.nx, mode="inhouse", eps=5e-4, krmean="arithmetic", delta=5e-4 / 50.0,
                    solver=st.asdict(), phases=STORM, slope=slope, sheet_slope=slope, anchor="middle", x0=4.0, z_table=0.35,
                    open_end_H=None, features=ch == "ch", kind="read", surface="head", g0=1e-4,
                    surface_end="normal" if section == "s10" else "closed", fill_sand=dict(SAND),
                    fill_cells=np.where(sm.fill_mask().ravel())[0].tolist() if ch == "ch" else [],
                    git=dict(head=head_id, tree_clean=True, tree_status=[],
                             files=[dict(path="x", tracked=True, dirty=False, blob="0")]))
    times = [knee, 0.6, 0.9]
    if kind == "H1":
        parent = os.path.join(root, rid[:-2] + "F1")
        times = [0.15, 0.3, 0.45, 0.6, 0.75, 0.9]
        settings["steps_from"] = dict(folder=os.path.realpath(parent), sha256=sha(os.path.join(parent, "steps.csv")),
                                      n_phases=6)
    settings.update(change or {})
    json.dump(settings, open(os.path.join(d, "settings.json"), "w"))
    t = np.array(times)
    out = v["outflow"] / 1000.0 * np.interp(t, [knee, 0.6, 0.9], [0.0, 0.5, 1.0])
    pond = np.array([[np.interp(x, [0.0, knee, 0.6, 0.9], [0.0, 0.0, v["surf06"], v["surf09"]]) / 1000.0] for x in t])
    np.savez(os.path.join(d, "series.npz"), t=t, dt=np.diff(np.concatenate([[0.0], t])), outlet=out, pond=pond)
    with open(os.path.join(d, "steps.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=case.STEP_FIELDS)
        w.writeheader()
        for a, b in zip([0.0] + times[:-1], times):
            if b != drop_step:
                w.writerow(dict(t=b, dt=b - a, ok=1))
    u = np.full(sm.ncell + sm.nx, -0.5)
    for name, p in (probes or {}).items():
        for i, j in probe_places(name, level):
            u[j * sm.nx + i] = p
    b = np.zeros(sm.ncell)
    for name, value in (bal or {}).items():
        for i, j in probe_places(name, level):
            b[j * sm.nx + i] = value
    np.savez(os.path.join(d, "start.npz"), u=u)
    for name, at in (("storm", 0.6), ("rec", 0.9)):
        np.savez(os.path.join(d, f"state_{name}.npz"), u=u[:len(u) - cut], t=at, bal=b)
    zero = [0.0]
    json.dump(dict(outcome="completed", t_end=0.9, wall_s=wall, accepted=len(times), failed=0, failed_by_reason={},
                   site=dict(Q_L=v["outflow"], dW_L=v["stored"]), outlet_peak_rate=v["peak"] / 1000.0,
                   worst_imbalance_L=dict(domain=1e-4, unit=[1e-4], fill=[1e-5]), re_max=0.5, h_surf_max=0.01,
                   surface_solve=dict(at_aim=1),
                   readings=dict(rec=dict(C=[1.0], Xwall_out=zero, Xwall_in=zero, Xbase_out=zero, Xbase_in=zero))),
              open(os.path.join(d, "summary.json"), "w"))
    cap_s = {"F1": 600 if (soil, section) == ("clay", "s0") else 1800, "H1": 1800, "F2": 3600}[kind]
    cap = dict(cap_s=cap_s, wall_s=wall, capped=capped, returncode=-9 if capped else 0)
    json.dump(cap, open(d + ".cap.json", "w"))


def probe_places(name, level):
    i, j = dict(P1=(22, 50), P2=(22, 44), P3=(12, 57), P4=(31, 57), P5=(22, 9), P6=(40, 57))[name]
    return [(i, j)] if level == 1 else [(2 * i + a, 2 * j + b) for a in (0, 1) for b in (0, 1)]


def branch(root, soil="loam", section="s10", kinds=("F1", "H1", "F2"), **changes):
    """The branch's runs; changes: {"ch_F2": {...}, "F2": {...}, "all": {...}}."""
    for kind in kinds:
        for ch in ("ch", "no"):
            kw = {}
            for key in ("all", kind, ch, f"{ch}_{kind}"):
                kw.update(changes.get(key, {}))
            fake(root, f"{soil}_{section}_{ch}_{kind}", **kw)


def outcome(tmp_path, name, **kw):
    import stepb_read as sb
    root = str(tmp_path / name)
    os.makedirs(root)
    branch(root, **kw)
    return sb.report(root)["branches"][f"{kw.get('soil', 'loam')}_{kw.get('section', 's10')}"]


def row(b, pair, variant, name):
    r, = [r for r in b[pair] if r["variant"] == variant and r["name"] == name]
    return r


def test_the_reader_gives_known_values(tmp_path):
    b = outcome(tmp_path, "a")
    assert b["outcome"] == "Passes step B at F1" and not b["misses"]
    r = row(b, "F2", "ch", "outflow")
    assert (r["c"], r["f"], r["mark"]) == (80.0, 80.0, pytest.approx(1.6)) and r["holds"] and r["required"]
    assert row(b, "H1", "ch", "outflow")["mark"] == pytest.approx(0.4)
    assert row(b, "F2", "no", "surf06")["c"] == pytest.approx(30.0) and row(b, "F2", "no", "surf09")["f"] == pytest.approx(10.0)
    assert row(b, "F2", "ch", "surf09")["mark"] == 0.5                                        # the floor
    assert row(b, "F2", "ch", "peak")["mark"] == 15.0 and row(b, "H1", "ch", "peak")["mark"] == 3.75
    assert row(b, "F2", "ch", "t10")["f"] == pytest.approx(0.36) and row(b, "F2", "ch", "t50")["c"] == pytest.approx(0.6)
    assert row(b, "H1", "ch", "t90")["f"] == pytest.approx(0.84) and row(b, "H1", "ch", "t90")["mark"] == 0.00125
    h = row(b, "F2", "ch", "P3@0.6")
    assert h["c"] == -0.5 and h["mark"] == 0.005 and not h["tested"] and not h["required"]
    assert row(b, "F2", "ch", "outflow")["tested"] and row(b, "F2", "no", "surf09")["tested"]
    e = row(b, "F2", "effect", "outflow")
    assert (e["c"], e["f"]) == (-20.0, -20.0) and e["mark"] == 0.5 and e["required"]
    assert row(b, "F2", "effect", "surf06")["c"] == pytest.approx(-10.0) and row(b, "F2", "effect", "peak")["c"] == -100.0
    level = outcome(tmp_path, "b", section="s0")
    names = {(r["variant"], r["name"]) for r in level["F2"]}
    assert not any(n in ("outflow", "peak", "t10") for _v, n in names)
    assert {n for v, n in names if v == "effect"} == {"stored", "surf06"}
    req = {(r["variant"], r["name"]) for r in level["F2"] if r["required"]}
    assert ("no", "surf06") in req and ("ch", "surf06") not in req and ("effect", "surf06") in req
    assert ("effect", "stored") not in req and ("ch", "stored") in req and not any("@" in n for _v, n in req)
    assert level["outcome"] == "Passes step B at F1"


def test_the_marks_and_the_outcome_words(tmp_path):
    b = outcome(tmp_path, "f2", ch_F2=dict(outflow=82.4))
    assert b["outcome"] == "Fails at F1" and not row(b, "F2", "ch", "outflow")["holds"]
    assert not row(b, "F2", "effect", "outflow")["holds"] and any("F2 ch outflow" in m for m in b["misses"])
    assert outcome(tmp_path, "h1", ch_H1=dict(outflow=80.5))["outcome"] == "Not established"
    small = outcome(tmp_path, "sm", ch=dict(outflow=1.0), no=dict(outflow=1.5))
    r = row(small, "F2", "ch", "outflow")
    assert not r["decided"] and r["holds"] is None and small["outcome"] == "Not established" and small["not_decided"]
    assert not row(small, "F2", "ch", "t50")["decided"] and not row(small, "F2", "effect", "outflow")["decided"]
    assert outcome(tmp_path, "rate", all=dict(peak=15.0))["outcome"] == "Not established"
    assert outcome(tmp_path, "cap", ch_F2=dict(capped=True))["outcome"] == "Not established"
    assert outcome(tmp_path, "open", kinds=("F1", "H1"))["outcome"].startswith("open")
    early = outcome(tmp_path, "early", kinds=("F1", "H1"), ch_H1=dict(outflow=80.5))
    assert early["outcome"] == "Not established"                                    # before "open": its F2 runs are skipped
    late = outcome(tmp_path, "late", F2=dict(knee=0.33))
    assert late["outcome"] == "Fails at F1" and row(late, "F2", "ch", "t10")["c"] == pytest.approx(0.36)
    assert row(late, "F2", "ch", "t10")["f"] == pytest.approx(0.384)
    never = outcome(tmp_path, "never", ch_F1=dict(outflow=70.0), ch_H1=dict(outflow=70.0))
    assert row(never, "F2", "ch", "t90")["c"] is None and not row(never, "F2", "ch", "t90")["holds"]


def test_heads_are_reported_and_do_not_decide(tmp_path):
    b = outcome(tmp_path, "p", ch_F2=dict(probes=dict(P3=-0.506), bal=dict(P3=1e-3)))
    r = row(b, "F2", "ch", "P3@0.6")
    assert r["f"] == pytest.approx(-0.506) and not r["holds"] and not r["tested"] and not r["required"]
    assert r["screen_f"] > 0.00125 and r["screen_c"] == 0.0 and r["note"] == "convergence not excluded"
    assert b["outcome"] == "Passes step B at F1" and not b["misses"] and not b["not_decided"]
    got = b["heads_over_mark"]
    assert [(h["pair"], h["variant"], h["name"]) for h in got] == [("F2", "ch", "P3@0.6"), ("F2", "ch", "P3@0.9")]
    assert got[0]["f_minus_c_mm"] == pytest.approx(-6.0) and got[0]["mark_mm"] == pytest.approx(5.0)
    assert got[0]["note"] == "convergence not excluded"
    assert b["largest_head_difference_mm"] == dict(H1=0.0, F2=pytest.approx(6.0))
    c = cv.Curves(cv.LOAM, 5e-4)
    S, dS = (float(v[0]) for v in c.S(np.array([-0.506])))
    assert r["screen_f"] == pytest.approx(1e-3 / (0.43 * dS), rel=1e-12)          # the slope of theta_s S only
    q = outcome(tmp_path, "q", ch_F2=dict(probes=dict(P1=-0.506)))
    assert "note" not in row(q, "F2", "ch", "P1@0.9") and q["outcome"] == "Passes step B at F1"
    assert "note" not in q["heads_over_mark"][0]
    s = outcome(tmp_path, "s", ch_F2=dict(probes=dict(P5=0.2), bal=dict(P5=1.0)), ch_F1=dict(probes=dict(P5=0.2)),
                ch_H1=dict(probes=dict(P5=0.2)))
    assert row(s, "F2", "ch", "P5@0.6")["screen_f"] is None and not s["heads_over_mark"]
    t = outcome(tmp_path, "t", ch_H1=dict(probes=dict(P6=-0.5013)))
    assert t["outcome"] == "Passes step B at F1" and [h["pair"] for h in t["heads_over_mark"]] == ["H1", "H1"]
    assert t["heads_over_mark"][0]["mark_mm"] == pytest.approx(1.25)
    both = outcome(tmp_path, "both", ch_F2=dict(outflow=82.4, probes=dict(P3=-0.506)))
    assert both["outcome"] == "Fails at F1" and not any("@" in m for m in both["misses"])


def test_a_head_difference_holds_no_f2_run_back(tmp_path):
    import stepb_read as sb
    root = make(tmp_path, "h", (("F1", "H1"), ("s10",), dict(ch_H1=dict(probes=dict(P6=-0.6)))),
                (("F1", "H1"), ("s0",), {}))
    assert sb.may(root, "loam_s10_ch_F2", "a" * 40)[0]


def test_level_clay_is_stopped_and_holds_no_run_back(tmp_path):
    import stepb_read as sb
    assert list(sb.STOPPED) == ["clay_s0"]
    head = "a" * 40
    root = make(tmp_path, "r", (("F1", "H1", "F2"), BOTH, {}))
    ok, why = sb.may(root, "clay_s0_ch_F1", head)
    assert not ok and "stopped" in why
    assert sb.may(root, "clay_s10_ch_F1", head)[0]
    branch(root, soil="clay", kinds=("F1",))
    assert sb.may(root, "clay_s10_ch_H1", head)[0]                       # there is no level clay F1 run
    branch(root, soil="clay", kinds=("H1",))
    assert sb.may(root, "clay_s10_ch_F2", head)[0]
    b = sb.report(root)["branches"]["clay_s0"]
    assert b["outcome"] == "stopped" and "Fails at F1" in b["note"] and "Arik" in b["note"]
    old = make(tmp_path, "old", (("F1", "H1", "F2"), ("s0",), dict(soil="clay")))
    assert sb.report(old)["branches"]["clay_s0"]["outcome"] == "stopped"   # also with its round 1 runs in the root


@pytest.mark.parametrize("change", [
    dict(ch_F2=dict(change=dict(fill_sand=dict(SAND, n=5.0)))),
    dict(ch_F1=dict(change=dict(fill_cells=[1, 2]))),
    dict(no_F1=dict(change=dict(surface_end="closed"))),
    dict(no_F2=dict(change=dict(open_end_H=0.3))),
    dict(ch_F1=dict(change=dict(z_table=0.4))),
    dict(ch_F2=dict(change=dict(solver=Settings(tol=1e-7).asdict()))),
    dict(no_F2=dict(head_id="b" * 40)),
    dict(ch_F1=dict(change=dict(git=dict(head="a" * 40, tree_clean=False, tree_status=["?? y"], files=[])))),
    dict(ch_F2=dict(cut=200)),
    dict(ch_H1=dict(drop_step=0.45)),
])
def test_the_reader_stops(tmp_path, change):
    with pytest.raises(SystemExit):
        outcome(tmp_path, "x", **change)


def test_the_reader_stops_on_an_incomplete_folder(tmp_path):
    import stepb_read as sb
    root = str(tmp_path / "r")
    os.makedirs(root)
    branch(root)
    assert sb.report(root)["branches"]["loam_s10"]["outcome"] == "Passes step B at F1"
    os.remove(os.path.join(root, "loam_s10_no_F2", "state_rec.npz"))
    with pytest.raises(SystemExit):
        sb.report(root)


def make(tmp_path, name, *parts):
    """A root with made-up runs; each part is (kinds, sections, changes) for branch()."""
    root = str(tmp_path / name)
    os.makedirs(root)
    for kinds, sections, changes in parts:
        for section in sections:
            branch(root, section=section, kinds=kinds, **changes)
    return root


BOTH = ("s10", "s0")


def test_what_may_start(tmp_path):
    import stepb_read as sb
    head = "a" * 40
    empty = make(tmp_path, "e")
    assert sb.may(empty, "loam_s10_ch_F1", head)[0] and sb.may(empty, "loam_s0_ch_F1", head)[0]
    assert not sb.may(empty, "loam_s10_no_F1", head)[0] and not sb.may(empty, "loam_s10_ch_H1", head)[0]
    ok, why = sb.may(empty, "clay_s10_ch_F1", head)                            # clay comes after every loam group
    assert not ok and "earlier group" in why
    one = make(tmp_path, "one", (("F1",), ("s10",), {}))
    ok, why = sb.may(one, "loam_s10_ch_H1", head)                              # the level F1 runs come before any H1
    assert not ok and "loam_s0_ch_F1" in why
    f1 = make(tmp_path, "f1", (("F1",), BOTH, {}))
    assert sb.may(f1, "loam_s10_ch_H1", head)[0] and sb.may(f1, "loam_s0_ch_H1", head)[0]
    assert not sb.may(f1, "loam_s10_ch_F2", head)[0]                           # its H1 runs are not done
    assert not sb.may(f1, "loam_s10_ch_H1", "b" * 40)[0]                       # another code than the done runs
    h1 = make(tmp_path, "h1", (("F1", "H1"), BOTH, {}))
    assert sb.may(h1, "loam_s10_ch_F2", head)[0] and not sb.may(h1, "clay_s10_ch_F1", head)[0]
    full = make(tmp_path, "full", (("F1", "H1", "F2"), BOTH, {}))
    assert sb.may(full, "clay_s10_ch_F1", head)[0]
    assert not sb.may(full, "clay_s10_ch_H1", head)[0]
    assert sb.projected(h1, "loam_s10_ch_F2") == 600.0 and sb.projected(h1, "loam_s10_ch_H1") == 200.0
    ratio = make(tmp_path, "t", (("F1", "H1"), ("s10",), dict(ch_H1=dict(wall=350.0))))
    assert sb.projected(ratio, "loam_s10_no_H1") == 350.0                      # the larger measured ratio
    assert sb.projected(ratio, "loam_s10_ch_F1") is None
    assert not sb.may(ratio, "loam_s10_ch_F1", head)[0]                        # it is there already


def test_the_groups_move_past_the_registered_skips(tmp_path):
    import stepb_read as sb
    head = "a" * 40
    miss = make(tmp_path, "m", (("F1", "H1"), ("s10",), dict(ch_H1=dict(outflow=80.5))), (("F1", "H1"), ("s0",), {}))
    ok, why = sb.may(miss, "loam_s10_ch_F2", head)
    assert not ok and "F1 to H1" in why
    assert sb.may(miss, "loam_s0_ch_F2", head)[0] and not sb.may(miss, "clay_s10_ch_F1", head)[0]
    branch(miss, section="s0", kinds=("F2",))
    assert sb.may(miss, "clay_s10_ch_F1", head)[0]                             # the 10 % F2 runs are skipped
    gate = make(tmp_path, "g", (("F1",), ("s0",), {}))
    fake(gate, "loam_s10_ch_F1", capped=True)
    for rid in ("loam_s10_no_F1", "loam_s10_ch_H1", "loam_s10_no_H1"):
        assert not sb.may(gate, rid, head)[0], rid
    assert sb.may(gate, "loam_s0_ch_H1", head)[0]                              # past the skipped 10 % run without fill
    slow = make(tmp_path, "s", (("F1",), ("s10",), dict(all=dict(wall=1000.0))), (("F1",), ("s0",), {}))
    ok, why = sb.may(slow, "loam_s10_ch_H1", head)                             # 2 x 1,000 s is over 1,800 s
    assert not ok and "projected" in why
    assert sb.may(slow, "loam_s10_ch_H1", head, ok_id="loam_s10_ch_H1")[0]
    assert not sb.may(slow, "loam_s10_no_H1", head, ok_id="loam_s10_ch_H1")[0]
    assert sb.may(slow, "loam_s0_ch_H1", head)[0]
    branch(slow, section="s0", kinds=("H1", "F2"))
    assert sb.may(slow, "clay_s10_ch_F1", head)[0]                             # the held 10 % runs are with Arik


# ---- times, missing readings, incomplete starts, elapsed time ----------------------------------------------------------
def edit_json(path, change):
    with open(path) as f:
        doc = json.load(f)
    change(doc)
    with open(path, "w") as f:
        json.dump(doc, f)


def edit_npz(path, drop=(), **changes):
    arrays = dict(np.load(path))
    for k in drop:
        del arrays[k]
    arrays.update(changes)
    np.savez(path, **arrays)


def edit_times(path, change):
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    change(rows)
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=case.STEP_FIELDS)
        w.writeheader()
        w.writerows(rows)


def all_nan(rows):
    for r in rows:
        r["t"] = "nan"


def swapped(rows):
    rows[1], rows[2] = rows[2], rows[1]


BAD_TIMES = dict(
    h1_nan=lambda d: edit_times(os.path.join(d, "steps.csv"), all_nan),
    h1_order=lambda d: edit_times(os.path.join(d, "steps.csv"), swapped),
    state_nan=lambda d: edit_npz(os.path.join(d, "state_storm.npz"), t=float("nan")),
    end_nan=lambda d: edit_json(os.path.join(d, "summary.json"), lambda s: s.update(t_end=float("nan"))),
    end_gone=lambda d: edit_json(os.path.join(d, "summary.json"), lambda s: s.pop("t_end")),
    series_nan=lambda d: edit_npz(os.path.join(d, "series.npz"), t=np.array([0.15, np.nan, 0.45, 0.6, 0.75, 0.9])))


@pytest.mark.parametrize("name", sorted(BAD_TIMES))
def test_the_reader_stops_on_times_that_are_not_finite_and_increasing(tmp_path, name):
    import stepb_read as sb
    root = make(tmp_path, "r", (("F1", "H1", "F2"), ("s10",), {}))
    assert sb.report(root)["branches"]["loam_s10"]["outcome"] == "Passes step B at F1"
    BAD_TIMES[name](os.path.join(root, "loam_s10_ch_H1"))
    with pytest.raises(SystemExit, match="finite|t_end"):
        sb.report(root)


def summary_of(d, change):
    edit_json(os.path.join(d, "summary.json"), change)


MISSING = dict(
    stored=(lambda d: summary_of(d, lambda s: s["site"].pop("dW_L")), "finite"),
    outflow=(lambda d: summary_of(d, lambda s: s.pop("site")), "finite"),
    peak=(lambda d: summary_of(d, lambda s: s.pop("outlet_peak_rate")), "finite"),
    pond=(lambda d: edit_npz(os.path.join(d, "series.npz"), drop=("pond",)), "finite"),
    outlet=(lambda d: edit_npz(os.path.join(d, "series.npz"), drop=("outlet",)), "finite"),
    outlet_nan=(lambda d: edit_npz(os.path.join(d, "series.npz"), outlet=np.array([0.0, np.nan, 0.08])), "finite"),
    head_nan=(lambda d: edit_npz(os.path.join(d, "state_rec.npz"), u=np.full_like(
        np.load(os.path.join(d, "state_rec.npz"))["u"], np.nan)), "finite"),
    reynolds=(lambda d: summary_of(d, lambda s: s.pop("re_max")), "reynolds"),
    balance=(lambda d: summary_of(d, lambda s: s.pop("worst_imbalance_L")), "balance"))


@pytest.mark.parametrize("name", sorted(MISSING))
def test_a_missing_reading_is_a_failed_gate(tmp_path, name):
    import stepb_read as sb
    spoil, gate = MISSING[name]
    root = make(tmp_path, "r", (("F1", "H1", "F2"), ("s10",), {}))
    spoil(os.path.join(root, "loam_s10_ch_F2"))
    out = str(tmp_path / "report.json")
    sb.main(["report", root, out])
    with open(out) as f:
        text = f.read()
    assert "NaN" not in text
    b = json.loads(text)["branches"]["loam_s10"]
    assert b["gate_misses"] == {"loam_s10_ch_F2": [gate]} and b["outcome"] == "Not established"
    assert not b["misses"]                                                     # nothing missing counts as a numeric miss
    if name == "stored":
        assert row(b, "F2", "ch", "stored")["holds"] is None and "F2 ch stored" in b["not_decided"]
        assert row(b, "F2", "effect", "stored")["holds"] is None
    if name in ("outflow", "outlet", "outlet_nan"):
        assert row(b, "F2", "ch", "t50")["holds"] is None and "F2 ch t50" in b["not_decided"]


def test_a_missing_reported_item_does_not_stop_the_report(tmp_path):
    import stepb_read as sb
    root = make(tmp_path, "r", (("F1", "H1", "F2"), ("s10",), {}))
    d = os.path.join(root, "loam_s10_ch_F2")
    summary_of(d, lambda s: [s.pop(k) for k in ("readings", "h_surf_max", "surface_solve", "failed", "failed_by_reason")])
    edit_npz(os.path.join(d, "series.npz"), drop=("dt",))
    rep = sb.report(root)
    assert rep["branches"]["loam_s10"]["outcome"] == "Passes step B at F1"
    got = rep["runs"]["loam_s10_ch_F2"]["reported"]
    assert got["fill_intake_L"] is None and got["step_d"] is None and got["h_surf_max_m"] is None


def test_a_start_without_a_cap_record_is_started_incomplete(tmp_path):
    import stepb_read as sb
    root = make(tmp_path, "r", (("F1",), ("s10",), {}))
    d = os.path.join(root, "loam_s10_no_F1")
    for f in (d + ".cap.json", os.path.join(d, "summary.json"), os.path.join(d, "series.npz")):
        os.remove(f)
    open(os.path.join(root, "loam_s0_ch_F1.log"), "w").close()                 # a log only
    with open(os.path.join(root, "loam_s0_no_F1.cap.json"), "w") as f:
        f.write('{"cap_s": 1800, "wall')                                       # a record cut off
    rep = sb.report(root)
    for rid in ("loam_s10_no_F1", "loam_s0_ch_F1", "loam_s0_no_F1"):
        run = rep["runs"][rid]
        assert run["outcome"] == "started, incomplete" and not run["passes"] and not run["gates"]["completed"], rid
        assert run["wall_s"] is None and run["values"] is None
    assert rep["runs"]["loam_s10_no_F1"]["head"] == "a" * 40 and rep["runs"]["loam_s0_ch_F1"]["head"] is None
    b = rep["branches"]["loam_s0"]
    assert b["outcome"] == "Not established" and "loam_s0_ch_F1" not in b["not_run"]
    assert rep["ledger"]["starts"] == 4 and len(rep["ledger"]["without_record"]) == 3
    edit_json(os.path.join(d, "settings.json"), lambda s: s.update(z_table=0.4))
    with pytest.raises(SystemExit):
        sb.report(root)                                                        # wrong settings still stop the reader


def test_a_failed_start_without_settings_blocks_no_other_branch(tmp_path):
    import stepb_read as sb
    root = make(tmp_path, "r")
    open(os.path.join(root, "loam_s10_ch_F1.log"), "w").close()
    with open(os.path.join(root, "loam_s10_ch_F1.cap.json"), "w") as f:
        json.dump(dict(cap_s=1800, wall_s=2.0, capped=False, returncode=1), f)
    head = "a" * 40
    assert sb.may(root, "loam_s0_ch_F1", head)[0]
    ok, why = sb.may(root, "loam_s10_no_F1", head)
    assert not ok and "gate" in why
    fake(root, "loam_s0_ch_F1")
    assert sb.may(root, "loam_s0_no_F1", head)[0] and not sb.may(root, "loam_s0_no_F1", "b" * 40)[0]


@pytest.mark.parametrize("wall,ok", [(1800.0, True), (1800.5, False), (-1.0, False), (float("nan"), False), (None, False)])
def test_the_elapsed_time_is_finite_and_within_the_cap(tmp_path, wall, ok):
    import stepb_read as sb
    root = make(tmp_path, "r", (("F1",), ("s10",), {}))
    edit_json(os.path.join(root, "loam_s10_ch_F1.cap.json"),
              lambda c: c.pop("wall_s") if wall is None else c.update(wall_s=wall))
    rep = sb.report(root)
    assert rep["runs"]["loam_s10_ch_F1"]["gates"]["completed"] is ok
    assert "NaN" not in json.dumps(rep)
    sb.main(["project", root])                                                 # it does not stop on such a record


def test_an_open_branch_is_marked_as_interim(tmp_path, capsys):
    import stepb_read as sb
    root = make(tmp_path, "r", (("F1", "H1"), ("s10",), {}))
    sb.main(["report", root, str(tmp_path / "out.json")])
    printed = capsys.readouterr().out
    b = sb.report(root)["branches"]
    for name in ("loam_s10", "loam_s0", "clay_s10"):
        assert b[name]["outcome"].startswith("open") and "interim" in b[name]["note"] and "Not established" in b[name]["note"]
    assert b["clay_s0"]["outcome"] == "stopped" and printed.count("interim") == 3
    assert "reported only" in printed
    full = make(tmp_path, "f", (("F1", "H1", "F2"), ("s10",), {}))
    assert "note" not in sb.report(full)["branches"]["loam_s10"]


def test_the_ledger(tmp_path):
    import stepb_read as sb
    root = str(tmp_path / "r")
    os.makedirs(root)
    branch(root, kinds=("F1",), all=dict(wall=1800.0))
    open(os.path.join(root, "loam_s10_ch_H1.log"), "w").close()                          # a start without a record
    assert sb.ledger(root) == dict(starts=3, run_hours=1.0, without_record=["loam_s10_ch_H1"])


if __name__ == "__main__":
    if sys.argv[1:] not in (["--write"], ["--write-fields"]):
        raise SystemExit(__doc__)
    path = REF if sys.argv[1] == "--write" else FIELDS
    if os.path.exists(path):
        raise SystemExit(f"{path} exists and is not rewritten")
    with tempfile.TemporaryDirectory() as root:
        if path == REF:
            np.savez_compressed(REF, **head_default_run(root))
        else:
            fields = default_fields(root)
            with open(FIELDS, "x") as f:
                json.dump(fields, f, indent=1, sort_keys=True, allow_nan=False)
    print(path)
