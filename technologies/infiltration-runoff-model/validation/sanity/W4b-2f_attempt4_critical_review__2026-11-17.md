**Accept with corrections**, in this order: (1) record the remaining R2 aggregate-tolerance limit; (2) record the two test limitations below; (3) qualify §15 accordingly and close the completion under §8-4. **No attempt 5.**

**1. [P2] R2 — All requested attempt-3 probes now trigger rejection, but aggregate equality remains approximate.**

Read-only diagnostic **D1** applied each mutation separately to in-memory copies of attempt 4, using W4b-2p attempt 3 as R2’s reference. **D5** checked E1 against recomputation from the inputs.

| Mutation | R2 result | Unexpected values / findings | E1 |
|---|---|---:|---|
| Delete `L_RC_keys` | differs | 0 / 1 | incomplete |
| Replace `L_HC_keys` with float keys +0.5 | differs | 1 / 0 | incomplete |
| Duplicate `host_common.at[0]` | differs | 0 / 1 | incomplete |
| Increase an OBS m³ `d` by `5e-13` | differs | 1 / 0 | incomplete |
| Add a NaN fate aggregate | differs | 1 / 0 | incomplete |
| Add a nonnumeric fate aggregate | differs | 1 / 0 | incomplete |

Additional D1 probes changing OBS `b` and an mm `d` by `5e-13` also produced one unexpected value each. Thus the specific accepted mutations in §14.2 items 1–2 are repaired.

However, adding

`dense_map.S_HC.by_fate["undefined (no supply difference)"] = 5e-13`

still returns **“no unexpected difference”, `n=0`, `n_findings=0`**, although the recount is zero. It increases expected class (b) from **12,687 to 12,688**. E1 rejects it.

Both aggregate branches accept differences within `1e-12`: [w4b2p.py:2622](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:2622), [w4b2p.py:2644](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:2644). This falls short of §8-4’s finite number **equal to** the count. It is a remaining R2 validation limit, without a demonstrated error in the landed accounting.

**2. [P2] Tests — §14.2 item 3 is substantially corrected, with two remaining coverage limitations.**

The archived JUnit contains **394 passes: 252 + 60 + 47 + 35**, with zero failures, errors or skips (**D2**). It includes ten B1 cases, 28 B2 cases and TI_F3.

The real-reader propagation is now implemented as requested. TI_F3 generates the actual failed mappings, substitutes each separately, and checks E1, the decision and Q3: [test_w4b2f.py:668](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/tests/test_w4b2f.py:668). My independent read-only diagnostic **D6** reproduced:

- OBS `unread (lists)` → **E1 fail**, **incomplete**, **Q3 miss**.
- Dense mapping `unread (dense values)` → **E1 fail**, **incomplete**, **Q3 miss**.

Two limits remain:

- **`host_common` still is not in A4’s sectional matrix**, despite §8-4 explicitly naming it. The accompanying comment still calls it new, overlooking the inherited correspondence: [test_w4b2f.py:1357](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/tests/test_w4b2f.py:1357). B1 covers a duplicate endpoint and changed endpoint value, but does not cover inherited `host_common.n`. D1 confirms that changing `n` is actually detected by R2; this is a coverage omission.
- **B2 does not require identification of the targeted edge.** Its assertion accepts any message containing the record identifier: [test_w4b2f.py:1593](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/tests/test_w4b2f.py:1593). In diagnostic **D9**, I disabled the G→B check in memory and simulated either deletion or corruption of that digest. B2’s assertion still passed because Z, L and S reported the changed **G file**. Those downstream findings do not establish detection of G’s missing or incorrect B digest.

These are test limitations, not evidence that the implemented audit misses those edges.

**3. [P3] Binding — The implemented audit covers every registered digest edge; no binding regression found.**

`audit_chain` checks B’s two products, the ten predecessor-record edges, L→arrays and S→arrays: [w4b2p.py:3541](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:3541).

Read-only diagnostics **D3–D4** found:

- **14/14 actual edges present and matching**.
- **28/28 isolated in-memory edge deletions or digest corruptions detected**, without relying on cascading file-hash changes.
- **14,688/14,688 input hashes matching**.
- All **18 frozen archive hashes** and **six frozen repository-document hashes** matching.

**4. [P3] E1 — No remaining defect or attempt-4 regression demonstrated.**

Diagnostic **D5** recomputed the readings from the archive inputs: **zero differing substantive L leaves, zero mismatches across all 2,697 arrays, and zero differing Z leaves**. The baseline contract is complete.

