Amend again before building — the populations and scoring rules now reproduce, but the tail labels still misclassify some sequences, and the new readings and B’s execution scope need further specification.

1. **[P1] The revised tail labels still confuse stationarity and rebound with other behaviour.**

   **Evidence:** [Prereg:120–126](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-12-13-W4b-3f-capture-tail-prereg.md:120). Synthetic sequences establish three defects:

   - A constant positive sequence receives **“growing”**, because ρ = 1.
   - An oscillating sequence with equal endpoints also receives “growing,” regardless of its reversals.
   - A sequence decreasing from 10 units at evaluation 17 to 1 at evaluation 24, then increasing to 2 at evaluation 32, receives **“late plateau.”** Its late phase doubles.

   The 1e-12 m³ threshold affects reversal counting only: even a window whose every step is negligible can receive “growing.”

   The exponents—15, 7 and 8 transitions—are correct. The ordered rules cover every complete, finite, positive sequence; zeros/nonfinite values receive “not read.” The problem is their meaning, not a missing branch.

   **Amendment:** Give all-negligible windows stationary precedence; require strict increase for “growing”; report oscillation independently of net direction; reserve plateau for a late rate no greater than one, and classify late rebound explicitly. Freeze the resulting P1/P2 success categories before feature computation.

2. **[P1] The aggregate host record does not contain a whole-evaluation KINSOL summary.**

   **Evidence:** [Prereg:114](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-12-13-W4b-3f-capture-tail-prereg.md:114) requests “the evaluation’s KINSOL summary from its host record.” However, [parflow_host.py:1144](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:1144) constructs the aggregate from the **last piece**, adding only selected ledger fields. `native` is inherited unchanged.

   Across all **17,365 archived evaluations**, the aggregate’s `native` equals piece 1’s `native`; both piece rows have their own summaries. Reading the aggregate as the evaluation summary would omit piece 0.

   **Amendment:** Specify the two joined piece rows’ `native` records, retaining piece identity and their per-solve arrays. If producing a combined summary, define each reduction explicitly; do not add residual norms. The L2-versus-stopping-norm qualification is correct ([pf_logs.py:145](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/pf_logs.py:145)).

3. **[P2] The extrapolation and control summaries lack complete arithmetic domains.**

   **Evidence:** [Prereg:126](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-12-13-W4b-3f-capture-tail-prereg.md:126) replaces the extrapolation’s rate with ρ_late without explicitly replacing the old eligibility condition. An early decrease followed by an exact plateau has net ρ < 1 but ρ_late = 1: the formula divides by zero. A late rebound can produce a negative projected evaluation count.

   [Prereg:153–155](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-12-13-W4b-3f-capture-tail-prereg.md:153) also leaves zero denominators unspecified for control ratios and ρ₈. Capture can already be zero while head nonconvergence continues the attempt; the [coupler’s stopping condition requires both criteria](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:2419). The flags’ zero rule applies only to evaluations 17–32.

   **Amendment:** Calculate positive additional n* only when E₃₂ exceeds tolerance and **0 < ρ_late < 1**. Report no finite geometric crossing for ρ_late ≥ 1, and unavailable for invalid inputs. Define controls’ availability per statistic: a finite zero numerator can yield zero; a zero denominator cannot. Preserve valid endpoint summaries when an unrelated transition ratio is unavailable.

4. **[P2] Ratio availability still does not fully determine scale-label availability.**

   **Evidence:** [Prereg:148–149](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-12-13-W4b-3f-capture-tail-prereg.md:148) makes E/H “not read” when H = 0. It does not say whether the magnitude label is also unavailable. For finite E > 0 and H = 0, **E > 10H is true**, while E/H is undefined. These interpretations give different P3 counts.

   The vector contract also needs explicit enforcement against the header: [w4b3d.gaps:58](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3d.py:58) checks equal vector lengths and finite A/T, but neither equality with `len(sids)` nor finiteness of R. A synthetic one-element record is accepted by that helper independently of a 21-segment header.

   **Amendment:** Specify separately the prerequisites for E, each ratio and each label. For example: finite H = 0 makes E/H unavailable but retains the mathematically defined magnitude comparison; missing/nonfinite H makes the scale label unavailable. Missing R or pond evidence must not invalidate E/H. Require vector lengths to match unique header sids and validate every quantity actually consumed.

   The archive itself passes the structural checks: all evaluated vectors/head residuals were finite and correctly sized, and every evaluation joined to one aggregate and pieces 0 and 1 with coherent ownership and times.

