# Registration: the loam chain on a fourth mesh, to completion (2026-12-19)

- Written by the reviewer (pids-5d). Approved by Arik, 2026-12-19 ("Proceed as recommended", his answer to the reviewer's
  recommendation: "a loam mesh study to completion: the long-storm chain on the fourth mesh with a cap that lets unit 9
  finish (about 75 minutes expected), read against a rule fixed beforehand").
- It follows the chain test (registration `2026-12-19-in-house-unit-chain-registration.md`, 48e5bd2; record
  `validation/sanity/unitchain_test__2026-12-19.md`, a917594). Terms, constructions, marks and gates H0 and H5 are that
  registration's unless this page says otherwise.
- This is a supplement. **It changes no outcome of the chain test**, whose registered loam outcome stays "Mesh or step
  dependence not excluded".

## 1. Question

In the chain test the loam long-storm chain (CHAIN-9) failed the mesh screen H3 on 23 of 105 readings: the change from F1
to F2 was larger than the change from F0 to F1, and over a quarter of the mark. The diagnosis run at F3 (C11) was capped in
unit 9.

Question: for the loam long-storm chain, with F3 complete, is the working mesh F1 within the mark of F3 on every gated
reading, and is the change shrinking from F2 to F3, so that an estimate of what remains beyond F3 still leaves F1 inside
the mark?

## 2. What has been seen already (stated before the rule is fixed)

- C11 completed units 1–8 at F3. Their F3 readings (88 of the 105) are in `~/parflow-runs/unit2d_chain/read_c11_v3.json`
  and were seen by the builder, the reviewer and Arik: on the 16 of H3's failed readings that C11 reached, |F3 − F2| is
  0.42 to 0.50 of |F2 − F1|.
- **The rule of §4 is therefore written with those 88 readings known.** Only the 17 readings of unit 9 and of the chain's
  end (the outlet's outflow at both reading times, peak, t10, t50, t90; unit 9's eleven) are unseen. The record must repeat
  this, and must report the outcome for the 17 unseen readings separately from the 88.
- **The overall outcome is already implied by the 88 known readings** (found by Codex's read of this page, confirmed by the
  reviewer from `read_c11_v3.json`). Under §4's rule, with C11's values: M1 fails on t95 of units 2–8 (D = 0.00542 to
  0.00544 d against the 0.005 d mark; F0 … F3 for unit 4: 0.22241, 0.21752, 0.21398, 0.21211 d), and M3 fails on t95 of
  units 1–8 (unit 1: (D + r) / mark = 1.03; units 2–8: 1.50 to 1.53). The other 80 known readings pass M1–M3; M2 passes on
  all 88. So if C12 completes and reproduces C11's units 1–8, the outcome is **"F1 not within the mark of F3"**, whatever
  unit 9 shows. The rule is not changed to avoid this. The run completes the evidence: unit 9 and the chain's end, which
  hold 7 of H3's 23 failed readings.
- Because the overall outcome is known, the record also reports M1–M3 **by class of reading**, the classes fixed here (and,
  like the rule, fixed with 88 readings known): volumes (F, C + I, passed on, gross X out; the outlet's outflow), fill state
  (S_f max, ψ_b max), times (t95; t10, t50, t90), and the peak. The class results are reported facts; the outcome of §4 is
  read on all 105.

## 3. The run

- **C12:** CHAIN-9, loam, long storm (0.6 d rain, 0.3 d after), every unit at F3, the registered step settings, the code
  of the chain test's read runs (`curves.py`, `model.py`, `solver.py`, `meters.py`, `readrule.py` byte-identical to
  765a855; `series_runon.py`, `unitrun.py` as at a917594). A whole new chain from unit 1; C11's units are not
  reused as inputs. `chain9.py` holds its own 3,300 s deadline with no argument for it: it may change only to take the
  deadline as an argument, its default and every other line unchanged; a test must show that 7,200 s reaches the chain's
  internal deadline.
- Alone on the machine, on mains power, cap **7,200 s**. Expected about 3,600 s (C11's units 1–8 took 3,110 s). One
  attempt. No other solver run belongs to this package. Its budget is its own: 7,200 s of process wall, apart from the
  chain test's ledger (18,274 s of 25,200 s used), which is closed.
- Comparators, already archived and not rerun: C5 (F0), C1 (F1), C6 (F2).
- Apart from that argument, only the driver may change, to add the step (committed alone, with its test, before the
  launch). The reader and its gate function are written, tested, accepted by the reviewer and committed **before** C12 is
  launched. After the launch they may be corrected only to implement this page's rules as written; the committed form is
  kept, both forms are run, both classifications are reported, and if they differ the reviewer states which follows this
  page and why before the record is accepted.
- **C12 against C11:** units 1–8 are expected to reproduce C11's exactly. If any reading of units 1–8 differs from C11's
  beyond 1e-9 relative, the record is held until the difference is explained; the gates are then read on C12's values.

## 4. Readings, gates and outcome

Readings: the 105 gated readings of H3 for loam long (per unit: F, C + I, passed on, gross X out at 0.6 d and 0.9 d, S_f
max, ψ_b max, t95; the end: outflow at 0.6 d and 0.9 d, peak, t10, t50, t90, crossings against the run's comparator final
as H3 read them, the comparator now being F3). Marks, as registered at 48e5bd2 with F3 as comparator: for volumes and
S_f max, 2 % of the F3 value or 0.5 L/m, whichever is larger; 5 % of the F3 peak for the peak rate; 0.005 d for times;
0.005 m for ψ_b max. If this sentence and 48e5bd2 §3 differ for any reading, 48e5bd2 §3 holds. t95 "not reached" is a value, as registered; an absent or non-finite required value fails.

For a reading with values v0, v1, v2, v3 at F0 … F3: d21 = |v2 − v1|, d32 = |v3 − v2|, D = |v3 − v1|.

| Gate | Rule |
|---|---|
| M0 | C12 completes under its cap, passes H0 (unit and fill balances, every transfer, the chain balance) and H5 (no step under 1e-7 d after a failed attempt) |
| M1 | D ≤ the mark, for each of the 105 readings |
| M2 | d32 ≤ d21, or d32 ≤ a quarter of the mark, for each of the 105 |
| M3 | for each of the 105: if d32 ≤ a tenth of the mark, the remainder is taken as r = 0 (a tolerance convention of this page, not the geometric estimate). Otherwise ρ = d32 / d21 must be under 1 (ρ ≥ 1 or d21 = 0 fails), and r = d32 · ρ / (1 − ρ). Then D + r ≤ the mark |

M3's r is the sum of a geometric series continued from one ratio. It is an estimate, not a bound: the three changes of a
failed reading are not monotone (the second is larger than the first), so the asymptotic range is not demonstrated, and one
ratio cannot demonstrate it.

Outcome, first row that applies:

| Outcome | Condition |
|---|---|
| Incomplete | M0 fails |
| F1 not within the mark of F3 | M1 fails on any reading |
| Change not shrinking | M2 fails on any reading |
| Estimate unavailable or leaves the mark | M3 fails on any reading (no contracting ratio, or D + r over the mark) |
| F1 inside the mark by estimate (loam, long storm) | M0–M3 pass |

Reported, not gated: every reading's four values, d10, d21, d32, D, ρ, r and (D + r) / mark; the same per-unit increments
of passed-on water as the chain record's §5; whether C12's units 1–8 reproduce C11's units 1–8 (identical or not, largest
difference); wall time per unit; failed attempts, fallback uses, smallest step after a failed attempt, landing shares.

## 5. What it cannot show

- One soil, one storm (loam, long). The two-storm case and clay are not run at F3.
- The strip is not run at F2 or F3: this says nothing about a converged strip, nor about chain against strip beyond F1.
- The step check (H4) is not repeated at F3.
- "Inside the mark by estimate" is the wording of the outcome; it is not "converged", and the record may not say so.
- 88 of the 105 readings were known when the rule was written (§2).

## 6. Stop rules and conduct

1. No tracked file is edited or committed while C12 runs.
2. If C12 is capped, fails or is interrupted, there is no second attempt without Arik.
3. The builder reports to the reviewer after the run and before any record text; the reviewer checks the readings from the
   raw files independently; Codex reads the record before it is accepted.
4. Record: `validation/sanity/unitchain_loam_mesh__<date>.md`, with a STATUS §5 line worded by the reviewer.
5. No diagnosis run. A failed gate is reported as it stands.

## 7. Codex's read of this registration

Accept with changes; five findings, all taken, the first confirmed by the reviewer's own computation.

| Finding | Taken in |
|---|---|
| The 88 known readings already imply M1 failures (t95, units 2–8) and M3 failures (t95, units 1–8): the outcome is known if C12 reproduces C11; reproduction was report-only | §2 (stated, with the class reporting); §3 (hold on a difference) |
| `chain9.py` has its own 3,300 s deadline; the budget of the chain ledger cannot hold a 7,200 s reservation | §3 |
| The peak's mark was not stated | §4 |
| The reader-correction exception left discretion after the result | §3 |
| r = 0 under a tenth of the mark is a convention, not the estimate; an unavailable estimate needed naming | §4 |

Codex did not read the text after these changes.
