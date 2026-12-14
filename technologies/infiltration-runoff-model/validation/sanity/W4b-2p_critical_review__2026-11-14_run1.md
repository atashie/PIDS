**Do not accept the current “supported” designation as a complete registered result.** The numerical reconstruction is strong: I reproduced the substantive E2–E8 results. But E1 requires completeness **by content**, and mandatory outputs are missing. Under §13-5’s precedence, the package should presently be **“incomplete”**, not “supported.”

The correction order should be: complete and validate the registered outputs; repair binding, failure handling and prediction scoring; add the missing tests; then correct the record. Preserve the three attempts as historical artifacts.

**1. [P1] E1 passes an incomplete output package.**

The registration explicitly requires missing fields to produce “incomplete,” and makes that inventory part of E1. See [prereg:505](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-13-W4b-2p-pathway-prereg.md:505), [prereg:678](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-13-W4b-2p-pathway-prereg.md:678), and [prereg:828](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-13-W4b-2p-pathway-prereg.md:828).

Actual omissions include:

- **Per-substep, per-row numerical residuals; per-arm capped/uncapped exchange trajectories; dense signed carry shares.** These are computed internally but not persisted. `dense_reading` discards the shares returned by `_fc`, saving only carry states; `regime_arm` saves terminal totals. **Review diagnostic:** none of the 1,486 NPZ keys contains `eps`, `share`, `Ex_cap` or `Ex_unc`. See [driver:1161](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:1161), [driver:1514](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:1514).
- **Complete window outputs.** The windows lack arrival-source component trajectories/recompositions where that split is readable, and lack rowwise increments and extrema. They contain cumulative row storage/routing/exchange/delivery trajectories and total increments. See [driver:1205](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:1205).
- **The promised host comparisons and fine-boundary detail.** The 162 common C/H host times contain pond comparisons only, rather than pond **and host books**. L_QH’s 161 fine entries contain only `j,t,tot,labels`, rather than full boundary readings. See [driver:1499](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:1499).
- **The completed pathway table.** S contains boundary/chunk V/Ex/Out carry counts, supply and regime; it omits halves and P’s fill-water labels. Several new gates omit their numerical tolerances. T_c is not reported. See [driver:2415](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:2415) and prereg §2.6, §6.3, §8.3.

The checker verifies counts and asserted states, not enough actual content. **Review diagnostics, changing in-memory copies only:** deleting a required window’s entire trajectory, removing an actual OBS item while leaving its counters, or emptying H’s required host-chunk list each returned:

```text
{'complete': True, 'missing': []}
```

S checks the arrays’ hash but never opens them to validate their required contents. See [driver:1589](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:1589), [driver:2397](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:2397). Reconstructability from upstream archives does not satisfy an explicit reporting contract.

**2. [P3] The substantive accounting numbers reproduce, including the registered denominators.**

These are **review diagnostics**, using independent arithmetic over archived arrays, retained records, checkpoints and meter books. I reused readers and network constitutive laws, but did not rely solely on the driver’s reconstruction or decision functions.

- **M46:** all six arms reproduce. Capped row-chunks are **327, 634, 327, 1,264, 1,264, 1,264**. Maximum flow-law link/outlet discrepancy is **2.99×10⁻¹⁷ m³**; identity-routing discrepancy **7.10×10⁻¹⁴ m³**; residual-prefix magnitude **4.49×10⁻¹⁴ m³**; schedule discrepancy **5.55×10⁻¹⁷ d**. Rebuilt dense books agree with saved comparison arrays within **5.02×10⁻¹⁶ m³**.
- **Fates and carry states:** zero mismatches for the five labelled comparisons’ 81 parent boundaries, 3,201 canonical samples and 80 chunk classifications. Undefined and below-floor samples remain in the 39-sample chunk denominator.
- **Halves:** all 74 readable halves reproduce using one timestamp; parents 74–79 correctly remain unread. Independently reconstructed total and arrival-source terms agree within **2.23×10⁻¹³ L**. Host-prefix and recomposition errors are well below their registered tolerances.
- **Classes:** independent storage and chunkwise directional allocation reproduce E within **5.56×10⁻¹⁷ m³**. The inward liner contribution is retained; C_id’s cumulative inward liner flow is about **0.03576 L**.
- **Mappings:** all **618/496 OBS items** and **69,658/57,175 dense items** reproduce item-for-item, including totals, means and **1,769/1,462 endpoint items**. Dense volume differences match exactly; depth discrepancies are at most **1.18×10⁻¹³ mm**.
- **R:** all five comparisons’ parent-boundary total terms, row terms and labels equal the frozen W4b-2l record exactly.

The decision counts reproduce as follows. “Boundary/chunk” columns use their respective full registered populations.

