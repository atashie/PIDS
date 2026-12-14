Amend before building — the archive is usable, but checkpoint addressing and identity comparisons would reject valid replays, and consequential projection, selection, and scoring rules remain unspecified.

1. **[P1] The registered start checkpoint is off by one.**

   **Evidence:** [Registration:110](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-12-07-W4b-3c-late-flags-prereg.md:110) specifies `c<k>.npz`, with `k` the parent’s commit index. Stream indices are zero-based; [w4b_ladder.py:1231](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b_ladder.py:1231) writes `c{k+1:04d}.npz`. The archive gives:

   | Arm / root attempt ID | Parent `k` | Start checkpoint | Checkpoint after observed tiling |
   |---|---:|---|---|
   | A1 / 18 | 17 | `c0018.npz` | `c0022.npz` |
   | A1 / 42 | 33 | `c0034.npz` | `c0038.npz` |
   | A1 / 49 | 37 | `c0038.npz` | `c0039.npz` — cut |
   | A3 / 102 | 96 | `c0097.npz` | `c0100.npz` |
   | A3 / 108 | 100 | `c0101.npz` | `c0104.npz` |
   | A3 / 114 | 104 | `c0105.npz` | `c0108.npz` — cut |

   All six correct start checkpoints have empty queues. Their schema supports the proposed projection: removing `refine_meta` permits a fresh scheduled replay past the explicit refusal at [coupler.py:2159](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:2159).

   **Amendment:** Freeze this addressing convention and table. Validate start time, host chunk index, tags, schema, cursor and identifier consistency before projecting. Specify that this is a fresh prescribed replay, including a fresh stopping counter. The cut endpoints contain pending work; validate that queue against the unrun remainder, then exclude it **for endpoint comparison only**. Do not apply the start projection’s empty-queue condition to those endpoints.

2. **[P1] Ancestor evaluation counts do not determine the registered restore offsets.**

   **Evidence:** [Registration:118](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-12-07-W4b-3c-late-flags-prereg.md:118) derives offsets from ancestors’ evaluation counts. But the host resets its restore counter when the host chunk changes ([parflow_host.py:971](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:971)).

   For A1 root 18, the committed tiling’s offsets are **16, 0, 8, 0**; summing all ancestors gives 16 for every quarter. For A3 root 102, they are **16, 0, 0**. Thus the registered wording fails on later siblings.

   There is another omitted mapping: archived committed records can have `attempt=2` or `1`, whereas a prescribed G3-flag chunk has `attempt=0`. N50 explicitly removes this field ([w4b3b.py:126](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3b.py:126)); §4 mentions only lineage, chunk indices and names.

   **Amendment:** Freeze an offset per committed host chunk, derived from discarded attempts **within that chunk**, and verify it against native names. Validate and explicitly map `attempt`. Apply one complete bijection to every filename reference, including earlier sub-chunks’ pressure outputs, source files, host rows and endpoint `ic`. Keep the iterate record’s `host.rejected` unchanged.

3. **[P1] The endpoint comparator would falsely fail A3 because of historical `n_near`.**

   **Evidence:** Host snapshots contain `n_near`, the length of `dump_near_misses` ([parflow_host.py:889](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:889)). A fresh host starts that list empty, and `restore_from` does not restore it. The A3 candidate checkpoints carry a nonzero historical prefix.

   `_map_ck` only removes refinement metadata and maps `ic`; `state_equal` exempts four other bookkeeping fields, **not `n_near`** ([w4b3diag.py:51](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3diag.py:51)). An in-memory comparison changing only this counter failed with `ck.host.n_near`.

   **Amendment:** Compare the interval’s counter increment, or explicitly exempt the historical counter while independently checking the replay’s dump-retry inventory. Register this narrow exception before execution; do not discover and broaden state exemptions after B0 fails.