5. **[P2] The capture-change identity drops the clipping qualification; the added scale recipes need explicit indexing.**

   **Evidence:** [Prereg:112–114](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-12-13-W4b-3f-capture-tail-prereg.md:112) says the gap itself is a capture change. The actual equations are:

   \[
   A_i-T_i=T_{i-1}-T_i,\qquad T_i=\max(R_i+c,0).
   \]

   The [target construction](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1356) and [unrelaxed update](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:2434) support that identity. Equality with \(R_{i-1}-R_i\) additionally requires unchanged carry and inactive clipping. Two different captures can both have clipped target zero.

   The proposed quantities **are recoverable**: both streams contain `m47.capture_m3`, `m49.cells`, and two finite `W_start_m` arrays per evaluation. However, the segment-to-sump mapping and area require the construction/configuration; they are not supplied by `sids` alone. [w4b3d.construction:331](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3d.py:331) supplies that mapping and area.

   **Amendment:** Restore the clipping qualification. Pin R to the terminal-selected segment index and specify whether changes mean the **15 within-window transitions, i = 18…32**, or include 16→17. Bind the case-specific sump mapping and area, validate them against the archived configuration, and index each pond array through `m49.cells`. Report two piece-specific pond volumes and ratios, with explicit handling of absent mappings and empty sump sets.

6. **[P2] Full B includes native model runs despite the registration’s prohibition.**

   **Evidence:** [Prereg:76–77](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-12-13-W4b-3f-capture-tail-prereg.md:76) removes the executable guard because there is “no native run”; §7 excludes any model run. Yet §10-4 requires the full network suite, including native tests at [test_parflow_host.py:102](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/tests/test_parflow_host.py:102) and [test_w4b_extensions.py:248](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/tests/test_w4b_extensions.py:248). Both **passed**, rather than skipped, in archived `B_network_junit.xml`.

   The proposed batch collection assertion is feasible: collect-only checks of all **70 files** produced exactly the full collection’s **2,023 unique nodes**, including identical multiplicities. That establishes collection coverage, not execution or permitted skips.

   **Amendment:** Explicitly permit the native regression toys in B and restore the executable/library checks, or register their exact exclusions/skips and the resulting coverage limitation. Freeze the allowed skips and require an execution outcome for every collected node. Keep the full-versus-batched node assertion.

| Earlier finding | Disposition | What remains |
|---|---|---|
| 1. H interpreted as capture noise | **partly** | Neutral labels resolve the noise-bound claim; added KINSOL and capture-change statements need findings 2 and 5. |
| 2. Tail classification | **partly** | Reversals and early/late rates improve it; stationarity, rebound and extrapolation remain defective. |
| 3. Population sources | **resolved** | Raw-stream predicates reproduce F3/F1/C3/C1 = **39/168/59/179**. Correction-record flag membership and terminal criteria agree. Implement uniqueness checks on raw events; `_attempts` overwrites duplicate accepts/commits. |
| 4. Reusing stale B | **resolved** | Current-source coverage is now required; batch collection equivalence checks out. Finding 6 identifies a separate execution-scope conflict. |
| 5. Validity contract | **partly** | Ordinals, ties and complete joins are specified; arithmetic, vector/header validation and ratio-versus-label availability need completion. |
| 6. Control window | **resolved** | The transition bounds are correct, including n = 9; ρ₈ and the descriptive-selection caveat address comparison scope. Arithmetic availability remains finding 3. |
| 7. Scoring hierarchy/independence | **resolved** | Fixed denominators and conditional-forecast wording are explicit. Thresholds are mutually exclusive: 30 + 10 > 39 and 84 + 85 > 168. |

I inspected `c68423a`, the registration, earlier review, parent materials and relevant code. The earlier review’s SHA-256 matches the amendment. I verified the correction record, both streams, both NPZ files and both run records against their seals; audited 17,365 evaluations and their joins; reconstructed population membership; checked B source hashes and native-test outcomes; and compared full/per-file collections. Classification and arithmetic probes used synthetic data only. I did not rehash the complete native inventory, execute tests/models, edit files, or compute the populations’ registered tails, labels, scale ratios or scores.

Verification performed