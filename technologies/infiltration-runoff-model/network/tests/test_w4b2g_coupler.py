"""W4b-2g (prereg docs/plans/2026-11-19-W4b-2g-pond-wait-prereg.md, amended §10 and §11): M49 in the coupler -- `drain_pieces=m`
with `drain_mode` "refresh" (each host piece drains its own starting pond, §10-3) or "restart" (the coarse chunk's drain held for every
piece, §11-1), on top of M47 (native_handoff="same"). On a pieced ponding mock host (no ParFlow). Written before the code.

The contract: §10-3 (units, the frozen coarse cap, the forcing and rim per piece, the combined-withdrawal invariant, the per-piece checked
read-back, the exports), §10-4 (the predictor recurrence, M47 unchanged, the ladder, the transaction, the checkpoints, one host
mechanism), §11-1 (the two modes), §11-2 (the policy reads the last piece's end), §11-4 (the checkpoint table, the mapping)."""
import json

import numpy as np
import pytest

from test_w4b1d_stability import _chain, _calibrate_g                 # noqa: E402
from test_w4b1e_timing import PondingHost                             # noqa: E402
from test_w4b2i import _res_equal                                     # noqa: E402
from test_w4b2d_coupler import FB, Q_ON, TOL_CAP, _cap_of, ROWS_SEG   # noqa: E402

DT = 1 / 48


@pytest.fixture(scope="module")
def r_c():
    g, net0, cfg0 = _calibrate_g()
    r = np.zeros(cfg0.ny)
    for k, rows in enumerate(ROWS_SEG["pad"]):
        for j in rows:
            r[j] = 2.0 / max(float(g[k]), 1e-9)
    return r


class PiecedHost(PondingHost):
    """The ponding mock run as m pieces (float recursive halving), each piece's top from `top_of_piece` when given (the refresh mode) or
    the chunk's top (the restart mode); `phi` drains a fraction of the pond to the soil before each piece's flux (partial acceptance);
    `fail_piece` raises in that piece of chunk `fail_chunk`; a failure restores the chunk start. piece_log: (chunk, i, d, sump tops, ponds)."""
    def __init__(self, *a, m=2, phi=0.0, fail_piece=None, fail_chunk=None, **kw):
        super().__init__(*a, **kw)
        self.restart_split, self.atomic_all = int(m), False
        self.removed_pieces = self.inflow_pieces = None
        self.phi, self.fail_piece, self.fail_chunk = float(phi), fail_piece, fail_chunk
        self.piece_log, self.n_chunk = [], 0

    def piece_lengths(self, dt):
        out = [dt]
        for _ in range({1: 0, 2: 1, 4: 2}[self.restart_split]):
            out = [x for d in out for x in (d / 2.0, d - d / 2.0)]
        return out

    def _one(self, d, t, src):
        for c in self.sump:
            self.pond[c] *= (1.0 - self.phi)
        PondingHost.run_chunk(self, d, t, src)

    def run_chunk(self, dt, top, src, top_of_piece=None):
        m = self.restart_split
        if m == 1:
            t = top if top_of_piece is None else top_of_piece(0, dt, self.pond.copy())
            self.piece_log.append((self.n_chunk, 0, dt, [float(t[c]) for c in self.sump], [float(self.pond[c]) for c in self.sump]))
            self._one(dt, t, src)
            self.n_chunk += 1
            return
        snap = self.snapshot()
        rem, rp = np.zeros_like(self.removed), []
        try:
            for i, d in enumerate(self.piece_lengths(dt)):
                if self.fail_piece == i and self.fail_chunk == self.n_chunk:
                    raise RuntimeError("a toy piece failure")
                t = top if top_of_piece is None else top_of_piece(i, d, self.pond.copy())
                self.piece_log.append((self.n_chunk, i, d, [float(t[c]) for c in self.sump], [float(self.pond[c]) for c in self.sump]))
                self._one(d, t, src)
                rem += self.removed
                rp.append(self.removed.copy())
        except BaseException:
            self.restore(snap)
            raise
        self.removed[:] = rem
        self.removed_pieces = rp
        self.n_chunk += 1

    def snapshot(self):
        d_ = super().snapshot()
        d_["n_chunk"] = self.n_chunk
        return d_

    def restore(self, snap, reason="policy"):
        super().restore(snap, reason)
        self.n_chunk = snap.get("n_chunk", self.n_chunk)
        self.removed_pieces = None


