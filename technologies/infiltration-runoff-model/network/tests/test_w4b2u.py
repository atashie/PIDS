"""W4b-2u (prereg docs/plans/2026-11-12-W4b-2u-coupling-interval-prereg.md, amended §9, §8-1): the schedules and the parent-based
controls (U1); M44 in the coupler and the host (U2); M45, the host's restarts inside a chunk, with its rows, carries, atomicity and
restore (U3, §9-3, §8-1); stage A's chains (U4); the records and the call gate (U5); gate I (U6, §9-4); D for fine chunks and pieces
(U7, §9-5); the clock per arm (U8); the dense part (U9, §9-8); the comparisons, the envelope, the dominance and the trend (U10, §9-7,
§9-9, §9-10); the boundary diagnostic and R_h's piece identities (U11, §9-11); the decision layers (U12, §9-13); the order (U13); the
power, `main` and the binding (U14, §9-16); the predictions (U15, §9-14); the deadlines (U16); stage N's comparison (U17).

Synthetic inputs, a fake native run, the W4b-2t mock coupler and synthetic archives; read-only integration on the landed archives
(H32', stage A). No ParFlow. Written before the code: a test of new behavior fails before it; a test of correct imported behavior can
pass at once (named in the test commit)."""
import copy
import json
import os
import sys

import numpy as np
import pytest

import test_w4b2i as I
from test_w4b_extensions import _ladder                                  # noqa: E402

quiet = lambda *a, **k: None
SRC_K = os.path.expanduser("~/parflow-runs/w4b2k")
SRC_Y = os.path.expanduser("~/parflow-runs/w4b2y")
SRC_Z = os.path.expanduser("~/parflow-runs/w4b2z")
ARCH = os.path.isdir(os.path.join(SRC_K, "H32p")) and os.path.exists(os.path.join(SRC_Y, "W4b2y_A.json"))
UNITS = lambda x: int(round(float(x) / 1e-6))                            # noqa: E731
# F2-F4 as literals (the registration's tables; never from the functions under test)
KFO_UNITS = [3472] * 62 + [1736] + [3472] * 5 + [1736] + [3472] * 4 + [4066, 20833, 16767, 20833, 20833, 20833, 20833]
STEPS = dict(Cid=2723, H=3090, Rh=3090, Q=3485, QK=6126, QT=3485)
RETRIES = dict(Cid=[(76, 76, 1)], H=[(130, 65, 1), (142, 71, 1), (144, 72, 1), (153, 76, 2)], Rh=[(130, 65, 1), (142, 71, 1), (144, 72, 1), (153, 76, 2)],
               Q=[(276, 69, 2), (299, 74, 2), (307, 76, 2), (315, 78, 2)], QK=[(274, 68, 1), (277, 69, 1)],
               QT=[(276, 69, 2), (299, 74, 2), (307, 76, 2), (315, 78, 2)])
SMALL = dict(Cid=[], H=[], Rh=[], Q=[(249, 62), (276, 69), (295, 73)], QK=[(249, 62), (251, 62), (277, 69)], QT=[(249, 62), (276, 69), (295, 73)])
PIECES_73_74 = dict(Cid=[(73, 17, 127, 36), (74, 121, 651, 35)],
                    H=[(146, 20, 127, 20), (147, 52, 127, 17), (148, 112, 651, 20), (149, 96, 651, 20)],
                    Q=[(292, 21, 127, 12), (293, 33, 127, 10), (294, 121, 127, 9), (295, 1, 127, 23),
                       (296, 26, 651, 17), (297, 92, 651, 12), (298, 501, 651, 8), (299, 417, 651, 9)],
                    QK=[(292, 13, 64, 19), (293, 32, 64, 17), (294, 25, 64, 17), (295, 54, 64, 16),
                        (296, 57, 326, 20), (297, 25, 326, 22), (298, 256, 326, 16), (299, 318, 326, 16)])


def _u():
    _ladder()
    import w4b2u
    return w4b2u


def _ph():
    _ladder()
    from pids_network.sidecar import parflow_host as ph
    return ph


# ---- U1. the schedules and the parent-based controls (F2, F3, §0, §9-2) ---------------------------------------------------------------
def test_U1_the_schedules_keep_every_K_fo_boundary_and_each_fine_chunk_keeps_its_parents_controls():
    u, ph = _u(), _ph()
    durs = [ph.rnd(n * 1e-6) for n in KFO_UNITS]
    assert len(durs) == 80 and sum(KFO_UNITS) == 374982
    for m, n_ch in ((1, 80), (2, 160), (4, 320)):
        f = u.fine_schedule(durs, m)
        assert len(f) == n_ch and [x["parent"] for x in f] == [p for p in range(80) for _ in range(m)]
        assert [x["i"] for x in f] == [i for _ in range(80) for i in range(m)]
        for p in range(80):                                                 # the pieces tile their parent exactly, in base units
            assert sum(UNITS(x["dt"]) for x in f if x["parent"] == p) == KFO_UNITS[p]
    f2, f4 = u.fine_schedule(durs, 2), u.fine_schedule(durs, 4)
    by = lambda f, p: [UNITS(x["dt"]) for x in f if x["parent"] == p]           # noqa: E731
    assert by(f2, 74) == [10416, 10417] and by(f2, 75) == [8383, 8384] and by(f2, 0) == [1736, 1736]
    assert by(f4, 73) == [1016, 1017, 1016, 1017] and by(f4, 74) == [5208, 5208, 5208, 5209] and by(f4, 75) == [4191, 4192, 4192, 4192]
    assert by(f4, 62) == [434] * 4 and by(f4, 0) == [868] * 4
    assert [p for p in range(80) if len(set(by(f2, p))) > 1] == [74, 75, 76, 77, 78, 79]
    assert [p for p in range(80) if len(set(by(f4, p))) > 1] == [73, 74, 75, 76, 77, 78, 79]
    # the controls: m = 1 is H32''s exactly; finer chunks keep the parent's ceilings
    c1 = u.controls(durs, 1, 1.0 / 128, 1.0 / 32, 40)
    assert all(x["radial_frac"] == 1.0 / 128 and x["substeps"] == 40 for x in c1)
    assert [UNITS(c1[p]["host_cap"]) for p in (0, 62, 73, 74, 75)] == [108, 54, 127, 651, 524]
    assert all(c1[p]["host_cap"] == ph.rnd(durs[p] * (1.0 / 32)) for p in range(80))
    c2 = u.controls(durs, 2, 1.0 / 128, 1.0 / 32, 40)
    assert c2[0]["radial_frac"] == 1.0 / 64 and c2[0]["substeps"] == 20 and UNITS(c2[0]["host_cap"]) == 108
    for k_, x in enumerate(f2):
        p = x["parent"]
        assert abs(x["dt"] * c2[k_]["radial_frac"] - durs[p] / 128) <= 1e-15 * durs[p]          # the parent's radial ceiling
        assert c2[k_]["host_cap"] == c1[p]["host_cap"] and c2[k_]["substeps"] == 20
    ck = u.controls(durs, 4, 1.0 / 256, 1.0 / 64, 80)
    assert [UNITS(ck[4 * p]["host_cap"]) for p in (0, 62, 73, 74, 75)] == [54, 27, 64, 326, 262] and all(x["substeps"] == 20 for x in ck)
    assert ck[0]["radial_frac"] == 1.0 / 64
    # each arm's schedule and controls (R_h keeps C's schedule and has no per-chunk controls)
    assert u.SPLIT == dict(Cid=1, H=2, Rh=1, Q=4, QK=4, QT=4) and u.RESTART == dict(Rh=2)
    assert [UNITS(x) for x in u.arm_schedule("Rh", durs)] == KFO_UNITS and u.arm_controls("Rh", durs) is None
    assert u.arm_controls("Cid", durs) == c1 and u.arm_controls("QK", durs) == ck
    assert u.arm_controls("QT", durs) == u.arm_controls("Q", durs) == u.controls(durs, 4, 1.0 / 128, 1.0 / 32, 40)
    with pytest.raises(ValueError):
        u.fine_schedule(durs, 3)


# ---- U2. M44 in the coupler and the host (§2.1, §9-2) ---------------------------------------------------------------------------------
def _mock_run(controls=None, n=4, substep_record=True, schedule=None):
    """The W4b-2t mock over n chunks of T.DT with its responding host; the sub-models' interval and fraction, the network's step and
    the host's cap recorded at every call."""
    import test_w4b2t as Tt
    import test_w4b2w as T
    from pids_network.exchange.radial import RadialRichards
    c, net = Tt._mk(substep_record=substep_record)
    c.feedback = dict(c.feedback, on_limit="flag")                              # a forced schedule (as q.c_feedback does)
    rec = dict(frac=[], span=[], net_dt=[], host_cap=[])
    orig_adv = RadialRichards.advance_to

    def adv(self, t_target, wall, far, dt_max_frac=1.0 / 64):
        rec["frac"].append(float(dt_max_frac))
        rec["span"].append(((t_target - self.t) * dt_max_frac, self.t))
        return orig_adv(self, t_target, wall, far, dt_max_frac=dt_max_frac)
    orig_solve = c.solver.run

    def solve(V, t_end, dt, **kw):
        rec["net_dt"].append((float(t_end), float(dt)))
        return orig_solve(V, t_end=t_end, dt=dt, **kw)
    orig_host = c.host.run_chunk

    def host_run(dt, top, src):
        rec["host_cap"].append(getattr(c.host, "max_step_abs", None))
        return orig_host(dt, top, src)
    RadialRichards.advance_to = adv
    c.solver.run = solve
    c.host.run_chunk = host_run
    try:
        sched = schedule or [T.DT] * n
        kw = {} if controls is None else dict(chunk_controls=controls)
        res = c.run(t_end=sum(sched), rain=lambda t: 0.0, V0=net.V_max() * Tt.F0, schedule=sched, **kw)
    finally:
        RadialRichards.advance_to = orig_adv
    return c, res, rec


