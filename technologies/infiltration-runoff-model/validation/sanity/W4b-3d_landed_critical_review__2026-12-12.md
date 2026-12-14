Accept with corrections — the archived numerical results, three “budget” readings and P1–P4 hits reproduce, but several validation gates, registered outputs and record claims need correction.

1. **[P1] BR/BM’s host identity gate can pass with required rows absent.**

   [w4b3d.py:525](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3d.py:525) requires nonempty launches, but merely compares the row and piece-row lists. Missing inventories become empty lists at line 495.

   In a read-only, in-memory test, I suppressed both rejected-row inventories for BR 102 and B0 102. Their first-evaluation comparison still passed with **zero rows, zero piece rows and two launches**. B0’s quarter gate also still passed. Thus this omission can survive the validity conditions used for scoring.

   **Correction:** Require each compared evaluation’s expected row and piece coverage, validate ownership, and then compare contents. The actual archives contain one row and two piece rows per compared evaluation, so this correction does not overturn their observed identities.

2. **[P1] G-A can approve contradictory capture evidence and malformed dimensions.**

   [w4b3c.py:134](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3c.py:134) computes R from the recorded scalar `cap_resid_m3`; [w4b3d.py:267](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3d.py:267) checks selected array lengths without reconciling that scalar with the vectors used by the reading.

   In memory, I changed quarter 104’s terminal target vector to equal its delivery vector, leaving its recorded residual and flag unchanged. **Both G-A checks passed**, while the diagnostic returned **“capture-converged” for the flagged quarter**. Replacing its `full_seg` and `V_end` vectors with one-element vectors also passed both checks.

   **Correction:** Recompute E from the vectors when validating flag/R consistency, reconcile the capture-convergence fields, and validate the construction-sized fields consumed by the readers. Explicitly distinguish optional unavailable supplement fields from malformed supplied fields. All actual inspected scalar/vector residuals agree; the landed quarter labels remain unchanged.

3. **[P1] Carry-forward recovery and sealing are incompletely integrated.**

   The fixes exist partly as helpers rather than operative protections:

   - `stream_outcome`, `seal_run` and `verify_run_seal` are defined at [w4b3c.py:607](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3c.py:607), but its replay/stage-B paths still save without those seals and reuse N-I’s record digest alone. An interrupted tile with an earlier committed flagged leaf, short of the prescribed endpoint, returns `status=None` from `stream_outcome`; this does not implement carry-forward (m)’s “demonstrated flag before censoring.”
   - The production calls at [w4b3b.py:813](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3b.py:813) omit the new `expect_id` argument. Using their calling convention, an otherwise matching child with ID **999** passes. The test supplies `expect_id`, so it does not test that production omission.
   - In W4b-3d, allowance/deadline fallback records are written without a run seal at [w4b3d.py:1054](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3d.py:1054). R subsequently requires that seal at line 1215. An in-memory allowance-censored case produced **“R refuses: B0_A3_102’s seal does not verify”**, rather than an unscored result.

   **Correction:** Wire recovery and inventory verification into the consuming paths; recover any decisive committed flag before censoring; validate child IDs against their authoritative events; and seal fallback records and whatever partial inventory exists. None of the nine landed arms exercised these exceptional paths.

4. **[P2] Stage A omits registered features, including valid control ratios.**

   The convergence-first branch at [w4b3d.py:85](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3d.py:85) correctly selects the label, but also prevents calculation of E ratios for converged attempts.

   **Five C1 and 64 C2 attempts have computable three-transition ratios that are stored as null.** For example, C1 attempt 100 independently gives:

   `1.8277260226, 0.0473706897, 0.1654052087`

   Its convergence label should retain precedence; its descriptive ratios should still be reported.

   Moreover, [read_attempt:957](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3d.py:957) does not persist A-1’s per-segment A/R/T/c/P trajectories or the head-residual series. The supplement stores volume and fill but not the specified V_max inventory. Controls receive no corresponding state/head supplement, despite A-5’s “same features.”

   **Correction:** Separate feature calculation from label precedence and supply the omitted registered outputs in a clearly identified addendum. Preserve the sealed original record. Existing labels and P1/P2 do not change.

