"""W4b-2f (prereg docs/plans/2026-11-14-W4b-2f-completion-prereg.md, amended §9): the completion of W4b-2p's registered contract.
Written before the code. The tests exercise the one corrected driver (`parflow/cases/w4b2p.py`, with the W4b-2f identity, §9-10).

Kinds (§9-9): **unit** tests of a pure rule; **stage-path** tests on the toy archive of `test_w4b2p.py` (B's record written by
`make_B_record`, the function that stage B calls; then G to S run); **integration** tests on the real archive (TI-F2), read only.
Where a content check must be reached, the binding is kept valid: a corrupted L is rewritten with its arrays' new digest."""
import copy
import json
import os
import shutil
import subprocess
import sys

import numpy as np
import pytest

from test_w4b2p import (_p, make_src, _copy, _setup, _run, _recs, toy_cfg, obs_fixture, _supplement, _frozen, _perturb_npz, _perturb_json,  # noqa: E501
                        quiet, M_ARM, METERS, NR, SC, AREA, NSUB, DURS, ARCH, SRC_U, STEP_FR)

LABELLED = ("L_HC", "L_HR", "L_RC", "L_QH", "L_QC")
SAMPLES = dict(Cid=3280, H=3360, Rh=3280, Q=3520, QK=6720, QT=3520)
CHUNKS = dict(Cid=80, H=160, Rh=80, Q=320, QK=320, QT=320)


@pytest.fixture(scope="module")
def f_root(tmp_path_factory):
    root = str(tmp_path_factory.mktemp("w4b2f_base"))
    make_src(root)
    return root


@pytest.fixture(scope="module")
def f_run(f_root, tmp_path_factory):
    mp = pytest.MonkeyPatch()
    tmp = tmp_path_factory.mktemp("w4b2f_run")
    p_, out = _setup(mp, tmp, f_root)
    R = _run(p_, out, f_root)
    R["_out"] = out
    R["_arrays"] = dict(np.load(os.path.join(out, p_.ARRAYS), allow_pickle=False))
    mp.undo()
    return R


def _upto_L(monkeypatch, tmp_path, root):
    p_, out = _setup(monkeypatch, tmp_path, root)
    _run(p_, out, root, upto="L")
    return p_, out


def _rewrite_L(p_, out, fn_L=None, fn_A=None):
    """Test only: corrupt L's record and arrays consistently (the arrays' digest updated in L), so that S's binding passes and its content
    check is the one reached."""
    lp, ap = os.path.join(out, f"{p_.STAGE_JSON['L']}.json"), os.path.join(out, p_.ARRAYS)
    L = json.load(open(lp))
    A = dict(np.load(ap, allow_pickle=False))
    if fn_A:
        fn_A(A, L)
    if fn_L:
        fn_L(L)
    np.savez(ap, **A)
    L["arrays"]["sha256"] = p_._sha(ap)
    json.dump(L, open(lp, "w"))


# ==== the fixed output contract (§9-1, §9-2) =================================================================================================
def test_F1_the_base_run_writes_every_output_of_the_fixed_contract(f_run):
    p_ = _p()
    S, L, Z, A = f_run["S"], f_run["L"], f_run["Z"], f_run["_arrays"]
    assert S["contract"]["complete"] is True, S["contract"]["missing"][:5]
    for a_ in M_ARM:                                                       # O1
        n, c = SAMPLES[a_], CHUNKS[a_]
        assert A[f"m46_{a_}_t"].shape == (n,) and A[f"m46_{a_}_off"].shape == (c + 1,)
        assert A[f"m46_{a_}_eps_step"].shape == (n - c, NR) and A[f"m46_{a_}_eps_prefix"].shape == (n, NR)
        assert A[f"m46_{a_}_Excap"].shape == (n, NR) and A[f"m46_{a_}_Exunc"].shape == (n, NR)
    for nm in LABELLED:                                                    # O2-O4
        assert A[f"{nm}_keys"].shape == (3201, 2)
        for q in ("V", "Ex", "Out"):
            assert A[f"{nm}_share_{q}"].shape == (3201,)
        assert A[f"{nm}_rows_share_V"].shape == (3201, NR) and A[f"{nm}_rows_share_Ex"].shape == (3201, NR)
        assert A[f"{nm}_rows_fate_Ex"].shape == (3201, NR)
    for nm in ("L_KQ", "L_TQ"):                                            # books only (§9-3 (a))
        assert not [k_ for k_ in A if k_.startswith(nm) and ("fate" in k_ or "carry" in k_ or "label" in k_ or "share" in k_)]
        assert all("fates" not in b_ and "carry" not in b_ for b_ in L["comparisons"][nm]["boundaries"])
    assert any(k_.startswith("host_Cid_20_dom_") for k_ in A)               # O6
    assert len(L["host_common"]["at"]) == L["host_common"]["n"] and L["host_common"]["n"] > 0                 # O7
    assert [f_["j"] for f_ in L["comparisons"]["L_QH"]["fine"]] == list(range(161))                        # O8
    assert all({"tot", "labels", "rows", "fates", "carry", "regime", "capture_split"} <= set(f_) for f_ in L["comparisons"]["L_QH"]["fine"])
    assert sorted(r_["parent"] for r_ in L["halves"]["rows"]) == list(range(80))                            # O9
    assert set(L["T_c"]["arms"]) == set(M_ARM) and all(len(v_) == 8 for v_ in L["T_c"]["arms"].values())   # O13
    for a_ in M_ARM:                                                       # O14
        assert all("tol" in g_ for g_ in Z["arms"][a_]["gates"].values()) and "tol" in Z["arms"][a_]["z7"]
    for nm in LABELLED:                                                    # O15
        assert "mismatch_n" in L["comparisons"][nm]["regime_summary"]
    assert S["R2"]["state"] in ("no unexpected difference", "differs")      # O16
    assert {"halves", "P_labels"} <= set(S["pathway"]["L_HC"]["FW"])         # O12


