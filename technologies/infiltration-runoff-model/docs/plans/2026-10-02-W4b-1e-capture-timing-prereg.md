# W4b-1e — the capture-timing experiment: pre-registration (2026-10-02)

**Status:** registered before any build or run. **Parent:** the W4b-1d Codex review's pathway item 2 (record
`W4b-1d_feedback_acceptance_wall_stability__2026-09-29.md` §9.3) as restated by the W4b-1d-tol review (2026-10-01,
"Practical next work" 2): *prescribed common host-pressure and capture histories, equal total admission, explicit
pending accounting, and only the handoff timing varied; empty/full or blocked storage, finite availability,
through-flow and reduced actual removal; the earlier safeguard against an implicit end-capacity rule manufacturing
the half-capacity fixed point; small mechanism tests, then bounded coupled confirmation; a timing correction is not
proof of the loam sign diagnosis.* Approved by Arik: "proceed with W4b-1e's capture-timing prereg per codex's order".
**Rules:** this file is committed before anything is built; records go to `validation/sanity/`; every number is
labelled and read from a named archive or output; deviations found by running are logged in §7 BEFORE the affected
gate is evaluated; a registered miss stays a miss; no re-run after a target miss without a registered change; a
registered stop rule is a stop rule; nothing physical and no W4b-1d gate, target or tolerance changes.

## 0. What this package is, and the facts read at registration

**The hypothesis under test.** The registered coupling hands the water a sump captures during chunk k to the network
during chunk k + 1 (the "pending": `removed_prev` → `inflow = C_k / dt_{k+1}`, `coupler.py` run loop; the ledger's
`pending`). The W4b-1c and W4b-1d records called this one-chunk lag the likely cause of the storm-side chunk
dependence of the loam pad (V2b); both Codex reviews reduced that to *a justified hypothesis, not an established
explanation* (W4b-1d review §3; W4b-1c review §4–5), because the host feedback also changes the capture, return and
spill fluxes and the schedule. This package tests the hypothesis in isolation and, only if it survives, builds and
confirms the same-chunk handoff under a capacity law written down before it is implemented.

**The loam facts, from `~/parflow-runs/w4b1d/W4b1d_V2b.json` and `V2b_<level>/coupled.npz` (W4b-1d, the interface
loop `FEEDBACK_1D`, the registered algorithm):**

| quantity (V2b, loam pad; storm = t ≤ 0.6 d) | L1 | L2 | L4 |
|---|---|---|---|
| chunks (storm / recession) | 252 (234 / 18) | 499 (468 / 31) | 997 (937 / 60) |
| median storm chunk [d] | 0.002363 (3.4 min) | 0.001180 (1.7 min) | 0.000590 (0.85 min) |
| coupled wall [s] (the coupled run alone) | 76 | 119 | 198 |
| storm wet exchange [L] | 65.239 | 78.383 | 86.756 |
| storm capture delivered [L] | 1011.8 | 1218.6 | 1372.5 |
| storm wet exchange / storm capture | 0.0645 | 0.0643 | 0.0632 |
| storm return (overflow to the exit cell) [L] | 740.4 | 933.5 | 1077.1 |
| storm spill [L] | 1470.1 | 1280.5 | 1140.2 |
| storm capture + spill [L] | 2481.9 | 2499.1 | 2512.7 |
| V at the storm end [L] (V_max 210) | 206.16 | 206.77 | 208.65 |
| recession wet exchange [L] | 4.235 | 4.156 | 4.074 |
| pending at the end [L] | 0.103 | 0.051 | 0.024 |