| Clause/carrier | L_HC | L_QH |
|---|---:|---:|
| Timing-led supply, FW/filling/outlet | 18/18; 16/16; 15/15 | 18/18; 16/16; 15/15 |
| FW Ex carries, boundaries/chunks | 18/18; 17/18 | 18/18; 18/18 |
| Filling V carries, boundaries/chunks | 12/16; 11/15 | 13/16; 12/15 |
| Filling Ex carries, boundaries/chunks | 16/16; 15/15 | 16/16; 15/15 |
| Outlet carries, boundaries/chunks | 11/15; 9/13 | 12/15; 10/13 |
| FW capped-carried boundaries | 16/18 | 16/18 |

E4’s L_HR half counts are **17/18, 15/15, 13/13**. E6’s row-18 shares are **0.6248803 at 44** and **0.5222874 at 48**; Out’s share at 60 is **0.5377486**. E7’s named total/outlet checks pass. E8’s maxima are **0.00349450 L at boundaries** and **0.00346538 L at interiors**.

Thus E2–E8 support the registered accounting interpretation. They do not repair E1. The outlet result is particularly thin: **9/13 is the minimum passing integer count**.

**3. [P2] Binding is correct for the files now present, but later stages do not enforce the registered binding contract.**

The inherited rule requires stages after G to reverify hashes of inputs they read. `_verify_B` checks source closure and HEAD; `_check_reads` checks archive-path membership only. It does not compare consumed scientific files with their B/G hashes. See [inherited prereg:464](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-13-W4b-2l-localization-prereg.md:464), [driver:2014](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:2014).

There are two additional holes:

- Cross-record verification runs **only when the digest entry already exists**. Removing a mandatory `consumed` entry bypasses that edge’s check. See [driver:2269](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:2269).
- Later-stage checks ignore scientific inputs outside the archive root and exempt generated filenames without ensuring every consumed generated record is hash-bound. B’s external-input classification does not close that later-stage hole.

**Review diagnostics:** the pure read checker accepted a listed input with an intentionally wrong in-memory hash, an unlisted external scientific pathname, and an exempt generated pathname without a digest. No file was changed or created.

This is an enforcement defect, not evidence that the landed inputs changed. My independent checks found:

- all **14,682 discovered input hashes** match B and G;
- all **16 supplement directory digests**, covering **857,063 files**, match;
- all **54 producer-inventory files**, frozen inputs/reviews, recorded predecessor edges and the L arrays hash match.

Cold discovery and the audit hook are meaningful improvements. **§12-1’s hashing pause is sound in its present scope:** the paused calls are pure inventory/directory hashing, whose bytes do not enter the scientific readings. Keep that exemption narrow. See [driver:2208](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:2208).

**4. [P2] Several gates pass missing/nonfinite evidence, and some failed gates do not suppress dependent readings.**

The registration requires missing or nonfinite gate inputs to fail. The following **in-memory review diagnostics** passed incorrectly:

| Perturbation | Observed result | Evidence |
|---|---|---|
| C_id retained chunk 44: `t=NaN`, missing `dt`, or `accepted` all NaN, separately | Z7 passes | [driver:635](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:635) |
| Remove that chunk’s clip evidence | Z7 passes; absence defaults to zero | [driver:646](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:646) |
| NaN in an R_h piece-meter class value | Z8 passes | [driver:794](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:794) |
| Half 44 piece-0 duration set to NaN | Half remains `read` | [driver:973](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:973) |
| Remove applicability’s supply evidence | Z11 passes | [driver:921](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:921) |

The recurring problem is comparisons with NaN, combined with maxima that can retain an earlier finite value.

Two propagation defects also matter:

- The aggregate arm pass excludes Z4, while E2 checks Z4 only on C_id and H. **Review diagnostic:** making Q_K’s Z4 fail can leave the decision “supported,” despite E1’s all-arm Z0–Z8 requirement. See [driver:1071](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:1071).
- L’s boundary/dense reading path does not consistently enforce Z11 before labelling supply-based readings, contrary to §13-8. See [driver:2320](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:2320).

I found no corresponding corruption in the landed inputs. These are demonstrated defects under other data, not explanations for a numerical discrepancy here.

**5. [P2] Prediction scoring mishandles unread evidence and truncated differences.**

P12 and P13 reproduce correctly: **70/156** P items satisfy P12, so it misses; **63,401/69,658 = 0.9101754** dense items satisfy P13. The QH descriptive share is **44,254/57,175 = 0.7740096**.

However:

- P2 tests `R["state"] != "unread"` literally, while the reader emits `"unread (no W4b2l_L.json)"`. **Review diagnostic:** that unread state with an empty difference list scores every comparison a hit.
- R retains only its first 20 differences; P2 uses that truncated list to determine which comparisons failed. Later comparisons’ differences can disappear from scoring.
- P4 relies on aggregate arm passes rather than its actual Z10 dependencies. **Review diagnostic:** making half 44 unread still allowed P4 to score a hit because the remaining filling count passed.
- P11 lacks an unscored state for missing prerequisite evidence. Its current “hit” cannot stand while E1 is incomplete.

See [driver:1574](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:1574), [driver:1771](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:1771), [driver:1780](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:1780). Score from complete per-comparison results and explicit dependency states, not explanatory strings or truncated diagnostic lists.

**6. [P2] The tests provide substantial coverage, but do not fully meet §8.2/§13-12.**

The archived attempt-3 JUnit results contain **142 passing cases: 60 W4b-2p, 47 inherited W4b-2l, and 35 W4b-2u**. This is not 142 new pathway tests. The real-reader integration test exercises all six arms, and the permitted toy-reader substitution is disclosed.

The important gaps are:

- The “schema-contract” check compares real output with hard-coded key sets. It neither compares the fixture with the real reader nor checks field types as promised. See [tests:1258](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/tests/test_w4b2p.py:1258).
- TI-F checks helper failures, not propagation to the promised `"unread (lists)"` / `"unread (dense values)"` outputs and downstream decision. See [tests:1266](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/tests/test_w4b2p.py:1266).
- Some tests under the stage-path heading call only helpers. The classification is therefore not entirely honest.
- Missing negative cases include the nonfinite/missing evidence above; operative Z10 timestamp, duration, host-prefix and recomposition failures; Z11 failures; missing cross-record digests; changed listed inputs after G; later external inputs; deleted output payloads with intact counters; and prediction dependency failures.
- The registered window cancellation/arrival-recomposition cases and exact regime-mismatch expectations are not adequately asserted.
- I found no comparable always-true assertion in the new pathway tests, but the inherited suite still includes `b >= floor or b < floor`, a tautology for finite budgets. See [inherited tests:689](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/tests/test_w4b2l.py:689).

Passing tests therefore establish less than the record’s “complete” implication.

**7. [P2] The record contains consequential wording errors despite its generally good caveats.**

The explicit caveats about informed phase selection, correlated samples, thin margins, and absence of demonstrated intervention benefit are appropriate. These statements need correction:

| Record claim | Correction |
|---|---|
| First-wetting storage difference is zero / exchange takes the whole difference | It is below the floor, not identically zero: ΔV is **0.00958 L at 30**, **0.11452 L at 31**; Ex’s share at 31 is about **0.9304**. |
| Timing ends “from 74,” leaving only 1.45 L arrival | At 74, **u=9.86311 L**, **D=11.31656 L**; at 75, **u=0.43690 L**. Timing is zero at 76. |
| C’s halved chunk captures the smaller pond | The shorter chunk 62 leaves a smaller pond for **chunk 63’s capture**, followed by delivery at 64; likewise 68→69→70. |
| Chunk 13’s supply is below the floor | That describes its majority state: **26/39 undefined**, **13/39 carrying**. It is not true at every sample. |
| Common in-chunk host states and uniform-host/network exchange comparison are unavailable | State the exceptions: 162 C/H common host times, QH’s 161 fine boundaries, and readable halves. Uniform booked host exchange can be compared with reconstructed network exchange. |
| P is “timing-free” | P has an **explicit cancellation of u**; its remaining terms can respond to cadence. §13-10 explicitly forbids the timing-insensitivity inference. |
| Class (iii) “is the wall exchange” | Its differences are contact-carried under the directional allocation, with layer-47 and liner terms. Gross directional items are not interchangeable with net Ex. |
| Window ΔV extrema are positive 2.62, 2.78, 4.04 L | Those are absolute magnitudes of **negative** extrema; retain signs or label them absolute magnitudes. |

Evidence: [record:24](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2p_pathway__2026-11-14.md:24), [record:125](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2p_pathway__2026-11-14.md:125), [record:145](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2p_pathway__2026-11-14.md:145), [record:198](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2p_pathway__2026-11-14.md:198), [record:236](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2p_pathway__2026-11-14.md:236); numerical corrections are **review diagnostics**.

Also make explicit that these are predominantly **cumulative accounting differences**. A chunk carrying a cumulative difference does not identify newly arriving parcels in that chunk. Volume/depth representations and neighbouring samples are strongly dependent; P13 is not independent statistical confirmation.

**8. [P2] Units and state metadata remain incompletely implemented.**

The units rule applies to **every written JSON**, but only L and S carry the units table/check; B, G, Z and failure records do not receive equivalent coverage. The checker also misses numbers inside mixed numeric/null lists. **Review diagnostic:**

