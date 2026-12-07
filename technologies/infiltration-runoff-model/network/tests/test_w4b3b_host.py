"""W4b-3b (prereg docs/plans/2026-12-02-W4b-3b-refine-on-flag-prereg.md, amended §11 and §12): the host's changes, written before the
code -- the snapshot restored by copy (§11-0), and M51 (§1-2, §11-4, §12-4, §12-5): an opt-in host option `abort_rung` that validates a
deck apart, catches only an evidenced solver abort as the rung's failure, adds rung 4 at ResidualTol x 100, and keeps an append-only
native-work log. On a fake native run (W4b-2u's pattern), no ParFlow."""
import os

import numpy as np
import pytest

from test_w4b_extensions import _ladder                                  # noqa: E402


def _ph():
    _ladder()
    from pids_network.sidecar import parflow_host as ph
    return ph


class _Native:
    """A fake native run: every deck recorded with its tolerance; `stall` names never complete; `dump_late` names dump early that many
    times; `aborts` names raise SystemExit (code 1 unless `codes` says) after writing their evidence (a .out.txt without 'Problem solved'
    and a KINSOL log whose last return is 3) unless listed in `no_evidence`; `solved` names write 'Problem solved'; `ok_kinsol` names end
    on a successful return; `vfail` names report validation errors."""

    def __init__(self, monkeypatch, ph, cfg, stall=(), dump_late=(), aborts=(), codes=None, no_evidence=(), solved=(), ok_kinsol=(),
                 vfail=None):
        self.decks, self.stall, self.dump_late = [], set(stall), dict(dump_late)
        self.aborts, self.codes, self.no_evidence = set(aborts), dict(codes or {}), set(no_evidence)
        self.solved, self.ok_kinsol, self.vfail = set(solved), set(ok_kinsol), dict(vfail or {})
        self.validated, self.skip = [], []
        nat = self

        class _Run:
            def __init__(s, name, k):
                s.name, s.k = name, k

            def validate(s, indent=1, verbose=False, enable_print=True, working_directory=None):
                nat.validated.append(s.name)
                return int(nat.vfail.get(s.name, 0))

            def run(s, working_directory=None, skip_validation=False, undist=False):
                nat.skip.append((s.name, bool(skip_validation)))
                if s.name in nat.aborts:
                    if s.name not in nat.no_evidence:
                        with open(os.path.join(working_directory, s.name + ".out.txt"), "w") as fh:
                            fh.write("Node 0: x\n" + ("Problem solved\n" if s.name in nat.solved else ""))
                        with open(os.path.join(working_directory, s.name + ".out.kinsol.log"), "w") as fh:
                            fh.write("k\n")
                    raise SystemExit(nat.codes.get(s.name, 1))

        def build(name, cfg_, wd, **k):
            self.decks.append(dict(name=name, **{x: k.get(x) for x in ("ic", "dt0", "max_step", "stop", "dump", "evap_pfb", "tol", "maxfail")}))
            return _Run(name, k)
        monkeypatch.setattr(ph, "build_host_run", build)
        monkeypatch.setattr(ph.pf_logs, "phase_complete", lambda log, d: os.path.basename(log)[:-len(".out.log")] not in self.stall)

        def dump_at(log, d):
            nm = os.path.basename(log)[:-len(".out.log")]
            if self.dump_late.get(nm, 0) > 0:
                self.dump_late[nm] -= 1
                return False
            return True
        monkeypatch.setattr(ph.pf_logs, "dump_at", dump_at)
        monkeypatch.setattr(ph.pf_logs, "dump_time", lambda log: 0.0)
        monkeypatch.setattr(ph.pf_logs, "last_dt", lambda log, default=None: 1.7e-5)
        monkeypatch.setattr(ph.pf_logs, "kinsol_native", lambda p: dict(steps=3, nni_total=6, failures=0))
        monkeypatch.setattr(ph.pf_logs, "kinsol_log_for", lambda log: log)
        monkeypatch.setattr(ph.pf_logs, "kinsol_returns",
                            lambda p: [1, 1] if os.path.basename(p).split(".out")[0] in self.ok_kinsol else [1, 3])
        nz, ny, nx = cfg.nz, cfg.ny, cfg.nx

        def read_frame(wd, name, frame, require_overland=False, require_evap=False):
            stop = [x for x in self.decks if x["name"] == name][-1]["stop"]
            P = np.full((nz, ny, nx), -0.5)
            P[-1] = 0.001 * stop
            return P, np.full((nz, ny, nx), 0.5), np.zeros((1, ny, nx)), (stop if require_evap else None)
        monkeypatch.setattr(ph, "read_frame", read_frame)
        monkeypatch.setattr(ph, "applied_source_volume", lambda cfg_, E: self.rate * E)


