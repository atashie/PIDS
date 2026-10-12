"""W4b-2e (prereg docs/plans/2026-10-11-W4b-2e-empty-transition-prereg.md §2.4): M30 the Aitken clamp as a setting, M31 the
map probe (the loop's own iterate body from the restored chunk-start state, nothing booked), the driver's readings and the
window identity. Mock hosts and synthetic archives; no ParFlow.

The mock empty transition: the pad chain empty at t = 0 over a deep table (0.9 m), a constant supply of 0.02 m^3/d per
segment, the responding host. Every chunk starts empty (the accepted exchange takes the whole supply), iterate 0 is the
no-flow branch, and in chunk 1 an Aitken weight 1.0875 sends iterate 3 to a negative channel trial (the empty branch) -- the
dry-loam windows' pattern (prereg F3, F4) at mock scale."""
import json
import os

import numpy as np
import pytest

from test_w4b_extensions import _ladder                                 # noqa: E402
from test_w4b1d_stability import RespondingHost, _chain                # noqa: E402

DT, Q, WT = 1 / 288, 0.02, 0.9


def _e():
    _ladder()
    import w4b2e
    return w4b2e


def _mock(clamp=None, n_chunks=2, start=None, t_end=None, probe=None, on_chunk_start=None, archive=True, sink=None, host=True,
          host_cls=RespondingHost):
    make = lambda cfg: host_cls(cfg, WT, r_c=np.full(cfg.ny, 0.3), kernel_cols=(5, 6, 7), ring_cols=(4, 8))
    fb = dict(host=host)
    if clamp is not None:
        fb["clamp"] = clamp
    c, net, cfg, h = _chain("pad", "loam", WT, 0.21, host=make, feedback=fb, archive_iterates=archive,
                            supply=lambda t0, t1: np.full(19, Q * (t1 - t0)))
    assert net.n == 19
    c.dt_h = DT
    c.iterate_sink = sink
    out = c.run(t_end=(n_chunks * DT if t_end is None else t_end), rain=lambda t: 0.0, V0=(None if start is not None else np.zeros(net.n)),
                start=start, on_chunk_start=on_chunk_start, probe=probe)
    return c, net, h, out


@pytest.fixture(scope="module")
def base():
    """The registered loop (no clamp given) over two chunks, every iterate archived, the chunk-start checkpoints kept."""
    cks = {}
    c, net, h, res = _mock(on_chunk_start=lambda k, ck: cks.__setitem__(k, ck))
    return dict(c=c, net=net, res=res, cks=cks, recs=json.loads(json.dumps(c.fb_iterates)))


# ---- M30: the clamp --------------------------------------------------------------------------------------------------------
def test_the_mock_reproduces_the_empty_transition(base):
    """The test bed is not vacuous: chunk 1 starts empty with supply, and an omega >= 1 update returns it to the empty branch."""
    recs = base["recs"]
    k1 = [r for r in recs if r["k"] == 1]
    assert all(v == 0.0 for v in k1[0]["V_mid_in"]) and all(x == "noflow" for x in k1[0]["contact"])
    ret = [r for r in recs if r["it"] > 0 and all(x == "noflow" for x in r["contact"])]
    assert len(ret) == 1 and min(ret[0]["V_mid_in"]) < 0.0 and ret[0]["omega_in"] >= 1.0
    assert not base["res"].fb_flag[1:].any()


def test_the_default_clamp_is_bit_identical_to_no_clamp(base):
    c, net, h, res = _mock(clamp=(0.05, 1.5))
    assert json.loads(json.dumps(c.fb_iterates)) == base["recs"]
    for f in ("times", "V_seg", "exchange_rate", "seg_wet", "seg_far", "fb_resid", "fb_flag", "fb_omega", "part_dS"):
        assert np.array_equal(getattr(res, f), getattr(base["res"], f)), f
    assert res.ledger == base["res"].ledger


