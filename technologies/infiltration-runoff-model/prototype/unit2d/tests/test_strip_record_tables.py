"""The strip record's table generator (reading_strip/strip_record_tables.py), on constructed inputs."""
import json
import os
import sys

import pytest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "reading_strip"))
import strip_record_tables as t  # noqa: E402


def test_g_writes_not_reached_for_none_and_inf_and_a_dash_only_when_asked():
    assert t.g(None) == "not reached"
    assert t.g(float("inf")) == "not reached"
    assert t.g(None, none="–") == "–"
    assert t.g(0.784250043, 3) == "0.784"
    assert t.g(12) == "12"


def test_quantity_groups_take_the_largest_e_over_the_units_and_name_the_unit():
    e = {"u1 t95": 0.2, "u2 t95": 0.7, "u1 F@storm": 0.01, "u12 F@storm": 0.03, "end peak": 0.5}
    got = t.groups(e)
    assert got["t95"] == (0.7, 2)
    assert got["F@storm"] == (0.03, 12)
    assert got["end peak"] == (0.5, None)


def test_count_over_is_strict():
    assert t.count_over({"a": 0.25, "b": 0.2500001, "c": 1.0}, 0.25) == 2
    assert t.count_over({"a": 1.0}, 1.0) == 0


def test_worst_ratios_of_a_run_and_a_control_has_no_fill_ratio():
    k0 = dict(domain_L=1e-6, domain_limit_L=2.7, fills_read=True,
              units=[dict(unit_L=0.1, fill_L=0.02, limit_L=0.5), dict(unit_L=0.01, fill_L=0.3, limit_L=1.0)])
    assert t.ratios(k0) == (pytest.approx(0.2), pytest.approx(0.3))
    assert t.ratios(dict(k0, fills_read=False))[1] is None


def test_planes_summary_reads_the_interior_planes():
    planes = [dict(plane=1, gross_pos_L=5.0, gross_neg_L=0.2, net_L=4.8), dict(plane=2, gross_pos_L=7.0, gross_neg_L=0.0, net_L=7.0)]
    assert t.plane_summary(planes) == (4.8, 7.0, 0.2)


def test_steps_and_iterations_of_accepted_steps_only(tmp_path):
    p = tmp_path / "steps.csv"
    p.write_text("t,dt,ok,iters\n0,0.1,1,0\n0.1,0.1,0,7\n0.1,0.05,1,2\n")
    assert t.steps_iters(str(p)) == (2, 2, 1)


def test_a_written_file_is_not_rewritten(tmp_path):
    out = tmp_path / "x.md"
    out.write_text("kept")
    with pytest.raises(SystemExit):
        t.main(["a", "b", "c", "d", "e", str(out)])
    assert out.read_text() == "kept"


def test_prose_check_finds_a_number_the_tables_do_not_hold():
    tables = "| loam | −852.28 | 0.784 | 104,664 |"
    assert t.unmatched("loam gave −852.28 L and e 0.784 in 104,664 s", tables, allow=()) == []
    assert t.unmatched("loam gave −852.29 L", tables, allow=()) == ["852.29"]
    assert t.unmatched("rain is 300 L/m", tables, allow=("300",)) == []


def test_prose_check_takes_whole_numbers_not_pieces_of_them():
    assert t.unmatched("ran 78 s", "| 0.784 |", allow=()) == ["78"]
    assert t.unmatched("see d4df945, SS2, u36, K1 and F2", "| |", allow=()) == []


def test_yes_and_a_bold_no():
    assert t.yn(True) == "yes"
    assert t.yn(False) == "**no**"


def test_readings_over_one_mark_are_listed_by_unit_then_the_end():
    e = {"u9 F@storm": 2.8, "u9 CI@storm": 14.4, "u8 Xout@end": 1.5, "u1 t95": 1.0}
    end = {"end peak": 2.3, "end t90": float("inf"), "end t10": 0.5, "end t50": None}
    assert t.over_rows(e, end) == [("u8", "Xout@end 1.5"), ("u9", "F@storm 2.8, CI@storm 14.4"),
                                   ("end", "peak 2.3, t90 not reached, t50 not reached")]
    assert t.over_rows({"u1 t95": 0.2}, {"end peak": 0.1}) == []


def test_site_row_of_a_strip_and_of_a_control_without_fill_sums():
    site = dict(Q_L=397.476, Q_L_share=0.14721, dW_L=2302.52, dW_L_share=0.85279, dSurf_L=-1e-12, B_L=0.0, F_sum_L=1587.54,
                CI_sum_L=2302.52)
    assert t.site_row(site) == ["397.48", "14.72", "2,302.52", "85.28", "0.00", "0.00", "1,587.54", "2,302.52"]
    ctl = {k: v for k, v in site.items() if k not in ("F_sum_L", "CI_sum_L")}
    assert t.site_row(ctl)[-2:] == ["–", "–"]


def test_approval_rows_give_each_projection_and_the_wall_over_the_table():
    b46 = dict(covers=dict(B4=dict(projection_s=23079, table_s=14960, cap_s=28800)))
    c4 = dict(projection_s=dict(registered_formula=21664, from_B4_measured_wall=23819, table=14960, cap=28800))
    got = t.approval_rows(b46, c4, dict(B4=25376.0, C4=21039.0))
    assert got == [["B4", "refit", "23,079", "14,960", "1.54", "stops the launch", "25,376", "1.70", "0.88"],
                   ["C4", "registered formula", "21,664", "14,960", "1.45", "allows the launch", "21,039", "1.41", "0.73"],
                   ["C4", "from B4's measured wall", "23,819", "14,960", "1.59", "not registered: the reviewer's hold", "21,039",
                    "1.41", "0.73"]]