```text
_units_check({'unregistered_numeric_field': [1.0, None]}, UNITS) == []
```

See [prereg:17](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-13-W4b-2p-pathway-prereg.md:17), [driver:1982](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:1982). The arrays also need an explicit field/dimension/unit manifest rather than inference from implementation.

Other contract mismatches:

- Successful stage outcomes use `"complete"` rather than the registered success/refusal/failure/exception vocabulary.
- Failure attempt records omit power evidence, so the record’s assertion that **each record** contains it is false. See [driver:2443](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:2443).
- L_KQ/L_TQ acquire fate/carry/regime labels despite §13-13 requiring unlabelled books. This does not affect the landed decision, but should be corrected.

**9. [P3] The deviations and attempt sequence are substantially legitimate; the limits of the evidence should remain explicit.**

**Review diagnostics from git history, manifests, logs and attempt records:** tests preceded the initial implementation and the two corrective implementations; no commit falls between B and the stopping stage/S of an attempt. Each attempt’s successful records consistently name its own HEAD. The landing-header edit occurred after attempt 3’s S.

The two failures match §12-3/§12-4: attempt 1 failed L’s units check and left orphan arrays; attempt 2 failed S’s event-units check. The corrective changes address implementation omissions without changing populations or thresholds. The four disclosed fixture corrections do not relax assertions.

I found no failed-attempt output among later stages’ discovered scientific inputs. **But attempt 2’s records were read in the explicitly disclosed pre-attempt-3 scratch units check**, which computed decision-related objects in memory. That distinction matters; “nothing from a failed attempt was subsequently read” would be wrong. See [prereg:909](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-13-W4b-2p-pathway-prereg.md:909).

The archived amendments quote Arik’s continuation calls. I cannot independently authenticate those conversations or what the unarchived scratch display exposed. Likewise, before/after closure hashes support unchanged endpoints, not proof of no transient edit during B. These are evidence limits, not evidence of misconduct.

**10. [P2] The next package should first complete this archive reading; a timing intervention needs a separate causal registration.**

A narrow **archive-only completion and regression package** is justified before treating W4b-2p as formally complete. It should supply the missing outputs, repair the demonstrated checks, correct the prose and publish a newly bound result without rewriting the failed attempts or changing thresholds after seeing outcomes.

If Arik then chooses timing intervention, its registration should carry:

- **Exact time ownership and conservation:** distinguish changing delivery timing from changing drain/capture; acknowledge capture is known only after the host solve; define pending/hold bookkeeping and prevent double-counted sources.
- **Executable iteration semantics:** convergence criteria, iteration limits, failure behavior and complete rollback of host/network state, clocks, counters and books.
- **Controls and fixed numerical rules:** unchanged C and H controls, stated Q/restart roles, C′’s inner-step ceilings, tolerances, budgets and cost reporting. A carry floor, extra refinement or tolerance change is a separate intervention.
- **Frozen populations and difficult cases:** the full phase denominators; row-18 peaks 44/48 and outlet 60; onset failures 34–37 and 50–53; cap transition 30–31; W_32, 62–64, 68–70 and 73–75; QH’s rain-off behavior; six unread odd halves.
- **Complete diagnostic obligations:** signed cumulative and incremental books, residual growth, class-direction identities, P’s timing-sensitive remainder, event brackets/censoring, host storage/saturation, spill/return exclusions and applicability checks.
- **Inherited qualifications:** I_Q’s dry-out limit, T_Q’s Q-only scope, restart-half scope, original failures/amendments and W4b-2l’s unchanged “mixed/no method-directed step” result.

These requirements follow [W4b-2u record:398](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2u_coupling_interval__2026-11-12.md:398) and [prereg:549](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-13-W4b-2p-pathway-prereg.md:549). The intervention’s predictions must concern observable improvement and conservation, not merely another successful accounting decomposition.

## Verification performed

- Read the preregistration, amendments/deviations, prior prereg review, landed record, driver, tests, relevant inherited readers/solver/storage code, and W4b-2u/W4b-2l records and qualifications.
- Inspected all three attempts’ available records, logs, JUnit results, manifests and relevant git history/diffs.
- Used repository-root **`.venv/bin/python -B`** for read-only reconstruction of M46, boundaries, dense samples, halves, class identities, mappings, clause counts, predictions and R.
- Independently hashed discovered inputs, all supplement directory digests and producer-inventory files, frozen inputs and output/predecessor records.
- Exercised pure checkers with **in-memory copies only** to demonstrate the reported failure modes.
- Did **not** run pytest, any package stage, ParFlow, replay, meter or coupled execution. HEAD remains `ecef54a`; tracked diff remains empty.

**No file was modified, created or deleted. No commit was made.**