def test_a_strictly_under_relaxed_clamp_keeps_every_positive_trial_positive(base):
    c, net, h, res = _mock(clamp=(0.05, 0.95))
    recs = json.loads(json.dumps(c.fb_iterates))
    assert all(r["omega_in"] is None or r["omega_in"] <= 0.95 for r in recs)
    by = {}
    for r in recs:
        by.setdefault((r["k"], r["attempt"]), []).append(r)
    for seq in by.values():                                             # per attempt: a positive channel trial stays positive
        for a, b in zip(seq, seq[1:]):
            for x, y in zip(a["V_mid_in"], b["V_mid_in"]):
                assert not (x > 0.0 and y <= 0.0)
    assert not any(r["it"] > 0 and all(x == "noflow" for x in r["contact"]) for r in recs)
    # the clamp changes nothing before the first registered weight above 0.95 (the record before it carries that weight as its
    # omega_out), and that step differs
    i = next(i for i, r in enumerate(base["recs"]) if r["omega_in"] is not None and r["omega_in"] > 0.95)
    assert recs[:i - 1] == base["recs"][:i - 1] and recs[i - 1] == dict(base["recs"][i - 1], omega_out=0.95)
    assert recs[i]["omega_in"] == 0.95 != base["recs"][i]["omega_in"] and recs[i]["V_mid_in"] != base["recs"][i]["V_mid_in"]


def test_the_clamp_must_be_an_interval_inside_zero_to_infinity():
    for bad in ((0.9, 0.5), (0.0, 0.95), (-0.1, 0.95), (0.5, 0.5)):
        with pytest.raises(ValueError, match="clamp"):
            _chain("pad", "loam", WT, 0.21, feedback=dict(host=False, clamp=bad))


# ---- M31: the probe --------------------------------------------------------------------------------------------------------
M0_LOCAL = ("inflow", "V_mid_in", "V_mid_out", "E", "Ew", "Ed", "F", "E_proposal", "Ew_proposal", "Ed_proposal", "F_proposal",
            "accepted", "gap_m3", "wet_frac", "contact")


def test_the_driver_registers_the_m0_field_lists():
    e = _e()
    assert e.M0_LOCAL == M0_LOCAL
    assert e.M0_COUPLED == M0_LOCAL + ("Psi_in", "Psi_out", "resid_raw_m", "resid_scaled", "resid_max", "capture_diag_m3")


def _probe_run(base, plan):
    """From chunk 1's checkpoint: evaluate the (input record, host) pairs of `plan` in order; returns (records, info, coupler, host)."""
    seen = {}
    def fn(evaluate, info):
        seen["info"] = info
        out = []
        for rec, host in plan:
            Psi = {int(k): v for k, v in rec["Psi_in"].items()}
            out.append(evaluate(rec["V_mid_in"], Psi, host=host))
        return out
    events = []
    c, net, h, out = _mock(start=base["cks"][1], t_end=2 * DT, probe=fn, sink=events.append)
    return json.loads(json.dumps(out)), seen["info"], c, h, events


def test_the_probe_reproduces_the_loop_iterates_and_is_order_free(base):
    e = _e()
    k1 = [r for r in base["recs"] if r["k"] == 1 and r["attempt"] == 0]
    r0, r1 = k1[0], k1[1]
    plan = [(r1, False), (r1, True), (r0, True), (r0, False), (r1, True), (r0, True)]       # reverse order, both maps, repeats
    out, info, c, h, events = _probe_run(base, plan)
    # the loop's iterate 0 and 1, bit for bit, through the coupled map; the network / sub-model fields through the local map
    for got, (ref, host) in zip(out, plan):
        keys = e.M0_COUPLED if host else e.M0_LOCAL
        assert e.fields_identical(ref, got, keys)["pass_"], (ref["it"], host, e.fields_identical(ref, got, keys))
    assert out[4] == dict(out[1], probe=out[4]["probe"]) and out[5] == dict(out[2], probe=out[5]["probe"])   # repeated: identical
    for a, b in ((out[0], out[1]), (out[3], out[2])):                   # local vs coupled at equal inputs
        assert e.fields_identical(a, b, M0_LOCAL)["pass_"]
        assert len(a["resid_scaled"]) == 19 and len(b["resid_scaled"]) > 19 and a["Psi_out"] == a["Psi_in"] and a["host"] is None
    assert [x["probe"] for x in out] == [dict(index=i, host=hh) for i, (_r, hh) in enumerate(plan)]
    # the hook's state is the loop's attempt 0
    assert info["dt"] == r0["dt"] and info["t"] == r0["t"] and np.array_equal(info["inflow"], r0["inflow"])
    assert {str(k): [float(x) for x in v] for k, v in info["Psi0"].items()} == r0["Psi_in"] and np.array_equal(info["V"], r0["V_mid_in"])
    assert info["names"][:19] == info["names_local"] and len(info["names"]) == len(r0["resid_scaled"])


