# Critical review: W4b-1e capture-timing pre-registration

Date: 2026-10-02. Reviewed commit `a7d9b80`,
`docs/plans/2026-10-02-W4b-1e-capture-timing-prereg.md`, the current coupler and network
solver, and the original W4b-1d loam archives at L1/L2/L4.

**Scope correction:** this checkout contains a pre-registration, not landed W4b-1e test
results. Its status explicitly says “before any build or run.” Neither
`parflow/cases/w4b1e_timing.py`, `network/tests/test_w4b1e_timing.py`, nor
`/Users/arik/parflow-runs/w4b1e/` exists. The findings below concern the proposed design;
they are not gate verdicts on an executed package.

**Disposition: retain the staged diagnostic, but amend the registration before execution.**
The prescribed-history experiment is useful, and the capacity formula resolves the simple
half-capacity trap. However, the proposed decision cannot distinguish capture throughput
from pressure-history effects, cannot exclude a feedback-mediated timing mechanism, and
the network-only reconciliation is not generally conservative across the host/network
interface. Stage A can proceed after its interpretation, accounting and identity rules
are made precise. M20 should remain deferred until its conservation contract is repaired.

**1. HIGH — the “throughput” decision changes two histories and overstates what freezing
the host can exclude.**

Registration lines 104–111, 138 and 213–216 define a history as both per-segment capture C
and per-layer far pressure Ψ. Consequently,

    Δ_H = E(C_L4, Ψ_L4) − E(C_L1, Ψ_L1)

is a joint history effect. It is not a capture-only effect. A large difference could come
from Ψ, from C, or from their interaction. The near-constant E/capture ratio in the
coupled runs motivates a hypothesis; it does not resolve that confounding. The decision
rule does not actually require the reported throughput-ratio prediction to hold either.

Furthermore, holding C and Ψ fixed removes the feedback paths through which the lag
could change those histories. In the current code, the network's resulting volume
changes the drain-capacity cap, which changes subsequent capture; wall exchange also
changes the host pressures. A small timing effect with these quantities prescribed
does **not** show that the lag is irrelevant in the coupled system. It tests the direct
handoff effect conditional on the chosen histories, not its full coupled effect.

Before running, either rename outcome 2 **“history dependence; small direct handoff
effect on these prescribed histories”**, or add a small cross-history comparison. At
fixed schedule L4 and lag handoff, add `(C_L1, Ψ_L4)` and `(C_L4, Ψ_L1)` to the two
already planned matched histories. That completes a 2 × 2 comparison and reports the
capture and pressure effects conditionally, including interaction. No new ParFlow runs
are needed beyond A0. Even this extension cannot exclude a timing effect mediated by
feedback; its conclusions must retain that limitation.

The positive “delivery timing” reading is useful evidence for a coupled confirmation.
The negative branch should say that this isolated test does not justify building M20,
not that the lag has been rejected as the coupled storm drift's mechanism. The capture
law remains a candidate, not an identified cause.

**2. HIGH — re-solving only the network after the host has run leaves provisional water
in the host.**

Lines 166–174 prescribe a network/sub-model re-solve with actual capture D while keeping
the host's completed state. But `_host_step` has already applied the provisional
network's wall exchange and overflow return to the host (`coupler.py:467`). If the
re-solve changes either, the two sides book different interface transfers.

This is a conservation defect, not merely an inconsistency in Ψ. With E and O denoting
integrated wall loss and overflow, the resulting spurious combined inventory change is

    (E_old − E_new) + (O_old − O_new),

even when the re-solved network receives exactly D. Relabelling its ledger cannot undo
water already placed in the host's pressure/pond/runoff fields.

I checked a concrete flagged-iterate counterexample with the existing `NetworkSolver`:

| Quantity | Volume |
|---|---:|
| Initially empty, blocked vessel capacity | 7 L |
| Provisional capture C | 10 L |
| Provisional network overflow returned to host | 3 L |
| Proposed room = Vmax − Vend + C − O | 7 L |
| Host accepts half the request: actual D | 3.5 L |
| Host inventory change, with the provisional return | −0.5 L |
| Network-only re-solve's final storage | 3.5 L |
| Network-only re-solve's overflow | 0 L |
| **Spurious combined water gain** | **3 L** |

This is the fallback the registration promises for an unconverged iterate, so it need
not represent a converged capacity fixed point to expose the defect. An analogous
problem occurs when availability correction reduces wall loss after the host has
already received the larger proposal.

