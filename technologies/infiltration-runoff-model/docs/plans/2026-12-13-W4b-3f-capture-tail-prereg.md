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

**Status:** DRAFT FOR REVIEW when committed. The order: this registration, a Codex prereg review, the amendments, Arik's call, the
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