def test_after_the_probe_nothing_is_booked_and_the_state_is_the_chunk_start(base):
    ck = base["cks"][1]
    r0 = [r for r in base["recs"] if r["k"] == 1][0]
    out, info, c, h, events = _probe_run(base, [(r0, True), (r0, False)])
    assert len(out) == 2 and c.fb_iterates == [] and events == [] and c.stopped is None
    assert h.t == ck["t"] and np.array_equal(h.press, ck["host"]["press"])
    for sid, m in c.subs.items():
        assert np.array_equal(m.state()["psi"], ck["subs"][sid]["psi"]) and m.t == ck["subs"][sid]["t"]


def test_the_probe_needs_the_feedback_loop_and_a_host_evaluation_needs_the_host(base):
    with pytest.raises(ValueError, match="probe"):
        c, net, cfg, h = _chain("pad", "loam", WT, 0.21)
        c.run(t_end=DT, rain=lambda t: 0.0, probe=lambda ev, info: None)
    r0 = [r for r in base["recs"] if r["k"] == 1][0]
    def fn(evaluate, info):
        return evaluate(r0["V_mid_in"], {int(k): v for k, v in r0["Psi_in"].items()}, host=True)
    with pytest.raises(ValueError, match="host"):
        _mock(start=base["cks"][1], t_end=2 * DT, probe=fn, host=False)


# ---- review 2026-10-12 §4: a failed probe evaluation leaves the host at the chunk start too -------------------------------------
class _FailingHost(RespondingHost):
    """RespondingHost that counts its restores by reason. `fail = "advance"` fails the next chunk part-way, after its clock and
    pressure have moved (a native failure inside the host advance); `fail_restore` makes the next restore raise."""
    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self.restores, self.fail, self.fail_restore = {}, None, False

    def run_chunk(self, dt, top, src):
        if self.fail == "advance":
            self.fail = None
            self.press = self.press + 0.125
            self.t += 0.5 * dt
            raise RuntimeError("injected native failure")
        super().run_chunk(dt, top, src)

    def restore(self, snap, reason="policy"):
        self.restores[reason] = self.restores.get(reason, 0) + 1
        if self.fail_restore:
            self.fail_restore = False
            raise OSError("injected restore failure")
        super().restore(snap, reason)


def _failing_probe(base, monkeypatch, where, restore_fails=False):
    """From chunk 1's checkpoint: a host evaluation of iterate 1's input that fails `where` ('advance': inside the host's chunk;
    'after': building the record, after a successful host step), then -- the failure caught -- the same evaluation again.
    Returns (the caught error, the host's state at the catch, the recovered record, the host)."""
    from pids_network.sidecar.coupler import Coupler
    r1 = [r for r in base["recs"] if r["k"] == 1 and r["attempt"] == 0][1]
    Psi = {int(k): v for k, v in r1["Psi_in"].items()}
    arm = dict(after=False)
    real = Coupler._iterate_record
    def record(self, *a, **kw):
        if arm["after"]:
            arm["after"] = False
            raise KeyError("injected record failure")
        return real(self, *a, **kw)
    monkeypatch.setattr(Coupler, "_iterate_record", record)
    hosts, seen = [], {}
    def cls(*a, **kw):
        hosts.append(_FailingHost(*a, **kw))
        return hosts[-1]
    def fn(evaluate, info):
        h = hosts[0]
        h.restores = {}                                                 # count from the probe's start (run(start=) restored once)
        if where == "advance":
            h.fail = "advance"
        else:
            arm["after"] = True
        h.fail_restore = restore_fails
        try:
            evaluate(r1["V_mid_in"], Psi, host=True)
        except Exception as err:                                        # noqa: BLE001 -- the test inspects it
            seen["err"] = err
            seen["state"] = dict(t=h.t, press=h.press.copy(), Q=h.Q_rows.copy(), restores=dict(h.restores))
        seen["rec"] = evaluate(r1["V_mid_in"], Psi, host=True)
        return seen
    c, net, h, out = _mock(start=base["cks"][1], t_end=2 * DT, probe=fn, host_cls=cls)
    return seen.get("err"), seen.get("state"), json.loads(json.dumps(seen["rec"])), h, r1


