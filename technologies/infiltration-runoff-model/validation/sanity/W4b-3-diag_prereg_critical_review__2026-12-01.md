Amend before building — B2 is explicitly refused by the code, gate I needs a precise comparison contract, and the archive already contains a failed version of C1’s predicted ×10 tolerance rescue.

Archive paths below are relative to `~/parflow-runs/w4b3_a2/`.

1. **[P1] B2 cannot run under G2r, and a replacement would change several numerical controls.**

   **Evidence:** M47 refuses `on_limit="halve"` in [coupler.py:466](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:466). Independently, `schedule=` refuses halving at line 2154. This restriction already appears in the parent registration’s §0.4.

   A shorter chunk also reduces the M41′ host cap, the sub-model step ceiling, the network step length, and the M49 piece lengths: see [parflow_host.py:1121](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:1121) and `coupler.py:1162`. For A2, halving `dt=0.003472` changes the host cap from `0.000108` to `0.000054` d and each native piece from `0.001736` to `0.000868` d.

   **Amendment:** Keep M47 and `on_limit="flag"`; prescribe two, then optionally four, chunks that exactly tile the original interval on the host clock. Require every descendant chunk to converge and reach the original endpoint. Call this **refinement under G2r’s rules**, rather than isolation of chunk length alone. A1’s odd-length chunk, `0.003123` d, needs unequal base-unit halves. Supporting adaptive halving under M47 would require a separately registered algorithm change.

2. **[P1] Gate I is achievable only after defining scientific equality and completing its field inventory.**

   **Evidence:** The restart machinery does preserve the important dynamical state: `dt0`, pressure, pond and meters through [parflow_host.py:902](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:902); M47 carry, sub-model states, drywell exchange and M49 tags through `coupler.py:2100–2144`. The host split is reconstructed from the call, rather than restored from the snapshot. The three archived calls match `g2r_kw`.

   The start checkpoints are A1 `c0016.npz`, A2 `c0045.npz`, A3 `c0033.npz`. Their native seeds are respectively `2.51e-6`, `0.000107044`, `0.000107044` d. A1’s first deck correctly rounds its seed to `3e-6`.

   Literal end-checkpoint equality nevertheless fails: a fresh replay has one retained host row and two piece rows; A1’s next checkpoint has `n_rows=16`, `n_piece_rows=32`. Coupler iterate `k` also restarts at zero. Additionally, `restore_from` omits `vconv`; A1’s starting checkpoint has nonzero `vconv`. This field is used by K2, not G2r’s lumped contact, but prevents claiming unrestricted snapshot restoration.

   `R0_FIELDS` omits the contact states, fullness, `u_sum`, host diagnostics, `wl` and `m34`. Its comparator also accepts a field missing on both sides: [w4b2n.py:140](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2n.py:140).

   **Amendment:** Freeze an explicit scientific-state comparison, normalize only documented bookkeeping offsets, and map local to archived chunk indices. Require field presence; include every field used by A’s readings, complete M47/M49 blocks, native step sequences and input identities. Require the complete native inventory—each first flag has **16 decks and 16 final pressure files**. The old `w4b2n` deck regex matches **zero** of these piece-named decks. Native reproducibility remains something B0 must demonstrate.

3. **[P1] C1’s ×10 arm already failed, and C’s selected deck is not the terminal aborting run.**

   **Evidence:** The complete key databases show:

   | Deck | Change from `c0020r1p0a0` | Archived outcome |
   |---|---|---|
   | `c0020r1p0a0` | Baseline, ResidualTol `1e-9` | Failed; last table row 31 at `0.001207561` d |
   | `c0020r1p0a2` | **Only** ResidualTol → `1e-8` | Failed; last table row 14 at `0.0006716475` d |
   | `c0020r1p0a3d1` | InitialStep `9e-6` → `7e-6`; MaxConvergenceFailures `3` → `9` | Terminal abort; no step table |

   Thus `a2` is exactly the proposed first C1 perturbation as a key set, with the same archived inputs. P6 already has direct counterevidence.

   The terminal `a3d1` is uniquely missing “Problem solved”, as A-5 says, but it has **no solver-failure line in `.out.txt`** and no printed step table. Its last recorded KINSOL attempt is at `0.001035` d, return code 3. The four failure lines found by `classify_failure` belong to earlier decks; that classifier does not locate the terminal failure itself.

   **Amendment:** Name and digest the target explicitly. Distinguish “rescues the first failed native solve” from “prevents the terminal abort” and from “completes the coupled chunk.” Record ×10 as existing negative evidence; any rerun is replication. Preserve P6 and disclose this evidence before amending it.