def test_the_gate_summary_counts_the_soil_s_runs_and_names_each_pair_of_k2_and_k3():
    ok = dict(ok=True)
    run = lambda k0: dict(valid=dict(k0=dict(ok=k0), k4=ok, k5=ok))
    r = dict(runs={"A1": run(True), "B1": run(False), "SS2": run(True)}, outcomes={"loam": "Incomplete"}, k1_passes=True,
             k2={"loam": dict(e={"u1 t95": 0.784, "u2 t95": 0.1}, worst=["u1 t95", 0.784])},
             k3={"loam": dict(e={"u1 t95": 0.3}, worst=["u1 t95", 0.3])})
    rows = dict(t.gate_rows(r, "loam", ["A1", "B1"], dict(k2=("A1", "SS2"), k3=("B1", "SS2"))))
    assert rows["K0 balances"] == "**2 of 3** runs pass"
    assert rows["K4 completion"] == "3 of 3 runs pass" and rows["K5 readings"] == "3 of 3 runs pass"
    assert rows["K2 mesh screen"] == "A1 against SS2: 0 of 2 readings over 1 mark; largest e 0.784 (u1 t95)"
    assert rows["K3 largest step halved"] == "B1 against SS2: **1** of 1 readings over 0.25 mark; largest e 0.3 (u1 t95)"
    assert rows["K1 verification"] == "passes" and rows["Outcome"] == "**Incomplete**"


def test_the_runs_of_a_soil_s_outcome_hold_each_pair_s_member_once():
    pairs = dict(k2=("SS5", "A2"), k3=("A4", "SS5"))
    assert t.counted_runs(["A2", "A4", "B2"], pairs) == ["A2", "A4", "B2", "SS5"]


def test_the_total_export_with_the_open_end_is_q_plus_b():
    pc = {"loam_9": dict(site_open=dict(Q_L=100.0, B_L=50.0), site_closed=dict(Q_L=120.0, B_L=0.0))}
    assert t.export_rows(pc, ["loam_9"]) == [["loam 9", "100.00", "50.00", "150.00", "120.00", "30.00"]]


def test_the_two_percent_columns_of_part_d_are_marked_supplemental():
    assert t.d_label("loam_2") == "loam 2 % (supplemental)"
    assert t.d_label("clay_10") == "clay 10 %"


def test_the_supplemental_note_gives_the_ruling_s_window_and_holds_it_against_the_reviewer_s_file():
    when = ("2026-12-25, after the reader's output of about 22:25 EST and before the first rerun's launch at about 22:28 "
            "EST: the ruling went to pids-03 first")
    note = t.supplemental_note(dict(rulings_after_results=[dict(when=when, what="rerun")]))
    assert "chosen after the results were seen" in note
    assert "pids-5d ruled on the reruns on 2026-12-25 between 22:25 and 22:28 EST, before the first rerun's launch" in note
    assert "The registered reader gives no comparison at 2 %." in note
    with pytest.raises(AssertionError):
        t.supplemental_note(dict(rulings_after_results=[dict(when="2026-12-25 about 22:40 EST", what="rerun")]))


def test_the_evidence_list_names_the_reviewer_s_recomputation_from_the_series():
    assert "reviewer/series_recompute.py" in t.EVIDENCE and "reviewer/series_recompute.out" in t.EVIDENCE
    assert len(set(t.EVIDENCE)) == len(t.EVIDENCE) == 8


def test_inputs_are_named_from_the_run_folder_and_hashed(tmp_path):
    (tmp_path / "reviewer").mkdir()
    (tmp_path / "reviewer" / "a.json").write_text("x")
    assert t.input_rows([str(tmp_path / "reviewer" / "a.json")], str(tmp_path)) == [
        ["reviewer/a.json", "2d711642b726b04401627ca9fbac32f5c8530fb1903cc4db02258717921a4881"]]


TOY = """### A1. First

| Run | Wall [s] | Cap [s] |
|---|---|---|
| X | 9 | 10 |

### A2. Second

Some words.

| Run | Cells |
|---|---|
| X | 5 |

| Run | Wall [s] | Cap [s] |
|---|---|---|
| X | 1 | 2 |
| X rerun | 3 | 4 |
| Y | 5 | 6 |

### A3. Third
"""


def test_an_excerpt_takes_the_named_table_s_rows_in_the_asked_order_and_columns():
    assert t.excerpt(TOY, "A2", "Wall [s]", rows=["Y", "X"], cols=["Run", "Wall [s]"]) == (
        "| Run | Wall [s] |\n|---|---|\n| Y | 5 |\n| X | 1 |\n")
    assert t.excerpt(TOY, "A2", "Cells") == "| Run | Cells |\n|---|---|\n| X | 5 |\n"


def test_an_excerpt_of_a_missing_row_column_or_table_fails():
    for kw in (dict(key="Wall [s]", rows=["Z"]), dict(key="Wall [s]", cols=["Nope"]), dict(key="Nope")):
        with pytest.raises(KeyError):
            t.excerpt(TOY, "A2", **kw)


def test_the_walls_behind_the_ratios_are_the_reader_s_in_soil_and_length_order():
    w = dict(SS1=621.6, SS2=615.6, B1=1439.47, B3=4350.3, B5=3955.6, SS4=1765.1, SS5=1869.9, B2=6569.3, B4=25376.0, B6=22704.1)
    md = t.ratio_walls(w)
    assert md.splitlines()[0] == "| Ratio | loam: walls [s] | clay: walls [s] |"
    assert md.splitlines()[2] == "| 9 to 18 | SS2 616, B1 1,439 | SS5 1,870, B2 6,569 |"
    assert md.splitlines()[4] == "| 9 to 36 (two doublings, at 2 %) | SS1 622, B5 3,956 | SS4 1,765, B6 22,704 |"