def _make(r_c, m=2, **kw):
    return lambda cfg: PiecedHost(cfg, 0.25, r_c=r_c, kernel_cols=(5, 6, 7), ring_cols=(4, 8), q_on=Q_ON, m=m, **kw)


def _run(r_c, m=2, mode="refresh", n_chunks=6, host_kw=None, handoff="same", start=None, feedback=None, **kw):
    extra = {} if m is None else dict(drain_pieces=m, drain_mode=mode)
    c, net, cfg, host = _chain("pad", "loam", 0.25, 0.21, host=_make(r_c, m=(m or 1), **(host_kw or {})), feedback=(feedback or FB),
                               archive_iterates=True, native_handoff=handoff, **extra, **kw)
    c.dt_h = DT
    cks = {}
    res = c.run(t_end=n_chunks * DT, rain=lambda t: 0.0, on_chunk_start=lambda k, ck: cks.__setitem__(k, ck), start=start)
    return c, net, host, res, cks


# ==== off is bit for bit (§5) ===============================================================================================================
def test_C1_one_piece_equals_M47_without_the_option(r_c):
    a = _run(r_c, m=None)
    b = _run(r_c, m=1)
    assert _res_equal(a[3], b[3]) == []
    assert json.dumps(a[0].fb_iterates, sort_keys=True, default=repr) == json.dumps(b[0].fb_iterates, sort_keys=True, default=repr)
    assert all("drain_pieces" not in ck and "drain_mode" not in ck for ck in b[4].values())
    assert all("m49" not in r_ for r_ in b[0].fb_iterates)


# ==== the refresh mode (§10-3) ==============================================================================================================
@pytest.mark.parametrize("m", [2, 4])
def test_C2_each_piece_drains_its_own_starting_pond_by_independent_arithmetic(r_c, m):
    c, net, host, res, cks = _run(r_c, m=m)
    area = host.area
    cells = sorted({cc for cs in c.seg_sump.values() for cc in cs})
    assert (~res.fb_flag[1:].astype(bool)).all()
    for r_ in [x for x in c.fb_iterates if x["retained"]]:
        m49 = r_["m49"]
        assert m49["mode"] == "refresh" and m49["m"] == m and len(m49["pieces"]) == m
        V0 = np.asarray(cks[r_["k"]]["V"], float)
        V_end = 2.0 * np.asarray(r_["V_mid_out"]) - V0
        caps = _cap_of(c, net, V_end, DT, area)                               # the frozen coarse cap: Δ, the iterate's end state
        t0 = cks[r_["k"]]["t"]
        W = {cc: float(cks[r_["k"]]["host"]["pond"][cc]) for cc in cells}     # independent: the chunk start's pond
        tt = t0
        cap_seg = {cc: caps[s.sid] for s in net.segments for cc in c.seg_sump.get(s.sid, [])}
        for i, pc in enumerate(m49["pieces"]):
            d = pc["d"]
            for n_, cc in enumerate(m49["cells"]):
                cc = tuple(cc)
                assert abs(pc["W_start_m"][n_] - W[cc]) <= 1e-15 * max(1.0, W[cc]), (r_["k"], i, cc)
                want = min(W[cc] / d, max(cap_seg[cc], 0.0))
                assert abs(pc["drain_m_d"][n_] - want) <= 1e-12 * max(1.0, want)
                assert (pc["drain_m_d"][n_] + pc["spill_m_d"][n_]) * d <= W[cc] + 1e-15      # the combined withdrawal
                W[cc] = W[cc] + Q_ON(tt) * d - pc["drain_m_d"][n_] * d                       # the mock: run-on, then the drain
            tt += d
        for k_, s in enumerate(net.segments):
            idx = [n_ for n_, cc in enumerate(m49["cells"]) if tuple(cc) in set(c.seg_sump.get(s.sid, []))]
            want_R = sum(pc["drain_m_d"][n_] * pc["d"] for pc in m49["pieces"] for n_ in idx) * area
            assert abs(r_["m47"]["capture_m3"][k_] - want_R) <= 1e-15 * max(1.0, want_R)      # full acceptance: the summed drains
    A, Rr, C = res.seg_delivered, res.seg_capture, res.seg_carry
    for k in range(1, A.shape[0]):
        assert np.allclose(C[k], C[k - 1] + Rr[k] - A[k], rtol=0, atol=1e-15)
    assert np.abs(C[-1]).max() <= TOL_CAP and abs(res.ledger["pending"] - C[-1].sum()) <= 1e-15