4. **[P1] Requiring a pressure output from every native attempt rejects legitimate archived failures.**

   **Evidence:** §4 and carry-forward (e) require nonempty “outputs and step tables” without distinguishing successful and unsuccessful native launches. Some decks belonging to the proposed **committed B0 tilings** legitimately lack `press.00001`, including A1’s `c0018p0a0`, `c0019r12p1a0` and `c0019r12p1a1`. Later ladder launches recover them.

   The old comparison permits symmetric absence ([w4b3b.py:188](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3b.py:188)); replacing that with unconditional presence creates the opposite error.

   **Amendment:** Bind a per-launch evidence contract. Require endpoint pressure for launches that produced a usable endpoint; require the archived failure evidence and matching output absence for unsuccessful launches. Every attempted deck must remain in the inventory. Require nonempty tables where the archive has them, and explicitly handle evidenced aborts without tables. Symmetric disappearance of required evidence must fail.

5. **[P1] A lineage has no uniquely registered replay depth.**

   **Evidence:** [Registration:107](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-12-07-W4b-3c-late-flags-prereg.md:107) makes a lineage eligible if **any** flagged path projects to depth 3 or 4, but B-tile uses “d*” as though it were unique. Several lineages have multiple flagged paths. Nothing decides between qualifying paths predicting different depths, or addresses other paths predicting beyond the allowance or not scaling.

   **Amendment:** Register a deterministic aggregation. For example: replay each eligible lineage once at the **maximum qualifying depth in `{3,4}`**, recording every other path’s outcome. This tests a candidate schedule; it does not establish that every path predicted its success. Freeze the resulting eligible lineage/depth list in stage A.

6. **[P2] The scaling statistic is descriptive, but the convergence projection needs safeguards.**

   **Evidence:** In [A-3:88](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-12-07-W4b-3c-late-flags-prereg.md:88),
   \[
   \bar\rho=\sqrt{\rho_1\rho_2}=\sqrt{X_{\rm quarter}/X_{\rm parent}},
   \]
   so the child cancels. A synthetic sequence of attempt summaries `256 → 2 → 4` is classified “length-scaling” and projects depth 3, despite deterioration at the latest halving. These are illustrative numbers, not archive readings.

   The median of four residual norms is a reasonable tail summary, but can conceal a terminal spike or oscillation. It is not the booked stopping statistic. For an ordinarily stopped converged control with at least four evaluations, the preceding three evaluations failed the stopping test; its four-point median can therefore remain above one.

   **Amendment:** Keep the median and thresholds as explicitly conventional descriptive quantities. Before using them to select replays, register a separate projection rule. One conservative option is to use the last-four maximum, require contraction at **both** depth transitions, and extrapolate using the worse transition ratio. Otherwise report “projection unsupported.” Specify finite-value checks, exact boundary handling and rounding.

   The existing logarithmic formula is algebraically valid for its geometric assumption; neither `0.6` nor `0.95` establishes that assumption. A flagged quarter with `X≤1` should trigger a consistency failure under the stated stopping rule, rather than receive an improvised depth.

7. **[P2] Different start states and changing limiting components confound the length interpretation.**

   **Evidence:** Only a discarded attempt and its first child share a start state. Later siblings begin after earlier commits ([coupler.py:2428](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:2428)). The archive’s path structure includes both relationships. Changes in storage, pressure, carry, contact and the carried native step accompany some depth comparisons.

   Also, `R` is a maximum across heads and capture. Different depths can therefore compare different residual mechanisms. Capture is not simply a volume proportional to duration: its target includes incoming carry and clipping ([coupler.py:1348](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1348)).

   **Amendment:** Record whether each edge shares its start state, and report head and capture scaling separately alongside the aggregate. Mark changes of limiting family/component. Restrict claims of length scaling to comparable edges, or explicitly call the remaining projections operational heuristics along the archived refinement policy. For cut lineages, distinguish observed-path extrapolation from the unobserved remainder tested by B-tile.

8. **[P2] The feature contract conflates the head limiter with the M47 limiter.**

   **Evidence:** `R=max(r,|c|/1e-7)` is the correct normalization for the actual success rule at [coupler.py:2399](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:2399). Here `cap_resid_m3` is already a nonnegative maximum absolute capture gap; the absolute value is redundant.

   However, top-level `limiting` and `limiting_raw_m` describe **heads only**. The combined limiter is archived as `m47.limiting` ([coupler.py:2081](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:2081)). A sign sequence of changing head components is not a signed trajectory of one residual, and says little about a capture-dominated oscillation.

   `wl.slices` stores the head mask, not a separately named seepage mask. The latter is recoverable as its complement under [coupler.py:639](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:639).

   **Amendment:** Report both limiters, both tolerance violations, and their component identities. For signed trajectories, hold the component fixed; derive signed capture gaps from `delivered_m3-target_m3`. Define seepage masks as complements, with A1’s drywell fields “not applicable.” Preserve input/trial contact versus output fullness distinctions. Call discarded attempts’ final evaluations **terminal**, not “booked.”