@pytest.mark.parametrize("how,oid", [("payload_and_schema", "O1"), ("false_shape", "O3"), ("dup_samples", "O2"), ("bad_recomposition", "O2"),
                                     ("empty_obs_items", "O10"), ("empty_host_chunk", "O6"), ("dense_map_empty", "O11"), ("window_trajectory", "O5")])
def test_F2_a_corrupted_output_is_found_by_content_and_makes_the_package_incomplete(monkeypatch, tmp_path, f_root, how, oid):
    root = _copy(f_root, tmp_path)
    p_, out = _upto_L(monkeypatch, tmp_path, root)

    def fa(A, L):
        if how == "payload_and_schema":
            for k_ in [k_ for k_ in A if k_.startswith("m46_Cid_eps")]:
                del A[k_]
            L["arrays_schema"] = {k_: v_ for k_, v_ in L.get("arrays_schema", {}).items() if not k_.startswith("m46_Cid_eps")}
        elif how == "false_shape":
            A["L_HC_share_V"] = A["L_HC_share_V"][:-5]
            if "L_HC_share_V" in L.get("arrays_schema", {}):
                L["arrays_schema"]["L_HC_share_V"]["shape"] = list(A["L_HC_share_V"].shape)
        elif how == "dup_samples":
            for k_ in [k_ for k_ in A if k_.startswith("L_HC_") and A[k_].shape[:1] == (3201,)]:
                A[k_] = np.concatenate([A[k_], A[k_][100:101]])
        elif how == "bad_recomposition":
            A["L_HC_dV"] = A["L_HC_dV"].copy()
            A["L_HC_dV"][1500] += 1e-9
        elif how == "empty_host_chunk":
            for k_ in [k_ for k_ in A if k_.startswith("host_Cid_20_")]:
                A[k_] = A[k_][:0]

    def fl(L):
        if how == "empty_obs_items":
            L["obs"]["S_HC"]["items"] = []
        elif how == "dense_map_empty":
            L["dense_map"]["S_HC"].update(n_items=0, n_mapped=0, n_unmapped=0)
        elif how == "window_trajectory":
            del L["comparisons"]["L_HC"]["windows"]["W_B"]["trajectory"]
    _rewrite_L(p_, out, fl, fa)
    p_.run_stage("S", out, os.path.join(root, "w4b2u"), log=quiet)
    S = _recs(p_, out)["S"]
    assert S["binding"]["pass_"] is True
    assert S["contract"]["complete"] is False and any(m_.startswith(oid) for m_ in S["contract"]["missing"]), S["contract"]["missing"][:5]
    assert S["decision"]["row"] == "incomplete"


# ==== the gates fail closed (§9-4) ===========================================================================================================
def _gate_after(monkeypatch, tmp_path, f_root, fn, arm="Cid"):
    root = _copy(f_root, tmp_path)
    fn(os.path.join(root, "w4b2u"))
    _supplement(os.path.join(root, "w4b2u"))
    p_, out = _setup(monkeypatch, tmp_path, root)
    _run(p_, out, root, upto="Z")
    return _recs(p_, out)["Z"]["arms"][arm]


def _rec40(src, arm, fn):
    def g(x):
        r_ = [r for r in x["records"] if r["k"] == 40][0]
        fn(r_, x)
    _perturb_json(os.path.join(src, arm, "iterates.json"), g)


@pytest.mark.parametrize("how,why", [("t_nan", "t"), ("dt_missing", "dt"), ("accepted_nan", "accepted"), ("clip_missing", "clip"),
                                     ("duplicate", "duplicate"), ("short_vector", "entries")])
def test_F3_Z7_fails_closed_on_missing_nonfinite_malformed_or_duplicate_retained_records(monkeypatch, tmp_path, f_root, how, why):
    def fn(src):
        def f(r_, x):
            if how == "t_nan":
                r_["t"] = float("nan")
            elif how == "dt_missing":
                del r_["dt"]
            elif how == "accepted_nan":
                r_["accepted"] = [float("nan")] * len(r_["accepted"])
            elif how == "clip_missing":
                del r_["wl"]["books"]["clip"]
            elif how == "duplicate":
                x["records"].append(copy.deepcopy(r_))
            else:
                r_["E_proposal"] = r_["E_proposal"][:-1]
        _rec40(src, "Cid", f)
    z = _gate_after(monkeypatch, tmp_path, f_root, fn)
    assert z["z7"]["pass_"] is False and z["pass_"] is False and any(why in w_ for w_ in z["z7"]["why"]), z["z7"]["why"][:3]