4. **[P2] W4b-2k’s staging does not implement “the archived deck unchanged.”**

   **Evidence:** [w4b2k.py:438](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2k.py:438) delegates to `w4b2q.stage_replay`, whose `replay_db` changes `DumpInterval` to `-1` and enables extra output. On A1’s selected deck, it changes exactly three keys: `TimingInfo.DumpInterval`, `Solver.PrintQxOverland`, and `Solver.PrintQyOverland`. W4b-2k’s existing deck gate rejects the unchanged original.

   All **eight named inputs and their `.dist` files exist**, so a standalone replay is feasible with suitable staging.

   Completion also needs care: `c0020r1p0a3` passes `phase_complete`, but its dump is at `0.001445839` rather than `0.001446` d. The host therefore retries it. “Problem solved” is present even in the failed `a0`, `a1`, and `a2` outputs.

   **Amendment:** Reuse the bounded launcher, but stage the original database and copied inputs without meter alterations. C1 must change only ResidualTol. Define separately native solve completion and a host-usable endpoint dump; use the latter when claiming the host can proceed. A changed tolerance may change the adaptive step sequence, so report that sequence as part of the response.

5. **[P2] A1’s partial chunk contains a completed evaluation, not the failed iterate.**

   **Evidence:** `read_iterates_jsonl` returns **91 committed records plus one partial record**, `(k=20, it=0, retained=False, omega_out=0.5)`. The stream ends with `SystemExit: 1`; it is not truncated. There is no iterate-1 record because archiving follows successful evaluation and M47 read-back: [coupler.py:2296](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:2296).

   `partial` is a reader-produced collection, not a literal JSONL event. Chunk 20 has its start checkpoint `c0021.npz`, but no next checkpoint. The controls have **4, 6 and 4** records, respectively. All 15 committed flags have eight records, and all requested trajectory/contact fields are present.

   **Amendment:** Register separate populations: 15 committed flags, three converged controls, and one censored abort chunk. Gate their expected counts separately. Represent the failed evaluation’s unobserved residual/contact state as unavailable. Apply stream updates and acceptances before reading records; cross-check JSON against JSONL where both exist—they agree here.

6. **[P2] “Host-coupled” both misses native failures and overstates their causal meaning.**

   **Evidence:** [parflow_host.py:1077](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:1077) takes the aggregate row’s native identity from the **last piece**. `_iterate_record` copies that row’s `native`, `rung`, and `tol_used`.

   Consequently, A3 chunk 72’s last three iterates report zero native failures, although each corresponding piece-0 log contains one. A1 chunk 16, iterate 5, reports rung 0 from piece 1 while piece 0 tried rungs 0, 1 and 2.

   Conversely, the converged A1 control, chunk 14, has last-piece failure counts `[4,5,3,1]`. Recovered nonlinear failures therefore occur without a coupling flag.

   **Amendment:** Census both pieces, all ladder attempts and dump retries. Separate recovered nonlinear attempts, failed native runs, policy rejections and terminal aborts. Report “host difficulty observed” as an attribute rather than a causally privileged class. The `r` suffix counts host restores/rejections ([parflow_host.py:877](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:877)); it coincides with feedback iterate number throughout these inspected streams, but that is not its general definition. `p`, `a`, and `d` do mean piece, ladder attempt and dump retry.