9. **[P2] The populations reproduce, but G-A needs stronger structural assertions.**

   **Evidence:** The archive reproduces six flagged roots, twelve flagged paths, and 29 resolved roots. The resolved roots cover their complete parent intervals. The unrefined controls are deterministic: A1 commit 14 for its first flagged lineage and commit 32 for both later ones; A3 commits 95, 99 and 103.

   Nevertheless, [Registration:99](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-12-07-W4b-3c-late-flags-prereg.md:99) does not specify duplicate identifiers, missing whole attempts, inconsistent terminal events, or interval coverage. “Eight for a … refined attempt” can be misread as eight for every refined descendant. “Path” requires a quarter in §2, while A-4 needs paths terminating at depth 1.

   The inherited `_chunk` selects only `attempt==0` ([w4b3diag.py:167](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3diag.py:167)); it must not be reused unchanged.

   **Amendment:** Freeze an ID-based population manifest. Define control paths as maximal observed root-to-leaf paths, including depth-1 leaves. Require unique IDs, valid depth/parent relationships, contiguous evaluation indices, explicit terminal events and complete interval coverage except the two registered cuts. Require eight evaluations for discarded refinements and committed flags; use acceptance events for converged attempts. Distinguish unavailable planned descendants from missing records.

10. **[P2] The host census is feasible, but its archive join must be specified.**

   **Evidence:** Attempt 3’s `host_work_log` lacks attempt IDs. I verified that every launch maps uniquely to an evaluation’s attempt using the host chunk/restore identity, and that the work-log names equal the native deck inventory. Thus no rerun is needed.

   The old `deck_census` scans an entire chunk ([w4b3diag.py:216](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3diag.py:216)); that chunk can contain a discarded parent, discarded child and committed quarter. The iterate’s `host.native` describes only the final piece.

   **Amendment:** Register the launch-to-attempt join and require one-to-one ownership, exhaustive reconciliation and matching inventories. Include every piece, rung and dump retry. Gate missing native evidence separately from residual availability; never turn missing logs into zero failures. Carry-forward (a) must reach this reader, not merely repair the old whole-run summary.

11. **[P2] Gate I needs an explicit scientific comparison and bookkeeping projection.**

   **Evidence:** G3-flag does not produce G3’s complete archive bit for bit. M40’s two `other:refine_*` columns exist only under refinement, and discarded work is accumulated into the next committed row ([coupler.py:1878](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1878)). Those columns cannot equal a replay that omits the discarded attempts.

   Conversely, the registered gate names evaluations, natives and the endpoint but does not expressly require committed host/piece rows or M40 booked/proposal arrays. “N50 comparison” is insufficient to define these additional obligations.

   **Amendment:** Enumerate the compared objects and exemptions. Compare scientific committed series, host/piece rows, M47/M49 books and M40 booked/proposal work; preserve and report refinement work separately. Validate lineage before stripping it. Require expected chunk/evaluation counts, endpoints and fields—not just equality of whatever survives filtering. Test omission on both sides, an extra commit, and an altered scientific field independently.

12. **[P2] The recursive schedule is feasible, but its full execution contract is incomplete.**

   **Evidence:** I checked structural feasibility of depth-3 and depth-4 schedules for all six candidate parents; all pass the current floor and clock constraints.

   Nevertheless, Q3 calls the leaves “equal,” while recursive integer splitting can make them unequal. The inherited `subchunks` helper distributes remainders differently from recursive `refine_split` ([w4b3diag.py:318](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3diag.py:318)). M49 then splits each leaf in the opposite odd-unit order: its **second** piece takes the extra unit ([parflow_host.py:1143](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:1143)).

   G3 also retains `stop_flagged=3`, so B-tile may stop before all prescribed leaves run.

   **Amendment:** Specify base `1e-6 d`, recursive first-child-extra splitting, the actual refinement floor and explicit refusal on an impossible split. Specify two-piece refresh M49, leaf-based host cap `round(leaf/32,6)`, submodel fraction `1/128`, and 40 network substeps. Preserve the stopping rule and report attempted/flagged/unrun leaves separately. Success requires the complete prescribed interval and every committed leaf satisfying M47. A demonstrated flag remains failure even if a later deadline censors the remainder.