def _host(monkeypatch, tmp_path, split=2, abort_rung=False, **nat):
    w = _ladder()
    ph = _ph()
    cfg = w.box("pad", "clay", 0.25, sumps=True)
    nv = _Native(monkeypatch, ph, cfg, **nat)
    kw = dict(restart_split=split) if split > 1 else {}
    if abort_rung:
        kw["abort_rung"] = True
    host = ph.ParFlowHost(cfg, str(tmp_path), max_step_frac=1.0 / 32, tol_factor=0.001, **kw)
    host.satur = np.full((cfg.nz, cfg.ny, cfg.nx), 0.5)
    host.ic = ("pfb", "c0003a0.out.press.00001.pfb")
    host.k, host.t, host.dt0 = 4, 0.0138880, 3.0e-5
    top = np.zeros((cfg.ny, cfg.nx))
    src = np.zeros((cfg.ny, cfg.nx))
    for c in cfg.sump_cells[:3]:
        top[c] = -0.25
    src[cfg.sump_cells[0]] = 2e-3
    base, dev = ph.split_top_flux(top)
    nv.rate = float(src.sum() + dev.sum() * cfg.area)
    return host, nv, cfg, top, src, ph


DT = 0.003472


# ==== H1: the snapshot restored by copy (§11-0) ============================================================================================
def test_H1_a_restore_copies_so_a_later_in_place_write_cannot_change_the_snapshot(monkeypatch, tmp_path):
    host, nv, cfg, top, src, ph = _host(monkeypatch, tmp_path)
    host.removed[:] = 1.0
    host.inflow[:] = 2.0
    snap = host.snapshot()
    host.restore(snap, reason="feedback")
    for f in ("removed", "inflow", "press", "pond"):
        getattr(host, f)[...] = 99.0                                          # an in-place write after the restore
    assert np.all(snap["removed"] == 1.0) and np.all(snap["inflow"] == 2.0) and not np.any(snap["press"] == 99.0)
    host.restore(snap, reason="feedback")
    assert np.all(host.removed == 1.0) and np.all(host.inflow == 2.0) and not np.any(host.press == 99.0) and not np.any(host.pond == 99.0)


# ==== H2-H8: M51 (§11-4, §12-4, §12-5) ======================================================================================================
def test_H2_with_the_option_off_an_abort_propagates_and_nothing_is_validated_apart(monkeypatch, tmp_path):
    host, nv, cfg, top, src, ph = _host(monkeypatch, tmp_path, aborts={"c0004p0a0"})
    with pytest.raises(SystemExit):
        host.run_chunk(DT, top, src)
    assert nv.validated == [] and nv.skip == [("c0004p0a0", False)]


def test_H3_an_evidenced_abort_fails_its_rung_and_the_ladder_goes_on(monkeypatch, tmp_path):
    host, nv, cfg, top, src, ph = _host(monkeypatch, tmp_path, abort_rung=True, aborts={"c0004p0a0"})
    host.run_chunk(DT, top, src)
    names = [x["name"] for x in nv.decks]
    assert names == ["c0004p0a0", "c0004p0a1", "c0004p1a0"]                  # piece 0 rung 0 aborts, rung 1 completes; then piece 1
    assert nv.validated == names and all(sk for _n, sk in nv.skip)
    ca = host.caught_aborts
    assert len(ca) == 1 and ca[0]["name"] == "c0004p0a0" and ca[0]["piece"] == 0 and ca[0]["rung"] == 0 and ca[0]["retry"] == 0
    assert ca[0]["validation_errors"] == 0 and ca[0]["code"] == 1 and ca[0]["last_kinsol"] == 3 and ca[0]["problem_solved"] is False
    assert [(x["name"], x["outcome"]) for x in host.work_log] == [("c0004p0a0", "caught_abort"), ("c0004p0a1", "completed"),
                                                                  ("c0004p1a0", "completed")]


