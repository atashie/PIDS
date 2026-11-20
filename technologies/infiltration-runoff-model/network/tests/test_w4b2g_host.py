"""W4b-2g (prereg docs/plans/2026-11-19-W4b-2g-pond-wait-prereg.md, amended §10 and §11): the host's m-piece mechanism -- M45 generalized
to m in {1, 2, 4} pieces on the base unit by recursive halving (§10-3), in the restart mode (the same top flux for every piece, §11-1)
and the refresh mode (a callback gives each piece's top flux from the pond at the piece's start, §10-3); the aggregation of m pieces
(§10-5); the transaction, unconditional (§10-4). On W4b-2u's fake native run, no ParFlow. Written before the code."""
import json
import os

import numpy as np
import pytest

from test_w4b2u import _split_host, _ph                                   # noqa: E402


def _n(x, ph):
    return int(round(float(x) / ph.BASE))


def test_H1_four_pieces_by_recursive_halving_in_the_restart_mode(monkeypatch, tmp_path):
    host, nv, cfg, top, src, ph = _split_host(monkeypatch, tmp_path, split=4)
    dt = ph.rnd(20833e-6)                                                      # 20,833 units -> 10,416 + 10,417 -> 5,208, 5,208, 5,208, 5,209
    t0, k0 = host.t, host.k
    host.run_chunk(dt, top, src)
    names = [x["name"] for x in nv.decks]
    assert names == ["c0004p0a0", "c0004p1a0", "c0004p2a0", "c0004p3a0"]
    assert [_n(x["stop"], ph) for x in nv.decks] == [5208, 5208, 5208, 5209]
    cap = ph.rnd(dt * (1.0 / 32))
    assert {x["max_step"] for x in nv.decks} == {cap}                          # the whole chunk's cap on every piece
    for i in range(1, 4):                                                      # piece i from piece i - 1's output and printed step
        assert nv.decks[i]["ic"] == ("pfb", f"c0004p{i - 1}a0.out.press.00001.pfb")
        assert nv.decks[i]["dt0"] == ph.rnd(min(1.7e-5, nv.decks[i]["stop"], cap))
    from parflow.tools.io import read_pfb
    fields = [read_pfb(str(tmp_path / f"src0004p{i}.pfb")) for i in range(4)]
    assert all(f.tobytes() == fields[0].tobytes() for f in fields)             # the restart mode: identical fields
    assert host.k == k0 + 1 and abs(host.t - (t0 + dt)) <= 1e-15 and host.ic == ("pfb", "c0004p3a0.out.press.00001.pfb")
    assert np.allclose(host.removed, np.maximum(-top, 0.0) * dt * cfg.area, rtol=1e-12, atol=0)
    assert len(host.rows) == 1 and len(host.piece_rows) == 4 and len(host.attempts) == 1
    r, ps = host.rows[0], host.piece_rows
    assert [p["piece"] for p in ps] == [0, 1, 2, 3] and r["pieces"] == names and r["name"] == "c0004p3a0" and abs(r["dt"] - dt) <= 1e-15
    for f in ("net_top_in", "source_in", "dS", "dPond", "overland_out", "resid", "source_booked", "deviation_in", "dS_ss", "resid_ss",
              "over_total", "dS_sump_soil"):
        assert r[f] == pytest.approx(sum(p[f] for p in ps), rel=1e-12, abs=1e-18), f
    for f in ("pond_sump", "sump_soil", "p_top_min_sump", "dry_out"):
        assert r[f] == ps[-1][f], f
    assert [p["dry_out_piece"] for p in ps] == [p["dry_out"] for p in ps]
    assert len(host.removed_pieces) == 4 and np.allclose(sum(host.removed_pieces), host.removed, rtol=1e-12, atol=0)


def test_H2_two_pieces_are_W4b2u_M45_unchanged_and_other_counts_are_refused(monkeypatch, tmp_path):
    host, nv, cfg, top, src, ph = _split_host(monkeypatch, tmp_path / "a", split=2)
    dt = ph.rnd(20833e-6)
    host.run_chunk(dt, top, src)
    assert [x["name"] for x in nv.decks] == ["c0004p0a0", "c0004p1a0"] and [_n(x["stop"], ph) for x in nv.decks] == [10416, 10417]
    for bad in (3, 8, 0, True, 2.0):
        with pytest.raises(ValueError):
            ph.ParFlowHost(cfg, str(tmp_path / "e"), restart_split=bad)
    host4, nv4, cfg, top, src, ph = _split_host(monkeypatch, tmp_path / "b", split=4)
    with pytest.raises(ValueError):
        host4.run_chunk(ph.rnd(3e-6), top, src)                                # fewer base units than pieces


