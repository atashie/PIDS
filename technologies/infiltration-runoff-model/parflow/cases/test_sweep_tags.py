"""Tag-scheme tests for run_feature_sweep.tag_for -- the driver-side mirror of the deck's tag.

The driver MUST replicate the deck's output tag exactly (a mismatch = runs silently re-execute or
mis-associate npzs; this bit us once with the tol suffix). These tests pin (a) the committed default
tags byte-identical (regression), and (b) the E1/E2 probe suffixes: _ks<val> (non-default PF_FEAT_KS),
_pc<name> (non-default PF_PRECOND), _eta<choice> (non-default PF_ETA).

Suffix order (deck + driver, single source of truth for humans):
    <soil>_{feat_w<w>[_sb<n>][_ks<ks>]|base}[_nogw][_pad[_pl<len>][_bs<sy>][_ps<sy>][_gapr]]
        [_sd<dur>][_rr<rate>][_tol<tol>][_zg<g>][_pc<pc>][_eta<eta>]_g<NX>x<NY>x<NZ>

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


# ---- A0 conveyance construction (PF_OUTLET_PAD / PF_STORM_DUR; spike doc §2) -------------------
# suffix order: ..._{feat|base}[..._nogw][_pad[_pl<len>][_bs<sy>][_gapr]][_sd<dur>][_tol]...
GPAD = (48, 24, 16)     # pad mode extends NY 20 -> 24 (w_total 4.8 at DY=0.2)


def test_pad_suffix_and_storm_dur():
    env = {"PF_TRENCH_W": "0.30", "PF_TRENCH_SETBACK": "1", "PF_OUTLET_PAD": "1",
           "PF_STORM_DUR": "0.6"}
    assert rs.tag_for(env, GPAD) == "clay_feat_w0.3_sb1_pad_sd0.6_g48x24x16"


def test_pad_baseline():
    env = {"PF_FEATURE": "0", "PF_OUTLET_PAD": "1", "PF_STORM_DUR": "0.6"}
    assert rs.tag_for(env, GPAD) == "clay_base_pad_sd0.6_g48x24x16"


def test_pad_geometry_variant_suffixes():
    env = {"PF_TRENCH_W": "0.30", "PF_TRENCH_SETBACK": "3", "PF_OUTLET_PAD": "1",
           "PF_PAD_LEN": "1.2", "PF_BERM_SY": "0.10", "PF_GAP_SIDE": "right",
           "PF_STORM_DUR": "0.6"}
    assert (rs.tag_for(env, (48, 27, 16))
            == "clay_feat_w0.3_sb3_pad_pl1.2_bs0.1_gapr_sd0.6_g48x27x16")


def test_storm_dur_default_is_unsuffixed():
    env = {"PF_TRENCH_W": "0.30", "PF_NOGW": "1", "PF_STORM_DUR": "0.30"}
    assert rs.tag_for(env, G) == "clay_feat_w0.3_nogw_g48x20x16"


def test_pad_sy_variant_suffix():
    env = {"PF_TRENCH_W": "0.30", "PF_TRENCH_SETBACK": "1", "PF_OUTLET_PAD": "1",
           "PF_PAD_SY": "0.10", "PF_STORM_DUR": "0.6"}
    assert rs.tag_for(env, GPAD) == "clay_feat_w0.3_sb1_pad_ps0.1_sd0.6_g48x24x16"


# ---- B0 classifier plumbing (roadmap §B0; storms vary rate AND duration; loam soil) -----------
def test_rain_rate_suffix_and_soil_prefix():
    # clay short-intense: 1.0 m/d x 0.15 d
    env = {"PF_TRENCH_W": "0.30", "PF_NOGW": "1", "PF_RAIN_RATE": "1.0", "PF_STORM_DUR": "0.15"}
    assert rs.tag_for(env, G) == "clay_feat_w0.3_nogw_sd0.15_rr1_g48x20x16"
    # loam long-gentle: 0.125 m/d x 1.2 d (the loam prefix comes from PF_SCENARIOS)
    envl = {"PF_FEATURE": "0", "PF_NOGW": "1", "PF_SCENARIOS": "loam",
            "PF_RAIN_RATE": "0.125", "PF_STORM_DUR": "1.2"}
    assert rs.tag_for(envl, G) == "loam_base_nogw_sd1.2_rr0.125_g48x20x16"


def test_rain_rate_default_is_unsuffixed():
    env = {"PF_TRENCH_W": "0.30", "PF_NOGW": "1", "PF_RAIN_RATE": "0.5"}
    assert rs.tag_for(env, G) == "clay_feat_w0.3_nogw_g48x20x16"


def test_two_storm_suffix():
    # B1 boundary (v): the registered sequence (0.30 storm + 0.20 gap + 0.30 storm + 0.30 rec)
    env = {"PF_TRENCH_W": "0.30", "PF_NOGW": "1", "PF_TWO_STORM": "1"}
    assert rs.tag_for(env, G) == "clay_feat_w0.3_nogw_2storm_g48x20x16"
    envb = {"PF_FEATURE": "0", "PF_NOGW": "1", "PF_TWO_STORM": "1"}
    assert rs.tag_for(envb, G) == "clay_base_nogw_2storm_g48x20x16"


# ---- FO spike (2026-07-07 registration: shallow trench + free-flow toe outlet) -----------------
def test_fo_spike_registered_tags():
    expect = {
        "fo1": "clay_feat_w0.3_td0.3_fo_sd0.6_g48x20x16",
        "fo2": "clay_feat_w0.3_td0.3_fo_sy0_g48x20x16",          # sd 0.3 default; dead-flat valley
        "fo3": "clay_base_fo_sd0.6_g48x20x16",
        "fo4": "clay_feat_w0.3_td0.3_foc_sd0.6_g48x20x16",       # same construction, face CLOSED
        "fo5": "clay_feat_w0.3_ks86.4_td0.3_fo_sd0.6_g48x20x16",
    }
    specs = {s["label"]: s for s in rs.FO_MATRIX}
    assert set(specs) == set(expect)
    for label, tag in expect.items():
        assert rs.tag_for(specs[label]["env"], specs[label]["grid"]) == tag, label


def test_fo_toe_drop_registered_tags():
    # FO follow-up (spike doc §7): the outfall toe drop -- true free drainage at the channel end
    expect = {
        "fo6": "clay_feat_w0.3_td0.3_fo_toe0.35_sd0.6_g48x20x16",
        "fo7": "clay_feat_w0.3_td0.3_fo_sy0_toe0.35_g48x20x16",     # THE ungraded-pipe test
        "fo8": "clay_base_fo_toe0.35_sd0.6_g48x20x16",
        "fo9": "clay_feat_w0.3_sb1_td0.3_fo_toe0.35_sd0.6_g48x20x16",  # unconnected control
        "fo6b": "clay_feat_w0.3_td0.3_fo_toe0.35_tr2_sd0.6_g48x20x16",  # 2-row drop sensitivity
    }
    specs = {s["label"]: s for s in rs.FO_TOE_MATRIX}
    assert set(specs) == set(expect)
    for label, tag in expect.items():
        assert rs.tag_for(specs[label]["env"], specs[label]["grid"]) == tag, label


def test_fo_soil_storm_registered_tags():
    # free-drainage soil/storm battery (doc 2026-07-08): 2 soils x 3 storms + a loam baseline
    expect = {
        "ss_clay_burst": "clay_feat_w0.3_td0.3_fo_toe0.35_sd0.15_rr2_g48x20x16",
        "ss_clay_long":  "clay_feat_w0.3_td0.3_fo_toe0.35_sd1.2_g48x20x16",
        "ss_loam_ref":   "loam_feat_w0.3_td0.3_fo_toe0.35_sd0.6_g48x20x16",
        "ss_loam_burst": "loam_feat_w0.3_td0.3_fo_toe0.35_sd0.15_rr2_g48x20x16",
        "ss_loam_long":  "loam_feat_w0.3_td0.3_fo_toe0.35_sd1.2_g48x20x16",
        "ss_loam_base":  "loam_base_fo_toe0.35_sd0.6_g48x20x16",
        # SMG rung (banked loam_long cell) + answer-invariance anchor specs (Codex review)
        "ss_loam_long_smg": "loam_feat_w0.3_td0.3_fo_toe0.35_sd1.2_pcSMG_g48x20x16",
        "ss_clay_long_smg": "clay_feat_w0.3_td0.3_fo_toe0.35_sd1.2_pcSMG_g48x20x16",
        # sand extension (Arik 2026-07-08, registered null)
        "ss_sand_ref":   "sand_feat_w0.3_td0.3_fo_toe0.35_sd0.6_g48x20x16",
        "ss_sand_burst": "sand_feat_w0.3_td0.3_fo_toe0.35_sd0.15_rr2_g48x20x16",
        "ss_sand_long":  "sand_feat_w0.3_td0.3_fo_toe0.35_sd1.2_g48x20x16",
        "ss_sand_base":  "sand_base_fo_toe0.35_sd0.6_g48x20x16",
    }
    specs = {s["label"]: s for s in rs.FO_SS_MATRIX}
    assert set(specs) == set(expect)
    for label, tag in expect.items():
        assert rs.tag_for(specs[label]["env"], specs[label]["grid"]) == tag, label
    # every run pre-arms the validated ss20 lever
    for s in rs.FO_SS_MATRIX:
        assert s["env"].get("PF_SUBSTEPS") == "20", s["label"]


def test_coupled_recharge_registered_tags():
    # coupled capture-and-recharge phase (doc 2026-07-08): channel + vertical drywell, deep column,
    # uniform-psi dry/wet IC; 8 coupled + 4 free-outlet controls
    G3 = (48, 20, 48)
    expect = {
        "rc_clay_dry_ref":  "clay_feat_w0.3_td0.3_well0.25_nogw_ic-150_sd0.6_h3_g48x20x48",
        "rc_clay_dry_long": "clay_feat_w0.3_td0.3_well0.25_nogw_ic-150_sd1.2_h3_g48x20x48",
        "rc_clay_wet_ref":  "clay_feat_w0.3_td0.3_well0.25_nogw_ic-3.3_sd0.6_h3_g48x20x48",
        "rc_clay_wet_long": "clay_feat_w0.3_td0.3_well0.25_nogw_ic-3.3_sd1.2_h3_g48x20x48",
        "rc_loam_dry_ref":  "loam_feat_w0.3_td0.3_well0.25_nogw_ic-150_sd0.6_h3_g48x20x48",
        "rc_loam_dry_long": "loam_feat_w0.3_td0.3_well0.25_nogw_ic-150_sd1.2_h3_g48x20x48",
        "rc_loam_wet_ref":  "loam_feat_w0.3_td0.3_well0.25_nogw_ic-3.3_sd0.6_h3_g48x20x48",
        "rc_loam_wet_long": "loam_feat_w0.3_td0.3_well0.25_nogw_ic-3.3_sd1.2_h3_g48x20x48",
        # free-outlet channel controls (no well; drains off-site instead of recharging)
        "rc_clay_dry_ctl":  "clay_feat_w0.3_td0.3_fo_toe0.35_ic-150_sd0.6_h3_g48x20x48",
        "rc_clay_wet_ctl":  "clay_feat_w0.3_td0.3_fo_toe0.35_ic-3.3_sd0.6_h3_g48x20x48",
        "rc_loam_dry_ctl":  "loam_feat_w0.3_td0.3_fo_toe0.35_ic-150_sd0.6_h3_g48x20x48",
        "rc_loam_wet_ctl":  "loam_feat_w0.3_td0.3_fo_toe0.35_ic-3.3_sd0.6_h3_g48x20x48",
    }
    specs = {s["label"]: s for s in rs.RC_MATRIX}
    assert set(specs) == set(expect)
    for label, tag in expect.items():
        assert rs.tag_for(specs[label]["env"], specs[label]["grid"]) == tag, label
    for s in rs.RC_MATRIX:
        assert s["env"].get("PF_SUBSTEPS") == "20", s["label"]   # stiff -> ss20 pre-armed


def test_trench_depth_suffix_default_unchanged():
    # full-depth default stays untagged (banked-tag compatibility); non-default depth is tagged
    env = {"PF_TRENCH_W": "0.30", "PF_NOGW": "1"}
    assert rs.tag_for(env, G) == "clay_feat_w0.3_nogw_g48x20x16"
    envd = {"PF_TRENCH_W": "0.30", "PF_NOGW": "1", "PF_TRENCH_DEPTH": "0.3"}
    assert rs.tag_for(envd, G) == "clay_feat_w0.3_td0.3_nogw_g48x20x16"


# ---- B0'/B1' pad batteries (Phase-B re-registration doc, post-Codex; 15 runs) ------------------
def test_bprime_matrices_registered_tags():
    # every spec's tag must match the re-registration EXACTLY (labels -> deck npz names)
    expect = {
        # B0' storage-identity legs (amputated = sb3; pad ps0.1; reference 0.5 x 0.6 storm)
        "bp0_clay_amp8.64": "clay_feat_w0.3_sb3_ks8.64_pad_ps0.1_sd0.6_g48x24x16",
        "bp0_loam_base": "loam_base_pad_ps0.1_sd0.6_g48x24x16",
        "bp0_loam_amp8.64": "loam_feat_w0.3_sb3_ks8.64_pad_ps0.1_sd0.6_g48x24x16",
        "bp0_loam_amp864": "loam_feat_w0.3_sb3_pad_ps0.1_sd0.6_g48x24x16",
        # B1' (i) rain-capped 0.5 x 0.06
        "bp1_cap_feat": "clay_feat_w0.3_sb1_pad_ps0.1_sd0.06_g48x24x16",
        "bp1_cap_base": "clay_base_pad_ps0.1_sd0.06_g48x24x16",
        # B1' (ii) loam competition, open outlet
        "bp1_loam_feat": "loam_feat_w0.3_sb1_pad_ps0.1_sd0.6_g48x24x16",
        # B1' (iii) intake-limited burst 2.0 x 0.075
        "bp1_burst_feat": "clay_feat_w0.3_sb1_pad_ps0.1_sd0.075_rr2_g48x24x16",
        "bp1_burst_base": "clay_base_pad_ps0.1_sd0.075_rr2_g48x24x16",
        # B1' (iv) WT-rise 0.5 x 1.2
        "bp1_wt_open": "clay_feat_w0.3_sb1_pad_ps0.1_sd1.2_g48x24x16",
        "bp1_wt_amp": "clay_feat_w0.3_sb3_pad_ps0.1_sd1.2_g48x24x16",
        "bp1_wt_base": "clay_base_pad_ps0.1_sd1.2_g48x24x16",
        # B1' (v) two-storm regeneration (PF_STORM_DUR must stay unset -- deck guard)
        "bp1_2s_open": "clay_feat_w0.3_sb1_pad_ps0.1_2storm_g48x24x16",
        "bp1_2s_amp": "clay_feat_w0.3_sb3_pad_ps0.1_2storm_g48x24x16",
        "bp1_2s_base": "clay_base_pad_ps0.1_2storm_g48x24x16",
    }
    specs = {s["label"]: s for s in rs.BPRIME_MATRIX}
    assert set(specs) == set(expect)
    for label, tag in expect.items():
        assert rs.tag_for(specs[label]["env"], specs[label]["grid"]) == tag, label
    # two-storm legs must NOT set PF_STORM_DUR (the deck refuses the combination)
    for label in ("bp1_2s_open", "bp1_2s_amp", "bp1_2s_base"):
        assert "PF_STORM_DUR" not in specs[label]["env"]
    # the stall-prone legs (burst + wet-antecedent storm 2) pre-arm the validated SUBSTEPS-20 lever
    for label in ("bp1_burst_feat", "bp1_burst_base", "bp1_2s_open", "bp1_2s_amp", "bp1_2s_base"):
        assert specs[label]["env"].get("PF_SUBSTEPS") == "20", label


def test_dz_profile_tag_uses_label_and_overrides_zgrowth():
    # G0 (plan 2026-09-23): explicit vertical package tagged by its LABEL; ZGROWTH suffix suppressed
    env = {"PF_FEATURE": "0", "PF_DZ_PROFILE": "0.002,0.003,2.995", "PF_DZ_LABEL": "A3", "PF_ZGROWTH": "1.4"}
    assert rs.tag_for(env, (26, 40, 3)) == "clay_base_dzA3_g26x40x3"
    env2 = {"PF_FEATURE": "0", "PF_SCENARIOS": "loam", "PF_DZ_PROFILE": "1,1,1", "PF_DZ_LABEL": "A1",
            "PF_IC_PSI": "-150", "PF_DOMAIN_H": "3"}
    assert rs.tag_for(env2, (26, 40, 3)) == "loam_base_ic-150_dzA1_h3_g26x40x3"


def test_recession_preconditioner_tag():
    env = {"PF_FEATURE": "0", "PF_PRECOND": "SMG", "PF_REC_PRECOND": "PFMG", "PF_NOGW": "1"}
    assert rs.tag_for(env, G) == "clay_base_nogw_pcSMG_recPFMG_g48x20x16"
    env2 = {"PF_FEATURE": "0", "PF_PRECOND": "SMG", "PF_REC_PRECOND": "SMG"}     # same as the run's: no suffix
    assert rs.tag_for(env2, G) == "clay_base_pcSMG_g48x20x16"


def test_recession_substeps_and_tolerance_tags():
    # G0 prereg §7.15: recession-only levers tagged after the preconditioner suffixes; suppressed when equal
    env = {"PF_FEATURE": "0", "PF_NOGW": "1", "PF_REC_SUBSTEPS": "20", "PF_REC_TOL": "1e-5"}
    assert rs.tag_for(env, G) == "clay_base_nogw_recss20_rectol1e-5_g48x20x16"
    env2 = {"PF_FEATURE": "0", "PF_SUBSTEPS": "20", "PF_REC_SUBSTEPS": "20", "PF_TOL": "1e-5", "PF_REC_TOL": "1e-5"}
    assert rs.tag_for(env2, G) == "clay_base_tol1e-5_g48x20x16"
    env3 = {"PF_FEATURE": "0", "PF_REC_PRECOND": "SMG", "PF_REC_SUBSTEPS": "20"}
    assert rs.tag_for(env3, G) == "clay_base_recSMG_recss20_g48x20x16"


def test_convergence_failure_budget_tags():
    # G0 prereg §7.16: Solver.MaxConvergenceFailures (default 3) tagged when raised; recession-only variant
    assert rs.tag_for({"PF_FEATURE": "0", "PF_MAXFAIL": "9"}, G) == "clay_base_mf9_g48x20x16"
    assert rs.tag_for({"PF_FEATURE": "0", "PF_REC_MAXFAIL": "9"}, G) == "clay_base_recmf9_g48x20x16"
    assert rs.tag_for({"PF_FEATURE": "0", "PF_MAXFAIL": "9", "PF_REC_MAXFAIL": "9"}, G) == "clay_base_mf9_g48x20x16"
    assert rs.tag_for({"PF_FEATURE": "0", "PF_MAXFAIL": "3"}, G) == "clay_base_g48x20x16"


def test_storm_substeps_tagged_only_under_the_g0_flag():
    # Codex G0-S2-03: ss5/ss20 collided; G0 opts in (PF_TAG_SUBSTEPS=1), the banked reference names never change
    assert rs.tag_for({"PF_FEATURE": "0", "PF_SUBSTEPS": "20"}, G) == "clay_base_g48x20x16"
    assert rs.tag_for({"PF_FEATURE": "0", "PF_SUBSTEPS": "20", "PF_TAG_SUBSTEPS": "1"}, G) == "clay_base_ss20_g48x20x16"
    assert rs.tag_for({"PF_FEATURE": "0", "PF_SUBSTEPS": "5", "PF_TAG_SUBSTEPS": "1"}, G) == "clay_base_g48x20x16"
    env = {"PF_FEATURE": "0", "PF_SUBSTEPS": "20", "PF_TAG_SUBSTEPS": "1", "PF_TOL": "1e-5", "PF_PRECOND": "SMG",
           "PF_REC_SUBSTEPS": "20", "PF_MAXFAIL": "9"}
    assert rs.tag_for(env, G) == "clay_base_tol1e-5_ss20_pcSMG_mf9_g48x20x16"       # _recss20 suppressed (equal), _ss20 kept


def test_rec_dur_suffix_w4b1b():
    # W4b-1b: the recession-length knob is tagged _rd<v>; absent it changes nothing (the fo6 tag stays the banked one)
    fo6 = {"PF_TRENCH_W": "0.3", "PF_TRENCH_DEPTH": "0.3", "PF_FREE_OUTLET": "1", "PF_TOE_DROP": "0.35", "PF_STORM_DUR": "0.6"}
    assert rs.tag_for(fo6, G) == "clay_feat_w0.3_td0.3_fo_toe0.35_sd0.6_g48x20x16"
    assert rs.tag_for({**fo6, "PF_REC_DUR": "1.5"}, G) == "clay_feat_w0.3_td0.3_fo_toe0.35_sd0.6_rd1.5_g48x20x16"


def test_ic_pfb_suffix_w4b1c():
    # W4b-1c: a PFB initial condition is tagged _ic<label> (the T2 drain-downs); absent it changes nothing
    fo6 = {"PF_TRENCH_W": "0.3", "PF_TRENCH_DEPTH": "0.3", "PF_FREE_OUTLET": "1", "PF_TOE_DROP": "0.35", "PF_STORM_DUR": "0.05",
           "PF_RAIN_RATE": "0", "PF_REC_DUR": "1"}
    assert rs.tag_for(fo6, G) == "clay_feat_w0.3_td0.3_fo_toe0.35_sd0.05_rr0_rd1_g48x20x16"
    assert rs.tag_for({**fo6, "PF_IC_PFB": "/x/full.pfb", "PF_IC_LABEL": "full"}, G) == "clay_feat_w0.3_td0.3_fo_toe0.35_icfull_sd0.05_rr0_rd1_g48x20x16"
