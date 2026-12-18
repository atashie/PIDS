# Architecture comparison: final record (2026-12-17)

**Registration:** `docs/plans/2026-12-14-architecture-comparison-registration.md` (§1 to §8, with §6.1 to §6.6).
**By:** the reviewer (pids-5d). **Status:** for Arik's decision; revised after the independent Codex read in §6.
**Sources:** `armA_baseline__2026-12-16.md`, `armB_C1__2026-12-16.md`, `armA_network_rules__2026-12-17.md`,
`armC_ATS_C3__2026-12-17.md` (all in this folder), `docs/strategy/2026-12-14-arm-D-upscaled-dense-network.md`.

## 1. The question and the short answer

**Question (§1):** does the slow agreement between network and host come from solving them as two codes that
exchange numbers, and which replacement is the cheapest route to a design tool?

**Answer.**
1. The comparison does not show that the two-code coupling is the cause. What evidence exists points away from it,
   weakly: up to 0.6 d on C1, the coupler with its unconverged chunks accepted and the one-system prototype give the
   same recharge to 0.18 %. That is agreement between two codes that share the network's rules, on one case, short of
   the registered 0.9 d. The coupler's errors on C1 and C2 are traced to those rules, which the prototype kept.
2. Neither replacement that ran is shown to be a cheaper route. The one-system prototype does not finish C1, and where
   it ran it took far longer than the coupler (its runs shared the machine, so no timing figure is claimed). ATS with
   a meshed trench is accurate and completes, at about 80 times ParFlow's wall time with untuned settings.
3. By the registered rule (§7) C1 reads "stalls elsewhere: no conclusion on the coupling". Item 1 is evidence outside
   that rule and is labelled as such.

## 2. Measures

| Arm | Case | Completes | Unconverged steps accepted | Observable against reference | Wall time |
|---|---|---|---|---|---|
| A, stop on flags (G4) | C1 | no, stops at 0.437 d | none | none | 11,280 s to the stop |
| A, stop on flags (G4) | C2 | no, disk guard at 0.685 d | none | none | 13,816 s to the stop |
| A, flags accepted (baseline) | C1 | yes | 110 of 208 chunks | R 2.8424 against 2.7702 m3 (+2.6 %; no mark was set for this baseline; the October coupler was +2.4 %) | 5,365 s |
| A, flags accepted (baseline) | C2 | yes | 220 of 273 chunks | ratio 1.2692, inside [1.07, 1.37]; S_eq(0.50) 0.9564, misses 0.98 | 7,413 s |
| A, scoped baseline (October) | C3 | yes | not recorded here | 149.7 to 149.9 L, inside T′ [142.8, 155.1] | not recorded here |
| B, one system | C1 | no: three runs stalled at 0.2412 d, three reruns at 0.61494 d, one tooling failure at 0.0969 d | none | none at 0.9 d; R(0.6 d) 2.6974 against arm A's 2.6926 | 2,933 to 3,332 s to the first stalls; 64,000 to 78,000 s to the second (side by side; no timing claim) |
| B | C2, C3 | not run (arm closed, §6.5) | | | |
| C, ATS, trench meshed | C3 | yes, four pairs | none (about 250 repeated steps per run) | 148.5 L against 141.9 L all-lanes (+4.7 %, 0.4 L outside the mark) | 5,800 s on 4 processes; ParFlow reference about 70 s on one |
| D, paper study | | no run | | | |

Arm B's solver-effort test (§7) failed in the gate rerun: failed attempts 33.7 % and 29.0 % of accepted steps in the
two windows, against limits of 2 % and 9.3 %. The featureless clay host alone (D5c) stalled on the registered solver
ladder at 0.600481 d; the redo rung of §6.2 was added for that, and C1 then stalled with it in place.

Step-halving (§5 item 4): arm A, not run for the baseline. Arm B: R(0.6 d) moves by 8e-5 m3. Arm C: 0.02 L for the
step limit, 0.06 L for the tolerance.

## 3. What was learned, with its strength

1. **Up to 0.6 d, accepting flagged chunks did not move C1's answer. (Measured, one case, partial event.)** Arm A's
   baseline with 110 flagged chunks and arm B's converged steps agree at 0.6 d to 0.18 % in recharge and to under 1 L
   in edge outflow and spill. Both share the network's rules, so this is not an accuracy result, and it says nothing
   about 0.6 to 0.9 d, where arm B has no answer. It is an indication that the flags mark slow agreement between the
   two codes more than an error in the observable.
2. **The coupler's errors are in the network's rules. (Read from archives by the executing session; the reviewer
   recomputed the budget row and S_eq only.)**
   - C1's +2.6 % is water the reference sends off the edge. In space it is +180 L deep at the drywell end and −85 L
     under the channel. Leading candidate, not shown: the drywell's wall exchange. Also: the channel has no loss
     through its bed.
   - C2's S_eq miss is the network's linear storage law, which drains 21 L where the reference fill drains 6 L.
   - The spill rule depends on the sequence of drain-piece lengths (5 L on C1).
   So C1's total is close with the water in the wrong places.
3. **One implicit system is not automatically robust. (Measured.)** The prototype stalls on arm A's own switching
   rules (the full-drywell head jump, then the dry-column closure), and its soil-cell failures and overnight crawl
   are not explained. Its sharing-rule difference (B7) was never bounded.