def test_H3_the_refresh_mode_takes_each_piece_top_from_the_pond_at_its_start(monkeypatch, tmp_path):
    host, nv, cfg, top, src, ph = _split_host(monkeypatch, tmp_path, split=4)
    seen, dev_now = [], {}
    real_split = ph.split_top_flux

    def split(t):
        b, d = real_split(t)
        dev_now["dev"] = d
        return b, d
    monkeypatch.setattr(ph, "split_top_flux", split)
    monkeypatch.setattr(ph, "applied_source_volume", lambda cfg_, E: float(src.sum() + dev_now["dev"].sum() * cfg.area) * E)
    c0 = cfg.sump_cells[0]

    def top_of_piece(i, d, pond):
        seen.append((i, _n(d, ph), float(pond[c0])))
        t = top.copy()
        t[c0] = -min(pond[c0] / d, 0.25) if pond[c0] > 0 else 0.0              # a pond-only drain on one cell
        return t
    host.pond[:] = 0.002
    dt = ph.rnd(20833e-6)
    host.run_chunk(dt, top, src, top_of_piece=top_of_piece)
    assert [s[:2] for s in seen] == [(0, 5208), (1, 5208), (2, 5208), (3, 5209)]
    assert seen[0][2] == 0.002                                                 # the chunk start's pond
    for i in range(1, 4):                                                      # the fake's pond after piece i - 1 = 0.001 x its stop
        assert seen[i][2] == pytest.approx(0.001 * nv.decks[i - 1]["stop"], rel=1e-12)
    want = [np.maximum(-top_of_piece(i, nv.decks[i]["stop"], np.full_like(host.pond, s[2])), 0.0) * nv.decks[i]["stop"] * cfg.area
            for i, s in enumerate(seen[:4])]
    assert all(np.allclose(host.removed_pieces[i], want[i], rtol=1e-12, atol=0) for i in range(4))
    assert np.allclose(host.removed, sum(want), rtol=1e-12, atol=0)
    from parflow.tools.io import read_pfb
    f0, f1 = read_pfb(str(tmp_path / "src0004p0.pfb")), read_pfb(str(tmp_path / "src0004p1.pfb"))
    assert f0.tobytes() != f1.tobytes()                                        # the refresh mode: the fields differ


@pytest.mark.parametrize("where", ["stall_piece2", "callback_piece0", "callback_piece3"])
def test_H4_the_transaction_restores_the_chunk_start_unconditionally(monkeypatch, tmp_path, where):
    stall = {"c0004p2a0", "c0004p2a1", "c0004p2a2", "c0004p2a3"} if where == "stall_piece2" else ()
    host, nv, cfg, top, src, ph = _split_host(monkeypatch, tmp_path, split=4, stall=stall)
    before = dict(t=host.t, k=host.k, dt0=host.dt0, ic=host.ic, rows=len(host.rows), src=host.source_total, pond=host.pond.copy(),
                  removed=host.removed.copy())
    fail_at = dict(callback_piece0=0, callback_piece3=3).get(where)

    def top_of_piece(i, d, pond):
        if i == fail_at:
            raise RuntimeError("a toy callback failure")
        return top
    kw = {} if fail_at is None else dict(top_of_piece=top_of_piece)
    with pytest.raises(RuntimeError):
        host.run_chunk(ph.rnd(20833e-6), top, src, **kw)
    assert dict(t=host.t, k=host.k, dt0=host.dt0, ic=host.ic, rows=len(host.rows), src=host.source_total) == \
        {kk: before[kk] for kk in ("t", "k", "dt0", "ic", "rows", "src")}
    assert np.array_equal(host.pond, before["pond"]) and np.array_equal(host.removed, before["removed"])
    assert host.piece_rows == []


def test_H5_the_snapshot_keys_and_the_one_piece_path(monkeypatch, tmp_path):
    host1, nv1, cfg, top, src, ph = _split_host(monkeypatch, tmp_path / "a", split=1)
    assert "n_piece_rows" not in host1.snapshot()
    host1.run_chunk(ph.rnd(3472e-6), top, src)
    assert [x["name"] for x in nv1.decks] == ["c0004a0"]
    assert getattr(host1, "removed_pieces", None) in (None, [])                # m = 1: no piece lists
    host4, nv4, cfg, top, src, ph = _split_host(monkeypatch, tmp_path / "b", split=4)
    snap = host4.snapshot()
    assert snap["n_piece_rows"] == 0
    host4.run_chunk(ph.rnd(3472e-6), top, src)
    host4.restore(snap, reason="feedback")
    assert host4.rows == [] and host4.piece_rows == [] and len(host4.rejected_piece_rows) == 4
    host4.run_chunk(ph.rnd(3472e-6), top, src)
    assert [x["name"] for x in nv4.decks[-4:]] == [f"c0004r1p{i}a0" for i in range(4)]


def test_H6_the_saved_archive_carries_the_piece_rows_for_every_pieced_host(monkeypatch, tmp_path):
    host, nv, cfg, top, src, ph = _split_host(monkeypatch, tmp_path, split=4)
    host.run_chunk(ph.rnd(20833e-6), top, src)
    p_ = str(tmp_path / "h.npz")
    host.save(p_)
    z = np.load(p_, allow_pickle=True)
    pr = json.loads(str(z["piece_rows"]))
    assert [x["piece"] for x in pr] == [0, 1, 2, 3] and host.ledger()["native_runs"] == 4


def test_H7_piece_lengths_are_the_recursive_halving_the_host_runs(monkeypatch, tmp_path):
    for m, want in ((1, [20833]), (2, [10416, 10417]), (4, [5208, 5208, 5208, 5209])):
        host, nv, cfg, top, src, ph = _split_host(monkeypatch, tmp_path / f"m{m}", split=m)
        dt = ph.rnd(20833e-6)
        assert [_n(x, ph) for x in host.piece_lengths(dt)] == want
        host.run_chunk(dt, top, src)
        assert [x["stop"] for x in nv.decks] == host.piece_lengths(dt)
    with pytest.raises(ValueError):
        host.piece_lengths(ph.rnd(3e-6))                                       # m = 4: fewer units than pieces