def test_F3b_Z8_fails_on_a_NaN_pieces_meter_value(monkeypatch, tmp_path, f_root):
    def fn(src):
        _perturb_npz(os.path.join(src, "M2_Rh_pieces_meter.npz"), lambda z: z["c0061_cls_infil"].__setitem__((0, 2), np.nan))
    z = _gate_after(monkeypatch, tmp_path, f_root, fn, arm="Rh")
    assert z["z8"]["pass_"] is False and any("finite" in w_ for w_ in z["z8"]["why"]), z["z8"]["why"][:3]


@pytest.mark.parametrize("how,ok", [("on_limit", False), ("hold_rate", False), ("halving_registered", True), ("attempt", False)])
def test_F3c_Z11_reads_its_evidence_table_with_the_registered_default(monkeypatch, tmp_path, f_root, how, ok):
    def fn(src):
        ip = os.path.join(src, "Q", "iterates.json")
        if how == "on_limit":
            _perturb_json(ip, lambda x: x["feedback"].update(on_limit="halve"))
        elif how == "hold_rate":
            _perturb_json(ip, lambda x: x["feedback"].update(halving="hold_rate"))
        elif how == "halving_registered":
            _perturb_json(ip, lambda x: x["feedback"].update(halving="registered"))
        else:
            _rec40(src, "Q", lambda r_, x: r_.update(attempt=1))
    z = _gate_after(monkeypatch, tmp_path, f_root, fn, arm="Q")
    assert z["z11"]["pass_"] is ok, z["z11"]["why"]


def test_F3d_missing_applicability_evidence_fails_Z11(monkeypatch, tmp_path, f_root):
    root = _copy(f_root, tmp_path)
    cfg = toy_cfg()
    cfg["applicability"] = dict(cfg["applicability"], drain_q_hat_weight=None)
    p_, out = _setup(monkeypatch, tmp_path, root, cfg=cfg)
    _run(p_, out, root, upto="Z")
    Z = _recs(p_, out)["Z"]
    assert all(Z["arms"][a_]["z11"]["pass_"] is False for a_ in M_ARM)


def test_F3e_a_NaN_piece_duration_leaves_that_half_unread(monkeypatch, tmp_path, f_root):
    root = _copy(f_root, tmp_path)
    src = os.path.join(root, "w4b2u")

    def f(z):
        pr = json.loads(str(z["piece_rows"]))
        [q for q in pr if q["chunk"] == 20 and q["piece"] == 0][0]["dt"] = float("nan")
        z["piece_rows"] = np.array(json.dumps(pr))
    _perturb_npz(os.path.join(src, "Rh", "coupled.npz"), f)
    _supplement(src)
    p_, out = _setup(monkeypatch, tmp_path, root)
    R = _run(p_, out, root, upto="Z")
    st = {r_["parent"]: r_ for r_ in R["Z"]["halves"]["rows"]}
    assert st[20]["state"].startswith("unread (Z10"), st[20]


def test_F4_Z4_failing_on_one_other_arm_makes_E1_fail(monkeypatch, tmp_path):
    root = str(tmp_path / "root")
    make_src(root, variant=dict(Q=dict(scale_at=10)))
    p_, out = _setup(monkeypatch, tmp_path, root)
    R = _run(p_, out, root)
    assert R["Z"]["arms"]["Q"]["z4"]["pass_"] is False and R["Z"]["arms"]["Q"]["pass_"] is False
    assert R["S"]["decision"]["row"] == "incomplete" and R["S"]["decision"]["clauses"]["E1"]["state"] == "fail"


def test_F5_a_Z11_failure_suppresses_the_supply_readings_of_its_comparisons(monkeypatch, tmp_path, f_root):
    root = _copy(f_root, tmp_path)
    _perturb_json(os.path.join(root, "w4b2u", "Q", "iterates.json"), lambda x: x["feedback"].update(on_limit="halve"))
    _supplement(os.path.join(root, "w4b2u"))
    p_, out = _setup(monkeypatch, tmp_path, root)
    R = _run(p_, out, root)
    for nm in ("L_QH", "L_QC"):
        c_ = R["L"]["comparisons"][nm]
        assert c_["state"] == "incomplete (Z11: Q)"
        assert c_["boundaries"] and all(b_["labels"] is None and b_["fates"] == "unread (Z11)" for b_ in c_["boundaries"])
    assert R["L"]["comparisons"]["L_HC"]["state"] == "read"
    assert R["L"]["obs"]["S_QH"]["state"].startswith("unread")
    assert R["S"]["decision"]["row"] == "incomplete"
    assert R["S"]["predictions"]["Q4"]["clauses"].get("E7") == "unscored"


# ==== the halves: each operative condition of Z10 alone (unit level on the loaded arms) ======================================================
@pytest.mark.parametrize("how,why", [("H_time", "H's boundary"), ("duration", "pieces"), ("prefix", "prefix"), ("recomposition", "recomposition"),
                                     ("sump_soil", "pieces")])
