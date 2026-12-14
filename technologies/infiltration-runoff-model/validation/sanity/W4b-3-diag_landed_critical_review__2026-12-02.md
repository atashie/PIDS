Accept with corrections — The registered first-flag outcomes and prediction scores reproduce, but the A3 cycle diagnosis, B4 success flag, and several enforcement and reporting claims need correction.

Below, `D` means `~/parflow-runs/w4b3diag/` and `S` means `~/parflow-runs/w4b3_a2/`.

1. **[P1] A3 does not exhibit the claimed period-2 state cycle.**

   **Evidence:** The [record:16](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-3-diag_flags__2026-12-02.md:16) says the residual alternates around 17.8/11.1 “for all 32 iterates.” In `D/B1_A3/iterates.jsonl`, the first three evaluations are far-limited, with residuals **48233.489, 24116.532, 71.191**. Evaluations `it=19–21` also interrupt the apparent alternation: **6.950, 12.955, 11.757**.

   The late sequence is approximately four-state, although its absolute residual resembles a two-level alternation:

   | Archived `it` | Head residual | Signed `fill:20` residual, m | Head slices |
   |---|---:|---:|---:|
   | 28 | 17.602631 | +0.003520526 | 4 |
   | 29 | 11.122570 | +0.002224514 | 4 |
   | 30 | 17.760291 | −0.003552058 | 5 |
   | 31 | 11.128568 | −0.002225714 | 5 |

   Two-apart iterates are different states: between 28 and 30, drywell input volume changes by **6.172706e−5 m³**, and maximum far-pressure differences are **1.867154e−4 m** at input and **5.338152e−4 m** at output. Lumped contacts and water-limited branches stay unchanged. Slice masks change in pairs, rather than at every high/low residual transition.

   **Correction:** Describe an unconverged oscillation, with an approximate four-iterate pattern in the signed state and slice masks. Do not assert an established period-2 attractor or its cause. Rewrite the [§8 candidate:129](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-3-diag_flags__2026-12-02.md:129) accordingly. “A larger cap would not have helped” should become “32 evaluations did not resolve it.” **“Refinement only” remains correct within the registered tests.**

2. **[P1] B4’s machine-readable success uses the wrong registered criterion.**

   **Evidence:** [Registration:242](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-12-01-W4b-3-diag-flags-prereg.md:242) explicitly defines B4 success as committing and reaching the endpoint, with flagging reported separately. The [driver:894](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3diag.py:894) instead requires M47 convergence for every mode.

   Both B4 runs commit at **0.067819 d**. Nevertheless, `D/W4b3diag_B4_1_A1.json:121` and `D/W4b3diag_R.json:28` report `success:false`.

   | Factor | Registered completion success | Head residual | Capture residual, m³ | Converged |
   |---|---|---:|---:|---|
   | 0.1 | yes | 0.529059119 | 1.560773e−8 | yes |
   | 1 | yes | 7.208469948 | 1.280223e−7 | no |

   **Correction:** Separate `completion_success` from `m47_success`; both B4 completion readings succeed.

   B4 is a fair intervention on the **host-tolerance policy**, but its subsequent decks do not hold forcing and stepping fixed. For example, piece 1’s initial step changes from **1.5e−5 to 8.7e−5 d**, and its pressure/source inputs change. These are downstream responses to the tolerance intervention. C1 supplies the actual fixed-input, one-key comparison.

3. **[P2] Gates I, H and G-A have demonstrable missing-evidence passes.**

   **Evidence:**

   - [Records comparison:391](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3diag.py:391) accepts records containing only matching `k,it`; it does not require the registered scientific fields.
   - [State comparison:446](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3diag.py:446) accepts `{}` against `{}`.
   - [Native comparison:458](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3diag.py:458) accepts matching deck inventories when pressure files are missing on both sides and both parsed step tables are empty. Empty deck inventories themselves correctly fail.
   - [Gate H:975](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3diag.py:975) compares failure-line **presence**, not the failure. For a3d1, an otherwise staged replay producing no logs passes all five predicates: incomplete, no “Problem solved,” no table, no failure line. The launch return code and deadline flag are ignored.
   - [G-A:139](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3diag.py:139) checks a limited top-level field list, not nested completeness or iterate identities. Controls use no required count. A JSON/stream mismatch is recorded at line 737 without invalidating the readings.

   These counterexamples reproduced in memory. The tests cover one-sided omissions but not these cases; there is no dedicated H failure test.

   **Correction:** Require population-specific schemas, counts and identities, expected pressure inventories, and explicit evidence distinguishing an expected table-less abort from absent output or censorship. Compare actual failure evidence and full table columns.

   **Actual-run qualification:** Independent examination confirms that these gaps did **not** invalidate the landed identity results. All required first-flag files exist; only the three registered host counters differ in end checkpoints. `vconv` does not hide an actual endpoint difference.

