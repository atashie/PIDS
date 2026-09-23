"""The local reference-set driver must recover, from every RUNS tag, an environment that the deck's own
tag rule maps back to the same tag (round trip through run_feature_sweep.tag_for)."""
import pytest

import extract_reference_series as ers
import run_reference_set as rrs


@pytest.mark.parametrize("key", list(ers.RUNS))
def test_every_reference_tag_round_trips(key):
    fn = ers.RUNS[key][0]
    tag = fn[len("trench_"):-len(".npz")]
    env = rrs.env_from_tag(tag)          # raises on mismatch
    assert env["PF_SCENARIOS"] in ("clay", "loam", "sand")


def test_specific_envs():
    e = rrs.env_from_tag("clay_feat_w0.3_td0.3_fo_sy0_toe0.35_g48x20x16")
    assert e["PF_FREE_OUTLET"] == "1" and e["PF_SLOPE_Y"] == "0" and e["PF_TOE_DROP"] == "0.35"
    assert e["PF_TRENCH_DEPTH"] == "0.3" and "PF_FO_CLOSED" not in e
    e = rrs.env_from_tag("clay_feat_w0.3_sb3_pad_ps0.1_2storm_g48x24x16")
    assert e["PF_OUTLET_PAD"] == "1" and e["PF_PAD_SY"] == "0.1" and e["PF_TWO_STORM"] == "1" and e["PF_TRENCH_SETBACK"] == "3"
    e = rrs.env_from_tag("loam_feat_w0.3_td0.3_fo_toe0.35_sd1.2_pcSMG_g48x20x16")
    assert e["PF_PRECOND"] == "SMG" and e["PF_STORM_DUR"] == "1.2" and e["PF_SCENARIOS"] == "loam"
    e = rrs.env_from_tag("clay_feat_w0.3_td0.3_well0.25_nogw_ic-150_sd0.6_h3_g48x20x48")
    assert e["PF_WELL_W"] == "0.25" and e["PF_NOGW"] == "1" and e["PF_IC_PSI"] == "-150" and e["PF_DOMAIN_H"] == "3"
    e = rrs.env_from_tag("clay_base_pad_ps0.1_2storm_tol1e-5_g48x24x16")
    assert e["PF_FEATURE"] == "0" and e["PF_TOL"] == "1e-5"
