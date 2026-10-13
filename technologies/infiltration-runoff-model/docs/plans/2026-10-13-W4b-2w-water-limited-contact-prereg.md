# W4b-2w pre-registration — the water-limited contact: an admissible empty-with-supply state at exact zero, its mock transitions, and the native first-limit chunks

**Date:** 2026-10-13, registered before any build or run.

**Parent:** the W4b-2e record (`validation/sanity/W4b-2e_empty_transition__2026-10-12.md`, §10.7) and its Codex review
(`validation/sanity/W4b-2e_critical_review__2026-10-12.md`, untracked, §6). The specification list comes from the W4b-2n
record §13.3. This package is the review's pathway steps 2–4:
- "Specify the zero state: define local volume balance, capacity evaluated from restored soil state over the chosen
  interval, exact-zero branch selection and flux correction. State how depletion and onset of ponding within a chunk are
  handled."
- "Cheap transition tests" on the mock.
- "Native checkpoint tests: candidate on both identified chunks; retain the 0.95 clamp as the diagnostic reference."

**Approved by Arik 2026-10-13:** "proceed", on the reply that ended "Next (your call): pre-register one water-limited
contact that makes 'empty network with supply' a valid state at exactly V = 0, with no hidden minimum volume".

**Status:** FINAL when committed. Deviations go in §7 before the affected gate or reading is evaluated. **Amended
2026-10-13 before the build on the Codex review of the registration** (`validation/sanity/W4b-2w_prereg_critical_review__2026-10-13.md`,
untracked): the amendments are §8; the originals are kept with markers. **Landed 2026-10-13**
(`validation/sanity/W4b-2w_water_limited__2026-10-13.md`): the registered T reading failed (§7; P1 a miss); under §7
deviation 2 (approved) B2 passed and I → R → M → N → A ran. The combined reading is "admissible candidate" on both
windows; P2–P8 hit.

