**Accept with corrections**, in the order below. The numerical evidence supports **registered: “not read”; post hoc: “partial.”** I found no defect requiring another native run. The corrections concern reader completeness, unread handling, and the record’s claims.

1. **[P2] Classification: binding — D4’s manifest omits Z9.**

   §11-5 names Z0–Z11, but `load_d` deliberately supplies no E items, and `gates_arm` never evaluates Z9’s class identities. Thus “every D4 item passes” is stronger than the implemented manifest establishes. [Prereg:477](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-17-W4b-2d-delivery-prereg.md:477), [driver:1157](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2d.py:1157), [driver:424](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2d.py:424).

   **Read-only diagnostic RD7:** I reconstructed the omitted Z9 checks using each arm’s archived E items and the carry view. All six families pass on all four arms; the largest discrepancy is **1.11×10⁻¹⁶ m³**, with no missing items. This repairs the evidential gap for this review, but the package should record those results explicitly.

   Be precise about the correction: inherited `w4b2p.gates` reports Z9 separately from its aggregate Boolean. Add its family results without silently inventing a new decision threshold. Mark genuinely inapplicable checks, including R_h’s half checks, explicitly. [Inherited gates:1189](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:1189).

   The implemented three-view routing is otherwise sound: **D** for Z1/Z7/Z11; **R** for Z4/Z8; **c** for boundary pending and pathway books. M46’s capture and carry interpolation is corrected after its delivery-based network reconstruction. RD7 reproduced every archived implemented Z result and the complete pathway report.

2. **[P2] Classification: scientific reading — D5 silently reads malformed populations.**

   `d5` discards the error lists returned by `obs_index` and `dense_index`. It also lacks the cross-comparison completeness and budget checks used by D1/D2/R6. [Driver:267](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2d.py:267).

   **Read-only diagnostic RD12:** modifying only in-memory copies of archived T−H rows produced:

   | Input defect | D5 OBS state | Items retained |
   |---|---|---:|
   | Duplicate key | read | 1,640 |
   | NaN difference | read | 1,639 |
   | Missing item | read | 1,639 |
   | Changed budget | read | 1,640 |

   These should produce **“report unread.”** Preserve parser errors, require the expected population and frozen budgets, and extend coverage beyond the existing whole-comparison-`None` case. [Tests:181](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/tests/test_w4b2d.py:181).

   **The landed D5 inputs are unaffected:** their complete statistics reproduce exactly.

3. **[P2] Classification: record — restore the registered qualifications and narrow the interpretation.**

   Record §10 omits several limitations explicitly required by prereg §10-11: inherited event censoring, host residual growth, I_Q/old T_Q/restart limitations, prior P11/P12 misses and mixed later P readings, the shared-definition independence qualification, and the prescribed-mode-only precedent. These should remain visible in the landed interpretation. [Prereg:399](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-17-W4b-2d-delivery-prereg.md:399), [record:196](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2d_delivery__2026-11-19.md:196).

   **“D80 about ties H” is defensible as a specified distance-to-Q summary, not equivalence.** R6 is **1.0029922804 over 496 eligible OBS items**, and their dense maxima are also close. Nevertheless, T−H has **139 OBS exceedances**, maximum **3.36745 b**, and dense discrepancies up to **5.95132 b**. The archived run walls—D80 **1,183.22 s**, H **1,349.15 s**—do not demonstrate halved wall cost; they are also historical measurements, unlike the registered C0/D80 cost comparison.

   The pathway language should describe **net partitions**, not the fate of identical captured water. At boundary 60, the extra **10.07086 L delivered** includes **1.22089 L additional capture** and **8.84997 L less pending**. Its partition is **3.92811 L exchange, 5.43375 L outlet, 0.70899 L storage**. At boundary 36, most of the cumulative extra delivery remains exchange, not storage. The table is correct; the accompanying “goes into storage/outlet” prose is too categorical. [Record:139](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2d_delivery__2026-11-19.md:139).

