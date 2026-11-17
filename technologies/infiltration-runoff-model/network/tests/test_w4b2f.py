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
        jx = os.path.join(out, "W4b2f_B_tests_junit.xml")
        open(jx, "w").write("<testsuites/>")
        p_.make_B_record(out, dict(all_pass=True, counts=dict(passed=1, failed=0, skipped=0)), [p_.__file__], D, log=quiet,
                         closure_check=dict(pass_=True, changed=[], dirty=[], note="the dry run"),
                         produced={os.path.basename(f_): p_._sha(f_) for f_ in (dj, jx)})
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
        # §8-3 item 4: the real reader's unread mapping states (TI-F2's) reach E1 and the scoring
        cfg = p_.real_config()
        arms = p_.load(SRC_U, cfg)
        Zr = p_.gates(arms, cfg, SRC_U)
        Lr, Ar = p_.compute_L(arms, Zr, cfg, SRC_U)
        Z = json.load(open(os.path.join(out, f"{p_.STAGE_JSON['Z']}.json")))
        A = dict(np.load(os.path.join(out, p_.ARRAYS), allow_pickle=False))
        B = json.load(open(os.path.join(out, f"{p_.STAGE_JSON['B']}.json")))
        G = json.load(open(os.path.join(out, f"{p_.STAGE_JSON['G']}.json")))
        sup = json.load(open(os.path.join(SRC_U, "W4b2u_review.json")))
        ob = p_.obs_lists(SRC_U)
        E_ = json.load(open(os.path.join(SRC_U, "W4b2u_E.json")))
        # §8-4 item 3: each actual failed result of the real reader (TI-F2's), carried separately through E1 and the scoring
        ob1 = copy.deepcopy(ob)
        ob1["C"]["S_HC"]["exceed"] = [x for x in ob1["C"]["S_HC"]["exceed"] if x["part"] == "dense"] + \
                                     [x for x in ob1["C"]["S_HC"]["exceed"] if x["part"] == "obs"][1:]
        om = p_.obs_map(ob1, sup, Lr["comparisons"], arms, cfg, True)
        ob2 = copy.deepcopy(ob)
        [x for x in ob2["C"]["S_QH"]["exceed"] if x["part"] == "dense" and x["obs"] == "V_F"][100]["d"] += 1e-9
        kidx = {nm: {tuple(int(v_) for v_ in k_): i_ for i_, k_ in enumerate(Ar[f"{nm}_keys"])} for nm in p_.COMPARISONS if f"{nm}_keys" in Ar}
        dm = p_.dense_map(ob2, sup, {nm: Ar for nm in kidx}, kidx, cfg, states={nm: c_["state"] for nm, c_ in Lr["comparisons"].items()})
        for d_ in dm.values():
            d_.pop("_items", None)
        assert om["S_HC"]["state"] == "unread (lists)" and dm["S_QH"]["state"] == "unread (dense values)"
        for part, val, oid in (("obs", om, "O10"), ("dense_map", dm, "O11")):
            L2 = copy.deepcopy(L)
            L2[part] = _norm_json(val)
            con = p_.contract_check(L2, Z, S["carried"], A, ob, cfg, arms=arms, E=E_, pathway=S["pathway"], R2=S["R2"], Zr=Zr, Lr=Lr, Ar=Ar)
            assert con["complete"] is False and any(m_.startswith(oid) for m_ in con["missing"]), (part, con["missing"][:3])
            cl = p_.decision_clauses(B, G, Z, L2, dict(complete=False, missing=con["missing"]), True, [])
            assert cl["E1"]["state"] == "fail" and p_.decide(cl)["row"] == "incomplete"
            assert p_.score_q(Z, L2, cl, p_.decide(cl), S["R2"], con, {})["Q3"]["state"] == "miss"
    finally:
        shutil.rmtree(out, ignore_errors=True)


# ==== attempt 2 (prereg §8-2): the repairs of the landed review (record §10.2), tests first ==================================================
def _cargs(f_root, R, A=None):
    """The contract's inputs as S builds them: the recomputed OBS lists, the configuration, the loaded arms, E, S's pathway table and R2."""
    p_ = _p()
    src = os.path.join(f_root, "w4b2u")
    cfg = toy_cfg()
    was = p_.CONFIG
    p_.CONFIG = cfg
    was_o, was_r = p_.OBS_FN, p_.ROOT
    p_.OBS_FN, p_.ROOT = obs_fixture, f_root
    try:
        arms = p_.load(src, cfg)
        Zr = p_.gates(arms, cfg, src)
        Lr, Ar = p_.compute_L(arms, Zr, cfg, src)                         # §8-3 item 1: S's recomputation of L
    finally:
        p_.CONFIG, p_.OBS_FN, p_.ROOT = was, was_o, was_r
    return dict(lists=obs_fixture(src), cfg=cfg, arms=arms, E=json.load(open(os.path.join(src, "W4b2u_E.json"))), Zr=Zr, root=f_root,
                pathway=copy.deepcopy(R["S"]["pathway"]), R2=copy.deepcopy(R["S"]["R2"]), Lr=Lr, Ar=Ar)


def _contract(p_, L, Z, car, A, ca):
    """The contract as S calls it, with the toy's root (R's recount reads W4b-2l's records under it)."""
    was = p_.ROOT
    p_.ROOT = ca["root"]
    try:
        return p_.contract_check(L, Z, car, A, ca["lists"], ca["cfg"], arms=ca["arms"], E=ca["E"], pathway=ca["pathway"], R2=ca["R2"], Zr=ca["Zr"],
                                 Lr=ca["Lr"], Ar=ca["Ar"])
    finally:
        p_.ROOT = was


def _first(A, key, pred):
    a_ = A[key]
    idx = [i_ for i_ in range(a_.shape[0]) if pred(a_[i_])]
    assert idx, key
    return idx[0]


R1_CASES = ["eps_step_nan", "offset_zero", "eps_prefix_wrong", "row_shares", "total_share_1e7", "fate_swapped", "label_changed",
            "row_volume", "window_traj", "host_chunks_empty", "host_value", "common_dom_removed", "common_at", "fine_changed", "half_state",
            "pathway_count", "tc_comparisons_removed", "tc_arm_changed", "z6_tol_removed", "z10_tol_removed", "regime_changed",
            "R_removed", "R2_missing"]
R1_OID = dict(eps_step_nan="O1", offset_zero="O1", eps_prefix_wrong="O1", row_shares="O3", total_share_1e7="O3", fate_swapped="O4",
              label_changed="O4", row_volume="O2", window_traj="O5", host_chunks_empty="O6", host_value="O6", common_dom_removed="O7",
              common_at="O7", fine_changed="O8", half_state="O9", pathway_count="O12", tc_comparisons_removed="O13", tc_arm_changed="O13",
              z6_tol_removed="O14", z10_tol_removed="O14", regime_changed="O15", R_removed="O16", R2_missing="O16")