**Label.** W4b-2w ("the water-limited contact"). One candidate, a setting that is off by default. **W4b-2 does not pass
and W5-i is not readable; both stand.** No W4b-2, W5-i, W4b-2n or W4b-2e gate or reading is re-read. The 0.95 clamp stays
a diagnostic comparator: this package does not use it except as the archived reference (W4b-2e's C).

**Archive:** `~/parflow-runs/w4b2w/` (fresh). The W4b-2n and W4b-2e archives are read only. Units: m³ unless stated;
1 L = 1e-3 m³; 1 mL = 1e-6 m³; rates in m³/d; pressures and heads in m; a scaled residual is a pressure or head over tol_p
(2e-4 m).

**Not in this package:** the short continuation past the first-limit chunks (pathway step 5), the resolved
first-wetting check and the ladder (step 6). They are registered after this package reads. The event budget, the
featureless tolerance pair and W5's footprint and routing checks are independent and are registered separately.

## 0. What this package is

The registered contact rule gives a segment the head contact when its trial volume is positive and no-flow when it is
zero. At the dry-loam first wetting the supplied segments sit at the boundary between the two. The head branch's limit as
V → 0⁺ takes the whole supply, and V = 0 itself takes none. W4b-2e showed the loop failing there (ω ≥ 1 lands on zero or below),
and the 0.95 clamp converging to a positive trial beside the jump: a one-sided limit, not a state of the rule.

**The candidate (M32)** makes "empty, with supply" a state of the rule at exact zero.
- A segment whose trial volume is zero and which has supply over the chunk takes the **water-limited contact (WL)**: the
  head contact evaluated at zero depth. That is its d → 0⁺ limit, so the contact is continuous with the head branch.
- The supply is accepted up to the contact's capacity by the existing machinery: the network solver's substep cap and
  `_correct`'s flux wall. No new solver.
- A segment whose trial volume is zero and which has no supply keeps the registered empty contact (no-flow / seepage),
  bit for bit.
- The interface update is projected onto V ≥ 0. With WL, V = 0 is an admissible state, so the projection is well posed.
  It lands on WL or on the empty contact, each a state of the rule. This answers the review's objection to "V ≥ 0⁺".

**The package asks:** with WL, are the two first-limit chunks, and the first-wetting chunks before them, admissible exact-
zero states? That means converged on the undamped residual, with nonnegative storage, local balance, an admissible
contact, local ownership and reproducible re-evaluation. And does WL leave every state it should not touch bit-identical?

### 0.1 Facts from the code and the archives, read at registration (NOT predictions)

**F1. The contact rule** (`coupler.py`, `contacts()`, `layer_weights()`, `_contacts_dw()`).
- **Channels** (mapping "layers", contact "lumped"). At V > 0 the wet contact is the head wall at the layer-weighted
  hydrostatic fill pressure Σ s·p / S, over the wet fraction (2·min(d − h_ae,f, D) + w) / (2D + w), the fill's capillary
  fringe included. The dry part is a seepage face at h_ae,f. At V ≤ 0 the wall is no-flow with wet fraction 0, and the
  dry part, at the whole wall's weight, is the seepage face.
- At V ≤ 0, `layer_weights` already computes the zero-depth split. `h_of_V` clamps V to [0, V_max], so d = 0 and the
  fringe layers give S > 0. The far pressures (s- and u-weighted) are the same in both branches. Only the boundary kind
  and the wet fraction differ.
- **The zero-depth head contact on the windows' channels** (D 0.3125 m, w 0.25 m, h_ae,f −0.068966 m):
  wet fraction w0 = 0.443350, the bottom's 0.285714 plus the fringe sidewalls' 0.157635.
- **The drywell.** At V > 0 each slice is a head wall where the fill pressure p = h − z ≥ h_ae,f, and a seepage face
  above. At V ≤ 0 every slice is seepage. Its zero-depth head contact puts the slices whose centres lie within
  |h_ae,f| above the bed on head. On RC's drywell that is one slice of 43: wet fraction 0.023256, W4b-2e's retained
  value at V_mid 8.8e-12 m³.

**F2. The host's forcing does not depend on the far iterate Ψ** (`_host_step`).
- The host's exchange sources are the accepted net, placed by layer: Ew·s/S + Ed·u/U per channel, and the drywell's last
  slice exchange `dw["E"]`. The rest of its forcing is the rain, the drain, the spill and the return.
- Ψ enters only the sub-models: their proposals and their far fluxes F. F is not a host source.
- So two iterates with the same accepted exchange and the same layer weights force the host identically.
- **The archived consequence.** D_fo's and D_rc's chunks 0–13 (no supply, V = 0) each converged in exactly 3 iterates,
  with final scaled residuals 0 to 3.6e-11. Their far map is constant: iterate 1 at ω0 = 0.5 halves the residual, and
  Aitken's ω = 1 then lands on the fixed point.

**F3. The seepage face is exactly zero on dry soil** (`radial.py`, `step`). A seepage step whose face flux points into
the soil is re-solved as no-flow, so its flux is exactly 0. Ed_proposal is exactly 0.0 on every iterate of D_fo's chunks
0–20 and D_rc's 0–21: the dry loam starts at ψ_i = −150 m.

**F4. The two first-limit windows** (W4b-2e prereg F2–F3; `W4b2e_M.json`; `C_<w>/iterates.json`).

| | FO (`D_rc_fo`) | RC (`D_rc`) |
|---|---|---|
| k\* / checkpoint | 18 / `checkpoints/c0019.npz` | 19 / `checkpoints/c0020.npz` |
| segments | 19 channels | 20 channels + the drywell (index 20); channel 19 has no prescribed inflow; `overflow_to` {20: 19} |
| attempt 0: dt / Σ channel inflow [m³/d] | 0.003472 d / 0.398223 | 0.003472 d / 0.199189 |
| head-branch proposal on the wet iterates [m³/d] | 1.377–1.400 (≥ 0.0506 above inflow per channel) | 1.492–1.499 (≥ 0.0618 per channel) |
| C (clamp 0.95), retained | attempt 0, it 4 (5 evaluations), resid 0.298 | attempt 0, it 5 (6 evaluations), resid 0.0831 |
| C's retained channel trials [m³] | 1.56e-9 to 2.90e-9, every output 0 | 2.6e-13 to 5.7e-11, every output 0 |
| D's window end | 0.063364 d | 0.062496 d |

**F5. The first-wetting chunks before k\*** (D's `iterates.json`).
- FO: chunk 14 (t 0.048608 d) is the first with inflow. Chunks 14, 15 and 16 converged at attempt 0 at dt 0.003472 d,
  in 3, 4 and 4 iterates. Their retained iterates sat on the head branch, every output 0, with accepted = inflow to
  rounding (≤ 1.4e-17 m³/d). The supplied channels' trials were 1.5e-11 to 2.2e-11, 4.3e-14 to 7.6e-14 and 1.2e-14 to
  2.1e-14 m³ (sums 4.1e-10, 1.2e-12, 3.2e-13: W4b-2n record §6.2's range). Chunk 17 converged at attempt 1 (dt
  0.001736 d).
- RC: chunks 14 and 15 converged at attempt 0, in 3 and 4 iterates, the same way: channel trials 1.6e-11 to 1.8e-11
  and 1.5e-14 to 1.9e-14 m³. Chunk 16 converged at attempt 2, and 17 and 18 at attempt 1.
- In every one of these chunks 19 channels have inflow > 0 (RC: all but channel 19; the drywell none).
- Checkpoints exist for every chunk start: `c0001`–`c0021` (FO), `c0001`–`c0022` (RC).
- Chunks 0–13 of both runs have no inflow, V = 0 on every iterate, every contact no-flow (and the drywell seepage), and
  Ed = 0.

**F6. The fringe inventory is not booked**, at any V > 0 today, and so not under WL either. A channel's storage is
V = n_f·w·L·d below the free surface. The fill's capillary fringe above it, up to |h_ae,f|, holds water that no volume
counts.
- On the windows' channels that is up to n_f·w·L·|h_ae,f| = 1.092 L per channel if saturated, 20.7 L over FO's 19
  channels.
- C's k\* chunk accepted 1.38263 L over 19 channels (0.073 L per channel). So the unbooked fringe could hold about 15
  chunks of that supply.
- WL inherits the existing contact law at its zero-depth limit, including this convention. §2.6 says why, and what is not
  established.

**F7. Costs** (W4b-2e): I 190 s + 234 s (72 evaluations each), C 17 s + 25 s, M 70 s + 87 s. About 3 s per native
evaluation.

## 1. Stages and order

**B → I → R → M → N → A → summary.** Each native stage runs in its own process, under `caffeinate -s -i` on AC power, in
a fresh directory (an existing one is moved aside, never overwritten). A JSON, once written, is not rewritten.

| stage | what | cost (predicted) |
|---|---|---|
| B | build M32 (WL) and M33 (its record and books), and the driver; tests first, including the mock transition gates T (§3.1) | — |
| I | each k\* window replayed with WL **off**: W4b-2e's gate I | ≈ 3 + 4 min |
| R | each dry window (chunks 10–12, no supply) replayed with WL **on** | ≈ 1 min |
| M | the map at k\* with WL on: the local ray (12 points) and the coupled map at s ∈ {0, 1e-6} | ≈ 1 min |
| N | each k\* chunk with WL on, plus one re-evaluation of the retained iterate | ≈ 1 min |
| A | each window from chunk 14's checkpoint to D's window end, WL on | ≈ 2 min |

**Stops:**
- **Any T gate fails:** stop before any native run. The failing test and its numbers are the reading. Any change to the
  candidate is a §7 deviation with Arik's approval.
- **I fails:** stop (W4b-2e prereg §1). The current code no longer reproduces the registered loop.
- **R fails:** stop. WL touches a state it must leave alone; that is a construction failure.
- M, N and A are read as found.

## 2. The candidate (M32) and its record (M33)

### 2.1 The setting

`Coupler(water_limited=False)` is the default, and it is bit-identical to the current code. `water_limited=True` needs
the interface loop (`feedback=`), mapping "layers" and contact "lumped" (channels and drywells). Any other configuration
is refused (a ValueError). *(Amended 2026-10-13, §8-4: it also requires a sub-model, `exchange_correction=True`, and
`entry_gate=True` if any channel has a sub-model.)* Nothing else changes:
- `FEEDBACK_1D` (ω0 0.5, clamp (0.05, 1.5), max_iter 8, tol_p, on_limit "halve", max_halvings 2, host True);
- the pending-delivery convention, the chunk rule, the host tolerance (factor 1) and the stop rules;
- the head branch, the fringe, the solver (its cap, its clip, its link treatment), `_correct` and the host step.

### 2.2 The branch at exact zero

Per segment k and per evaluation, with the trial projected, V⁺_k = max(V_mid,k, 0):
- **V⁺_k > 0: head.** Unchanged.
- **V⁺_k = 0 and σ_k = 1: WL.** The head contact at d = 0, the same tuple `contacts()` builds at V > 0, with d = 0:
  - for a channel: wet fraction w0, head Σ s·p / S over the fringe layers, the far pressures, and the dry part's seepage
    face over 1 − w0;
  - for a drywell: `_contacts_dw` at h = z_bed.
- **V⁺_k = 0 and σ_k = 0: empty.** The registered no-flow / seepage contact. Unchanged.

**The supply indicator σ_k = 1 iff any gross source into the fill over the chunk is positive.** Each term is compared with
exactly 0, with no threshold or floor:
1. the chunk-start storage V_k > 0;
2. the prescribed inflow I_k > 0 (the pending delivery plus any `supply`);
3. a network transfer into k at the trial heads h(V⁺): a link flow toward k, or k being the `overflow_to` target of a
   segment whose V⁺ ≥ V_max; *(amended 2026-10-13, §8-3: σ is an eligibility test, not a booked source; (b) is route
   eligibility to the solver's sink through full targets, a Boolean)*
4. **the soil's gain through k's dry wall.** The segment's empty-branch advance booked water into the fill: Ed_k < 0 for
   a channel, or any seepage slice with E < 0 for a drywell.
   - Term 4 is known only after the advance. The evaluation therefore runs the empty branch for every segment with
     V⁺ = 0 and terms 1–3 all zero.
   - If term 4 is positive, that segment's sub-models are restored to the chunk start and re-advanced on WL, before the
     network solve.
   - The dry part's per-area advance is the same in both branches (F1: the same boundary, the same far pressure), so
     term 4 does not depend on which branch measured it. *(Amended 2026-10-13, §8-3: this stands for channels, per area
     and not in total; it is false for drywells, whose zero-depth head changes the bottom slice's kind and whose slices
     share one step. Term 4 is not applied to drywells in this package.)*

**σ is a function of the trial and the chunk's inputs only:** the trial, V, the inflow and the restored sub-model state.
So re-evaluating a retained state reproduces its branch. It carries no branch label from earlier iterates or chunks.

**The projected update.** V_mid ← max(V_mid + ω(V_mid_out − V_mid), 0), componentwise. The far update is unchanged.
For a nonnegative result this is the registered update, bit for bit.

### 2.3 Capacity, cap and flux wall: what is reused

- **The capacity C_k** [m³/d] is WL's proposal. It is the wet sub-model advanced over the chunk under the zero-depth head,
  plus the dry part's seepage over 1 − w0:
  - from the restored chunk-start soil state;
  - over the chunk's dt (C_k is a chunk-mean rate, and C_k·dt the chunk's volume);
  - at the trial far pressures Ψ.

  It is the same computation as the head branch's, at d = 0.
- **The cap.** The network solver's substep cap, E_eff = min(E, max(V_n/dt_s + I, 0)). It makes the accepted net
  A_k ≤ C_k, and it makes a segment that starts empty take at most its own supply.
- **The flux wall.** `_correct` re-advances a capped segment's wet sub-model under a flux wall equal to A_k − Ed_k,
  spread over WL's w0. For a drywell, the head slices carry that flux in proportion to their proposals, and the seepage
  slices keep their own (`_advance_dw`).
- **Where the supply enters the host.** Ew·s/S over the fringe layers, Ed·u/U over the rest (channels). For a drywell,
  the slices' exchange is placed in their own layers.
- So in the water-limited state: A_k·dt = the supply that reached the fill, V_end,k = 0, and the wet wall carries the
  supply plus any soil gain through the dry wall.

### 2.4 The local balance, the directional transfers and ownership

**Per segment k over the chunk, on the solver's own substeps** (`res`: `exchange_cum`, `link_cum`, `outlet_cum`,
`overflow_cum`, `routed_cum`):

V_end,k − V_k = I_k·dt + L_in,k − L_out,k − Q_out,k − O_k − R_k − A_k·dt

*(Amended 2026-10-13, §8-1: R split into gross R_in and R_out; directional link volumes from the substep increments
split by sign; outlets mapped to their segments.)*

where:
- L_in / L_out are the gross link volumes into and out of k (`link_cum`, i → j positive);
- Q_out is the outlet volume, O the overflow and R the routed excess;
- A_k = Ew,k + Ed,k is the accepted net (+ into the soil).

**The directional transfers:**
- the soil-to-fill gain through the dry wall: G_k = −Ed,k·dt ≥ 0;
- the fill-to-soil transfer through the wet wall: Ew,k·dt. *(Amended 2026-10-13, §8-3: Ew is a net; the gross
  directional transfers per part come from each sub-model step split by sign.)*

Each is booked once. G enters the network balance only inside the net A, never as inflow. So the soil supply is not
double counted, and it is distinct from the network's return to the surface (O, R).

**Ownership.** The cap is per segment and per substep. A segment cannot take more than its own storage plus its own
inflow. So A_k·dt ≤ V_k + I_k·dt + L_in,k, and no chain-wide redistribution is possible. RC's drywell, with no supply,
takes 0. *(Amended 2026-10-13, §8-1: the bound omitted routed inflow and rejects a conservative routed-only receiver;
it is A_k·dt ≤ V_k + I_k·dt + L_in,k + R_in,k.)*

**Two discretisation facts, stated (not changed):**
- **The cap excludes same-substep link inflow.** A segment fed only by links ends the chunk holding up to its last
  substep's link inflow. That water is booked in V, not lost. *(Amended 2026-10-13, §8-1: routed inflow too; and only
  when the capacity exceeds the transfer inflow on every substep.)*