@pytest.mark.parametrize("m", [2, 4])
def test_C3_the_restart_mode_holds_the_coarse_drain_and_keeps_M47s_predictor(r_c, m):
    c, net, host, res, cks = _run(r_c, m=m, mode="restart")
    area = host.area
    by = {}
    for (k_, i, d, tops, ponds) in host.piece_log:
        by.setdefault(k_, []).append(tops)
    for k_, tl in by.items():
        assert all(t_ == tl[0] for t_ in tl)                                 # every piece's top equals the chunk's (per evaluation)
    cells = sorted({cc for cs in c.seg_sump.values() for cc in cs})
    for r_ in [x for x in c.fb_iterates if x["it"] == 0]:
        ck = cks[r_["k"]]
        caps = _cap_of(c, net, np.asarray(ck["V"], float), DT, area)
        for k_, s in enumerate(net.segments):
            cs = c.seg_sump.get(s.sid, [])
            want = sum(min(ck["host"]["pond"][cc] / DT, max(caps[s.sid], 0.0)) for cc in cs) * DT * area if cs else 0.0
            assert abs(r_["m47"]["plan_m3"][k_] - want) <= 1e-18                # M47's coarse predictor
        assert r_["m49"]["mode"] == "restart" and len(r_["m49"]["pieces"]) == m
    assert (~res.fb_flag[1:].astype(bool)).all()


def test_C4_the_refresh_predictor_is_the_no_arrival_recurrence_under_a_binding_cap_and_a_spill(r_c):
    """§10-4: P = sum_i drain_i d_i area with W_{i+1} = W_i - (drain_i + spill_i) d_i, drain_i = min(W_i / d_i, cap0), the rim by the
    unscaled capped request; checked against a separate oracle (not the evaluated capture)."""
    c0, *_ = _chain("pad", "loam", 0.25, 0.21, host=_make(r_c, m=2), feedback=FB, native_handoff="same", drain_pieces=2)
    cells = sorted({cc for cs in c0.seg_sump.values() for cc in cs})
    nx = c0.host.nx
    spill_to = {cc: (cc[0], cc[1] + 1 if cc[1] + 1 < nx and (cc[0], cc[1] + 1) not in cells else cc[1] - 1) for cc in cells}
    c, net, cfg, host = _chain("pad", "loam", 0.25, 0.21, host=_make(r_c, m=2), feedback=FB, archive_iterates=True, native_handoff="same",
                               drain_pieces=2, drain_mode="refresh", d_s=0.002, d_s_full=0.0, spill_to=spill_to)
    area = host.area
    for cc in cells:
        host.pond[cc] = 0.5
    V = net.V_max() * 0.98
    P = c._m47_plan(DT, V, cells)
    caps = _cap_of(c, net, V, DT, area)
    binding = 0
    for s in net.segments:
        tot = 0.0
        for cc in c.seg_sump.get(s.sid, []):
            W, cap = 0.5, max(caps[s.sid], 0.0)
            for d in host.piece_lengths(DT):
                req = min(W / d, cap)
                rim = 0.0 if req * d < W * (1 - 1e-9) else 0.002
                spill = max(W - req * d - rim, 0.0) / d
                tot += req * d * area
                W = W - (req + spill) * d
                binding += int(cap < 0.5 / d)
        assert abs(P[s.sid] - tot) <= 1e-15 * max(1.0, tot), (s.sid, P[s.sid], tot)
    assert binding > 0


