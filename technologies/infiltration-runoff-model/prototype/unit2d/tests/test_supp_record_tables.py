"""The supplements record's tables (registration 2026-12-23-slope-supplements §5), written before the generator: Part A's
gates and reports and Part B's description, rendered from the two readers' JSON and the ledger; the outcome word first; every
mean of Part B beside what it leaves out; never written over."""
import json
import os
import sys

import pytest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "verify_slope"))
sys.path.insert(0, os.path.join(HERE, "reading_slope"))
import supp_record_tables as t  # noqa: E402

from test_supp_a import SHORT_M, SHORT_R  # noqa: E402

A_SECTIONS = ["A1.", "A2.", "A3.", "A4.", "A5.", "A6.", "A7."]
B_SECTIONS = ["B1.", "B2.", "B3.", "B4.", "B5.", "B6."]


def test_a_mean_stands_beside_what_it_leaves_out():
    m = dict(mean=1.23456, n=10, width=0.625, left_out={"below the base": [3, 0.1875], "extrapolated": [2, 0.125]})
    s = t.fmt_mean(m)
    assert s.startswith("1.235 (10 col., 0.625 m)") and "below the base 3 (0.188 m)" in s and "extrapolated 2 (0.125 m)" in s
    assert t.fmt_mean(dict(mean=None, n=0, width=0.0, left_out={"below the base": [42, 1.0]})) == \
        "– (0 col.; left out: below the base 42 (1.000 m))"


@pytest.fixture(scope="module")
def inputs(tmp_path_factory):
    """Part A on short runs (F0) at the three levels with a stand-in archive, and Part B on a short strip and chain."""
    import shutil
    import chain9
    import read_supp_a as ra
    import read_supp_b as rb
    import slope_verify as sv
    import strip9
    import supp_runs as su
    from solver import Settings
    root = tmp_path_factory.mktemp("supp")
    old = (su.ROOT, ra.ARCHIVE, rb.ROOT, rb.PAIRS)
    su.ROOT, ra.ARCHIVE = str(root / "supp"), str(root / "archive")
    led = []
    try:
        for tol in su.LEVELS:
            for test, soil, mesh in su.CASES:
                d = su.folder(tol, test, soil, mesh)
                os.makedirs(os.path.dirname(d), exist_ok=True)
                (sv.mirror_run if test == "mirror" else sv.relax_run)(d, soil, "F0", kind="test",
                                                                      phases=SHORT_M if test == "mirror" else SHORT_R, tol=tol)
                json.dump(dict(cap_s=1800.0, wall_s=1.0, capped=False, returncode=0), open(d + ".cap.json", "w"))
                led.append(dict(name=f"A_tol{tol:.0e}_{test}_{soil}_{mesh}", tol=tol, wall_s=1.0, cap_s=1800.0, capped=False,
                                returncode=0))
                if tol == 1e-8:
                    shutil.copytree(d, os.path.join(ra.ARCHIVE, test, f"{soil}_{mesh}"))
        a = ra.main(str(root / "a.json"))
        PH = [("storm", 0.5, 0.02), ("rec", 0.0, 0.01)]
        rb.ROOT, rb.PAIRS = str(root / "slope"), (("SS5", "SC5"),)
        strip9.run(str(root / "slope" / rb.slope_runs.read_name("SS5")), "clay", PH, "F0", "inhouse", 5e-4, Settings(),
                   kind="test", slope=0.1, sheet_slope=0.1)
        chain9.run_chain(str(root / "slope" / rb.slope_runs.read_name("SC5")), "clay", PH, "F0", "inhouse", Settings(),
                         kind="test", slope=0.1, sheet_slope=0.1)
        rb.main(str(root / "B"))
    finally:
        su.ROOT, ra.ARCHIVE, rb.ROOT, rb.PAIRS = old
    with open(root / "ledger.jsonl", "w") as f:
        f.write("\n".join(json.dumps(x) for x in led) + "\n")
    return root, a