def test_F6_each_operative_condition_of_Z10_makes_that_half_unread(f_root, how, why):
    p_ = _p()
    cfg = toy_cfg()
    p_.CONFIG = cfg
    try:
        arms = p_.load(os.path.join(f_root, "w4b2u"), cfg)
        Z = p_.gates(arms, cfg, os.path.join(f_root, "w4b2u"))
        AH, AR = arms["H"], arms["Rh"]
        p0 = [x for x in AR["pieces"] if x["chunk"] == 20 and x["piece"] == 0][0]
        p1 = [x for x in AR["pieces"] if x["chunk"] == 20 and x["piece"] == 1][0]
        if how == "H_time":
            AH["t"] = AH["t"].copy()
            AH["t"][41] += 1e-9
        elif how == "duration":
            p0["dt"] += 1e-6
        elif how == "prefix":
            p0["dS"] += 1e-9
            p1["dS"] -= 1e-9
        elif how == "recomposition":
            p0["net_top_in"] += 1e-9
            p1["net_top_in"] -= 1e-9
        else:
            p1["dS_sump_soil"] += 1e-9
        r_ = p_.half_books(AH, AR, AR["M46"], 20, cfg, Z["arms"]["H"], Z["arms"]["Rh"])
        assert r_["state"].startswith("unread (Z10") and any(why in w_ for w_ in r_["why"]), r_
    finally:
        p_.CONFIG = None


# ==== each clause failing on its own registered population (unit level on the base run's L) ==================================================
def _passing(L):
    """An in-memory L in which every clause E2-E8 passes (each unit set to a passing state), the base for breaking one clause at a time."""
    L = copy.deepcopy(L)
    for nm in ("L_HC", "L_QH"):
        c_ = L["comparisons"][nm]
        for b_ in c_["boundaries"]:
            if b_.get("labels"):
                b_["labels"]["supply"] = "timing-led"
            for q in ("V", "Ex", "Out"):
                b_["carry"][q]["state"] = "carries"
            b_["regime"]["label"] = "capped-carried"
            b_["row_fates"]["V"][NR - 1] = "fed"
        for ch in c_["dense"]["chunks"].values():
            for q in ("V", "Ex", "Out"):
                ch[q] = "carries"
    for r_ in L["halves"]["rows"]:
        if r_["state"] == "read":
            r_["labels"]["supply"] = "timing-led"
    for b_ in L["comparisons"]["L_RC"]["boundaries"]:
        for kk in ("dV", "dPend", "dW", "dCap", "dEx", "dOut", "D"):
            b_["tot"][kk] = 0.0
    L["rc_dense_max_L"] = 0.0
    return L


@pytest.mark.parametrize("clause", ["E3", "E4", "E5", "E6", "E7", "E8"])
def test_F7_each_clause_fails_alone_on_its_own_population(f_run, clause):
    p_ = _p()
    L = _passing(f_run["L"])
    inv = dict(complete=True, missing=[])
    base = p_.decide(p_.decision_clauses(f_run["B"], f_run["G"], f_run["Z"], L, inv, True, []))
    assert base["row"] == "supported", base
    P = p_.populations()
    if clause == "E3":
        for b_ in P["phases"]["filling"]["boundaries"][:6]:
            L["comparisons"]["L_HC"]["boundaries"][b_]["labels"]["supply"] = "mixed"
    elif clause == "E4":
        hr = {r_["parent"]: r_ for r_ in L["halves"]["rows"]}
        for c_ in P["phases"]["outlet"]["chunks"][:5]:
            hr[c_]["labels"]["supply"] = "below the floor"
    elif clause == "E5":
        for b_ in P["phases"]["filling"]["boundaries"][:6]:
            L["comparisons"]["L_HC"]["boundaries"][b_]["carry"]["V"]["state"] = "fed (share below 1/3)"
    elif clause == "E6":
        L["comparisons"]["L_HC"]["boundaries"][44]["row_fates"]["V"][NR - 1] = "opposed"
    elif clause == "E7":
        for b_ in P["phases"]["outlet"]["boundaries"][:6]:
            L["comparisons"]["L_QH"]["boundaries"][b_]["carry"]["Out"]["state"] = "below the floor"
    else:
        L["comparisons"]["L_RC"]["boundaries"][40]["tot"]["dV"] = 1.0
    d = p_.decide(p_.decision_clauses(f_run["B"], f_run["G"], f_run["Z"], L, inv, True, []))
    assert d["row"] == "not supported under this rule" and d["failing"] == [clause], d


# ==== binding (§9-5) =========================================================================================================================
def test_F8_a_consumed_archive_file_changed_after_G_makes_the_next_stage_refuse(monkeypatch, tmp_path, f_root):
    root = _copy(f_root, tmp_path)
    p_, out = _setup(monkeypatch, tmp_path, root)
    _run(p_, out, root, upto="G")
    with open(os.path.join(root, "w4b2u", "Cid", "iterates.json"), "a") as f_:
        f_.write(" ")
    with pytest.raises(SystemExit):
        p_.run_stage("Z", out, os.path.join(root, "w4b2u"), log=quiet)
    att = [json.load(open(os.path.join(out, f_))) for f_ in os.listdir(out) if f_.startswith("W4b2f_Z_attempt_")]
    assert att and any("hash" in w_ for w_ in att[0]["why"]), att