The level drift of the storm wet exchange: d1 = |L1 − L2| = 13.144 L, d2 = |L2 − L4| = 8.373 L, L4 − L1 = 21.517 L
(the C1″ table, W4b-1d record §8.6 "storm (no claim)"). The chain: 19 segments in series (18 × 10 L + 30 L, V_max
210 L), each fed by ONE sump cell (rows 0–18 of column 6); the single outlet at segment 18 passes nothing (Q_outlet
0 on every level); the overflow occurs at segments 17–18 only (513.0 + 576.5 L over the L4 run) and returns to the
EXIT cell (19, 6), which is not a sump — so the "circulation" is capture → axial flow → overflow → exit, not a loop
back into the sumps; the spill goes to the same cell. Mean storm fill 0.83–0.88 per segment; at L4 the storm capture
per chunk averages 1.465 L (23 of 937 chunks capture nothing). The registered drain request per sump cell is
`pond / dt` (β = `drain_q_hat_weight` = 0), capped at `((V_max,k − V_end,k) / dt + q_out,k) / (n_cells · area)` where
`V_end,k` is the network's end state of the solve that received the PREVIOUS chunk's capture (`_host_step`); the
spill is what the drain leaves above the rim d_s = 0.05 m.

**Two readings of the same table, to be discriminated.** (i) *Delivery timing:* the one-chunk delay of the delivery
(3.4 → 0.85 min across the levels) changes the chain's fill history and with it the wall exchange. (ii) *Throughput:*
the storm wet exchange is 6.4 % of the storm capture at every level, and the capture itself grows 36 % from L1 to L4
while the spill falls and capture + spill stays within 1.2 % — the capture LAW's chunk dependence (the sump drained
once per chunk at the start-pond rate, the rim spill accumulating within the chunk) sets the throughput, and the
exchange follows the throughput. Under (ii) the handoff timing is not the mechanism and a same-chunk handoff would
not remove the drift. The fixed-history ablation of §2 separates the two: it holds the capture and host-pressure
histories fixed and varies the handoff and the schedule.

