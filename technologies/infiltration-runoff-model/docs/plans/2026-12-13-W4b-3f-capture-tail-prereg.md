# W4b-3f pre-registration — the capture residual's tail under G4 (archive only)

**Date:** 2026-12-13, registered before any build or reading of this package.

**Decision.** Arik, 2026-12-13: "Capture-tail diagnostic". W4b-3e (record `validation/sanity/W4b-3e_capture_budget__2026-12-13.md` with
its §9 integration) found that with 32 evaluations A3 still stops on flags at 0.4374 d: its 39 booked flags are capture-limited and end
at 1.0–4.6 times the 1e-7 m³ tolerance; A1's later 168 flags end at 2.6–11.5 times. This package reads, from W4b-3e's sealed archive
alone, how the capture residual moves over those 32 evaluations -- whether it flattens, contracts slowly or oscillates -- and how its
size compares with the host's own water-balance residual and with the volume it books. No model runs.

**Parents.** W4b-3e (G4, the archive `~/parflow-runs/w4b3e/`, its correction record `W4b3e_SA_correction.json`, the driver
`parflow/cases/w4b3e.py`: the stream reader, the flag residuals); W4b-3d (M47's books, `gaps`); W4b-2d (M47's tolerance 1e-7 m³);
the host's ledger (`parflow_host.ledger_row`: resid = net_top_in + source_in − dS − dPond − overland_out, m³; resid_ss = resid − dS_ss).

**Status:** DRAFT FOR REVIEW when committed (`9245bf2`). **Amended 2026-12-13** on Codex's prereg review (§10; "Amend before building"); where §10 and the text above differ, §10 governs. **Amended again 2026-12-13** on Codex's second prereg review (§11; "Amend again before building"); §11 governs over §10 and the text above. The order: this registration, a Codex prereg review, the amendments, Arik's call, the
build (tests first), B, the reading (stage A), the record, Codex's landed review, Arik's call.

## 0. What I know before this registration

From W4b-3e's record and correction record: per booked flag, its terminal head residual and capture residual (recomputed from the
vectors) and their classification at its end and its eighth evaluation -- A3: 39 flags, all capture-limited at the end (1.013e-7 to
4.564e-7 m³, median 2.335e-7), at the eighth 25 capture-limited and 14 both; A1: 169 flags, the first (chunk 17) head-limited, the other
168 capture-limited at the end (2.574e-7 to 1.153e-6 m³, median 8.934e-7) and at the eighth; the continuation counts (A3 155, of which 59
committed before 32; A1 521, 179); A3's drywell full at the terminal evaluation of all 39 flags. From W4b-3d: BM's root-114 quarter
decreased by about 3–4 % per evaluation near the tolerance and converged at its 31st. **Not read:** the capture residual at evaluations
9–31 of W4b-3e's flagged attempts, any host balance residual of W4b-3e, and any control attempt's trajectory.

## 1. Questions

- **Q1:** over the last 16 of a flag's 32 evaluations, does the capture residual E flatten, decrease slowly, or oscillate?
- **Q2:** is E at a flag's end larger than the host's own water-balance residual for the same evaluation (the domain's |resid_ss| over
  its two pieces), and how large is it against the capture it books at the gap segment?
- **Q3 (reported):** do the continued attempts that converged before 32 (the controls) show the same tail before they converge?

## 2. The material

- **Read only, sealed and verified before reading:** W4b-3e's archive `~/parflow-runs/w4b3e/` -- A3's and A1's streams (`iterates.jsonl`),
  their `coupled.npz` (rows, piece rows, rejected rows and rejected piece rows), their seals; the correction record and its seal.