def test_F8b_a_missing_digest_edge_makes_the_next_stage_refuse(monkeypatch, tmp_path, f_root):
    root = _copy(f_root, tmp_path)
    p_, out = _setup(monkeypatch, tmp_path, root)
    _run(p_, out, root, upto="G")
    gp = os.path.join(out, "W4b2f_G.json")
    G = json.load(open(gp))
    G["consumed"] = {}
    json.dump(G, open(gp, "w"))
    with pytest.raises(SystemExit):
        p_.run_stage("Z", out, os.path.join(root, "w4b2u"), log=quiet)
    att = [json.load(open(os.path.join(out, f_))) for f_ in os.listdir(out) if f_.startswith("W4b2f_Z_attempt_")]
    assert att and any("edge" in w_ for w_ in att[0]["why"]), att


@pytest.mark.parametrize("how", ["undeclared_generated", "external"])
def test_F8c_an_undeclared_generated_record_or_an_external_input_is_refused(monkeypatch, tmp_path, f_root, how):
    root = _copy(f_root, tmp_path)
    p_, out = _setup(monkeypatch, tmp_path, root)
    _run(p_, out, root, upto="Z")
    extra = os.path.join(out, "W4b2f_extra.json") if how == "undeclared_generated" else str(tmp_path / "elsewhere.json")
    json.dump(dict(x=1), open(extra, "w"))

    def reads(s_):
        json.load(open(extra))
        return obs_fixture(s_)
    monkeypatch.setattr(p_, "OBS_FN", reads)
    with pytest.raises(SystemExit):
        p_.run_stage("L", out, os.path.join(root, "w4b2u"), log=quiet)
    assert not os.path.exists(os.path.join(out, "W4b2f_L.json"))


def test_F8d_a_substituted_generated_array_breaks_S_binding(monkeypatch, tmp_path, f_root):
    root = _copy(f_root, tmp_path)
    p_, out = _upto_L(monkeypatch, tmp_path, root)
    ap = os.path.join(out, p_.ARRAYS)
    A = dict(np.load(ap))
    A["L_HC_dV"] = A["L_HC_dV"] + 0.0
    A["extra"] = np.zeros(1)
    np.savez(ap, **A)
    p_.run_stage("S", out, os.path.join(root, "w4b2u"), log=quiet)
    S = _recs(p_, out)["S"]
    assert S["binding"]["pass_"] is False and S["decision"]["row"] == "incomplete"


def test_F8e_an_environment_version_differing_from_B_makes_a_stage_refuse(monkeypatch, tmp_path, f_root):
    root = _copy(f_root, tmp_path)
    p_, out = _setup(monkeypatch, tmp_path, root)
    _run(p_, out, root, upto="G")
    real = p_.env_versions
    monkeypatch.setattr(p_, "env_versions", lambda paths: dict(real(paths), numpy="0.0.0-other"))
    with pytest.raises(SystemExit):
        p_.run_stage("Z", out, os.path.join(root, "w4b2u"), log=quiet)
    att = [json.load(open(os.path.join(out, f_))) for f_ in os.listdir(out) if f_.startswith("W4b2f_Z_attempt_")]
    assert att and any("version" in w_ for w_ in att[0]["why"]), att


def test_F8f_every_frozen_key_binds(monkeypatch, tmp_path, f_root):
    root = _copy(f_root, tmp_path)
    keys = sorted(_frozen(root))
    assert any(k_.startswith("w4b2p/attempt3/") for k_ in keys)
    for k_ in keys:
        fz = _frozen(root)
        fz[k_] = "0" * 64
        sub = tmp_path / k_.replace("/", "_")
        p_, out = _setup(monkeypatch, sub, root, frozen=fz)
        with pytest.raises(SystemExit):
            p_.run_stage("G", out, os.path.join(root, "w4b2u"), log=quiet)
        G = json.load(open(os.path.join(out, "W4b2f_G.json")))
        assert G["pass_"] is False and any(k_ in w_ for w_ in G["why"]), k_


# ==== independent expected values (§9-9) =====================================================================================================
def test_F9_the_residual_the_capped_exchange_and_the_shares_match_direct_arithmetic(f_run, f_root):
    A = f_run["_arrays"]
    for a_ in M_ARM:
        assert float(np.abs(A[f"m46_{a_}_eps_step"]).max()) <= 1e-15          # the toy's backward Euler routing is exactly algebraic
    z = np.load(os.path.join(f_root, "w4b2u", "Cid", "coupled.npz"), allow_pickle=True)
    rec = {r_["k"]: r_ for r_ in json.load(open(os.path.join(f_root, "w4b2u", "Cid", "iterates.json")))["records"]}
    mt, mV, off = z["m43_t"], z["m43_V"], z["m43_off"]
    cap = np.zeros(NR)
    for k_ in range(80):
        I, Ep = np.array(rec[k_]["inflow"]), np.array(rec[k_]["E_proposal"])
        for s_ in range(int(off[k_]), int(off[k_ + 1]) - 1):
            sd = mt[s_ + 1] - mt[s_]
            av = np.maximum(mV[s_] / sd + I, 0.0)
            cap += np.where(Ep > av, np.minimum(Ep, av) * sd, 0.0)
    assert np.allclose(A["m46_Cid_Excap"][-1], cap, atol=1e-15)
    D, dV = A["L_HC_D"], A["L_HC_dV"]
    share = np.where(D != 0, dV / np.where(D != 0, D, 1.0), np.nan)
    assert np.allclose(A["L_HC_share_V"], share, atol=1e-12, equal_nan=True)