@pytest.mark.parametrize("how", R1_CASES)
def test_R1_E1_finds_each_corruption_of_the_fixed_contract_by_content(f_run, f_root, how):
    """§8-2 item 1 (review D1 and more): each corruption, in memory, makes the contract incomplete with its output id; the unchanged
    outputs are complete."""
    p_ = _p()
    L, Z, car = copy.deepcopy(f_run["L"]), copy.deepcopy(f_run["Z"]), copy.deepcopy(f_run["S"]["carried"])
    A = {k_: np.array(v_, copy=True) for k_, v_ in f_run["_arrays"].items()}
    ca = _cargs(f_root, f_run)
    base = _contract(p_, copy.deepcopy(L), Z, car, A, ca)
    assert base["complete"] is True, base["missing"][:5]
    if how == "eps_step_nan":
        A["m46_Cid_eps_step"][:] = np.nan
    elif how == "offset_zero":
        A["m46_Cid_off"][5] = 0
    elif how == "eps_prefix_wrong":
        A["m46_Cid_eps_prefix"][3, 2] += 1e-13                               # within Z7's 1e-12, but not the prefix of δε
    elif how == "row_shares":
        A["L_HC_rows_share_V"][:] = 123.0
    elif how == "total_share_1e7":
        i_ = _first(A, "L_HC_share_V", lambda v_: np.isfinite(v_) and abs(v_) > 0.1)
        A["L_HC_share_V"][i_] += 1e-7
    elif how == "fate_swapped":
        i_ = _first(A, "L_HC_fate_V", lambda v_: v_ in ("fed", "opposed"))
        A["L_HC_fate_V"][i_] = "opposed" if A["L_HC_fate_V"][i_] == "fed" else "fed"
    elif how == "label_changed":
        i_ = _first(A, "L_HC_label_tot", lambda v_: v_ != "mixed")
        A["L_HC_label_tot"][i_] = "mixed"
    elif how == "row_volume":
        A["L_HC_rows_dV"][100, 3] += 1e-6
    elif how == "window_traj":
        w_ = L["comparisons"]["L_HC"]["windows"]["W_A"]
        w_["trajectory"]["dV_L"][3] += 100.0
        w_["extrema"]["dV_L"]["cumulative"]["value_L"] = 999.0
    elif how == "host_chunks_empty":
        L["host_paths"]["Cid"]["chunks"] = []
    elif how == "host_value":
        A["host_Cid_13_W"][0, 0] += 1e-6
    elif how == "common_dom_removed":
        for k_ in [k_ for k_ in A if k_.startswith("host_common_dom_")]:
            del A[k_]
    elif how == "common_at":
        L["host_common"]["at"][0]["dW_L"] += 1.0
    elif how == "fine_changed":
        L["comparisons"]["L_QH"]["fine"][5]["tot"]["dV"] += 1.0
    elif how == "half_state":
        L["halves"]["rows"][3]["state"] = "invented"
    elif how == "pathway_count":
        ph = ca["pathway"]["L_HC"]["filling"]["boundaries"]["V"]
        k_ = next(iter(ph))
        ph[k_] += 1
    elif how == "tc_comparisons_removed":
        L["T_c"]["comparisons"] = {}
    elif how == "tc_arm_changed":
        e_ = next(iter(L["T_c"]["arms"]["Cid"]))
        L["T_c"]["arms"]["Cid"][e_] += 1e-9
    elif how == "z6_tol_removed":
        del L["comparisons"]["L_HC"]["recomposition"]["tol"]
    elif how == "z10_tol_removed":
        del Z["halves"]["tol"]
    elif how == "regime_changed":
        L["regime"]["Cid"]["Ex_cap_m3"] += 1e-9
    elif how == "R_removed":
        del L["R"]
    elif how == "R2_missing":
        ca["R2"] = None
    r_ = _contract(p_, L, Z, car, A, ca)
    assert r_["complete"] is False and any(m_.startswith(R1_OID[how]) for m_ in r_["missing"]), (how, r_["missing"][:5])


@pytest.mark.parametrize("how,miss", [("z6", "Z6: L_HR"), ("half_cs", "Z10: half 0"), ("z3c", "Z3c: L_QC"), ("half_outside", None)])
def test_R2_E1_is_operative_on_Z6_the_59_CS_halves_and_Z3c(f_run, how, miss):
    """§8-2 item 2 (review D8): E1 reads Z6 on every comparison, Z10 on the 59 halves of C_S and Z3c on every pair."""
    p_ = _p()
    B, G, Z, L = (copy.deepcopy(f_run[k_]) for k_ in ("B", "G", "Z", "L"))
    inv = dict(complete=True, missing=[])
    if how == "z6":
        L["comparisons"]["L_HR"]["recomposition"]["pass_"] = False
    elif how == "half_cs":
        r_ = [r_ for r_ in L["halves"]["rows"] if r_["parent"] == 0][0]
        assert r_["state"] == "read"
        r_["state"] = "unread (Z10: pieces)"
    elif how == "z3c":
        Z["pairs"]["L_QC"]["pass_"] = False
    else:                                                                    # parent 31 is outside C_S and outside every phase
        r_ = [r_ for r_ in L["halves"]["rows"] if r_["parent"] == 31][0]
        r_["state"] = "unread (Z10: pieces)"
    cl = p_.decision_clauses(B, G, Z, L, inv, True, [])
    if miss is None:
        assert cl["E1"]["state"] == "pass", cl["E1"]
    else:
        assert cl["E1"]["state"] == "fail" and any(miss in m_ for m_ in cl["E1"]["missing"]), cl["E1"]
        assert p_.decide(cl)["row"] == "incomplete"


def _r2(p_, R, A, bdir):
    return p_.r2(R["L"], R["Z"], A, bdir=bdir)


R3_CASES = ["delete_boundary", "capture_split", "invented_fate", "host_array_deleted", "dense_map_label", "half_label", "gate_max", "gate_state",
            "obs_label", "regime_arm", "R_state", "boundary_share", "row_fate_unexplained", "fate_unexplained_by_rule"]


def test_R3a_R2_reproduces_the_landed_driver_on_the_toy_with_only_the_registered_corrections(f_run, f_root):
    """§8-2 items 3 and 7: the toy baseline is W4b-2p's landed driver (f194d5e); the corrected driver differs only by §9-3's classes,
    each counted per value."""
    p_ = _p()
    bdir = os.path.join(f_root, "w4b2p", "attempt3")
    r_ = _r2(p_, f_run, f_run["_arrays"], bdir)
    assert r_["state"] == "no unexpected difference", (r_.get("where", [])[:5], r_.get("findings", [])[:3])
    assert set(r_["expected"]) <= set(p_.R2_EXPECTED)
    BA = np.load(os.path.join(bdir, "W4b2p_L_arrays.npz"))
    n_a = sum(int(BA[k_].size) for k_ in BA.files if k_.split("_")[0] == "L" and k_[:4] in ("L_KQ", "L_TQ")
              and any(w_ in k_ for w_ in ("fate", "carry", "label", "share", "regime")))
    assert r_["expected"].get(p_.R2_EXPECTED[0], 0) >= n_a > 0                # (a) counted per value, not per comparison group