# ==== the policy (§11-2) ====================================================================================================================
class PolicyPieced(PiecedHost):
    def __init__(self, *a, p_end=-100.0, **kw):
        super().__init__(*a, **kw)
        self.p_end, self.n_pressure_reads = p_end, 0

    def top_pressure(self, cells):
        self.n_pressure_reads += 1
        return [self.p_end for _ in cells]


@pytest.mark.parametrize("mode,tripped", [("refresh", False), ("restart", True)])
def test_C5_the_policy_reads_the_last_pieces_end_with_its_net_flux(r_c, mode, tripped):
    """No run-on, a starting pond: in the refresh mode the first piece drains the pond and the last piece's top is >= 0, so a top pressure
    below p_trip does not trip; in the restart mode the held drain keeps the last piece's top negative, and it trips."""
    mk = lambda cfg: PolicyPieced(cfg, 0.25, r_c=r_c, kernel_cols=(5, 6, 7), ring_cols=(4, 8), q_on=(lambda t: 0.0), m=2)   # noqa: E731
    c, net, cfg, host = _chain("pad", "loam", 0.25, 0.21, host=mk, feedback=FB, archive_iterates=True, native_handoff="same",
                               drain_pieces=2, drain_mode=mode, drain_policy=dict(p_trip=-10.0, scales=(1.0, 0.0)))
    c.dt_h = DT
    for cc in sorted({cc for cs in c.seg_sump.values() for cc in cs}):
        host.pond[cc] = 0.01
    c.run(t_end=DT, rain=lambda t: 0.0)
    rec0 = c.fb_iterates[0]
    assert (rec0["host"]["rejected"] > 0) is tripped
    assert host.n_pressure_reads >= 1


# ==== checkpoints, refusals, failures (§10-4, §11-4) ========================================================================================
def test_C6_checkpoints_carry_the_pieces_and_a_resumed_run_equals_the_uninterrupted_one(r_c):
    c, net, host, full, cks = _run(r_c, m=2, n_chunks=6)
    assert cks[3]["drain_pieces"] == 2 and cks[3]["drain_mode"] == "refresh" and cks[3]["handoff"] == "same"
    c2, net2, cfg, host2 = _chain("pad", "loam", 0.25, 0.21, host=_make(r_c, m=2), feedback=FB, archive_iterates=True,
                                  native_handoff="same", drain_pieces=2, drain_mode="refresh")
    c2.dt_h = DT
    res = c2.run(t_end=6 * DT, rain=lambda t: 0.0, start=cks[3])
    assert np.array_equal(res.V_seg, full.V_seg[3:]) and np.array_equal(res.seg_delivered[1:], full.seg_delivered[4:])
    assert np.array_equal(res.seg_carry, full.seg_carry[3:])


@pytest.mark.parametrize("how", ["legacy_under_m2", "cross_mode", "cross_count", "malformed", "m2_ck_under_m1"])
def test_C7_the_checkpoint_table_refuses_what_section_11_4_refuses(r_c, how):
    _c, net, _h, _r, cks2 = _run(r_c, m=2, n_chunks=2)
    _c1, _n1, _h1, _r1, cks1 = _run(r_c, m=1, n_chunks=2)
    if how == "legacy_under_m2":
        ck, m, mode = cks1[1], 2, "refresh"
    elif how == "cross_mode":
        ck, m, mode = cks2[1], 2, "restart"
    elif how == "cross_count":
        ck, m, mode = cks2[1], 4, "refresh"
    elif how == "malformed":
        ck, m, mode = dict(cks2[1], drain_pieces="two"), 2, "refresh"
    else:
        ck, m, mode = cks2[1], 1, "refresh"
    c, net2, cfg, host = _chain("pad", "loam", 0.25, 0.21, host=_make(r_c, m=m), feedback=FB, archive_iterates=True,
                                native_handoff="same", drain_pieces=m, drain_mode=mode)
    c.dt_h = DT
    with pytest.raises(ValueError):
        c.run(t_end=2 * DT, rain=lambda t: 0.0, start=ck)