7. **[P2] The switching rule misses the drywell’s actual contact transitions.**

   **Evidence:** Drywell contacts use per-slice head/seepage masks, bypassing the lumped `contact_override="area"` branch: [coupler.py:594](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:594).

   A3’s first flag ends on `fill:20`, the drywell. Over the last three iterates, its head-contact slice count changes **5 → 4 → 4**, archived in `wl.slices[20].head`. Yet `contact` stays `"head"`, `contact_dry` is `None`, fullness stays false, and neither wet fraction nor U reaches zero. A-4 calls this “slowly contracting.”

   `full_seg` describes the network’s output state; the contact was selected from the input/trial state. These are distinct measurements.

   **Amendment:** Include drywell slice masks and water-limited branches in the descriptive switching inventory. Explicitly allow structurally absent dry-contact fields. Define which limiting segment is tracked when the maximum changes component. Keep the original U=0 prediction separate from any new drywell-switch prediction.

8. **[P2] The contraction labels and projected budgets are not supported as convergence diagnoses.**

   **Evidence:** The residual is the map’s **output minus input within one evaluation**, before relaxation—not simply the difference between consecutive relaxed iterates: [coupler.py:1266](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1266).

   “Last four iterates” needs an explicit ratio-index set. For A2 chunk 50, three ratios among the last four residuals give `q=0.970593`; four trailing ratios give `q=0.535052`, reversing the classification. Its last four residuals are approximately `[12.697,124.168,120.516,11.993]`.

   A2 chunk 44 gets `q=0.762021` despite its final residual increasing from `6.049` to `21.371`. Also, `0.9 ≤ q < 1` still describes contraction under a geometric model.

   **Amendment:** Label q as a registered descriptive statistic, state its exact indices and validity conditions, and report oscillation/component changes beside it. Treat `n*` as a conditional geometric extrapolation, not an inferred required budget. Justify the cutoff and tail window as conventions or with independent evidence; do not tune them after this review.

9. **[P2] Replay success and outcome categories need explicit M47 and censoring rules.**

   **Evidence:** Actual convergence requires both head residual ≤1 and capture residual ≤`1e-7`: [coupler.py:2316](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:2316). A3 chunks 90–92 finish with head residuals approximately `0.2651`, `0.1308`, `0.0270`, but capture residuals `3.146e-6`, `1.964e-6`, `1.312e-6` m³. Reporting only B1’s first `r≤1` can falsely imply success.

   The reading “budget” currently overlaps “both.” There are no explicit categories for a host abort, sub-model failure, deadline termination, exhausted allowance, or incomplete refined interval. The blanket requirement for authorization after “a failure” also conflicts with C0 intentionally reproducing one.

   **Amendment:** Define success as a committed endpoint satisfying both M47 tests; report carry debt separately. Use disjoint outcomes: budget only, refinement only, either independently, neither within completed tests, and specified unavailable/censored outcomes. Distinguish expected experimental failures from infrastructure or binding failures.

   B1 can isolate the iteration-budget setting after identity is established. Add a bounded **combined budget-plus-refinement arm** if joint rescue matters; current “both” does not test that combination. Add a **coupled host-tolerance arm** if retaining causal claims about host effects on flags or whole-chunk recovery. Otherwise narrow those claims to the standalone deck.