@pytest.mark.parametrize("how", R3_CASES)
def test_R3b_R2_finds_each_change_deletion_and_unexplained_fate(f_run, f_root, tmp_path, how):
    """§8-2 item 3 (review D2): each change, in memory or in a copy of the baseline, is found."""
    p_ = _p()
    R = dict(L=copy.deepcopy(f_run["L"]), Z=copy.deepcopy(f_run["Z"]))
    A = {k_: np.array(v_, copy=True) for k_, v_ in f_run["_arrays"].items()}
    bdir = os.path.join(f_root, "w4b2p", "attempt3")
    if how in ("fate_unexplained_by_rule",):
        bdir = str(tmp_path / "baseline")
        shutil.copytree(os.path.join(f_root, "w4b2p", "attempt3"), bdir)

        def g(x):                                                            # a below-floor state where W4b-2f's D is above the floor
            b_ = max(x["comparisons"]["L_HC"]["boundaries"], key=lambda b_: abs(b_["tot"]["D"]))
            assert abs(b_["tot"]["D"]) > 1e3 * 2 / 9 * 1e-3
            b_["fates"]["V"] = "undefined (supply below the floor)"
        _perturb_json(os.path.join(bdir, "W4b2p_L.json"), g)
    elif how == "delete_boundary":
        R["L"]["comparisons"]["L_HC"]["boundaries"].pop(10)
    elif how == "capture_split":
        R["L"]["comparisons"]["L_HC"]["boundaries"][40]["capture_split"]["dCap_L"] += 1.0
    elif how == "invented_fate":
        R["L"]["comparisons"]["L_HC"]["boundaries"][40]["fates"]["V"] = "invented"
    elif how == "host_array_deleted":
        del A["host_Cid_13_W"]
    elif how == "dense_map_label":
        A["dense_map_S_HC"][0, -2] = "invented"                              # the in-chunk label column
    elif how == "half_label":
        r_ = [r_ for r_ in R["L"]["halves"]["rows"] if r_["state"] == "read"][0]
        r_["labels"]["supply"] = "invented"
    elif how == "gate_max":
        R["Z"]["arms"]["Cid"]["gates"]["Z1"]["chunk"] += 1e-12
    elif how == "gate_state":
        R["Z"]["arms"]["Cid"]["z8"]["pass_"] = not R["Z"]["arms"]["Cid"]["z8"]["pass_"]
    elif how == "obs_label":
        it = [x for x in R["L"]["obs"]["S_HC"]["items"] if x.get("label")][0]
        it["label"] = "invented"
    elif how == "regime_arm":
        R["L"]["regime"]["Cid"]["capped_rowchunks"] += 1
    elif how == "R_state":
        R["L"]["R"]["state"] = "invented"
    elif how == "boundary_share":
        b_ = [b_ for b_ in R["L"]["comparisons"]["L_HC"]["boundaries"] if b_["carry"]["V"].get("share") is not None][5]
        b_["carry"]["V"]["share"] += 1e-11
    elif how == "row_fate_unexplained":
        b_ = R["L"]["comparisons"]["L_HC"]["boundaries"][40]
        b_["row_fates"]["V"][3] = "opposed" if b_["row_fates"]["V"][3] == "fed" else "fed"
    r_ = _r2(p_, R, A, bdir)
    assert r_["state"] == "differs" and (r_["n"] > 0 or r_["n_findings"] > 0), (how, r_["state"])


@pytest.mark.parametrize("how,why", [("inflow_20", "entries"), ("book_2d", "contact book wet_in"), ("dom_osum", "finite"), ("dom_src", "finite"),
                                     ("dom_rain", "finite")] +
                         [(f"missing_{q}", f"retained {q} ") for q in ("t", "dt", "inflow", "E_proposal", "accepted", "E")] +
                         [(f"missing_{q}", f"contact book {q} ") for q in ("wet_in", "wet_out", "G", "clip")])
def test_R4a_Z7_and_Z8_fail_closed_on_every_required_field_and_malformed_shape(monkeypatch, tmp_path, f_root, how, why):
    """§8-2 item 4 (review D7): exactly 19 entries, one-dimensional; Z8 over all six domain books; every required field."""
    gate = "z8" if how.startswith("dom_") else "z7"

    def fn(src):
        if how.startswith("dom_"):
            _perturb_npz(os.path.join(src, METERS["Cid"]), lambda z: z[f"c0040_{how}"].__setitem__(0, np.nan))
            return

        def f(r_, x):
            bk = r_["wl"]["books"]
            if how == "inflow_20":
                r_["inflow"] = r_["inflow"] + [0.0]
            elif how == "book_2d":
                bk["wet_in"] = [list(bk["wet_in"])] * NR
            else:
                q = how[len("missing_"):]
                if q in bk:
                    del bk[q]
                else:
                    del r_[q]
        _rec40(src, "Cid", f)
    z = _gate_after(monkeypatch, tmp_path, f_root, fn)
    assert z[gate]["pass_"] is False and z["pass_"] is False and any(why in w_ for w_ in z[gate]["why"]), z[gate]["why"][:3]


@pytest.mark.parametrize("how", ["p1_dt", "p1_t0_nan", "over_total"])
def test_R4b_both_pieces_time_and_duration_and_over_total_are_operative(f_root, how):
    p_ = _p()
    cfg = toy_cfg()
    p_.CONFIG = cfg
    try:
        arms = p_.load(os.path.join(f_root, "w4b2u"), cfg)
        Z = p_.gates(arms, cfg, os.path.join(f_root, "w4b2u"))
        AH, AR = arms["H"], arms["Rh"]
        p0 = [x for x in AR["pieces"] if x["chunk"] == 20 and x["piece"] == 0][0]
        p1 = [x for x in AR["pieces"] if x["chunk"] == 20 and x["piece"] == 1][0]
        if how == "p1_dt":
            p1["dt"] += 1e-6
        elif how == "p1_t0_nan":
            p1["t0"] = float("nan")
        else:
            p0["over_total"] += 1e-9
        r_ = p_.half_books(AH, AR, AR["M46"], 20, cfg, Z["arms"]["H"], Z["arms"]["Rh"])
        assert r_["state"].startswith("unread (Z10") and any("piece" in w_ for w_ in r_["why"]), r_
    finally:
        p_.CONFIG = None


@pytest.mark.parametrize("value,ok", [(True, True), (False, False), (None, False)])
def test_R4c_Z11_requires_the_Coupler_supply_default_None(monkeypatch, tmp_path, f_root, value, ok):
    root = _copy(f_root, tmp_path)
    cfg = toy_cfg()
    cfg["applicability"]["supply_default_none"] = value
    p_, out = _setup(monkeypatch, tmp_path, root, cfg=cfg)
    _run(p_, out, root, upto="Z")
    z = _recs(p_, out)["Z"]["arms"]["Cid"]["z11"]
    assert z["pass_"] is ok, z["why"]
    if not ok:
        assert any("supply" in w_ for w_ in z["why"])


def test_R4d_the_real_applicability_holds_the_Coupler_default():
    p_ = _p()
    if not ARCH:
        pytest.skip("the W4b-2u archive is not on this machine")
    ap = p_.real_config()["applicability"]
    assert ap["supply_default_none"] is True and ap["supply"] is False


def test_R5a_generated_reads_are_exact_paths_per_stage(f_run):
    """§8-2 item 5 (review D13): a nested path with a declared name, and a declared record read by the wrong stage, are refused."""
    p_ = _p()
    out = f_run["_out"]
    B, G = f_run["B"], f_run["G"]

    class Rec:
        seen = set()
    for stage, path in (("S", os.path.join(out, "nested", "W4b2f_L.json")), ("S", os.path.join(out, "nested", "W4b2f_B_tests_junit.xml")),
                        ("Z", os.path.join(out, "W4b2f_L.json"))):
        Rec.seen = {path}
        with pytest.raises(SystemExit):
            p_._check_reads(Rec, B, G, out, stage)
    Rec.seen = {os.path.join(out, "W4b2f_B.json"), os.path.join(out, "W4b2f_G.json")}
    p_._check_reads(Rec, B, G, out, "Z")