@pytest.mark.parametrize("how", ["no_M47", "count_mismatch", "bad_count", "bad_mode", "host_without_pieces"])
def test_C8_the_refusals(r_c, how):
    kw = dict(feedback=FB, native_handoff="same", drain_pieces=2, drain_mode="refresh")
    m = 2
    if how == "no_M47":
        kw.pop("native_handoff")
    elif how == "count_mismatch":
        m = 4
    elif how == "bad_count":
        kw["drain_pieces"] = 3
    elif how == "bad_mode":
        kw["drain_mode"] = "sometimes"
    elif how == "host_without_pieces":
        with pytest.raises(ValueError):
            _chain("pad", "loam", 0.25, 0.21, host=lambda cfg: PondingHost(cfg, 0.25, r_c=r_c, kernel_cols=(5, 6, 7), ring_cols=(4, 8), q_on=Q_ON),
                   archive_iterates=True, **kw)
        return
    with pytest.raises(ValueError):
        _chain("pad", "loam", 0.25, 0.21, host=_make(r_c, m=m), archive_iterates=True, **kw)


def test_C9_a_failure_in_a_piece_restores_the_chunk_start_and_keeps_the_carry(r_c):
    c, net, cfg, host = _chain("pad", "loam", 0.25, 0.21, host=_make(r_c, m=4, fail_piece=2, fail_chunk=2), feedback=FB, archive_iterates=True,
                               native_handoff="same", drain_pieces=4, drain_mode="refresh")
    c.dt_h = DT
    cks = {}
    with pytest.raises(RuntimeError):
        c.run(t_end=4 * DT, rain=lambda t: 0.0, on_chunk_start=lambda k, ck: cks.__setitem__(k, ck))
    last = cks[max(cks)]
    assert max(cks) == 2 and abs(host.t - last["t"]) <= 1e-12 and c._m47_carry == last["carry"]
    assert host.atomic_all is True


def test_C10_partial_acceptance_captures_less_than_the_summed_drains_and_the_books_close(r_c):
    c, net, host, res, cks = _run(r_c, m=2, host_kw=dict(phi=0.3))
    area = host.area
    for r_ in [x for x in c.fb_iterates if x["retained"]]:
        m49 = r_["m49"]
        for k_, s in enumerate(net.segments):
            idx = [n_ for n_, cc in enumerate(m49["cells"]) if tuple(cc) in set(c.seg_sump.get(s.sid, []))]
            drains = sum(pc["drain_m_d"][n_] * pc["d"] for pc in m49["pieces"] for n_ in idx) * area
            assert r_["m47"]["capture_m3"][k_] <= drains + 1e-15
    A, R, C = res.seg_delivered, res.seg_capture, res.seg_carry
    for k in range(1, A.shape[0]):
        assert np.allclose(C[k], C[k - 1] + R[k] - A[k], rtol=0, atol=1e-15)


