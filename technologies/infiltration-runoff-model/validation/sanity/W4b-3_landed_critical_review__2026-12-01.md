Accept with corrections — the no-proceed decision reproduces, but A1 has three committed early flags, making P4 a hit, and the binding and completeness claims require correction.

1. **[P1] A1 flagged before its abort; P4 is a hit.**

   The premise that A1 has no committed flagged chunk is false. Its [stream](/Users/arik/parflow-runs/w4b3_a2/A1/iterates.jsonl:148) records:

   | Chunk | Start, d | End, d | Event |
   |---|---:|---:|---|
   | 15 | 0.049525 | 0.052648 | `chunk_commit`, `flagged=true` |
   | 16 | 0.052648 | 0.055756 | `chunk_commit`, `flagged=true` |
   | 19 | 0.061921 | 0.064927 | `chunk_commit`, `flagged=true` |

   These are lines 148, 165 and 204, each preceded by a flagged acceptance. They are committed chunks, not abandoned iterates: see [coupler.py:2050](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:2050). All start before 0.075 d. A3’s first flag starts at 0.111104 d, before 0.27 d. Thus **both satisfy P4**; neither “miss” nor “unscored” is correct.

   The defect is [w4b3.py:1945](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3.py:1945): flags are read only from `coupled.npz`. A1 lacks that file, and line 1958 turns the missing reading into `False` while asserting `read=True`.

   **Correction:** preserve SA/SA2/S2 as historical artifacts and append a labelled correction: P4 **hit** in both analytical readings. Read committed stream events when a final NPZ is unavailable; distinguish unknown from false. A1’s S2 is a demonstrated failure. Correct the record’s “no flag,” “no archive,” and “wrong in kind” statements at [lines 20, 107, 166 and 172](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-3_transfer_rungs__2026-12-01.md:20). A1 experienced coupling flags **and subsequently** a host abort. Its screen still fails, so neither rung proceeds.

2. **[P2] PH does not bind the complete reader inputs; S2 has no binding check.**

   The [preregistration:294](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-23-W4b-3-transfer-rungs-prereg.md:294) requires every opened input and each consumed stage record’s digest. Neither B nor PH contains any path under `w4b3_a2`.

   Read tracing confirmed omissions including A0a’s native evidence, checkpoints and NPZ, other arms’ NPZ/control files, meter/link records, reference-chain records, SA2 and E2. It also found **80 H32p `.pfidb` comparator decks** outside PH’s manifest—the inherited omission persists.

   Moreover, [stage_S:2061](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3.py:2061) calls neither `require_ph` nor `_end_check_ph` and records no input digests. An entirely in-memory probe successfully computed S2 without PH; changing its supplied E2 package to `PASS` was accepted unchanged. T12g substitutes successful binding functions but never verifies that S2 calls them.

   SA2/E2 do check PH, but that checks only its listed files. Their recorded exit checks also do not themselves prevent saving a successful reading when verification fails.

   **Correction:** bind the actual stage-A inputs before rereading; record and verify SA2’s digest in E2 and both SA2/E2 digests in S2; enforce entry/exit binding in S2; fail closed on binding failures. Add tests that alter consumed inputs and assert refusal. Qualify §14-2’s “bound to PH” claim.

   Skipping the network rerun is reasonable for this change: Git differences and the recorded source hashes support unchanged shared implementation, while package/cases tests were rerun. That does **not** establish complete input binding.

3. **[P2] The repaired native identity can accept incomplete matching archives.**

   [_DECK_P and the readers:608](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3.py:608) recognize all **639 actual decks** on each side. Their terminal pressures and step tables compare successfully.

   However, memory-only counterexamples showed:

   - Hiding every terminal pressure on **both** sides still returns `pass_=True, compared=639`.
   - Hiding the same deck on both sides makes natives **and logs** pass with `compared=638`.

   `a0a_natives` rejects asymmetric absence, but accepts symmetric pressure absence. Both readers derive their inventory from whichever decks remain.

   **Correction:** verify a frozen expected inventory, require the necessary output for each successful native evaluation, and explicitly classify any permitted failed evaluation. Test shared omissions, not just one-sided omissions and empty directories.

   This does not overturn actual A0a identity: independently enumerating the directories found all 639 terminal pressures present. I also compared all 639 initial pressures and `.pfidb` files; none differed.