@pytest.mark.parametrize("which", ["discovery", "junit", "absent"])
def test_R5b_B_binds_its_discovery_and_JUnit_records(monkeypatch, tmp_path, f_root, which):
    root = _copy(f_root, tmp_path)
    p_, out = _setup(monkeypatch, tmp_path, root)
    if which == "absent":
        bp = os.path.join(out, "W4b2f_B.json")
        B = json.load(open(bp))
        B.pop("produced", None)
        json.dump(B, open(bp, "w"))
    else:
        nm = "W4b2f_B_discovery.json" if which == "discovery" else "W4b2f_B_tests_junit.xml"
        with open(os.path.join(out, nm), "a") as f_:
            f_.write(" ")
    with pytest.raises(SystemExit):
        p_.run_stage("G", out, os.path.join(root, "w4b2u"), log=quiet)
    att = [json.load(open(os.path.join(out, f_))) for f_ in os.listdir(out) if f_.startswith("W4b2f_G_attempt_")]
    assert att and any(("digest" in w_ or "edge" in w_) for w_ in att[0]["why"]), att


EDGE_CASES = [("G", "B"), ("Z", "B"), ("Z", "G"), ("L", "B"), ("L", "G"), ("L", "Z")]


@pytest.mark.parametrize("rec,pred", EDGE_CASES + [("L", "arrays")])
def test_R5c_every_digest_edge_is_required(monkeypatch, tmp_path, f_root, rec, pred):
    root = _copy(f_root, tmp_path)
    p_, out = _setup(monkeypatch, tmp_path, root)
    _run(p_, out, root, upto=rec)
    rp = os.path.join(out, f"{p_.STAGE_JSON[rec]}.json")
    x = json.load(open(rp))
    if pred == "arrays":
        x["arrays"]["sha256"] = None
    else:
        del x["consumed"][p_.STAGE_JSON[pred]]
    json.dump(x, open(rp, "w"))
    nxt = dict(G="Z", Z="L", L="S")[rec]
    if nxt == "S":
        p_.run_stage("S", out, os.path.join(root, "w4b2u"), log=quiet)
        S = _recs(p_, out)["S"]
        assert S["binding"]["pass_"] is False and S["decision"]["row"] == "incomplete", S["binding"]
    else:
        with pytest.raises(SystemExit):
            p_.run_stage(nxt, out, os.path.join(root, "w4b2u"), log=quiet)


def test_R5d_an_unmapped_environment_file_outside_the_prefixes_is_refused_and_each_stage_records_its_versions(monkeypatch, tmp_path, f_run):
    p_ = _p()
    out = f_run["_out"]
    for st in ("G", "Z", "L", "S"):
        rd = f_run[st]["reads"]
        assert isinstance(rd.get("versions"), dict) and isinstance(rd.get("unmapped"), list), (st, rd)
    d = os.path.realpath(str(tmp_path / "envdir"))
    os.makedirs(d)
    f_ = os.path.join(d, "stray.py")
    open(f_, "w").write("x = 1\n")
    real = p_._env_prefixes
    monkeypatch.setattr(p_, "_env_prefixes", lambda: tuple(real()) + (d + os.sep,))

    class Rec:
        seen = {f_}
    with pytest.raises(SystemExit):
        p_._check_reads(Rec, f_run["B"], f_run["G"], out, "Z")


def test_R5e_a_frozen_review_document_binds(monkeypatch, tmp_path, f_root):
    root = _copy(f_root, tmp_path)
    p_, out = _setup(monkeypatch, tmp_path, root)
    (tmp_path / "frozen_docs" / "review.md").write_text("# changed\n")
    with pytest.raises(SystemExit):
        p_.run_stage("G", out, os.path.join(root, "w4b2u"), log=quiet)


def test_R6a_Q4_and_Q6_follow_the_Z_of_their_arms(f_run):
    """§8-2 item 6 (review D6): with H's Z7 failed, Q4's clauses on H's comparisons and every Q6 clause are unscored, not hits."""
    p_ = _p()
    S, L = f_run["S"], f_run["L"]
    Z = copy.deepcopy(f_run["Z"])
    Z["arms"]["H"]["z7"]["pass_"] = False
    cl = {kk: dict(v_) for kk, v_ in S["decision"]["clauses"].items()}
    cl.update(B=dict(state="pass"), G=dict(state="pass"))
    bcl = S["decision"]["clauses"]                                       # W4b-2f's own counts stand in for the baseline's here
    pr = p_.score_q(Z, L, cl, S["decision"], S["R2"], S["contract"], baseline_clauses=bcl)
    for kk in ("E3", "E5", "E6", "E7"):
        assert pr["Q4"]["clauses"][kk] == "unscored", (kk, pr["Q4"]["clauses"])
    assert pr["Q4"]["clauses"]["E8"] != "unscored"                           # L_RC: R_h and C_id only
    assert set(pr["Q6"]["clauses"].values()) == {"unscored"} and pr["Q6"]["state"] == "unscored"


def test_R6b_E4_with_an_evaluated_failure_and_an_unread_half_is_a_miss(f_run):
    p_ = _p()
    S = f_run["S"]
    L = copy.deepcopy(f_run["L"])
    P = p_.populations()
    rows = {r_["parent"]: r_ for r_ in L["halves"]["rows"]}
    for p_i in P["phases"]["FW"]["chunks"]:                                # FW evaluated and failing
        rows[p_i]["labels"]["supply"] = "arrival-led"
    rows[P["phases"]["filling"]["chunks"][0]]["state"] = "unread (Z10: pieces)"
    cl = {kk: dict(v_) for kk, v_ in S["decision"]["clauses"].items()}
    cl["E4"] = dict(cl["E4"], state="fail")
    pr = p_.score_q(f_run["Z"], L, cl, S["decision"], S["R2"], S["contract"], baseline_clauses={})
    assert pr["Q4"]["clauses"]["E4"] == "miss", pr["Q4"]["clauses"]


def test_R6c_a_missing_window_is_scored_unscored_and_Q2_needs_the_baseline(f_run):
    p_ = _p()
    S = f_run["S"]
    L = copy.deepcopy(f_run["L"])
    del L["comparisons"]["L_HC"]["windows"]["W_B"]
    cl = {kk: dict(v_) for kk, v_ in S["decision"]["clauses"].items()}
    pr = p_.score_q(f_run["Z"], L, cl, S["decision"], S["R2"], S["contract"], baseline_clauses={}, baseline_ok=False)
    assert pr["Q6"]["clauses"]["arrival recomposition L_HC W_B"] == "unscored"
    assert pr["Q2"]["state"] == "unscored"