- **The solver's clip of V to [0, V_max]** after its Newton solve. The balance above shows it inactive. A per-segment
  balance residual above 1e-12 m³ is an active clip, and it is reported and booked. *(Amended 2026-10-13, §8-1: a residual above 1e-12 m³ is a balance failure, attributed from the recorded clip
  volume and Newton residual.)*

### 2.5 Within-chunk depletion and onset: which volume, and the timing approximation

- **The branch is chosen once per evaluation, on the mid-chunk trial V⁺.** It holds over the whole chunk.
- **Within the chunk, complementarity holds on the substep-end volume:** the substep cap gives either E_eff = C_k or
  V_{n+1} = 0. The one exception is the link lag above. *(Amended 2026-10-13, §8-1: this holds only for a segment with no
  transfer in or out in the substep.)*
- **Depletion** (V_k > 0, emptying in the chunk). The fixed point has V_mid = V_k/2 > 0, so the contact is the head
  contact at that depth. The cap resolves the emptying in volume at the substep scale; the contact's area and head stay
  frozen at the mid-chunk depth.
- **Onset** (V_k = 0, supply above C_k). WL's proposal falls short of the supply, so the fill gains: V_end > 0. The loop
  moves to the head branch at V_mid > 0, which WL is continuous with. The contact is frozen at the converged trial depth.
- **The flux wall carries the chunk-mean accepted rate,** not its within-chunk profile.
- **This is an implicit approximation. Its timing error is measured, not gated, here.** On the mock (T3, T4), each
  chunk is compared with the same forcing over 8 equal sub-chunks (`schedule=`). The differences in accepted volume,
  V_end and the time the fill empties or ponds are reported. The resolved first-wetting comparison (step 6) is the
  physical check.

### 2.6 The supply-limited condition (the admissibility of WL in pressure terms)

- **The condition.** A WL segment's corrected wet wall carries q, the flux wall per unit axial length. On the sub-model's
  own discretisation, the soil accepts q at a face pressure at or below WL's head p0 if and only if

  q ≤ Q_cap = −A_wall (φ(ψ_0) − φ(p0)) / d_w,

  where ψ_0 is the wall cell's pressure and φ is the Kirchhoff potential. Q_cap is the head-p0 face flux at the current
  state. If q exceeded it, the soil would need a pond to take the supply.
- **It is evaluated at the chunk end.** Under a constant flux into a wetting soil the face pressure rises, so the chunk
  end is the binding time. T2 checks this on the mock, step by step. *(Withdrawn 2026-10-13, §8-2: the review's
  counterexample, reproduced, has 18 of 82 steps in violation while the end passes. The condition is checked on every
  accepted step of the booked march, with the signed margin.)*
- For a drywell, the same test applies per head slice, on the stack's discretisation.

**Why the zero-depth limit of the existing contact, fringe included.** WL's area must equal the head branch's as d → 0⁺.
Otherwise a supply between the two capacities cycles between them: the corner, one level up. A bottom-only WL (0.285714)
would recreate exactly that against the head branch's 0.443350.
- **What this does not settle.** Whether the fringe-inclusive area is physically right at first wetting, given that its
  water (F6) is not booked. That is a property of the existing head contact at every small depth.
- **What tests it.** The resolved first-wetting comparison (step 6): the flux distribution, and the onset and depletion
  timing.

### 2.7 M33 — the record

With WL on, every iterate record (and its stream event) gains a `wl` block. With WL off, the records are unchanged: no
`wl` key. Per segment:
- **branch:** "head" | "wl" | "empty";
- **σ's four terms as values:** V_k, I_k·dt, the trial transfer into k [m³/d], and the empty branch's dry-wall gain per
  unit area;
- **p0, q, Q_cap at the chunk end:** for WL segments and for corrected head segments. Per head slice for a drywell;
  *(amended 2026-10-13, §8-2: the step-wise maximum signed margin, its time and its segment / slice, with the endpoint
  values as diagnostics; §8-3: `wl.eligibility` separate from `wl.books`; §8-1: the solver's gross routed volumes, clip
  volume and Newton residual)*
- **the host placement per band layer** [m³/d] for WL segments;
- **the books over the chunk:** V_k, I_k·dt, L_in, L_out, Q_out, O, R, G, Ew·dt, A·dt, V_end, and the balance residual.

`contact` keeps the boundary kind of the proposal ("head" under WL). `branch` is the label to read.

### 2.8 The driver and B (tests first)

`parflow/cases/w4b2w.py`, with stages I, R, M, N, A and summary. It reuses W4b-2e's construction
(`w4b2.v4_kw("loam", "dry", kind, "L1")`), its identity comparators (gate I, as amended by W4b-2e deviation 2), M0's field
lists, its probe stage and its stop rule.

**Tests** (`network/tests/test_w4b2w.py`), written before the code:
1. **The setting:** off is bit-identical to the current code on records, series and ledger, on the W4b-2e mock and on
   every existing feedback test. On is refused outside its configuration. *(Amended 2026-10-13: §8-4's prerequisites, one
   refusal test each; the added solver and sub-model diagnostics of §8-6 covered by the bit identity.)*
2. **Continuity:** at V = 0 with σ = 1, WL's contact tuple equals the head contact's at the smallest positive V whose
   depth rounds to 0, bit for bit, for a channel and a drywell.
