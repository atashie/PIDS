"""Tag-scheme tests for run_feature_sweep.tag_for -- the driver-side mirror of the deck's tag.

The driver MUST replicate the deck's output tag exactly (a mismatch = runs silently re-execute or
mis-associate npzs; this bit us once with the tol suffix). These tests pin (a) the committed default
tags byte-identical (regression), and (b) the E1/E2 probe suffixes: _ks<val> (non-default PF_FEAT_KS),
_pc<name> (non-default PF_PRECOND), _eta<choice> (non-default PF_ETA).

Suffix order (deck + driver, single source of truth for humans):
    clay_{feat_w<w>[_sb<n>][_ks<ks>]|base}[_nogw][_tol<tol>][_zg<g>][_pc<pc>][_eta<eta>]_g<NX>x<NY>x<NZ>

Run (WSL): /root/miniforge3/envs/pids-fem/bin/python -m pytest test_sweep_tags.py -q
"""
import run_feature_sweep as rs

G = (48, 20, 16)


def test_committed_default_tags_unchanged():
    # regression: these exact strings name the BANKED v1 npzs -- must never move
    assert rs.tag_for({"PF_FEATURE": "0", "PF_NOGW": "1"}, G) == "clay_base_nogw_g48x20x16"
    assert rs.tag_for({"PF_TRENCH_W": "0.30", "PF_NOGW": "1"}, (96, 40, 16)) == "clay_feat_w0.3_nogw_g96x40x16"
    assert (rs.tag_for({"PF_TRENCH_W": "0.15", "PF_NOGW": "1", "PF_TOL": "1e-5"}, G)
            == "clay_feat_w0.15_nogw_tol1e-5_g48x20x16")
    assert (rs.tag_for({"PF_TRENCH_W": "0.30", "PF_NOGW": "1", "PF_ZGROWTH": "1.15", "PF_SUBSTEPS": "20"}, G)
            == "clay_feat_w0.3_nogw_zg1.15_g48x20x16")
    assert (rs.tag_for({"PF_TRENCH_W": "0.30", "PF_TRENCH_SETBACK": "2"}, G)
            == "clay_feat_w0.3_sb2_g48x20x16")


def test_feat_ks_suffix_when_nondefault():
    env = {"PF_TRENCH_W": "0.30", "PF_NOGW": "1", "PF_FEAT_KS": "86.4"}
    assert rs.tag_for(env, G) == "clay_feat_w0.3_ks86.4_nogw_g48x20x16"


def test_feat_ks_default_is_unsuffixed():
    env = {"PF_TRENCH_W": "0.30", "PF_NOGW": "1", "PF_FEAT_KS": "864"}
    assert rs.tag_for(env, G) == "clay_feat_w0.3_nogw_g48x20x16"


def test_precond_suffix_feature_and_baseline():
    env = {"PF_TRENCH_W": "0.30", "PF_NOGW": "1", "PF_PRECOND": "SMG"}
    assert rs.tag_for(env, G) == "clay_feat_w0.3_nogw_pcSMG_g48x20x16"
    envb = {"PF_FEATURE": "0", "PF_NOGW": "1", "PF_PRECOND": "SMG"}
    assert rs.tag_for(envb, G) == "clay_base_nogw_pcSMG_g48x20x16"


def test_eta_suffix():
    env = {"PF_TRENCH_W": "0.15", "PF_NOGW": "1", "PF_ETA": "Walker2"}
    assert rs.tag_for(env, G) == "clay_feat_w0.15_nogw_etaWalker2_g48x20x16"


def test_combined_suffix_order():
    env = {"PF_TRENCH_W": "0.30", "PF_NOGW": "1", "PF_FEAT_KS": "8640", "PF_TOL": "1e-5",
           "PF_ZGROWTH": "1.15", "PF_PRECOND": "SMG", "PF_ETA": "Walker2"}
    assert (rs.tag_for(env, G)
            == "clay_feat_w0.3_ks8640_nogw_tol1e-5_zg1.15_pcSMG_etaWalker2_g48x20x16")