4. **[P2] `require_B` does not fail closed on Git errors.**

   **Evidence:** [Driver:644](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3diag.py:644) uses `_git`’s stdout, while [the helper:435](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2h.py:435) ignores the subprocess return code. Running its diff against an invalid revision returned `""`; `head_ok([])` returned **True**. [T11a:315](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/tests/test_w4b3diag.py:315) explicitly accepts that empty list.

   A tip-to-tip diff also does not prove that every intervening commit changed only the note: intervening changes can cancel.

   **Correction:** Check Git exit status, require ancestry, and inspect intervening commits rather than only their net diff. Test the actual `require_B` path.

   The actual transition **689280b → 64dbecc** changed only Stage A’s note and was legitimate.

5. **[P2] Order, censorship and stopping guards are weaker than their advertised contract.**

   **Evidence:** In-memory calls to [order_check:770](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3diag.py:770) admitted:

   - B4 after a B0′ record with `I.pass_=False`;
   - B3 after failed B1/B2 with **no B2b result**.

   Direct entry points also do not enforce the complete arm/stage sequence or that Stage A’s note has actually been committed. Stage C requires only Stage A’s JSON.

   At [driver:1007](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3diag.py:1007), a B0 record saying `censored (deadline)` or `not attempted (allowance)` becomes `I=False`, producing **P4 miss**, contrary to §11-8’s unscored rule. Stage C similarly does not distinguish deadline/infrastructure failures before reading results.

   **Correction:** Enforce the same prerequisites through every entry point, require B0′ identity before B4, require an explicit failed B2b before B3, and preserve unavailable/censored outcomes.

   **Actual execution:** The archived order is correct. All 12 coupled replays and five C decks were registered; B2b/B3 were correctly unnecessary.

6. **[P2] The binding does not cover every consumed input and output as promised.**

   **Evidence:** [Stage C:947](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3diag.py:947) records staging digests but no hashes of the replay logs/output files it reads. `W4b3diag_C.json` has no `inputs` inventory. Its exit manifest covers the frozen source/comparator set, not these new outputs.

   Other stages generally load upstream records and later hash their current contents; they do not validate their recorded dependencies against expected digests before consumption. The inherited [digests:1993](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3.py:1993) still silently drops missing paths.

   [Comparator discovery:560](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3diag.py:560) and staging at lines 492 and 835 conditionally omit absent files, including `.dist` files, rather than establishing required inventories before the initial freeze.

   **Correction:** Validate required inventories before hashing; bind C’s consumed outputs; verify upstream records and their dependencies at consumption; fail on disappearance rather than omit it.

   **Actual-run qualification:** All **12,431 bound comparator files**, totalling **500,056,651 bytes**, still match B. Staged files checked against their originals are independent copies, byte-equal, with no symlinks. This establishes preservation of the bound inventory, not a historical checksum proof for every unrelated file in the source directories.

7. **[P2] Several registered diagnostics were omitted from the derived records.**

   **Evidence:** [chunk_features:260](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3diag.py:260) retains `omega_out`, but omits the requested per-evaluation `omega_in`, raw limiting residual, capture status, tolerance, and native Newton/step summaries. Switching output retains head-slice counts and a change Boolean, rather than the requested masks and separate seepage inventory. The seepage mask is recoverable as the complement under [coupler.py:611](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:611).

   [Registration:234](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-12-01-W4b-3-diag-flags-prereg.md:234) requires carry debt beside replay success; the derived B records omit it. Recomputed endpoint minimum carry is **−1.560773e−8 m³** for B4_0.1 and **−1.280223e−7 m³** for B4_1. Their summed negative carries are **−1.856524e−7** and **−4.537856e−7 m³**, respectively—different quantities that should be labelled separately.

   **Correction:** Supply the registered diagnostic fields from the preserved archives, including carry and masks. No new solves are needed.

8. **[P2] Stage A’s prose incorrectly says a3 failed its native solve.**

   **Evidence:** The [frozen note:46](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-3-diag_stageA__2026-12-02.md:46) says attempts a0 through a3 failed. In fact, `S/A1/c0020r1p0a3` reaches **0.001446 d** and has a successful final nonlinear solve. Its dump is early, at **0.001445839 d**, prompting the dump retry. The terminal failure is a3d1.

   The independent seven-deck census gives **three completed native solves and four failed native runs**, including the two successful iterate-0 pieces. The a3d1 logs contain 17 KINSOL failures; captured stdout identifies the terminal “Time increment is too small” abort.

   **Correction:** Distinguish native completion, endpoint-dump rejection, and terminal abort. Likewise, retain “tolerance-bound” only as the operational finding that **a0** completes at the tested looser tolerances; C1 did not loosen a3d1. B4 establishes coupled completion.

