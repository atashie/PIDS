# Plan: ladder rung 2 for loam, one sloped unit in both codes (draft 1b, pids-03)

Authority: Arik, to pids-5d, "Run the comparison first" (reviewer_notes.json). Rung 1 is not approved. No code change.
Diagnostic only: no outcome word, and the step 1 record and its words do not change.
W = ~/parflow-runs/ats_strip. M = technologies/infiltration-runoff-model (repo root /Users/arik/github/PIDS).

## 1. Runs (six, new names)
ATS, loam F1, one unit, 10 %, the final registered settings (upstream), two side by side:
    caffeinate -s -i M/.venv/bin/python M/prototype/ats_strip/run_ats.py NAME --soil loam --level 1 --n-units 1 \
      --nltol 1e-6 --cap 1800 --kr "upwind with Darcy flux" --max-dt 43.2 --precon "amesos: klu" --min-its 7 \
      --partitioner "" --kr-smooth 2e-5 --ranks 1 --concurrent 2 --kind read [--control]
  NAME = U1_loam_F1_N1_S0.1, and U2_loam_F1_N1_S0.1_control with --control.
In-house, one after another, after both ATS runs end:
    M/.venv/bin/python M/prototype/unit2d/capped_any.py 1800 OUT -- M/.venv/bin/python M/prototype/unit2d/strip9.py OUT \
      --soil loam --storm long --unit-mesh F1|F2 --n-units 1 --slope 0.1 --sheet-slope 0.1 --anchor last_nine \
      --kind read [--no-features]
  OUT = W/rung2/inhouse_loam_{F1,F2}_N1_S0.1 and the same with _control.
The pilot runs smoke_loam_F1_N1_s1 and s1c are not results. U1 and U2 are expected to reproduce their obs.dat
(sha256 ca1e0606..., fb1507b0...). The case-building code is unchanged since those runs. I report identical or not.

## 2. Is it the same case?
Same: unit mesh F1 and fill position; soil and fill parameters; 300 L of rain per unit over 0.6 d; closed base and
sides; closed subsurface at both ends; surface closed upslope (no run-on); surface outlet at the downslope edge at
x = 1 m. Start: both give the head 0.35c + 0.35 + 0.1x - zc [m] (c = cos of the slope), from the two formulas; gate G3 checks
the water.
Differs: all the declared differences of registration §3. At the outlet: in-house takes q = sqrt(S)/n h^(5/3) from
the last column; ATS uses its zero-gradient condition with slope tan (differences 2 and 3).
Not a strip unit: it starts as the last, wettest unit (table 0.75 m above the base at mid-unit; over the nine units
-0.05 to 0.75 m) and it gets no run-on, as only the first unit does. So "one ninth" is a rough yardstick.

## 3. Readings (fixed now)
Per run, fills and control: Q, storage change, surface water at the end, peak, t10, t50, t90 (against the comparator's
final outflow). Pair: H. ATS minus in-house, on F1 (same mesh, used for item 4) and on F2 (loam working mesh), with e.
Marks as the registration: volumes the larger of 2 % of the comparator's value and 0.5 L; times 0.005 d; peak 5 %.
H: the larger of 2 % of the in-house one-unit |H| on that mesh and 0.5 L.
The one comparison: does one unit alone show a gap of the size and sign of one ninth of the nine-unit gap?
  nine-unit gap / 9      Q fills    Q control    H
  against F1              -2.93       -4.72    +1.79
  against F2              -3.18       -5.61    +2.43

## 4. What each result would mean (written before the runs)
r = one-unit difference / (nine-unit difference / 9), same mesh F1. Given for Q fills, Q control and H separately.
- 0.5 <= r <= 1.5: a gap of about the per-unit size is there in one unit. This points to something each unit does
  (infiltration).
- r < 0.5, or the other sign: much smaller. This points to something that builds along the slope (run-on, routing).
- r > 1.5: one unit alone differs more than the strip's average. Then the strip takes part of it back, or this unit
  (wettest start) is not typical. This run cannot tell which.
If the three figures fall in different classes, I report that and give no single reading. No class names a cause.
Known before writing: the step 1 record's per-unit table (in-house F2) shows fill-top intake 3.8 to 4.9 L lower in ATS in every
unit, unit 0 included, with no trend along the slope. No one-unit ATS figure has been compared with an in-house one;
I found no in-house run of one sloped unit at this start without run-on.

## 5. Cost, caps, gates, record
Measured: ATS one unit 329 s (fills), 310 s (control) alone; at most about 370 s side by side. In-house, nine units:
106 s (F1 fills), 358 s (F2 control), 607 s (F2 fills); one unit has a ninth of the cells. Projection: about 15 min
in all. Cap 1,800 s per run. Mains checked as its own condition before each launch; tree clean; no tracked edit while
a run goes. ATS gates G1 to G6 as registered (rain 300 L). In-house: exit 0, not capped, worst imbalance at most
0.3 L. A failed gate gives no comparison for that pair. No rerun without Arik. The result goes into a new supplement
record, which you accept and Codex reads; the committed record is not edited. Commit only after your acceptance.

## 6. Tooling
run_ats.py, read_case.py, strip9.py and capped_any.py unchanged. Evidence for one unit: the reader's gates passed on
both pilot runs; it loops over n_units, and its x0 = 9 - n_units = 8 is what strip9 gives for last_nine; StripMesh of
one unit equals the single-unit model (unit2d/tests/test_strip9.py:69, on the level). The reader's comparator half has
not run on a real one-unit pair. If it stops, I come to you; I change nothing.
Reader calls: read_case.py W/U1... W/rung2/U1.vs_inhouse_F1.json --comparator W/rung2/inhouse_loam_F1_N1_S0.1
(and F2; and U2 against the two controls).
New: one script, W/rung2/rung2_tables.py (table of item 3, r, obs.dat identity), with a test on made-up input. It is
out of the repo during the runs and comes to you before use.

## 7. One addition with no run (yours to refuse)
Post hoc, after item 3: change of subsurface water per unit in the nine-unit pairs, ATS minus in-house, from the
existing outputs (ATS wc_soil_k + wc_fill_k; in-house dW_unit_L). It shows where along the slope the extra water is
stored. Same script, labelled post hoc. I have not computed it.
