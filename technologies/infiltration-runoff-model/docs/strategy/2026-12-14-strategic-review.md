# Strategic review of the represented-network line (2026-12-14)

**Author:** the reviewer session (Claude), for Arik. **Checkout:** `da92121`.
**Inputs:** my own reading of the plan, the execution log and the latest records; an independent Codex audit
(`reviews/strategic/2026-12-14_codex_strategic_review.md`), whose main claims I checked against the files it cites.
An Antigravity package digest was requested as a third read; see `package-index.md` for its state.
**Not done:** no simulation was rerun. Cost figures for alternative routes are estimates, not measurements.

Each statement below is marked **[record]** (a file says it) or **[judgment]** (my inference).

## 1. Verdict

1. **[record]** After 11.7 weeks (the plan's floor was 6), no coupled validation rung has passed as registered.
   The four passes (G0, V1a, V1b, V7) are featureless or standalone. See `STATUS.md` §3.
2. **[record]** Since 2026-10-21 the work has been almost wholly on the coupling's numerics. Of the 22 packages from W4b-2v to
   W4b-3f, 18 diagnose coupling numerics, 2 repair accounting (W4b-2l, W4b-2p), 1 completes a contract (W4b-2f) and 1 is a
   transfer test (W4b-3). Over all 44 packages from W4b-1b to W4b-3f with W5-i: 23 coupling numerics, 13 physics or transfer,
   7 accounting and readers, 1 process completion (Codex's one-class-per-package assignment, counted by the executing session
   from `package-index.md`; W4b-2f, W4b-1i and W4b-2n are arguable and do not change the picture). Between 2026-10-05 and
   2026-10-21 six packages did concern contact physics or transfer (W4b-2c, 2w, 2r, 2t, 2s; later W4b-3).
3. **[judgment]** The foundations are real and reusable: the network module, the wall-exchange sub-model, the reference series,
   the ParFlow host know-how, and a long list of located defects. They are not a model of a site.
4. **[judgment]** For the stated first deliverable, a design tool, the current line fails on cost before it fails on physics (§3).
5. **[judgment]** The line should be frozen at the close of W4b-3f and put through one bounded comparison (§5) before more work is spent on it.

## 2. Why the line stalls

**[record]** The method iterates a partitioned coupling outside the host: a ParFlow chunk, a network solve with frozen host state,
a convergence test on heads and capture, a rollback and retry, a refinement into sub-chunks. Each difficulty was met with a
new mechanism (M1 to M52). Each mechanism fixed the window it was built on:

- the contact-area jump at an empty segment (W4b-2t: five non-convergences converge in 3 to 4 evaluations);
- refinement on a flag (W4b-3b: the dry-loam run completes);
- a larger iteration budget (W4b-3e: the dry-clay stop moves from 0.315 d to 0.437 d, and no further).

**[record]** The sensitivity to the coupling interval is not removed by tightening the inner solvers (W4b-2u: 24.9 budgets,
coupling-led; the restart split alone 0.033). End totals can agree while the exchange pathways differ
(scoped baseline §4; W4b-2q: resolved 82 L of subsurface intake against 0.09 L represented).

**[judgment]** These are the signs of a stiff, switching exchange solved by fixed-point iteration between two codes.
The exchange is stiff because the fill empties and fills in minutes while the clay responds in days, and it switches
because contact, capture and spill are on/off rules. A fixed-point iteration converges only when the coupling is weak or
strongly damped. First wetting of dry soil and a full drywell are the cases where it is strong.
More budget and more refinement buy a later stopping time, not a guarantee. The strongest counter-argument is that every
defect so far was local and was fixed locally; that is true, and it is also what an endless sequence looks like from inside.

**[judgment]** Two design choices add to the difficulty and are not part of the physics: kinematic routing, under which a
sump is a pit that cannot overtop (so capture and spill are sidecar rules); and communication through restart files, which
makes every extra evaluation cost a full host chunk.

## 3. Fit to the goal

| Requirement | Current line | Basis |
|---|---|---|
| Variable horizontal resolution | No. ParFlow's horizontal grid is uniform. At patent spacing the host needs cells of about the trench width everywhere | **[record]** plan §3.1 |
| Variable vertical and time resolution | Yes (graded layers, adaptive chunks, sub-cycling) | **[record]** |
| Robust across soils and antecedent states | No. Dry clay and two-storm runs do not complete | **[record]** W4b-3e §0 |
| Run time for design sweeps | No. 21 to 26 s per chunk on a 12 m² box at G2r, about 60 s at G4; 3.1 h of run time (3.25 h with the launch) to reach 0.44 d of one event. The featureless host alone takes 0.8 to 7.1 h per event at a quarter acre | **[record]** W4b-3 §3, W4b-3e §1, G0 §7 |
| Sparse mode (1 m host) as the fast path | Unproven. The one comparison was not readable; 97.5 % of sparse sump cells were pits | **[record]** W5-i |

**[judgment]** A design sweep needs tens to hundreds of events. At the measured cost the current line cannot supply them even
if every flag were removed.

## 4. The process

**[record]** Pre-registration and independent review prevented false passes; many records say so, and the Codex reviews
found real defects. The cost has grown out of proportion:

- W4b-3d: about 10,000 s of build gates before 466 s of diagnostic replays.
- W4b-3f: an archive reading (1,612 s as first built: about 1,140 s for the reading itself and about 470 s for seal checks, prereg §13-2, `bc585d3`) behind a 3 h gate; attempt 1 failed on a test-count parser, attempt 2 on the trace
  scope, attempt 3 is running a third full gate (`fb889e7`).
- At least 10 registered readings since October were 'incomplete' or 'not read' because of a registration, reader or driver
  error by the executing session, not because of a physical result (the memory index lists them as 'my error').
- W4b-2f needed four attempts and four reviews to complete an accounting contract.
- The 2026-12-13 disk cleanup deleted a regression test's inputs; the coverage was replaced by a skip.

**[judgment]** Keep: a frozen question, observable, comparator, tolerance and decision rule before a run; matched controls;
conservation checks; sealed accepted artifacts; independent review at milestones. Drop: two review rounds per
sub-package; full historical test suites before archive-only readings; scoring of predictions whose outcome is known;
amendment cycles for reader bugs. A tooling failure is not a registered miss and should be fixed and rerun with a one-line log entry.

## 5. Recommendation

**Step 1. Close and freeze (this week).** Let W4b-3f finish, because it is launched and archive-only. Register no new diagnostic
package on the restart-sidecar line. Push `main` (it is 415 commits ahead of `origin`) and decide what in `~/parflow-runs` must be kept.

**Step 2. One bounded comparison (two weeks, time-boxed, registered on one page).**

Cases, all with existing references on the 3 m x 4 m box:
(C1) dry-clay drywell, first wetting (the V4 run that stops); (C2) two-storm open trench (V8); (C3) loam trench (V2b).

| Arm | What | Why | Estimate |
|---|---|---|---|
| A | The current sidecar, G4 | The baseline. Already measured; no new runs | 0 |
| B | **Monolithic prototype**: the network's storage and exchange unknowns in the same Newton iteration as a small finite-volume Richards host with a surface-ponding unknown | Tests directly whether implicit coupling removes the flags. The box is about 4,600 cells, so a sparse-matrix prototype in Python is enough. Reuses `pids_network` closures | 1 to 2 weeks |
| C | **ATS** (Amanzi-ATS): featureless partition case, then a trench with local mesh refinement | Open source, unstructured meshes, implicit Richards and diffusion-wave overland in one solve. Tests whether a host with local refinement makes a resolved or half-resolved trench affordable. Capabilities to be confirmed from its documentation before any install | 2 to 4 weeks for a baseline |
| D | **Upscaled dense network** (paper study only): at patent spacing the network is periodic, so a unit-cell solution could supply an effective surface storage, intake capacity and lateral conveyance layer to a coarse host | The usual route for tile drains and dual-permeability media, and the natural fast path for a design tool. A hypothesis, not yet tested here | 2 to 3 days |

Measures, frozen before the runs: completes with no accepted unconverged step; error on the registered observables;
wall time per event; behaviour under time-step halving. MODFLOW 6 is not proposed as a host: its unsaturated-zone package
omits capillary diffusion **[to verify]**. Commercial codes are out of scope by Arik's choice.

**Step 3. Choose one route and give it one six-week milestone:** V2, V2b, V3, V4, V8 as registered, then a quarter-acre run with a stated run time.

**Stop rules for the restart-sidecar line.** Retire it if any of these holds at the end of Step 2:
it needs accepted unconverged chunks to finish C1 or C2; its error does not fall under time-step halving; its totals match only
through wrong pathways; or its measured cost per event at a quarter acre cannot reach a design-sweep budget that Arik sets.
Tolerances and observables are not changed after a failure.

## 6. How reviews will run from now on

Arik's decision (2026-12-14): the reviewer session is the gate and replaces the per-package Codex reviews.

1. **One-page registration** per package: question, the rung it advances, observable, comparator, tolerance, decision rule,
   stop rule, cost budget. A package that advances no rung needs a stated reason; no more than two such packages in a row.
2. **One review before the run and one after**, by the reviewer session. The reviewer calls Codex or Antigravity itself at
   milestones or where a second read is worth its cost.
3. **Outcomes are of two kinds:** a physical result (hit or miss, never reworded), or a tooling failure (fixed, logged in one line, rerun).
4. **Gates in proportion:** the tests of the changed code plus a smoke run. The full suite at milestones only.
   A gate should not cost more than the experiment it protects.
5. **Mechanism register:** every mechanism in the default configuration is listed with the record that justifies it. A new one needs an ablation.
6. **Status first:** `STATUS.md` is updated in the same commit as any record that changes a rung.

## 7. Repository organization

Done on 2026-12-14 (non-breaking, on branch `review/repo-status-2026-12-14`, to be merged when no package is between its gate and its record):
`STATUS.md`; this document; `docs/strategy/package-index.md`; the review files committed; status lines of three stale READMEs corrected.

Proposed for a pause, not done. Every move below breaks something and needs compatibility imports and new manifests:

| Now | Proposed | What breaks |
|---|---|---|
| `parflow/cases/w4b*.py` (drivers that are also libraries) | shared code extracted to a package; one folder per experiment holding its registration, driver, record and reviews | bare imports between drivers; `parflow_host.py`'s import path; source-closure bindings |
| `validation/sanity/` (176 records and 77 reviews in one folder) | `experiments/<id>/` or at least `validation/records/` and `validation/reviews/` | links in plans and records; path-bound inventories; `reference.py` `DEFAULT_ROOT` if the series move |
| plans in both `/docs/plans` and the model's `docs/plans` | root plans from June archived with the in-house engine | links |
| `forward-model/`, `benchmarks/`, root `scratch/` | `archive/` | tests that port-check closures against `forward-model` |
| `~/parflow-runs` bound by absolute path | a versioned reference bundle with a manifest, kept in two places | every existing binding; do not rewrite old seals |

Other findings: the executing session's memory file is 242 KB and its index line alone is about 20 KB, loaded into every session;
it should be compacted to the current state plus pointers to the records.