**What the W4b-1d archives lack:** the per-segment capture per chunk and the per-layer far pressures the sub-models
saw (M17's iterate archive came after W4b-1d; `coupled.npz` holds the summed `network_inflow` and the scalar
`seg_psi_far`). The ablation needs both, so the three loam runs are re-run with the archive on (§2.2 A0), a free
identity gate against the W4b-1d archives (the registered path is unchanged; W4b-1d-diag's R0 held on the clay).

**The safeguard (W4b-1c review §5, carried by the W4b-1d and W4b-1d-tol reviews):** supplying the current capture D
to the same network solve and re-applying the post-solve cap `D = V_max − V_end(D)` gives D = V_max / 2 for an
initially empty, blocked, lossless vessel with abundant pond, which can accept V_max. The intended intake balance and
its evaluation time are written in §2.4 before anything is implemented; §2.5 fixes the analytical cases with their
balances; "removed = requested" is not assumed (the host may accept less: a trip, a finite pond); no water credited
provisionally may escape through an outlet or wall before a lower accepted removal is reconciled by a consistent
re-solve. **The loam sign diagnosis** (W4b-1c's attribution of V2b's residual sign to missing rain-fed vertical input)
is untouched by anything here: a timing correction is not its proof; the arrest's 38.2 L excess over the band
[157, 167] L at L4 (W4b-1d record §8.7, corrected) is a physical question for W4b-1f and after.

## 1. Questions

1. **A — the isolated timing effect.** With the host-pressure and capture histories prescribed from one archived run
   and represented on each level's schedule, does the storm wet exchange drift across the schedules under the
   registered lag handoff, and does the drift vanish under a same-chunk handoff (reading (i))? Or does it follow the
   capture history and not the schedule (reading (ii))?
2. **B — the same-chunk law** (built only if A reads "delivery timing"): does the intake law of §2.4 give the
   intended balances on the analytical cases of §2.5, including the half-capacity safeguard and the reconciliation of
   a reduced acceptance?
3. **C — the coupled confirmation** (run only after B): with the same-chunk handoff in the registered interface
   loop, does the loam storm drift fall as A predicted, without the recession's convergence and stability moving?

## 2. Construction

### 2.1 M21 — the fixed-history mode (no host)

`Coupler(prescribed=History)`: the host step is not run. Per chunk, the far band pressures the sub-models see are the
history's Ψ for the chunk (per segment, per band layer), and the segment's capture over the chunk is the history's C
(per segment, m³). The interface loop runs as registered with `host=False` (the V_mid iteration: `max_iter` 8,
`tol_p` 2e-4, Aitken, `omega0` 0.5; `on_limit="flag"` because the schedule is forced), the sub-models, the network
solver, the availability correction and the archive unchanged. The handoff is a registered option:

- `handoff="lag"` (the registered rule): chunk k's inflow = C(span_{k−1}) / dt_k; the first chunk receives the
  history's pending at its start (0 on an initially empty chain); the last chunk's capture remains pending.
- `handoff="same"`: chunk k's inflow = C(span_k) / dt_k; nothing is pending at the end.

**The history** is read from an archived run (`iterates.json` + `coupled.npz`): for every retained record k with span
[t_k, t_k + dt_k], Ψ_k = the record's `Psi_in` (what the sub-models saw in the coupled run) and C_k = the record's
`capture_diag_m3` per segment (the read-back's booking on the retained iterate; identity A0-b below checks it against
the next record's `pending_delivered_m3`). **The representation on a target schedule** (registered; the schedules are
NOT nested — each level's schedule is adaptive): the capture is a piecewise-constant RATE c_sid(t) = C_k,sid / dt_k
on span_k, and C(span) = ∫ c dt over the target span by exact overlap integration (water-conserving: Σ_spans C =
Σ_k C_k on any schedule tiling the run); Ψ is piecewise-constant Ψ_k on span_k and the target chunk's Ψ is its
dt-weighted mean over the span. A second representation — Ψ at the target chunk's midpoint — is run on one ablation
as a sensitivity (§2.2, reported, no gate). The rain is irrelevant to the ablation (no host); the network's ledger
books the prescribed inflow, the storage change, the overflow (the "return", which has no host to return to and is
booked as an exit), the outlet and the exchange; the coupler's ledger reports them with the host terms zero.

### 2.2 The run set A (`parflow/cases/w4b1e_timing.py --gates A0,A1,W4b1e_summary`, `~/parflow-runs/w4b1e/`)

**A0 — the archived loam re-runs (ParFlow; the only ParFlow of stage A):** V2b at L1, L2, L4, `pair(control=False)`
with the W4b-1d construction (`box("pad", "loam", 0.25, sumps=True, velocities=True)`, `mapping="layers"`,
`elevation=True`, `profile="discrete"`, `submodel_dt_frac` 1/64, `FEEDBACK_1D`, `refine` 1.0 / 0.5 / 0.25) and
`archive_iterates=True`. Cost ≈ 76 + 119 + 198 s of coupled wall (W4b-1d's own), three lanes.

**A1 — the ablations (no ParFlow):** histories H ∈ {L1, L4} (the coarsest and the finest archived runs), schedules
S ∈ {L1, L2, L4} (each level's own archived `times`), handoffs {lag, same}: 2 × 3 × 2 = 12 runs, tags
`H<h>_S<s>_<handoff>`, each in its own fresh directory (`_fresh_dir`, as W4b-1d-diag), the series and the iterate
archive written as a coupled run's are. Plus one sensitivity run: `HL4_SL1_lag_mid` (Ψ at the chunk midpoint). The
chain starts empty at t = 0 as in the coupled runs; t_end = 0.9 d; the sub-model fraction 1/64 of each chunk as in the
coupled level. Cost: the sub-models dominate (W4b-1c measured ≈ 0.5 s per chunk per advance at L1; the loop averages
1.6–1.9 iterates): ≈ 3 / 5 / 10 min per L1 / L2 / L4 schedule, ≈ 70 min serial, four lanes ≈ 25 min.

### 2.3 The readings — definitions fixed here (A)

Per ablation, from its `coupled.npz` and ledger: the storm wet exchange E_s = Σ_{t ≤ 0.6} exchange_wet · dt [L]; the
recession wet exchange; V at the storm end; the storm overflow (return) and its segments; the end inventory; the
delivered total Σ inflow · dt and the pending tail (lag: the last chunk's capture; same: 0); the flagged chunks and
the loop's iterate mean; the throughput ratio E_s / (storm capture delivered). Derived, on the L4 history:
the **schedule drift** per handoff d1(h) = |E_s(S=L1) − E_s(S=L2)|, d2(h) = |E_s(S=L2) − E_s(S=L4)|, with its
direction (finer = larger or smaller); the **history effect** per schedule and handoff Δ_H = E_s(H=L4) − E_s(H=L1).
The reference magnitudes are the coupled drift d1_c = 13.144 L, d2_c = 8.373 L and the coupled L4 − L1 = 21.517 L.

### 2.4 M20 — the same-chunk handoff in the coupled loop (built only on A's "delivery timing"; defined now)

**Pending-water timing.** The capture of chunk k, D_k (per segment: the sum over its sump cells of what the read-back
books, `_readback`: the host's removal plus the positive-flux share minus the spill), enters the network DURING chunk
k as the constant rate D_k / dt_k. Nothing is pending at a chunk's end; the pending carried from before the switch
(a replay or a restart) is delivered in the first chunk. The interface state gains the per-segment capture C beside
V_mid and Ψ: iterate i solves the network with inflow C_i / dt, runs the host with the drain request below, reads
back D_i, and the residual vector gains the component (D_i − C_i) / tol_C per segment with tol_C = 1e-6 m³ (1 mL);
Aitken relaxes the whole vector; convergence = every component ≤ 1 as registered. The host's drain request per sump
cell stays `pond / dt` (β = 0).

**The capacity balance (the intake law), evaluated once per iterate on that iterate's own network solve:**

    room_k,i = max( V_max,k − V_end,k,i + C_k,i − O_k,i , 0 )            [m³, per segment]
    D_k,i    = min( request_k,i , room_k,i )                               (the request = the pond over the sump cells)

where V_end,k,i and O_k,i (the overflow volume) are the solve's own. By the solve's balance V_end = V_0 + C − O +
(Q_in − Q_out − E)·dt this is the identity room = V_max − V_0 − (Q_in − Q_out − E)·dt: the room at the chunk START
for the capture itself, extended by the chunk's outlet passage and wall loss and reduced by the axial inflow and a
wall gain — the cap is NOT re-applied to a state that already contains the capture (the C term undoes that), and the
overflow the solve produced is NOT room (the O term forbids capture → overflow → capture). Per cell:
room / (n_cells · area · dt). The empty blocked lossless vessel with abundant pond: C_i = V_max ⇒ V_end = V_max, O = 0
⇒ room = V_max ⇒ D = V_max (the safeguard holds at the fixed point and from any C_i: C_i = 1.5 V_max ⇒ O = 0.5 V_max
⇒ room = V_max).

**Reconciliation (reduced acceptance, flagged chunks).** The BOOKED iterate is the one whose network state was solved
with the capture the host actually removed: if the loop converged, |D − C| ≤ 1 mL and the booked state stands; if
the loop stops at its limit (flag) or the host accepted less than requested on the last iterate (a trip, a finite
pond), the sub-models are restored to their chunk-start states and the network re-advanced ONCE with inflow = D /
dt (the actual removal), the host NOT re-run; the booked state is this re-solve, so the outlet, overflow and
exchange booked are those of a state that received exactly what the host removed, and no provisionally credited
water escapes; the chunk is flagged with the inconsistency between the host's Ψ (computed under C) and the
re-solve recorded (`reconciled`, `|D − C|` max). The ledger: rain = dS_host + dS_pond + dS_network + runoff +
subsurf + Q_outlet + resid, with pending = 0 at every chunk end under M20 (the identity reported per run).

### 2.5 The analytical cases (B; mock host, no ParFlow; each balance written here, the test asserts it)

On `MockHost` (bucket columns; the drain removes min(request, pond)) with a one- or two-segment chain, no rain:

| case | setting | the intended result |
|---|---|---|
| B1 empty blocked vessel | V_0 = 0, no outlet, no exchange, pond P ≥ V_max at its sump cell | D = V_max (NOT V_max / 2), V_end = V_max, overflow 0, the pond after = P − V_max, pending 0 |
| B2 full blocked vessel | V_0 = V_max, as B1 | D = 0 |
| B3 finite pond | P < V_max − V_0 | D = P (the whole pond; the room does not bind) |
| B4 throughflow | one outlet of rate q(h), P large | D = min(P, V_max − V_0 + Q_out · dt) with Q_out the booked solve's; V_end ≤ V_max; overflow 0; the outlet volume = Q_out · dt |
| B5 wall loss / gain | a stub sub-model with prescribed E (loss > 0, gain < 0) | D = min(P, V_max − V_0 + E · dt); V_end ≤ V_max |
| B6 reduced acceptance | a mock removing a fraction f < 1 of the request | the booked state is the re-solve with D = f · request; the capture residual ≤ 1 mL after reconciliation; the booked outlet / overflow / exchange equal a fresh solve's with D; ledger residual ≤ 1e-12 m³; `reconciled` set |
| B7 two segments in series | the upstream fed, the downstream with the outlet | the upstream room includes its axial outflow, the downstream's excludes its axial inflow; the total D ≤ the total room; conservation to 1e-12 m³ |
| B8 the registered rule untouched | M20 off | the existing mock runs bit-identical (the suite); M20 on: Σ delivered = Σ captured; the lag rule: Σ delivered = Σ captured − pending_end |

### 2.6 The coupled confirmation set C (run only after B passes)

V2b at L1, L2, L4 with M20 in the registered loop (`FEEDBACK_1D` otherwise unchanged, `on_limit="halve"`), with the
controls for the arrest reading (`pair(control=True)`): ≈ 7 min of coupled wall plus the controls, three lanes.
Readings: the C1″ table's storm and recession quantities, the gross capture / return / spill per phase, the pending
(0 by construction, reported), the flagged and reconciled chunks, the stability reading of R-B at L1, the arrest
against [157, 167] L (diagnostic).

## 3. Gates, predictions and the decision reading (criteria fixed here; every number reported)

| gate | what | PASS / the registered reading |
|---|---|---|
| **A0-a** (identity) | the three re-runs against `~/parflow-runs/w4b1d/V2b_<level>/coupled.npz` | every series (`times`, `V_seg`, `exchange_wet`, `network_inflow`, `return_seg`, `spill`, `fb_*`) equal to the bit, the ledgers equal; FAIL = **stop** (the registered path has drifted) |
| **A0-b** (the archive's identity) | per retained record k and segment: `capture_diag_m3`[k] = `pending_delivered_m3`[k + 1] | ≤ 1e-12 m³ on every chunk; the last chunk's capture = the ledger's pending |
| **A1-a** (construction) | the self-ablations `HL1_SL1_lag` and `HL4_SL4_lag` against their coupled runs | the delivered inflow series equal to the bit; E_s within 2 % of the coupled run's (prediction: the loop's fixed point without the host moves it at the tolerance level); a miss above 2 % = **stop and diagnose** before A1-b is read |
| **A1-b** (the books) | every ablation | the network ledger's residual ≤ 1e-9 m³; Σ delivered = Σ_k C_k − tail(lag) to 1e-9 m³ (equal total admission); 0 negative inflows |
| **A1-c** (the decision reading, L4 history) | d1(lag), d2(lag), d1(same), d2(same); Δ_H at S = L4 under lag | see below |

**The decision reading of A** (precedence as listed; read after A1-a and A1-b pass):

1. **"delivery timing"** ⇔ under the lag handoff d1 ≥ 0.5 d1_c AND d2 ≥ 0.5 d2_c AND finer = larger (the coupled
   direction), AND under the same handoff d1 ≤ 0.25 d1_c AND d2 ≤ 0.25 d2_c. → stages B and C.
2. **"throughput"** ⇔ under BOTH handoffs d1 ≤ 0.25 d1_c AND d2 ≤ 0.25 d2_c, AND the history effect at S = L4 under
   lag |Δ_H| ≥ 0.5 × 21.517 L = 10.76 L in the coupled direction (the L4 history gives the larger exchange). → the
   one-chunk lag is rejected as the storm drift's mechanism; B and C are not built; the record names the capture
   law's chunk dependence as the candidate, with the per-phase books.
3. **"other"** ⇔ neither (e.g. a drift under both handoffs with the history fixed — the sub-models' or the network's
   own chunking; or a history effect without the throughput proportion). → reported; B and C not run; a follow-up
   is Arik's call.

Registered prediction (made before the run, from the 6.4 % proportion of §0): **reading 2, "throughput"**. A
"delivery timing" reading would be the surprise that justifies M20. Reported beside the rule: the throughput ratio
E_s / capture per ablation (prediction: 0.063–0.065 at every schedule under the L4 history), the overflow's
segments, the midpoint-Ψ sensitivity (prediction: E_s within 1 % of the mean-Ψ run).

**Gates of B (if built):** every case of §2.5 asserted exactly as written (tolerances 1e-12 m³ unless stated); the
existing suites unchanged with M20 off. A failing case = **stop** (the law as written is wrong; it is not retuned in
this package).

**Gates of C (if run):**

| gate | PASS / reading |
|---|---|
| **CC-0** (construction) | the three runs complete; `resid_over_rain` ≤ 1e-3 and `ledger_gap_m3` ≤ 1e-3 (RB_LIMITS); 0 negative captures; pending = 0 at every chunk end; the capture residual converged on every unflagged chunk; the flagged and reconciled counts reported |
| **CC-1** (the prediction) | the storm wet exchange's d1 ≤ 0.5 d1_c and d2 ≤ 0.5 d2_c; the C1″ rule on the storm set (tol_sci 2.1 L) reported held / not held — a reading, not a validation claim |
| **CC-2** (regression) | the recession set's three passing C1″ quantities (exchange_wet_rec, dS_network, pending — the last now 0 by construction, reported) still pass; R-B's stability reading at L1 holds (flip fraction ≤ 0.25, alternating amplitude ≤ 0.05 m³/d, 0 flagged in the recession). FAIL = M20 changes the recession: reported, M20 not adopted |
| **CC-3** (the books) | capture / return / spill / exchange per phase per level, the arrest against the band — diagnostic, no claim |

## 4. What is built (TDD; mock tests without ParFlow)

- `coupler.py`: M21 `prescribed=` (the history's Ψ and C per chunk; the host step skipped; `handoff`); M20
  `handoff="same"` in the coupled loop (the C component of the state and residual, the room of §2.4, the
  reconciliation); the registered path bit-identical with both off (a clause in the existing identity tests).
- `parflow/cases/w4b1e_timing.py`: `History` (the reader and the overlap representation), A0, A1, the readings, the
  evaluator → `W4b1e_gates.json`; later `C` if read.
- Tests `network/tests/test_w4b1e_timing.py`: (i) the overlap representation conserves water on a non-nested
  schedule and the dt-weighted Ψ equals the exact mean of a step function; (ii) on the responding mock a prescribed
  self-history under `lag` reproduces the delivered inflows to the bit and the series within tolerance, `same`
  delivers each chunk's own capture with a zero tail; (iii) A1-b's clauses; (iv) the decision reading's three
  outcomes and precedence on synthetic drifts; (v)–(xii) the cases B1–B8 of §2.5, written before M20 (they fail until
  it exists; built only if A reads "delivery timing" — the tests are registered now so the law cannot be fitted to
  them later).

## 5. Order, cost, stop rules (correctness stops only; no count or wall-time clause is a stop)

1. This file committed. 2. M21, `History`, the driver and tests (i)–(iv); **stop** if a test fails after the build.
3. A0 (≈ 4 min in three lanes); A0-a read: FAIL = stop. 4. A1 (≈ 25 min in four lanes); A1-a read: a miss = stop and
diagnose (one fix-and-re-run allowed for a construction error of the mode, logged in §7; a miss that is the
mode's genuine behaviour stands). 5. A1-b, then the decision reading. 6. Only on "delivery timing": M20 with the
tests (v)–(xii) — a failing case = stop; then C (≈ 10 min); CC-0 FAIL = stop. 7. The record, the plan's §12 row, the
memory. Every gate's miss is recorded as a miss; no target, tolerance or physical setting is changed by this package.

## 6. Out of scope, stated

The capture law's chunk dependence itself (the candidate on reading 2 — a separate registration); the host geometry
and the receiving boundary (W4b-1f); the clay's first-wetting chatter (W4b-1d-tol's candidates); the loam sign
diagnosis and any validation claim; the recession ×0.1 host tolerance; a production adoption of M20 (C is a
confirmation, adoption is a later call); R-E, C1″ and T1 keep their failures.

## 7. Deviations (logged as they happen, before the affected gate is evaluated)

(none yet)