B6 needs cases with nonzero provisional return and availability-limited exchange, not
just reduced intake into a lossless vessel. Assert the actual host stores/meters and
network stores/meters jointly. A valid reconciliation must make every shared transfer
consistent on both sides, for example by restoring and re-solving the host as part of
the coupled correction. If no feasible conservative fallback is available, reject the
attempt or retain an explicitly failed diagnostic result; do not claim that a one-sided
re-solve prevents provisional water from escaping.

There is a second conservation gap even on the converged branch: lines 167 and 189 let
the network retain C whenever |D − C| ≤ 1 mL per segment, while declaring pending zero
and total delivered equal to total captured. Those assertions are not exact when C ≠ D.
Across 19 segments this allows up to 19 mL per chunk, or 18.943 L over 997 chunks if
the errors align. This is a worst-case allowance, **not a predicted error**. Register
how the discrepancy is booked or eliminated and measure its signed and absolute totals.
An interface stopping tolerance is not automatically a conservation tolerance.

**3. MEDIUM — pending accounting is useful, but it is not equal delivered admission;
the storm boundary needs its own books.**

Lines 100–102 and A1-b define lag delivery as total capture minus the terminal pending,
whereas same-chunk delivery includes that pending. Both can conserve water if the
pending is included in system inventory, but their network admissions by the stopping
time are unequal. The phrase “equal total admission” should distinguish prescribed
capture from delivered network input. A closed ledger alone does not remove this
endpoint difference.

The terminal tail is small in the original loam runs, but the storm-boundary pending
is appreciably larger. Reconstructing capture from the following chunk's delivered
input, with final pending from the ledger, gives:

| Original loam run | Delivered during storm | Captured during storm | Pending at rain-off | Pending at 0.9 d |
|---|---:|---:|---:|---:|
| L1 | 1011.819 L | 1015.148 L | 3.329 L | 0.103 L |
| L2 | 1218.629 L | 1220.939 L | 2.310 L | 0.051 L |
| L4 | 1372.536 L | 1373.118 L | 0.582 L | 0.024 L |

The registration's delivered-input numbers reproduce. Its “capture + spill” row adds
delivered input to contemporaneous spill, rather than actual capture to spill. The
correct storm capture-plus-spill totals are 2485.201, 2501.446 and 2513.295 L. This
does not overturn the qualitative throughput observation, but the distinction is
central to the very timing experiment being designed.

Report capture, delivery, opening/closing pending and storage change for each phase,
with `delivered = captured + pending_start − pending_end`. Moving water across rain-off
is part of the lag's intended effect; it should be quantified rather than silently
treated as equal storm admission. Retain the finite-horizon comparison, and add a
registered common terminal delivery window with zero new capture if claiming equal
total network admission is important. Both handoffs must have the same continuation
duration and pressure forcing. Merely adding the tail to a scalar ledger cannot
reconstruct its exchange effect.

For M20 restarts, separately define delivery of pre-existing pending P0 versus current
capture C. The first solve receives P0 + C, the room identity includes P0, and the
run's balance includes the initial pending inventory. Lines 145–148 mention the carry
but the displayed solve, balance and B8 equality omit it.

**4. MEDIUM — A0/A1 identity rules invite avoidable failures from known schema and
clock differences.**

The literal “ledgers equal” in A0-a is underspecified. The W4b-1d coupler ledger lacks
`pending0`, `runoff0`, `subsurf0` and `ledger_version`, which the current code writes.
The host ledger contains `wall_s`, which should not be expected to repeat bitwise.
Register exact equality for an explicit set of physical quantities and numerical
diagnostics, with a separately validated schema migration and excluded runtime metadata.
Require the expected fields; do not reduce the comparison silently to their intersection.

More importantly, A1's schedules are described as archived `times`, while its history
uses retained records' t and dt. Subtracting adjacent accumulated timestamps does not
recover the native chunk duration bitwise:

| Level | `diff(times)` entries unequal to archived host `dt` | Maximum difference |
|---|---:|---:|
| L1 | 250 of 252 | 5.33e-17 d |
| L2 | 497 of 499 | 4.51e-17 d |
| L4 | 995 of 997 | 3.49e-17 d |

These are tiny differences, but the immediately preceding diagnostics demonstrated
why the distinction matters to a literal replay contract. Also, computing a self-span
volume as `(C / dt) * overlap` does not generally preserve C bitwise.

Use the archived retained dt sequence for native-compatible self replay, validate its
coverage against timestamps, and specify the exact self-history path separately from
general overlap remapping. Preserve original per-segment inflow arithmetic if requiring
bit equality. Register numerical tolerances for cross-schedule integration rather than
promising bit equality through a different floating-point expression.

