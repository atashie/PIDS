"""W4b-3d review finding 6 (§12-4): M52's legacy branches against the pinned pre-M52 implementation. The fixture holds the digests that
commit d003c03 (M52's tests before its code) produced on the pad chain, the RC chain flagged and the RC chain refined with discarded
parents (gen_w4b3d_m52_legacy.py); the current coupler with capture_relax absent and with 1 must reproduce every one."""
import json
import os

import pytest

from legacy_digest import m52_digests                                      # noqa: E402

FIX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures", "w4b3d_m52_legacy_digests.json")


@pytest.mark.parametrize("fb_extra", [{}, {"capture_relax": 1.0}])
def test_M52_legacy_the_absent_and_unit_weight_reproduce_the_pinned_pre_M52_outputs(fb_extra):
    want = {k_: v for k_, v in json.load(open(FIX)).items() if k_ != "_provenance"}
    assert json.load(open(FIX))["_provenance"]["commit"].startswith("d003c03") and want["rc_refine"]["n_discarded_evaluations"] > 0
    assert m52_digests(fb_extra) == want