def _tables(md):
    """Every Markdown table in md, as (header cells, [row cells])."""
    out, cur = [], None
    for line in md.splitlines():
        if line.startswith("|") and not line.startswith("|---"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if cur is None:
                cur = (cells, [])
                out.append(cur)
            else:
                cur[1].append(cells)
        elif not line.startswith("|---"):
            cur = None
    return out


def test_part_a_renders_its_word_first_and_every_section(inputs):
    root, a = inputs
    md = t.part_a(json.load(open(root / "a.json")), [json.loads(l) for l in open(root / "ledger.jsonl")],
                  archive=str(root / "archive"))
    assert md.splitlines()[0].startswith(f"Part A outcome: **{a['outcome']}**")
    for s in A_SECTIONS:
        assert f"### {s}" in md
    assert "| relax_clay_F1 |" in md and "| mirror_loam_F2_plus |" in md


def test_part_b_renders_every_section_and_each_mean_with_its_left_out(inputs):
    root, _ = inputs
    md = t.part_b(json.load(open(root / "B" / "read_supp_b.json")))
    for s in B_SECTIONS:
        assert f"### {s}" in md
    b6 = md.split("### B6.")[1]
    rows = [r for r in b6.splitlines() if r.startswith("| SS5 |")]
    assert rows and all("col." in r for r in rows)                         # every mean beside its column count
    assert "fig_SS5.svg" in md


def test_the_output_is_not_written_over(inputs, tmp_path):
    root, _ = inputs
    out = tmp_path / "t.md"
    args = (str(root / "a.json"), str(root / "B" / "read_supp_b.json"), str(root / "ledger.jsonl"), str(out))
    t.main(*args)
    with pytest.raises(SystemExit):
        t.main(*args)


def test_every_table_row_has_as_many_cells_as_its_header(inputs):
    """Codex's read of record draft 1: B6 put table separators inside a cell."""
    root, _ = inputs
    md = t.part_a(json.load(open(root / "a.json")), [json.loads(l) for l in open(root / "ledger.jsonl")],
                  archive=str(root / "archive")) + t.part_b(json.load(open(root / "B" / "read_supp_b.json")))
    tabs = _tables(md)
    assert len(tabs) > 10
    for head, rows in tabs:
        assert rows and all(len(r) == len(head) for r in rows), head


def test_a3_reports_each_run_s_own_wall_and_every_attempt_that_used_the_fallback(inputs):
    root, a = inputs
    md = t.part_a(json.load(open(root / "a.json")), [json.loads(l) for l in open(root / "ledger.jsonl")],
                  archive=str(root / "archive"))
    head, rows = next(x for x in _tables(md) if x[0][0] == "Run" and "Run wall [s]" in x[0])
    i = head.index("Run wall [s]")
    for r in rows:
        d = a["runs"][r[0]][r[1]]["dir"]
        assert r[i] == f"{json.load(open(os.path.join(d, 'summary.json')))['wall_s']:.2f}"
    assert t.fallback_attempts(dict(fallback_uses=81, failed_attempts=[dict(reason="ptc iterations")] * 1261)) == 1342
    assert t.fallback_attempts(dict(fallback_uses=2, failed_attempts=[dict(reason="iterations"), dict(reason="ptc then x")])) == 3
    assert "not logged" in md                                               # per-attempt counts of failed attempts


def test_a2_counts_what_a0_compared(inputs):
    root, _ = inputs
    md = t.part_a(json.load(open(root / "a.json")), [json.loads(l) for l in open(root / "ledger.jsonl")],
                  archive=str(root / "archive"))
    head, rows = next(x for x in _tables(md) if x[0][:2] == ["Run", "A0"])
    assert "Files (.npz)" in head and "Arrays" in head and all(int(r[head.index("Arrays")]) > 0 for r in rows)
    assert "no step table, series or last-accepted state" in md


def test_part_b_names_its_complete_supplement_and_no_mechanism(inputs):
    root, _ = inputs
    md = t.part_b(json.load(open(root / "B" / "read_supp_b.json")))
    assert "read_supp_b.json" in md and "complete tabular supplement" in md
    assert "perched" not in md and "upper saturated zone" in md
    head, rows = next(x for x in _tables(md) if "Φ_low up (start)" in x[0])
    assert "Φ_low down (end)" in head


def test_the_a0_sums_are_the_sums_of_the_rows(inputs):
    """The first committed form (c0245b9) summed the formatted cells and wrote "In all: 0 files, 0 arrays"."""
    root, _ = inputs
    md = t.part_a(json.load(open(root / "a.json")), [json.loads(l) for l in open(root / "ledger.jsonl")],
                  archive=str(root / "archive"))
    head, rows = next(x for x in _tables(md) if x[0][:2] == ["Run", "A0"])
    nf = sum(int(r[head.index("Files (.npz)")]) for r in rows)
    na = sum(int(r[head.index("Arrays")]) for r in rows)
    assert nf > 0 and f"In all: {nf} files, {na} arrays." in md