4. **A meshed trench in ATS gives the reference's storage effect. (Measured, one case, one construction.)** Equal to
   the reference at the end of rain (151.0 against 151.2 L). Its cost is set by 1 to 2 s steps; a mesh graded away
   from the trench saves a quarter. The settings were not tuned by an ATS user, so the cost is an upper sign, not a bound.
5. **Not learned:** anything about arm D; arm A's or arm B's behaviour on C3 in this comparison; any cost at a
   quarter acre; arm A's error under step halving.

## 4. The stop rules for the restart-sidecar line (strategic review §5)

| Rule | Reading |
|---|---|
| Needs accepted unconverged chunks to finish C1 or C2 | **Holds as written.** With the caution of §3 item 1: the chunks it must accept did not change the answer on C1 |
| Error does not fall under time-step halving | Not tested |
| Totals match only through wrong pathways | **Holds on C1** (§3 item 2), on the executing session's maps |
| Cost at a quarter acre cannot reach Arik's budget | No budget set. At 12 m2 an event costs 1.5 to 2 h |

Two rules hold. As written, the line is retired in its present form. What is retired is the pairing of these
network rules with this coupler at this cost; the reading of the rules (§3 item 2) carries over to any successor.

## 5. Recommendation (the reviewer's; Arik chooses)

1. **No result here supports building a monolithic solver or moving to ATS as host now.** Neither is ruled out: the
   prototype failed on arm A's own switching rules, and ATS's cost is for untuned settings.
2. **Do not reopen the sidecar's convergence work.** Nothing found puts the error in its flags; the traced errors
   are elsewhere.
3. **The open problem that the evidence does identify is the representation:** how a channel, a drywell and their
   fill exchange water with a coarse host cell. Two rules are shown to be off (no bed loss, the linear storage law)
   and one is the leading candidate (the drywell's wall exchange). Resolved runs that show the right behaviour exist
   and are cheap at box scale (about 70 s for C3 in ParFlow).
4. **Proposed next step, small and registered:** arm D's test 2. Resolved 2-D cross-sections of one repeat unit in
   ParFlow (loam and clay, three storms), and from them the storage, intake and exchange laws that a coarse cell
   must carry, compared against the rules above. It is a bounded investigation, not a choice of architecture.
   Its limits, from the arm D study: (a) a single repeat unit assumes a symmetry that a slope breaks, so the test
   needs a sloping strip of several channels beside it; (b) it covers only dense repeating fields, so a lone drywell
   or trench (C1's kind) still needs a represented or meshed feature; (c) carrying the laws in a host still needs
   one implicit system, which is what arm B set out to build; (d) resolved runs stalled on some earlier cases.
5. **Needed from Arik first:** the run-time budget per storm and site. Without it no route can be passed or failed on cost.

This recommendation rests on one or two cases per arm. It is a judgement, not a result of the decision rule, which
returned "no conclusion on the coupling".

## 6. Independent read (Codex)

`codex exec`, read-only, on the draft of this record against its sources. Each point was checked by the reviewer at
the cited lines before the page was changed.

| Codex finding | Action |
|---|---|
| "Seven stalls" hides one tooling failure; the cost range covers only the three long reruns | §2 row rewritten |
| "The flags were not where the error was" outruns the evidence: agreement is to 0.6 d, between codes that share closures | §1 item 1, §3 item 1 and §5 item 2 weakened |
| "Three rules known to be off" upgrades the drywell wall exchange from leading candidate to fact | §5 item 3 corrected |
| "About ten times more" is not a controlled timing | §1 item 2 and §2 reworded; no figure claimed |
| The ±2.4 % mark is not arm A's; the baseline has no mark | §2 corrected |
| Arm B's failed effort test and the featureless-host stall were omitted (registration §6.2 requires the latter here) | added under §2's table |
| Rejecting the monolithic and ATS routes outright is not established | §5 item 1 reworded |
| Arm D needs one implicit system, excludes lone drywells, and needs a sloping strip; "at once" cannot be promised | §5 item 4 rewritten with the four limits |

Confirmed by Codex without change: the other headline numbers; "stalls elsewhere, no conclusion on the coupling";
that the stop rule on accepted unconverged chunks holds.

## 7. Arik's decisions, 2026-12-17

Arik's reply to the four decisions put to him on this record, in his words: "1 Yes. 2 36 hours. 3 yes with a note that
we may need to reassess. 4 make a new recommendation for them".

1. **The unit-cell test (§5 item 4) is the next step.** Registered in `docs/plans/2026-12-17-unit-cell-test-registration.md`,
   as a nine-unit strip: Codex refused the single closed units of the first draft, which are end units.
2. **Run-time budget for the design tool: 36 hours per storm and site.** The fourth stop rule of §4 can now be read
   once a cost at a quarter acre is measured. None is: the coupled sidecar was never run at that scale (12 m2 costs
   1.5 to 2 h per event), and ATS was run on 14.4 m2 only. The one measured figure at a quarter acre is the featureless
   ParFlow host at 0.25 m, 0.8 to 7.1 h per event on 4 ranks (`STATUS.md` §4), which is inside the budget.
   So the budget rules out nothing measured so far; it does not show that any route with features meets it.
3. **The restart-sidecar line is retired in its present form, and this may be reassessed.** The code stays frozen and
   in place. The reading of its network rules (§3 item 2) carries over.
4. **The 1.5-hour sensitivity on the frozen coupler (ring distance 0.25 m) is not run.** The reviewer's new
   recommendation for the executing session is to build and run the unit-cell test under its registration.