@pytest.mark.parametrize("where", ["advance", "after"])
def test_a_failed_probe_evaluation_restores_the_host_and_a_later_one_is_unaffected(base, monkeypatch, where):
    e = _e()
    ck = base["cks"][1]
    err, st, rec, h, r1 = _failing_probe(base, monkeypatch, where)
    want = RuntimeError if where == "advance" else KeyError
    assert type(err) is want and "injected" in str(err)                  # the original exception, not a restore's
    assert st["t"] == ck["t"] and np.array_equal(st["press"], ck["host"]["press"]) and np.array_equal(st["Q"], ck["host"]["Q"])
    assert st["restores"] == {"probe": 1}                                 # the host's own bookkeeping: one probe restore, nothing else
    # the recovered evaluation equals the loop's iterate 1 from a fresh checkpoint (M0's coupled fields, bit for bit)
    assert e.fields_identical(r1, rec, e.M0_COUPLED)["pass_"], e.fields_identical(r1, rec, e.M0_COUPLED)
    assert rec["probe"] == dict(index=1, host=True) and h.restores == {"probe": 2}
    assert h.t == ck["t"] and np.array_equal(h.press, ck["host"]["press"])


def test_a_failed_restore_after_a_failed_evaluation_keeps_the_original_exception(base, monkeypatch):
    err, st, rec, h, r1 = _failing_probe(base, monkeypatch, "after", restore_fails=True)
    assert type(err) is KeyError and "injected record failure" in str(err)
    assert any("restore" in n and "injected restore failure" in n for n in getattr(err, "__notes__", []))


# ---- the readings (prereg §3), one synthetic case per class ------------------------------------------------------------------
def _lrec(V_out, contact, E_prop, acc, r_fill):
    return dict(V_mid_out=list(V_out), contact=list(contact), E_proposal=list(E_prop), accepted=list(acc), resid_scaled=list(r_fill),
                V_mid_in=[0.0] * len(V_out))


def _ray(kind):
    """Two channels (u = 1e-5, 2e-5) and a drywell; the local map's records on S_L."""
    e = _e()
    u = np.array([1e-5, 2e-5, 3e-6])
    out = []
    for s in e.S_L:
        if s == 0:
            out.append((s, _lrec(u, ["noflow"] * 3, [0.0] * 3, [0.0] * 3, [-50.0, -60.0, -5.0])))
            continue
        V = s * u
        if kind == "corner":
            out.append((s, _lrec([0.0, 0.0, 0.0], ["head", "head", "head"], [1.4, 1.5, 0.06], [0.39, 0.40, 0.0], [0.3, -0.2, 0.1])))
        elif kind == "ponded":
            Vo = 2 * V if s == 1 else [0.0, 0.0, 0.0]
            out.append((s, _lrec(Vo, ["head"] * 3, [1.4, 1.5, 0.06], [0.39, 0.40, 0.0], [0.3, -0.2, 0.1])))
        else:                                                            # neither: no jump (|r_fill(1e-6)| > 1)
            out.append((s, _lrec([0.0, 0.0, 0.0], ["head"] * 3, [1.4, 1.5, 0.06], [0.39, 0.40, 0.0], [3.0 if s == 1e-6 else 0.3, -0.2, 0.1])))
    return out, u


def test_m1_reads_each_class():
    e = _e()
    for kind, want in (("corner", "inadmissible corner"), ("ponded", "aggregate non-depletion"), ("neither", "neither")):
        ray, u = _ray(kind)
        m = e.m1_reading(ray, u, channels=[0, 1])
        assert m["reading"] == want, (kind, m)
    ray, u = _ray("corner")
    m = e.m1_reading(ray, u, channels=[0, 1])
    assert m["a"] and m["b"] and m["c"] and m["U"] == pytest.approx(3e-5, rel=1e-12) and m["points"][0]["r_fill"] == -60.0
    ray[3][1]["E_proposal"][2] = 0.0                                     # the drywell's proposal at or below its accepted: (b) fails
    assert not e.m1_reading(ray, u, channels=[0, 1])["b"]


def test_m1_aggregate_non_depletion_is_not_a_root():
    """Review 2026-10-12 §3: u = (1e-5, 1e-5) and T(s u) = (2e-5, 0) at every s. The channel sums meet at s = 1, but no s solves
    both components (the first needs s = 2, the second s = 0). The classifier reports the aggregate observation, never a root."""
    e = _e()
    u = np.array([1e-5, 1e-5])
    ray = [(s, _lrec([2e-5, 0.0], ["noflow" if s == 0 else "head"] * 2, [0.0, 0.0] if s == 0 else [1.4, 1.5],
                     [0.0, 0.0] if s == 0 else [0.39, 0.40], [-50.0, -60.0] if s == 0 else [0.3, -0.2])) for s in e.S_L]
    m = e.m1_reading(ray, u, channels=[0, 1])
    assert not m["c"] and m["reading"] == "aggregate non-depletion" and "root" not in m["reading"]
    for s, rec in ray:                                                    # no sampled s is a componentwise fixed point
        assert not np.allclose(rec["V_mid_out"], s * u, rtol=0.0, atol=1e-12)