3. **The projection:** an update that would give V_mid < 0 gives 0, and every nonnegative update is unchanged.
4. **σ:** each term alone switches a segment at V⁺ = 0 from empty to WL, and with all four terms zero it stays empty.
   Term 4 re-advances only the segments it selects, from their restored state. *(Amended 2026-10-13, §8-3: the channel dry
   model's per-area advance bit-identical between the branches; term 4 not applied to a drywell.)*
5. **The mock transition gates T1–T9** (§3.1).
6. **The readings** (§3) on synthetic inputs, one case per class, including each admissibility clause failing alone.
7. **The stages** refuse an existing output.

## 3. Gates and readings

### 3.1 T — the mock transitions (B; gates)

All on the pad chain (19 linked channels, loam sub-models), as in W4b-2e's mock, unless stated. Mock hosts: the
responding host where the far response matters; otherwise the hydrostatic host, with the loop's host=False and the
re-evaluation on the local map.

**Each T case requires, on every chunk at the retained iterate:**
- **nonnegative storage:** every V_mid_in ≥ 0, every substep V ≥ 0;
- **local balance:** |balance residual| ≤ 1e-12 m³ per segment (§2.4), and every sub-model ledger closure within its
  registered bound;
- **an admissible contact** (§3.5 N2's clause (d));
- **ownership** (§2.4);
- *(added 2026-10-13: the transfer agreement, §8-4; the pressure check on every step, §8-2; ownership with R_in, §8-1;
  the balances computed from the solver's books, independently of the selector's fields, §8-6)*
- **reproducible re-evaluation:** the probe at the retained (V_mid_in, Ψ_in), from the chunk's checkpoint, equals the
  retained record on M0's coupled fields plus `wl`, bit for bit.

Every T case also asserts that it is not vacuous: the stated phenomenon occurs.

| case | set-up | asserted besides the above |
|---|---|---|
| T1 empty, no supply | V0 = 0, no supply, table 0.9 m | every segment "empty" with σ all-zero terms; A = 0; the run is bit-identical to WL off |
| T2 empty, supply below capacity | W4b-2e's mock (Q 0.02 m³/d per segment) | every segment "wl" at the retained iterate; A = I to rounding (within 1e-12 relative); V_end = 0; no chunk flagged; no iterate on the empty branch while I > 0. The supply-limited condition holds at every sub-model step of the chunk, not just its end (§2.6's choice checked). With WL off, the same mock returns to the empty branch (W4b-2e's test bed) |
| T3 empty, supply above capacity (onset) | Q chosen in B at ≥ 2 × the mock's WL capacity on chunk 0 (asserted) | chunk 0 retains the head branch at V_mid > 0 with V_end > 0; A = the proposal to rounding (the cap does not bind); no flag. Timing error vs 8 sub-chunks reported |
| T4 initially ponded, depletion | V0 > 0 chosen in B so the fill empties within chunk 0 (asserted), supply 0 and then Q below capacity | chunk 0: head at V_mid > 0, V_end = 0, cap bound, corrected. The next chunk: "empty" without supply, "wl" with it. Timing error vs 8 sub-chunks reported |
| T5 soil-to-fill gain | no prescribed supply; the dry sub-models set wet at the wall (seeping), the wet ones dry, chosen in B so that the gain G is below the WL capacity (asserted) | σ by term 4 only; "wl" with G > 0, A = 0 net, wet wall = G, V_end = 0. With WL off the same set-up flags or returns to the empty branch (asserted) |
| T6 interruption and rewetting | supply on (chunks 0–1), off (2–3), on (4–5), below capacity | branches wl, wl, empty, empty, wl, wl; no flag; the run's ledger closes |
| T7 asymmetric links | supply on segment 0 only: (a) above its capacity, (b) below it | (a) segment 1 gets σ by term 3 and holds at most its last substep's link inflow; segments with no source have A = 0 exactly. (b) segment 0 "wl", every other segment "empty", A = 0 (no redistribution) *(amended 2026-10-13, §8-1: "at most its last substep's inflow" only when its capacity exceeds the transfer inflow on every substep)* |
| T8 the drywell | the channel + drywell mock (`test_w4b2._dw_coupler`), supply into the drywell below its capacity | the drywell "wl" (its zero-depth head slices), A = I to rounding, V_end = 0, the supply-limited condition per head slice |
| T2b *(added 2026-10-13, §8-2)* the monitor | the review's sub-model counterexample (planar loam, ψ_i −0.02 m, far −150 m, q 1e-5, p0 −0.03125 m, 0.003472 d) | 18 of 82 steps in violation, the maximum +2.00225 at t 2.64e-6 d, the endpoint passing (Q_cap 12.9472) |
| T5b *(added 2026-10-13, §8-3)* the wet part's soil-to-fill direction | a channel's wet model wetter than p0 at the wall, its dry model dry, no supply | "empty", bit-identical to WL off; not vacuous: the WL wet face flux at the restored state points soil → fill |
| T7c *(added 2026-10-13, §8-1)* the routed-only receiver | (a) the review's solver case; (b) `_dw_coupler` with the drywell full and supplied, channel 0 empty | (a) R_in 1e-3, A·dt 9e-4, V_end 1e-4 m³, the amended ownership holding and the original failing; (b) channel 0 route-eligible, R_in > 0, the gates hold |
| T8b *(added 2026-10-13, §8-3)* the drywell slice that changes kind | the bottom slice's wall cell between h_ae,f and −0.03125 m, the others dry, no supply | σ4 not applied: "empty", bit-identical to WL off; not vacuous: the face law reverses at that state |
| T8c *(added 2026-10-13, §8-3)* mixed-sign head slices | a ponded drywell with at least two head slices, one wall cell wetter than its p and one drier | the gross directional books per slice sum to the net, each booked once; if the cap binds, the per-slice shares reported, any reversal named |
| T9 untouched states | the P1′ drain-down and the M-mock runs (fills ponded throughout; asserted: no iterate with V_mid ≤ 0) | WL on is bit-identical to WL off on records (without `wl`), series and ledger |

### 3.2 I — identity with WL off (`W4b2w_I_fo.json`, `W4b2w_I_rc.json`; gate)

W4b-2e's gate I, all six clauses, as amended by its deviation 2: each k\* window replayed from its checkpoint at factor
1 with `FEEDBACK_1D` and WL off, to D's window end, with the event stream on. **Also reported (not gated):** the complete
decks byte-equal against D's (W4b-2e record §10.1).

### 3.3 R — WL on leaves the dry chunks untouched (`W4b2w_R_fo.json`, `W4b2w_R_rc.json`; gate)

Each run is replayed from `checkpoints/c0011.npz` (chunk 10's start) with WL on, to the end of chunk 12 (t 0.045136 d).
Gate I's clauses 1–6 are applied to D's chunks 10–12 (the record fields `R0_FIELDS`, which exclude `wl`).
**Also required:** every segment's branch is "empty", with all four σ terms exactly 0, on every iterate (the selector
ran and chose the empty branch). It passes when all hold.

### 3.4 M — the map at k\* with WL on (`W4b2w_M.json`)

The probe (M31) from each k\* checkpoint with WL on, on W4b-2e's ray and reference far pressure (`W4b2e_M.json`: u,
Ψ_ref):
- the local map at every s ∈ S_L (12 points);
- the coupled map at s ∈ {0, 1e-6}: 2 native evaluations per window.

**M′0, identity on the positive ray (gate for M's readings).** At every s > 0 every segment's trial is positive (u_k > 0
on every segment, W4b-2e F3), so WL must not touch it. The local records at the 11 points s > 0 must equal W4b-2e's
(`M_<w>/probe_records.json`) on M0_LOCAL. The coupled record at s = 1e-6 must equal W4b-2e's on M0_COUPLED. If not, the
window's M readings are "not readable (identity)".

**M1′, the local map at zero.** It reads **"admissible at zero"** when, at s = 0, all of these hold: *(label amended 2026-10-13, §8-5: "locally
consistent at zero"; the clauses unchanged)*
- every channel with inflow > 0 is "wl";
- V_out = 0 on every channel;
- A = I on every channel, to rounding (|A − I| ≤ 1e-12·I);
- |r_fill(0)| ≤ 1.

Otherwise it reads **"jump at zero"**, with the failing condition named. W4b-2e's M1 read |r_fill(0)| = 14.64 (FO) and
5.747 (RC).

**M2′, the coupled map at zero.** J′ = max_j |Ψ_out,j(0) − Ψ_out,j(1e-6)|.
- **"continuous":** J′ ≤ tol_p.
- **"discontinuous at zero":** otherwise.

*(Labels amended 2026-10-13, §8-5: "no jump on this ray" / "jump on this ray"; the threshold unchanged.)*

W4b-2e's J was 0.0653 m (FO) and 0.187 m (RC).

### 3.5 N — the first-limit chunk with WL on (`W4b2w_N_fo.json`, `W4b2w_N_rc.json`)

Each window is replayed from its k\* checkpoint at factor 1 with `FEEDBACK_1D` and WL on, with the event stream on. It
runs to the first chunk end at or past D's window end (the stop rule `window`, as C). Then, in the same stage, a fresh
coupler from the same checkpoint runs the probe once: at the retained k\* iterate's (V_mid_in, Ψ_in), with the host.

**N1, convergence and cost at k\*.** One of these:
- **"converts at attempt a"** (residual ≤ 1);
- **"flagged"**;
- **"infeasible"**;
- **"cost-limited"**.

Also reported: evaluations, native steps and Newton iterations, against D's (24) and C's (5 / 6). And, per iterate, the
branch vector, ω and the fill / far split of the residual.

**N2, admissibility at the retained k\* iterate.** It reads **"admissible"** when every clause holds:
- **(a) converged:** the undamped full residual (fill and far) ≤ 1.
- **(b) nonnegative storage:** every V_mid_in ≥ 0 on every iterate, and every substep V ≥ 0.
- **(c) local balance:** |balance residual| ≤ 1e-12 m³ per segment (§2.4), and M28's C_sub passes on the part series.
- **(d) the contact:**
  - every "wl" segment has V⁺ = 0, V_end = 0, A ≤ the proposal, and the supply-limited condition (§2.6) at the chunk
    end. V_end may be positive only up to its last substep's link inflow, and that is reported;
  - every "head" segment has V⁺ > 0;
  - every "empty" segment has all σ terms 0, A = 0 and V_end = 0.
- **(e) ownership:** A_k·dt ≤ V_k + I_k·dt + L_in,k + 1e-12 m³ for every segment. *(Amended 2026-10-13, §8-1: + R_in,k.)*
- **(f) re-evaluation:** the probe's record equals the retained record on M0_COUPLED plus `wl`, bit for bit. *(Amended
  2026-10-13, §8-5: at the retained attempt's state, duration and inflow.)*
- *(Added 2026-10-13. To (c): the transfer agreement, §8-4. To (d): the pressure check on every step for WL and corrected
  head segments, §8-2, and the transfer lag's condition, §8-1. **(g) exact zero realized**, §8-5.)*

Otherwise it reads **"not admissible"**, with the failing clauses named.

The coupler ledger's host / coupler residual is reported against C's, and gates nothing. It is a host-tolerance property
under separate study (W4b-2e record §10.4).

**N3, against the reference (C's retained iterate, `~/parflow-runs/w4b2e/C_<w>/iterates.json`).** The two share k\*'s
start state, dt and forcing. *(Amended 2026-10-13, §8-5: only at attempt 0; otherwise "unmatched (attempt a)".)*
- **"agrees with the reference":** every segment's accepted volume equals C's within 1e-12 m³, and
  max_j |Ψ_out,j − Ψ_out,j(C)| ≤ 2e-5 m (0.1 tol_p).
- **"differs":** otherwise, reported per segment and per component.

**N4, the books (reported; gates nothing).** Per segment and summed:
- the component books (§2.7);
- the layer placement, against C's;
- q / Q_cap at the chunk end;
- the sub-models' storage change;
- the correction's size (proposal − accepted).

### 3.6 A — the approach (`W4b2w_A_fo.json`, `W4b2w_A_rc.json`)

Each run is replayed from `checkpoints/c0015.npz` (chunk 14's start) with WL on, to the first chunk end at or past D's
window end. This covers the first-wetting chunks where the registered loop converged to the one-sided limit (F5), on the
candidate's own schedule.

- **A1:** per chunk, N1's classes and costs.
- **A2:** per chunk, N2's clauses (a)–(e). Clause (f) is N's. *(Amended 2026-10-13, §8-5: and (g).)*
- **A3, against D on the matched chunks.** These are the chunks before D's first halving: FO 14–16, RC 14–15. The start
  state, dt and forcing match at the first of them. Each later one's inflow is the previous chunk's capture. *(Amended
  2026-10-13, §8-5: matched start and end times asserted first, else "unmatched (schedule)"; the inflow and capture
  differences reported.)*
  - **"agrees with D":** per chunk, |ΣA·dt − ΣA_D·dt| ≤ 1e-6 × ΣA_D·dt, and max_j |Ψ_out,j − Ψ_out,j(D)| ≤ 2e-5 m.
  - **"differs":** otherwise.
- **A4:** the books, as N4 (reported).

### 3.7 The combined reading, per window

- **"admissible candidate":** I and R pass; M′0 passes, M1′ reads "admissible at zero" and M2′ "continuous"; N1
  converts at attempt 0, N2 is admissible; and every A chunk converts (at any attempt) with A2 admissible. *(Amended
  2026-10-13, §8-5: the labels "locally consistent at zero" and "no jump on this ray"; N2 and A2 include (g).)*
- **Otherwise:** "not admissible (…)", naming the first failing piece in the order T, I, R, M, N, A.

N3 and A3 are reported beside the combined reading. They say whether WL changes the converged first-wetting results
beyond the interface tolerance. They are not part of admissibility.

### 3.8 Predictions (registered; separate from the readings)

- **P1.** Every T gate passes. (Confidence moderate: T5's construction is the least certain.)
- **P2.** I passes on both windows. (High.)
- **P3.** R passes on both windows. (High.)
- **P4.** M′0 passes. M1′ reads "admissible at zero" and M2′ "continuous" on both windows, with J′ < 1e-6 m. (High.)
  *(Labels renamed 2026-10-13, §8-5; the content unchanged.)*
- **P5.** N1: k\* converts at attempt 0 in exactly 3 evaluations on both windows, with the fill residual exactly 0 on
  every iterate. (High: F2. Under WL the accepted exchange and its placement are the same on every iterate. The dry
  chunks show the same 3-iterate pattern: the residual halves at ω0 = 0.5, then Aitken's ω = 1.000 lands on it.)
  Also: max |ΔΨ_out| across the three iterates < 1e-9 m. (Moderate: the corrected Ew can differ at rounding between
  iterates, because the sub-model's adaptive steps depend on Ψ.) *(Basis amended 2026-10-13, §8-5: it also needs
  identical accepted layer forcing, a constant relevant map and the predicted Aitken steps; the prediction unchanged.)*
- **P6.** N2 reads "admissible" on both windows. (Moderate: the supply-limited condition at the chunk end is untested
  natively.)
- **P7.** N3 reads "agrees with the reference" on both windows. (High.) Also: max |ΔΨ_out| < 1e-6 m. (Moderate.)
  The basis: across C's own iterates the far output moved 0.24 m (FO) and 1.3 m (RC) per unit change of the wet
  fraction, and C's retained trials sit at most 4.2e-7 (FO) and 8e-9 (RC) above w0 in wet fraction. That gives about
  1e-7 m and 1e-8 m.
- **P8.** A: every chunk converts at attempt 0 and is admissible, every supplied channel is "wl" at every retained
  iterate, the matched chunks take exactly 3 evaluations each, and A3 reads "agrees with D". (Moderate.)

A miss stays a miss.

## 4. What comes out, and the decisions it feeds (each Arik's call)

1. **"Admissible candidate" on both windows.** WL makes the empty-with-supply state at exact zero an admissible,
   re-evaluable state of the contact rule at these chunks, and it leaves untouched states alone.
   - **Next: the short continuation (pathway step 5), registered separately:** the candidate through the rest of the
     dry-loam first wetting to ponding onset, rain-off and rewetting, with a tighter-tolerance arm (tol_p / 10) and
     registered common physical endpoints.
   - Then the resolved first-wetting comparison and the ladder (step 6).
2. **N2 fails the supply-limited condition** (q > Q_cap at the chunk end, while the chunk-mean capacity exceeds the
   supply). *(Amended 2026-10-13, §8-2: q > Q_cap on any step of the booked march.)* The chunk-mean capacity hides an onset within the chunk. The timing treatment (§2.5) then has to change:
   substeps, or a chunk split with forcing-preserving delivery. That is registered next.
3. **N1 does not convert, or converts slowly.** This contradicts F2, so it is diagnosed from the trace (the branch
   vectors, σ, the far split) before anything else. *(Amended 2026-10-13, §8-5: it does not by itself contradict F2; it
   is diagnosed against the three further premises first.)*
4. **R, I or M′0 fails.** WL, or the build, touches what it must not. This is a construction failure: it is found and
   fixed, logged as a deviation, and the stage is rerun.
5. **Admissible, but N3 or A3 "differs".** WL changes the converged results beyond the interface tolerance where the
   registered loop and the clamp converged. That is explained from the books before any continuation. It is not, by
   itself, a physical regression (the review's regression rule).

**What the readings will not establish:**
- that WL's area and placement are physically right at first wetting: the fringe-inclusive 0.443350 of the wall, with the
  fringe's water unbooked (F6), the flux spread as a chunk-mean flux wall;
- anything past the windows: ponding onset in the native runs, rain-off, rewetting, the dry-loam runs to completion;
- the timing error natively (it is measured on the mock only);
- the accuracy of the booked recharge (the host / coupler residual, W4b-2e record §10.4);
- any V4, V8 or W5 decision quantity.

## 5. Costs, wall caps, conduct

**Wall caps** (soft, checked at chunk ends, as in W4b-2e): I 30 min per window, R 10 min, M 10 min, N 15 min, A 20 min
per window. A capped run is "cost-limited". **Total predicted:** ≈ 12 min of runs.

**Conduct.**
- This prereg is committed before any build or run. The tests come before the code.
- A deviation is logged in §7 before the affected reading.
- Every number in the record is read from a named archive file.
- Run directories are fresh, and a JSON once written is not rewritten.
- Long stages run under `caffeinate -s -i` on AC power (`pmset -g batt` checked first).
- Nothing is pushed.
- *(Added 2026-10-13, §8-6: a failed expectation about the reused solver, correction or sub-model is a finding, and the
  reused code is not changed to pass a test; the balances come from the solver's books, independent of the selector.)*

**The regression rule** (review §6): bit identity is required only where WL leaves both the contact and the iteration path
untouched: I (WL off), R, M′0 and T9. Elsewhere the comparisons are prospective (N3, A3), and an expected solver
difference is not a physical regression.

**The record:** `validation/sanity/W4b-2w_water_limited__<date>.md`.

## 6. Not done here

- **No continuation** past D's window ends (step 5), no resolved comparison, no ladder (step 6).
- **No change** to the head branch, the fringe or its unbooked inventory, the solver's cap, link lag or clip, the host
  tolerance, the chunk rule, the pending convention or the relaxation. The 0.95 clamp is not used.
- **No subdivision.** Halving keeps the registered pending convention.
- **No K1 or band-mapping contact:** WL is refused there.
- **No event budget, no featureless tolerance pair, no W5 work** (independent; separate registrations).

## 7. Deviations

None before the build. (The amendments before the build are §8.)

### Deviation 1 (2026-10-13, during B, before the T reading): the build's set-up choices and additions; no gate changed

- **T3's supply is 0.4 m³/d per segment, not 0.15.** Segment 18 spans three rows, so its WL capacity is 0.1906 m³/d
  against 0.0635 for the others. 0.15 was below twice its capacity, and the test's own registered assertion caught it.
- **T8's table is at 4.0 m, below the 3 m domain.** At `_dw_coupler(1.5)` the empty drywell's WL proposal is
  −1.12 m³/d (the soil seeps into it), so "a supply below its capacity" does not exist there.
- **T7c (b)'s supply is 10 m³/d,** at least twice the full drywell's measured acceptance of 4.50 m³/d (asserted). 2 m³/d
  routed nothing, and the test's non-vacuity assertion caught it.
- **The drywell tests run on a hydrostatic mock with snapshot / restore and the surface return dropped,** as
  `RespondingHost` drops it. Checkpoints and the re-evaluation need `snapshot()`, and the static mock refuses a surface
  flux. The T gates read the network's and the sub-models' books, not the host's.
- **The T gates' re-evaluation runs to the original run's t_end.** A last chunk's length is t_end − t, not dt_h; T6's
  chunk 5 differed by rounding otherwise. A loop without the host is re-evaluated on the local map, and records are
  compared in their archived (JSON) form.
- **The driver adds stage B:** `W4b2w_B.json` archives the test file's outcome, which is P1's evidence. R's end-field
  clause compares the replay's end with D's checkpoint at chunk 13's start, because D's run end is not R's end. The record
  adds §2.7's host placement per band layer.
- **Found while building (not a gate): the W4b-2e mock's construction.**
  - The W4b-2e mock (`test_w4b1d_stability._chain`) runs without the correction.
  - Built with it (§8-4, as the native runs are), the WL-off mock cycles head ↔ no-flow every third iterate and is
    flagged at the halving limit on chunks 1 and 3. Chunk 0 converges only at attempt 2; the last attempts' iterates are 7,
    8, 4, 8, 4 over 5 chunks. That is the native pattern.
  - Without the correction it converged on head (4 and 7 iterates).
  - T2's WL-off contrast is therefore the native failure.
- **The goldens.** "Off = the code before it" is tested against fingerprints taken at `8e5ff80` before any change: the
  W4b-2e mock with and without the correction, P1′, the drywell mock, the solver (3 runs), the radial march and the stack
  march. Every one is reproduced bit for bit, the monitors included.

### The B reading (2026-10-13): the T gates do not pass as registered — no native stage runs (§1)

**Evidence:**
- `~/parflow-runs/w4b2w/W4b2w_B.json` (stage B: 50 of 54 tests pass, 327 s);
- `B_junit.xml`;
- `B_T_reading.json`: every clause of the four failing cases evaluated in full, because the pytest assertions stop at the
  first failure.

**Unchanged code elsewhere:** network suite 420 passed, 3 skipped, 2 xfailed; cases 207.

**Passed.**

| case | what it showed |
|---|---|
| T1, T5b, T8b, T8c, T9 | WL on is bit-identical to WL off (T9 against the goldens) |
| T2 | 3 and 1 iterates; chunk 0's residual 30 → 15 → 0.0 (F2's pattern on the mock); A = I to 1e-12; V_end = 0; every step supply-limited; never the empty branch while I > 0 |
| T2b | the review's 18 of 82 steps reproduced by the monitor |
| T3 | onset on the head branch, the cap not binding |
| T6 | wl, wl, empty, empty, wl, wl |
| T7 (b) | — |
| T7c (a) | — |
| T8 | the drywell takes its supply at exact zero |
| tests 1–4, 6, 7 | the refusals, continuity bit for bit, the projection, the selector (term 4's dry advance bit-identical between branches), the readings, the stages |

T3's timing against 8 sub-chunks (reported): accepted 6.000e-3 vs 5.843e-3 m³ (+2.7 %), V_end 0.02039 vs 0.02055 m³,
ponding in the first sub-chunk.

**Failed:**

1. **T4, both variants: exact zero below the solver's tolerance.**
   - Chunk 0 empties on the head branch at V_mid > 0, with the cap bound and the correction applied. Every N2 clause and
     the re-evaluation pass.
   - But segments 15 and 16 end at **3.9e-22 and 2.2e-21 m³**, not exactly 0 (registered "V_end = 0"). The other 17 end
     at exactly 0.
   - Those two then start chunk 1 at that volume, so σ's term 1 fires and they take the head branch at a trial of that
     size, not "empty" (q = 0) or "wl" (q = Q) as registered. Every chunk-1 clause passes.
   - Cause: with link flows, the network solver closes each substep to its Newton tolerance, rtol 1e-12 × max(V_max,
     dt Σ|S|), about 1.8e-14 m³ here. The cap's exact emptying is therefore exact only to that tolerance.
2. **T7 (a): an empty segment holds a substep cascade that σ cannot see.**
   - Chunk 0 fails N2(d) on segments 4 and 5. They are on the empty branch (σ = 0 at the trial heads) and end with
     **3.9e-18 and 1.5e-32 m³** of link inflow.
   - Segment 1 is WL and link-fed. It holds each substep's inflow (the cap's lag) and passes it on within the chunk. That
     cascade happens at substep heads, not at the trial heads σ reads.
   - Ownership, the balance and the re-evaluation pass; chunk 1 passes.
3. **T5: the registered contrast is narrower than what WL off does.**
   - Every WL-on assertion passes: σ by term 4 alone, WL with G > 0, A = 0 net, the wet wall carrying G, V_end = 0, the
     gates and the re-evaluation.
   - With WL off the set-up neither flags nor returns to the empty branch. It retains a positive trial of
     **1.09e-6 m³** on the head branch at iterate 2: the one-sided limit, as the clamp's in W4b-2e.
4. **T7c (b): the correction's chunk-mean flux wall is not supply-limited on every step (Codex's finding 3, in the reused
   `_correct`).**
   - Channel 0 is fed only by the full drywell's routed excess (0.042 m³ in chunk 0) and is on the head branch at
     V_mid 3.0e-3 m³.
   - The first substep takes nothing (the routed lag), so it accepts 0.258 of a 0.272 m³/d proposal and is corrected.
   - `_correct` re-advances its wet model under a constant flux equal to the chunk-mean accepted rate. On **29 of 77**
     accepted steps q exceeds the head's capacity at p0 = +0.044 m. At the chunk end q = 1.61 against Q_cap = −6.96: the
     wall cell is wetter than the fill's head, and the soil would push water back into the fill.
   - This is the head branch's registered correction (since W4b-1), not WL. The amended check (§8-2) applies to
     corrected head segments, and it fails here.

**P1 (every T gate passes, moderate) is a miss.** It stays a miss under any later deviation.

**What the failures are not.** None shows water created, a negative storage, a balance or ownership failure, or a
re-evaluation that does not reproduce. The only pressure violation (4) is in the head branch's correction, not on a WL
segment.
- (1) and (2) are exactness clauses at volumes below the network solver's own tolerance. That is my registration error:
  the solver's Newton tolerance was not considered when "V_end = 0" and "A = 0" were made exact.
- (3) is a contrast I registered too narrowly.
- (4) is a genuine finding about the reused correction's timing (§2.5, "the flux wall carries the chunk-mean accepted
  rate"), as Codex anticipated.

### Proposed deviation 2 (as proposed; approved below), before any native stage

- **(a) The volume clauses at the balance gate's scale, 1e-12 m³, not exact zero.**
  - In N2(d): a WL segment's V_end ≤ its last substep's transfer inflow + 1e-12 m³; an empty segment's |A·dt| ≤ 1e-12
    and V_end ≤ 1e-12 m³, booked in V. In T2 and T4 likewise.
  - T4's next-chunk branch is read on the segments that start at exactly V = 0; the residue segments are reported.
  - σ and the contact rule stay exact: no minimum volume enters the rule, only the readings.
  - An empty segment's received transfer above 1e-12 m³ still fails (d), so a real transfer σ missed is still caught.
- **(b) T5's contrast reads:** "with WL off the set-up does not reach an exact-zero state: it flags, returns to the empty
  branch, or retains a positive trial".
- **(c) T7c (b) is a recorded finding about the reused correction, outside WL's own contract,** with two options:
  - **(i)** proceed to the native stages, which keep the step-wise check on WL and corrected head segments: N2 and A2
    read it natively, and a failure there is decision 2 of §4;
  - **(ii)** first change the correction's timing (for example, a flux wall that follows the head march's own profile,
    scaled to the accepted volume). That is a separate registration before any native run.
- **Recommended: (a), (b) and (c)(i).**
  - At k\* WL's corrected flux is the supply: 0.0210 against about 0.073 m³/d per channel (0.29 of the WL capacity).
  - T2's mock analogue (0.02 against 0.0635, 0.31) passed on every step. That is evidence, not a guarantee, for the
    native windows.
  - (c)(ii) belongs with the continuation's depletion cases, where corrected head segments are the rule.
- On approval: B is re-run under deviation 2. The registered B reading above stands, and then I → R → M → N → A run as
  registered.

## 8. Amendments before the build (the Codex review of the registration, 2026-10-13)

Codex reviewed commit `49c1808` (`validation/sanity/W4b-2w_prereg_critical_review__2026-10-13.md`, untracked, Codex's
file). Its recommendation: "proceed with this candidate after a small specification amendment, before implementing its
gates or running native cases". Four counterexamples and two configuration facts were reproduced here on the actual
network solver, sub-model and drywell stack (the integration record
`validation/sanity/W4b-2w_prereg_review_integration__2026-10-13.md`). **Nothing has been built or run.**

The amendments below REPLACE the marked clauses; the originals stay in place with markers. These are amendments of a
registration before its build, not §7 deviations. **Unchanged:** the candidate (WL at d = 0 for eligible empty segments,
the projected update), the stages and their order, the stop rules, the costs (nothing added runs natively), the content
of every prediction P1–P8, and every threshold of the original gates. Gates are only added or made stricter, except
ownership (8-1), whose original bound rejected a conservative state.

### 8-1 (finding 2, HIGH) — routed inflow in the books and in ownership; the transfer lag; a balance failure's cause

**Reproduced** on `NetworkSolver`: two unlinked channels (L 0.2, w 0.25, D 0.3 m, n_f 0.4), the donor full, `overflow_to`
{0: 1}, donor inflow 0.1 m³/d, receiver proposal 1 m³/d, ten 0.001 d substeps. The receiver received 1.0e-3 m³ routed
(1e-4 per substep), accepted 9.0e-4 m³ (0 at the first substep, 1e-4 at each later one) and ended at 1.0e-4 m³. The
global residual is −2.17e-19 m³; the receiver's local balance with signed R closes to −2.4e-18 m³. **The registered
ownership bound V + I·dt + L_in = 0 rejects this conservative state.** `routed_cum` is signed per segment (+ donor,
− receiver).

**The local balance** (replaces §2.4's):

ΔV_k = I_k·dt + L_in,k + R_in,k − L_out,k − R_out,k − Q_out,k − O_k − A_k·dt.

- **L_in / L_out:** each substep's per-link increment of `link_cum` (i → j positive), split by sign *before* summing:
  a positive increment is out of i and into j. The final signed cumulative value is not used (it loses reversals).
- **R_in / R_out:** the build adds per-substep gross routed volumes to the solver's result, `routed_in_cum` (received
  as a sink) and `routed_out_cum` (sent as a donor). The signed `routed_cum` nets a segment that is both in one substep.
- **Q_out:** each outlet's volume booked to its owning segment through `net.outlets` (segment index, outlet).
- **O:** the overflow a full sink keeps (`overflow_cum`).

**Ownership** (replaces §2.4's and N2(e)):

A_k·dt ≤ V_k + I_k·dt + L_in,k + R_in,k + 1e-12 m³.

**The transfer lag** (replaces §2.4's first discretisation fact). The cap reserves V_n/dt_s + I only. Link *and routed*
inflow of the same substep are not in it.
- A transfer-fed segment whose capacity exceeds its transfer inflow on every substep ends holding at most its last
  substep's transfer inflow.
- One whose transfer inflow exceeds its capacity accumulates the excess. That is onset, and the fill residual sees it.
- N2(d)'s and T7's "at most its last substep's link inflow" carry this condition and cover routed inflow.

**Complementarity** (replaces §2.5's second bullet). "E_eff = C_k or V_{n+1} = 0" holds for a segment with no transfer
in or out in the substep.
- With a transfer in: the lag above.
- With an exit (link out, outlet, overflow): the cap does not reserve it, so the Newton's V ≥ 0 clamp or the final clip
  can bind. The balance gate and the clip record (below) see it.

**A balance failure** (replaces "A per-segment balance residual above 1e-12 m³ is an active clip"). A residual above
1e-12 m³ is a balance failure. Newton nonconvergence, a book error or the clip can each cause it. The build adds two
diagnostics to the solver's result: per substep and segment, the clip's volume (`clip_cum`: V after the clip minus V
from the Newton solve), and per substep the final Newton residual over its tolerance (`newton_resid`). The failure is
attributed from them. None of the added solver fields changes a result (test 1's bit identity covers them).

**Added T case T7c, the routed-only receiver.**
- (a) The review's case on the solver: R_in = 1e-3 m³, A·dt = 9e-4 m³, V_end = 1e-4 m³, the balance ≤ 1e-12 m³. The
  amended ownership holds; the original bound fails (asserted, so the amendment itself is tested).
- (b) The coupled case on `test_w4b2._dw_coupler` (`overflow_to` {1: 0}): the drywell full and supplied, channel 0
  empty. Channel 0 is route-eligible (8-3), R_in > 0 (asserted: not vacuous), and the T gates hold.

### 8-2 (finding 3, HIGH) — the pressure condition on every step of the march, not at its end

**Reproduced** on `RadialRichards` (the `_dw_coupler` loam, planar, r_w 0.1 m, r_out 0.12 m, 12 cells, ψ_i −0.02 m,
far Dirichlet −150 m, wall flux q = 1e-5, p0 −0.03125 m, to 0.003472 d): 82 accepted steps, 0 failed.
- Q_cap = −2.00223 at the first step and 12.9472 at the last.
- **18 of 82 steps have q > Q_cap**, the last at t 7.0e-5 d. The maximum q − Q_cap is +2.00225, at t 2.64e-6 d.
- The wall cell went from −0.0200 m to −0.2505 m: it drained to the dry far boundary under a constant positive flux.

**§2.6's "It is evaluated at the chunk end … the chunk end is the binding time" is withdrawn.** The condition is now
checked on every accepted step of the march that produces the booked state. That is the corrected march where `_correct`
re-advanced the segment, and the proposal's march otherwise.
- **Per step i:** the signed margin m_i = q_i − Q_cap,i.
  - q_i is the step's actual wall face flux Q[0]: the flux wall's value when corrected; the head flux when not, which
    equals Q_cap,i bit for bit.
  - Q_cap,i = −A_wall (φ(ψ_0,i) − φ(p0)) / d_w, at the step's end state.
- **It passes iff** max_i m_i ≤ 1e-9 · max(|q_i|, |Q_cap,i|), a numerical comparison tolerance.
- **Archived:** the maximum signed margin, its time and its segment / slice; the endpoint values (diagnostics only);
  the sign classes of q and of Q_cap at the maximum (negative / zero / positive). No ratio q / Q_cap is used anywhere.
- **Applied to** WL segments, and to corrected head segments at their own head (Σ s·p / S; per head slice for a
  drywell).
- **Built as** a monitor on the sub-models' accepted steps (`RadialRichards` and the stack): no extra solve, no change to
  the march (test 1's bit identity covers it). It needs no native host solve.
- N2(d) and every T case use it; T2's step-by-step clause becomes the general gate.

**Added T case T2b, the monitor's own test:** the review's counterexample above. The monitor reports 18 of 82 steps in
violation and the maximum +2.00225 at t 2.64e-6 d, while the endpoint value passes (Q_cap 12.9472).

### 8-3 (finding 4, HIGH) — σ is an eligibility test; the booked sources are the selected branch's; drywells; directions

**Reproduced** on `test_w4b2._dw_coupler`:
- At V = 0 all 43 slices are seepage at h_ae,f = −0.0689655 m. At the zero-depth limit the bottom slice (centre 0.03125
  m above the bed) is head at −0.03125 m, wet fraction 0.023256; at V = 1e-15 m³ the head is −0.03125 m to 5e-14 m.
- At a wall cell of −0.0501078 m the implemented face law gives −0.7017 (soil → fill) under the seepage face, and
  +0.8956 (into the soil) under the zero-depth head.
- The stack advances its slices with one common adaptive step on the worst column's Newton count
  (`PlanarStack.advance`). So a slice's march depends on the other slices' boundary kinds.

**σ decides the branch; it does not book anything.** The transfers booked are the selected branch's. The record keeps the
two apart: `wl.eligibility` holds σ's four terms; `wl.books` holds the booked V, I·dt, L_in, R_in and G.

**Term 3** (replaces §2.2's):
- (a) the link flow toward k at the trial heads h(V⁺) is positive (a rate, recorded); or
- (b) **route eligibility:** k is the solver's sink (`_sink`, through full targets) of a segment with V⁺ ≥ V_max. This
  is a Boolean, recorded as one, never as a rate.

A route-eligible segment can receive nothing, when its donor has no excess or is draining. It is then WL with A = 0
exactly and V_end = 0, recorded as "eligible, unsupplied".

**Term 4 for a channel.** The dry model's gain, Ed_k < 0 in the empty prepass.
- The dry model is a separate `RadialRichards`. In the WL branch it has the same boundary (seepage at h_ae,f, since
  w0 < 1), the same far pressure (u-weighted, the same at d = 0 in both branches) and the same restored state. So its
  *per-area* advance is bit-identical between the branches (asserted in B, test 4).
- Its booked total changes weight from 1 to 1 − w0. The prepass Ed is therefore not the booked G; the booked G is the WL
  advance's.

**Term 4 for a drywell: NOT applied in this package** (σ4 ≡ 0 for a drywell).
- Its zero-depth head changes the bottom slice's kind, which can reverse the triggering source (reproduced above).
- And the shared step makes even an unchanged slice's advance depend on the others' kinds.
- A drywell at V = 0 whose only source is the soil keeps the registered empty branch, bit for bit. The empty prepass's
  slice gains are archived as a diagnostic (`soil_gain_empty`).
- **Disclosed:** WL's drywell coverage is terms 1–3.

§2.2's claim "the dry part's per-area advance is the same in both branches … so term 4 does not depend on which branch
measured it" stands for channels, per area and not in total. It is withdrawn for drywells.

**A limitation found in this integration (not in the review): the wet part's soil-to-fill direction.**
- WL's head admits soil → fill flow when the wet model's wall cell is wetter than p0, for example after a ponded period.
- σ cannot see that source, because the empty branch's wet part is no-flow.
- So a segment at V = 0 with no other source keeps the empty branch, while the d → 0⁺ head limit would drain soil water
  into the fill.
- That is the registered rule's behaviour. WL neither creates nor resolves it. It is outside the windows (dry loam, F3)
  and is a case for the continuation's depletion and rain-off. T5b documents it.

**The directional books** (replaces §2.4's "the fill-to-soil transfer through the wet wall: Ew,k·dt").
- Ew is a net over the wet part's sub-steps, and for a drywell over its head slices.
- The gross directional transfers per part (per slice) are accumulated from each accepted sub-model step's face volume,
  split by sign (the monitor of 8-2).
- G is the dry part's (the seepage slices') gross soil → fill volume. Each is booked once.

**Added T cases:**
- **T5b, the wet part's soil-to-fill direction.** A channel's wet model with its wall cell set wetter than p0, its dry
  model dry, no supply. It reads "empty", bit-identical to WL off. Not vacuous: the WL wet face flux at the restored
  state points soil → fill.
- **T8b, the drywell soil-gain case whose triggering slice changes kind.** The bottom slice's wall cell between
  h_ae,f and −0.03125 m, the other slices dry, no supply. σ4 is not applied: "empty", bit-identical to WL off. Not
  vacuous: the face law reverses at that state, as reproduced.
- **T8c, mixed-sign head slices.** A ponded drywell with at least two head slices, one wall cell wetter than its p and
  one drier. The gross directional books per slice sum to the net and are booked once. Where the cap binds, the
  correction's per-slice shares are reported (`_advance_dw` shares the accepted net in proportion to the *signed*
  proposals), with any reversal of direction named. That is a finding about the reused correction, not changed here.

### 8-4 (finding 5, MEDIUM) — the setting's prerequisites

**Reproduced.**
- `Coupler(exchange_correction=False)` and `entry_gate=False` are the defaults. Without the correction, `_correct`
  books the proposal/acceptance gap but does not re-advance the sub-model.
- The native constructor (`w4b_ladder.coupler_for`, through `w4b2.v4_kw`) sets both to True.
- The W4b-2e mock (`test_w4b1d_stability._chain`) and `test_w4b2._dw_coupler` leave the correction at False.

**`water_limited=True` requires** (replaces §2.1's list):
- `feedback=`, mapping "layers", contact "lumped";
- a sub-model, and `exchange_correction=True`;
- `entry_gate=True` if any channel has a sub-model (the two-part rule).

Each missing prerequisite is refused with a ValueError, one test each (test 1).

**The mocks.** The T cases build their mocks with `exchange_correction=True` in both arms (WL on and off). The W4b-2e test
bed's property "with WL off it returns to the empty branch" is re-asserted on that construction (T2), not assumed. T9's
drain-down and M-mock runs are built the same way.

**Transfer agreement** (added to N2(c) and to the T gates). After the correction, per segment
|E_k − A_k|·dt ≤ 1e-12 m³: the sub-models' booked wall transfer equals the network's accepted transfer. It sits beside
M28's closure, which alone does not show that.

### 8-5 (finding 6, MEDIUM) — comparisons and labels conditional on what ran

- **N3 and the re-evaluation after a halving.**
  - N3 compares with C only if the retained attempt is 0 (C's dt and forcing). Otherwise it reads "unmatched
    (attempt a)", which is not a contact discrepancy.
  - The re-evaluation (N2(f)) runs at the retained attempt's start state, duration and inflow. The build extends M31's
    probe to an attempt index (default 0, bit-identical).
- **A3.** Each matched pair's physical start and end times must equal D's to 1e-12 d, checked before the comparison.
  Otherwise it reads "unmatched (schedule)" from that chunk on. The inflow (the previous chunk's capture) and the
  capture differences are reported beside the exchange comparison.
- **Labels.**
  - M1′ "admissible at zero" becomes **"locally consistent at zero"**: it tests the local fill map, and N2 carries the
    coupled and admissibility checks.
  - M2′ "continuous" / "discontinuous at zero" become **"no jump on this ray"** / **"jump on this ray"**: two sample
    points, not a proof of continuity in every direction.
  - P4 and the combined reading use the new labels; their content is unchanged.
- **N2(g), exact zero realized** (added; in A2 too, and in the combined reading).
  - Z = the channels with V_k = 0, I_k > 0, no transfer in (L_in = R_in = 0) and a WL proposal ≥ I_k at the retained
    iterate.
  - Every channel in Z is "wl" with V⁺ = 0 exactly.
  - Not required of ponded or transfer-fed segments.
- **P5 and decision 3.** F2 describes the host's forcing. "Exactly three evaluations" also needs three further premises:
  identical accepted layer forcing across the iterates, a constant relevant map, and the predicted Aitken steps. A slow
  N1 is diagnosed against those premises, each read from the trace, before any statement about F2. P5's prediction is
  unchanged.

### 8-6 — what this adds, what is unchanged, and conduct

- **Added gates:** T2b, T5b, T7c, T8b and T8c; N2(g) and A2(g); the transfer agreement. The step-wise pressure check
  replaces the endpoint check. Ownership is amended (8-1).
- **Added build items:**
  - the solver's `routed_in_cum`, `routed_out_cum`, `clip_cum` and `newton_resid`;
  - the sub-models' accepted-step monitor (the pressure margin and the gross directional face volumes);
  - M31's attempt index;
  - the `wl.eligibility` / `wl.books` split.

  Each changes no result with WL off (test 1).
- **Costs:** unchanged. Everything added runs inside the existing evaluations or on the mocks.
- **Conduct** (added to §5):
  - A failed expectation about the reused solver, correction or sub-model is a finding. It is reported, and the reused
    code is not changed to pass the test.
  - The balances are computed from the solver's books, independently of the fields that implement the selector.
- **The pathway** (the review's §7), adopted:
  - amend (this section) → B with the added cases → I → R → M → N → A;
  - on a bounded pass, the short continuation with common physical endpoints, a tighter tolerance, and controlled
    onset, rain-off and rewetting;
  - then the resolved first-wetting check, with free water, fringe inventory, soil storage and layer exchange measured
    separately.
- **What a pass establishes:** a consistent numerical extension of the existing contact on the tested states. It does
  not settle the ≈ 20.7 L fringe scale (F6), the recharge accuracy or W5's readability.

### Deviation 2 (2026-10-13, approved by Arik: "a-b) agreed. c) i"), before the B re-run and before any native stage

Applied as proposed in (a), (b) and (c)(i) above.
- **(a) The end-of-chunk volume clauses at the balance gate's scale, 1e-12 m³.**
  - N2(d) / A2(d), as `wl_clauses`: a WL segment's V_end ≤ its last substep's transfer inflow + 1e-12 m³; an "empty"
    segment's |A·dt| ≤ 1e-12 m³ and V_end ≤ 1e-12 m³.
  - M1′'s "V_out = 0 on every channel" reads V_out ≤ 1e-12 m³. It is the same end-of-chunk volume: V_mid_out = V_end / 2
    at V = 0.
  - T2's V_end and T4's chunk-0 V_end read ≤ 1e-12 m³. T4's next-chunk branch is asserted on the segments that start
    the chunk at exactly V = 0, and the residue segments are reported.
  - Unchanged and exact: σ and the contact rule; N2(g)'s V⁺ = 0 (the trial); R's selector clause; "no source: A = 0".
- **(b) T5's contrast reads** "with WL off the set-up does not reach an exact-zero state: it flags, returns to the empty
  branch, or retains a positive trial".
- **(c)(i) T7c (b) is a recorded finding about the reused correction,** outside WL's own contract.
  - The test pins it: on chunk 0 the only failing clause is (d) on channel 0, a corrected *head* segment whose step-wise
    pressure check fails.
  - The WL-specific items hold: channel 0 is route-eligible with R_in > 0, and every other clause and the re-evaluation
    pass.
  - The native stages keep the step-wise check on WL and corrected head segments. N2 and A2 read it, and a native failure
    there is decision 2 of §4.
- **The registered B reading above stands** (P1 a miss). B is re-run under deviation 2 as `W4b2w_B2.json`. The native
  stages require B or B2 to pass.
