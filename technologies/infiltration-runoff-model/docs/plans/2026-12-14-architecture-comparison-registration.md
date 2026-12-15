# Registration: architecture comparison (2026-12-14 to 2026-12-28)

**Status:** DRAFT by the reviewer session. It becomes binding when the executing session has filled the items marked **[E]**
and the reviewer has accepted them. **Decision behind it:** Arik, 2026-12-14, option A of
`docs/strategy/2026-12-14-strategic-review.md` §5: freeze the restart-sidecar line and compare approaches for two weeks.

## 1. Question

Does the slow agreement between network and host (W4b-3f: error falls 4 to 5 % per round at 207 intervals) come from
solving them as two codes that exchange numbers? If so, which replacement is the cheapest route to a design tool?

## 2. Freeze

No new package on the restart-sidecar line until this comparison is read. Its code, records and archives stay as they are.
The line is not retired; the stop rules in the strategic review §5 are applied at the end.

## 3. Cases (3 m x 4 m box, existing references, nothing re-derived)

| Case | Rung | Observable and tolerance, as registered in the plan §5 | Reference files |
|---|---|---|---|
| C1 | V4, dry clay drywell, first wetting | Ordering and signs gate; magnitudes reported | **[E]** file names and sha256 |
| C2 | V8, two-storm open trench | Storm 2 / storm 1 delivery 1.22 ± 0.15; vessel ≥ 0.98 full in the gap | **[E]** |
| C3 | V2b, loam amputated trench | Arrest 0.77 x S_drain, ± 10 % of the deficit | **[E]** |

Tolerances and observables are those of the plan. They are not changed after a result.

## 4. Arms

| Arm | Work | Who | Budget |
|---|---|---|---|
| A | Current sidecar at G4. No new runs; numbers taken from the W4b-3e and W4b-3f records | reviewer | 0 |
| B | Monolithic prototype: network storage and exchange unknowns in one Newton system with a finite-volume Richards host and a surface-ponding unknown. Sparse matrices, Python, reusing the `pids_network` closures. New directory `prototype/monolithic/`; nothing existing is edited | executing session | 10 working days |
| C | ATS: capability check from its documentation only (unstructured mesh, local refinement, one surface-subsurface solve, internal sources or embedded features). An install is a separate decision after the check | reviewer | 2 days |
| D | Upscaled dense network, paper study: what a unit-cell solution would have to supply, and which existing reference runs could test it | reviewer, with a Codex read | 3 days |

Who does what is the reviewer's default and Arik may change it.

## 5. Measures (frozen now)

For each arm that runs, on each case:

1. Completes the event with no accepted unconverged step (yes or no).
2. Error on the registered observable against the reference.
3. Wall time for the event, and the machine and core count.
4. The same observable with the time step (or its upper limit) halved: the change is reported.
5. For arm B at the intervals where arm A flagged: Newton iterations per step.

## 6. Checkpoints and stop rules for arm B

- **Day 5 (2026-12-19):** the prototype host, without features, reproduces the G0 surface partition on the box within
  the G0 tolerance **[E: cite it]**. If not, B stops and that is the result. This guards against the overruns of June and July.
- **Day 10 (2026-12-28):** C3, then C1, then C2. Whatever has run by then is reported; the time box is not extended
  without Arik's decision.
- A failure of the prototype's own code is a tooling failure: fix, one log line, rerun. It is not a result.
- No mechanism is added to make a case pass. If a closure from `pids_network` is changed, the change is listed with its reason.

## 7. Decision rule

The reviewer writes one record with the table of measures and a recommendation; Arik chooses the route.

- B completes C1 and C2 with no accepted unconverged step and Newton counts do not grow at arm A's flagged intervals:
  the partitioned coupling was the cause. Recommend the monolithic route, with the host question (own solver or ATS) settled by C.
- B stalls at the same intervals: the cause is in the physics closures or the switching, not the coupling. Recommend work on the
  closures before any change of host.
- B does not reach the day-5 checkpoint: no evidence either way; recommend C or D on their own merits.

A run-time budget per storm and site for the design tool is still open (Arik). Until it is set, wall times are reported without a pass mark.

## 8. Reviews

One review of this page before any code (reviewer, once **[E]** is filled). One review of the day-5 checkpoint. One review of
the final record, with an independent Codex read. Gates: the prototype's own tests plus a smoke run; the full suite is not run,
because no existing code changes.