def _crec(psi_out):
    return dict(Psi_out={"0": list(psi_out[:2]), "1": list(psi_out[2:])}, resid_scaled=[0.5, 2.0], resid_max=2.0, limiting="far:0:1")


def test_m2_reads_each_class():
    e = _e()
    tol = 2e-4
    base_ = np.array([-1.0, -1.1, -1.2])
    def pts(jump, var):
        return [(0, _crec(base_)), (1e-6, _crec(base_ + jump)), (1e-4, _crec(base_ + jump + var)), (1e-2, _crec(base_ + jump + 2 * var)),
                (1, _crec(base_ + jump + 3 * var))]
    m = e.m2_reading(pts(0.03, 1e-4), tol)
    assert m["reading"] == "discontinuous at zero" and m["J"] == pytest.approx(0.03, rel=1e-12) and m["K"] == pytest.approx(1e-4, rel=1e-9)
    assert e.m2_reading(pts(1e-4, 1e-5), tol)["reading"] == "continuous"
    assert e.m2_reading(pts(0.03, 0.01), tol)["reading"] == "not separable"


def _att(resids):
    return [dict(resid_max=r) for r in resids]


def test_c1_and_the_combined_reading_read_each_class():
    e = _e()
    assert e.c1_reading({0: _att([9, 3, 0.5])}, flagged=False, halvings=0) == "converts at attempt 0"
    assert e.c1_reading({0: _att([9] * 8), 1: _att([9] * 8), 2: _att([9, 8, 3, 0.9])}, flagged=False, halvings=2) == "converts at attempt 2"
    assert e.c1_reading({2: _att([20, 9, 8, 7, 6, 5, 4, 3])}, flagged=True, halvings=2) == "flagged (contracting)"
    assert e.c1_reading({2: _att([20, 9, 8, 7, 6, 5, 6, 3])}, flagged=True, halvings=2) == "flagged (not contracting)"
    assert e.c1_reading(None, flagged=None, halvings=None, infeasible="stalled") == "infeasible"
    assert e.c1_reading({0: _att([9, 3, 0.5])}, flagged=False, halvings=0, cost_limited=True) == "cost-limited"
    assert e.combined_reading(True, "converts at attempt 0", 0) == "the extrapolation path"
    assert e.combined_reading(True, "flagged (contracting)", 0) == "the far contraction"
    assert e.combined_reading(False, "converts at attempt 0", 0) == "not readable (identity)"
    assert e.combined_reading(True, "converts at attempt 0", 1) == "not readable (construction)"
    assert e.combined_reading(True, "infeasible", 0) == "not readable (infeasible)"
    assert e.combined_reading(True, "cost-limited", 0) == "not readable (cost-limited)"


def test_the_predictions_are_scored_as_registered():
    e = _e()
    win = lambda I, M0, m1, m2, J, c1, comb, ev: dict(I=I, M0=M0, M1=m1, M2=m2, J=J, C1=c1, combined=comb, k_star_evals=ev)
    hit = dict(fo=win(True, True, "inadmissible corner", "discontinuous at zero", 0.01, "converts at attempt 1", "the extrapolation path", 12),
               rc=win(True, True, "inadmissible corner", "discontinuous at zero", 0.01, "converts at attempt 0", "the extrapolation path", 6))
    p = e.score_predictions(hit, tol_p=2e-4)
    assert all(p[k]["hit"] for k in ("P1", "P2", "P3", "P4", "P5", "P6")), p
    miss = json.loads(json.dumps(hit))
    miss["rc"]["C1"], miss["rc"]["k_star_evals"], miss["fo"]["J"] = "converts at attempt 1", 9, 1e-3
    p = e.score_predictions(miss, tol_p=2e-4)
    assert not p["P5"]["hit"] and not p["P6"]["hit"] and not p["P4"]["hit"] and p["P3"]["hit"]