9. **[P2] Switching and contraction claims exceed the registered observations.**

   **Evidence:** The [record:28](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-3-diag_flags__2026-12-02.md:28) says no lumped contact switch occurs at any flag. That holds for the registered **last-three-evaluation window**, not the whole chunk. In A1 chunk 19’s limiting segment 20:

   - `contact_dry` is `seepage, seepage, noflow, …`;
   - U is **0.012225091, 0.007233170, 0, …**.

   Earlier switches also occur in A3 chunks 44 and 72; fullness changes occur in 91–92.

   The [frozen note:60](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-3-diag_stageA__2026-12-02.md:60) says A2’s residual still falls at the end, but it rises **6.048609 → 21.371433**. The record’s “still contracting” explanation also exceeds the descriptive q statistic: A1 chunk 15 has **q=1.030352**, with two increases among its last three ratios.

   **Correction:** Explicitly restrict switching statements to the registered tail window. Say that extending the budget achieved convergence, without inferring monotone or geometric contraction. P1–P3 remain **miss, miss, hit**.

10. **[P2] The cost comparison misidentifies its baseline.**

   **Evidence:** [Record:13](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-3-diag_flags__2026-12-02.md:13) calls 41/29/104 seconds the costs of the archived chunks. These reproduce the new **B0 child wall times**:

   | Arm | B2 child wall, s | B0 child wall, s |
   |---|---:|---:|
   | A2 | 40.878599 | 40.755286 |
   | A3 | 26.546552 | 29.144809 |
   | A1 | 74.114532 | 103.904612 |

   They are neither measured source-chunk wall times nor the launch walls used in §1. Native solver time is another metric: A2’s summed source solver timers are **4.3527 s**, versus **4.7859 s** for B2.

   **Correction:** Label this a single-run B2-versus-B0 replay wall-time comparison, with its measurement scope. Do not present it as established source-archive cost or general efficiency evidence.

11. **[P3] Minor scope and counting language needs tightening.**

   **Evidence:** The [C table:77](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-3-diag_flags__2026-12-02.md:77) reports **table rows** as “steps,” including the initial zero-time row. C1 therefore has **22 and 21 advances**, not 23 and 22. Zero table rows for a3d1 does not mean zero attempted steps.

   “Every replay reproduced the archive exactly” at line 26 applies only to identity replays. The power claim at line 7 also exceeds the stored coverage: Stage A/R lack power fields, and `W4b3diag_launch_C.json` contains wall time without power evidence.

   **Correction:** Use “table rows,” “every identity replay,” and describe the power evidence actually retained. Report B1 convergence as evaluation **9 (`it=8`)** and **10 (`it=9`)** to remove indexing ambiguity.

## Verification performed

- Inspected `git log 0cb22ee^..HEAD`, relevant diffs, registration, frozen note, record, driver, tests, and reused readers/coupler/host code. Stage A was committed at **07:50:57**, before the first replay’s **07:51:13** check.
- Used read-only `.venv/bin/python -B -c …` computations to reconstruct JSONL events independently, applying updates and acceptances: **804 committed records plus one partial evaluation**. The populations, control counts **4/6/4**, JSON/stream agreement, trajectory statistics and P1–P3 reproduce.
- Recomputed head and capture norms from component arrays/books for **925 source and replay evaluations**: **zero mismatches**.
- Independently censused **285 native decks**, parsing completion and KINSOL returns. All reported numerical census totals reproduce, including A1 control 14’s **46 recovered failures / 6 failed runs**.
- Recomputed Gate I: **24 equal first-flag records**, **48 byte-equal decks and pressure files**, matching complete step tables, and three equal scientific endpoints. B0′ has the same partial record, seven decks, three final pressure files, and terminal abort.
- Checked all C staging: eight inputs plus eight `.dist` copies per run; C0 decks byte-equal; C1 changes only ResidualTol. C0 KINSOL logs and `.out.txt` files are byte-equal to source. Both C1 runs complete and dump at **0.001446 d**.
- Verified B2 schedules, endpoint tiling, M41′ caps and M49 piece lengths. Every B2 sub-chunk satisfies both convergence criteria. Outcomes reproduce as **A1 either; A2 either; A3 refinement only**. Scores reproduce as **miss/miss/hit/hit/hit/miss**.
- Verified archive digests, staging copies, executable and seven recorded library hashes. The sole changed file among B’s 64 source entries is the subsequently landed preregistration status paragraph; its B-revision contents match the frozen hash. Launch accounting totals **748.338193 s**.
- Ran in-memory counterexamples for missing-evidence gates, Git failure, order prerequisites and censored P4 scoring.
- Ran `.venv/bin/python -B -m pytest -p no:cacheprovider -s network/tests/test_w4b3diag.py -k 'not T6c and not T7a and not T9a and not T9b'`: **23 passed**. Four file-writing tests were excluded to preserve read-only operation. Archived JUnit files record **27 package and 207 case tests passed**.
- No files edited and no native solves launched.