5. **[P2] Feature computation exceeds the frozen population, and population failure does not stop it.**

   [w4b3d.py:993](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3d.py:993) computes features for whole A3 lineages. The saved archive therefore includes **attempts 106 and 112**, which belong to neither frozen F nor C1.

   Also, population failure is acted upon only after feature computation, at line 1010. With a deliberately mismatched F population supplied in memory, the driver still made **89 `read_attempt` calls** before returning unscored predictions. This contradicts §13’s claim that it “reads nothing when they differ.”

   **Correction:** Validate populations before computing features. Whole-lineage structural validation may still include siblings, but feature production should use the registered IDs. Disclose the two additional feature readings; neither entered the landed P1/P2 counts.

6. **[P2] M52’s required pinned-legacy comparison is missing.**

   [test_w4b3d_m52.py:28](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/tests/test_w4b3d_m52.py:28) compares the current implementation without `capture_relax` against the current implementation with `capture_relax=1`. It does not load a pinned pre-M52 implementation or compare against immutable legacy outputs, as §12-4 requires.

   The numerical implementation itself matches §11-5: separate legacy assignment, clipped target, relaxed later deliveries, unrelaxed convergence mismatch, unchanged first delivery and signed carry. The **14 M52 tests passed**, including relaxation, clipping, refinement, piece failure and restart at 0.5.

   **Correction:** Add the registered immutable legacy reference comparison, covering the required series, evaluation records and checkpoints. Describe the existing test accurately as absent-versus-one branch equivalence.

7. **[P2] The record overstates BR’s head improvement and BM 114’s uniform tail rate.**

   The statement that BR’s head residual is lower “from the third evaluation” at [record:107](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-3d_capture_iteration__2026-12-12.md:107) is false at evaluation seven on every lineage:

   | Root | BR r₇ | B0 r₇ |
   |---|---:|---:|
   | 102 | 0.120092 | 0.021386 |
   | 108 | 0.098612 | 0.025475 |
   | 114 | 0.089289 | 0.054857 |

   BR 102 is also higher at evaluation eight: **0.087343 versus 0.058859**.

   BM 114’s “about 4% per evaluation” at [record:28](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-3d_capture_iteration__2026-12-12.md:28) is defensible only as an average. Across evaluations 15–31, successive ratios range from **0.894061 to 0.982893**; the geometric mean is **0.956157**. Its final three ratios are **0.972643, 0.971938, 0.971398**, so the near-threshold tail referenced in §10 is approximately 0.972, not 0.96.

   **Correction:** State the BR comparison by evaluation and label BM’s 4.4% decrease as a geometric average. Retain the marginal-success conclusion: E₃₀ = **1.0113540e−7**, E₃₁ = **9.8242736e−8 m³**.

8. **[P2] §9’s scalar and cap summaries need narrower wording.**

   [Record:146](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-3d_capture_iteration__2026-12-12.md:146) says the negative archived ratios imply faster decrease under the same scalar heuristic. One does not: quarter 110 has λ = **−0.299575353**, giving

   `|0.5 + 0.5λ| = 0.350212324 > |λ|`.

   Within −1 < λ < 0, half relaxation improves that scalar contraction factor only when **λ < −1/3**.

   The adjacent cap summary also suppresses exceptions: two flagged quarters are mixed, and among the **72 capture-converged controls**, **68** are pond-active, **three** have no demand and **one** is mixed.

   **Correction:** Retain the sound conclusion that P4’s hit does not establish its basis, but remove the universal faster-contraction assertion and preserve the cap-category exceptions. BM increases the whole coupled iteration budget; a capture-only continuation remains an untested proposal.

9. **[P2] Execution chronology and power evidence are overstated.**

   [Record:33](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-3d_capture_iteration__2026-12-12.md:33) and [Stage A note:6](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-3d_stageA__2026-12-12.md:6) place attempt-2 B’s start around 18:30. Its archived start is **2026-12-11 22:00:14**, after the guard commit at 22:00:06; its end power sample is **00:46:41**, with wall time **9,986.945 s**.

   The claim that “every stage record hold AC” at record line 14 is unsupported: A, Bq and R contain no power readings. B and the replay records do contain AC readings.

   **Correction:** Correct both chronology entries and distinguish recorded AC samples, launch-gate evidence and stages without a recorded sample. The actual registered order is intact.