# ---- the window identity (prereg §3.1) on synthetic archives ---------------------------------------------------------------
def _deck(d, name, stop, ic, press):
    with open(os.path.join(d, f"{name}.out.pftcl"), "w") as f:
        f.write(f'pfset TimingInfo.StopTime "{stop}"\npfset Geom.domain.ICPressure.FileName "{ic}"\n')
    with open(os.path.join(d, f"{name}.out.press.00001.pfb"), "wb") as f:
        f.write(press)


LANES = dict(lane_all=[0, 1], lane_gap=[1])


def _window_pair(tmp_path, pre=3, n_win=3):
    """D: `pre` chunks, then the window (`n_win` flagged chunks, where D stopped); I: the window's exact replay from D's
    checkpoint at chunk `pre` -- its series rows 1.. are D's rows pre + 1.., its row 0 the start's placeholders, its records,
    host rows and decks D's window's (the records re-indexed from k = 0), its stream committed chunk by chunk."""
    w = _ladder()
    from pids_network.sidecar import parflow_host as ph
    n = pre + n_win
    times = np.round(0.05 + 0.01 * np.arange(n + 1), 12)
    rows = [dict(t0=float(times[i]), dt=0.01, name=f"c{i:04d}a0", native=dict(steps=3 + i), resid=1e-9 * i,
                 edge_out=[1e-3 * (i + 1), 5e-4 * (i + 1)]) for i in range(n)]          # outflow before the window too (RC's case)
    recs = [dict(k=k, attempt=0, it=it, t=float(times[k]), dt=0.01, retained=(it == 1), inflow=[0.1 * k, 0.2], V_mid_in=[0.0, 1e-5 * it],
                 V_mid_out=[1e-5, 0.0], resid_max=10.0 - it, omega_in=(None if it == 0 else 0.5), omega_out=(0.5 if it == 0 else None))
            for k in range(n) for it in (0, 1)]
    V = np.outer(np.arange(n + 1), [1.0, 2.0]) * 1e-4
    end = dict(press=np.arange(8.0).reshape(2, 2, 2), satur=np.full((2, 2, 2), 0.5), pond=np.zeros((2, 2)),
               part_names=np.array(["w:0", "d:0"], dtype=object), top_storage=np.zeros((0, 2)))
    def run_dir(name, lo):
        d = str(tmp_path / name)
        os.makedirs(d)
        row0 = lambda a: np.concatenate([np.zeros_like(a[:1]) if lo else a[:1], a[lo + 1:]], axis=0)
        lane = {k: np.array(ph.lane_series(rows[lo:], cols)) for k, cols in LANES.items()}       # cumulative over the run's own rows
        np.savez(os.path.join(d, "coupled.npz"), rows=json.dumps(rows[lo:]), times=times[lo:], V_seg=row0(V),
                 fb_flag=np.concatenate([[False], np.ones(n - lo, bool)]), lane_all=lane["lane_all"], lane_gap=lane["lane_gap"],
                 coupler_ledger=json.dumps(dict(resid=float(lo))), **end)
        mine = [dict(r, k=r["k"] - lo) for r in recs if r["k"] >= lo]
        with open(os.path.join(d, "iterates.json"), "w") as f:
            json.dump(dict(names=["fill:0", "fill:1"], records=mine), f)
        for i in range(lo, n):
            for nm in (f"c{i:04d}a0", f"c{i:04d}r1a0"):
                _deck(d, nm, 0.01, f"c{i - 1:04d}a0.out.press.00001.pfb", bytes([i, 7, 7]))
        if lo:
            log = w.IterateLog(os.path.join(d, "iterates.jsonl"), header=dict(caller=dict(checkpoint="ck")))
            log(dict(event="names", names=["fill:0", "fill:1"]))
            for k in range(n - lo):
                rs = [r for r in mine if r["k"] == k]
                for r in rs:
                    log(dict(event="iterate", rec=dict(r, retained=False)))
                log(dict(event="accept", k=k, attempt=rs[-1]["attempt"], it=rs[-1]["it"], t=rs[-1]["t"], dt=0.01, flagged=True))
                log(dict(event="chunk_commit", k=k, t=rs[-1]["t"], dt=0.01, t_end=rs[-1]["t"] + 0.01, flagged=True))
            log(dict(event="end", status="stopped", stopped=dict(reason="window"), n_records=len(mine)))
            log.close()
        return d
    return run_dir("D", 0), run_dir("I", pre)