def test_R7a_T_c_matches_an_independent_construction_from_the_toy_meters(f_run, f_root):
    """§8-2 item 7: T_c = the land books + the contact's inward books + the host's inward faces, summed from the toy's meters and
    retained records directly (the share split cancels)."""
    p_ = _p()
    src = os.path.join(f_root, "w4b2u")
    for arm in M_ARM:
        Mt = np.load(os.path.join(src, METERS[arm]))
        recs = {r_["k"]: r_ for r_ in json.load(open(os.path.join(src, arm, "iterates.json")))["records"] if r_.get("retained", True)}
        n = CHUNKS[arm]
        m = n // 80
        cum, tc = 0.0, []
        for k_ in range(n):
            g = lambda q: float(np.asarray(Mt[f"c{k_:04d}_cls_{q}"], float)[:, :NR].sum())           # noqa: E731
            land = g("rain") + g("sx_in") - g("sx_out") + g("sy_in") - g("sy_out") - g("sbnd_out")
            host = g("ii_in") + g("iii_in") + g("iv_in")
            bk = recs[k_]["wl"]["books"]
            cont = float((np.asarray(bk["wet_out"], float) + np.asarray(bk["G"], float))[:NR].sum())
            cum += land + host + cont
            tc.append(cum)
        got = [f_run["L"]["T_c"]["arms"][arm][e_] for e_ in sorted(f_run["L"]["T_c"]["arms"][arm], key=float)]
        want = [tc[p_e * m - 1] for p_e in p_.ENDPOINT_PARENTS]
        assert np.allclose(got, want, rtol=0, atol=1e-12), (arm, got[:3], want[:3])


def test_R7b_the_residual_prefix_is_the_chunk_local_sum_of_the_residual(f_run):
    A = f_run["_arrays"]
    for arm in M_ARM:
        off, st, pf = A[f"m46_{arm}_off"], A[f"m46_{arm}_eps_step"], A[f"m46_{arm}_eps_prefix"]
        for c_ in (0, 13, len(off) - 2):
            s0, s1 = int(off[c_]), int(off[c_ + 1])
            want = np.vstack([np.zeros((1, NR)), np.cumsum(st[s0 - c_:s1 - c_ - 1], axis=0)])
            assert np.array_equal(pf[s0:s1], want), (arm, c_)


def test_R7c_the_common_host_books_continue_across_H_fine_chunk_boundary():
    """§8-2 item 7: synthetic C_id (one chunk per parent) and H (two): C's step ends at 1/4, 1/2, 3/4 and 1 of each parent, H's at 1/4
    and 1/2 of each half. The common interior ends are 1/4, 1/2 and 3/4; at 3/4 (in H's second fine chunk) H's books continue from
    its first."""
    p_ = _p()
    n_p = p_.N_PARENT

    def arm(m, frs):
        t = np.arange(n_p * m + 1, dtype=float) / m
        W = np.zeros((n_p * m + 1, NR))
        Mt = {}
        for k_ in range(n_p * m):
            dtk = 1.0 / m
            ns = len(frs)
            Mt[f"c{k_:04d}_t"] = np.array(frs) * dtk
            Mt[f"c{k_:04d}_dt"] = np.diff(np.concatenate([[0.0], np.array(frs) * dtk]))
            for q in p_.CLASS_KEYS:
                Mt[f"c{k_:04d}_cls_{q}"] = np.ones((ns, NR))
            for q in p_.DOM_KEYS:
                Mt[f"c{k_:04d}_dom_{q}"] = np.ones(ns)
            W[k_ + 1] = W[k_] + ns
        return dict(m=m, t=t, W=W, extras=dict(meter=Mt))
    arms = dict(Cid=arm(1, (0.25, 0.5, 0.75, 1.0)), H=arm(2, (0.5, 1.0)))
    js, hc, ar = p_.host_paths(arms)
    assert hc["n"] == 3 * n_p
    i_ = [i for i, x in enumerate(hc["at"]) if x["p"] == 5 and abs(x["t_d"] - 5.75) < 1e-12][0]
    assert np.all(ar["host_common_rain_C"][i_] == 3.0) and np.all(ar["host_common_rain_H"][i_] == 3.0)
    assert np.all(ar["host_common_rain_d"][i_] == 0.0) and hc["at"][i_]["dW_L"] == 0.0


def test_R7d_an_unread_mapping_state_reaches_E1_and_the_scoring(monkeypatch, tmp_path, f_root):
    """§8-2 item 7 (TI-F2's downstream effect, on the toy): an OBS list that differs in L makes its mapping unread, E1 incomplete and
    Q3 a miss."""
    root = _copy(f_root, tmp_path)
    p_, out = _setup(monkeypatch, tmp_path, root)
    _run(p_, out, root, upto="Z")

    def fewer(src):
        ob = obs_fixture(src)
        ob["C"]["S_HC"]["exceed"] = [x for x in ob["C"]["S_HC"]["exceed"] if x["part"] == "dense"] + \
                                    [x for x in ob["C"]["S_HC"]["exceed"] if x["part"] == "obs"][1:]
        return ob
    monkeypatch.setattr(p_, "OBS_FN", fewer)
    p_.run_stage("L", out, os.path.join(root, "w4b2u"), log=quiet)
    monkeypatch.setattr(p_, "OBS_FN", obs_fixture)
    p_.run_stage("S", out, os.path.join(root, "w4b2u"), log=quiet)
    S = _recs(p_, out)["S"]
    assert S["decision"]["row"] == "incomplete" and any("O10" in m_ for m_ in S["decision"]["missing"]), S["decision"]["missing"][:3]
    assert S["predictions"]["Q3"]["state"] == "miss"


def test_R7e_an_unread_pathway_makes_E1_incomplete(monkeypatch, tmp_path, f_root):
    root = _copy(f_root, tmp_path)
    p_, out = _upto_L(monkeypatch, tmp_path, root)
    monkeypatch.setattr(p_, "pathway_table", lambda L: (_ for _ in ()).throw(KeyError("a toy failure")))
    p_.run_stage("S", out, os.path.join(root, "w4b2u"), log=quiet)
    S = _recs(p_, out)["S"]
    assert S["decision"]["row"] == "incomplete" and any("pathway" in m_ for m_ in S["decision"]["missing"]), S["decision"]["missing"][:3]


def test_R8_the_units_of_sh_max_and_the_new_fields():
    p_ = _p()
    assert p_.unit_of("arms.Cid.z4.sh_max") == "m3" and p_.unit_of("arms.Cid.z4.tol.sh_max") == "m3"
    assert p_.unit_of("comparisons.L_HC.recomposition.tol") == "m3" and p_.unit_of("halves.tol.t") == "d"
    assert p_.unit_of("cost.hashed_bytes") == "bytes" and p_.unit_of("reads.n_generated") == "count"