13. **[P2] P5 has uncovered outcomes; P3–P4 are not independent of reading-rule amendments.**

   **Evidence:** [Registration:134](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-12-07-W4b-3c-late-flags-prereg.md:134) gives workable denominators for P1–P4, with failure precedence. But P5 does not cover a mixture of **resolved plus unread/censored**, without a demonstrated failure: neither its hit nor its stated unscored condition applies.

   P3 and P4 directly use A-3’s classifications. Changing the statistic, thresholds or admissibility rules changes those scores. P5 additionally depends on selection and the unresolved lineage-depth rule.

   **Amendment:** Freeze prediction predicates separately from amended diagnostic outputs. Score P1/P2 on terminal committed evaluations and their stated component predicate. For P5: any valid B-tile failure → miss; a nonempty frozen eligible set with every member resolved → hit; otherwise → unscored. An I failure is unread; a killed I is censored. Include eligible but unlaunched lineages in the denominator.

   The disclosed older diagnostic values legitimately inform P1/P2; these are forecasts across configurations, not predictions made without related outcome knowledge. I found no evidence establishing undisclosed tuning on the new G3 residual trajectories.

14. **[P2] Carry-forward is faithfully copied, but package-specific binding and conduct remain necessary.**

   **Evidence:** The nine items match [the parent record:247](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-3b_refine_on_flag__2026-12-06.md:247); item (i) strengthens cleanup. Their roles differ:

   - Stage A needs disposition-aware census logic, strict field checks and binding.
   - Stage B needs corrected failure classification, five-rung handling, strict identity comparisons and durable launch evidence.
   - The old A0 projection and full G3 continuation metadata are inherited maintenance obligations; repairing them does not validate this package’s new projection.
   - The promised work log should explicitly include M40 discarded work where required by the parent’s §12-5; native attempt IDs alone do not supply that history.

   “W4b-3b’s binding, with (g)” does not automatically bind the new source archive. Its current [comparator list:393](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3b.py:393) targets earlier archives.

   **Amendment:** Bind the attempt-3 streams, arrays, checkpoints, native inventories and dependencies, parent records, construction mapping, executable/configuration, projection recipe and staged copies before consumption. Seal stage A’s populations, eligibility, depths and replay order before B. Verify inventory additions, removals and expected absences.

   Freeze an arm/root replay order before seeing values. Charge B0, failed launches, killed launches and retries to the allowance; enforce deadlines on process groups. Preserve launch commands and AC-gate results. Keep B’s stated suites-and-manifest scope explicit: reusing the old `stage_B` unchanged also launches native gates. None of these choices should be made after inspecting stage A.

**Verification performed**

Read-only inspection of the registration, governing parent amendments and records, cited implementation, and attempt-3 archive; no edits, pytest runs or native simulations.

- Reconstructed lineage trees and terminal-event populations. Confirmed A1’s **200 committed / 112 discarded** evaluations and A3’s **552 / 104**, including every depth subtotal in §0. Confirmed A2’s **20 depth-0 plus 4 depth-1 refinements**, no flags, and no partial records in any arm.
- Confirmed flagged commit IDs, resolved populations, cut remainders, checkpoint addressing and start-queue feasibility.
- Checked required field presence, finiteness and capture tolerance without calculating or reporting the registered features, `R`, `X`, ratios, projected depths or classifications.
- Verified launch ownership and native evidence availability; exercised the counter-only endpoint-comparison failure in memory.
- Verified twelve candidate schedule constructions structurally. Rechecked eleven selected archive hashes against parent input maps; all matched. The three streams were absent from those particular maps. This was not a complete archive integrity audit.
- The registration’s disclosed prior residual, fill, carry and diagnostic results are value-based knowledge; its additional evaluation and lineage census is structural. This review supplies no new registered numerical readings.