def test_C11_spills_per_piece_respect_the_combined_withdrawal(r_c):
    c0, *_ = _chain("pad", "loam", 0.25, 0.21, host=_make(r_c, m=2), feedback=FB, native_handoff="same", drain_pieces=2)
    cells = sorted({cc for cs in c0.seg_sump.values() for cc in cs})
    nx = c0.host.nx
    spill_to = {cc: (cc[0], cc[1] + 1 if cc[1] + 1 < nx and (cc[0], cc[1] + 1) not in cells else cc[1] - 1) for cc in cells}
    c, net, cfg, host = _chain("pad", "loam", 0.25, 0.21, host=_make(r_c, m=2), feedback=dict(host=True, on_limit="flag", max_iter=6),
                               archive_iterates=True, native_handoff="same", drain_pieces=2, drain_mode="refresh", d_s=0.002, d_s_full=0.0,
                               spill_to=spill_to)
    c.dt_h = DT
    for cc in cells:
        host.pond[cc] = 0.5
    c.run(t_end=DT, rain=lambda t: 0.0, V0=net.V_max() * 0.98)
    seen = 0.0
    for r_ in c.fb_iterates:
        for pc in r_["m49"]["pieces"]:
            for n_ in range(len(r_["m49"]["cells"])):
                assert (pc["drain_m_d"][n_] + pc["spill_m_d"][n_]) * pc["d"] <= pc["W_start_m"][n_] + 1e-15
                seen += pc["spill_m_d"][n_]
    assert seen > 0.0


def test_C12_the_ladder_forwards_the_pieces_only_when_there_are_several(monkeypatch):
    from test_w4b_extensions import _ladder
    w = _ladder()
    got = []

    class Spy:
        def __init__(self, *a, **kw):
            got.append(kw)
    monkeypatch.setattr(w, "Coupler", Spy)
    cfg = w.box("pad", "loam", 0.25, sumps=True)
    w.coupler_for(cfg, "pad", 0.21, host=None, native_handoff="same")
    w.coupler_for(cfg, "pad", 0.21, host=None, native_handoff="same", drain_pieces=2, drain_mode="restart")
    assert "drain_pieces" not in got[0] and "drain_mode" not in got[0]
    assert got[1]["drain_pieces"] == 2 and got[1]["drain_mode"] == "restart"

    class Stop(Exception):
        pass
    seen = {}

    def fake_for(*a, **kw):
        seen.update(kw)
        raise Stop
    monkeypatch.setattr(w, "coupler_for", fake_for)
    monkeypatch.setattr(w.ph, "ParFlowHost", lambda *a, **kw: None)
    for m, mode in ((1, "refresh"), (4, "refresh")):
        seen.clear()
        with pytest.raises(Stop):
            w.run_coupled(cfg, "pad", 0.21, "/nonexistent", native_handoff="same", drain_pieces=m, drain_mode=mode, host_restart_split=m)
        assert seen["drain_pieces"] == m and seen["drain_mode"] == mode
    with pytest.raises(ValueError):
        w.run_coupled(cfg, "pad", 0.21, "/nonexistent", native_handoff="same", drain_pieces=2, drain_mode="refresh", host_restart_split=1)


# ==== Codex's landed review (2026-11-22), findings 3 and 4: written before their code ======================================================
@pytest.mark.parametrize("how", ["tag_equal", "tag_mode", "null_count", "null_mode", "null_under_m2"])
def test_C13_the_checkpoint_table_at_one_piece_and_explicit_null_tags(r_c, how):
    """§11-4: a one-piece run accepts a checkpoint tagged with its own drain_pieces (1) and mode; an explicit null tag is malformed."""
    _c1, _n1, _h1, full, cks1 = _run(r_c, m=1, n_chunks=4)
    _c2, _n2, _h2, _r2, cks2 = _run(r_c, m=2, n_chunks=2)
    m = 1
    if how == "tag_equal":
        ck = dict(cks1[2], drain_pieces=1, drain_mode="refresh")
    elif how == "tag_mode":
        ck = dict(cks1[2], drain_pieces=1, drain_mode="restart")
    elif how == "null_count":
        ck = dict(cks1[2], drain_pieces=None)
    elif how == "null_mode":
        ck = dict(cks1[2], drain_mode=None)
    else:
        ck, m = dict(cks2[1], drain_mode=None), 2
    c, net2, cfg, host = _chain("pad", "loam", 0.25, 0.21, host=_make(r_c, m=m), feedback=FB, archive_iterates=True,
                                native_handoff="same", drain_pieces=m, drain_mode="refresh")
    c.dt_h = DT
    if how == "tag_equal":
        res = c.run(t_end=4 * DT, rain=lambda t: 0.0, start=ck)
        assert np.array_equal(res.V_seg, full.V_seg[2:]) and np.array_equal(res.seg_carry, full.seg_carry[2:])
    else:
        with pytest.raises(ValueError):
            c.run(t_end=4 * DT, rain=lambda t: 0.0, start=ck)