4. **[P3] Classification: method (M47) — §8-1 item 5 asserts a false algebraic equivalence.**

   With §1’s \(D=A-c\),

   \[
   |R-D|=|R+c-A|=|c_{\mathrm{out}}|.
   \]

   This equals the clipped convergence residual only when \(R+c\ge0\). For \(c=-2\,tol_{\rm cap}\), \(R=A=0\), the original book quantity is **2 tolerances**, while the clipped residual is **zero**. The cited \(|R-A|\) example does not establish equivalence because §1 defines \(D=A-c\), not \(A\). [Prereg:196](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-17-W4b-2d-delivery-prereg.md:196), [driver:338](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2d.py:338).

   Retain §10-2’s clipped convergence rule, but describe it separately from the original book clause and the independent debt check. The current debt check rejects the example above. **No landed result changes:** all archived carries and retained capture residuals are exactly zero.

   Otherwise, the implementation satisfies the amended M47 contract:

   - The plan uses starting pond and the starting-state cap; §12-1’s axial extension correctly adds outgoing link capacity and the positive last booked accepted-exchange **rate**, restored through the checkpoint. [Coupler:1262](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1262).
   - Every evaluation uses checked read-back; delivery updates are clipped and unrelaxed; capture is excluded from Aitken; convergence commits the evaluated delivery rather than the next proposal. [Coupler:2139](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:2139).
   - Precommit failures restore host/submodel state and preserve incoming carry. Publication failure stops the run; published carry advances after `chunk_commit`. Handoff tags, malformed-carry refusals and restart suffix handling are present. [Coupler:1951](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1951), [coupler:2267](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:2267).
   - The stated refusals are implemented, subject to the disclosed prebuild interpretation allowing a duration selected before the loop. All native arms use fixed schedules.

   **RD3/RD10:** D80/D160/D320 contain **80/160/320 committed chunks**, no flags, maximum **5/4/4 iterates**, zero carry and exact captured/delivered array equality. Across **1,717 evaluated iterates**, clipped targets reconstruct exactly; inflow×duration agrees with delivery within **1.09×10⁻¹⁹ m³**.

5. **[P3] Classification: conduct — distinguish recorded checks from inferred continuous protection.**

   The archived run/meter power checks are AC at both ends. Native children exited successfully within their deadlines; total child time is **79.69 minutes**, and meters total **6.45 minutes**. Recorded launch free space ranges from **103.9–211.1 GB**; recorded post-run space remains at least **103.5 GB**. Fresh-directory checks, the run lock, existing-record refusal and preservation of both gates support the intended conduct.

   Two claims need qualification:

   - The child’s `asserted: False` tests whether an assertion names **that child PID**. Its nonempty assertion list and outer `caffeinate -s -i` command support the parent-protection explanation. They do not constitute a continuous assertion trace. This is **not evidence that sleep occurred**, nor a reason by itself to reject D3. [Assertion reader:1347](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2u.py:1347), [record:73](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2d_delivery__2026-11-19.md:73).
   - “The manifest verified at the start and end of every stage” overstates B/B2: their full manifests are constructed **after** their suites. Subsequent archived checks pass, with native end checks in timer records. Reading-stage records also do not retain power/caffeinate evidence comparable to the run/meter records. The chunk disk rule enforces the **20 GB stop**, without retaining a per-chunk history proving the stated 50 GB margin throughout. [Build:1417](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2d.py:1417), [disk rule:634](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2d.py:634).

   Current executable and all seven recorded library hashes match B2. Its source hashes match except for the prereg’s later **LANDED status sentence**; the frozen prereg matches the B2 commit. That disclosed status addition is not an undisclosed computational change.