10. **[P2] Predictions need frozen scoring rules and an updated disclosure of prior evidence.**

   **Evidence:** P1 yields **10/15 far-limited** when scored on the final head-limiting component, but **15/15** when “far at any iterate” suffices. The registration does not select between these readings or distinguish the overall M47 limiter.

   Under the stated terminal-segment switching rule, neither A2’s nor A3’s first flag is “switching”; P2 misses. P3 hits under its stated definition. P4’s supporting T9 is a **one-piece mock checkpoint-generation regression**, not a native two-piece restart test: [test_w4b3.py:1010](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/tests/test_w4b3.py:1010). P5’s rationale that switching cannot settle with more iterations contradicts W4b-2t’s C64 result, which converged at iterate 10.

   Attempt 1 also contains A2: its `iterates.json` is byte-identical to attempt 2’s, and its reconstructed records agree.

   **Amendment:** Freeze endpoint/component choices, denominators, missing-data treatment and prediction-specific hit/miss rules. A validly executed failed I must count as a P4 miss, rather than become unscored through the dependent “unread” result. Preserve original predictions alongside amended ones and disclose the trajectories exposed by this review. State whether attempt-1 evidence is excluded or supplementary; do not pool duplicate A2 evidence as an independent run.

11. **[P2] The binding needs complete inventories, and hashes alone do not enforce archive protection.**

   **Evidence:** Registration §7 names three arm directories as comparators, but the `W4b3_A*.json` call/provenance records reside **outside** them. The inherited tracer observes Python file opens, not native subprocess input reads; `digests` silently omits paths no longer present: [w4b3.py:1960](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3.py:1960). Manifest verification checks listed files, not additions to an inventory.

   The source archive directories are owner-writable (`drwxr-xr-x`). The read-only guarantee is therefore a conduct statement unless enforced by the launch environment.

   **Amendment:** Bind the parent records, selected checkpoints, complete stream/deck inventories, every staged input and `.dist`, outputs used in readings, and any attempt-1 evidence. Explicitly inherit executable/library/configuration binding. Verify upstream digests at consumption and refuse missing inputs or unexpected inventory changes. Enforce source read-only access for native children; require distinct resolved destination paths and copied inputs, with no writable links into the source archive. Write-once records need exclusive creation and failure tests.

12. **[P3] Freeze archive readings before replay launches and revise the cost accounting.**

   **Evidence:** §8 places “the readings” after B and C, despite archive-first selection. The quoted 20–25 seconds is approximately the parent’s **mean per chunk**, not per eight evaluations. A2’s archived `1353.679 s / 230 iterates` scales to about **47.1 s per eight**; A3’s `1942.009 / 483` scales to **32.2 s**. These remain rough estimates, not guarantees for difficult chunks.

   **Amendment:** Write and bind Stage A’s census, classifications, known tolerance evidence and remaining questions before launching replays. Specify arm order, launch eligibility, whether all tolerance factors run after an earlier success, process-group deadline enforcement, and accounting for failed launches and retries. Recalculate the maximum work after replacing B2 or adding interaction arms.

## Verification performed

- Used `rg --files`, `rg -n`, `nl -ba … | sed -n …`, `head`, `tail`, and `ls -ld` to inspect the registration, parent registration/record, listed implementation and replay tools, relevant tests, prior diagnostic records, and archive permissions.
- Ran read-only in-memory scripts with `.venv/bin/python -B -c …`, using:
  - `w4b_ladder.read_iterates_jsonl`: reconstructed **804 committed records and one partial record**; checked all 15 flags, three controls, fields, counts, updates, and checkpoint availability.
  - `numpy.load(..., allow_pickle=True)`: inspected checkpoint state, native seeds, carry and M49 tags; cross-checked NPZ flags; reproduced A3’s drywell capacity/peak `0.051734247106743 m³` and minimum carry `−3.145632789234665e-6 m³`.
  - Direct computations of residual ratios, projections, limiting-component counts, contact/slice changes and native-failure inventories.
  - `pf_logs.read_pfidb`, `kinsol_native`, `phase_complete`, `dump_at`, and step-table parsing: inspected all seven A1 chunk-20 decks, their inputs, completion evidence and failure locations.
  - Pure comparator checks: proved the ×10 deck identity, W4b-2k’s extra deck changes, R0’s missing-field acceptance, and the legacy regex’s zero-match problem.
  - JSON equality and SHA-256 comparison: confirmed attempt-1/attempt-2 A2 iterate equality.
- No files edited, native solves launched, or test suites run.