@pytest.mark.parametrize("m,mode", [(2, "refresh"), (4, "refresh"), (2, "restart")])
def test_C14_the_record_exports_the_frozen_cap_and_each_refresh_pieces_read_back(r_c, m, mode):
    """§10-3: the per-cell frozen coarse cap in both modes; in the refresh mode each piece's removed volume and capture, the request
    equal to min(W / d_i, cap), and the pieces' captures summing to M47's booked capture per segment."""
    c, net, host, res, cks = _run(r_c, m=m, mode=mode)
    area = host.area
    for r_ in [x for x in c.fb_iterates if x["retained"]]:
        m49 = r_["m49"]
        V0 = np.asarray(cks[r_["k"]]["V"], float)
        caps = _cap_of(c, net, 2.0 * np.asarray(r_["V_mid_out"]) - V0, DT, area)
        cap_seg = {cc: max(caps[s.sid], 0.0) for s in net.segments for cc in c.seg_sump.get(s.sid, [])}
        assert len(m49["cap_m_d"]) == len(m49["cells"])
        for n_, cc in enumerate(m49["cells"]):
            want = cap_seg[tuple(cc)]
            assert abs(m49["cap_m_d"][n_] - want) <= 1e-12 * max(1.0, want)
        if mode == "restart":
            assert all("capture_m3" not in pc for pc in m49["pieces"])        # the restart mode's read-back is the coarse one
            continue
        for pc in m49["pieces"]:
            for n_ in range(len(m49["cells"])):
                want = min(pc["W_start_m"][n_] / pc["d"], m49["cap_m_d"][n_])
                assert abs(pc["request_m_d"][n_] - want) <= 1e-15 * max(1.0, want)
                assert 0.0 <= pc["removed_m3"][n_] <= max(-pc["top_m_d"][n_], 0.0) * pc["d"] * area * (1 + 1e-12) + 1e-15
                assert pc["capture_m3"][n_] >= 0.0
        for k_, s in enumerate(net.segments):
            idx = [n_ for n_, cc in enumerate(m49["cells"]) if tuple(cc) in set(c.seg_sump.get(s.sid, []))]
            got = sum(pc["capture_m3"][n_] for pc in m49["pieces"] for n_ in idx)
            assert abs(r_["m47"]["capture_m3"][k_] - got) <= 1e-15 * max(1.0, got)


@pytest.mark.parametrize("bad", [2.5, True, "2"])
def test_C15_the_ladder_refuses_a_non_integer_piece_count_before_any_conversion(monkeypatch, bad):
    from test_w4b_extensions import _ladder
    w = _ladder()
    got = []

    class Spy:
        def __init__(self, *a, **kw):
            got.append(kw)
    monkeypatch.setattr(w, "Coupler", Spy)
    cfg = w.box("pad", "loam", 0.25, sumps=True)
    with pytest.raises(ValueError):
        w.coupler_for(cfg, "pad", 0.21, host=None, native_handoff="same", drain_pieces=bad, drain_mode="refresh")
    with pytest.raises(ValueError):
        w.run_coupled(cfg, "pad", 0.21, "/nonexistent", native_handoff="same", drain_pieces=bad, drain_mode="refresh", host_restart_split=2)
    w.coupler_for(cfg, "pad", 0.21, host=None, native_handoff="same", drain_pieces=np.int64(2), drain_mode="refresh")
    assert not got[:-1] and got[-1]["drain_pieces"] == 2