def test_F9b_the_common_C_H_host_steps_and_T_c_match_direct_arithmetic(f_run, f_root):
    L = f_run["L"]
    src = os.path.join(f_root, "w4b2u")
    MC, MH = np.load(os.path.join(src, METERS["Cid"])), np.load(os.path.join(src, METERS["H"]))
    zc, zh = (np.load(os.path.join(src, a_, "coupled.npz"), allow_pickle=True) for a_ in ("Cid", "H"))
    at = {(x["p"], round(x["t_d"], 12)): x for x in L["host_common"]["at"]}
    # the toy: one common interior step end (0.3 dK) per parent whose length in µd is even; H's halves are whole µd (floor, then the rest),
    # so in an odd parent H's 0.3 dK step is off C's by a fraction of a µd and no step end is common
    from test_w4b2p import KFO_UNITS
    assert sorted(p_ for p_, _ in at) == [p_ for p_ in range(80) if KFO_UNITS[p_] % 2 == 0]
    p = 30
    tc = zc["times"][p] + np.asarray(MC[f"c{p:04d}_t"])
    i_c = int(np.argmin(np.abs(tc - (zc["times"][p] + 0.3 * (zc["times"][p + 1] - zc["times"][p])))))
    Wc = np.asarray(MC[f"c{p:04d}_cls_dPond_R"])[: i_c + 1].sum(axis=0)
    Wh = np.asarray(MH[f"c{2 * p:04d}_cls_dPond_R"])[:3].sum(axis=0)          # H's steps at 0.05, 0.15, 0.30 dK of the parent
    x = at[(p, round(float(tc[i_c]), 12))]
    W0c = zc["pond_sump"][p]
    W0h = zh["pond_sump"][2 * p]
    assert abs(x["dW_L"] - 1e3 * ((W0h + Wh.sum()) - (W0c + Wc.sum()))) <= 1e-9
    E = json.load(open(os.path.join(src, "W4b2u_E.json")))
    for a_ in M_ARM:
        ref = sorted(it["values"][a_] for it in E["runs"][a_]["items"] if it["id"] == "T_c")
        got = sorted(L["T_c"]["arms"][a_].values())
        assert np.allclose(got, ref, atol=1e-12)


# ==== the windows and the regime (§9-9) ======================================================================================================
def test_F10_a_window_whose_change_cancels_has_a_zero_increment_and_signed_extrema():
    p_ = _p()
    n = 41
    keys = np.array([[32 - 1, 40]] + [[32, j] for j in range(1, 41)])
    dV = np.sin(np.linspace(0.0, 2 * np.pi, n)) * 1e-3
    A = {"X_keys": keys, **{f"X_{q}": np.zeros(n) for q in ("D", "e", "o", "dcap", "dunc", "rec", "dCap", "mdPend")}, "X_dV": dV,
         **{f"X_rows_{q}": np.zeros((n, NR)) for q in ("dV", "ddel", "l", "e")}}
    A["X_rows_dV"][:, 0] = dV
    kidx = {tuple(k_): i_ for i_, k_ in enumerate(keys)}
    cmp_ = dict(boundaries=[dict(p=b_, tot=dict(u=0.0, c=0.0, aS=0.0, aO=0.0, aR=0.0, aRes=0.0, aSh=0.0, dRain=0.0)) for b_ in range(81)])
    W = p_.windows_reading("X", cmp_, A, kidx, only=("W_32",))["W_32"]
    assert abs(W["increments"]["dV_L"][-1]) <= 1e-12
    assert W["extrema"]["dV_L"]["cumulative"]["value_L"] == pytest.approx(1e3 * dV[np.argmax(np.abs(dV))])
    assert W["extrema"]["rows_dV_L"]["cumulative"][0]["value_L"] == pytest.approx(1e3 * dV[np.argmax(np.abs(dV))])
    assert W["extrema"]["dV_L"]["increment"]["at"] == W["samples"][int(np.argmax(np.abs(dV - dV[0])))]