6. **[P3] Classification: record — correct the “48 decks” explanation; the gate2 deviation itself is justified.**

   **RD6:** D80 has **274** decks against the reference’s **275**. There are **37 unequal shared-name decks**, all differing only in `Geom.domain.ICPressure.FileName`, plus **5 D80-only names and 6 reference-only names**. Thus 48 is the identity reader’s combined discrepancy count, **not 48 D80 decks differing only in filenames**. [Record:79](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2d_delivery__2026-11-19.md:79).

   The general deck gate is appropriate: it verifies predecessor-dependent initial conditions and other dynamic keys against explicit rules while preserving the parent deck’s remaining settings. It does not simply waive deck differences. [General gate:493](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2u.py:493).

   **RD4:** gate and gate2 differ scientifically only in D80’s V result and the consequent D4 result; remaining differences are stage, binding, timestamps and post-hoc metadata. Their implemented Z/book evidence is identical. B→B2 changes are confined to the driver, its tests and prereg; the shared computational path is unchanged. Keeping the failed gate, rebuilding B2, gating fine arms on gate2 and preserving both S readings is correct post-failure conduct.

7. **[P3] Classification: scientific reading — the principal landed readings reproduce.**

   **RD1/RD2/RD15:** C_id, H and Q’s 1,800 archived items match W4b-2u E exactly. Direct item arithmetic reproduces the common **1,640 comparable keys**, identical budgets, RD6’s reference maximum/count and D2 populations. Rebuilding the seven parts and eight comparisons reproduces the entire archived readings object.

   | D1 population | T−Q maximum / b | C_id−Q maximum / b | T exceedances | C_id exceedances |
   |---|---:|---:|---:|---:|
   | OBS | 12.805833 | 37.567638 | 403 | 652 |
   | V_F rows | 18.733093 | 31.674360 | 23,142 | 34,571 |
   | V_F totals | 14.874392 | 26.882888 | 1,229 | 1,901 |
   | Depth rows | 23.581379 | 40.009320 | 25,703 | 35,455 |
   | Depth means | 18.542694 | 35.744205 | 1,352 | 1,931 |

   All D1 populations fail both rules. OBS’s limits are **12.5225459647 b and 217**.

   D2 reproduces **40/40** in each wall cell and **38/39, 40/40, 33/33** in the scored storage cells. Outlet remains unscored; its final cell is **2/2**, insufficient for a scored claim. D3 is **1.0192393911**, passing.

   D5’s signed extrema and counts reproduce. Every population meets the registered “decreasing” comparison. OBS successive same-method distances are **12.77934 b** and **6.54323 b**; **6.51674 b for D320−Q is a cross-method distance**, not another same-method refinement.

   The pathway report reproduces all **81 boundaries, 80 dense chunk summaries and four windows**. Through boundaries 14–30, storage differences are zero and extra delivery equals extra exchange within **2.75×10⁻¹³ L**. Final additional capture/delivery is **1.38819 L**. These are strong bookkeeping results, subject to finding 3’s interpretation limits.

## Verification performed

- Confirmed HEAD **695eee5**; inspected relevant history/diffs, prereg amendments, prior-review passages, landed record, coupler, forwarding, driver, inherited readers and tests.
- Used bounded read-only shell inspection and repository-root **`.venv/bin/python -B`** diagnostics on JSON, NPZ, XML and hashes.
- Recomputed D0 through its read-only identity readers: **all nine components pass**, including coupled arrays, checkpoints, native outputs, stream, meter and E items.
- Reconstructed comparisons, D1/D2/D5/R6, M47 books, implemented Z gates, omitted Z9 checks and pathway readings.
- Inspected archived test evidence: **125/125** package tests at B; **130/130** at B2; **1,237 passed, two skipped** in the network suite; **207 passed** in cases. Golden-regression evidence supports the unchanged lag path. No tests were rerun.
- Checked archived stage verifications and rehashed the source closure, executable, seven recorded libraries and reference E. I did **not** independently rehash all 345,239 comparator files. Reader recomputation shares package definitions and is not independent physical validation.

**No file was modified, created or deleted. No commit, package stage, test run, ParFlow run, replay or meter was launched.**