def test_U2_M44_off_is_bit_identical_and_on_applies_the_parent_ceilings_at_nonzero_sub_model_clocks():
    _u()
    import test_w4b2w as T
    ph = _ph()
    c0, r0, rec0 = _mock_run(None)
    sub0, frac0 = c0.substeps, c0.submodel_dt_frac
    # explicit controls equal to the defaults: the same run, bit for bit; the host cap is set but the mock ignores it
    same = [dict(radial_frac=frac0, host_cap=ph.rnd(T.DT / 8), substeps=sub0) for _ in range(4)]
    c1, r1, rec1 = _mock_run(same)
    assert I._res_equal(r0, r1) == []
    assert json.dumps(c0.fb_iterates, sort_keys=True, default=repr) == json.dumps(c1.fb_iterates, sort_keys=True, default=repr)
    assert rec0["frac"] == rec1["frac"] and rec0["net_dt"] == rec1["net_dt"]
    assert c0.m44_arrays() is None
    z1 = c1.m44_arrays()
    assert sorted(z1) == ["m44_host_cap", "m44_radial_frac", "m44_substeps"] and z1["m44_substeps"].tolist() == [sub0] * 4
    # halved chunks with the parent values: the fraction doubles, the substeps halve, the host cap stays the parent's
    sched = [T.DT / 2] * 4
    ctl = [dict(radial_frac=2 * frac0, host_cap=ph.rnd(T.DT / 8), substeps=sub0 // 2) for _ in range(4)]
    c2, r2, rec2 = _mock_run(ctl, schedule=sched)
    assert set(rec2["frac"]) == {2 * frac0}
    for cap, t_m in rec2["span"]:                                              # the ceiling holds at the sub-models' own clocks
        assert abs(cap - T.DT * frac0) <= 1e-15 * T.DT
    assert any(t_m > 0 for _cap, t_m in rec2["span"])
    assert {round(dt / te, 12) for te, dt in rec2["net_dt"]} == {round(1.0 / (sub0 // 2), 12)}
    assert set(rec2["host_cap"]) == {ph.rnd(T.DT / 8)}
    z2 = c2.m44_arrays()
    assert z2["m44_radial_frac"].tolist() == [2 * frac0] * 4 and z2["m44_substeps"].tolist() == [sub0 // 2] * 4
    # M40's booked contact marches carry the realized cap
    from pids_network.exchange.radial import M40_FIELDS
    b = c2.m40_arrays()["m40_booked"]
    cap = b[:, :, 0, M40_FIELDS.index("cap")]
    assert np.nanmax(np.abs(cap - T.DT * frac0)) <= 1e-15 * T.DT
    # refusals
    import test_w4b2t as Tt
    for bad, why in ((ctl[:3], "chunk_controls"), ([dict(ctl[0], radial_frac=0.0)] * 4, "radial_frac"),
                     ([dict(ctl[0], host_cap=1.5e-6)] * 4, "host_cap"), ([dict(ctl[0], substeps=2.5)] * 4, "substeps")):
        c, net = Tt._mk()
        c.feedback = dict(c.feedback, on_limit="flag")
        with pytest.raises(ValueError, match=why):
            c.run(t_end=sum(sched), rain=lambda t: 0.0, V0=net.V_max() * Tt.F0, schedule=sched, chunk_controls=bad)
    c, net = Tt._mk()
    with pytest.raises(ValueError, match="schedule"):
        c.run(t_end=4 * T.DT, rain=lambda t: 0.0, V0=net.V_max() * Tt.F0, chunk_controls=same)


def test_U2_the_host_takes_an_absolute_cap_and_clamps_the_start_once(monkeypatch, tmp_path):
    g0, ph = I._decks(monkeypatch, tmp_path / "a", frac=1.0 / 32)
    w = _ladder()
    cfg = w.box("pad", "clay", 0.25, sumps=True)
    host = ph.ParFlowHost(cfg, str(tmp_path / "b"), max_step_frac=1.0 / 32)
    host.max_step_abs = ph.rnd(0.003472 * (1.0 / 32))                        # M44 at m = 1: the same value through the new path
    got = []

    class _Run:
        def run(self, working_directory=None):
            pass

    def build(name, cfg_, wd, **k):
        got.append(dict(name=name, **{x: k[x] for x in ("dt0", "max_step", "stop", "dump", "tol", "maxfail")}))
        return _Run()
    monkeypatch.setattr(ph, "build_host_run", build)
    with pytest.raises(RuntimeError, match="stalled on every ladder rung"):
        host.run_chunk(0.003472, np.zeros((cfg.ny, cfg.nx)), np.zeros((cfg.ny, cfg.nx)))
    assert got == g0                                                            # every deck as M41''s
    host2 = ph.ParFlowHost(cfg, str(tmp_path / "c"))
    host2.max_step_abs = 54e-6
    got.clear()
    with pytest.raises(RuntimeError):
        host2.run_chunk(0.001736, np.zeros((cfg.ny, cfg.nx)), np.zeros((cfg.ny, cfg.nx)))
    assert {x["max_step"] for x in got} == {54e-6} and got[0]["dt0"] == ph.rnd(min(0.001736 / 5.0, 54e-6)) and {x["stop"] for x in got} == {0.001736}
    assert "max_step_abs" not in host2.snapshot()                               # the checkpoints keep their keys


# ---- U3. M45: two native runs per coupled chunk (§2.2, §9-3, §8-1) ------------------------------------------------------------------------
class _Native:
    """A fake native run: every deck recorded; a run 'completes' with its dump unless told; the frame read returns fields that
    encode the run (P's top layer = its stop time, so a piece's output is visible); ParFlow's applied EvapTrans = the requested."""

    def __init__(self, monkeypatch, ph, cfg, stall=(), dump_late=(), last=None):
        self.decks, self.stall, self.dump_late, self.last = [], set(stall), dict(dump_late), dict(last or {})
        self.req = {}
        ph_ = ph

        class _Run:
            def __init__(s, name, k):
                s.name, s.k = name, k

            def run(s, working_directory=None):
                pass

        def build(name, cfg_, wd, **k):
            self.decks.append(dict(name=name, **{x: k.get(x) for x in ("ic", "dt0", "max_step", "stop", "dump", "evap_pfb")}))
            return _Run(name, k)
        monkeypatch.setattr(ph_, "build_host_run", build)
        monkeypatch.setattr(ph_.pf_logs, "phase_complete", lambda log, d: os.path.basename(log)[:-len(".out.log")] not in self.stall)

        def dump_at(log, d):
            nm = os.path.basename(log)[:-len(".out.log")]
            if self.dump_late.get(nm, 0) > 0:
                self.dump_late[nm] -= 1
                return False
            return True
        monkeypatch.setattr(ph_.pf_logs, "dump_at", dump_at)
        monkeypatch.setattr(ph_.pf_logs, "dump_time", lambda log: 0.0)
        monkeypatch.setattr(ph_.pf_logs, "last_dt", lambda log, default=None: self.last.get(os.path.basename(log)[:-len(".out.log")], 1.7e-5))
        monkeypatch.setattr(ph_.pf_logs, "kinsol_native", lambda p: dict(steps=3, nni_total=6, failures=0))
        monkeypatch.setattr(ph_.pf_logs, "kinsol_log_for", lambda log: log)
        nz, ny, nx = cfg.nz, cfg.ny, cfg.nx

        def read_frame(wd, name, frame, require_overland=False, require_evap=False):
            stop = [x for x in self.decks if x["name"] == name][-1]["stop"]
            P = np.full((nz, ny, nx), -0.5)
            P[-1] = 0.001 * stop
            S = np.full((nz, ny, nx), 0.5)
            O = np.zeros((1, ny, nx))
            return P, S, O, (stop if require_evap else None)
        monkeypatch.setattr(ph_, "read_frame", read_frame)
        monkeypatch.setattr(ph_, "applied_source_volume", lambda cfg_, E: self.req_for(E))

    def req_for(self, stop):
        return self.rate * stop


def _split_host(monkeypatch, tmp_path, split=2, **nat):
    w = _ladder()
    ph = _ph()
    cfg = w.box("pad", "clay", 0.25, sumps=True)
    nv = _Native(monkeypatch, ph, cfg, **nat)
    kw = {} if split == 1 else dict(restart_split=split)
    host = ph.ParFlowHost(cfg, str(tmp_path), max_step_frac=1.0 / 32, **kw)
    host.satur = np.full((cfg.nz, cfg.ny, cfg.nx), 0.5)                          # past chunk 0's frame-0 check
    host.ic = ("pfb", "c0003a0.out.press.00001.pfb")
    host.k, host.t, host.dt0 = 4, 0.0138880, 3.0e-5
    top = np.zeros((cfg.ny, cfg.nx))
    src = np.zeros((cfg.ny, cfg.nx))
    for c in cfg.sump_cells[:3]:
        top[c] = -0.25                                                           # a drain deviation on three sump cells
    src[cfg.sump_cells[0]] = 2e-3                                                # one nonzero source cell; the rest zero
    base, dev = ph.split_top_flux(top)
    nv.rate = float(src.sum() + dev.sum() * cfg.area)
    return host, nv, cfg, top, src, ph


def test_U3_M45_runs_two_pieces_with_the_carry_inside_the_chunk_and_books_one_coupled_row(monkeypatch, tmp_path):
    host, nv, cfg, top, src, ph = _split_host(monkeypatch, tmp_path, last={"c0004p0a0": 2.2e-5, "c0004p1a0": 1.9e-5})
    dt = ph.rnd(20833e-6)
    t0, k0 = host.t, host.k
    host.run_chunk(dt, top, src)
    d0, d1 = ph.rnd(10416e-6), ph.rnd(10417e-6)
    cap = ph.rnd(dt * (1.0 / 32))
    assert [x["name"] for x in nv.decks] == ["c0004p0a0", "c0004p1a0"]
    assert [x["stop"] for x in nv.decks] == [d0, d1] and [x["dump"] for x in nv.decks] == [d0, d1]
    assert {x["max_step"] for x in nv.decks} == {cap}                            # the whole chunk's cap on both pieces
    assert nv.decks[0]["dt0"] == ph.rnd(min(3.0e-5, d0, cap)) and nv.decks[1]["dt0"] == ph.rnd(min(2.2e-5, d1, cap))
    assert nv.decks[0]["ic"] == ("pfb", "c0003a0.out.press.00001.pfb") and nv.decks[1]["ic"] == ("pfb", "c0004p0a0.out.press.00001.pfb")
    assert [x["evap_pfb"] for x in nv.decks] == ["src0004p0.pfb", "src0004p1.pfb"]
    from parflow.tools.io import read_pfb
    a0, a1 = read_pfb(str(tmp_path / "src0004p0.pfb")), read_pfb(str(tmp_path / "src0004p1.pfb"))
    assert a0.shape == a1.shape and a0.tobytes() == a1.tobytes()                # identical fields, zero cells included
    # the state after the chunk
    assert host.k == k0 + 1 and abs(host.t - (t0 + dt)) <= 1e-15 and host.dt0 == min(1.9e-5, d1)
    assert host.ic == ("pfb", "c0004p1a0.out.press.00001.pfb")
    assert np.allclose(host.removed, np.maximum(-top, 0.0) * dt * cfg.area, rtol=1e-12, atol=0)
    assert np.allclose(host.inflow, np.maximum(top, 0.0) * dt * cfg.area, rtol=1e-12, atol=0)
    assert len(host.rows) == 1 and len(host.piece_rows) == 2 and len(host.attempts) == 1
    r, p0, p1 = host.rows[0], host.piece_rows[0], host.piece_rows[1]
    assert (p0["piece"], p1["piece"], p0["chunk"], p1["chunk"]) == (0, 1, 4, 4)
    assert r["name"] == "c0004p1a0" and r["pieces"] == ["c0004p0a0", "c0004p1a0"] and r["chunk"] == 4
    assert r["t0"] == p0["t0"] == t0 and abs(r["dt"] - dt) <= 1e-15
    for f in ("net_top_in", "source_in", "dS", "dPond", "overland_out", "resid", "source_booked", "deviation_in", "dS_ss", "resid_ss",
              "over_total", "dS_sump_soil"):
        assert r[f] == pytest.approx(p0[f] + p1[f], rel=1e-12, abs=1e-18), f
    assert r["edge_out"] == pytest.approx([a + b for a, b in zip(p0["edge_out"], p1["edge_out"])])
    for f in ("pond_sump", "sump_soil", "p_top_min_sump", "dry_out"):
        assert r[f] == p1[f], f
    assert p0["dry_out_piece"] == p0["dry_out"] and host.dry_out == r["dry_out"]
    assert abs(host.source_total - src.sum() * dt) <= 1e-12 * abs(src.sum() * dt)
    tot = host.ledger()
    assert tot["chunks"] == 1


def test_U3_M45_restore_atomicity_retries_and_the_m1_path(monkeypatch, tmp_path):
    host, nv, cfg, top, src, ph = _split_host(monkeypatch, tmp_path / "a")
    dt = ph.rnd(3472e-6)
    snap = host.snapshot()
    assert snap["n_piece_rows"] == 0
    host.run_chunk(dt, top, src)
    host.restore(snap, reason="feedback")                                        # a discarded iterate: both pieces go
    assert host.rows == [] and host.piece_rows == [] and len(host.rejected_piece_rows) == 2 and host.rej == 1
    assert host.k == 4 and host.t == snap["t"] and host.dt0 == snap["dt0"]
    host.run_chunk(dt, top, src)
    assert [x["name"] for x in nv.decks[-2:]] == ["c0004r1p0a0", "c0004r1p1a0"]
    assert nv.decks[-1]["ic"] == ("pfb", "c0004r1p0a0.out.press.00001.pfb")        # piece 1 from its own evaluation's piece 0
    # a dump retry inside piece 1, and a stall in piece 1 (atomic: nothing booked, the clock and counters unchanged)
    host2, nv2, cfg, top, src, ph = _split_host(monkeypatch, tmp_path / "b", dump_late={"c0004p1a0": 1})
    host2.run_chunk(dt, top, src)
    assert [x["name"] for x in nv2.decks] == ["c0004p0a0", "c0004p1a0", "c0004p1a0d1"]
    assert nv2.decks[2]["ic"] == nv2.decks[1]["ic"] == ("pfb", "c0004p0a0.out.press.00001.pfb")
    assert len(host2.dump_near_misses) == 1 and host2.dump_near_misses[0][1] == "c0004p1a0" and host2.piece_rows[1]["name"] == "c0004p1a0d1"
    host3, nv3, cfg, top, src, ph = _split_host(monkeypatch, tmp_path / "c", stall={"c0004p1a0", "c0004p1a1", "c0004p1a2", "c0004p1a3"})
    before = dict(t=host3.t, k=host3.k, dt0=host3.dt0, ic=host3.ic, rows=len(host3.rows), src=host3.source_total)
    with pytest.raises(RuntimeError, match="stalled"):
        host3.run_chunk(dt, top, src)
    assert dict(t=host3.t, k=host3.k, dt0=host3.dt0, ic=host3.ic, rows=len(host3.rows), src=host3.source_total) == before
    assert host3.piece_rows == []
    # m = 1: today's path (the same decks, names and state as a host built without the keyword) and today's snapshot keys
    host4, nv4, cfg, top, src, ph = _split_host(monkeypatch, tmp_path / "d", split=1)
    host4.run_chunk(dt, top, src)
    assert [x["name"] for x in nv4.decks] == ["c0004a0"] and nv4.decks[0]["evap_pfb"] == "src0004.pfb"
    assert "n_piece_rows" not in host4.snapshot() and host4.piece_rows == [] and len(host4.rows) == 1
    with pytest.raises(ValueError, match="restart_split"):
        ph.ParFlowHost(cfg, str(tmp_path / "e"), restart_split=3)


# ---- U4. stage A: the chains with the parents' caps (F4, §9-1) ----------------------------------------------------------------------------
@pytest.mark.skipif(not ARCH, reason="the landed archives are not on this machine")
def test_U4_stage_A_reproduces_W4b2y_A_at_m1_and_the_registered_chains():
    u, ph = _u(), _ph()
    A = json.load(open(os.path.join(SRC_Y, "W4b2y_A.json")))
    durs = [float(x) for x in A["durations"]]
    assert [UNITS(x) for x in durs] == KFO_UNITS
    S = u.stage_A_compute(A)
    assert S["pass_"], S.get("why")
    assert S["A_I"] == dict(r32=True, r64=True)
    for arm in u.ARMS:
        ch = S["chains"][arm]
        assert ch["stall"] is None and ch["steps"] == STEPS[arm], arm
        assert [tuple(x) for x in ch["retries"]] == RETRIES[arm], arm
        assert [tuple(x) for x in ch["small"]] == SMALL[arm], arm
        assert set(ch["rungs"]) == {0}
    for arm, want in PIECES_73_74.items():
        assert [tuple(x) for x in S["chains"][arm]["pieces_73_74"]] == want, arm
    assert S["chains"]["Rh"]["seeds"] == S["chains"]["H"]["seeds"] and S["chains"]["QT"]["seeds"] == S["chains"]["Q"]["seeds"]
    # a stall is detected: R0 at /128 of K_fo's own chunks (W4b-2y's predicted stall at chunk 63)
    ch = u.chain_parent(u.fine_schedule(durs, 1), durs, 128)
    assert ch["stall"] == 63
    # a changed fact fails A
    bad = copy.deepcopy(A)
    bad["durations"][74] = float(bad["durations"][74]) - 1e-6
    bad["durations"][75] = float(bad["durations"][75]) + 1e-6
    assert not u.stage_A_compute(bad)["pass_"]


# ---- U5. the records and the call gate (§2.3, §9-6) ----------------------------------------------------------------------------------------
COMMON = {"args.3", "kw.wall_cap_s", "kw.log_header.prereg", "kw.log_header.arm", "kw.log_header.change"}
DIFF = dict(Cid=(COMMON - {"kw.wall_cap_s"}) | {"kw.chunk_controls"}, H=COMMON | {"kw.chunk_controls", "kw.schedule"}, Rh=COMMON | {"kw.host_restart_split"},
            Q=COMMON | {"kw.chunk_controls", "kw.schedule"},
            QK=COMMON | {"kw.chunk_controls", "kw.schedule", "kw.submodel_dt_frac", "kw.host_max_step_frac", "kw.network_substeps"},
            QT=COMMON | {"kw.chunk_controls", "kw.schedule", "kw.host_tol_factor"})
CAPS = dict(Cid=180, H=240, Rh=240, Q=360, QK=480, QT=360)


@pytest.mark.skipif(not ARCH, reason="the landed archives are not on this machine")
def test_U5_each_arms_call_is_H32ps_apart_from_its_allowlist_and_the_guard_refuses_a_changed_call(tmp_path, monkeypatch):
    u, ph = _u(), _ph()
    import w4b2j as j
    import w4b2k as k
    import w4b_ladder as w
    orig = (j._arm_record, j.PREREG, dict(j.CHANGE), w.run_coupled)
    calls = {a: u.capture_call(a) for a in ("H32p",) + u.ARMS}
    assert (j._arm_record, j.PREREG, dict(j.CHANGE), w.run_coupled) == orig                 # globals restored
    assert u.call_sha(calls["H32p"]) == u.H32P_CALL_SHA == "966ca00bbb80ee1fd09809bf16f98f1beb31accb5754266bdfb029beeb85e544"
    A = json.load(open(os.path.join(SRC_Y, "W4b2y_A.json")))
    durs = [float(x) for x in A["durations"]]
    for arm in u.ARMS:
        assert set(u.call_diff(calls["H32p"], calls[arm])) == DIFF[arm], arm
        kw = calls[arm]["kw"]
        assert calls[arm]["args"][3] == arm and kw["wall_cap_s"] == CAPS[arm] * 60.0 and kw["log_header"]["prereg"] == u.PREREG
        if arm != "Rh":
            assert kw["chunk_controls"] == u.canon(u.arm_controls(arm, durs))
        assert kw.get("schedule") == u.canon(u.arm_schedule(arm, durs))
    assert calls["Rh"]["kw"]["host_restart_split"] == 2
    assert (calls["QK"]["kw"]["submodel_dt_frac"], calls["QK"]["kw"]["host_max_step_frac"], calls["QK"]["kw"]["network_substeps"]) == (1.0 / 256, 1.0 / 64, 80)
    assert calls["QT"]["kw"]["host_tol_factor"] == 0.0001 and calls["Q"]["kw"]["host_tol_factor"] == 0.001
    recs = dict(H32p=k._arm_record("H32p"), **{a: u._arm_record(a) for a in u.ARMS})
    arch = json.load(open(os.path.join(SRC_K, "W4b2k_H32p.json")))
    for arm in u.ARMS:
        g = u.call_gate(arm, calls, recs, arch)
        assert g["pass_"], (arm, g["why"])
    for path, val in (("feedback.max_iter", 9), ("contact_override", "off"), ("network_record", False), ("checkpoints", False),
                      ("host_tol_factor", 0.0001), ("chunk_controls.3.substeps", 40), ("schedule.5", 0.001)):
        c2 = copy.deepcopy(calls)
        node, keys = c2["H"]["kw"], path.split(".")
        for kk in keys[:-1]:
            node = node[int(kk)] if isinstance(node, list) else node[kk]
        last = keys[-1]
        node[int(last) if isinstance(node, list) else last] = val
        assert not u.call_gate("H", c2, recs, arch)["pass_"], path
    r2 = copy.deepcopy(recs)
    r2["Rh"]["restart_split"] = 1
    assert not u.call_gate("Rh", calls, r2, arch)["pass_"]
    # the guard on the real call raises past _arm_run's handlers
    assert not issubclass(u.CallRefused, (RuntimeError, SystemExit))
    seen = []
    monkeypatch.setattr(w, "run_coupled", lambda *a, **kw_: seen.append(kw_) or {})
    bad = copy.deepcopy(calls["H"])
    bad["kw"]["host_tol_factor"] = 0.01
    with pytest.raises(u.CallRefused):
        u._guarded_arm_run(str(tmp_path / "g"), "H", bad, log=quiet)
    assert not seen


# ---- U6. gate I (§3.1, §9-4) ---------------------------------------------------------------------------------------------------------------
def _copy_run(src, dst, names, cks):
    """A small archive from H32''s files: coupled.npz (whole), iterates.json and .jsonl, the named natives and checkpoints."""
    import shutil
    os.makedirs(os.path.join(dst, "checkpoints"))
    for f in ("coupled.npz", "iterates.json", "iterates.jsonl"):
        if os.path.exists(os.path.join(src, f)):
            shutil.copy2(os.path.join(src, f), os.path.join(dst, f))
    for nm in names:
        for suf in (".out.pftcl", ".out.press.00001.pfb", ".out.log", ".pfidb"):
            if os.path.exists(os.path.join(src, nm + suf)):
                shutil.copy2(os.path.join(src, nm + suf), os.path.join(dst, nm + suf))
    for ck in cks:
        shutil.copy2(os.path.join(src, "checkpoints", ck), os.path.join(dst, "checkpoints", ck))


def _with_m44(d, ctl, extra=None):
    z = dict(np.load(os.path.join(d, "coupled.npz"), allow_pickle=True))
    z.update(m44_radial_frac=np.array([x["radial_frac"] for x in ctl], float), m44_host_cap=np.array([x["host_cap"] for x in ctl], float),
             m44_substeps=np.array([x["substeps"] for x in ctl], int), **(extra or {}))
    np.savez(os.path.join(d, "coupled.npz"), **z)


@pytest.mark.skipif(not ARCH, reason="the landed archives are not on this machine")
def test_U6_gate_I_passes_an_identical_copy_with_the_three_M44_arrays_and_fails_each_other_difference(tmp_path):
    u = _u()
    src = os.path.join(SRC_K, "H32p")
    names = ["c0000r2a0", "c0001r2a0"]
    cks = ["c0001.npz", "c0002.npz"]
    A = json.load(open(os.path.join(SRC_Y, "W4b2y_A.json")))
    ctl = u.arm_controls("Cid", [float(x) for x in A["durations"]])
    ref, new = str(tmp_path / "ref"), str(tmp_path / "new")
    _copy_run(src, ref, names, cks)

    def fresh(tag, mutate=None, ctl_=ctl, extra=None):
        d = str(tmp_path / tag)
        _copy_run(src, d, names, cks)
        _with_m44(d, ctl_, extra)
        if mutate:
            mutate(d)
        return u.identity_gate(d, ref, ctl)
    g = fresh("ok")
    assert g["pass_"], g
    assert sorted(g) == sorted(["pass_", "records", "series", "checkpoints", "natives", "logs", "stream", "why"])
    # the host ledger's wall time is exempt, the stream header's names too
    def wall(d):
        z = dict(np.load(os.path.join(d, "coupled.npz"), allow_pickle=True))
        L = json.loads(str(z["ledger"]))
        L["wall_s"] = 1.0
        z["ledger"] = np.array(json.dumps(L))
        np.savez(os.path.join(d, "coupled.npz"), **z)
    assert fresh("wall", wall)["pass_"]
    if os.path.exists(os.path.join(src, "iterates.jsonl")):
        def hdr(d):
            lines = open(os.path.join(d, "iterates.jsonl")).read().splitlines()
            h0 = json.loads(lines[0])
            (h0.get("caller") or h0.get("header", {}).get("caller") or h0).update(arm="Cid", prereg="x", change="y")
            lines[0] = json.dumps(h0)
            open(os.path.join(d, "iterates.jsonl"), "w").write("\n".join(lines) + "\n")
        assert fresh("hdr", hdr)["pass_"]

        def created(d):                                                        # §8-5: the stream header's creation timestamp is exempt
            lines = open(os.path.join(d, "iterates.jsonl")).read().splitlines()
            h0 = json.loads(lines[0])
            h0["created"] = "2026-11-12T00:00:00"
            lines[0] = json.dumps(h0)
            open(os.path.join(d, "iterates.jsonl"), "w").write("\n".join(lines) + "\n")
        assert fresh("created", created)["pass_"]

        def settings(d):
            lines = open(os.path.join(d, "iterates.jsonl")).read().splitlines()
            h0 = json.loads(lines[0])
            h0["settings"]["refine"] = 2.0
            lines[0] = json.dumps(h0)
            open(os.path.join(d, "iterates.jsonl"), "w").write("\n".join(lines) + "\n")
        assert not fresh("settings", settings)["pass_"]

        def rec(d):
            lines = open(os.path.join(d, "iterates.jsonl")).read().splitlines()
            lines[3] = lines[3].replace("0", "1", 1)
            open(os.path.join(d, "iterates.jsonl"), "w").write("\n".join(lines) + "\n")
        assert not fresh("rec", rec)["pass_"]
    # each other difference fails
    def series(d):
        z = dict(np.load(os.path.join(d, "coupled.npz"), allow_pickle=True))
        z["V_seg"] = z["V_seg"].copy()
        z["V_seg"][3, 2] = np.nextafter(z["V_seg"][3, 2], 1.0)
        np.savez(os.path.join(d, "coupled.npz"), **z)
    assert not fresh("series", series)["pass_"]
    bad_ctl = [dict(x) for x in ctl]
    bad_ctl[5]["substeps"] = 20
    assert not fresh("ctl", ctl_=bad_ctl)["pass_"]
    assert not fresh("extra", extra=dict(m45_x=np.zeros(2)))["pass_"]

    def deck(d):
        p = os.path.join(d, "c0001r2a0.out.pftcl")
        s = open(p).read()
        open(p, "w").write(s.replace("1.3", "1.31", 1))
    assert not fresh("deck", deck)["pass_"]

    def press(d):
        p = os.path.join(d, "c0001r2a0.out.press.00001.pfb")
        b = bytearray(open(p, "rb").read())
        b[-1] ^= 1
        open(p, "wb").write(bytes(b))
    assert not fresh("press", press)["pass_"]

    def log(d):
        p = os.path.join(d, "c0001r2a0.out.log")
        lines = open(p).read().splitlines()
        s0 = [n for n, x in enumerate(lines) if x.startswith("Sequence #")][0]
        i = [n for n, x in enumerate(lines) if n > s0 + 1 and x.split() and x.split()[0].isdigit() and float(x.split()[2]) > 0][0]
        parts = lines[i].split()
        parts[2] = "%e" % (float(parts[2]) * 1.5)
        lines[i] = "  ".join(parts)
        open(p, "w").write("\n".join(lines) + "\n")
    assert not fresh("log", log)["pass_"]
    assert not fresh("ck", lambda d: os.remove(os.path.join(d, "checkpoints", "c0002.npz")))["pass_"]


# ---- U7. D for fine chunks and pieces (§3.2, §9-5) -------------------------------------------------------------------------------------------
IC_V, IC_F, IC_R, IC_T = "Geom.domain.ICPressure.Value", "Geom.domain.ICPressure.FileName", "Geom.domain.ICPressure.RefPatch", "ICPressure.Type"
EVAP = ("Solver.EvapTrans.FileName", "Solver.EvapTransFile", "Solver.PrintEvapTransSum")


def _ref_deck(p, rain):
    d = {"TimeStep.GrowthFactor": "1.3", "TimingInfo.BaseUnit": "1e-06", "TimingInfo.StartTime": "0.0", "Solver.MaxIter": "100000",
         "Patch.z_upper.BCPressure.alltime.Value": rain, "TimingInfo.StopTime": "x", "TimingInfo.DumpInterval": "x",
         "TimeStep.InitialStep": "x", "TimeStep.MaxStep": "x", "TimeStep.MinStep": "x", "Solver.Nonlinear.ResidualTol": "1e-09",
         "Solver.MaxConvergenceFailures": "5"}
    if p == 0:
        d.update({IC_T: "Constant", IC_V: "-1.5"})
    else:
        d.update({IC_T: "PFBFile", IC_F: "prev.pfb", IC_R: "z_upper"})
    return d


def _good_decks(u, ph, arm, durs, booked, last, srcs):
    """The decks a correct run writes, built from the registered rules by hand (not by the gate)."""
    import w4b2k as k
    import w4b2y as y
    fh = 1.0 / 32
    out = {}
    prev_name, prev_carry = None, None
    for b in booked:
        c, pc, nm = b["chunk"], b.get("piece", 0), b["name"]
        p = b["parent"]
        dt = b["dt"]
        cap = ph.rnd(durs[p] * fh)
        carry = dt / 5.0 if prev_name is None else prev_carry
        seed = y.seed_of(carry, dt, cap, 0, 0)
        d = dict(_ref_deck(p, "-0.5" if p == 0 else "-0.0"))
        for kk in (IC_V, IC_F, IC_R):
            d.pop(kk, None)
        if prev_name is None:
            d.update({IC_T: "Constant", IC_V: "-1.5"})
        else:
            d.update({IC_T: "PFBFile", IC_F: f"{prev_name}.out.press.00001.pfb", IC_R: "z_upper"})
        d.update({"TimingInfo.StopTime": repr(dt), "TimingInfo.DumpInterval": repr(dt), "TimeStep.MaxStep": repr(cap),
                  "TimeStep.InitialStep": repr(seed), "TimeStep.MinStep": repr(ph.rnd(seed * 1e-3)),
                  "Solver.Nonlinear.ResidualTol": repr(k.expected_tol(0, 0.001)), "Solver.MaxConvergenceFailures": str(ph.HostConfig.maxfail)})
        src = f"src{c:04d}" + (f"p{pc}" if "p" in nm else "") + ".pfb"
        if src in srcs:
            d.update({EVAP[0]: src, EVAP[1]: "True", EVAP[2]: "True"})
        out[nm] = d
        prev_name, prev_carry = nm, min(last[nm], dt)
    return out


def test_U7_D_checks_each_dynamic_key_by_its_rule_the_start_schema_and_the_piece_predecessors():
    u, ph = _u(), _ph()
    durs = [ph.rnd(3472e-6), ph.rnd(3472e-6)]
    refs = {0: _ref_deck(0, "-0.5"), 1: _ref_deck(1, "-0.0")}
    # H: two parents, two daughters each; the second daughter of parent 0 starts from a PFB
    fine = u.fine_schedule(durs, 2)
    booked = [dict(chunk=n, parent=x["parent"], dt=x["dt"], name=f"c{n:04d}a0") for n, x in enumerate(fine)]
    last = {b["name"]: 1.1e-5 * (n + 1) for n, b in enumerate(booked)}
    srcs = {"src0001.pfb", "src0003.pfb"}
    decks = _good_decks(u, ph, "H", durs, booked, last, srcs)
    ctx = dict(fine=fine, durs=durs, ref_decks=refs, booked=[b["name"] for b in booked], last=last, srcs=srcs, factor=0.001, fh=1.0 / 32, split=1)
    g = u.deck_gate_u(decks, **ctx)
    assert g["pass_"], g
    assert decks["c0001a0"][IC_F] == "c0000a0.out.press.00001.pfb" and IC_V not in decks["c0001a0"]
    for nm, key, val in (("c0001a0", "TimingInfo.StopTime", repr(durs[0])), ("c0002a0", "TimeStep.MaxStep", repr(54e-6)),
                         ("c0002a0", "TimeStep.InitialStep", "1e-05"), ("c0003a0", "TimeStep.MinStep", "2e-06"),
                         ("c0003a0", "Solver.Nonlinear.ResidualTol", "1e-08"), ("c0001a0", IC_F, "c0002a0.out.press.00001.pfb"),
                         ("c0002a0", "Patch.z_upper.BCPressure.alltime.Value", "-0.5"), ("c0002a0", "Solver.MaxIter", "9"),
                         ("c0001a0", "TimingInfo.DumpInterval", repr(durs[0] / 4))):
        d2 = copy.deepcopy(decks)
        d2[nm][key] = val
        g2 = u.deck_gate_u(d2, **ctx)
        assert not g2["pass_"] and g2["bad"][0]["name"] == nm, (nm, key, g2["bad"][:1])
    d3 = copy.deepcopy(decks)
    d3["c0001a0"].pop(IC_F)
    d3["c0001a0"][IC_V] = "-1.5"                                                 # a constant start after chunk 0
    assert not u.deck_gate_u(d3, **ctx)["pass_"]
    d4 = copy.deepcopy(decks)
    d4["c0002a0"].update({EVAP[0]: "src0002.pfb", EVAP[1]: "True", EVAP[2]: "True"})   # source keys without the file
    assert not u.deck_gate_u(d4, **ctx)["pass_"]
    # R_h: pieces; a rejected evaluation's piece 1 starts from its own piece 0; a dump retry inside piece 1 keeps the piece's start
    halves = [ph.rnd(1736e-6), ph.rnd(1736e-6)]
    booked_r = []
    for c in range(2):
        for pc in range(2):
            booked_r.append(dict(chunk=c, piece=pc, parent=c, dt=halves[pc], name=f"c{c:04d}p{pc}a0"))
    last_r = {b["name"]: 1.3e-5 * (n + 1) for n, b in enumerate(booked_r)}
    srcs_r = {"src0000p0.pfb", "src0000p1.pfb", "src0001r1p0.pfb", "src0001r1p1.pfb", "src0001p0.pfb", "src0001p1.pfb"}
    decks_r = _good_decks(u, ph, "Rh", durs, booked_r, last_r, srcs_r)
    # the discarded evaluation r1 of chunk 1: piece 0 from chunk 0's booked piece 1; piece 1 from r1's piece 0, with a dump retry
    import w4b2k as k
    import w4b2y as y
    base0 = copy.deepcopy(decks_r["c0001p0a0"])
    decks_r["c0001r1p0a0"] = dict(base0, **{EVAP[0]: "src0001r1p0.pfb"})
    last_r["c0001r1p0a0"] = 9e-6
    cap = ph.rnd(durs[1] / 32)
    s1 = y.seed_of(min(9e-6, halves[0]), halves[1], cap, 0, 0)
    p1 = copy.deepcopy(decks_r["c0001p1a0"])
    p1.update({IC_F: "c0001r1p0a0.out.press.00001.pfb", "TimeStep.InitialStep": repr(s1), "TimeStep.MinStep": repr(ph.rnd(s1 * 1e-3)),
               EVAP[0]: "src0001r1p1.pfb"})
    decks_r["c0001r1p1a0"] = p1
    s1d = y.seed_of(min(9e-6, halves[0]), halves[1], cap, 0, 1)
    decks_r["c0001r1p1a0d1"] = dict(p1, **{"TimeStep.InitialStep": repr(s1d), "TimeStep.MinStep": repr(ph.rnd(s1d * 1e-3))})
    ctx_r = dict(fine=[dict(dt=durs[c], parent=c, i=0) for c in range(2)], durs=durs, ref_decks=refs, booked=[b["name"] for b in booked_r],
                 last=last_r, srcs=srcs_r, factor=0.001, fh=1.0 / 32, split=2)
    g = u.deck_gate_u(decks_r, **ctx_r)
    assert g["pass_"], g
    d5 = copy.deepcopy(decks_r)
    d5["c0001r1p1a0"][IC_F] = "c0001p0a0.out.press.00001.pfb"                       # the booked evaluation's piece 0: wrong
    assert not u.deck_gate_u(d5, **ctx_r)["pass_"]
    d6 = copy.deepcopy(decks_r)
    d6["c0001r1p1a0d1"][IC_F] = "c0001r1p1a0.out.press.00001.pfb"                  # a retry from a failed attempt: wrong
    assert not u.deck_gate_u(d6, **ctx_r)["pass_"]
    assert u.native_name("c0073r2p1a0d1") == dict(chunk=73, rej=2, piece=1, rung=0, m=1)
    assert u.native_name("c0073a2") == dict(chunk=73, rej=0, piece=None, rung=2, m=0) and u.native_name("c73a0") is None


# ---- U8. the clock per arm (§3.4, §9-1, §9-6) ---------------------------------------------------------------------------------------------------
def _recs_from_chain(ch, names=None):
    out = []
    for n, c in enumerate(ch["chunks"]):
        nm = (names or {}).get(n, f"c{n:04d}a0")
        out.append(dict(idx=n, name=nm, dt=c["dt"], cap=c["cap"], seed=c["seed"], seed_str=repr(c["seed"]), cap_str=repr(c["cap"]),
                        min_str=repr(_ph().rnd(c["seed"] * 1e-3)), steps=list(c["steps"]), last=c["steps"][-1], complete=True,
                        blocks=["success"] * c["n"], rung=c["rung"], m=c["m"], r=0, unread=None, parent=c.get("parent"), piece=c.get("piece", 0)))
    return out


def test_U8_the_clock_reads_each_arm_against_its_own_chain_and_R_h_piece_by_piece_against_H():
    u, ph = _u(), _ph()
    durs = [ph.rnd(n * 1e-6) for n in (3472, 3472, 4066, 20833)]
    fine = u.fine_schedule(durs, 2)
    ch = u.chain_parent(fine, durs, 32)
    assert ch["stall"] is None and len(ch["chunks"]) == 8
    recs = _recs_from_chain(ch)
    r = u.clock_reading_u(ch, recs, evals=[], acceptance="accepted")
    assert r["state"] == "as predicted" and r["a"]["state"] == "agrees" and r["b"]["state"] == "holds"
    # a failed solve the booked chain reflects: the chain departs, the arithmetic holds (a host-step-sequence departure)
    r2 = copy.deepcopy(recs)
    import w4b2y as y
    ck = y.clock(r2[7]["seed"], r2[7]["cap"], r2[7]["dt"], min_step=ph.rnd(r2[7]["seed"] * 1e-3), dump=r2[7]["dt"], fails=[0])
    r2[7].update(steps=[y._pr(v) for v in ck["dt"]], blocks=["failure"] + ["success"] * (ck["attempts"] - 1))
    r2[7]["last"] = r2[7]["steps"][-1]
    rr = u.clock_reading_u(ch, r2, evals=[], acceptance="accepted")
    assert rr["a"]["first_departure"] == 7 and rr["b"]["state"] == "holds"
    assert rr["label"].startswith("a realized host-step sequence departure at native run 7")
    # a wrong cap is an arithmetic mismatch
    r3 = copy.deepcopy(recs)
    r3[2]["cap_str"] = repr(ph.rnd(durs[1] / 64))
    assert u.clock_reading_u(ch, r3, evals=[], acceptance="accepted")["b"]["state"].startswith("mismatch at native run 2")
    # an extra record or a missing one is unread
    assert u.clock_reading_u(ch, recs[:-1], evals=[], acceptance="accepted")["state"] == "unread"
    assert u.clock_reading_u(ch, recs + [recs[-1]], evals=[], acceptance="accepted")["state"] == "unread"
    # R_h: the same chain read by physical identity; the names differ but the step vectors are compared
    names = {n: f"c{n // 2:04d}p{n % 2}a0" for n in range(8)}
    rh = _recs_from_chain(ch, names)
    assert u.clock_reading_u(ch, rh, evals=[], acceptance="accepted")["state"] == "as predicted"
    v = u.clock_vs(recs, rh, fine)
    assert v["differ"] == [] and v["read"] == 8
    rh2 = copy.deepcopy(rh)
    rh2[3]["steps"][0] *= 1.01
    assert [x["idx"] for x in u.clock_vs(recs, rh2, fine)["differ"]] == [3]


# ---- U9. the dense part (§3.6, §9-8) ---------------------------------------------------------------------------------------------------------
def _m43(durs, m, n, f, extra_at=None, shift=0.0):
    """A synthetic M43 record: every booked chunk's 0..n samples (the chunk start included), V = f(t) on 19 rows."""
    ph = _ph()
    u = _u()
    fine = u.fine_schedule(durs, m)
    ts, Vs, off, t0 = [], [], [0], 0.0
    for k_, x in enumerate(fine):
        loc = [t0 + l * x["dt"] / n for l in range(n + 1)]
        if extra_at == k_:
            loc.append(t0 + x["dt"])                                            # a truncated extra terminal substep
        loc = [tt + (shift if (k_ == 1 and q_ == 3) else 0.0) for q_, tt in enumerate(loc)]
        ts += loc
        Vs += [f(tt) for tt in loc]
        off.append(off[-1] + len(loc))
        t0 = ph.rnd(t0 + x["dt"])
    return np.array(ts), np.array(Vs), np.array(off), fine


def _bmap(endpoints, b_row=1.111e-5, b_tot=2.222e-4, d_row=0.5556, d_mean=0.5556, bump=None):
    out = {}
    for e in endpoints:
        f = (bump or {}).get(e, 1.0)
        for r in range(19):
            out[("V_F", r, e)] = b_row * f
            out[("depth_mm", r, e)] = d_row * f
        out[("V_F", "total", e)] = b_tot * f
        out[("depth_mm", "mean", e)] = d_mean * f
    return out


def test_U9_the_dense_part_matches_canonical_samples_one_to_one_with_the_registered_budget_and_units():
    u, ph = _u(), _ph()
    durs = [ph.rnd(3472e-6), ph.rnd(3472e-6)]
    f = lambda t: np.full(19, 1e-3 + 0.01 * t)                                  # noqa: E731
    tC, VC, oC, fC = _m43(durs, 1, 40, f)
    tH, VH, oH, fH = _m43(durs, 2, 20, f)
    sC = u.dense_samples(tC, VC, oC, fC, [40, 40], 40)
    sH = u.dense_samples(tH, VH, oH, fH, [20] * 4, 40)
    assert len(sC["ids"]) == len(sH["ids"]) == 81 and set(sC["ids"]) == set(sH["ids"]) and (0, 0) in sC["ids"]
    assert sC["extra"] == sH["extra"] == 0 and sC["missing"] == []
    e1, e2 = str(durs[0]), str(durs[0] + durs[1])
    eps = [e1, e2]
    n_f = 0.3167
    g = u.dense_part(sH, sC, durs, _bmap(eps), 1.0, n_f, endpoints=eps)
    assert g["state"] == "pass" and g["n_read"] == 81 and g["max_over_b"] <= 1e-9
    # one sample of one row moved by 1.5 b: exceeds, at that canonical ID
    VH2 = VH.copy()
    i = oH[1] + 5                                                               # fine chunk 1, local sample 5 -> parent 0, j = 25
    VH2[i, 3] += 1.5 * 1.111e-5
    sH2 = u.dense_samples(tH, VH2, oH, fH, [20] * 4, 40)
    g = u.dense_part(sH2, sC, durs, _bmap(eps), 1.0, n_f, endpoints=eps)
    assert g["state"] == "exceeds" and {(x["obs"], x["row"], tuple(x["id"])) for x in g["exceed"]} >= {("V_F", 3, (0, 25))}
    # the depth is compared in millimetres: a V change of 0.6 mm of depth on one row exceeds the 0.5556 mm budget
    import w4b2a as a
    dV = 0.6e-3 * n_f * a.r.SEG_W * a.r.SEG_L
    VH3 = VH.copy()
    VH3[i, 7] += dV
    g = u.dense_part(u.dense_samples(tH, VH3, oH, fH, [20] * 4, 40), sC, durs, _bmap(eps, b_row=1.0), 1.0, n_f, endpoints=eps)
    assert g["state"] == "exceeds" and {x["obs"] for x in g["exceed"]} == {"depth_mm"}
    # the budget: at an endpoint its own b; between endpoints the smaller; before the first, the first's
    assert u.dense_budget([(1.0, 2.0), (2.0, 5.0)], 1.0 + 5e-7) == 2.0 and u.dense_budget([(1.0, 2.0), (2.0, 5.0)], 2.0) == 5.0
    assert u.dense_budget([(1.0, 2.0), (2.0, 5.0)], 1.5) == 2.0 and u.dense_budget([(1.0, 7.0), (2.0, 5.0)], 1.5) == 5.0
    assert u.dense_budget([(1.0, 7.0), (2.0, 5.0)], 0.2) == 7.0
    # an offset above 1e-06 d, or a missing sample, makes the part incomplete; an extra terminal sample is excluded and counted
    tH4, VH4, oH4, _ = _m43(durs, 2, 20, f, shift=2e-6)
    assert u.dense_part(u.dense_samples(tH4, VH4, oH4, fH, [20] * 4, 40), sC, durs, _bmap(eps), 1.0, n_f, endpoints=eps)["state"] == "incomplete"
    sH5 = u.dense_samples(tH[:-1], VH[:-1], np.array(list(oH[:-1]) + [oH[-1] - 1]), fH, [20] * 4, 40)
    assert sH5["missing"] and u.dense_part(sH5, sC, durs, _bmap(eps), 1.0, n_f, endpoints=eps)["state"] == "incomplete"
    tH6, VH6, oH6, _ = _m43(durs, 2, 20, f, extra_at=2)
    sH6 = u.dense_samples(tH6, VH6, oH6, fH, [20] * 4, 40)
    assert sH6["extra"] == 1 and u.dense_part(sH6, sC, durs, _bmap(eps), 1.0, n_f, endpoints=eps)["state"] == "pass"
    # strict M43 on both members comes first
    assert u.dense_part(sH, sC, durs, _bmap(eps), 1.0, n_f, endpoints=eps, m43_ok=(True, False))["state"] == "incomplete"
    # Q_K (80 per parent) against Q (40 per parent): Q's (p, j) pairs with Q_K's (p, 2j); Q_K's odd samples are not in the screen
    tQ, VQ, oQ, fQ = _m43(durs, 4, 10, f)
    tK, VK, oK, fK = _m43(durs, 4, 20, f)
    sQ, sK = u.dense_samples(tQ, VQ, oQ, fQ, [10] * 8, 40), u.dense_samples(tK, VK, oK, fK, [20] * 8, 80)
    assert len(sK["ids"]) == 161
    VK2 = VK.copy()
    VK2[oK[0] + 1, 0] += 1.0                                                    # an odd Q_K sample: outside the pairwise screen
    g = u.dense_part(u.dense_samples(tK, VK2, oK, fK, [20] * 8, 80), sQ, durs, _bmap(eps), 1.0 / 3, n_f, endpoints=eps, pair="QK")
    assert g["state"] == "pass" and g["n_read"] == 81


# ---- U10. the comparisons, the envelope, the dominance and the trend (§3.5, §9-7, §9-9, §9-10) -------------------------------------
def test_U10_the_states_the_envelope_the_dominance_and_the_trend():
    u = _u()
    assert u.combine("pass", "pass") == "pass" and u.combine("exceeds", "pass") == "exceeds" and u.combine("pass", "exceeds") == "exceeds"
    assert u.combine("exceeds", "incomplete") == "incomplete" and u.combine("incomplete", "pass") == "incomplete"
    # the envelope: m(o, r) the largest |d|/b of the four checks over all times; beyond above 1 + m, not separable at or below it
    mm = u.margin_map(dict(Kp=[("V_F", 0, "0.29", 0.45), ("V_F", 0, "0.25", 0.10)], Kpp=[("V_F", 0, "0.29", 0.01)],
                           IQ=[("V_F", 0, "0.26", 0.30)], TQ=[("V_F", 0, "0.26", 0.02)]))
    assert mm[("V_F", 0)]["m"] == 0.45 and mm[("V_F", 0)]["by"] == "Kp" and mm[("V_F", 0)]["t"] == "0.29"
    exc = [dict(obs="V_F", row=0, t="0.17", over_b=1.46, part="obs"), dict(obs="V_F", row=0, t="0.21", over_b=1.45, part="obs")]
    ev = u.envelope(exc, mm)
    assert ev["reading"] == "beyond the envelope" and [x["t"] for x in ev["beyond"]] == ["0.17"] and [x["t"] for x in ev["within"]] == ["0.21"]
    assert u.envelope(exc[1:], mm)["reading"] == "within the envelope"
    assert u.envelope([dict(obs="P", row="total", t="0.08", over_b=9.0, part="obs")], mm)["reading"] == "within the envelope"   # unreadable m
    assert u.envelope([], mm)["reading"] == "pass"
    # the dominance convention: 3 x count >= 2 n; empty populations are not read
    assert u.dominance([(0.1, 1.0)] * 2 + [(1.0, 1.0)]) == "coupling-led"
    assert u.dominance([(1.0, 0.1)] * 2 + [(1.0, 1.0)]) == "restart-led"
    assert u.dominance([(0.1, 1.0), (1.0, 0.1), (1.0, 1.0)]) == "mixed"
    assert u.dominance([(0.5, 1.0)] * 2 + [(1.0, 1.0)]) == "coupling-led"                        # equality at 2x counts
    assert u.dominance([]) == "not read (empty)"
    assert u.package_label("coupling-led", "not read (empty)") == "coupling-led" and u.package_label("coupling-led", "restart-led") == "mixed"
    assert u.package_label("not read (empty)", "not read (empty)") == "not read (empty)"
    # the trend: decreasing, reversing beyond b/3, not decreasing; 95 % and no reversal
    assert u.trend_member(2.0, 1.0, 1.0) == "decreasing" and u.trend_member(2.0, -0.3, 1.0) == "decreasing"
    assert u.trend_member(2.0, -0.4, 1.0) == "reversing" and u.trend_member(2.0, 2.0, 1.0) == "not decreasing"
    assert u.trend_member(-2.0, 0.0, 1.0) == "decreasing"
    assert u.trend_pop(["decreasing"] * 19 + ["not decreasing"]) == "decreasing"
    assert u.trend_pop(["decreasing"] * 18 + ["not decreasing"] * 2).startswith("not decreasing")
    assert u.trend_pop(["decreasing"] * 39 + ["reversing"]).startswith("not decreasing")
    assert u.trend_pop([]) == "not read (empty)"
    # the split identity: absolute plus relative tolerance
    assert u.split_ok(c=1.0, h=1.25, rh=1.1, b=0.01) and not u.split_ok(c=1.0, h=1.25, rh=1.1, b=0.01, s_hc=0.2501)


@pytest.mark.skipif(not ARCH, reason="the landed archives are not on this machine")
def test_U10_screen_frac_passes_frac_to_compare_and_keeps_Ds_handling():
    u = _u()
    import w4b2k as k
    E = json.load(open(os.path.join(SRC_K, "W4b2k_E.json")))
    tw = E["runs"]["H32p"]
    import w4b2h as h
    keys = h._archived()["keys"]
    items, base = copy.deepcopy(tw["items"]), copy.deepcopy(tw["items"])
    for x, y_ in zip(items, base):                                               # X = H32' moved by 0.5 b on every comparable item
        v0 = (x.get("values") or {}).get("H32p")
        x["values"] = {"X": (None if v0 is None else float(v0) + 0.5 * float(x["b"]) if x.get("b") else v0)}
        y_["values"] = {"Y": v0}
    a1 = u.screen_frac(items, tw["acc"], "X", None, base, tw["acc"], "Y", None, keys, 1.0)
    a3 = u.screen_frac(items, tw["acc"], "X", None, base, tw["acc"], "Y", None, keys, 1.0 / 3)
    ks = k.screen(items, tw["acc"], "X", None, base, tw["acc"], "Y", None, keys)
    assert a3["state"] == ks["state"] and a3["max_over_b"] == ks["max_over_b"]
    assert a3["state"] == "exceeds" and a1["state"] == "pass" and abs(a1["max_over_b"] - 0.5) <= 1e-9
    bad = u.screen_frac(items, tw["acc"], "X", dict(pass_=False), base, tw["acc"], "Y", None, keys, 1.0)
    assert bad["state"] == "incomplete"


# ---- U11. the boundary diagnostic and R_h's piece identities (§3.9, §9-11, §3.3) -------------------------------------------------------
def test_U11_the_boundary_diagnostic_and_the_piece_identities():
    u = _u()
    host = lambda p, pond, st, sb, ro: dict(press=np.array(p, float), pond=np.array(pond, float), source_total=st, source_booked=sb,   # noqa: E731
                                            runoff_out=ro, satur=np.full(np.shape(p), 0.5))
    ckx = dict(t=0.25, removed_prev={"s0": 1e-4, "s1": 3e-4}, host=host([[[-0.5, -0.4]], [[0.1, 0.0]]], [[0.1, 0.0]], 1.0, 0.9, 0.0))
    cky = dict(t=0.25, removed_prev={"s0": 2e-4, "s1": 3e-4}, host=host([[[-0.5, -0.45]], [[0.1, 0.0]]], [[0.1, 0.02]], 1.2, 0.9, 0.0))
    d = u.boundary_diag(ckx, cky, sump=[(0, 1)], area=2.0)
    assert d["press_max_m"] == pytest.approx(0.05) and d["sump_press_max_m"] == pytest.approx(0.05)
    assert d["pond_L"] == pytest.approx(-0.02 * 2.0 * 1000) and d["pending_L"] == pytest.approx(-0.1) and d["pending_seg_max_L"] == pytest.approx(0.1)
    assert d["source_total_L"] == pytest.approx(-200.0) and d["source_booked_L"] == 0.0
    with pytest.raises(ValueError):
        u.boundary_diag(ckx, dict(cky, t=0.26), sump=[(0, 1)], area=2.0)
    # R_h: the two pieces of every evaluation have byte-identical fields and tile the chunk in base units
    f0 = np.arange(6.0).tobytes()
    ok = u.piece_identities([dict(ev=(4, 0), f0=f0, f1=f0, d0=10416, d1=10417, dt=20833)])
    assert ok["pass_"] and ok["n"] == 1
    assert not u.piece_identities([dict(ev=(4, 0), f0=f0, f1=np.arange(1.0, 7.0).tobytes(), d0=10416, d1=10417, dt=20833)])["pass_"]
    assert not u.piece_identities([dict(ev=(4, 0), f0=f0, f1=f0, d0=10416, d1=10416, dt=20833)])["pass_"]
    assert not u.piece_identities([dict(ev=(4, 0), f0=f0, f1=None, d0=10416, d1=10417, dt=20833)])["pass_"]
    assert not u.piece_identities([])["pass_"]


# ---- U12. the decision: layers and precedence (§9-13) ----------------------------------------------------------------------------------------
def _st(**o):
    base = dict(validity=dict(binding=True, B=True, A=True, N=True, I=True), complete=dict(Cid=True, H=True, Rh=True, Q=True, QK=True, QT=True),
                S_HC="pass", S_QH="pass", R_RC="pass", R_HR="pass", I_Q="pass", T_Q="pass", env=dict(S_HC="pass", S_QH="pass"),
                trend="not read (empty)", dominance="not read (empty)", audits=[], dense_only=False)
    for kk, v in o.items():
        if isinstance(v, dict) and isinstance(base.get(kk), dict):
            base[kk] = dict(base[kk], **v)
        else:
            base[kk] = v
    return base


def test_U12_the_decision_rows_by_precedence():
    u = _u()
    r = u.decision_u(_st())
    assert r["row"] == "pass" and "adequacy review" in r["next"] and r["complete"]
    assert u.decision_u(_st(validity=dict(binding=False)))["row"] == "not current"
    assert u.decision_u(_st(validity=dict(I=False)))["row"] == "incomplete (I)"
    assert u.decision_u(_st(S_QH="incomplete"))["row"] == "incomplete"
    r = u.decision_u(_st(T_Q="exceeds"))
    assert r["row"] == "pass, tolerance unresolved" and "tolerance" in r["next"]
    r = u.decision_u(_st(I_Q="exceeds"))
    assert r["row"] == "pass, inner steps unresolved" and "inner" in r["next"]
    hc = dict(S_HC="exceeds", env=dict(S_HC="beyond the envelope"))
    r = u.decision_u(_st(trend="decreasing", dominance="coupling-led", **hc))
    assert r["row"] == "too coarse, decreasing" and "coupling" in r["next"]
    assert "carry-rule" in u.decision_u(_st(trend="decreasing", dominance="restart-led", **hc))["next"]
    assert "no selection" in u.decision_u(_st(trend="decreasing", dominance="mixed", **hc))["next"]
    assert "no selection" in u.decision_u(_st(trend="decreasing", dominance="not read", R_RC="incomplete", **hc))["next"]
    assert u.decision_u(_st(trend="not decreasing (3 of 40)", **hc))["row"] == "too coarse, no trend"
    assert u.decision_u(_st(S_HC="exceeds", env=dict(S_HC="within the envelope")))["row"] == "not separable"
    r = u.decision_u(_st(S_QH="exceeds", env=dict(S_QH="beyond the envelope")))
    assert r["row"] == "later sensitivity" and "non-monotonic" not in r["reading"]
    r = u.decision_u(_st(audits=["the clock of Q: arithmetic mismatch"]))
    assert r["row"] == "pass" and not r["complete"] and r["audits"]


# ---- U13. the order (§1, §9-18) ---------------------------------------------------------------------------------------------------------
def _ok_env(u, monkeypatch, launched):
    monkeypatch.setattr(u, "power", lambda: dict(source="AC", text="AC", at="t"))
    monkeypatch.setattr(u, "_require_manifest", lambda out_, stage: dict(pass_=True))
    monkeypatch.setattr(u, "_call_gate_now", lambda arm: dict(pass_=True, why=[], expected=dict(args=[], kw={})))
    monkeypatch.setattr(u, "_disk_ok", lambda out_: dict(pass_=True, free_gb=100.0))

    def launch(out, arm, expected, log=print):
        launched.append(arm)
        raise RuntimeError("launched")
    monkeypatch.setattr(u, "_guarded_arm_run", launch)


def test_U13_the_order_fresh_directories_and_no_second_launch(tmp_path, monkeypatch):
    u = _u()
    launched = []
    _ok_env(u, monkeypatch, launched)
    out = str(tmp_path / "o")
    os.makedirs(out)
    with pytest.raises(SystemExit, match="B"):
        u.stage_A(out, log=quiet)
    with pytest.raises(SystemExit, match="B"):
        u.stage_run(out, "Cid", log=quiet)
    I._jw(out, "W4b2u_B5", dict(all_pass=True))
    with pytest.raises(SystemExit, match="A"):
        u.stage_run(out, "Cid", log=quiet)
    with pytest.raises(SystemExit, match="A"):
        u.stage_N(out, log=quiet)
    I._jw(out, "W4b2u_A", dict(pass_=False))
    with pytest.raises(SystemExit, match="A"):
        u.stage_run(out, "Cid", log=quiet)
    os.remove(os.path.join(out, "W4b2u_A.json"))
    I._jw(out, "W4b2u_A", dict(pass_=True))
    os.makedirs(os.path.join(out, "Cid"))
    with pytest.raises(SystemExit, match="exists"):                                          # a partial directory, no stage JSON
        u.stage_run(out, "Cid", log=quiet)
    os.rmdir(os.path.join(out, "Cid"))
    with pytest.raises(RuntimeError, match="launched"):
        u.stage_run(out, "Cid", log=quiet)
    R = json.load(open(os.path.join(out, "W4b2u_Cid.json")))
    assert "launched" in R["outcome"] and R["power_end"]
    with pytest.raises(SystemExit, match="exists"):
        u.stage_run(out, "Cid", log=quiet)
    for arm in ("H", "Rh", "Q", "QK", "QT"):
        with pytest.raises(SystemExit, match="gate I2"):
            u.stage_run(out, arm, log=quiet)
    I._jw(out, "W4b2u_I", dict(pass_=True))                                                # §8-5: the fine arms follow I2, not I
    with pytest.raises(SystemExit, match="gate I2"):
        u.stage_run(out, "H", log=quiet)
    I._jw(out, "W4b2u_I2", dict(pass_=False))
    with pytest.raises(SystemExit, match="gate I2"):
        u.stage_run(out, "H", log=quiet)
    o2 = str(tmp_path / "o2")
    for key, rec in (("W4b2u_B5", dict(all_pass=True)), ("W4b2u_A", dict(pass_=True)), ("W4b2u_I2", dict(pass_=True))):
        I._jw(o2, key, rec)
    with pytest.raises(SystemExit, match="N"):
        u.stage_run(o2, "Rh", log=quiet)                                                     # R_h waits for N
    with pytest.raises(RuntimeError, match="launched"):
        u.stage_run(o2, "H", log=quiet)
    I._jw(o2, "W4b2u_N", dict(pass_=True))
    with pytest.raises(RuntimeError, match="launched"):
        u.stage_run(o2, "Rh", log=quiet)
    assert launched == ["Cid", "H", "Rh"]
    # I needs C_id and its meter; E needs every launched run ended and every run with an endpoint metered
    o3 = str(tmp_path / "o3")
    I._jw(o3, "W4b2u_B5", dict(all_pass=True))
    with pytest.raises(SystemExit, match="has not run"):
        u.stage_I(o3, log=quiet)
    I._jw(o3, "W4b2u_Cid", dict(reached=[0.083328]))
    with pytest.raises(SystemExit, match="meter"):
        u.stage_I(o3, log=quiet)
    I._jw(o3, "W4b2u_H", dict(reached=[0.083328]))
    with pytest.raises(SystemExit, match="meter"):
        u.stage_E(o3, log=quiet)
    os.makedirs(os.path.join(o3, "M_H"))
    with pytest.raises(SystemExit, match="exists"):
        u.stage_M(o3, "H", log=quiet)


# ---- U14. the power gate, main and the binding (§1, §9-16) ----------------------------------------------------------------------------
def test_U14_the_power_gate_main_the_disk_check_and_the_binding(tmp_path, monkeypatch):
    u = _u()
    monkeypatch.setattr(u, "power", lambda: dict(source="battery", text="Now drawing from 'Battery Power'", at="t"))
    with pytest.raises(SystemExit, match="AC"):
        u.stage_B(str(tmp_path / "b"), log=quiet)
    out = str(tmp_path / "o")
    for key, rec in (("W4b2u_B5", dict(all_pass=True)), ("W4b2u_A", dict(pass_=True))):
        I._jw(out, key, rec)
    monkeypatch.setattr(u, "_require_manifest", lambda out_, stage: dict(pass_=True))
    monkeypatch.setattr(u, "_call_gate_now", lambda arm: dict(pass_=True, why=[], expected={}))
    monkeypatch.setattr(u, "_disk_ok", lambda out_: dict(pass_=True, free_gb=100.0))
    monkeypatch.setattr(u, "_guarded_arm_run", lambda *a, **kw: (_ for _ in ()).throw(RuntimeError("launched")))
    with pytest.raises(SystemExit, match="AC"):
        u.stage_run(out, "Cid", log=quiet)
    assert not os.path.exists(os.path.join(out, "W4b2u_Cid.json"))
    with pytest.raises(RuntimeError, match="launched"):
        u.stage_run(out, "Cid", log=quiet, deviation="8-9")
    assert json.load(open(os.path.join(out, "W4b2u_Cid.json")))["power"]["deviation"] == "8-9"
    # the disk check refuses a launch below 60 GB free
    monkeypatch.setattr(u, "power", lambda: dict(source="AC", text="AC", at="t"))
    monkeypatch.setattr(u, "_disk_ok", lambda out_: dict(pass_=False, free_gb=12.0))
    o2 = str(tmp_path / "o2")
    for key, rec in (("W4b2u_B5", dict(all_pass=True)), ("W4b2u_A", dict(pass_=True))):
        I._jw(o2, key, rec)
    with pytest.raises(SystemExit, match="disk"):
        u.stage_run(o2, "Cid", log=quiet)
    assert u._disk_free_gb(str(tmp_path)) > 0
    seen = []
    for stage, fn, extra in (("B", "stage_B", []), ("B2", "stage_B", []), ("N", "stage_N", []), ("Cid", "stage_run", []), ("H", "stage_run", []),
                             ("M", "stage_M", ["--arm", "Q"])):
        monkeypatch.setattr(u, fn, lambda *a, deviation=None, **kw: seen.append(deviation))
        monkeypatch.setattr(sys, "argv", ["w4b2u.py", "--stage", stage, "--out", str(tmp_path / "x"), "--battery-deviation", f"d-{stage}"] + extra)
        u.main()
    assert seen == ["d-B", "d-B2", "d-N", "d-Cid", "d-H", "d-M"]
    # the binding: the manifest's inventories as well as their hashes (a missing required file is detected)
    a, b = tmp_path / "a.json", tmp_path / "b.npz"
    a.write_text("{}")
    b.write_bytes(b"x")
    inv = u.inventory([str(a), str(b)])
    assert u.inventory_verify(inv)["pass_"]
    b.write_bytes(b"y")
    v = u.inventory_verify(inv)
    assert not v["pass_"] and v["changed"] == [str(b)]
    b.unlink()
    v = u.inventory_verify(inv)
    assert not v["pass_"] and v["missing"] == [str(b)]



# ---- U15. the predictions, clause by clause (§3.12, §9-14) ----------------------------------------------------------------------------------
def test_U15_each_prediction_by_its_clauses_with_unread_evidence_and_readable_gate_failures():
    u = _u()
    assert u.score_P("P1", dict(B_pass=True))["hit"] is True and u.score_P("P1", dict(B_pass=False))["hit"] is False
    assert u.score_P("P3", dict(I_pass=False))["hit"] is False and u.score_P("P3", dict(I_pass=None))["hit"] is None
    arms = {a: dict(D=True, acceptance=True, V=True, M40=True, M43=True, rung0=True) for a in ("H", "Rh", "Q", "QK", "QT")}
    assert u.score_P("P4", dict(arms=arms))["hit"] is True
    a2 = copy.deepcopy(arms)
    a2["Q"]["M43"] = False
    assert u.score_P("P4", dict(arms=a2))["hit"] is False
    a3 = copy.deepcopy(arms)
    a3["QK"]["V"] = None
    assert u.score_P("P4", dict(arms=a3))["hit"] is None
    cl = {a: dict(state="as predicted", steps=STEPS[a]) for a in ("H", "Rh", "Q", "QK", "QT")}
    assert u.score_P("P5", dict(arms=cl))["hit"] is True
    c2 = copy.deepcopy(cl)
    c2["H"]["state"] = "a realized host-step sequence departure at native run 9"
    assert u.score_P("P5", dict(arms=c2))["hit"] is False
    for vf, want in ((1.5, True), (6.0, True), (np.nextafter(1.5, 0), False), (6.0000001, False)):
        assert u.score_P("P6", dict(state="exceeds", vf_total_167_L=vf))["hit"] is want, vf
    assert u.score_P("P6", dict(state="pass", vf_total_167_L=3.0))["hit"] is False
    assert u.score_P("P6", dict(state="incomplete", vf_total_167_L=3.0))["hit"] is None
    assert u.score_P("P7", dict(trend="decreasing", median=0.5, n_pop=10))["hit"] is True
    assert u.score_P("P7", dict(trend="decreasing", median=0.5, n_pop=0))["hit"] is None
    assert u.score_P("P7", dict(trend="decreasing", median=0.71, n_pop=10))["hit"] is False
    assert u.score_P("P9", dict(label="coupling-led"))["hit"] is True and u.score_P("P9", dict(label="not read"))["hit"] is None
    assert u.score_P("P10", dict(complete=True, obs_state="pass", dense_rows_in_window=[3]))["hit"] is True
    assert u.score_P("P10", dict(complete=True, obs_state="pass", dense_rows_in_window=[]))["hit"] is False
    assert u.score_P("P10", dict(complete=True, obs_state="exceeds", dense_rows_in_window=[3]))["hit"] is False
    assert u.score_P("P11", dict(complete=True, max_over_b=0.05))["hit"] is True
    assert u.score_P("P11", dict(complete=True, max_over_b=np.nextafter(0.05, 1)))["hit"] is False
    assert u.score_P("P11", dict(complete=True, max_over_b=float("nan")))["hit"] is None
    br = {r: (-0.01, -0.001) for r in range(4, 17)}
    assert u.score_P("P13", dict(covered=True, brackets=br))["hit"] is True
    b2 = {**br, 9: (2e-6, 0.004)}
    assert u.score_P("P13", dict(covered=True, brackets=b2))["hit"] is False
    b3 = {**br, 9: (-0.002, 0.002)}
    assert u.score_P("P13", dict(covered=True, brackets=b3))["hit"] is None
    assert u.score_P("P13", dict(covered=False, brackets=br))["hit"] is None
    assert sorted(u.PREDICTIONS) == [f"P{n}" for n in (1, 10, 11, 12, 13, 2, 3, 4, 5, 6, 7, 8, 9)]


# ---- U16. the meter deadlines and R_h's pieces (§2.4, §8-1) ---------------------------------------------------------------------------------
def _syn_npz(d, n=2, pieces=False):
    os.makedirs(d, exist_ok=True)
    rows = [dict(chunk=c, name=f"c{c:04d}" + ("p1" if pieces else "") + "a0", dt=0.003472, t0=c * 0.003472, resid_ss=1e-9) for c in range(n)]
    pr = [dict(chunk=c, piece=p, name=f"c{c:04d}p{p}a0", dt=0.001736, t0=c * 0.003472 + p * 0.001736, resid_ss=5e-10) for c in range(n) for p in range(2)]
    extra = dict(piece_rows=json.dumps(pr)) if pieces else {}
    np.savez(os.path.join(d, "coupled.npz"), rows=json.dumps(rows), times=np.array([0.003472 * c for c in range(n + 1)]), **extra)


def test_U16_the_meter_deadlines_and_R_hs_pieces_are_metered_and_aggregated(tmp_path, monkeypatch):
    u = _u()
    import w4b2k as k
    import w4b2q as q
    assert u.M_DEADLINE_S == dict(Cid=900.0, H=900.0, Rh=900.0, Q=1800.0, QK=1800.0, QT=1800.0)
    monkeypatch.setattr(u, "power", lambda: dict(source="AC", text="AC", at="t"))
    monkeypatch.setattr(u, "_require_manifest", lambda out_, stage: dict(pass_=True))
    seen = {}

    def rs(out, label, wd, rows, n, tm, g, reg, gates, deadline, clock=None, log=print, booked=False):
        seen.update(label=label, n=n, names=[r["name"] for r in rows[:n]], deadline=deadline - clock(), booked=booked)
        recs = [dict(k=i, name=r["name"], complete=True, stalled=False, resid_ss_meter=1e-10 * (i + 1), c_R=2e-11 * (i + 1), steps=3,
                     logs=dict(equal=True), norms=dict(state="pass"), I1=dict(pass_=True, exact=True, max_dp=0.0, steps_equal=True),
                     I2=dict(pass_=True, diffs={"x": 0.0}, closure_diff=0.0, sub_bnd_out=0.0)) for i, r in enumerate(rows[:n])]
        meters = [dict(dt=np.full(3, 1e-4), t=np.cumsum(np.full(3, 1e-4)), cmap=np.ones((2, 2)), vface=np.zeros((3, 2)),
                       dom={"c_sum": np.full(3, 1.0)}, cls={"c_R": np.full((3, 19), 0.5)}) for _ in rows[:n]]
        return recs, meters, dict(deadline_hit=False, n=n, n_done=n, wall_s=1.0)
    monkeypatch.setattr(k, "replay_set", rs)
    monkeypatch.setattr(u, "_geom", lambda: (None, None))
    out = str(tmp_path / "o")
    I._jw(out, "W4b2u_B5", dict(all_pass=True))
    I._jw(out, "W4b2u_Q", dict(reached=[0.003472, 0.006944]))
    _syn_npz(os.path.join(out, "Q"))
    u.stage_M(out, "Q", log=quiet)
    assert seen["label"] == "M_Q" and seen["n"] == 2 and 1799.0 < seen["deadline"] <= 1800.0 and seen["booked"] is True
    I._jw(out, "W4b2u_Rh", dict(reached=[0.003472, 0.006944]))
    _syn_npz(os.path.join(out, "Rh"), pieces=True)
    u.stage_M(out, "Rh", log=quiet)
    assert seen["n"] == 4 and seen["names"] == ["c0000p0a0", "c0000p1a0", "c0001p0a0", "c0001p1a0"] and 899.0 < seen["deadline"] <= 900.0
    M = json.load(open(os.path.join(out, "W4b2u_M_Rh.json")))
    assert M["n"] == 4 and M["metered"] == 4 and M["n_coupled"] == 2
    assert M["resid_ss_coupled"] == pytest.approx([1e-10 + 2e-10, 3e-10 + 4e-10])
    assert M["c_R_coupled"] == pytest.approx([2e-11 + 4e-11, 6e-11 + 8e-11])                    # §8-7: c_R is a float per record
    zc = np.load(os.path.join(out, "M_Rh_meter.npz"))
    assert sorted({f.split("_")[0] for f in zc.files}) == ["c0000", "c0001"]
    assert zc["c0000_dt"].size == 6 and zc["c0000_t"].tolist() == pytest.approx([1e-4, 2e-4, 3e-4, 0.001736 + 1e-4, 0.001736 + 2e-4, 0.001736 + 3e-4])
    assert zc["c0000_cmap"].tolist() == [[2.0, 2.0], [2.0, 2.0]]
    assert os.path.exists(os.path.join(out, "M_Rh_pieces_meter.npz"))


# ---- U17. stage N's comparison (§9-3) ---------------------------------------------------------------------------------------------------------
def test_U17_stage_Ns_comparison_needs_identical_outputs_tables_and_sums():
    u = _u()
    a = dict(press=[b"abc", b"def"], steps=[[1e-5, 2e-5], [2e-5, 1e-5]], removed=np.array([1.0, 2.0]), inflow=np.zeros(2),
             source_total=3.0, source_booked=2.5)
    assert u.n_compare(a, copy.deepcopy(a))["pass_"]
    b = copy.deepcopy(a)
    b["press"][1] = b"deg"
    assert not u.n_compare(a, b)["pass_"]
    b = copy.deepcopy(a)
    b["steps"][0][1] *= 1.0000001
    assert not u.n_compare(a, b)["pass_"]
    b = copy.deepcopy(a)
    b["removed"] = b["removed"] * (1 + 1e-10)
    assert not u.n_compare(a, b)["pass_"]
    b = copy.deepcopy(a)
    b["source_booked"] = 2.5 * (1 + 1e-14)
    assert u.n_compare(a, b)["pass_"]


# ---- integration: H32''s archive through the adapters ---------------------------------------------------------------------------------------
@pytest.mark.skipif(not ARCH, reason="the landed archives are not on this machine")
def test_integration_H32ps_archive_through_every_adapter():
    u, ph = _u(), _ph()
    import w4b2z as z
    wd = os.path.join(SRC_K, "H32p")
    A = json.load(open(os.path.join(SRC_Y, "W4b2y_A.json")))
    durs = [float(x) for x in A["durations"]]
    recs = u.booked_native(wd, "Cid", durs)
    old = z.booked_records(wd)
    assert len(recs) == 80 and [r["name"] for r in recs] == [r["name"] for r in old]
    assert [r["steps"] for r in recs] == [r["steps"] for r in old] and [r["seed"] for r in recs] == [r["seed"] for r in old]
    assert all(r["cap"] == ph.rnd(durs[n] * (1.0 / 32)) for n, r in enumerate(recs))
    ch = u.chain_parent(u.fine_schedule(durs, 1), durs, 32)
    ev = z.evaluations(wd, [r["name"] for r in old])
    cr = u.clock_reading_u(ch, recs, evals=ev, acceptance="accepted")
    assert cr["state"] == "as predicted" and sum(len(r["steps"]) for r in recs) == 2723
    # strict M43 with per-chunk substeps (40 on every chunk), and its dense samples
    zz = np.load(os.path.join(wd, "coupled.npz"), allow_pickle=True)
    m = u.m43_check_u(zz, [40] * 80)
    assert m["pass_"] and m["chunks"] == 80
    s = u.dense_samples(zz["m43_t"], zz["m43_V"], zz["m43_off"], u.fine_schedule(durs, 1), [40] * 80, 40)
    assert len(s["ids"]) == 3201 and s["extra"] == 0 and not s["missing"]
    # D's generic rules on H32''s own decks (its own parents as references) pass
    import pf_logs
    import glob
    rows = json.loads(str(zz["rows"]))
    refs = {int(r["chunk"]): pf_logs.read_pfidb(os.path.join(wd, f"{r['name']}.pfidb")) for r in rows}
    decks = {os.path.basename(p)[:-len(".pfidb")]: pf_logs.read_pfidb(p) for p in sorted(glob.glob(os.path.join(wd, "c*.pfidb")))}
    last = {nm: float(pf_logs.last_dt(os.path.join(wd, f"{nm}.out.log"))) for nm in decks}
    srcs = {f for f in os.listdir(wd) if f.startswith("src") and f.endswith(".pfb")}
    g = u.deck_gate_u(decks, fine=u.fine_schedule(durs, 1), durs=durs, ref_decks=refs, booked=[r["name"] for r in rows], last=last, srcs=srcs,
                      factor=0.001, fh=1.0 / 32, split=1)
    assert g["pass_"] and g["n_decks"] == 275, g["why"]


# ---- U18. §8-5: B2 and I2 ------------------------------------------------------------------------------------------------------------------
def test_U18_B2_needs_B_and_unchanged_shared_code_and_I2_needs_the_registered_I(tmp_path, monkeypatch):
    u = _u()
    monkeypatch.setattr(u, "power", lambda: dict(source="AC", text="AC", at="t"))
    out = str(tmp_path / "o")
    os.makedirs(out)
    with pytest.raises(SystemExit, match="B has not passed"):
        u.stage_B(out, log=quiet, key="B2")
    I._jw(out, "W4b2u_B", dict(all_pass=True, provenance=dict(git_head="abc")))
    monkeypatch.setattr(u, "_shared_since", lambda rev: ["network/pids_network/sidecar/coupler.py"])
    with pytest.raises(SystemExit, match="shared"):
        u.stage_B(out, log=quiet, key="B2")
    assert not os.path.exists(os.path.join(out, "W4b2u_B2.json"))
    I._jw(out, "W4b2u_B5", dict(all_pass=True))
    with pytest.raises(SystemExit, match="registered I"):
        u.stage_I(out, log=quiet, key="I2")
    assert u.STAGE_JSON["I2"] == "W4b2u_I2" and u.STAGE_JSON["B2"] == "W4b2u_B2"
    assert u._STREAM_HDR_FREE == ("created",)


# ---- U19-U21. §8-7: the no-solve terminal step, the norm gate, M2 ------------------------------------------------------------------------------
_BLK = """KINSOL starting step for time {t}
scsteptol used:        1e-16 
fnormtol  used:        1e-09 
KINSolInit nni=    0  fnorm=      2.005601106488691e-05  nfe=     1 
KINSol nni=    1 fnorm=      8.508519223967224e-08 nfe=     2
KINSol nni=    2 fnorm=      {p} nfe=     3
KINSol return value 1
---KINSOL_SUCCESS

-------------------------------------------------- 
                    Iteration             Total
Nonlin. Its.:               2                16
Lin. Its.:                  4                38
Func. Evals.:               3                24
--------------------------------------------------

"""
_NOSOLVE = """KINSOL starting step for time {t}
scsteptol used:        1e-16 
fnormtol  used:        1e-09 

-------------------------------------------------- 
                    Iteration             Total
Nonlin. Its.:               0                16
Lin. Its.:                  4                42
Func. Evals.:               {fe}                24
--------------------------------------------------
"""


def test_U19_the_no_solve_terminal_step_is_read_only_under_its_five_conditions():
    u = _u()
    import w4b2k as k
    good = _BLK.format(t="0.000889", p="7.386348151911494e-11") + _BLK.format(t="0.001016", p="7.4e-11") + _NOSOLVE.format(t="0.001016", fe=0)
    assert k.history(good)["bad"] == [2]                                          # the inherited reader: bad
    hh = u.history_u(good, last_dt=2.168404e-19)
    assert hh["bad"] == [] and hh["blocks"][-1]["kind"] == "success" and hh["blocks"][-1]["code"] == "no solve" and hh["blocks"][-1]["nni"] == 0
    assert hh["blocks"][-1]["final"] is None and hh["blocks"][-1]["tol"] == 1e-09 and hh["blocks"][:2] == k.history(good)["blocks"][:2]
    assert u.history_u(good)["bad"] == []                                          # the text condition: the same printed time as before
    assert u.history_u(good, last_dt=1e-5)["bad"] == [2]                           # a step above the epsilon
    assert u.history_u(good, last_dt=2e-6)["bad"] == [2]
    not_last = _BLK.format(t="0.000889", p="7e-11") + _NOSOLVE.format(t="0.000889", fe=0) + _BLK.format(t="0.001016", p="7e-11")
    assert u.history_u(not_last, last_dt=2e-19)["bad"] == [1]
    one_fe = _BLK.format(t="0.001016", p="7e-11") + _NOSOLVE.format(t="0.001016", fe=1)
    assert u.history_u(one_fe, last_dt=2e-19)["bad"] == [1]
    moved = _BLK.format(t="0.000889", p="7e-11") + _NOSOLVE.format(t="0.001016", fe=0)
    assert u.history_u(moved)["bad"] == [1]                                        # the time advanced at print precision
    no_tol = _BLK.format(t="0.001016", p="7e-11") + _NOSOLVE.format(t="0.001016", fe=0).replace("fnormtol  used:        1e-09 \n", "")
    assert u.history_u(no_tol, last_dt=2e-19)["bad"] == [1]


def test_U20_the_norm_gate_skips_only_the_print_check_on_a_no_solve_step():
    u = _u()
    text = _BLK.format(t="0.000889", p="1e-10") + _NOSOLVE.format(t="0.000889", fe=0)
    seq = dict(ok=True, failures=[0, 0])
    ok = u.norms_core_u(text, 2, seq, 1e-9, [np.array([1e-10]), np.array([5e-10])], (1,))
    assert ok["state"] == "pass", ok
    bad = u.norms_core_u(text, 2, seq, 1e-9, [np.array([1e-10]), np.array([2e-9])], (1,))
    assert bad["state"] == "fails" and bad["n_inf_bad"] == 1
    import w4b2k as k
    assert k._norms_core(text, 2, seq, 1e-9, [np.array([1e-10]), np.array([5e-10])], (1,))["state"] == "incomplete (history)"
    plain = _BLK.format(t="0.000889", p="1e-10")                                    # without a no-solve block: the inherited reading
    assert u.norms_core_u(plain, 1, dict(ok=True, failures=[0]), 1e-9, [np.array([1e-10])], (1,)) == \
        k._norms_core(plain, 1, dict(ok=True, failures=[0]), 1e-9, [np.array([1e-10])], (1,))


def test_U21_M2_needs_the_registered_meter_a_fresh_directory_and_E_reads_it(tmp_path, monkeypatch):
    u = _u()
    monkeypatch.setattr(u, "power", lambda: dict(source="AC", text="AC", at="t"))
    monkeypatch.setattr(u, "_require_manifest", lambda out_, stage: dict(pass_=True))
    out = str(tmp_path / "o")
    I._jw(out, "W4b2u_B5", dict(all_pass=True))
    I._jw(out, "W4b2u_Q", dict(reached=[0.374982]))
    with pytest.raises(SystemExit, match="registered meter"):
        u.stage_M(out, "Q", log=quiet, key="M2")
    I._jw(out, "W4b2u_M_Q", dict(n=1))
    os.makedirs(os.path.join(out, "M2_Q"))
    with pytest.raises(SystemExit, match="exists"):
        u.stage_M(out, "Q", log=quiet, key="M2")
    assert u._meter_rec(out, "Q") == dict(n=1) and u._meter_npz(out, "Q").endswith("M_Q_meter.npz")
    I._jw(out, "W4b2u_M2_Q", dict(n=2))
    assert u._meter_rec(out, "Q") == dict(n=2) and u._meter_npz(out, "Q").endswith("M2_Q_meter.npz")
    assert u.STAGE_JSON["B3"] == "W4b2u_B3"


# ==== the landed review (validation/sanity/W4b-2u_critical_review__2026-11-12.md): U22-U30, written before their code ==================
def test_U22_the_no_solve_rule_rejects_contradictory_failure_evidence_and_nonpositive_steps():
    u = _u()
    good = _BLK.format(t="0.000889", p="7e-11") + _NOSOLVE.format(t="0.001016", fe=0).replace("0.001016", "0.000889")
    assert u.history_u(good, last_dt=2e-19)["bad"] == []
    failed = good.rstrip("\n") + "\nKINSol return value -1\n"                       # review §3: an explicit failure return
    assert u.history_u(failed, last_dt=2e-19)["bad"] == [1]
    err = good.rstrip("\n") + "\nERROR: KINSol failed\n"
    assert u.history_u(err, last_dt=2e-19)["bad"] == [1]
    for bad_dt in (0.0, -1e-20, float("nan")):
        assert u.history_u(good, last_dt=bad_dt)["bad"] == [1], bad_dt
    bad_tol = good.replace("fnormtol  used:        1e-09 \n", "fnormtol  used:        nan \n")
    bad_tol = bad_tol[:bad_tol.rfind("fnormtol")] + bad_tol[bad_tol.rfind("fnormtol"):]
    parts = good.split("KINSOL starting step")
    nan_last = "KINSOL starting step".join(parts[:-1]) + "KINSOL starting step" + parts[-1].replace("1e-09", "nan")
    assert u.history_u(nan_last, last_dt=2e-19)["bad"] == [1]


def test_U23_M45_keeps_piece_1s_terminal_face_rates_and_rolls_back_an_aggregation_error(monkeypatch, tmp_path):
    host, nv, cfg, top, src, ph = _split_host(monkeypatch, tmp_path / "a")
    faces = lambda v: {"3,4": {"x_lo": v, "x_hi": -v, "z_lo": 2 * v}}          # noqa: E731 -- the nested schema (cell -> face -> rate)
    p0 = dict(net_top_in=1.0, source_in=1.0, dS=1.0, dPond=0.0, overland_out=0.0, resid=0.0, source_booked=1.0, deviation_in=0.0, dS_ss=0.0,
              resid_ss=0.0, over_total=0.0, dS_sump_soil=0.0, edge_out=[0.0], t0=0.1, dt=0.001, name="c0004p0a0", chunk=4, dry_out=0,
              pond_sump=[0.0], sump_soil=1.0, p_top_min_sump=-0.1, faces_top=faces(1.0), faces_col=faces(3.0), store_top_before={"3,4": 5.0},
              store_top={"3,4": 6.0}, piece=0, dry_out_piece=0)
    p1 = dict(p0, t0=0.101, name="c0004p1a0", faces_top=faces(2.0), faces_col=faces(4.0), store_top_before={"3,4": 6.0}, store_top={"3,4": 7.0},
              piece=1)
    agg = ph.ParFlowHost._aggregate_pieces(p0, p1, 0.002)
    assert agg["faces_top"] == faces(2.0) and agg["faces_col"] == faces(4.0)         # terminal rates: piece 1's
    assert agg["store_top_before"] == {"3,4": 5.0} and agg["store_top"] == {"3,4": 7.0} and agg["source_in"] == 2.0 and agg["dt"] == 0.002
    # an aggregation error after both pieces leaves the host as before the chunk (atomic)
    before = dict(t=host.t, k=host.k, rows=len(host.rows), pr=len(host.piece_rows), att=len(host.attempts), dt0=host.dt0)
    monkeypatch.setattr(ph.ParFlowHost, "_aggregate_pieces", staticmethod(lambda a, b, d: (_ for _ in ()).throw(TypeError("boom"))))
    with pytest.raises(TypeError, match="boom"):
        host.run_chunk(ph.rnd(3472e-6), top, src)
    assert dict(t=host.t, k=host.k, rows=len(host.rows), pr=len(host.piece_rows), att=len(host.attempts), dt0=host.dt0) == before


def test_U24_the_piece_meters_aggregate_by_identity_keeping_a_missing_chunk_in_place():
    u = _u()
    m = lambda v: dict(dt=np.full(2, 1e-4), t=np.array([1e-4, 2e-4]), cmap=np.full((1, 1), v), vface=np.zeros((2, 1)), dom={"c_sum": np.ones(2)},   # noqa: E731
                       cls={"c_R": np.ones((2, 19))})
    rows = [dict(chunk=c, piece=p, dt=0.001) for c in range(3) for p in range(2)]
    agg = u._aggregate_meters(rows, [m(1.0), m(1.0), None, m(1.0), m(1.0), m(2.0)])
    assert len(agg) == 3 and agg[1] is None and agg[0]["cmap"].tolist() == [[2.0]] and agg[2]["cmap"].tolist() == [[3.0]]
    with pytest.raises(ValueError, match="piece"):
        u._aggregate_meters(rows[:2] + [rows[1]] + rows[3:], [m(1.0)] * 6)              # a duplicate piece
    with pytest.raises(ValueError, match="piece"):
        u._aggregate_meters([rows[1], rows[0]] + rows[2:], [m(1.0)] * 6)                # out of order
    with pytest.raises(ValueError, match="piece"):
        u._aggregate_meters(rows[:3] + rows[4:], [m(1.0)] * 5)                          # a missing piece row


def test_U25_the_evaluation_inventory_reads_piece_names_and_the_no_solve_rule(tmp_path):
    u = _u()
    d = tmp_path / "run"
    d.mkdir()
    tab = "Sequence #       Time         \\\\Delta t         Dumpfile #   Recompute?\n----------   ------------   ------------ -     ----------   ----------\n"
    rows_ = "  000000     0.000000e+00   0.000000e+00 i       000000          n\n  000001     8.890000e-04   8.890000e-04 p       000001          y\n" \
            "  000002     8.890000e-04   2.168404e-19 f                       y\n"
    good = _BLK.format(t="0.000889", p="7e-11") + _NOSOLVE.format(t="0.000889", fe=0)
    for nm, txt in (("c0294r2a0", good), ("c0065r2p0a0d1", _BLK.format(t="0.000889", p="7e-11"))):
        (d / f"{nm}.pfidb").write_text("0\n")
        (d / f"{nm}.out.kinsol.log").write_text(txt)
        (d / f"{nm}.out.log").write_text(tab.replace("\\\\", "\\") + rows_)
    ev = {x["name"]: x for x in u.evaluations_u(str(d), ["c0294r2a0"])}
    assert ev["c0294r2a0"]["n_bad"] == 0 and ev["c0294r2a0"]["n_fail"] == 0 and ev["c0294r2a0"]["booked"] is True
    assert (ev["c0065r2p0a0d1"]["k"], ev["c0065r2p0a0d1"]["piece"], ev["c0065r2p0a0d1"]["m"]) == (65, 0, 1)
    fp = u.z.failures_part(list(ev.values()))
    assert fp["dump_retries"]["discarded"] == ["c0065r2p0a0d1"] and fp["booked"]["n_bad"] == 0


def test_U26_booked_native_gives_a_fine_chunk_its_index_within_the_parent():
    u = _u()
    durs = [0.003472, 0.003472]
    fine = u.fine_schedule(durs, 2)
    assert [u._piece_of(dict(piece=None), fine, c) for c in range(4)] == [0, 1, 0, 1]
    assert u._piece_of(dict(piece=1), u.fine_schedule(durs, 1), 0) == 1


def test_U27_the_caffeinate_detector_reads_the_assertion_made_on_behalf_of_this_process(monkeypatch):
    u = _u()
    pid = os.getpid()
    out = f"""   pid 9(caffeinate): [0x1] 00:00:02 PreventSystemSleep named: "caffeinate command-line tool"
\tDetails: caffeinate asserting on behalf of 'python' (pid {pid})"""
    assert u._assertion_for(pid, out)["asserted"] is True
    assert u._assertion_for(pid, out.replace(f"(pid {pid})", "(pid 1)"))["asserted"] is False


def test_U28_the_binding_requires_every_expected_input_and_the_summary_reconciles_its_decision(tmp_path):
    u = _u()
    a = tmp_path / "a.json"
    a.write_text("{}")
    inv = u.inventory([str(a), str(tmp_path / "never_written.json")])
    v = u.inventory_verify(inv)
    assert not v["pass_"] and v["missing"] == [str(tmp_path / "never_written.json")]       # an absent file is recorded, never skipped
    assert not u.inventory_verify(None)["pass_"] and not u.inventory_verify({})["pass_"]
    dec = dict(row="too coarse, no trend", complete=True)
    r = u.reconcile_decision(dec, dict(B3=True, A=True, I2=True, N=True, E=True))
    assert r["row"] == "too coarse, no trend" and r["complete"] is True
    r = u.reconcile_decision(dec, dict(B3=True, A=True, I2=False, N=True, E=True))
    assert r["row"] == "not current" and r["complete"] is False and r["historical"] == dec
    assert u.reconcile_decision(dec, dict(B3=True, A=True, I2=None, N=True, E=True))["row"] == "not current"


def test_U29_the_decision_and_the_envelope_treat_missing_evidence_as_missing():
    u = _u()
    r = u.decision_u(_st(I_Q="incomplete"))
    assert r["row"] != "pass" and "unread" in r["row"] and not r["complete"]
    r = u.decision_u(_st(validity=dict(A=None)))
    assert r["row"].startswith("incomplete")
    mm = u.margin_map(dict(Kp=[("V_F", 0, "0.29", 0.10)], Kpp=[("V_F", 0, "0.29", 0.01)], IQ=[("V_F", 0, "0.26", 0.2)], TQ=[]),
                      required=("Kp", "Kpp", "IQ", "TQ"))
    assert mm[("V_F", 0)]["m"] is None and mm[("V_F", 0)]["missing"] == ["TQ"]
    ev = u.envelope([dict(obs="V_F", row=0, t="0.17", over_b=5.0, part="obs")], mm)
    assert ev["reading"] == "within the envelope" and ev["n_beyond"] == 0                 # an unreadable contributor: not separable


def test_U30_the_supplements_time_local_envelope_ratios_by_observable_and_the_dense_split_identity():
    u = _u()
    loc = u.local_margin(dict(Kp=[("V_F", 0, "0.29", 0.45), ("V_F", 0, "0.17", 0.05)], Kpp=[("V_F", 0, "0.17", 0.0)], IQ=[("V_F", 0, "0.17", 0.1)],
                              TQ=[("V_F", 0, "0.17", 0.0)]))
    assert loc[("V_F", 0, "0.17")] == 0.1 and loc[("V_F", 0, "0.29")] is None              # a window without all four is unreadable
    r = u.ratios_by_obs([("V_F", 0, 2.0, 1.0), ("V_F", 1, 4.0, 1.0), ("P", "total", 2.0, 1.5)])
    assert r["V_F"] == dict(n=2, min=0.25, median=0.375, max=0.5) and r["P"]["median"] == 0.75
    s = u.dense_split_check({("V_F", 0, (1, 2)): (0.5, 1.0)}, {("V_F", 0, (1, 2)): (0.1, 1.0)}, {("V_F", 0, (1, 2)): (0.4, 1.0)},
                            vals={("V_F", 0, (1, 2)): (1.0, 1.5, 1.1)})
    assert s["pass_"] and s["n"] == 1
    s2 = u.dense_split_check({("V_F", 0, (1, 2)): (0.5, 1.0)}, {("V_F", 0, (1, 2)): (0.1, 1.0)}, {("V_F", 0, (1, 2)): (0.41, 1.0)},
                             vals={("V_F", 0, (1, 2)): (1.0, 1.5, 1.1)})
    assert not s2["pass_"]
    rel = u.first_nonzero([0.0, 1e-20, 1e-6, 2.0], scale=[1.0, 1.0, 1.0, 1.0])
    assert rel == 2                                                                           # relative 1e-12, not absolute


def test_U31_B4_and_B5_run_every_suite_and_the_review_stage_needs_B5_and_E(tmp_path, monkeypatch):
    u = _u()
    assert u.B_KEY == "B5" and u.STAGE_JSON["B5"] == "W4b2u_B5" and u.STAGE_JSON["B4"] == "W4b2u_B4" and u.STAGE_JSON["review"] == "W4b2u_review"
    assert all([x[0] for x in u._b_jobs(k_)] == ["U", "network", "cases"] for k_ in ("B", "B4", "B5"))
    assert [x[0] for x in u._b_jobs("B3")] == ["U"]
    assert "§8-9" in u.POST_HOC_9 and "§8-9" in u.REVIEW_LABEL                               # §8-9: B5 = B4 rerun, the review labelled
    out = str(tmp_path / "o")
    os.makedirs(out)
    I._jw(out, "W4b2u_B4", dict(all_pass=False))                                              # §8-9: the failed B4 does not gate
    with pytest.raises(SystemExit, match="B5 has not passed"):
        u.stage_review(out, log=quiet)
    I._jw(out, "W4b2u_B5", dict(all_pass=True))
    with pytest.raises(SystemExit, match="E has not run"):
        u.stage_review(out, log=quiet)
    d = tmp_path / "dd"
    (d / "x").mkdir(parents=True)
    (d / "x" / "a.txt").write_text("1")
    g1 = u.dir_digest(str(d))
    (d / "x" / "a.txt").write_text("2")
    assert u.dir_digest(str(d))["sha256"] != g1["sha256"] and u.dir_digest(str(d))["n"] == 1