def test_R9_B_records_its_cost_and_L_stamps_its_end_after_its_arrays(monkeypatch, tmp_path, f_root, f_run):
    p_ = _p()
    assert "bytes_read_scope" in f_run["L"]["cost"] and "bytes_read_scope" in f_run["G"]["cost"]
    root = _copy(f_root, tmp_path)
    monkeypatch.setattr(p_, "CONFIG", toy_cfg())
    monkeypatch.setattr(p_, "OBS_FN", obs_fixture)
    monkeypatch.setattr(p_, "ROOT", root)
    out = str(tmp_path / "b")
    os.makedirs(out)
    clos = tmp_path / "closure.py"
    clos.write_text("# toy\n")
    with p_.recording() as rec:
        disc = p_.discover(os.path.join(root, "w4b2u"))
        B = p_.make_B_record(out, dict(all_pass=True, counts=dict(passed=1, failed=0, skipped=0)), [str(clos)], disc, log=quiet,
                             closure_check=dict(pass_=True, changed=[], dirty=[]), rec_=rec, t0=0.0)
    assert B["cost"]["wall_s"] > 0 and "bytes_read_scope" in B["cost"]
    root2 = _copy(f_root, tmp_path, "root2")
    p2, out2 = _setup(monkeypatch, tmp_path / "s2", root2)
    _run(p2, out2, root2, upto="Z")
    order = []
    real_savez, real_now = p2.np.savez, p2._now
    monkeypatch.setattr(p2.np, "savez", lambda *a, **k: (order.append("arrays"), real_savez(*a, **k))[1])
    monkeypatch.setattr(p2, "_now", lambda: (order.append("now"), real_now())[1])
    p2.run_stage("L", out2, os.path.join(root2, "w4b2u"), log=quiet)
    assert "arrays" in order and order[-1] == "now" and order.index("arrays") < len(order) - 1



# ==== attempt 3 (prereg §8-3): the generic checks, tests first ============================================================================
CONDUCT = {"provenance", "start", "end", "power", "cost", "reads", "units", "consumed", "arrays", "arrays_schema", "stage", "package",
           "attempt", "outcome", "prereg"}


def _norm_json(x):
    return json.loads(json.dumps(x, default=lambda o: o.item() if hasattr(o, "item") else str(o)))


def _leaves(x, path=()):
    """Every scalar leaf of a record (dict keys and list indices), as path tuples."""
    if isinstance(x, dict):
        for kk, v_ in x.items():
            yield from _leaves(v_, path + (kk,))
    elif isinstance(x, list):
        for i_, v_ in enumerate(x):
            yield from _leaves(v_, path + (i_,))
    else:
        yield path


def _get(x, path):
    for k_ in path:
        x = x[k_]
    return x


def _set(x, path, v_):
    for k_ in path[:-1]:
        x = x[k_]
    x[path[-1]] = v_


def _bump(v_):
    if isinstance(v_, bool):
        return not v_
    if isinstance(v_, (int, float)):
        return v_ + 1 if isinstance(v_, int) else (v_ * 1.5 + 1e-6 if v_ == v_ else 0.0)
    if v_ is None:
        return "invented"
    return str(v_) + " (changed)"


L_SECTIONS = ["comparisons", "halves", "obs", "dense_map", "host_paths", "host_common", "regime", "R", "T_c", "residual", "depth",
              "rc_dense_max_L", "unavailable"]