def test_F10b_the_regime_mismatch_count_matches_direct_arithmetic(f_run, f_root):
    src = os.path.join(f_root, "w4b2u")

    def capped(a_):
        z = np.load(os.path.join(src, a_, "coupled.npz"), allow_pickle=True)
        rec = {r_["k"]: r_ for r_ in json.load(open(os.path.join(src, a_, "iterates.json")))["records"]}
        mt, mV, off = z["m43_t"], z["m43_V"], z["m43_off"]
        m, Nf = M_ARM[a_], NSUB[a_] // M_ARM[a_]
        s_ = NSUB[a_] // 40
        out = np.zeros((80, 40, NR), bool)
        for k_ in range(80 * m):
            p, i_ = divmod(k_, m)
            I, Ep = np.array(rec[k_]["inflow"]), np.array(rec[k_]["E_proposal"])
            for l_ in range(Nf):
                g = int(off[k_]) + l_
                sd = mt[g + 1] - mt[g]
                out[p, (i_ * Nf + l_) // s_] |= Ep > np.maximum(mV[g] / sd + I, 0.0)
        return out
    assert f_run["L"]["comparisons"]["L_HC"]["regime_summary"]["mismatch_n"] == int((capped("H") != capped("Cid")).sum())


# ==== R2 (§9-6) ==============================================================================================================================
@pytest.mark.parametrize("how,expect", [("none", "no unexpected difference"), ("volume_within", "no unexpected difference"),
                                        ("volume_beyond", "differs"), ("litre_within", "no unexpected difference"), ("litre_beyond", "differs"),
                                        ("last_comparison", "differs"), ("baseline_extra_field", "differs")])
def test_F11_R2_compares_by_identity_with_dimension_specific_tolerances(monkeypatch, tmp_path, f_root, how, expect):
    root = _copy(f_root, tmp_path)
    bl = os.path.join(root, "w4b2p", "attempt3")
    if how in ("volume_within", "volume_beyond"):
        _perturb_npz(os.path.join(bl, "W4b2p_L_arrays.npz"),
                     lambda z: z.__setitem__("L_HC_dV", z["L_HC_dV"] + (1e-16 if how == "volume_within" else 1e-13)))
    elif how in ("litre_within", "litre_beyond", "last_comparison", "baseline_extra_field"):
        def g(x):
            if how == "last_comparison":
                x["comparisons"]["L_QC"]["boundaries"][80]["tot"]["u"] += 1e-9
            elif how == "baseline_extra_field":
                x["comparisons"]["L_HC"]["boundaries"][10]["field_W4b2f_lacks"] = 1.0
            else:
                x["comparisons"]["L_HC"]["boundaries"][44]["tot"]["u"] += (1e-13 if how == "litre_within" else 1e-11)
        _perturb_json(os.path.join(bl, "W4b2p_L.json"), g)
    p_, out = _setup(monkeypatch, tmp_path, root)
    R = _run(p_, out, root)
    r2 = R["S"]["R2"]
    assert r2["state"] == expect, (r2["state"], r2.get("where", [])[:3])
    if how == "last_comparison":
        assert r2["by_comparison"]["L_QC"]["n"] >= 1
    if how == "baseline_extra_field":
        assert any("not written" in f_["why"] for f_ in r2["findings"])
    assert R["S"]["decision"]["row"] in ("supported", "not supported under this rule", "not read")   # R2 does not block


# ==== the scoring (§9-8) =====================================================================================================================
def test_F12_the_outcome_truth_table_and_the_corrected_P_scorer():
    p_ = _p()
    assert p_.outcome(["hit", "hit"]) == "hit" and p_.outcome(["hit", "miss", "unscored"]) == "miss"
    assert p_.outcome(["hit", "unscored"]) == "unscored" and p_.outcome([]) == "unscored"
    R_unread = dict(state="unread (no W4b2l_L.json)", where=[], by_comparison={})
    assert p_.score_R(R_unread)["state"] == "unscored"
    many = dict(state="differs", where=[dict(comparison="L_HC")] * 20, by_comparison={"L_HC": dict(n=25), "L_QC": dict(n=1)})
    assert p_.score_R(many)["clauses"]["R L_QC"] == "miss"
    hr = [dict(parent=c_, state="read", labels=dict(supply="timing-led")) for c_ in range(80)]
    hr[40] = dict(parent=40, state="unread (Z10: allocation)")
    sc = p_.score_halves(hr)
    assert sc["clauses"]["halves filling"] == "unscored" and sc["clauses"]["halves FW"] == "hit"


# ==== the units and the records (§9-11) ======================================================================================================
def test_F13_every_record_carries_units_by_field_path_and_every_attempt_record_holds_the_power_record(monkeypatch, tmp_path, f_run, f_root):
    p_ = _p()
    out = f_run["_out"]
    for f_ in sorted(os.listdir(out)):
        if f_.endswith(".json"):
            rec = json.load(open(os.path.join(out, f_)))
            assert p_.units_check(rec) == [], (f_, p_.units_check(rec)[:5])
            if "outcome" in rec and "_attempt_" not in f_:
                assert rec["outcome"] == "success", f_
    assert p_.units_check({"an_unregistered_field": [1.0, None]}) == ["an_unregistered_field"]
    root = _copy(f_root, tmp_path)
    p2, out2 = _setup(monkeypatch, tmp_path, root)
    with pytest.raises(SystemExit):
        p2.run_stage("Z", out2, os.path.join(root, "w4b2u"), log=quiet)                 # before G: a refusal
    monkeypatch.setattr(p2, "POWER_FN", lambda: dict(source="Battery Power", asserted=True, why=[]))
    with pytest.raises(SystemExit):
        p2.run_stage("G", out2, os.path.join(root, "w4b2u"), log=quiet)                 # a preflight refusal
    monkeypatch.setattr(p2, "POWER_FN", lambda: (_ for _ in ()).throw(OSError("pmset unavailable")))
    with pytest.raises(SystemExit):
        p2.run_stage("G", out2, os.path.join(root, "w4b2u"), log=quiet)                 # the power unreadable
    for f_ in os.listdir(out2):
        if "_attempt_" in f_:
            a_ = json.load(open(os.path.join(out2, f_)))
            assert "power" in a_ and (a_["power"].get("source") or a_["power"].get("error")), f_
            assert p_.units_check(a_) == [], f_


# ==== the fate rule (W4b-2p §4.2, restored: §9-3 (b)) ========================================================================================
def test_F14_a_fate_is_undefined_only_where_the_supply_difference_is_zero(f_run):
    A = f_run["_arrays"]
    for nm in LABELLED:
        st = set(np.unique(A[f"{nm}_fate_V"])) | set(np.unique(A[f"{nm}_rows_fate_V"])) | set(np.unique(A[f"{nm}_rows_fate_Ex"]))
        assert "undefined (supply below the floor)" not in st
        D = A[f"{nm}_D"]
        und = A[f"{nm}_fate_V"] == "undefined (no supply difference)"
        assert np.all(D[und] == 0.0)


# ==== the real reader (TI-F2, read only) =====================================================================================================
@pytest.mark.skipif(not ARCH, reason="the W4b-2u archive is not on this machine")
def test_TI_F2_real_reader_failures_reach_the_mapping_states_and_the_fixture_matches_the_real_schema(f_root):
    p_ = _p()
    cfg = p_.real_config()
    arms = p_.load(SRC_U, cfg)
    Z = p_.gates(arms, cfg, SRC_U)
    ob = p_.obs_lists(SRC_U)
    sup = json.load(open(os.path.join(SRC_U, "W4b2u_review.json")))
    comps = p_.read_all_comparisons(arms, Z, cfg)
    ob1 = copy.deepcopy(ob)
    ob1["C"]["S_HC"]["exceed"] = [x for x in ob1["C"]["S_HC"]["exceed"] if x["part"] == "dense"] + \
                                 [x for x in ob1["C"]["S_HC"]["exceed"] if x["part"] == "obs"][1:]
    om = p_.obs_map(ob1, sup, comps["comparisons"], arms, cfg, True)
    assert om["S_HC"]["state"] == "unread (lists)" and om["S_QH"]["state"] == "read"
    ob2 = copy.deepcopy(ob)
    [x for x in ob2["C"]["S_QH"]["exceed"] if x["part"] == "dense" and x["obs"] == "V_F"][100]["d"] += 1e-9
    dm = p_.dense_map(ob2, sup, {nm: comps["arrays"] for nm in comps["kidx"]}, comps["kidx"], cfg)
    assert dm["S_QH"]["state"] == "unread (dense values)"
    toy = obs_fixture(os.path.join(f_root, "w4b2u"))                  # the toy fixture's own output, against the real reader's
    for nm in ("S_HC", "S_QH"):
        for part in ("obs", "dense"):
            real = [x for x in ob["C"][nm]["exceed"] if x["part"] == part][0]
            fake = [x for x in toy["C"][nm]["exceed"] if x["part"] == part][0]
            assert set(real) == set(fake), (nm, part, set(real) ^ set(fake))
            for k_ in real:
                tr, tf = type(real[k_]).__name__, type(fake[k_]).__name__
                assert tr == tf or (k_ == "row" and {tr, tf} <= {"int", "str"}) or {tr, tf} <= {"int", "float"}, (nm, part, k_, tr, tf)


@pytest.mark.skipif(not ARCH, reason="the W4b-2u archive is not on this machine")
def test_TI_F3_a_dry_run_on_the_real_archive_gives_every_field_and_array_a_unit_and_passes_the_binding(tmp_path, monkeypatch):
    """Added in the build, before B (W4b-2f record, build notes): W4b-2p's attempts 1 and 2 failed their units check on fields that only the
    real archive has. A cold discovery, then G to S on the real archive into a temporary directory. Only the stage outcomes, the units, the
    arrays' units and the contract's completeness are asserted; no reading is printed, and the outputs are removed."""
    p_ = _p()
    monkeypatch.setattr(p_, "POWER_FN", lambda: dict(source="AC Power", asserted=True, why=[]))
    out = os.path.realpath(str(tmp_path / "dry"))
    os.makedirs(out)
    try:
        dj = os.path.join(out, "W4b2f_B_discovery.json")
        r_ = subprocess.run([sys.executable, p_.__file__, "--discover", dj, "--src", SRC_U], cwd=p_.REPO, capture_output=True, text=True,
                            env=dict(os.environ, W4B2P_DISCOVER="1"))
        assert r_.returncode == 0, r_.stderr[-2000:]
        D = json.load(open(dj))
        assert not D["errors"], D["errors"][:3]
        assert p_.units_check(D) == []
        p_.make_B_record(out, dict(all_pass=True, counts=dict(passed=1, failed=0, skipped=0)), [p_.__file__], D, log=quiet,
                         closure_check=dict(pass_=True, changed=[], dirty=[], note="the dry run"))
        for st in ("G", "Z", "L", "S"):
            p_.run_stage(st, out, SRC_U, log=quiet)
        assert not [f_ for f_ in os.listdir(out) if "_attempt_" in f_]
        for f_ in sorted(os.listdir(out)):
            if f_.endswith(".json"):
                rec = json.load(open(os.path.join(out, f_)))
                assert p_.units_check(rec) == [], (f_, p_.units_check(rec)[:10])
        L = json.load(open(os.path.join(out, f"{p_.STAGE_JSON['L']}.json")))
        assert not [k_ for k_, v_ in L["arrays_schema"].items() if v_.get("unit") is None]
        S = json.load(open(os.path.join(out, f"{p_.STAGE_JSON['S']}.json")))
        assert S["contract"]["complete"] is True, S["contract"]["missing"][:10]
        assert S["binding"]["pass_"] is True, S["binding"]["why"][:3]
    finally:
        shutil.rmtree(out, ignore_errors=True)