4. **[P2] The M40 repair is correct for this drywell but overly broad.**

   The actual repair is justified. [PlanarStack.state:70](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/exchange/planar_stack.py:70) omits the counters, and [the coupler’s M40 inventory:1807](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1807) excludes drywells. Attempt 1 reproduces `KeyError('n_steps')`; the repaired reader reconciles A2 with **2,120 checks** and A4 with **7,182**.

   But [_ck_counters:1635](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3.py:1635) drops **any** non-dictionary or partially populated state. The inherited reconciliation checks only finite `n_acc` when a state is absent. Removing wet segment 0’s counters and its booked rows in memory still passes, with **2,067 checks**.

   **Correction:** use the constructed model inventory to identify legitimately uninstrumented PlanarStack states. Reject missing/partial counter sets for expected RadialRichards models and validate the entire absent row. The current rule catches an ordinary finite booked row without a state, but can conceal joint loss of state counters and instrumentation. I found no such loss in the actual archives.

5. **[P2] Some completeness gates validate only the supplied subset.**

   Two reproducible counterexamples contradict the full-coverage requirement:

   - [C_sub:319](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3.py:319) accepts A4’s first chunk alone, retaining all 38 part names. Substituting that result leaves its overall screen passing, although 188 chunks were omitted.
   - [piece_meter_link:785](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3.py:785) passes with an empty `piece_rows` list and also with only the first of A4’s 378 pieces.

   TM3 tests a missing meter array while retaining the requested piece list; it does not test an incomplete list.

   **Correction:** require part-array dimensions to match the run’s times and constructed inventory. Derive the complete, unique `(chunk, piece)` population independently and require its exact coverage.

   Actual full-archive recomputation passes for **160/158/378 pieces** on A0a/A0b/A4, with maximum per-row discrepancy **2.168404344971009e-19 m³**. These are latent gate defects, not evidence that those actual meters are incomplete.

6. **[P2] “Infeasible” classification is broader than the justified interpretation.**

   For the observed A1 failure, §13-3 item 7 is a defensible screen interpretation: native evidence identifies a solver failure, S1 fails, and continuing to the reference chains preserves the screen sequence. It changed the continuation—without that interpretation, stage A would have stopped for the owner’s call.

   However, [stage_child:1684](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3.py:1684) classifies **every** `RuntimeError` or `SystemExit` inside `pair`/`run_coupled` as a model failure. Those exception classes can also represent implementation errors or refusals. The catch itself does not identify their origin.

   **Correction:** distinguish an evidenced native numerical failure from other exceptions, preserving stage-crash behavior for the latter. Add tests covering both. This does not change the classification of the archived A1 abort.

7. **[P2] Reported window quantities lack the promised coverage and terms.**

   [run_evidence:1344](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3.py:1344) sums whichever chunks fit inside a requested window without requiring that they tile it. Consequently, SA/SA2 report:

   - A2: `"0-0.9": 0.05043958245361029`, from a run ending at **0.184016 d**.
   - A3: `"0-0.9": 0.020978081410676433`, from a run ending at **0.309610 d**.

   These are partial-run sums labelled as full-window values.

   Separately, A4’s event budgets contain only network terms: `dV`, `inflow`, `exchange`, `outlet`, `return`, `closure`. The rain, runoff and host-storage terms required by [§11-3:401](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-23-W4b-3-transfer-rungs-prereg.md:401) are absent.

   **Correction:** mark unreached windows unread or explicitly label their covered intervals; supply the missing host/event terms or disclose the narrower report. The screen’s decision-window books correctly fail incomplete runs, so these reporting defects do not change the decision.

8. **[P2] The record overstates numerical implications and misdescribes halving.**

   [Record §4:112](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-3_transfer_rungs__2026-12-01.md:112) describes flags with “8 iterations, 2 halvings.” Both A2 and A3 have **zero halvings**. [coupler.py:2341](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:2341) exits the retry loop when `on_limit != "halve"`; `max_halvings=2` is inactive here.

   The “FO family that A4 screens” wording in [§10:209](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-3_transfer_rungs__2026-12-01.md:209) also exceeds the evidence. A4 screens one dry-loam FO construction and forcing. A0 establishes normalized identity/endpoint continuity on another limited window; it does not establish absolute accuracy or the whole FO family.

   **Correction:** state that these registered runs stopped under the flag rule or host failure, without diagnosing general infeasibility. Report zero feedback halvings. Restrict claims to the tested constructions, antecedent states and forcing. Retain the preregistration’s explicit limitations: G2 is not converged, conservation is not an observable-error bound, and A-R is one tolerance perturbation, not convergence. Qualify “bit for bit” as equality on the frozen common schema.

9. **[P3] Several small record statements need precision.**

   - A3’s **maximum absolute final carry** is `1.3123117605788907e-6 m³`; the extremal signed value is negative. Its summed final carry is `−7.408348530852326e-7 m³`. Label the statistic at [record:115](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-3_transfer_rungs__2026-12-01.md:115).
   - The network suite reports **1,458 passed, 2 xfailed**, not two ordinary skips; JUnit represents those expected failures using `<skipped>`.
   - The blanket assertion that sequence logs retain every stage’s AC launch exceeds the archive: attempt 2’s `sequence.log` has no registered E/S launch entries. E2/S2’s entries are present.

   **Correction:** use the precise carry statistic and pytest classification; distinguish retained power evidence from operator-reported conduct.