@pytest.mark.parametrize("why, nat", [                                     # W4b-3c (b): validation errors -> test_w4b3c_carry b1
    ("missing evidence", dict(no_evidence={"c0004p0a0"})),
    ("another code", dict(codes={"c0004p0a0": 2})),
    ("a message exit", dict(codes={"c0004p0a0": "refused"})),
    ("a successful last solve", dict(ok_kinsol={"c0004p0a0"})),
    ("'Problem solved' present", dict(solved={"c0004p0a0"})),
])
def test_H4_anything_but_an_evidenced_solver_abort_is_re_raised(monkeypatch, tmp_path, why, nat):
    host, nv, cfg, top, src, ph = _host(monkeypatch, tmp_path, abort_rung=True, aborts={"c0004p0a0"}, **nat)
    with pytest.raises(SystemExit):
        host.run_chunk(DT, top, src)
    assert host.caught_aborts == []


def test_H5_rung_4_runs_at_ResidualTol_x100_with_the_baseline_step_and_maxfail(monkeypatch, tmp_path):
    stall = {f"c0004p0a{a}" for a in range(4)}
    host, nv, cfg, top, src, ph = _host(monkeypatch, tmp_path, abort_rung=True, stall=stall)
    host.run_chunk(DT, top, src)
    d = {x["name"]: x for x in nv.decks}
    assert "c0004p0a4" in d and d["c0004p0a4"]["tol"] == pytest.approx(100.0 * cfg.tol * 0.001, rel=1e-15)
    assert d["c0004p0a4"]["dt0"] == d["c0004p0a0"]["dt0"] and d["c0004p0a4"]["maxfail"] == cfg.maxfail
    assert host.rows[-1]["attempt"] == 0 and any(p["attempt"] == 4 for p in host.piece_rows)
    host2, nv2, cfg2, top2, src2, ph2 = _host(monkeypatch, tmp_path / "off", stall=stall)
    with pytest.raises(RuntimeError, match="stalled"):
        host2.run_chunk(DT, top2, src2)                                       # the option off: no rung 4
    assert not any(x["name"].endswith("a4") for x in nv2.decks)


def test_H6_an_abort_in_a_dump_retry_ends_the_rung_and_rung_4_has_its_own_retries(monkeypatch, tmp_path):
    host, nv, cfg, top, src, ph = _host(monkeypatch, tmp_path, abort_rung=True, dump_late={"c0004p0a0": 1}, aborts={"c0004p0a0d1"})
    host.run_chunk(DT, top, src)
    names = [x["name"] for x in nv.decks]
    assert names[:3] == ["c0004p0a0", "c0004p0a0d1", "c0004p0a1"] and "c0004p0a0d2" not in names
    stall = {f"c0004p0a{a}" for a in range(4)}
    host2, nv2, cfg2, top2, src2, ph2 = _host(monkeypatch, tmp_path / "r4", abort_rung=True, stall=stall, dump_late={"c0004p0a4": 1})
    host2.run_chunk(DT, top2, src2)
    assert "c0004p0a4d1" in [x["name"] for x in nv2.decks]


def test_H7_piece_1_can_abort_after_piece_0_completed(monkeypatch, tmp_path):
    host, nv, cfg, top, src, ph = _host(monkeypatch, tmp_path, abort_rung=True, aborts={"c0004p1a0"})
    host.run_chunk(DT, top, src)
    assert [x["name"] for x in nv.decks] == ["c0004p0a0", "c0004p1a0", "c0004p1a1"]
    assert len(host.piece_rows) == 2 and host.caught_aborts[0]["piece"] == 1


def test_H8_the_work_log_and_the_caught_aborts_survive_a_restore(monkeypatch, tmp_path):
    host, nv, cfg, top, src, ph = _host(monkeypatch, tmp_path, abort_rung=True, aborts={"c0004p0a0"})
    snap = host.snapshot()
    host.run_chunk(DT, top, src)
    n_log, n_ab = len(host.work_log), len(host.caught_aborts)
    host.restore(snap, reason="refine")
    assert len(host.work_log) == n_log and len(host.caught_aborts) == n_ab and "work_log" not in snap
    assert host.work_log[0]["rej"] == 0 and host.work_log[0]["k"] == 4
