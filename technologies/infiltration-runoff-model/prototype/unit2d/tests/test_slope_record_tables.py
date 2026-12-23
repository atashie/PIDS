"""The sloped test's record tables (registration 68de303 §3, §4), written before the generator: rendered from the final
reading, the ledger and J1's verdicts; every section present; a cell that was not read says so; the J2 rows carry both
values and e; the tail screen per observable; and the output is never written over."""
import json
import os
import sys

import pytest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "reading_slope"))
import read_slope as rs  # noqa: E402
import slope_record_tables as t  # noqa: E402

import chain9  # noqa: E402
import strip9  # noqa: E402
from solver import Settings  # noqa: E402

PH = [("storm", 0.5, 0.02), ("rec", 0.0, 0.01)]
SECTIONS = ["T1.", "T2.", "T3.", "T4.", "T5.", "T6.", "T7.", "T8.", "T9.", "T10.", "T11."]


@pytest.fixture(scope="module")
def world(tmp_path_factory):
    """K10-long's four runs, short (F0, S = 0.10), a ledger, J1's verdict file, and the final reading of all cells."""
    root = tmp_path_factory.mktemp("slope")
    led = []
    for code, kind, dt in (("SS5", "strip", None), ("SC5", "chain", None), ("SC8", "chain", None), ("SC10", "chain", 0.00125)):
        d = str(root / rs.run_name(code))
        if kind == "strip":
            strip9.run(d, "clay", PH, "F0", "inhouse", 5e-4, Settings(), kind="test", slope=0.1, sheet_slope=0.1)
        else:
            chain9.run_chain(d, "clay", PH, "F0", "inhouse", Settings(**({"dt_max": dt} if dt else {})), kind="test",
                             slope=0.1, sheet_slope=0.1)
        json.dump(dict(cap_s=7200.0, wall_s=12.0, capped=False, returncode=0), open(d + ".cap.json", "w"))
        led.append(dict(name=rs.run_name(code), kind="read", wall_s=12.0, cap_s=7200.0, capped=False, outcome="completed"))
    led.append(dict(name="V_R_N1_loam_unit_long_fed_F1", kind="verify", wall_s=11.0, cap_s=1800.0, capped=False, outcome="completed"))
    with open(root / "ledger.jsonl", "w") as f:
        f.write("\n".join(json.dumps(x) for x in led) + "\n")
    j1 = dict(tolerances=dict(registered={}, amended={}), a_regression=dict(ok=True), b_v1_v7=dict(ok=True),
              i_t1={"T1_loam_F2": dict(ok=True)},
              registered=dict(J1_passes=False, d_rest={"unit_loam_F2_x0": dict(ok=True)}, f_mirror={"loam_F2": dict(ok=False)},
                              g_relax={"loam_F2": dict(ok=False)}),
              amended=dict(J1_passes=True, d_rest={"unit_loam_F2_x0": dict(ok=True)}, f_mirror={"loam_F2": dict(ok=True)},
                           g_relax={"loam_F2": dict(ok=True)}))
    json.dump(j1, open(root / "j1_check_amended.json", "w"))
    old = rs.ROOT
    rs.ROOT = str(root)
    try:
        rs.main(str(root / "final.json"))
    finally:
        rs.ROOT = old                                                    # the reader's root as it was, for other tests
    return root


def test_every_section_is_rendered_and_a_cell_not_read_says_so(world):
    md = t.render(json.load(open(world / "final.json")), [json.loads(l) for l in open(world / "ledger.jsonl")],
                  json.load(open(world / "j1_check_amended.json")))
    for s in SECTIONS:
        assert f"### {s}" in md
    assert "L2-long: not read (Incomplete" in md
    assert "| K10-long |" in md and "Chain fails" in md or "Pass" in md or "Too slow" in md


def test_the_j2_rows_carry_both_values_and_e(world):
    md = t.render(json.load(open(world / "final.json")), [json.loads(l) for l in open(world / "ledger.jsonl")],
                  json.load(open(world / "j1_check_amended.json")))
    t5 = md.split("### T5.")[1].split("### T6.")[0]
    rows = [r for r in t5.splitlines() if r.startswith("| K10-long | u1 F@storm |")]
    assert len(rows) == 1 and len(rows[0].split("|")) == 8                   # cell, reading, chain, strip, e, over
    assert "| K10-long | end peak |" in t5


def test_the_tail_rows_follow_the_reader_s_condition():
    e = {f"u{k} F@end": v for k, v in zip(range(1, 10), [0.1, 0.1, 0.01, 0.01, 0.01, 0.1, 0.2, 0.2, 0.2])}
    rows = t.tail_rows("X", e, {"F@end": "second only"})
    assert rows == [["X", "F@end", "0.200", "0.010", "0.200", "second only"]]


def test_the_output_is_not_written_over(world, tmp_path):
    out = tmp_path / "tables.md"
    t.main(str(world / "final.json"), str(world / "ledger.jsonl"), str(world / "j1_check_amended.json"), str(out))
    with pytest.raises(SystemExit):
        t.main(str(world / "final.json"), str(world / "ledger.jsonl"), str(world / "j1_check_amended.json"), str(out))


def test_a_null_time_reads_not_reached_with_its_unit_prefix():
    """Codex's read of record draft 2: the J2 rows pass the whole label ("u1 t95", "u3 t10@..." never occurs, "end t10"); a
    null time is "not reached" whatever the prefix; a null volume stays "null"."""
    assert t.value("u1 t95", None) == "not reached" and t.value("end t10", None) == "not reached"
    assert t.value("end t90", None) == "not reached" and t.value("u4 F@end", None) == "null"
    assert t.value("u1 t95", 0.31) == "0.31000" and t.value("u1 F@end", 153.1234) == "153.123"