## Verification performed

All work was read-only. No file was edited, created or deleted, and no native solve or new archived reading was launched.

- **History and deviations:** inspected `git log 1d84cb1^..HEAD`, both repair diffs, and commit/launch timestamps. §14-1 precedes attempt 2’s B; §14-2 precedes PH/SA2. `ea3527c` preserves registered default behavior. `3714ae6` deliberately changes the registered non-FO M40 reader, exactly as §14-1 authorizes; inherited readers remain unchanged.

- **Attempt independence:** compared calls, stream settings, configuration/executable/library identities and common file inodes. Attempt 2 has its own B at `3714ae6`; corresponding run files are distinct, without shared inodes or symlinks. A0a/A0b/A4 inputs match attempt 1; A2’s stream settings match. Their scientific NPZ arrays reproduce exactly, excluding the declared wall-time field. Attempt-2 allowance use recomputes to **16,586.27750387462 s**.

- **Registered/post hoc separation:** recursively compared SA and SA2. Differences are confined to the repaired A0a identity, consequent A0/P1 and failing-arm lists, and post hoc/binding/timing metadata. Registered E’s tuple-key exception and S’s refusal reproduce from their logs; neither record exists. E2/S2 remain separate. This separation is sound, although both inherit finding 1.

- **A0 recomputation:** invoked the read-only identity and OBS readers using `.venv/bin/python -B`. A0a reproduces registered failure and repaired success: **309 records, 69 arrays, 81 checkpoints, 639 native comparisons, 639 step tables, 701 stream lines**, plus equal normalized meter records/arrays. Both `no_solve` records are `{n:0, all_ok:true, uses:[]}`; checking and exempting both follows W4b-2g §11-3’s intent. `_skeys` reproduces E2’s actual reference dictionaries.

  | A0b comparison | Maximum, b | Above b |
  |---|---:|---:|
  | Against G2 | 0.4008201741271859 | 0 |
  | Against D160 | 2.4376395937618964 | 109 |
  | Frozen G2–D160 threshold | 2.606604330443991 | 109 |

  All **1,640 keys** are read; population SHA-256 matches B (`8d634d807559…`). The schedule differs at six common positions, beginning at chunk 62.

- **Screens:** recomputed A4’s S1–S5 pass; A2’s end **0.184016 d**, flags **44,50,51,52**; A3’s end **0.309610 d**, flags **32,41,44,54,72,90,91,92**. A3’s minimum carry is **−3.145632789234665e-6 m³**, and both carry-bound failures reproduce. Independently parsed A1’s committed stream events, establishing finding 1.

- **References:** rebuilt all ten local baselines and the eight completed tightened readings; checked executed deck differences and restart hashes. Every completed reading equals its archived result:

  | Quantity | Absolute change | Tolerance |
  |---|---:|---:|
  | V8 ratio | 0.000322910 | 0.0491667 |
  | V8 S_eq | 0.000000253185 | 0.00233333 |
  | V8 gain | 0.0000781625 | 0.0111333 |
  | RC loam dry | 0.000824767 | 0.0445017 |
  | RC loam wet | 0.000644032 | 0.0445017 |
  | RC clay dry | 0.000536787 | 0.172033 |
  | FO loam dry | 0.0148839 | 0.2624 |
  | FO loam wet | 0.0128070 | 0.306033 |
  | FO clay dry | 0.00348232 | 0.299067 |

  Wet-clay storm logs end at **0.2873146/0.4960337 d**, short of **0.6 d**, with “Time step failed,” `rc=0`, and `capped=false`. Both chains are correctly incomplete; **P5 unscored and P6 hit** are correct.

- **Binding and tests:** rehashed all **748,818 PH comparator entries**, the executable and seven libraries: no mismatch or missing file. Compared source manifests and parsed archived JUnit reports. Ran **19 pure/read-only test functions**, plus **T9**, which verified the fixture digest and exact equality of all eight checkpoint contents. Ran the memory-only omission/binding probes described above. Full suites were inspected through their archived reports, not rerun.

- **Interpretations:** items **3, 5 and 7** were exercised; **8 and 9** were not exercised by native stage-B readings. Item 3’s soft-cap exemption and item 5’s own-schedule acceptance are reasonable within their disclosed scope. Item 7 is defensible for this evidenced native failure, subject to finding 6. None justifies discarding A1’s committed flags.