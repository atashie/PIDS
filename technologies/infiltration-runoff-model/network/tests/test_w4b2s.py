"""W4b-2s (prereg docs/plans/2026-10-16-W4b-2s-area-candidate-prereg.md §2.7): M38 the accepted-state contact ledger, gate W-C's
and gate W-I1's comparators, the readers of L, F and E, and W's arguments. Synthetic inputs, W4b-2t's mock and synthetic
archives; no ParFlow. Written before the code.

Test 5 builds C2's arguments by W4b-2q's own `_c_run` with `run_coupled` replaced by a recorder (nothing runs); it reads K_fo's
`coupled.npz` (the forced schedule) and W4b2q_C2.json from the archives, read only."""
import copy
import json
import os

import numpy as np
import pytest

import test_w4b2t as U
import test_w4b2w as T
from test_w4b_extensions import _ladder                                  # noqa: E402


def _s():
    _ladder()
    import w4b2s
    return w4b2s


# ---- 1. M38 on synthetic inputs -------------------------------------------------------------------------------------------
L_SEG, P_SEG = np.array([0.2, 0.3]), np.array([0.875, 0.875])
T_SYN = np.array([0.0, 0.01, 0.02, 0.03, 0.04, 0.05, 0.06])


def _syn_inp():
    """Two segments, six chunks, checkpoints at the starts of chunks 0-5 (the identity covers chunks 0-4). Segment 0 is closed
    on chunks 1-3 (U = 0) and keeps its dry storage there; segment 1 stays open."""
    n, m = 6, 2
    w = np.array([[0.9, 0.8], [0.95, 0.8], [0.95, 0.8], [0.95, 0.8], [0.9, 0.8], [0.9, 0.8]])
    U_ = np.array([[0.1, 0.2], [0.0, 0.2], [0.0, 0.2], [0.0, 0.2], [0.1, 0.2], [0.1, 0.2]])
    S_ = np.full((n, m), 0.15)
    S_w = np.array([[0.20 + 0.01 * k, 0.30 + 0.002 * k] for k in range(6)])
    S_d = np.array([[0.100, 0.20], [0.105, 0.19], [0.105, 0.18], [0.105, 0.17], [0.105, 0.16], [0.110, 0.15]])
    dS_wet, dS_dry = np.zeros((n, m)), np.zeros((n, m))
    for k in range(5):
        dS_wet[k] = L_SEG * w[k] * (S_w[k + 1] - S_w[k])
        dS_dry[k] = L_SEG * (1.0 - w[k]) * (S_d[k + 1] - S_d[k])
    Ed = np.array([[-1e-4, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [-2e-4, 0.0], [-1e-4, 0.0]])
    Fd = np.array([[3e-5, 1e-5], [0.0, 1e-5], [0.0, 1e-5], [0.0, 1e-5], [4e-5, 1e-5], [1e-5, 1e-5]])
    dt = np.diff(T_SYN)[:, None]
    psi = np.zeros((6, m, 3))
    psi[:, 0] = [-0.1, -0.2, -0.3]
    psi[4, 0] = [-0.15, -0.2, -0.25]                                     # redistributed while closed
    psi[5, 0] = [-0.15, -0.2, -0.25]
    sk, uk = np.zeros((n, m, 4)), np.zeros((n, m, 4))
    sk[..., 2] = sk[..., 3] = S_ / 2.0                                    # the wet part on the two lower band layers
    uk[..., 0] = uk[..., 1] = U_ / 2.0                                    # the dry part on the two upper ones
    return dict(L=L_SEG.copy(), P=P_SEG.copy(), t=T_SYN.copy(), w=w, S=S_, U=U_, Vmid=np.full((n, m), 1e-3), Ed=Ed, Ew=np.full((n, m), 0.01),
                F_dry=Fd, Q_dry=Ed * dt, F_dry_vol=Fd * dt, dS_wet=dS_wet, dS_dry=dS_dry, dS_sub=dS_wet + dS_dry, S_w=S_w, S_d=S_d, psi_d=psi,
                sk=sk, uk=uk,
                psi_far=np.full((n, m), -0.5), psi_far_dry=np.where(U_ > 0.0, -0.6, np.nan), contact_dry=[["seepage" if u > 0 else "noflow" for u in row] for row in U_],
                endpoints=(0.02, 0.06))


def _rec(k, it, u, ed=(0.0, 0.0), edp=(0.0, 0.0), cd=("seepage", "seepage"), attempt=0, resid=0.5, lim="fill:0", s=(0.15, 0.15), V=(1e-3, 1e-3)):
    return dict(k=k, attempt=attempt, it=it, retained=False, u_sum=list(u), s_sum=list(s), V_mid_in=list(V), Ed=list(ed), Ed_proposal=list(edp),
                contact_dry=list(cd), resid_max=resid, limiting=lim)


def test_M38_the_reweighting_and_the_identity():
    s = _s()
    inp = _syn_inp()
    led = s.ledger(inp)
    assert led["identity"]["chunks"] == 5 and led["identity"]["max_abs"] <= 1e-15
    for k in range(1, 6):
        for j in range(2):
            want = L_SEG[j] * (inp["w"][k, j] - inp["w"][k - 1, j]) * (inp["S_w"][k, j] - inp["S_d"][k, j])
            assert abs(led["R"][k][j] - want) <= 1e-18, (k, j)
    assert led["R"][0] == [0.0, 0.0]                                      # w_(-1) = w_0
    assert led["R"][1][0] != 0.0 and led["R"][4][0] != 0.0                # the closure and the reopening re-weight
    assert abs(led["R_total"] - float(np.sum(led["R"]))) <= 1e-18 and abs(led["R_abs_total"] - float(np.abs(led["R"]).sum())) <= 1e-18
    I = lambda k, j: L_SEG[j] * (inp["w"][k, j] * inp["S_w"][k + 1, j] + (1 - inp["w"][k, j]) * inp["S_d"][k + 1, j])
    assert abs(led["I"][2][0] - I(2, 0)) <= 1e-18
    assert led["parts_consistency"] <= 1e-18
    assert set(led["R_cum_to"]) == {"0.02", "0.06"} and abs(led["R_cum_to"]["0.02"] - float(np.sum(led["R"][:2]))) <= 1e-18
    bad = copy.deepcopy(inp)
    bad["dS_dry"][2, 0] += 1e-9
    bad["dS_sub"][2, 0] += 1e-9
    lb = s.ledger(bad)
    assert abs(lb["identity"]["max_abs"] - 1e-9) <= 1e-15 and lb["identity"]["at"] == [2, 0] and lb["parts_consistency"] <= 1e-18
    bad["dS_sub"][3, 1] += 1e-13
    assert s.ledger(bad)["parts_consistency"] >= 0.9e-13


def test_M38_closures_reopenings_durations_and_the_open_side():
    s = _s()
    led = s.ledger(_syn_inp())
    tr = led["transitions"]
    assert [(x["seg"], x["k"]) for x in tr["closures"]] == [(0, 1)] and [(x["seg"], x["k"]) for x in tr["reopenings"]] == [(0, 4)]
    c, r = tr["closures"][0], tr["reopenings"][0]
    assert c["Ed_open"] == -1e-4 and c["F_dry_open"] == 3e-5 and c["k_open"] == 0 and c["t"] == 0.01
    assert r["Ed_open"] == -2e-4 and r["F_dry_open"] == 4e-5 and r["k_open"] == 4
    iv = tr["intervals"]
    assert len(iv) == 1
    x = iv[0]
    assert (x["seg"], x["start"], x["end"], x["chunks"]) == (0, 1, 4, 3) and abs(x["days"] - 0.03) <= 1e-15
    assert x["S_d_close"] == x["S_d_open"] == 0.105 and x["L_dS"] == 0.0 and x["within"] and abs(x["bound"] - 3e-12) <= 1e-24
    assert abs(x["dpsi_max"] - 0.05) <= 1e-15 and not x["from_start"] and not x["open_end"]
    assert led["closed_count"] == 3
    inp = _syn_inp()                                                       # a run that starts closed and ends closed
    inp["U"][:, 1] = [0.0, 0.0, 0.2, 0.2, 0.0, 0.0]
    tr2 = s.ledger(inp)["transitions"]
    iv1 = [x for x in tr2["intervals"] if x["seg"] == 1]
    assert [(x["start"], x["end"], x["from_start"], x["open_end"]) for x in iv1] == [(0, 2, True, False), (4, None, False, True)]
    assert iv1[1]["within"] is None and iv1[1]["chunks"] is None
    assert [(x["seg"], x["k"]) for x in tr2["closures"]] == [(0, 1), (1, 4)]


def test_M38_the_areas_the_layer_47_share_the_receiving_layers_and_the_boundaries():
    s = _s()
    import w4b2a as a
    inp = _syn_inp()
    led = s.ledger(inp)
    ar = led["areas"]
    PL = P_SEG * L_SEG
    assert abs(ar["wet"][0][0] - 0.9 * PL[0]) <= 1e-15 and abs(ar["wet_L47"][0][0] - a.wet_share_L47(0.9) * 0.9 * PL[0]) <= 1e-15
    assert ar["wet_L47"][0][0] > 0.0 and abs(ar["dry_active"][0][0] - 0.1 * PL[0]) <= 1e-15 and ar["inactive"][0][0] == 0.0
    assert ar["dry_active"][1][0] == 0.0 and abs(ar["inactive"][1][0] - 0.05 * PL[0]) <= 1e-15
    assert abs(a.wet_share_L47(6.0 / 7.0)) <= 1e-15                       # F2: 0 at the threshold's wet fraction
    rl = led["receiving"]
    assert rl["layer_47"] == 0.0 and len(rl["wet"]) == 4 and len(rl["dry"]) == 4
    dt = np.diff(T_SYN)
    assert abs(rl["wet"][2] - 0.01 / 2.0 * 0.06 * 2) <= 1e-15 and rl["wet"][0] == 0.0       # Ew s_k / S dt, both segments
    want_d = sum(inp["Ed"][k, 0] / 2.0 * dt[k] for k in range(6) if inp["U"][k, 0] > 0)      # Ed u_k / U dt, segment 0 open
    assert abs(rl["dry"][0] - want_d) <= 1e-18 and want_d < 0.0 and rl["dry"][2] == 0.0
    assert rl["s_sum_mismatch"] <= 1e-15 and rl["u_sum_mismatch"] <= 1e-15
    b = led["boundaries"]
    assert b["closed_far_finite"] == 0 and b["closed_wall"] == {"noflow": 3} and b["open_wall"] == {"seepage": 9}
    inp["psi_far_dry"][2, 0] = -0.6
    assert s.ledger(inp)["boundaries"]["closed_far_finite"] == 1


def test_M38_the_iterate_crossings_the_closed_iterates_and_the_activity():
    s = _s()
    recs = [_rec(0, 0, (0.1, 0.2), ed=(-1e-4, 0.0), edp=(-1e-4, 0.0)), _rec(0, 1, (0.0, 0.2), cd=("noflow", "seepage")),
            _rec(0, 2, (0.1, 0.2), ed=(0.0, 0.0), edp=(-3e-4, 0.0)), _rec(1, 0, (0.1, 0.2)), _rec(1, 1, (0.1, 0.2))]
    it = s.iterate_ledger(recs, sids=[0, 1])
    cr = it["crossings"]
    assert [(x["k"], x["it"], x["seg"], x["direction"]) for x in cr] == [(0, 0, 0, "into U = 0"), (0, 1, 0, "out of U = 0")]
    assert cr[0]["Ed_open"] == -1e-4 and cr[1]["Ed_open"] == 0.0 and cr[1]["Ed_proposal_open"] == -3e-4
    assert it["closed_iterates"] == dict(checked=1, failures=[], passes=True)
    assert it["activity"]["active"] == 2 and it["activity"]["segment_iterates"] == 10
    bad = copy.deepcopy(recs)
    bad[1]["Ed_proposal"][0] = -1e-20
    assert not s.iterate_ledger(bad, sids=[0, 1])["closed_iterates"]["passes"]
    bad = copy.deepcopy(recs)
    bad[1]["contact_dry"][0] = "seepage"
    assert not s.iterate_ledger(bad, sids=[0, 1])["closed_iterates"]["passes"]
    empty = copy.deepcopy(recs)                                            # V_mid_in = 0: not a closed segment
    empty[1]["V_mid_in"][0] = 0.0
    assert s.iterate_ledger(empty, sids=[0, 1])["closed_iterates"]["checked"] == 0


def test_L2_on_the_accepted_chunks_and_the_intervals():
    s = _s()
    inp = _syn_inp()
    recs = [_rec(1, 0, (0.0, 0.2), cd=("noflow", "seepage"))]
    l2 = s.l2_reading(s.ledger(inp), s.iterate_ledger(recs, sids=[0, 1]))
    assert l2["pass_"] and l2["chunks"]["checked"] == 3 and l2["intervals"]["checked"] == 1
    for key, val in (("Q_dry", 1e-30), ("F_dry_vol", -1e-30)):
        b = copy.deepcopy(inp)
        b[key][2, 0] = val
        assert not s.l2_reading(s.ledger(b), s.iterate_ledger(recs, sids=[0, 1]))["pass_"], key
    b = copy.deepcopy(inp)
    b["dS_dry"][2, 0] = 2e-12
    assert not s.l2_reading(s.ledger(b), s.iterate_ledger(recs, sids=[0, 1]))["chunks"]["pass_"]
    b = copy.deepcopy(inp)
    b["S_d"][4, 0] += 1e-11 / L_SEG[0]                                    # the reopened model does not start from its closed state
    l2b = s.l2_reading(s.ledger(b), s.iterate_ledger(recs, sids=[0, 1]))
    assert not l2b["intervals"]["pass_"] and not s.l3_reading(s.ledger(b))["pass_"]
    l3 = s.l3_reading(s.ledger(inp))
    assert l3["pass_"] and l3["reopenings"][0]["Ed"] == -2e-4 and l3["reopenings"][0]["F_dry"] == 4e-5 and abs(l3["dpsi_max"] - 0.05) <= 1e-15
    assert not s.l3_reading(s.ledger(dict(inp, U=np.full((6, 2), 0.1))))["pass_"]   # no reopening: not read as holding


# ---- 2. M38 on a mock run ---------------------------------------------------------------------------------------------------
@pytest.fixture(scope="module")
def dd3():
    """W4b-2t's drain-down from 0.8 V_max over 3 chunks, the registered contact, the inactive (default) prep; the checkpoints in
    memory and the coupler's own storages at every chunk start."""
    s = _s()
    c, net = U._mk()
    cks, own = {}, {}

    def hook(k, ck):
        cks[k] = ck
        own[k] = {sg.sid: (float(c.subs[sg.sid].storage), float(c.dry[sg.sid].storage)) for sg in net.segments}
    res = c.run(t_end=3 * T.DT, rain=lambda t: 0.0, V0=net.V_max() * U.F0, on_chunk_start=hook)
    return dict(s=s, c=c, net=net, res=res, cks=cks, own=own, recs=json.loads(json.dumps(c.fb_iterates)))


def test_M38_on_the_mock_restores_the_storages_and_closes_the_identity(dd3):
    s, c, net = dd3["s"], dd3["c"], dd3["net"]
    inp = s.mock_inputs(c, dd3["res"], dd3["cks"], dd3["recs"])
    n = len(dd3["res"].times) - 1
    assert n >= 3 and sorted(dd3["cks"]) == list(range(n)) and len(inp["S_w"]) == n
    for k in range(n):
        for j, sg in enumerate(net.segments):
            assert inp["S_w"][k][j] == dd3["own"][k][sg.sid][0] and inp["S_d"][k][j] == dd3["own"][k][sg.sid][1], (k, j)
    led = s.ledger(inp)
    assert led["identity"]["chunks"] == n - 1 and led["identity"]["max_abs"] <= 1e-12
    assert led["parts_consistency"] <= 1e-14
    assert float(np.abs(led["R"]).max()) > 0.0                             # the wet fraction moves: R is not vacuous
    assert led["closed_count"] == 0                                        # it crosses to U > 0 within chunk 0 (W4b-2t)
    it = s.iterate_ledger(dd3["recs"], sids=[sg.sid for sg in net.segments])
    assert it["crossings"] and it["closed_iterates"]["checked"] >= 19 and it["closed_iterates"]["passes"]
    m28, parts = s.m28_of(s.mock_z(c, dd3["res"]))
    assert m28["passes"] and parts["passes"]
    mutated = copy.deepcopy(dd3["cks"])
    st = mutated[1]["dry"][net.segments[0].sid]
    st["psi"] = st["psi"] + 1e-6
    assert s.ledger(s.mock_inputs(c, dd3["res"], mutated, dd3["recs"]))["identity"]["max_abs"] > 1e-12


# ---- 3. W-C's and W-I1's comparators ----------------------------------------------------------------------------------------
def _wc_rec():
    return dict(prereg="x", tag="W", feedback=dict(max_iter=8, tol_p=2e-4, relax="aitken", omega0=0.5, on_limit="flag", max_halvings=2, host=True),
                schedule=[0.003472] * 3 + [0.020833], rain_schedule=[[0.0, 0.25, 0.5]], extra_switches=[0.083328], t_end=0.374982,
                host_tol_factor=0.01, cap_min=120, stop_flagged=3, correction_wall="capped", window="fo",
                coupled=dict(mapping="layers", submodel_dt_frac=0.015625, refine=1.0, elevation=True, host_tol_factor=0.01, capacity_law="axial",
                             min_chunk_frac=0.5, contact="lumped", seal_footprint=False, profile="discrete", picard=None, drain_down=None,
                             t_end=0.374982, wall_s=10.0, chunks=80))


def test_WC_a_one_field_change_fails_and_the_package_fields_are_apart():
    s = _s()
    ref = _wc_rec()
    new = dict(_wc_rec(), prereg="y", tag="C2", contact_override="area")
    new["coupled"] = dict(new["coupled"], wall_s=99.0, chunks=81)          # results, not the header
    assert s.wc_gate(new, ref)["pass_"] and s.wc_gate(new, ref, post=False)["pass_"]
    for f in s.WC_FIELDS:
        b = copy.deepcopy(new)
        b[f] = U._bump(b[f])
        assert not s.wc_gate(b, ref)["pass_"], f
    for f in s.COUPLED_HEADER:
        b = copy.deepcopy(new)
        b["coupled"][f] = U._bump(b["coupled"][f]) if b["coupled"][f] is not None else 1
        assert not s.wc_gate(b, ref)["pass_"], f
        assert s.wc_gate(b, ref, post=False)["pass_"]                     # before the run: the arguments only
    assert "contact_override" not in s.COUPLED_HEADER and "contact_override" not in s.WC_FIELDS
    b = copy.deepcopy(new)
    del b["coupled"]["profile"]
    assert not s.wc_gate(b, ref)["pass_"]


def _wi_recs():
    out = []
    for k, its, u0 in ((0, 2, False), (1, 3, False), (2, 3, True), (3, 2, False)):
        for it in range(its):
            closed = u0 and it >= 1
            r = U._syn_rec(it, n=2)
            r.update(k=k, it=it, attempt=0, u_sum=[0.0 if closed else 0.1, 0.1], s_sum=[0.2, 0.2], retained=(it == its - 1),
                     host=dict(run_name=(f"c{k:04d}a0" if it == 0 else f"c{k:04d}r{it}a0")))
            out.append(r)
    return out


def _wi_archive(d, recs, k_first):
    d.mkdir(parents=True, exist_ok=True)
    n = 4
    z = dict(times=np.array([0.0, 0.01, 0.02, 0.03, 0.04]), V_seg=np.arange(10.0).reshape(5, 2), fb_flag=np.zeros(5, bool),
             lane_all=np.arange(10.0).reshape(2, 5), rows=json.dumps([dict(chunk=k, dS=0.1 * k, name=f"c{k:04d}") for k in range(n)]),
             press=np.ones((2, 2, 2)), part_names=np.array(["wet:0", "dry:0"], dtype=object))
    ckd = d / "checkpoints"
    ckd.mkdir(exist_ok=True)
    for k in range(n):
        ck = dict(t=0.01 * k, V=np.array([0.1 * k, 0.2]), subs={0: dict(psi=np.full(3, -0.1 * k), t=0.01 * k)}, host=dict(ic=("pfb", "x"), k=k))
        np.savez(str(ckd / f"c{k + 1:04d}.npz"), ck=np.array(ck, dtype=object))
    for r in recs:
        nm = r["host"]["run_name"]
        (d / f"{nm}.out.pftcl").write_bytes(f"deck {nm}\n".encode())
        (d / f"{nm}.out.press.00001.pfb").write_bytes(bytes(range(32)) + nm.encode())
    return z


def test_WI1_passes_on_an_identical_prefix_and_excludes_the_first_U0_record_on(tmp_path):
    s = _s()
    ref = _wi_recs()
    fu = s.first_u0_record(ref)
    assert (fu["i"], fu["k"], fu["attempt"], fu["it"]) == (6, 2, 0, 1)
    zr = _wi_archive(tmp_path / "ref", ref, 2)
    new = copy.deepcopy(ref)
    for r in new[6:]:                                                      # from the first U <= 0 record on: free to differ
        r["V_mid_in"] = [9.0, 9.0]
        r["wet_frac"] = [0.9, 0.9]
    zn = _wi_archive(tmp_path / "new", new, 2)
    zn["V_seg"][3:] += 1.0                                                 # rows after 2 (the ends of chunks >= 2) differ
    zn["lane_all"][:, 3:] += 1.0
    zn["rows"] = json.dumps([dict(chunk=k, dS=(0.1 * k if k < 2 else 7.0), name=f"c{k:04d}") for k in range(4)])
    ckd = tmp_path / "new" / "checkpoints"                                 # c0004 (the start of chunk 3) differs
    np.savez(str(ckd / "c0004.npz"), ck=np.array(dict(t=0.03, V=np.array([5.0, 5.0]), subs={}, host={}), dtype=object))
    (tmp_path / "new" / "c0002r1a0.out.pftcl").write_bytes(b"different\n")   # chunk 2 after its first evaluation
    g = s.gate_wi1(new, ref, zn, zr, str(tmp_path / "new"), str(tmp_path / "ref"), fu)
    assert g["pass_"] and all(c["pass_"] for c in g["clauses"].values()), g
    assert g["clauses"]["1_records"]["compared"] == 6 and g["clauses"]["3_checkpoints"]["compared"] == 3
    assert g["clauses"]["4_native"]["compared"] == 6                       # chunks 0-1 (5 evaluations) and c0002a0


def test_WI1_fails_on_any_one_bit_change_before_the_first_U0_record(tmp_path):
    s = _s()
    ref = _wi_recs()
    fu = s.first_u0_record(ref)
    zr = _wi_archive(tmp_path / "ref", ref, 2)
    zn = _wi_archive(tmp_path / "new", copy.deepcopy(ref), 2)
    dn, dr = str(tmp_path / "new"), str(tmp_path / "ref")
    assert s.gate_wi1(ref, ref, zn, zr, dn, dr, fu)["pass_"]
    for f in ("retained", "V_mid_in", "Psi_out", "omega_out", "Ed", "wet_frac", "capture_diag_m3"):
        for i in (0, 5):
            nn = copy.deepcopy(ref)
            nn[i][f] = U._bump(nn[i][f]) if nn[i][f] is not None else 0.5
            assert not s.gate_wi1(nn, ref, zn, zr, dn, dr, fu)["clauses"]["1_records"]["pass_"], (f, i)
    assert not s.gate_wi1(ref[:5], ref, zn, zr, dn, dr, fu)["pass_"]
    for key, row in (("V_seg", 2), ("lane_all", None), ("times", 0)):
        z2 = copy.deepcopy(zn)
        if key == "lane_all":
            z2[key][1, 2] = np.nextafter(z2[key][1, 2], np.inf)
        else:
            z2[key][row] = np.nextafter(z2[key][row], np.inf)
        assert not s.gate_wi1(ref, ref, z2, zr, dn, dr, fu)["clauses"]["2_series"]["pass_"], key
    z2 = copy.deepcopy(zn)
    z2["rows"] = json.dumps([dict(chunk=k, dS=(0.1 * k if k != 1 else 0.1000001), name=f"c{k:04d}") for k in range(4)])
    assert not s.gate_wi1(ref, ref, z2, zr, dn, dr, fu)["clauses"]["2_series"]["pass_"]
    ckd = tmp_path / "new" / "checkpoints"
    good = (ckd / "c0002.npz").read_bytes()
    np.savez(str(ckd / "c0002.npz"), ck=np.array(dict(t=0.01, V=np.array([0.1, 0.2]), subs={0: dict(psi=np.full(3, -0.1000001), t=0.01)},
                                                      host=dict(ic=("pfb", "x"), k=1)), dtype=object))
    assert not s.gate_wi1(ref, ref, zn, zr, dn, dr, fu)["clauses"]["3_checkpoints"]["pass_"]
    (ckd / "c0002.npz").write_bytes(good)
    for nm in ("c0001r2a0", "c0002a0"):
        for suffix in (".out.pftcl", ".out.press.00001.pfb"):
            p = os.path.join(dn, nm + suffix)
            b = bytearray(open(p, "rb").read())
            b[-1] ^= 1
            open(p, "wb").write(bytes(b))
            assert not s.gate_wi1(ref, ref, zn, zr, dn, dr, fu)["clauses"]["4_native"]["pass_"], (nm, suffix)
            b[-1] ^= 1
            open(p, "wb").write(bytes(b))
    assert s.gate_wi1(ref, ref, zn, zr, dn, dr, fu)["pass_"]
    os.remove(os.path.join(dn, "c0001a0.out.press.00001.pfb"))
    assert not s.gate_wi1(ref, ref, zn, zr, dn, dr, fu)["clauses"]["4_native"]["pass_"]
    (tmp_path / "new" / "c0001a0.out.press.00001.pfb").write_bytes(bytes(range(32)) + b"c0001a0")
    (tmp_path / "new" / "c0001r9a0.out.pftcl").write_bytes(b"an extra evaluation\n")
    assert not s.gate_wi1(ref, ref, zn, zr, dn, dr, fu)["clauses"]["4_native"]["pass_"]


# ---- 4. the readers -----------------------------------------------------------------------------------------------------------
def _cyc(n=18, close=2, reopen=11):
    return np.array([[close <= k < reopen] * 2 for k in range(n)])


def _l0_runs(**kw):
    runs = {}
    for rule in ("area", "registered"):
        for prep in ("active", "inactive"):
            act = prep == "active"
            Ed = np.where(_cyc(), 0.0, -1e-4 if act else 0.0)
            runs[(rule, prep)] = dict(closed=_cyc(), Ed=Ed, activity=dict(active=(5 if act else 0)))
    sweep = {p: dict(dry_wall="seepage", Ed=(-3.7e-4 if p != "inactive" else 0.0)) for p in ("active", "inactive", "wet_dry")}
    return runs, sweep


def test_L0_reading():
    s = _s()
    runs, sweep = _l0_runs()
    l0 = s.l0_reading(runs, sweep)
    assert l0["pass_"] and all(l0["clauses"].values())
    r2 = copy.deepcopy(runs)
    r2[("registered", "inactive")]["closed"] = _cyc(reopen=16)            # open only 2 chunks after the reopening
    assert not s.l0_reading(r2, sweep)["clauses"]["cycles"]
    r2 = copy.deepcopy(runs)
    r2[("area", "inactive")]["closed"] = _cyc(close=0)                    # closed from the start: no closure
    assert not s.l0_reading(r2, sweep)["clauses"]["cycles"]
    r2 = copy.deepcopy(runs)
    r2[("area", "inactive")]["closed"] = _cyc(reopen=4)                   # closed 2 chunks
    assert not s.l0_reading(r2, sweep)["clauses"]["cycles"]
    r2 = copy.deepcopy(runs)
    r2[("area", "active")]["Ed"][11, 0] = 0.0                             # segment 0's reopening: its open side is chunk 11
    l0b = s.l0_reading(r2, sweep)
    assert not l0b["clauses"]["active_seg0"] and l0b["clauses"]["active_any"]
    r2 = copy.deepcopy(runs)
    r2[("registered", "active")]["Ed"][:] = 0.0
    l0b = s.l0_reading(r2, sweep)
    assert not l0b["clauses"]["active_seg0"] and not l0b["clauses"]["active_any"]
    r2 = copy.deepcopy(runs)
    r2[("registered", "inactive")]["activity"]["active"] = 1
    assert not s.l0_reading(r2, sweep)["clauses"]["inactive_zero"]
    for p, d in (("active", dict(dry_wall="noflow", Ed=-3.7e-4)), ("wet_dry", dict(dry_wall="seepage", Ed=0.0))):
        sw = copy.deepcopy(sweep)
        sw[p] = d
        assert not s.l0_reading(runs, sw)["clauses"]["sweep"], p
    assert s.l0_reading(runs, dict(sweep, inactive=dict(dry_wall="seepage", Ed=0.0)))["pass_"]


def _det(wet, Ew, Ed, Fw, Fd, closed, S_d0=0.1, S_d1=0.1, L=0.2):
    return dict(wet=wet, Ew=Ew, Ed=Ed, F_wet=Fw, F_dry=Fd, dry_wall=("noflow" if closed else "seepage"), dry_far=("noflow" if closed else "dirichlet"),
                S_d0=S_d0, S_d1=S_d1, L=L, U=(0.0 if closed else 1e-6))


def _l1_pts(prep="active", jump_wet=0.0, ed_plus=0.0, ed=-3.7e-4, fd=2e-5):
    """Segment 0 at V_thr -+ 1e-10, -+ 1e-9 under 'area': wet and Ew linear in the offset (slope g), Ed and F_dry switched off at +."""
    g = 1e3
    out = {}
    for o in (-1e-9, -1e-10, 1e-10, 1e-9):
        cl = o > 0
        wet = 0.857 + g * o + (jump_wet if cl else 0.0)
        Ew = 0.01 + g * o
        Ed_ = (ed_plus if cl else (ed if prep != "inactive" else 0.0))
        Fd = (0.0 if cl else fd)
        Fw = 1e-3 + g * o
        out[o] = dict(detail=_det(wet, Ew, Ed_, Fw, Fd, cl), E=Ew + Ed_, F=Fw + Fd)
    return out


def test_L1_reading():
    s = _s()
    for prep in ("active", "inactive", "wet_dry"):
        r = s.l1_reading(_l1_pts(prep))
        assert r["L1a"] and r["L1b"], (prep, r)
        assert abs(r["abs_Ed_minus"] - (3.7e-4 if prep != "inactive" else 0.0)) <= 1e-18
    assert not s.l1_reading(_l1_pts(jump_wet=1e-3))["L1a"]
    assert not s.l1_reading(_l1_pts(ed_plus=-1e-20))["L1b"]               # the closed side must exchange exactly nothing
    p = _l1_pts()
    for o in (1e-10, 1e-9):                                                 # a jump that is not the dry exchange switched off
        p[o]["E"] += 1e-4
    assert not s.l1_reading(p)["L1b"]
    p = _l1_pts()
    p[1e-9]["detail"]["S_d1"] = 0.1 + 1e-10                                 # the closed dry model changes its storage
    assert not s.l1_reading(p)["L1b"]
    p = _l1_pts()
    for o in (1e-10, 1e-9):
        p[o]["F"] += 1e-4
    assert not s.l1_reading(p)["L1b"]


def test_the_contract_and_the_loop_and_L_readings():
    s = _s()
    ok = dict(L1a=True, L1b=True, L2=True, L3=True, L4=True)
    assert s.contract_reading(ok) == "contract holds"
    assert s.contract_reading(dict(ok, L1b=False, L3=False)) == "contract fails (L1b | L3)"
    st = lambda active: [dict(k=5, active=active)]
    E = {("area", "active"): [], ("area", "inactive"): [], ("registered", "active"): [], ("registered", "inactive"): []}
    assert s.loop_reading(E) == ["the mock does not resolve a stall"]
    assert s.loop_reading({**E, ("registered", "inactive"): st(False)}) == ["no stall shown"]
    assert s.loop_reading({**E, ("area", "active"): st(True)}) == ["the switch stalls the mock loop"]
    assert s.loop_reading({**E, ("area", "inactive"): st(False)}) == ["area stalls at an inactive wall"]
    both = {**E, ("area", "active"): st(True) + st(False)}
    assert s.loop_reading(both) == ["the switch stalls the mock loop", "area stalls at an inactive wall"]
    assert s.l_reading("contract holds", ["no stall shown"]) == "proceed"
    assert s.l_reading("contract holds", ["the mock does not resolve a stall"]) == "proceed"
    assert s.l_reading("contract holds", ["the switch stalls the mock loop"]) == "stop"
    assert s.l_reading("contract fails (L2)", ["no stall shown"]) == "stop"
    led = dict(identity=dict(max_abs=5e-13, chunks=79))
    assert s.l5_reading(led)["reading"] == "passes" and s.l5_reading(dict(identity=dict(max_abs=2e-12, chunks=79)))["reading"] == "not readable (ledger)"
    assert s.l5_reading(dict(identity=dict(max_abs=0.0, chunks=40)))["reading"] == "not readable (ledger)"   # chunks 0-78 must be covered
    l4 = s.l4_reading(dict(identity=dict(max_abs=1e-13, chunks=17), parts_consistency=0.0), dict(passes=True), dict(max_abs_diff_m3=0.0, passes=True))
    assert l4["pass_"]
    assert not s.l4_reading(dict(identity=dict(max_abs=1e-13, chunks=17), parts_consistency=0.0), dict(passes=False), dict(max_abs_diff_m3=0.0, passes=True))["pass_"]
    assert not s.l4_reading(dict(identity=dict(max_abs=2e-12, chunks=17), parts_consistency=0.0), dict(passes=True), dict(max_abs_diff_m3=0.0, passes=True))["pass_"]


def _att_recs(ser, lim_seg=0, unconverged=True, ed_open=0.0, n=8, k=5):
    """One attempt: segment lim_seg's branch per iterate from `ser` ('U' = U = 0, 'P' = physical); the last record limiting there."""
    out = []
    for it, b in enumerate(ser[:n]):
        u = 0.0 if b == "U" else 0.1
        out.append(_rec(k, it, (u, 0.1) if lim_seg == 0 else (0.1, u), ed=((ed_open if b != "U" else 0.0), 0.0),
                        cd=(("noflow" if b == "U" else "seepage"), "seepage"), resid=(3.0 if (unconverged or it < n - 1) else 0.5), lim=f"far:{lim_seg}:2"))
    return out


def test_stalls_and_the_F_classification():
    s = _s()
    sw = list("PPUPUPUP")
    a = s.stall_list(_att_recs(sw, ed_open=-1e-4), sids=[0, 1], max_iter=8)
    assert len(a) == 1 and a[0]["active"] and a[0]["switches_from_it2"] >= 2 and a[0]["seg"] == 0
    assert not s.stall_list(_att_recs(sw), sids=[0, 1], max_iter=8)[0]["active"]
    assert s.stall_list(_att_recs(sw, unconverged=False), sids=[0, 1], max_iter=8) == []       # converged
    assert s.stall_list(_att_recs(list("PPPPPPPU")), sids=[0, 1], max_iter=8) == []            # one switch from it 2
    assert s.stall_list(_att_recs(list("PPPPPPPP")), sids=[0, 1], max_iter=8) == []            # no crossing in the chunk
    assert s.stall_list(_att_recs(sw, n=6), sids=[0, 1], max_iter=8) == []                     # not at the limit
    assert s.stall_list(_att_recs(sw, lim_seg=1, ed_open=-1e-4), sids=[0, 1], max_iter=8)[0]["seg"] == 1
    assert s.f_class(_att_recs(sw, ed_open=-1e-4), sids=[0, 1])["label"] == "at the stated switch"
    assert s.f_class(_att_recs(sw), sids=[0, 1])["label"] == "at U = 0, inactive dry wall"
    assert s.f_class(_att_recs(list("PPPPPPPU")), sids=[0, 1])["label"] == "elsewhere"
    assert s.f_class(_att_recs(list("PPPPPPPP")), sids=[0, 1])["label"] == "elsewhere"
    eff = lambda r: [dict(item="V_F total", e="0.29", d=r * 3e-3, tau=3e-3)]
    assert s.f_reading([True, True], eff(0.2)) == dict(resolved="flags resolved", effect="bounded")
    assert s.f_reading([True, False], eff(0.2))["resolved"] == "flags not resolved"
    assert s.f_reading([True], eff(0.34))["effect"] == "material"
    assert s.f_reading([], [])["resolved"] == "flags not resolved"


def _acc(**kw):
    a = {f"A{i}": dict(pass_=True) for i in range(1, 11)}
    a["A2"]["flags"] = 0
    for k, v in kw.items():
        a[k] = dict(a[k], **v)
    return a


def test_the_acceptance_reading():
    s = _s()
    ar = s.acceptance_reading
    assert ar(_acc(), wi1=True) == "accepted"
    assert ar(_acc(A2=dict(flags=2)), wi1=True) == "accepted (flags resolved)"
    assert ar(_acc(A2=dict(pass_=False, flags=1)), wi1=True) == "incomplete (flags)"
    assert ar(_acc(A5=dict(pass_=False)), wi1=True) == "incomplete (meters)"
    assert ar(_acc(A5=dict(pass_=False), A2=dict(pass_=False, flags=1)), wi1=True) == "incomplete (meters)"
    assert ar(_acc(A4=dict(pass_=False), A9=dict(pass_=False)), wi1=True) == "not accepted (A4 | A9)"
    assert ar(_acc(A6=dict(pass_=False), A5=dict(pass_=False)), wi1=True) == "not accepted (A6)"
    assert ar(_acc(A1=dict(pass_=False), A4=dict(pass_=False)), wi1=True) == "incomplete (run)"
    assert ar(_acc(A1=dict(pass_=False)), wi1=False) == "not readable (identity)"
    assert ar(_acc(A3=dict(pass_=None), A10=dict(pass_=None)), wi1=True) == "accepted"            # reported only
    a6 = s.a6_check(dict(nb_total=1e-14, domain_resid=-5e-4, terms=[dict(kind="c_R", val=1e-4, tau=3e-3), dict(kind="nb", val=1e-14, tau=3e-3)]),
                    metered=True)
    assert a6["pass_"]
    assert not s.a6_check(dict(nb_total=1e-14, domain_resid=-7e-4, terms=[]), metered=True)["pass_"]         # |domain| > 0.667 L
    assert not s.a6_check(dict(nb_total=2e-9, domain_resid=0.0, terms=[]), metered=True)["pass_"]
    big = dict(nb_total=0.0, domain_resid=0.0, terms=[dict(kind="c_R", val=2e-3, tau=3e-3)])
    assert not s.a6_check(big, metered=True)["pass_"] and s.a6_check(big, metered=False)["pass_"]          # c_R read only with A5


def test_the_sensitivity_classes_and_the_event_pairing():
    s = _s()
    sc = s.sens_class
    assert sc(0.0, 3e-3) == "identical" and sc(-0.0, None) == "identical"
    assert sc(0.9e-3, 3e-3) == "≤ τ/3" and sc(-1.1e-3, 3e-3) == "τ/3 to τ" and sc(2.9e-3, 3e-3) == "τ/3 to τ" and sc(-3.1e-3, 3e-3) == "> τ"
    assert sc(1e-3, None) == "no τ" and sc(None, 3e-3) == "not read"
    ep = s.event_pair
    assert ep("depletion", 0.30, "depleted", 0.30, "depleted", 0.03)["class"] == "identical"
    assert ep("depletion", 0.305, "depleted", 0.30, "depleted", 0.03)["class"] == "≤ τ/3"
    assert ep("depletion", 0.32, "depleted", 0.30, "depleted", 0.03)["class"] == "τ/3 to τ"
    assert ep("depletion", None, "ponded at t_b", 0.30, "depleted", 0.03)["class"] == "> τ (lower bound)"      # 0.375 - 0.30 >= tau
    assert ep("depletion", None, "ponded at t_b", 0.36, "depleted", 0.03)["class"] == "unresolved at this horizon"
    assert ep("depletion", 0.36, "depleted", None, "ponded at t_b", 0.03)["class"] == "unresolved at this horizon"
    assert ep("depletion", None, "ponded at t_b", None, "ponded at t_b", 0.03)["class"] == "jointly censored"
    assert ep("depletion", None, "dry at t_a", None, "dry at t_a", 0.03)["class"] == "no event on either"
    assert ep("onset", None, None, None, None, 0.01)["class"] == "jointly censored"
    assert ep("onset", 0.11, None, 0.10, None, None)["class"] == "no τ"
    with pytest.raises(ValueError):
        ep("depletion", 0.3, "ponded at t_b", 0.3, "depleted", 0.03)


def _score_in(u0=104, above=3.1e-4, ii_out=1.0e-3, contact_out=0.13, iv_out=0.095, intake=0.5e-3, flagged=(), acceptance="accepted",
              early="identical", ta="≤ τ/3", active=0, loop=("no stall shown",)):
    s = _s()
    E_ = [str(e) for e in s.ENDPOINTS]
    items = [dict(id="V_F", level="total", row=None, e=e, cls=early, comparable=True) for e in E_[:4]]
    items += [dict(id="V_F", level="row", row=3, e=E_[1], cls=early, comparable=True),
              dict(id="ii_out", level="total", row=None, e=str(s.T_A), cls="> τ", comparable=True),
              dict(id="A_net", level="total", row=None, e=str(s.T_A), cls="> τ", comparable=False),
              dict(id="V_F", level="row", row=2, e=str(s.T_A), cls="> τ", comparable=True),
              dict(id="depth_mm", level="mean", row=None, e=str(s.T_A), cls=ta, comparable=True),
              dict(id="T_c", level="total", row=None, e=E_[-1], cls="> τ", comparable=True)]
    A = {f"A{i}": dict(pass_=True) for i in range(1, 11)}
    A["A10"]["activity"] = dict(active=active)
    return dict(B=dict(all_pass=True), L1=dict(L0=dict(pass_=True)), L=dict(contract="contract holds", L5=dict(reading="passes"), loop=list(loop)),
                W=dict(WC_pre=dict(pass_=True), WC_post=dict(pass_=True), WI1=dict(pass_=True), reached_t_b=True, flagged=list(flagged)),
                E=dict(A=A, acceptance=acceptance, sensitivity=dict(items=items),
                       P_inputs=dict(u0_W=u0, above_W=above, ii_out_contact_ta=ii_out, contact_out_ta=contact_out, iv_out_ta=iv_out,
                                     intake_W={e: intake for e in E_})))


def test_the_predictions_are_scored_from_the_readings():
    s = _s()
    p = s.score_predictions(**_score_in())
    assert sorted(p, key=lambda k: int(k[1:])) == [f"P{i}" for i in range(1, 16)] and all(v["hit"] for v in p.values()), p
    p = s.score_predictions(**_score_in(u0=98, ii_out=1.3e-3, flagged=(64,), acceptance="accepted (flags resolved)", active=1))
    assert not p["P6"]["hit"] and not p["P7"]["hit"] and not p["P9"]["hit"] and not p["P10"]["hit"] and not p["P11"]["hit"] and p["P8"]["hit"]
    p = s.score_predictions(**_score_in(above=3.043e-4, contact_out=0.139, intake=1.0e-3, early="≤ τ/3", ta="> τ",
                                        loop=("no stall shown", "area stalls at an inactive wall")))
    assert not any(p[k]["hit"] for k in ("P4", "P10", "P12", "P13", "P14", "P15")), p
    assert s.score_predictions(**_score_in(iv_out=0.09))["P12"]["hit"] is False


# ---- 5. W's arguments ----------------------------------------------------------------------------------------------------------
def test_W_arguments_equal_C2s_apart_from_contact_override(tmp_path, monkeypatch):
    s = _s()
    import w4b_ladder as w
    import w4b2q as q
    got = []

    def rec(*a, **k):
        got.append((a, k))
        raise RuntimeError("recorded, not run")
    monkeypatch.setattr(w, "run_coupled", rec)
    q._c_run(str(tmp_path / "q"), "C2", log=lambda *x: None)
    wrec, _wd = s._w_run(str(tmp_path / "s"), log=lambda *x: None)
    (a1, k1), (a2, k2) = got
    assert repr(a1[:3]) == repr(a2[:3]) and os.path.basename(a1[3]) == "C2" and os.path.basename(a2[3]) == "W"
    apart = ("log", "log_header", "contact_override")
    js = lambda d: json.dumps({kk: v for kk, v in d.items() if kk not in apart}, sort_keys=True, default=repr)
    assert js(k1) == js(k2) and set(k1) | {"contact_override"} == set(k2)
    assert "contact_override" not in k1 and k2["contact_override"] == "area" and k2["log_header"]["contact_override"] == "area"
    C2 = json.load(open(os.path.join(q.OUT, "W4b2q_C2.json")))
    pre = s.wc_gate(wrec, C2, post=False)
    assert pre["pass_"], pre
    assert wrec["contact_override"] == "area" and wrec["infeasible"] == "stalled: recorded, not run"


def test_the_E_readers_reproduce_C2s_registered_facts():
    """§0.1 F2, F4 from C2's archive through E's own readers (read only; M38's identity is not computed here, it is L5's)."""
    s = _s()
    import w4b2q as q
    import w4b2r as r
    from collections import Counter
    rd = s.fo_reader("registered")
    inp, J, z = s.archive_inputs(s.SRC_C2, rd)
    assert inp["S_w"].shape == (80, 19) and inp["w"].shape == (80, 19) and inp["layers"] == [43, 44, 45, 46]
    assert all(abs(v - 2.8664079e-3) < 1e-10 for v in rd.v_thr())
    C2 = json.load(open(os.path.join(s.SRC_Q, "W4b2q_C2.json")))
    Eq = json.load(open(os.path.join(s.SRC_Q, "W4b2q_E.json")))
    Hq = json.load(open(os.path.join(s.SRC_Q, "W4b2q_H.json")))
    oC, _bk, _cc = s.rep_obs_at(s.SRC_C2, C2["contract"]["at"], os.path.join(s.SRC_Q, "M_C2_meter.npz"), q.metered_readable(Hq))
    items = s.sens_items(oC, oC, s._tau_index(Eq))
    assert len(items) == 1800 and all(x["cls"] == "identical" for x in items)
    assert all(x["C2"] == x["C2_registered"] for x in items if x["C2_registered"] is not None)
    ev = s.sens_events(C2["contract"]["bracket"], C2["contract"]["bracket"], Eq)
    assert len(ev) == 80 and set(Counter(x["class"] for x in ev)) <= {"identical", "jointly censored", "no event on either"}
    av = s.availability(J["records"], z)
    assert av["corrected"] == 327 and abs(av["corrected_m3"] - 41.20e-3) < 5e-6 and av["gap_max"] <= 3e-17 and av["pass_"]
    sa = str(s.T_A)
    ct = lambda k: float(np.sum(oC[sa]["mt"]["contact"][k]))
    assert abs(ct("ii_out") - 2.568e-3) < 5e-7 and abs(ct("ii_out") + ct("iii_out") - 138.01e-3) < 5e-6
    assert abs(q._val(oC[sa]["obs"], "iv_out", "total") - 93.83e-3) < 5e-6
    assert abs(q._val(oC[sa]["obs"], "ii_in", "total") + q._val(oC[sa]["obs"], "iii_in", "total") - 0.08e-3) < 5e-6
    assert max(o["identity"] for o in oC.values()) <= 2.1e-17
    above = (np.asarray(z["V_seg"], float)[:, :19] - np.asarray(rd.v_thr())[None, :])
    assert abs(above.max() - 304.3e-6) < 5e-8 and tuple(int(x) for x in np.unravel_index(int(np.argmax(above)), above.shape)) == (69, 10)
    assert int(s.closed_flags(inp["U"], inp["Vmid"]).sum()) == 99
    Cn = r.rep_coefficient()
    dom = [o["domain"] for o in oC.values()]
    assert -0.080e-3 < min(dom) and max(dom) < -0.024e-3
    a6 = [s.a6_check(dict(nb_total=o["clo"]["nb_total"], domain_resid=o["domain"], terms=s.a6_terms(o, s._tau_index(Eq), se, Cn["n_f"])), True)
          for se, o in oC.items()]
    assert all(x["pass_"] for x in a6) and all(abs(x["nb_total"]) <= 2.5e-14 for x in a6)
    m28, parts = s.m28_of(z)
    assert m28["passes"] and abs(m28["E"] - 1.8e-12) < 1e-13 and parts["max_abs_diff_m3"] <= 1.6e-18 + 1e-19


# ---- 7. the review (validation/sanity/W4b-2s_critical_review__2026-10-18.md): archive-only readers, written before the code ----
def test_review_the_switch_parts_report_the_wall_and_the_far_apart():
    """Review §2: the dry wall (Ed) and the dry far boundary (F_dry) are separate parts of the closure; a zero wall does not make
    the far zero."""
    s = _s()
    inp = _syn_inp()
    sp = s.switch_parts(inp, s.ledger(inp), k_first=2)
    dt = np.diff(T_SYN)
    w, f = sp["wall"], sp["far"]
    assert w["closures"] == dict(n=1, nonzero=1, min=-1e-4, max=-1e-4, max_abs=1e-4)
    assert w["reopenings"] == dict(n=1, nonzero=1, min=-2e-4, max=-2e-4, max_abs=2e-4)
    assert f["closures"]["nonzero"] == 1 and f["closures"]["max"] == 3e-5 and f["reopenings"]["min"] == 4e-5
    assert abs(w["integrated_m3"] - float((inp["Ed"] * dt[:, None]).sum())) <= 1e-20
    assert abs(f["integrated_m3"] - float(inp["F_dry_vol"].sum())) <= 1e-20
    assert abs(f["integrated_before_m3"] - float(inp["F_dry_vol"][:2].sum())) <= 1e-20
    assert w["integrated_closed_m3"] == 0.0 and f["integrated_closed_m3"] == 0.0 and w["active_closed"] == 0 and f["active_closed"] == 0
    assert w["active_open"] == 3 and f["active_open"] == 9
    z = copy.deepcopy(inp)                                                 # an inactive wall: the far still exchanges
    z["Ed"][:] = 0.0
    z["Q_dry"][:] = 0.0
    sz = s.switch_parts(z, s.ledger(z), k_first=2)
    assert sz["wall"]["closures"]["nonzero"] == 0 and sz["wall"]["reopenings"]["nonzero"] == 0 and sz["wall"]["integrated_m3"] == 0.0
    assert sz["far"]["closures"]["nonzero"] == 1 and sz["far"]["reopenings"]["nonzero"] == 1 and sz["far"]["integrated_m3"] > 0.0
    b = copy.deepcopy(inp)                                                 # a closed model's far exchanging is counted, not hidden
    b["F_dry_vol"][2, 0] = 1e-9
    sb = s.switch_parts(b, s.ledger(b), k_first=2)
    assert sb["far"]["active_closed"] == 1 and sb["far"]["integrated_closed_m3"] == 1e-9


def test_review_the_reweighting_profile():
    """Review §3: the signed cumulative R_k before the intervention, at the marks and at the end; |R| summed; the sign changes."""
    s = _s()
    t = np.array([0.0, 0.1, 0.2, 0.3, 0.4, 0.5])
    R = [[1.0e-3, 0.0], [2.0e-3, 1.0e-3], [-1.0e-3, 0.0], [-4.0e-3, -1.0e-3], [1.0e-3, 0.0]]
    rp = s.reweighting_profile(dict(R=R), t, k_first=2, marks=(0.3, 0.5))
    cum = [0.0, 1e-3, 4e-3, 3e-3, -2e-3, -1e-3]
    assert abs(rp["before_first"] - 4e-3) <= 1e-18 and rp["k_first"] == 2
    assert abs(rp["at"]["0.3"] - 3e-3) <= 1e-18 and abs(rp["at"]["0.5"] - cum[5]) <= 1e-18 and abs(rp["total"] - cum[5]) <= 1e-18
    assert abs(rp["abs_total"] - 11e-3) <= 1e-18
    assert abs(rp["max"] - 4e-3) <= 1e-18 and rp["argmax_boundary"] == 2 and abs(rp["min"] + 2e-3) <= 1e-18 and rp["argmin_boundary"] == 4
    assert rp["sign_changes"] == 1
    assert s.reweighting_profile(dict(R=R), t, k_first=9, marks=(0.25,))["before_first"] is None
    assert s.reweighting_profile(dict(R=R), t, k_first=2, marks=(0.25,))["at"]["0.25"] is None


def test_review_the_reopening_memory():
    """Review §3: per closed interval, the duration, the storage, the wall and far cells' psi, the open-side far pressure and
    rates; the profiles apart."""
    s = _s()
    inp = _syn_inp()
    rows, prof = s.reopening_memory(inp, s.ledger(inp))
    assert len(rows) == 1
    x = rows[0]
    assert (x["seg"], x["start"], x["end"], x["chunks"]) == (0, 1, 4, 3) and abs(x["days"] - 0.03) <= 1e-15
    assert x["psi_wall_close"] == -0.1 and x["psi_wall_open"] == -0.15 and abs(x["dpsi_wall"] + 0.05) <= 1e-15
    assert x["psi_far_cell_close"] == -0.3 and x["psi_far_cell_open"] == -0.25 and abs(x["dpsi_max"] - 0.05) <= 1e-15
    assert x["psi_far_dry_before"] == -0.6 and x["psi_far_dry_reopen"] == -0.6
    assert x["Ed_before"] == -1e-4 and x["F_dry_before"] == 3e-5 and x["Ed_reopen"] == -2e-4 and x["F_dry_reopen"] == 4e-5
    assert x["S_d_close"] == x["S_d_open"] == 0.105 and x["L_dS"] == 0.0
    assert sorted(prof) == ["s0_k1_close", "s0_k4_open"] and list(prof["s0_k4_open"]) == [-0.15, -0.2, -0.25]
    inp["U"][:, 1] = [0.0, 0.0, 0.2, 0.2, 0.0, 0.0]                         # from the start and open-ended: not read
    rows2, _ = s.reopening_memory(inp, s.ledger(inp))
    assert [(x["seg"], x["start"]) for x in rows2] == [(0, 1)]


def test_review_the_residual_split():
    s = _s()
    ch = [dict(k=0, resid_max=0.5), dict(k=1, resid_max=0.94), dict(k=2, resid_max=0.3), dict(k=3, resid_max=0.7)]
    assert s.resid_split(ch, k_first=2) == dict(max=0.94, at=1, max_from=0.7, at_from=3, k_first=2)


def test_review_reproduces_the_reviewed_archive_values():
    """Review §2 and §3 from W's and C2's archives (read only)."""
    s = _s()
    if not os.path.exists(os.path.join(s.OUT, "W", "coupled.npz")):
        pytest.skip("W's archive is absent")
    out = {}
    for nm, wd, rule in (("W", os.path.join(s.OUT, "W"), "area"), ("C2", s.SRC_C2, "registered")):
        inp, _J, _z = s.archive_inputs(wd, s.fo_reader(rule))
        led = s.ledger(inp)
        out[nm] = (s.switch_parts(inp, led, k_first=s.C2_FIRST_U0[0]), s.reweighting_profile(led, inp["t"], s.C2_FIRST_U0[0], marks=s.ENDPOINTS),
                   s.reopening_memory(inp, led)[0])
    spW, rpW, rmW = out["W"]
    spC, rpC, _ = out["C2"]
    for sp in (spW, spC):
        assert sp["wall"]["integrated_m3"] == 0.0 and sp["wall"]["closures"]["nonzero"] == 0 and sp["wall"]["reopenings"]["nonzero"] == 0
        assert sp["far"]["closures"] == dict(sp["far"]["closures"], n=30, nonzero=30) and sp["far"]["reopenings"]["nonzero"] == 30
        assert sp["far"]["active_closed"] == 0
    assert abs(spW["far"]["closures"]["min"] + 0.034532) < 5e-7 and abs(spW["far"]["closures"]["max"] + 0.012483) < 5e-7
    assert abs(spW["far"]["reopenings"]["max"] + 0.008384) < 5e-7
    assert abs(spW["far"]["integrated_m3"] + 91.367e-3) < 5e-7 and abs(spC["far"]["integrated_m3"] + 91.537e-3) < 5e-7
    assert spW["far"]["integrated_before_m3"] == spC["far"]["integrated_before_m3"]
    e4 = str(s.ENDPOINTS[3])                                               # 0.208320 d, the review's 'before the intervention first matters'
    assert abs(rpW["at"][e4] - 15.016e-3) < 5e-7 and rpW["at"][e4] == rpC["at"][e4]
    assert rpW["before_first"] == rpC["before_first"] and abs(rpW["before_first"] - 14.783e-3) < 5e-7      # the start of chunk 62
    assert abs(rpW["at"][str(s.T_A)] - 14.161e-3) < 5e-7 and abs(rpC["at"][str(s.T_A)] - 12.558e-3) < 5e-7
    assert abs(rpW["total"] + 21.002e-3) < 5e-7 and abs(rpC["total"] + 27.685e-3) < 5e-7
    assert abs(rpW["abs_total"] - 55.311e-3) < 5e-7 and abs(rpC["abs_total"] - 64.464e-3) < 5e-7
    assert len(rmW) == 30 and abs(max(x["dpsi_max"] for x in rmW) - 148.746) < 5e-4