def _pick(L, section, k=0):
    paths = [p_ for p_ in _leaves(L[section], (section,))]
    assert paths, section
    return paths[(len(paths) * (2 * k + 1)) // 4 % len(paths)]


@pytest.mark.parametrize("section", L_SECTIONS)
def test_A1_E1_finds_a_changed_leaf_in_every_section_of_L(f_run, f_root, section):
    """§8-3 item 1: any leaf of L's record that differs from S's recomputation makes the contract incomplete, named by its path."""
    p_ = _p()
    ca = _cargs(f_root, f_run)
    L, Z, car = copy.deepcopy(f_run["L"]), f_run["Z"], f_run["S"]["carried"]
    A = {k_: np.array(v_, copy=True) for k_, v_ in f_run["_arrays"].items()}
    assert _contract(p_, copy.deepcopy(L), Z, car, A, ca)["complete"] is True
    for k in (0, 1):
        L2 = copy.deepcopy(L)
        path = _pick(L2, section, k)
        _set(L2, path, _bump(_get(L2, path)))
        r_ = _contract(p_, L2, Z, car, A, ca)
        assert r_["complete"] is False and any("recomputation" in m_ for m_ in r_["missing"]), (section, path, r_["missing"][:3])


ARRAY_FAMILIES = ["L_HC_dV", "L_HC_rows_e", "L_HC_share_Ex", "L_HC_fate_V", "L_HC_rows_label", "L_KQ_D", "m46_Q_Ex", "m46_H_t",
                  "host_Cid_13_drain", "host_common_W_C", "regime_Cid_canon", "dense_map_S_HC"]


@pytest.mark.parametrize("key", ARRAY_FAMILIES)
def test_A2_E1_finds_a_changed_element_in_every_array_family(f_run, f_root, key):
    p_ = _p()
    ca = _cargs(f_root, f_run)
    A = {k_: np.array(v_, copy=True) for k_, v_ in f_run["_arrays"].items()}
    a_ = A[key]
    i_ = tuple(s_ // 2 for s_ in a_.shape)
    if a_.dtype.kind in "US":
        a_[i_] = "changed"
    elif a_.dtype.kind == "b":
        a_[i_] = not a_[i_]
    else:
        a_[i_] = a_[i_] + (1 if a_.dtype.kind in "iu" else 1e-9)
    r_ = _contract(p_, copy.deepcopy(f_run["L"]), f_run["Z"], f_run["S"]["carried"], A, ca)
    assert r_["complete"] is False and any(key in m_ for m_ in r_["missing"]), (key, r_["missing"][:3])


@pytest.mark.parametrize("how", ["boundary_row_fate", "z6_stored_max", "R_contents", "R2_none", "offsets_float", "duplicate_boundary"])
def test_A3_E1_rejects_the_review_cases_of_attempt_2(f_run, f_root, how):
    """§8-3 item 1 (attempt-2 review §12.2 item 1)."""
    p_ = _p()
    ca = _cargs(f_root, f_run)
    L, Z, car = copy.deepcopy(f_run["L"]), f_run["Z"], f_run["S"]["carried"]
    A = {k_: np.array(v_, copy=True) for k_, v_ in f_run["_arrays"].items()}
    if how == "boundary_row_fate":
        b_ = L["comparisons"]["L_QH"]["boundaries"][40]
        b_["row_fates"]["V"][5] = "fed" if b_["row_fates"]["V"][5] != "fed" else "opposed"
    elif how == "z6_stored_max":
        L["comparisons"]["L_HC"]["recomposition"]["V_m3"] = 1.0
    elif how == "R_contents":
        L["R"]["by_comparison"] = {}
    elif how == "R2_none":
        ca["R2"] = {k_: None for k_ in ("state", "n", "by_comparison", "by_family", "findings", "n_findings", "expected")}
    elif how == "offsets_float":
        A["m46_Cid_off"] = A["m46_Cid_off"].astype(float) + 0.5
    else:
        L["comparisons"]["L_HC"]["boundaries"].append(copy.deepcopy(L["comparisons"]["L_HC"]["boundaries"][10]))
    r_ = _contract(p_, L, Z, car, A, ca)
    assert r_["complete"] is False, (how, r_["missing"][:3])


def _r2_of(p_, L, Z, A, bdir):
    return p_.r2(L, Z, A, bdir=bdir)


R2_SECTIONS = ["comparisons", "halves", "obs", "dense_map", "host_paths", "regime", "R", "residual", "depth", "rc_dense_max_L"]
# W4b-2p's L wrote these; host_common and T_c are new in W4b-2f (class (f)); "unavailable" is explanatory text (§8-3 clarified)


@pytest.mark.parametrize("section", R2_SECTIONS)
def test_A4_R2_finds_a_changed_leaf_in_every_section_of_L(f_run, f_root, section):
    """§8-3 item 2: a changed leaf of L's record, in every section that both records hold, is an unexpected difference (or a finding)."""
    p_ = _p()
    bdir = os.path.join(f_root, "w4b2p", "attempt3")
    L = copy.deepcopy(f_run["L"])
    BL = json.load(open(os.path.join(bdir, "W4b2p_L.json")))
    assert section in BL
    path = None
    for k in range(4):                                                     # a leaf that the baseline also holds, with a value
        cand = _pick(L, section, k % 2 if k < 2 else k)
        try:
            _get(BL, cand)
            path = cand
            break
        except (KeyError, IndexError, TypeError):
            continue
    assert path is not None, section
    _set(L, path, _bump(_get(L, path)))
    r_ = _r2_of(p_, L, f_run["Z"], f_run["_arrays"], bdir)
    assert r_["state"] == "differs" and (r_["n"] >= 1 or r_["n_findings"] >= 1), (section, path)


@pytest.mark.parametrize("key", ["L_HC_dV", "L_HC_rows_e", "L_HC_carry_V", "L_KQ_D", "host_Cid_13_drain", "dense_map_S_HC"])
def test_A5_R2_finds_a_changed_element_in_every_shared_array_family(f_run, f_root, key):
    p_ = _p()
    bdir = os.path.join(f_root, "w4b2p", "attempt3")
    A = {k_: np.array(v_, copy=True) for k_, v_ in f_run["_arrays"].items()}
    a_ = A[key]
    i_ = tuple(s_ // 2 for s_ in a_.shape)
    if a_.dtype.kind in "US":
        a_[i_] = "changed"
    else:
        a_[i_] = a_[i_] + 1e-6
    r_ = _r2_of(p_, f_run["L"], f_run["Z"], A, bdir)
    assert r_["state"] == "differs" and r_["n"] >= 1, key


@pytest.mark.parametrize("how", ["z_gate_max", "z_pair", "window_extremum", "window_increment", "window_entry", "half_dX", "half_state",
                                 "duplicate_boundary", "two_rows"])
def test_A6_R2_finds_the_review_cases_of_attempt_2(f_run, f_root, how):
    p_ = _p()
    bdir = os.path.join(f_root, "w4b2p", "attempt3")
    L, Z = copy.deepcopy(f_run["L"]), copy.deepcopy(f_run["Z"])
    A = {k_: np.array(v_, copy=True) for k_, v_ in f_run["_arrays"].items()}
    w_ = L["comparisons"]["L_HC"].get("windows_parent", {}).get("W_A") or L["comparisons"]["L_HC"]["windows"]["W_A"]
    if how == "z_gate_max":
        Z["arms"]["Cid"]["z7"]["exchange_m3"] += 1e-12
    elif how == "z_pair":
        Z["pairs"]["L_HC"]["rain"] += 1e-12
    elif how == "window_extremum":
        kk = next(iter(w_["extrema"]))
        x = w_["extrema"][kk]
        if "max" in x:
            x["max"] += 1000.0
        else:
            x["cumulative"]["value_L"] += 1000.0
    elif how == "window_increment":
        inc = w_.get("increment") or w_.get("increments")
        kk = next(k_ for k_, v_ in inc.items() if isinstance(v_, (int, float)) or isinstance(v_, list))
        if isinstance(inc[kk], list):
            inc[kk][0] = inc[kk][0] + 1000.0
        else:
            inc[kk] += 1000.0
    elif how == "window_entry":
        del w_["entry"]
    elif how == "half_dX":
        r_ = [r_ for r_ in L["halves"]["rows"] if r_["state"] == "read"][0]
        r_["dX_L"]["R_L"] += 1.0
    elif how == "half_state":
        r_ = [r_ for r_ in L["halves"]["rows"] if r_["state"] == "read"][0]
        r_["state"] = "unread (Z10: pieces)"
    elif how == "duplicate_boundary":
        L["comparisons"]["L_HC"]["boundaries"].append(copy.deepcopy(L["comparisons"]["L_HC"]["boundaries"][10]))
    else:
        A["L_HC_rows_dV"][100, 2] += 1e-6
        A["L_HC_rows_dV"][100, 5] += 1e-6
    r_ = _r2_of(p_, L, Z, A, bdir)
    assert r_["state"] == "differs", how
    if how == "two_rows":
        assert r_["n"] >= 2
    if how == "duplicate_boundary":
        assert any("duplicate" in f_["why"] for f_ in r_["findings"])


def test_A7_R2_checks_the_expected_classes_against_the_values(f_run, f_root, tmp_path):
    """§8-3 item 2: (b) only where the registered rule gives W4b-2f's state from its own values; (c) only where the share is dQ / D."""
    p_ = _p()
    bdir = os.path.join(f_root, "w4b2p", "attempt3")
    base = _r2_of(p_, f_run["L"], f_run["Z"], f_run["_arrays"], bdir)
    assert base["state"] == "no unexpected difference", (base["where"][:3], base["findings"][:3])
    # (b): a state at D = 0 that the rule does not give
    L = copy.deepcopy(f_run["L"])
    b_ = [b_ for b_ in L["comparisons"]["L_QC"]["boundaries"] if b_["fates"]["V"] == "undefined (no supply difference)"][0]
    b_["fates"]["V"] = "fed"
    assert _r2_of(p_, L, f_run["Z"], f_run["_arrays"], bdir)["state"] == "differs"
    # (b): a dense row fate with 0 < |D| < the floor, flipped against its sign
    BA = np.load(os.path.join(bdir, "W4b2p_L_arrays.npz"))
    A = {k_: np.array(v_, copy=True) for k_, v_ in f_run["_arrays"].items()}
    ix = np.argwhere((BA["L_HC_rows_fate_V"] == "undefined (supply below the floor)") & np.isin(A["L_HC_rows_fate_V"], ["fed", "opposed"]))
    assert ix.size, "the toy has (b) rows"
    i_, r_ = ix[0]
    A["L_HC_rows_fate_V"][i_, r_] = "opposed" if A["L_HC_rows_fate_V"][i_, r_] == "fed" else "fed"
    assert _r2_of(p_, f_run["L"], f_run["Z"], A, bdir)["state"] == "differs"
    # (c): W4b-2p wrote no share arrays, and its boundary shares are absent only where D = 0, so (c) is built here: one L_HC boundary
    # with D = 0.1 L and dV = 0.05 L in both records, W4b-2f's share 0.5 = dV / D and W4b-2p's none; then W4b-2f's share made infinite
    bd2 = str(tmp_path / "bl")
    shutil.copytree(bdir, bd2)
    L3 = copy.deepcopy(f_run["L"])
    b3 = [b_ for b_ in L3["comparisons"]["L_HC"]["boundaries"] if b_["p"] == 40][0]
    b3["tot"]["D"], b3["tot"]["dV"], b3["carry"]["V"]["share"] = 0.1, 0.05, 0.5

    def g(x):
        bt = [b_ for b_ in x["comparisons"]["L_HC"]["boundaries"] if b_["p"] == 40][0]
        bt["tot"]["D"], bt["tot"]["dV"], bt["carry"]["V"]["share"] = 0.1, 0.05, None
    _perturb_json(os.path.join(bd2, "W4b2p_L.json"), g)
    ok = _r2_of(p_, L3, f_run["Z"], f_run["_arrays"], bd2)
    assert ok["state"] == "no unexpected difference" and ok["expected"].get(p_.R2_EXPECTED[2], 0) >= 1, (ok["where"][:3], ok["findings"][:3])
    b3["carry"]["V"]["share"] = float("inf")
    assert _r2_of(p_, L3, f_run["Z"], f_run["_arrays"], bd2)["state"] == "differs"


def test_A8_S_holds_the_arrays_edge_and_complete_unmapped_lists(f_run):
    p_ = _p()
    S = f_run["S"]
    assert S["consumed"].get(p_.ARRAYS) == f_run["L"]["arrays"]["sha256"]
    for st in ("G", "Z", "L", "S"):
        rd = f_run[st]["reads"]
        assert len(rd["unmapped"]) == rd["n_unmapped"], st


def test_A9_a_nonzero_residual_has_its_prefix(monkeypatch, tmp_path, f_root):
    """§8-3 item 4: an interior M43 sample of C_id moved by δ = 1e-13 m3 on row 3 gives a prefix of δ at that sample (the routing's
    response is below 1e-15 m3) and none after the next substep; Z7 still holds."""
    root = _copy(f_root, tmp_path)
    src = os.path.join(root, "w4b2u")
    k_, s_, r_, d_ = 30, 7, 3, 1e-13

    def f(z):
        off = np.asarray(z["m43_off"], np.int64)
        V = np.array(z["m43_V"], float)
        V[int(off[k_]) + s_, r_] += d_
        z["m43_V"] = V
    _perturb_npz(os.path.join(src, "Cid", "coupled.npz"), f)
    _supplement(src)
    p_, out = _setup(monkeypatch, tmp_path, root)
    _run(p_, out, root, upto="L")
    A = np.load(os.path.join(out, p_.ARRAYS))
    off = A["m46_Cid_off"]
    pf = A["m46_Cid_eps_prefix"]
    i_ = int(off[k_]) + s_
    assert abs(pf[i_, r_] - d_) <= 1e-15 and abs(pf[i_ + 1, r_]) <= 1e-15, (pf[i_, r_], pf[i_ + 1, r_])
    assert _recs(p_, out)["Z"]["arms"]["Cid"]["z7"]["pass_"] is True


@pytest.mark.parametrize("q", ["t", "dt", "inflow", "E_proposal", "accepted", "E", "wet_in", "wet_out", "G", "clip"])
def test_A10_a_nonfinite_value_of_each_required_retained_field_fails_Z7(monkeypatch, tmp_path, f_root, q):
    def fn(src):
        def f(r_, x):
            bk = r_["wl"]["books"]
            if q in ("t", "dt"):
                r_[q] = float("nan")
            elif q in bk:
                bk[q] = [float("nan")] + list(bk[q])[1:]
            else:
                r_[q] = [float("nan")] + list(r_[q])[1:]
        _rec40(src, "Cid", f)
    z = _gate_after(monkeypatch, tmp_path, f_root, fn)
    assert z["z7"]["pass_"] is False and any(q in w_ for w_ in z["z7"]["why"]), z["z7"]["why"][:3]


# ==== attempt 4 (prereg §8-4): R2's arrays, identities, tolerances and aggregates; the chain audit; tests first =====================
@pytest.mark.parametrize("how", ["keys_deleted", "keys_float", "common_duplicate", "obs_d", "obs_b", "depth_mm_d", "agg_nan", "agg_text",
                                 "agg_changed", "common_value"])
def test_B1_R2_finds_each_case_of_the_attempt_3_review(f_run, f_root, how):
    """§8-4 items 1-2: R2 compares the key arrays, matches the common host step ends by (p, t_d), compares the OBS items' d and b and
    every mm value exactly, and grants an aggregate of fate states only as a finite number equal to W4b-2f's own count."""
    p_ = _p()
    bdir = os.path.join(f_root, "w4b2p", "attempt3")
    L = copy.deepcopy(f_run["L"])
    A = {k_: np.array(v_, copy=True) for k_, v_ in f_run["_arrays"].items()}
    if how == "keys_deleted":
        del A["L_RC_keys"]
    elif how == "keys_float":
        A["L_HC_keys"] = A["L_HC_keys"].astype(float) + 0.5
    elif how == "common_duplicate":
        L["host_common"]["at"].append(copy.deepcopy(L["host_common"]["at"][0]))
    elif how in ("obs_d", "obs_b"):
        it = [x for x in L["obs"]["S_HC"]["items"] if x.get("d_unit") == "m3"][0]
        it["d" if how == "obs_d" else "b"] += 5e-13
    elif how == "depth_mm_d":
        it = [x for x in L["obs"]["S_HC"]["items"] if x.get("d_unit") == "mm"][0]
        it["d"] += 5e-13
    elif how == "agg_nan":
        L["dense_map"]["S_HC"]["by_fate"]["undefined (no supply difference)"] = float("nan")
    elif how == "agg_text":
        L["dense_map"]["S_HC"]["by_fate"]["undefined (no supply difference)"] = "many"
    elif how == "agg_changed":
        L["dense_map"]["S_HC"]["by_fate"]["fed"] += 1
    else:
        L["host_common"]["at"][0]["dW_L"] += 1.0
    r_ = p_.r2(L, f_run["Z"], A, bdir=bdir)
    assert r_["state"] == "differs" and (r_["n"] >= 1 or r_["n_findings"] >= 1), (how, r_["state"])
    if how == "common_duplicate":
        assert any("duplicate" in f_["why"] for f_ in r_["findings"])


EDGES_ALL = [("B", "B_discovery"), ("B", "B_junit"), ("G", "B"), ("Z", "B"), ("Z", "G"), ("L", "B"), ("L", "G"), ("L", "Z"), ("L", "arrays"),
             ("S", "B"), ("S", "G"), ("S", "Z"), ("S", "L"), ("S", "arrays")]


@pytest.mark.parametrize("rec,pred", EDGES_ALL)
@pytest.mark.parametrize("how", ["deleted", "changed"])
def test_B2_the_chain_audit_finds_every_deleted_or_changed_edge(f_run, tmp_path, rec, pred, how):
    """§8-4 item 3: audit_chain checks every digest edge of the package's records, S's five included."""
    p_ = _p()
    out = str(tmp_path / "out")
    shutil.copytree(f_run["_out"], out)
    assert p_.audit_chain(out) == [], p_.audit_chain(out)[:3]
    rp = os.path.join(out, f"{p_.STAGE_JSON[rec]}.json")
    x = json.load(open(rp))
    if rec == "B":
        holder, key = x["produced"], p_.GEN_FILES[pred]
    elif rec == "L" and pred == "arrays":
        holder, key = x["arrays"], "sha256"
    else:
        holder, key = x["consumed"], (p_.ARRAYS if pred == "arrays" else p_.STAGE_JSON[pred])
    if how == "deleted":
        del holder[key]
    else:
        holder[key] = "0" * 64
    json.dump(x, open(rp, "w"))
    pr = p_.audit_chain(out)
    assert pr and any(rec in m_ or p_.STAGE_JSON[rec] in m_ for m_ in pr), (rec, pred, how, pr[:3])