Use the existing rain-off boundary convention consistently. L1's archived boundary is
`0.6000000000000008`; a literal `t <= 0.6` drops one storm chunk, whereas the existing
summary uses `0.6 + 1e-9`. The omitted chunk's wet exchange is −0.02097 L. Small, but
avoidable. Gate A0-b explicitly before A1; the order currently names only A0-a's stop.

**5. MEDIUM — the fixed-history decision needs a numerical interpretability condition.**

The paired lag/same runs on a given schedule are a sensible direct handoff comparison.
Across schedules, however, several other things change: the averaged Ψ representation,
the piecewise-constant representation of capture rate, the network's `dt / substeps`,
the radial model's chunk-relative step cap and the interface stopping path. Those are
legitimate features of this experiment, but schedule drift is not exclusively lag error.

A1 currently allows flagged iterates and only reports their count. A1-a checks two
self-history storm totals to 2%; it does not bound numerical error in the other
histories/schedules. The 1% midpoint-Ψ sensitivity is also merely reported, even if it
changes the decision. A mass-conserving unconverged trajectory can satisfy A1-b.

Before execution, specify when the causal reading becomes **inconclusive**: for example,
flags in the relevant storm comparisons require a bounded accuracy check, and a
representation sensitivity that changes the branch requires resolving that sensitivity.
Report branch margins, not just labels. The 2% self-history tolerance corresponds to
about 1.31/1.74 L at L1/L4, compared with a 2.093 L finest-difference threshold in A1-c;
it is not negligible evidence about attribution at that scale.

This need not become a large convergence campaign. Keep the planned runs, define a
small conditional numerical check if needed, and permit an honest inconclusive result.

**6. MEDIUM — clarify the conditional M20 contract and the recession regression claim.**

The empty-vessel algebra in lines 154–164 is correct for the stated lossless case; the
`+C−O` terms remove the previous half-capacity fixed point. That deserves to be retained.
However, M20 also changes how axial passage and wall loss/gain affect intake capacity.
The current cap uses the post-solve room plus the endpoint external-outlet rate; the
new formula uses a same-solve integrated balance. Coupled C is therefore a joint timing
and capacity-treatment intervention. Label it that way; A is the isolated timing test.

Before B is built, fix the following contract details:

- B5 omits the nonnegative-room clamp present in §2.4. A full vessel with net wall gain
  has D = 0, not negative capture; excess gain may overflow. Include this case and an
  empty vessel whose requested wall loss is availability-limited. Use accepted exchange
  and integrated axial/outlet volumes, not endpoint rates, in balance assertions.
- B7's “total D ≤ total room” is insufficient to expose wrong segment allocation.
  Assert each segment's room/capture and balance, including downstream axial inflow.
- Include the flagged fallback with provisional overflow/exchange from finding 2 and
  a restart with nonzero pending. Archive the capture residual in volume units with
  its own scale; the current archive treats every residual component as a pressure.
- Apply absolute values to residual tests (A1-b and CC-0); reject missing/nonfinite
  evidence. The existing RB implementation does use an absolute rain-relative residual.

CC-2 preserves the old C1″ readings but calls them a recession regression. As the prior
review established, `dS_network` is whole-run storage change, equal here to final
inventory, not recession drawdown. Pending becoming identically zero is structural.
Nor does agreement across levels show agreement with the old algorithm: all levels
could shift together while passing. Retain the original gate for comparability, but
also report actual recession drawdown, phase delivery/exchange/return/runoff balances,
and same-level changes from A0. If “the recession does not move” is intended as an
adoption condition, register a quantitative baseline-change criterion separately.

**Practical sequence.**

1. Amend stage A's causal wording, pending/phase accounting, identity contract and
   inconclusive conditions before building it. Add the two inexpensive crossed-history
   cases if capture-versus-pressure attribution is wanted from this package.
2. Run A0 and the host-free ablations. Read them as a conditional direct timing test
   and a history-sensitivity test. Preserve all original validation failures.
3. If capture history dominates, design a bounded drain/capacity diagnostic with common
   forcing. If direct timing dominates, repair and test the full M20 interface balance
   before coupled confirmation. If the evidence is mixed, keep the mechanisms separate.
4. Do not make another clay ladder or a wall-physics change a prerequisite for stage A.
   Geometry, receiving-boundary and physical-validation questions remain separate.

**Verification performed.** Recomputed the original three loam runs' storm exchange,
delivery, capture, return, spill, storm/end storage, pending, flags and clock differences
from the NPZ archives and their ledgers. Checked the proposed reconciliation algebra
with the existing network solver (one blocked segment, 7 L capacity, 20 substeps).
Inspected the current drain/read-back, feedback, archive and summary code. No W4b-1e
implementation exists to test, no new ParFlow simulations were launched, and no prior
test-suite claim is being presented as a new verification. Only this review is added.
