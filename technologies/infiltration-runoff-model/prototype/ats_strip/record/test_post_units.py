"""post_units.py: the generator's own per-unit text, for the pairs it left out. Reads the record's reading files."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import post_units as pu  # noqa: E402

READINGS = ("L3_loam_F0_N9_S0.1.vs_SS2", "L5_loam_F0_N9_S0.1_tol7.vs_SS2", "L7_loam_F1_N9_S0.1_am.vs_SS2")


def test_the_same_function_gives_the_generator_s_own_section():
    want = open(os.path.join(pu.OUT, "tables.md")).read()
    got = pu.section(("primary_loam", "samemesh_loam", "primary_clay"))
    assert got == want[want.index("## Per unit (descriptive)"):]


def test_the_added_tables_hold_each_unit_of_l3_l5_l7_as_read():
    blocks = pu.section().split("\n### ")[1:]
    assert len(blocks) == 3
    for block, name in zip(blocks, READINGS):
        r = json.load(open(os.path.join(pu.OUT, name + ".json")))
        rows = [x for x in block.splitlines() if x.startswith("| ") and x[2].isdigit()]
        bal = r["residuals"]["fill_balance_L"]
        assert len(rows) == len(bal) == 9
        for k, row in enumerate(rows):
            cells = [c.strip() for c in row.strip("|").split("|")]
            assert cells[0] == str(k) and cells[-1] == f"{bal[k]:.2g}" + (" FLAG" if abs(bal[k]) > 0.5 else "")
            assert cells[1].split(" / ")[0] == f"{r['ats']['units'][k]['C@end']:.2f}"
