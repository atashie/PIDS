# W4b-1e — the Codex review of the registration, integrated (2026-10-02)

**What this is.** Codex reviewed the W4b-1e pre-registration at commit `a7d9b80`
(`validation/sanity/W4b-1e_prereg_critical_review__2026-10-02.md`, Codex's file, untracked) before anything was built or
run. This record reproduces every number of the review from the named archives and the network solver, and lists the
amendments made to `docs/plans/2026-10-02-W4b-1e-capture-timing-prereg.md` (its §8; the originals kept with markers).
**Nothing has been built or run; no gate has a value.** The registered prediction, every threshold and every physical
setting are unchanged.

**Sources.** `~/parflow-runs/w4b1d/V2b_{L1,L2,L4}/coupled.npz` (W4b-1d, immutable): `times`, `network_inflow` (the
delivered volume per chunk, m³), `spill` (m³ per chunk), `exchange_wet` / `return_seg` (m³/d), `V_seg`, the host `rows`
(`dt`), `coupler_ledger`, `ledger`. `network/pids_network/sidecar/coupler.py` (`_host_step`, `_readback`,
`_archive_iterate`, the ledger), `network/pids_network/solver.py` (`NetworkSolver.step`), `parflow/cases/w4b_ladder.py`
(the boundary `STORM + 1e-9`). The storm here is t_end ≤ 0.6 + 1e-9 d; the capture of chunk k = the delivery of chunk
k + 1; the last chunk's capture = the ledger's `pending`.

## 1. The findings, reproduced

| # | Codex's finding | Reproduced here (every number read as stated above) | Amendment (prereg §8) |
|---|---|---|---|
| 1 HIGH | Δ_H = E(C_L4, Ψ_L4) − E(C_L1, Ψ_L1) is a joint capture-and-pressure effect; prescribing both removes the feedback paths, so a small handoff effect does not show the lag irrelevant in the coupled system; the decision does not require the ratio prediction. | A reading of the registration's text (§2.1 lines 104–111, §2.3 line 138, §3 outcome 2): correct as read. | §8-1: the history named joint; two crossed-history cases `CL1_PL4_SL4_lag`, `CL4_PL1_SL4_lag` added (a 2 × 2 at S = L4, lag), the attribution Δ_C / Δ_Ψ / interaction reported with a labelling rule; outcome 2 renamed "history dependence; small direct handoff effect on these prescribed histories" and its consequence reworded (does not justify M20; the lag not shown irrelevant; the capture law a candidate); the prediction stands under the new name. |
| 2 HIGH | The network-only re-solve leaves the provisional overflow and exchange in the host: a conservation defect (E_old − E_new) + (O_old − O_new); the 7 L counterexample gives a 3 L spurious gain; the converged branch's 1 mL per segment is up to 18.943 L over 997 chunks. | **Reproduced on `NetworkSolver`** (one blocked segment, n_f · w · L · D = 0.007 m³, 20 sub-steps, dt 0.01 d): C = 10 L → V_end 7.000000 L, overflow 3.000000 L, room 7.000000 L; the re-solve with D = 3.5 L → V_end 3.500000 L, overflow 0; the host −0.500 L, the network +3.500 L, **combined +3.000 L**. `_host_step` adds the provisional `overflow_rate` to the host's top flux (`extra[tgt]`) and the `accepted` exchange to `src` before the read-back (confirmed in the code). 19 × 1e-6 × 997 = 0.018943 m³ (arithmetic). | §8-2: the reconciliation made TWO-SIDED (the network re-solved under D, the host restored and re-run under the drain request D with the re-solve's O′ and E′; consistent iff D′ = D within 1e-9 m³; else halve; at the limit FLAGGED with `reconcile_gap_m3` booked, signed and absolute, counted in CC-0); the pass also removes the converged branch's tolerance gap; B6a–B6c added with joint host / network meter assertions; C ≈ 15 min. |
| 3 MEDIUM | The storm delivery is not the storm capture: captured 1015.148 / 1220.939 / 1373.118 L, pending at rain-off 3.329 / 2.310 / 0.582 L; §0's "capture + spill" added the delivery; the correct totals 2485.201 / 2501.446 / 2513.295 L; "equal total admission" does not hold between the handoffs; M20's restart omits P0. | **Reproduced to the digit**: delivered 1011.819 / 1218.629 / 1372.536 L (the §0 row), captured 1015.148 / 1220.939 / 1373.118 L, pending at rain-off 3.329 / 2.310 / 0.582 L, at 0.9 d 0.103 / 0.051 / 0.024 L, captured + spill 2485.201 / 2501.446 / 2513.295 L (the spill 1470.054 / 1280.506 / 1140.177 L); the recession delivered 10.748 / 8.452 / 4.554 L, captured 7.521 / 6.193 / 3.996 L; delivered = captured + pending_start − pending_end to < 1e-6 L in both phases on every level. | §8-3: §0's table corrected in place (the delivered row labelled, the captured, pending-at-rain-off, captured + spill and recession rows added); the phase books per ablation registered with the identity asserted; the storm admission difference between the handoffs reported with its exchange-equivalent (≈ 0.21 L at L1), no equal-admission claim; A1-b's clause restated as conservation of the prescribed capture; M20's restart: the first solve receives (P0 + C) / dt, the room identity with P0, `pending0` in the ledger, B8 and B6c with P0. |
| 4 MEDIUM | "Ledgers equal" is underspecified (the W4b-1d ledger lacks `pending0`, `runoff0`, `subsurf0`, `ledger_version`; the host ledger's `wall_s` cannot repeat); `diff(times)` ≠ the archived dt on 250 / 497 / 995 chunks (≤ 5.33e-17 / 4.51e-17 / 3.49e-17 d); (C / dt) · overlap is not bit-exact; L1's boundary 0.6000000000000008 drops a chunk under `t ≤ 0.6` (−0.02097 L); A0-b has no stop. | **Reproduced**: the three archived coupler ledgers carry none of the four keys (the current `run` writes them, `ledger_version` = 2); `wall_s` 76.08 / 119.48 / 197.77 s in the host ledgers; `diff(times)` vs `rows[].dt` unequal on 250 / 252, 497 / 499, 995 / 997 with max 5.334e-17 / 4.510e-17 / 3.491e-17 d; L1's storm end 0.6000000000000008 (233 chunks under `t ≤ 0.6`, 234 under `+ 1e-9`), the dropped chunk's wet exchange −0.020966 L; L2 / L4 unaffected (0.5999999999999985 / 0.5999999999999887). | §8-4: the explicit field contract (exact equality on the named ledger keys, series and fields; the four keys required on the re-run with their values; `wall_s` reported, not compared; a missing field = FAIL, no intersection); A1's schedules = the archived retained dt validated against `times`; the self-history path takes the records' own values (bit-equality asked there only); the overlap path with a registered tolerance (1e-12 m³ per segment, nonnegative spans, Ψ within its sources' range); the boundary `0.6 + 1e-9` everywhere; A0-b read before A1 with a stop. |
| 5 MEDIUM | Across schedules the Ψ averaging, the rate representation, `dt / substeps`, the radial step cap and the stopping path change; flags are only counted; the 2 % self-history allowance (1.31 / 1.74 L) is not negligible against the 2.093 L threshold; the midpoint sensitivity is only reported; an inconclusive outcome must exist. | A reading of the registration: correct as read. 0.02 × 65.239 = 1.305 L, 0.02 × 86.756 = 1.735 L, 0.25 × 8.373 = 2.093 L (arithmetic). The coupled runs have 0 flagged chunks on every level (`fb_flag`). | §8-5: the numerical floor ε (A1-a's measured discrepancy); every clause read with its margin (≥ x holds iff d − ε ≥ x; ≤ y iff d + ε ≤ y); "inconclusive" when a value lies within ε of its threshold, with precedence; flagged storm sets get a `max_iter` 16 companion whose effect raises ε; δ_mid > ε triggers the six decision runs under the midpoint Ψ, both representations must agree; values, thresholds and margins reported. |
| 6 MEDIUM | M20 is a joint timing-and-capacity-treatment change; B5 lacks the clamp (a full vessel with net gain: D = 0, the gain overflows; an availability-limited loss); B7's total clause is insufficient; the flagged fallback and the restart need cases; the archive treats every residual component as a pressure; absolute values and non-finite evidence; CC-2's `dS_network` is the whole-run inventory and `pending` = 0 is structural; same-level changes from A0 and a baseline-change criterion. | `_archive_iterate`: `raw = rvec * tol_p`, `resid_raw_m`, `limiting_raw_m` for every component (confirmed); `NetworkSolver.step`: `E = min(E, V_n / dt + I)` — an empty vessel with 1 L in and 2 L of loss requested accepts 1.0000 L, V_end 0 (run); the recession drawdown V(rain-off) − V(0.9 d) 9.248 / 9.990 / 11.918 L and the recession wet exchange 4.235 / 4.156 / 4.074 L (spreads 2.670 L and 0.161 L). | §8-6: M20 labelled joint; B5 with the clamp and the accepted exchange, the two cases added; B7 per segment; the C components archived in m³ with `resid_units`; |·| in A1-b and CC-0, non-finite = FAIL; CC-2 keeps the C1″ clause for comparability and adds the recession's own drawdown, the phase balances and the same-level change from A0 with the criterion |ΔE_rec| ≤ 0.161 L and |Δ drawdown| ≤ 2.670 L per level (the coupled runs' own spreads). |

## 2. Pushback

None on the facts. One rationale kept, stated in §8-1: the throughput ratio E_s / capture remains a reported prediction
(0.063–0.065 under the L4 history) and is not made a decision clause, because its constancy across the levels is the
observation that produced the hypothesis; the attribution between the capture and the pressure histories is asked of the
crossed cases instead.

## 3. What changed in the registration, in one list

- The run set A: 12 → 15 ablations (two crossed-history cases at S = L4; one sensitivity), plus the conditional runs of
  §8-5 (flag companions; the midpoint decision set); ≈ 30 min in four lanes, up to ≈ 25 min more.
- The decision reading: outcome 2 renamed and its consequence narrowed; the margins and the "inconclusive" outcome;
  the 2 × 2 attribution reported.
- The books: capture, delivery and pending per phase with their identity; conservation of the prescribed capture in
  place of "equal total admission"; the §0 table corrected (the delivered + spill row labelled; captured + spill
  2485.201 / 2501.446 / 2513.295 L).
- The identity contract of A0-a; A0-b's stop; the archived dt as the schedule; the boundary convention.
- M20 (still conditional): the two-sided reconciliation with `reconcile_gap_m3`; the restart's P0; B5's clamp; B6a–c;
  B7 per segment; the capture residual's units; CC-0's absolute values; CC-2's own criterion.
- Unchanged: the prediction (outcome 2), every threshold (0.5 / 0.25 of the coupled drift, 10.76 L, 2 %, 1e-9 m³,
  1e-12 m³, tol_C 1 mL, RB_LIMITS, the C1″ tolerances), the physical settings, the W4b-1d gates and their failures.

## 4. Verification performed here

The three archives' storm and recession books rebuilt from `network_inflow`, `spill`, `exchange_wet`, `return_seg`,
`V_seg`, `times`, the host rows' `dt` and the ledgers (the identity delivered = captured + pending_start − pending_end
checked on every level and phase); the clock differences counted; the boundary chunk located; the ledger keys listed on
both the archives and the current writer; the review's reconciliation counterexample and the availability-limited
exchange run on `NetworkSolver`; `_host_step`, `_readback`, `_archive_iterate` and the run loop read. No W4b-1e code
exists; no ParFlow run was launched; no suite was re-run (no code changed). The W4b-1d archives and gate JSON are untouched.