E1 rejects every requested corruption and the fractional aggregate from finding 1. Its exact comparison against recomputation remains operative: [w4b2p.py:2045](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:2045).

The established qualification remains: recomputation is independent of L’s stored payload, but shares L’s implementation and definitions.

**5. [P3] Scientific reading — The landed results reproduce, with no scientific change found.**

Diagnostics **D5–D7** established:

- All substantive L sections and all **2,697 arrays equal attempt 3’s**.
- Independent arithmetic agrees with **all 16,605 labelled boundary fates**.
- E3–E8 are unchanged.
- E5’s outlet-chunk margin remains **9/13**.
- E8’s parent maximum is **0.0034944967696667883 L**; its interior-sample maximum is **0.0034653787039538517 L**.
- Q1–Q6 reproduce as hits, with **76, 1, 1, 7, 1, 26 clauses**.
- Unmodified R2 reproduces **(a) 303,396; (b) 12,687; (f) 3,921,124**.

The result remains accounting support for a timing hypothesis, with the inherited qualifications; it does not establish intervention efficacy.

**6. [P3] Conduct — The available evidence supports the registered sequence.**

Diagnostic **D8** verified preregistration `64fd3fe` before tests `27cdb6e`, before driver `804532f`. Every stage records `804532f`, attempt 4, AC power and an asserted caffeinate chain containing `-s -i`.

All **65 closure hashes match the build commit**. B records zero changed or dirty closure files. The recorded stage times match §15; the landing commit follows S. The current preregistration differs from B’s bound version through its later landing update, which does not invalidate the historical closure.

Source comparison found changes only to `_flatten`, `_tol_of`, `r2`, the new `audit_chain`, and the relevant constants. No scientific-rule function changed. No conduct defect was found.

**7. [P3] Record — §15’s landed numbers are accurate; its aggregate guarantee needs qualification.**

The supported row, R2 counts, chain result, unchanged outputs, scores and conduct statements are supported by the diagnostics above.

The phrase “an aggregate … only as a finite number equal to … its own count” overstates the implementation: [completion record:562](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2f_completion__2026-11-15.md:562). Record the `1e-12` acceptance tolerance and the concrete fractional-count counterexample. Also record the missing common-host count coverage and B2’s inability to distinguish direct edge detection from downstream hash failures.

These corrections document the remaining R2/test limits; they do not require changing the landed scientific reading.

**Stop-rule decision:** The remaining substantive gaps are **R2 and test-matrix gaps only**. I found no defect of E1, binding, scientific readings or conduct. The corresponding record qualifications therefore fall under [§8-4’s stop rule](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-14-W4b-2f-completion-prereg.md:317): **close the completion with these stated limits; do not make attempt 5.**

The timing-intervention registration must carry [record §10.4](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2f_completion__2026-11-15.md:272), including:

- Frozen phases, populations, denominators, signed shares, the **1/3** threshold, **2/9 L** and **0.1/9 L** floors, and exact **9/13** outlet margin.
- Complete OBS/dense populations and directional definitions; P11/P12 misses, weak sub-floor fates, mixed later P items, censoring, residual growth and I_Q/T_Q/restart limitations.
- C/H controls, Q/restart roles and C′ inner-step ceilings; timing changes separated from refinement, tolerance and floor changes.
- Capture availability after the host solve; time ownership, pending/delivered water, booked sources, rowwise conservation, iteration, convergence, failure and rollback.
- First wetting, cap transition 30–31, onsets 34–37 and 50–53, named peaks, four windows, odd halves, rain-off and dry-out.
- Success criteria on named observables, considering accuracy and cost, plus this review’s R2/test limits and the shared-implementation qualification on E1.

## Verification performed

Read the attempt-3 review, preregistration and amendments, record §§14–15 and inherited qualifications, relevant driver/test code, commit differences, and attempt-4 records, arrays, JUnit and log summaries.

Ran only read-only `.venv/bin/python -B` diagnostics from the repository root: R2 mutations; isolated digest-edge mutations; input, frozen-file and closure hashes; pure-reader recomputation; E1 checks; separate real-reader failure propagation; decision/scoring reproduction; independent boundary-fate arithmetic; and the B2 assertion counterexample. An initial reader-summary print encountered an auxiliary field without `state`; the corrected diagnostic completed.

**No tests, package stages, ParFlow runs, replays, meters or coupled runs were launched. No file was modified, created or deleted. No commit was made.**