- **The populations, frozen by attempt id from the correction record before any feature:** F3 = A3's 39 booked flags; F1 = A1's 168
  capture-limited booked flags (A1's head-limited first flag apart, reported); C3 = A3's 59 continued attempts committed before 32; C1 =
  A1's 179.
- **A fresh output archive:** `~/parflow-runs/w4b3f/` (small; every record written once and sealed).

## 3. The readings

**A-1, per attempt:** E_i = max over segments of |A_i − T_i| from the vectors (W4b-3d's `gaps`) for every evaluation; the gap segment
per evaluation; the head residual r_i.

**A-2, the tail (F3, F1):** the 15 ratios E_{i+1}/E_i for i = 17..31; their geometric mean ρ = (E_32 / E_17)^(1/15); the number n_up of
ratios above 1; the projected evaluations to the tolerance n* = ceil(ln(1e-7 / E_32) / ln ρ) when ρ < 1 (reported). **The label, in this
order:** "not read" (a non-finite E or E_17 = 0); "oscillating" (n_up ≥ 5); "flat" (ρ ≥ 0.99); "slow" (0.95 ≤ ρ < 0.99); "contracting"
(ρ < 0.95). At ρ = 0.99 a residual of 2.3e-7 m³ needs about 83 more evaluations; at 0.95 about 17.

**A-3, the scale (F3, F1):** at the flag's last evaluation, the host's balance residual H = Σ over the evaluation's two piece rows of
|resid_ss| (m³), joined to the evaluation by its host run key from the booked and rejected inventories; the ratio E / H; the capture R
at the gap segment and E / R. **The label:** "within the host's noise" (E ≤ H), "within 10×" (H < E ≤ 10 H), "above" (E > 10 H), "not
read" (no row joined).

**A-4, the controls (C3, C1):** E at the eighth evaluation, the evaluation at which the attempt converged, the ratios over its last
min(8, n − 8) evaluations (reported, not labelled).

## 4. Predictions (registered; separate from the readings)

| | prediction | basis | hit | miss | unscored |
|---|---|---|---|---|---|
| P1 | at least 30 of F3's 39 read "slow" | BM's root-114 tail (§0) | ≥ 30 "slow" | ≥ 10 read otherwise (not "not read") | otherwise |
| P2 | at least 84 of F1's 168 read "flat" or "oscillating" | their residuals end further from the tolerance than A3's after the same 32 evaluations | ≥ 84 | ≥ 85 read "slow" or "contracting" | otherwise |
| P3 | at least 30 of F3's 39 read "above" (E > 10 H) | the host's tolerance (×0.001) | ≥ 30 "above" | ≥ 10 read "within the host's noise" or "within 10×" | otherwise |

A demonstrated counterexample is a miss before any "unscored"; "not read" is never a counterexample.

## 5. What is built (tests first)

The driver `parflow/cases/w4b3f.py`: the population freeze from the correction record; the per-evaluation E from the vectors; the tail
statistics and labels; the row join and the scale labels; the controls' report; the scoring; the binding (the source closure, W4b-3e's
sealed archive verified before reading, the frozen populations); B (the package tests, the network suite, the cases suite with
archive-local temporary directories; the executable guard is not needed: no native run). Synthetic tests before the code.

## 6. Order, costs and conduct

**Order:** the build → B (about 3 h) → stage A (minutes) → the record → Codex's landed review → Arik's call. **Conduct:** as in W4b-3e:
launches gated on AC; tests first; records written once and sealed; the source read only; a continuation after a failure is Arik's call.
**Disk:** about 15 GiB are free; B's pytest temporary directory needs up to about 77 GB at its peak -- B cannot run until space is freed
(Arik's call), or B runs the package tests and the cases suite only, with the network suite's result taken from W4b-3e's B at the
same coupler code (a registered option for Arik to choose at the build call).

## 7. Out of scope

Any model run; any change of tolerance, budget or delivery; A2 and A4 (no flags); the head-limited flag of A1 beyond its report.

## 8. Limits

- **Secant ratios** of a coupled iteration (the heads, the network and the host move too), not a contraction rate of a map.
- **One archive**, G4 at L1, these constructions, initial states and forcing.
- **H is the whole domain's balance residual**, not a per-segment capture error; it bounds the host's bookkeeping noise only roughly.

## 9. Deviations

None.

## 10. Amendments before the build (Codex's prereg review, 2026-12-13)

The review: `validation/sanity/W4b-3f_prereg_critical_review__2026-12-13.md` (untracked; sha256 d72909db5c36235e...; "Amend before
building"; 2 P1, 5 P2). Where this section and §0–§9 differ, this section governs. The review computed no registered reading; its
feasibility audit found every evaluation's M47 vectors and head residual finite and sized, and every evaluation joined to one row and
pieces 0 and 1.

### 10-1 The scale is descriptive (finding 1)

H is renamed **"the sum of absolute domain balance residuals"** (Σ over the evaluation's two piece rows of |resid_ss|, m³); it is a
whole-domain magnitude, not a bound on a segment's capture error. **The labels become neutral:** "E ≤ H", "H < E ≤ 10 H", "E > 10 H",
"not read". **Added, as variation and scale only:** at the terminal-selected segment, the capture changes |R_i − R_{i−1}| over the window
(under M47 A_{i+1} = T_i, so the gap itself is a capture change: they are not independent); the pond volume at its sump cells (W_start_m ×
cell area, summed, per piece) at the last evaluation and E over it. **Reported apart:** the evaluation's KINSOL summary from its host
record (`fnorm` is printed as an L2 norm, not the stopping norm); neither it nor the ×0.001 tolerance factor bounds a segment volume.
P3 reads "E > 10 H" as a magnitude comparison only.

### 10-2 The tail labels (finding 2)

Evaluation i = `it` + 1. Over the window i = 17..32: the net rate ρ = (E_32 / E_17)^(1/15) and the late rate ρ_late = (E_32 / E_24)^(1/8),
the early rate ρ_early = (E_24 / E_17)^(1/7); the steps ΔE_i = E_{i+1} − E_i (i = 17..31), those with |ΔE_i| ≤ 1e-12 m³ negligible; n_rev =
the number of sign changes in the non-negligible steps. **The label, in this order:** "not read" (any E_i non-finite or zero in the
window); "growing" (ρ ≥ 1); "oscillating" (n_rev ≥ 4); "flat" (ρ_late ≥ 0.99 and ρ_early ≥ 0.99); "late plateau" (ρ_late ≥ 0.99 and
ρ_early < 0.99); "slow" (0.95 ≤ ρ_late < 0.99); "contracting" (ρ_late < 0.95). The bins are operational, frozen here; the continuous
statistics are reported. **Also reported:** the terminal-selected segment's signed gap, capture and target series, the maximiser's
switches; n* = ceil(ln(1e-7 / E_32) / ln ρ_late) only as an extrapolation assuming the late rate persists.

### 10-3 The populations (finding 3)

**F3:** every flag in the correction record's `flags["A3"]` (39). **F1:** the entries of `flags["A1"]` whose end limitation is "capture"
(168); the head-limited first flag is reported apart. **C3, C1, from the sealed streams:** attempts with exactly one accept and one commit,
unflagged, 9 to 31 evaluations, whose accepted evaluation has r ≤ 1 and E ≤ 1e-7 m³; discarded attempts and commits at evaluation 32
excluded. Each population frozen as (arm, attempt id, k, attempt) before any feature, its count asserted (39, 168, 59, 179); no
substitution after missing evidence.

### 10-4 B runs the full network suite (finding 4)

The coupler and the host match W4b-3e's B; `w4b3e.py` and the tests changed after it. **B runs the package tests, the full network suite
and the cases suite on the frozen source.** The disk (about 15 GiB free) is Arik's call at the build: free space first, or the network
suite in predeclared batches -- one batch per test file in sorted order, each with its own archive-local temporary directory removed after
its record, the union of the batches' collected test nodes equal to the full suite's collection (asserted), and B failing if a batch
fails, crashes or cannot run.

### 10-5 The validity contract (finding 5)

Every attempt's evaluations contiguous and unique (`it` 0..n−1); the maximiser's tie to the lowest index; segments by the stream header's
sids. **The join:** each evaluation's host run key owns exactly one aggregate row and exactly two piece rows (pieces 0 and 1), from the
booked and rejected inventories (W4b-3d's coverage contract); otherwise its H is "not read" -- a partial pair is never summed. A zero or
non-finite H, R or pond volume makes its ratio "not read". No attempt is dropped.

### 10-6 The controls' window (finding 6)

For a control of n evaluations: m = min(8, n − 8) **transitions**, the ratios E_{i+1}/E_i for i = n − m .. n − 1; its eighth-evaluation
limitation (head, capture, both), its depth and n. **A common summary for flags and controls:** ρ_8 = (E_n / E_8)^(1/(n − 8)). The
controls are selected by their convergence; they are descriptive, not matched evidence for a mechanism.

### 10-7 The scoring and what the predictions can show (finding 7)

**The order:** the binding and the populations verified; each statistic's availability; the labels; per prediction, the counts of
successes, contrary cases and "not read" against its fixed denominator (39 or 168); the miss threshold, then the hit threshold, otherwise
unscored. One contrary attempt is not a miss. **P1:** success "slow"; contrary any other label but "not read"; hit at ≥ 30, miss at ≥ 10.
**P2:** success "flat", "late plateau", "oscillating" or "growing"; contrary "slow" or "contracting"; hit at ≥ 84, miss at ≥ 85. **P3:**
success "E > 10 H"; contrary "E ≤ H" or "H < E ≤ 10 H"; hit at ≥ 30, miss at ≥ 10. These are outcome-informed, conditional forecasts on
an archive whose terminal values were seen (§0), not independent validation. An exposure log (what was printed before the reading) is
kept in the build readings.

## 11. Amendments before the build (Codex's second prereg review, 2026-12-13)

The review: `validation/sanity/W4b-3f_prereg_critical_review2__2026-12-13.md` (untracked; sha256 f49d59e62138f898...; "Amend again before
building"; 2 P1, 4 P2; of the first review's 7 findings, 4 resolved and 3 partly). Where this section and §10 or the text above differ, this
section governs. The review computed no registered reading; it reproduced the populations (39, 168, 59, 179) from the raw streams.

### 11-1 The tail labels, completed (finding 1)

Over i = 17..32 with ρ, ρ_early, ρ_late and the steps ΔE_i as in §10-2 (negligible: |ΔE_i| ≤ 1e-12 m³). **The trend label, in this
order:** "not read" (any E_i non-finite or zero in the window); "stationary" (all 15 steps negligible); "growing" (E_32 − E_17 > 1e-12 m³);
"late rebound" (E_32 − E_24 > 1e-12 m³); "flat" (ρ_late ≥ 0.99 and ρ_early ≥ 0.99); "late plateau" (ρ_late ≥ 0.99 and ρ_early < 0.99);
"slow" (0.95 ≤ ρ_late < 0.99); "contracting" (ρ_late < 0.95). After "growing" and "late rebound" are excluded, ρ_late ≤ 1 up to the
negligible band. **"Oscillating" is a separate flag** (n_rev ≥ 4), reported with every label and independent of the trend.
**P1:** success "slow"; contrary every other trend label except "not read". **P2:** success a trend label in {stationary, growing, late
rebound, flat, late plateau} or the oscillating flag; contrary "slow" or "contracting" without the oscillating flag. Thresholds as §10-7.

### 11-2 KINSOL per piece (finding 2)

The aggregate host row carries the last piece's `native` record only. The KINSOL evidence is the two joined piece rows' `native` records,
each with its piece identity: its total nonlinear iterations, failures, steps and the last `fnorm` (an L2 norm, not the stopping norm) and
return code. No combined summary; no residual norms are added.

### 11-3 The arithmetic domains (finding 3)

**The extrapolation** n* = ceil(ln(1e-7 / E_32) / ln ρ_late) is computed only when E_32 > 1e-7 m³ and 0 < ρ_late < 1; it reads "no finite
crossing" when ρ_late ≥ 1 and "unavailable" otherwise. **The controls:** a ratio E_{i+1}/E_i is available when E_i is finite and positive
and E_{i+1} finite (a zero numerator gives 0); ρ_8 when E_8 is finite and positive and E_n finite. An unavailable transition ratio does not
remove the endpoint summaries.

### 11-4 The availability of each quantity (finding 4)

**E:** every consumed vector (A, T, R) finite with its length equal to the stream header's number of unique sids, else the evaluation's E
"not read". **E/H** is available when H is finite and positive. **The scale label** is available when E and H are finite (H ≥ 0): with
H = 0 and E > 0 it reads "E > 10 H". A missing or non-finite H makes the label "not read". Missing R or pond evidence never affects E/H or
its label. **The populations' raw events:** exactly one accept and one commit per member attempt (duplicates in the raw stream are
invalid evidence, not overwritten).

### 11-5 The capture change and the pond scale, indexed (finding 5)

Under M47's unrelaxed update A_i − T_i = T_{i−1} − T_i with T_i = max(R_i + c, 0); it equals R_{i−1} − R_i only while the carry is unchanged
and the clipping inactive (both reported). **The capture change** is |R_i − R_{i−1}| at the terminal-selected segment's index for the 15
within-window transitions i = 18..32. **The pond scale:** the case's segment-to-sump mapping and cell area from W4b-3d's `construction`
(bound in the source closure), validated against the archived M49 cells (the segment's sump cells among them); per piece, Σ W_start_m ×
area over the segment's sump cells indexed through `m49.cells`, and E over each piece's volume; a segment without sump cells reads "no
sump cells"; a missing M49 block "not read".

### 11-6 B's scope (finding 6)

B's network suite includes two native ParFlow regression toys (`test_parflow_host`, `test_w4b_extensions`); they are permitted. **The
executable and library guard returns** (W4b-3d §14-1: B refuses before the suites without them; `PARFLOW_DIR` set). **The allowed skips are
frozen:** `test_v1c_a2_weakest_rung_registered_failure` and `test_band_mapping_preserves_hydrostatic_equilibrium`; any other skip, a failure
or a collected node without an execution outcome fails B. With the disk freed (170 GiB free after Arik's cleanup of the unbound archives'
ParFlow outputs, 2026-12-13), B runs the suite unbatched when at least 100 GiB are free at its start, otherwise in the §10-4 batches with
the node assertion. §7's "any model run" refers to this package's readings, not to B's regression toys.

## 12. Build readings (2026-12-13, before B)

The build ran on Arik's "Build now" (2026-12-13), tests first.

- **The driver** `parflow/cases/w4b3f.py`: tests `12a28c9`, code `d62e55c`. **One test correction after the code:** G8b built its modified
  series with `dict(E, **{12: 0.0})`, which Python refuses for integer keys; it now copies and assigns. G11 (on the archive) reproduces the
  populations' counts 39, 168, 59, 179 with the seals verified and the raw events unique.
- **A crash-only run of stage A's computation** on W4b-3e's archive, before B: it runs and serializes; I printed only its key names, the
  population gate (pass; 39, 168, 59, 179) and how many members of each population were read (all). **The exposure log:** no label, rate,
  ratio, H, pond scale, KINSOL value or prediction was printed or read.
- **The disk:** Arik's cleanup (2026-12-13) deleted 122.9 GiB of ParFlow binary outputs from the 41 archives that no current inventory or
  package reads (manifests in each archive; summary `~/parflow-runs/DELETED_pfb_summary__2026-12-13.json`); W4b-3e's archive was not
  touched. With more than 100 GiB free, B runs the network suite unbatched (§11-6).
- **Static audit:** ruff finds no undefined name in `w4b3f.py`.

## 13. Deviations after the build

### 13-1 B failed on two errors of mine; U11 skipped while its deleted inputs are absent; a fresh B (2026-12-14, Arik's call)

**What happened.** Attempt 1 (`~/parflow-runs/w4b3f/`): B ran on AC (2.99 h). The cases suite passed (207 of 207). Two failures:
- **My driver defect:** `_collected` counted the collected test nodes by node-id lines, but this pytest prints per-file counts under
  `--collect-only -q`; it found 0 nodes for the package and network suites, so their outcome check failed (32 and 2,023 outcomes).
- **My cleanup's scope error:** `test_w4b2q::test_U11_the_resolved_budget_reader_given_r3_reproduces_w4b2a_s_r3_budget` failed: it reads
  the `overlandsum` `.pfb` files of W4b-2r's R3 run (`~/parflow-runs/w4b2r/R3/runs/...`), which the 2026-12-13 cleanup deleted (its
  manifest `~/parflow-runs/w4b2r/DELETED_pfb_manifest__2026-12-13.json`). I had classified archives as unbound by the comparator inventory
  alone, not by what the test suite reads. The suite reads six more of the cleaned archives (w4b2y, w4b2a, w4b3b_a2, w4b2m, w4b2h, w4b2e);
  those tests passed (they read records, streams and `coupled.npz`, which the cleanup kept).

**Arik's call (2026-12-14): "Skip U11, fix, fresh B".** (1) `_collected` counts both formats (node ids, or per-file counts), tests first.
(2) U11 skips only when its R3 `overlandsum` files are absent and the deletion manifest exists, and it joins W4b-3f's frozen allowed skips;
U11's coverage (W4b-2q's resolved-budget reader on R3) is lost, and the record states it. (3) Attempt 2 in a fresh archive
`~/parflow-runs/w4b3f_a2/`. Nothing registered about the readings, the populations or the scoring changes.

### 13-2 Stage A refused on my trace scope; the seals checked before the trace; the construction's input bound; a fresh B (2026-12-14, Arik's call)

**What happened.** Attempt 2 (`~/parflow-runs/w4b3f_a2/`): B passed on AC (3.08 h; the package tests 35 of 35, the cases suite 207 of 207,
the network suite 2,020 passed and the three frozen skips of 2,023 collected, unbatched with 200 GB free; the source frozen; the manifest
passed). Stage A then refused before it saved anything: "refused: 1860739 untracked inputs (first .../validation/sanity/reference_series/
bp1_2s_open.npz)". **The cause, two defects of mine in the binding, not in the reading:**
- **The trace's scope.** `stage_A` traced every file opened inside `read_archive`, and `populations()` verifies W4b-3e's seals there.
  The A3 and A1 seals cover their whole run directories (`A3`, `A3_ctl`: 390,840 files; `A1`, `A1_ctl`: 1,469,904), so their
  verification read every file under them, and the trace counted those reads as the reading's inputs. B's manifest binds the seal files
  (their digests), not every file a seal covers, so `assert_traced` refused them.
- **An unbound input.** The case construction (`d3.construction` → `w.chain`) reads one tracked repo file,
  `validation/sanity/reference_series/bp1_2s_open.npz`; it is neither in the source closure (Python modules and tests) nor in the bound
  files.
- **Why the build did not find it:** no test ran stage A's trace check on the archive, and §12's crash-only run did not run the check.

**The diagnosis (read only; the exposure log).** A diagnostic run of `read_archive` under the trace printed only the traced paths grouped
by location and its time (1,612 s; 1,860,749 paths, 10 of them bound files, the rest under the sealed run directories and the one repo
file); a trace of the construction alone printed the one path. No label, rate, ratio, H, pond scale, KINSOL value or prediction was printed
or read.

**Arik's call (2026-12-14): "Repair + fresh full B".** (1) Stage A verifies W4b-3e's seals **before** the trace starts, with the same
checks (`verify_run` for A3 and A1, the correction record's seal), and refuses unless all pass; the trace then wraps the reading alone,
which takes the verified verdicts and does not verify again. The registered requirement (§2: sealed and verified before reading) is
unchanged. (2) `bp1_2s_open.npz` joins the bound files (a mandatory comparator, its digest frozen in B's manifest). (3) Tests first: the
order (the seals, then the trace, then the reading; a failed seal refuses before the trace) and the construction's traced reads within
the bound files and the source closure. (4) A fresh full B, then stage A, in a fresh archive `~/parflow-runs/w4b3f_a3/`. Attempt 2's
archive keeps its passed B and the refusal's log. Nothing registered about the readings, the populations or the scoring changes.

**§13-2's build readings (2026-12-14, before attempt 3's B).** Tests `97c655d` (G13, G14, G14b; all three failed before the fix, G13 on
the unbound npz), fix `fbcc7fa`; `test_w4b3f` exit 0. **A timing run** of the reading with the seal checks replaced by passes (the code
before the fix; read only) printed its time and its traced paths only: 1,141 s; 6 paths, the 5 W4b-3e files it reads (both streams,
both `coupled.npz`, the correction record; all bound) and `bp1_2s_open.npz` (bound by the fix). So the seal checks took about 470 s of
§13-2's 1,612 s and the reading itself the rest; a test of the trace on the whole archive (about 19 min) is not added to the package
tests. The exposure log: no reading value printed or read.
