"""The loam mesh study record's appendix (registration 0aebcd9 §4 "Reported, not gated"), generated from the reading JSON:
every reading's four values with d10, d21, d32, D, the mark, rho, r and (D + r) / mark; t95 by unit with the spread across
units; how M3 passed (the r = 0 convention or the ratio); readings with no change; the increments of passed-on water; M0 and
the costs; C12 against C11. Written before the generator."""
import json
import os
import sys

import pytest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "reading_chain"))
import c12_record_tables as t  # noqa: E402
import read_c12 as rc  # noqa: E402


def _reading():
    """A reading JSON in read_c12's form: every label, with t95 of unit k at F0 = 0.22 + k * 1e-7 and unit 1 apart."""
    rows = {}
    for lab in rc.labels():
        key = lab.split(" ", 1)[1]
        if key == "t95":
            k = int(lab.split()[0][1:])
            base = 0.31 if k == 1 else 0.22 + k * 1e-7
            v = [base, base - 0.005, base - 0.008, base - 0.0095]
        elif key == "Sf_max":
            v = [33.59375] * 4
        else:
            v = [100.0, 101.0, 101.5, 101.75]
        rows[lab] = dict(rc.gates(key, v), cls=rc.cls(key), known=rc.known(lab))
    units = [dict(unit=k, wall_s=300.0 + k, steps=900, failed=1, failed_by_reason={"iterations": 1}, fallback=2,
                  smallest_after_fail=(None if k == 4 else 1e-4), landing_share=0.5) for k in range(1, 10)]
    h0 = dict(ok=True, units=[dict(unit=k, unit_imb_L=1e-7, fill_imb_L=2e-8, denom_L=300.0, unit_ok=True, fill_ok=True)
                              for k in range(1, 10)],
              transfer=[dict(unit=k, ok=True, worst_L=1e-13, missing_ends=0, n_ends=500) for k in range(2, 10)],
              transfer_worst_L=1e-13, chain_balance_frac=2e-9, chain_balance_worst_L=5e-6)
    return dict(rows=rows, outcome="F1 not within the mark of F3", outcome_88_known="F1 not within the mark of F3",
                outcome_17_unseen="F1 not within the mark of F3",
                failing={s: {"M1": [], "M2": [], "M3": []} for s in ("all 105", "88 known", "17 unseen")},
                by_class={c: {g: dict(n=1, fail=0) for g in ("M1", "M2", "M3")} for c in ("volumes", "fill state", "times", "peak")},
                increments_passed_on_end=[[50.0 + k + lv for k in range(9)] for lv in range(4)],
                c12_vs_c11_units_1_8=dict(identical_within=True, largest_rel=0.0, differ=[]),
                m0=dict(ok=True, outcome="completed", capped=False, wall_s=3528.5, h0=h0, h5=True, units=units))


def test_every_reading_has_one_row_with_its_values(tmp_path):
    p = tmp_path / "r.json"
    json.dump(_reading(), open(p, "w"))
    md = t.render(json.load(open(p)))
    a = md.split("### B2.")[1].split("### B3.")[0]
    lines = [x for x in a.splitlines() if x.startswith("| u") or x.startswith("| end")]
    assert len(lines) == 105 and len({x.split("|")[1] for x in lines}) == 105
    assert "| u2 t95 | times | known | 0.2200002 | 0.2150002 | 0.2120002 | 0.2105002 |" in a


def test_the_t95_spread_across_units():
    sp = t.t95_spread(_reading()["rows"])
    assert sp[2][0] == pytest.approx(7e-7) and sp[5][0] == pytest.approx(4e-7)       # units 2-9 and 5-9, at F0
    assert list(sp) == [2, 3, 4, 5] and len(sp[2]) == 4


def test_how_m3_passed_and_readings_without_change():
    h = t.how_m3(_reading()["rows"])
    assert h["fill state"]["convention"] == 9 and h["fill state"]["ratio"] == 9 and h["fill state"]["no_change"] == 9
    assert h["times"]["ratio"] == 12 and h["times"]["convention"] == 0 and h["times"]["no_change"] == 0
    assert sum(v["convention"] + v["ratio"] + v["unavailable"] for v in h.values()) == 105


def test_formats():
    assert t.val("t95", None) == "not reached" and t.val("t95", 0.2224146) == "0.2224146"
    assert t.val("F@end", 375.5632785) == "375.5633" and t.val("peak", 1552.9775002) == "1552.978"
    assert t.g(None) == "–" and t.g(0.0) == "0" and t.g(0.00542) == "0.00542"


def test_the_appendix_is_not_rewritten(tmp_path):
    src, out = tmp_path / "r.json", tmp_path / "a.md"
    json.dump(_reading(), open(src, "w"))
    t.main(str(src), str(out))
    assert "### B6." in out.read_text()
    assert "chain balance 2e-09 of the rain on the chain" in out.read_text()          # H0's fraction is of the rain
    with pytest.raises(SystemExit):
        t.main(str(src), str(out))


def test_rho_is_reported_for_every_reading():
    """Codex's read of draft 1: registration §4 asks for every reading's rho. Under the r = 0 convention, d32 / d21 is given as
    a diagnostic M3 does not use (†), and a ratio of roundoff-sized differences is marked (‡); a zero d21 gives no ratio."""
    assert t.rho_cell(dict(rho=0.526, d21=0.0035, d32=0.00187, mark=0.005)) == "0.526"
    assert t.rho_cell(dict(rho=None, d21=2.0, d32=0.5, mark=10.0)) == "0.250 †"
    assert t.rho_cell(dict(rho=None, d21=7.1e-15, d32=7.1e-15, mark=0.67)) == "1.000 ‡"
    assert t.rho_cell(dict(rho=None, d21=0.0, d32=0.0, mark=0.67)) == "–"
    head = t.render(_reading()).split("### B2.")[1].split("\n\n")[0]
    assert "†" in head and "‡" in head                                 # the marks are explained in B2's heading