def test_the_window_identity_passes_on_an_exact_replay(tmp_path):
    e = _e()
    D, I = _window_pair(tmp_path)
    g = e.window_identity(D, I, kstar=3, host_k0=3, lanes=LANES)
    assert g["passes"], g
    assert list(g["clauses"]) == ["1_records", "2_native", "3_window", "4_rows", "5_series", "6_stream"]
    assert g["clauses"]["2_native"]["compared"] == 6 and g["clauses"]["1_records"]["records"]["compared"] == 6
    assert set(g["clauses"]["5_series"]["series"]) == {"V_seg", "fb_flag", "lane_all", "lane_gap"}


def test_the_lane_arrays_are_compared_through_lane_series_of_the_window_rows(tmp_path):
    """Prereg §7 deviation 2: the lane arrays are cumulative over the run's own host rows; with outflow before the window (RC's
    D: 1.474e-4 m^3 at k*) the registered column-wise form fails by construction, the window rows' lane_series does not."""
    e = _e()
    D, I = _window_pair(tmp_path)
    g = e.window_identity(D, I, kstar=3, host_k0=3)
    assert not g["passes"] and g["clauses"]["5_series"]["bad"] == ["lane_all", "lane_gap"]
    assert all(v["pass_"] for k, v in g["clauses"].items() if k != "5_series")
    assert e.window_identity(D, I, kstar=3, host_k0=3, lanes=LANES)["passes"]


def _flip_npz(path, key, fn):
    z = dict(np.load(path, allow_pickle=True))
    z[key] = fn(z[key])
    np.savez(path, **z)


def _flip(a, i):
    """One bit of element i (flat) of a float / bool array."""
    a = np.array(a)
    flat = a.reshape(-1)
    if a.dtype == bool:
        flat[i] = not flat[i]
    else:
        flat[i] = np.frombuffer((np.frombuffer(flat[i].tobytes(), np.uint64) ^ np.uint64(1)).tobytes(), a.dtype)[0]
    return a


@pytest.mark.parametrize("where", ["series", "lane", "flag", "row", "press_file", "deck_stop", "missing_deck", "extra_deck", "record",
                                   "times", "end_field", "stream_commit", "stream_accept", "stream_end", "stream_record"])
def test_a_one_bit_change_fails_the_window_identity(tmp_path, where):
    e = _e()
    D, I = _window_pair(tmp_path)
    zp = os.path.join(I, "coupled.npz")
    if where == "series":
        _flip_npz(zp, "V_seg", lambda a: _flip(a, 5))
    elif where == "lane":
        _flip_npz(zp, "lane_all", lambda a: _flip(a, 4 + 2))                # row 1 (the cumulative), column 2
    elif where == "flag":
        _flip_npz(zp, "fb_flag", lambda a: _flip(a, 2))
    elif where == "row":
        _flip_npz(zp, "rows", lambda s: json.dumps([dict(r, resid=float(_flip([r["resid"]], 0)[0])) if i == 1 else r
                                                    for i, r in enumerate(json.loads(str(s)))]))
    elif where == "press_file":
        p = os.path.join(I, "c0004r1a0.out.press.00001.pfb")
        b = open(p, "rb").read()
        open(p, "wb").write(bytes([b[0] ^ 1]) + b[1:])
    elif where == "deck_stop":
        _deck(I, "c0004a0", 0.02, "c0003a0.out.press.00001.pfb", bytes([4, 7, 7]))
    elif where == "missing_deck":
        os.remove(os.path.join(I, "c0005r1a0.out.pftcl"))
    elif where == "extra_deck":
        _deck(I, "c0005r2a0", 0.01, "c0004a0.out.press.00001.pfb", bytes([5, 7, 7]))
    elif where == "record":
        p = os.path.join(I, "iterates.json")
        it = json.load(open(p))
        it["records"][3]["V_mid_in"][1] = float(np.nextafter(it["records"][3]["V_mid_in"][1], 1.0))
        json.dump(it, open(p, "w"))
    elif where == "times":
        _flip_npz(zp, "times", lambda a: _flip(a, 1))
    elif where == "end_field":
        _flip_npz(zp, "press", lambda a: _flip(a, 3))
    else:
        p = os.path.join(I, "iterates.jsonl")
        lines = open(p).read().splitlines()
        if where == "stream_commit":
            lines = [ln for ln in lines if not ('"chunk_commit"' in ln and '"k": 2,' in ln)]
        elif where == "stream_accept":
            lines = [ln for ln in lines if not ('"accept"' in ln and '"k": 1,' in ln)]
        elif where == "stream_end":
            lines = [ln.replace('"window"', '"wall_cap"') for ln in lines]
        else:
            i = next(i for i, ln in enumerate(lines) if '"iterate"' in ln)
            ev = json.loads(lines[i])
            ev["rec"]["resid_max"] = float(np.nextafter(ev["rec"]["resid_max"], 0.0))
            lines[i] = json.dumps(ev)
        open(p, "w").write("\n".join(lines) + "\n")
    g = e.window_identity(D, I, kstar=3, host_k0=3, lanes=LANES)
    assert not g["passes"], (where, g)


