# Registration: mesh and step screen of the no-fill control (2026-12-27)

Accepted by the reviewer with two additions, both taken. No run has started. It follows d4df945 (K2, K3) and record
f6dcf7a (part D).

## Question
At 9 units, 10 % and the long storm: does the control without fills stay within the registered marks across one
mesh level, and when the largest step is halved?

## Runs
All use `strip9.py` unchanged, through `capped_any.py`. Each command is the part D command of its control with one
change (`--storm long --n-units 9 --slope 0.1 --sheet-slope 0.1 --anchor last_nine --kind read --no-features`).
Launcher: `prototype/unit2d/control_runs.py G1 G2 G3 G4`, one after the other.
Folder: `~/parflow-runs/unit2d_control_screen/`.

| run | soil | mesh | largest step [d] | pair (under test / comparator) | screen | cap |
|---|---|---|---|---|---|---|
| G1 | loam | F1 | 0.0025 | G1 / D1 | K2 | 3 h |
| G2 | loam | F2 | 0.00125 | G2 / D1 | K3 | 3 h |
| G3 | clay | F2 | 0.0025 | D2 / G3 | K2 | 6 h |
| G4 | clay | F1 | 0.00125 | G4 / D2 | K3 | 3 h |

D1 (loam F2) and D2 (clay F1) are the archived controls of part D (f9dc404). The finer mesh is the comparator in
K2, as in the registered K2 of both soils.

Cost of the control at these settings is not measured. With fills, the same four settings took 106, 786, 4,362 and
1,866 s. The controls D1 and D2 took 358 and 409 s. The sum of the caps is 15 h.

## Readings and marks
Reader: `prototype/unit2d/reading_strip/read_control.py`. It reads a pair only if both runs pass the gates and their
saved settings and code files differ in nothing but the change of the table above.

Gates K0, K4 and K5 (`strip_gates.py`, unchanged) on G1 to G4, D1 and D2.

The pairs are read with the functions and marks of `read_strip.pair_e`, without S_f max, psi_b max and t95. These
three do not exist without fills. 78 readings stay: per unit F, C + I, water passed on and X out at two times (72),
and the outlet (6). In a control, F and X out are sums over the footprint where a fill goes. They are exchange
totals, not parts of the rain.

Marks, on the comparator: volumes the larger of 2 % or 0.5 L/m, times 0.005 d, peak 5 %.
K2 passes with no reading over 1 mark. K3 passes with no reading over 0.25 mark, at largest steps of 0.00125 d
(under test) and 0.0025 d (comparator).

## Outcome words, per soil
- Both screens pass and all runs are valid: "Control screened at nine units."
- Otherwise: "Control screen not passed", with the readings over their marks, or the failed gate.
Neither word amends the K0-K5 statement of f6dcf7a.

## Rules
- Arik approves the run table before the first run.
- The reading file, the launcher, their tests and this page are committed before the first run. Tests come first.
- Test before any run: the reader gives exactly 78 readings on D1 against D1, all with e = 0. On a pair with fills it
  gives the same e as `read_strip.pair_e` for those 78 keys.
- The record of this check goes to Codex and to the reviewer before it is committed. The outcome word is printed with
  the largest e and its reading for each pair, pass or not.
- Clean tree, mains power, one run at a time, fresh folders. No rerun without Arik.
- A capped or stalled run gives no reading for its pair.