10. **[P3] Quarter 117’s maximizer description needs a precise window.**

    [Record:67](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-3d_capture_iteration__2026-12-12.md:67), repeated in the Stage A note, describes alternation between two segments. Quarter 117’s final four maximizers are **2, 3, 5, 3**. Only its final three alternate between two segments.

    **Correction:** Give that sequence or specify the three-evaluation window. Its E label and fixed-component ratios are correct.

## Verification performed

All work was read-only. No files were edited and no native ParFlow simulations were launched.

- **History and conduct:** Inspected `git log c2c1f33^..HEAD`, relevant diffs, both preregistration reviews, the amended registration and archived records. Test commits precede implementation commits; the two post-code test corrections match §13. Deviation §14-1 precedes the guard tests and repair. Attempt 1 stops after failed B. Attempt 2 follows D → B → A → committed note → nine ordered arms → R. Between B and R, only the permitted Stage A note was committed.
- **Pre-B computation:** Confirmed that `read_archive` calculates features and predictions, not merely structure. §13 discloses that computation. The repository cannot establish which computed values the author viewed.
- **Binding:** Independently checked SHA-256 values for **224,205 distinct files**, including all **210,380 source-archive files**, 85 source-closure files, dry-check inputs/output, Stage A/Bq seals and nine replay seals. No mismatches or inventory changes in attempt 2. Verified the executable, seven libraries, configuration and all **27 staged-source digest matches**. Attempt 1’s dry-input seal differs only at the subsequently repaired driver; its sealed output still verifies.
- **Stage A:** Independently parsed stream updates and reconstructed F **14 attempts/112 evaluations**, C1 **5/29**, C2 **68/447** and its 20 roots. Recomputed all seven E series, terminal components, guarded ratios, cap pairs and acceptance comparators. The quarter table reproduces; all **14 terminal cell–piece pairs** have full acceptance. G-A passes on the actual eight A3 groups and 20 A2 groups. The implemented supplement’s **112 evaluation entries** reproduce. A complete rerun of `read_archive`, normalized through JSON, matches the saved calculation exactly.
- **Controls and predictions:** Reproduced C1’s five capture-converged labels; C2’s 67 capture-converged labels and one nonconverged discarded attempt. P1 has **6 uniform/1 mixed**; P2 has **5 cap-active/2 mixed**. Both remain hits.
- **Replay validation:** Recomputed the dry-view gate and all three fresh B0 gates. Native inventories contain **16, 16 and 32 launches** for the fresh B0s. All comparisons pass. BM’s first seven records match exactly; evaluation eight differs only in the registered `omega_out`/retention fields. BR’s first evaluation matches exactly. Actual host evidence is nonempty throughout, and BR’s later delivery recurrence matches 0.5 relaxation exactly.
- **Outcomes:** Independently recovered one endpoint commit per arm and recomputed combined residuals:

  | Root | B0 terminal E | BR terminal E | BM evaluations / terminal E |
  |---|---:|---:|---:|
  | 102 | 2.0830718e−7 | 1.6963324e−6 | 9 / 9.0543445e−8 |
  | 108 | 2.7101736e−7 | 1.7117224e−6 | 10 / 5.0816985e−8 |
  | 114 | 1.4130612e−6 | 1.5499180e−6 | 31 / 9.8242736e−8 |

  B0/BR are flagged and BM succeeds on all three valid lineages. **P3/P4 remain hits**, and all three lineage readings remain **“budget.”** Charged launch time reproduces as **465.859961 s**.

- **Tests:** Ran pytest with `PYTHONDONTWRITEBYTECODE=1`, plugin autoload disabled, `-p no:cacheprovider -s`, selecting tests that require no file writes: **14 M52, 59 driver and 12 carry-forward tests passed**. Independently inspected B’s JUnit files: **95 package tests, 1,839 network tests plus two expected failures, and 207 cases tests**. The gate counterexamples above used in-memory substitutions only.