# ---- the review stage's helpers (review 2026-10-12 §1, §2; read only) ---------------------------------------------------------
def test_full_decks_equal_compares_every_byte_of_each_named_deck(tmp_path):
    e = _e()
    a, b = tmp_path / "a", tmp_path / "b"
    a.mkdir(); b.mkdir()
    for nm, txt in (("c0018a0", "pfset A 1\npfset B 2\n"), ("c0018r1a0", "pfset A 1\n")):
        (a / f"{nm}.out.pftcl").write_text(txt); (b / f"{nm}.out.pftcl").write_text(txt)
    r = e.full_decks_equal(str(a), str(b), ["c0018a0", "c0018r1a0"])
    assert r["pass_"] and r["compared"] == 2 and r["equal"] == 2
    (b / "c0018r1a0.out.pftcl").write_text("pfset A 1 \n")                # one byte the two-field comparator would not read
    r = e.full_decks_equal(str(a), str(b), ["c0018a0", "c0018r1a0"])
    assert not r["pass_"] and r["unequal"] == ["c0018r1a0"]
    r = e.full_decks_equal(str(a), str(b), ["c0018a0", "c0018r9a0"])
    assert not r["pass_"] and r["missing"] == ["c0018r9a0"] and r["compared"] == 1


def test_relaxation_trace_reads_the_update_and_the_ratios():
    e = _e()
    om = 0.95
    V = [np.array([2e-5, 1e-5, 7.0])]                                     # two channels and a drywell (not read)
    for _ in range(3):
        V.append(V[-1] + om * (np.array([0.0, 0.0, 7.0]) - V[-1]))
    res = [100.0, 5.001, 0.25, 0.0125]
    recs = [dict(it=i, omega_in=(None if i == 0 else om), resid_max=res[i], V_mid_in=list(V[i]), V_mid_out=[0.0, 0.0, 7.0])
            for i in range(4)]
    t = e.relaxation_trace(recs, n_ch=2)
    assert [x["it"] for x in t] == [0, 1, 2, 3] and "ratio" not in t[0]
    assert t[1]["ratio"] == pytest.approx(0.05001) and t[1]["ratio_minus_1_minus_omega"] == pytest.approx(1e-5, abs=1e-12)
    assert all(x["update_rel_dev"] <= 1e-15 for x in t[1:])
    assert t[3]["V_in_max"] == pytest.approx(2e-5 * 0.05 ** 3) and t[3]["V_out_max"] == 0.0
    recs[2]["V_mid_in"][0] *= 1.001                                      # an update the loop's formula does not give
    assert e.relaxation_trace(recs, n_ch=2)[2]["update_rel_dev"] > 1e-4


ARCH = os.path.expanduser("~/parflow-runs/w4b2e")


@pytest.mark.skipif(not os.path.exists(os.path.join(ARCH, "W4b2e_gates.json")), reason="the W4b-2e archive is not on this machine")
def test_the_archived_readings_and_gates_reproduce_after_the_review_fixes():
    """Review 2026-10-12 §3: the renamed label is a branch neither window took. M1 and M2, recomputed from each window's
    probe_records.json, equal W4b2e_M.json; the summary, recomputed from the stage JSONs, equals W4b2e_gates.json."""
    e = _e()
    M = json.load(open(os.path.join(ARCH, "W4b2e_M.json")))
    for name in e.WINDOWS:
        win = e.window(name)
        got = json.load(open(os.path.join(ARCH, f"M_{name}", "probe_records.json")))
        r = json.loads(json.dumps(e.m_readings(win, got), default=float))
        for key in ("M1", "M2"):
            assert r[key] == M["windows"][name][key], (name, key)
    assert json.loads(json.dumps(e.summary_of(ARCH), default=float)) == json.load(open(os.path.join(ARCH, "W4b2e_gates.json")))
