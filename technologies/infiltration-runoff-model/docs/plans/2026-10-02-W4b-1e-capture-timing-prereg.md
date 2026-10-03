# W4b-1e — the capture-timing experiment: pre-registration (2026-10-02)

**Status:** registered before any build or run; **amended 2026-10-02 before the build on the Codex review of the registration** (`validation/sanity/W4b-1e_prereg_critical_review__2026-10-02.md`, untracked; the amendments in §8, the originals kept with markers). **Parent:** the W4b-1d Codex review's pathway item 2 (record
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
| storm capture + spill [L] *(as registered: DELIVERED + spill — amended 2026-10-02, §8-3)* | 2481.9 | 2499.1 | 2512.7 |
| storm captured [L] (= delivered in the next chunk; the last storm chunk's → pending at rain-off) *(§8-3)* | 1015.148 | 1220.939 | 1373.118 |
| pending at rain-off [L] *(§8-3)* | 3.329 | 2.310 | 0.582 |
| storm captured + spill [L] *(§8-3)* | 2485.201 | 2501.446 | 2513.295 |
| recession delivered / captured [L] *(§8-3)* | 10.748 / 7.521 | 8.452 / 6.193 | 4.554 / 3.996 |
| recession drawdown V(rain-off) − V(0.9 d) [L] *(§8-6)* | 9.248 | 9.990 | 11.918 |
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
while the spill falls and capture + spill stays within 1.2 % *(delivered + spill as registered; captured + spill 2485.2 / 2501.4 / 2513.3 L, within 1.1 % — §8-3)* — the capture LAW's chunk dependence (the sump drained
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

**The history** *(a JOINT history (C, Ψ) — the attribution between its two parts is §8-1's crossed cases)* is read from an archived run (`iterates.json` + `coupled.npz`): for every retained record k with span
[t_k, t_k + dt_k], Ψ_k = the record's `Psi_in` (what the sub-models saw in the coupled run) and C_k = the record's
`capture_diag_m3` per segment (the read-back's booking on the retained iterate; identity A0-b below checks it against
the next record's `pending_delivered_m3`). **The representation on a target schedule** (registered; the schedules are
NOT nested — each level's schedule is adaptive): the capture is a piecewise-constant RATE c_sid(t) = C_k,sid / dt_k
on span_k, and C(span) = ∫ c dt over the target span by exact overlap integration (water-conserving: Σ_spans C =
Σ_k C_k on any schedule tiling the run — *to the registered tolerance of §8-4, not to the bit; the self-history path takes the record's own values, §8-4*); Ψ is piecewise-constant Ψ_k on span_k and the target chunk's Ψ is its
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
S ∈ {L1, L2, L4} (each level's own archived `times` *— amended: the archived retained `dt` sequence, validated against `times`, §8-4*), handoffs {lag, same}: 2 × 3 × 2 = 12 runs, tags
`H<h>_S<s>_<handoff>`, each in its own fresh directory (`_fresh_dir`, as W4b-1d-diag), the series and the iterate
archive written as a coupled run's are. Plus one sensitivity run: `HL4_SL1_lag_mid` (Ψ at the chunk midpoint). *Plus the two crossed-history cases `CL1_PL4_SL4_lag` and `CL4_PL1_SL4_lag` (§8-1) — 15 runs; the conditional runs of §8-5.* The
chain starts empty at t = 0 as in the coupled runs; t_end = 0.9 d; the sub-model fraction 1/64 of each chunk as in the
coupled level. Cost: the sub-models dominate (W4b-1c measured ≈ 0.5 s per chunk per advance at L1; the loop averages
1.6–1.9 iterates): ≈ 3 / 5 / 10 min per L1 / L2 / L4 schedule, ≈ 70 min serial, four lanes ≈ 25 min *(15 runs: ≈ 90 min serial, four lanes ≈ 30 min; §8-5's conditional runs up to ≈ 25 min more)*.

### 2.3 The readings — definitions fixed here (A)

Per ablation, from its `coupled.npz` and ledger: the storm wet exchange E_s = Σ_{t ≤ 0.6} exchange_wet · dt [L]; the
recession wet exchange; V at the storm end; the storm overflow (return) and its segments; the end inventory; the
delivered total Σ inflow · dt and the pending tail (lag: the last chunk's capture; same: 0); the flagged chunks and
the loop's iterate mean; the throughput ratio E_s / (storm capture delivered). Derived, on the L4 history:
the **schedule drift** per handoff d1(h) = |E_s(S=L1) − E_s(S=L2)|, d2(h) = |E_s(S=L2) − E_s(S=L4)|, with its
direction (finer = larger or smaller); the **history effect** per schedule and handoff Δ_H = E_s(H=L4) − E_s(H=L1) *(a JOINT effect of C and Ψ; its attribution Δ_C / Δ_Ψ / interaction from the crossed cases, §8-1; the phase books per ablation, §8-3; the numerical floor ε and the margins, §8-5)*.
The reference magnitudes are the coupled drift d1_c = 13.144 L, d2_c = 8.373 L and the coupled L4 − L1 = 21.517 L.

### 2.4 M20 — the same-chunk handoff in the coupled loop (built only on A's "delivery timing"; defined now) *(a JOINT timing-and-capacity-treatment intervention, §8-6; stage A is the isolated timing test)*

**Pending-water timing.** The capture of chunk k, D_k (per segment: the sum over its sump cells of what the read-back
books, `_readback`: the host's removal plus the positive-flux share minus the spill), enters the network DURING chunk
k as the constant rate D_k / dt_k. Nothing is pending at a chunk's end; the pending carried from before the switch
(a replay or a restart) is delivered in the first chunk *(the first chunk's solve receives (P0 + C) / dt; the room identity and the balance with P0 written in §8-3)*. The interface state gains the per-segment capture C beside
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

**Reconciliation (reduced acceptance, flagged chunks).** *(As registered — a ONE-SIDED network re-solve; shown non-conservative by the review's 7 L counterexample, reproduced here: replaced by the TWO-SIDED pass of §8-2. The text below is kept as written.)* The BOOKED iterate is the one whose network state was solved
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
| B5 wall loss / gain | a stub sub-model with prescribed E (loss > 0, gain < 0) | D = min(P, V_max − V_0 + E · dt); V_end ≤ V_max *(amended: D = min(P, max(V_max − V_0 + E_acc · dt, 0)) with the ACCEPTED exchange; the full vessel with net gain (D = 0, the gain overflows) and the empty vessel with an availability-limited loss added — §8-6)* |
| B6 reduced acceptance | a mock removing a fraction f < 1 of the request | the booked state is the re-solve with D = f · request; the capture residual ≤ 1 mL after reconciliation; the booked outlet / overflow / exchange equal a fresh solve's with D; ledger residual ≤ 1e-12 m³; `reconciled` set *(amended: the two-sided pass of §8-2 asserted on the HOST's and the network's meters jointly; the review's 7 L / 10 L / 3.5 L case, the availability-limited exchange and the nonzero-pending restart added as B6a–B6c — §8-2, §8-3)* |
| B7 two segments in series | the upstream fed, the downstream with the outlet | the upstream room includes its axial outflow, the downstream's excludes its axial inflow; the total D ≤ the total room; conservation to 1e-12 m³ *(amended: EACH segment's room, capture and balance asserted, the downstream's axial inflow included — §8-6)* |
| B8 the registered rule untouched | M20 off | the existing mock runs bit-identical (the suite); M20 on: Σ delivered = Σ captured; the lag rule: Σ delivered = Σ captured − pending_end *(amended: + pending0 on a restart, both rules — §8-3)* |

### 2.6 The coupled confirmation set C (run only after B passes)

V2b at L1, L2, L4 with M20 in the registered loop (`FEEDBACK_1D` otherwise unchanged, `on_limit="halve"`), with the
controls for the arrest reading (`pair(control=True)`): ≈ 7 min of coupled wall plus the controls, three lanes.
Readings: the C1″ table's storm and recession quantities, the gross capture / return / spill per phase, the pending
(0 by construction, reported), the flagged and reconciled chunks, the stability reading of R-B at L1, the arrest
against [157, 167] L (diagnostic).

## 3. Gates, predictions and the decision reading (criteria fixed here; every number reported)

| gate | what | PASS / the registered reading |
|---|---|---|
| **A0-a** (identity) | the three re-runs against `~/parflow-runs/w4b1d/V2b_<level>/coupled.npz` | every series (`times`, `V_seg`, `exchange_wet`, `network_inflow`, `return_seg`, `spill`, `fb_*`) equal to the bit, the ledgers equal; FAIL = **stop** (the registered path has drifted) *(the explicit field contract, the schema keys and the excluded runtime metadata in §8-4)* |
| **A0-b** (the archive's identity) | per retained record k and segment: `capture_diag_m3`[k] = `pending_delivered_m3`[k + 1] | ≤ 1e-12 m³ on every chunk; the last chunk's capture = the ledger's pending *(read BEFORE A1; FAIL = stop — §8-4)* |
| **A1-a** (construction) | the self-ablations `HL1_SL1_lag` and `HL4_SL4_lag` against their coupled runs | the delivered inflow series equal to the bit; E_s within 2 % of the coupled run's (prediction: the loop's fixed point without the host moves it at the tolerance level); a miss above 2 % = **stop and diagnose** before A1-b is read *(the measured discrepancy is the numerical floor ε of §8-5)* |
| **A1-b** (the books) | every ablation | the network ledger's residual ≤ 1e-9 m³; Σ delivered = Σ_k C_k − tail(lag) to 1e-9 m³ (equal total admission); 0 negative inflows *(amended: |residual| ≤ 1e-9 m³, missing or non-finite = FAIL; the clause is CONSERVATION of the prescribed capture — Σ delivered + pending_end = Σ_k C_k — not "equal total admission", which the handoffs do NOT share by the stopping time; the phase books of §8-3)* |
| **A1-c** (the decision reading, L4 history) | d1(lag), d2(lag), d1(same), d2(same); Δ_H at S = L4 under lag | see below *(amended: read with the margins and the inconclusive conditions of §8-5; outcome 2 renamed, §8-1)* |

**The decision reading of A** (precedence as listed; read after A1-a and A1-b pass):

1. **"delivery timing"** ⇔ under the lag handoff d1 ≥ 0.5 d1_c AND d2 ≥ 0.5 d2_c AND finer = larger (the coupled
   direction), AND under the same handoff d1 ≤ 0.25 d1_c AND d2 ≤ 0.25 d2_c. → stages B and C.
2. **"throughput"** *(renamed 2026-10-02: **"history dependence; small direct handoff effect on these prescribed histories"** — §8-1)* ⇔ under BOTH handoffs d1 ≤ 0.25 d1_c AND d2 ≤ 0.25 d2_c, AND the history effect at S = L4 under
   lag |Δ_H| ≥ 0.5 × 21.517 L = 10.76 L in the coupled direction (the L4 history gives the larger exchange). → the
   one-chunk lag is rejected as the storm drift's mechanism; B and C are not built; the record names the capture
   law's chunk dependence as the candidate, with the per-phase books. *(Amended wording: this isolated test does not
   justify building M20; the lag is NOT shown irrelevant in the coupled system — a feedback-mediated timing effect
   through the capture cap and the host pressures is not excluded by prescribing them; the capture law remains a
   candidate, not an identified cause; the attribution between C and Ψ from the crossed cases — §8-1.)*
3. **"other"** ⇔ neither (e.g. a drift under both handoffs with the history fixed — the sub-models' or the network's
   own chunking; or a history effect without the throughput proportion). → reported; B and C not run; a follow-up
   is Arik's call.

Registered prediction (made before the run, from the 6.4 % proportion of §0): **reading 2, "throughput"** *(under its amended name; the prediction stands)*. A
"delivery timing" reading would be the surprise that justifies M20. Reported beside the rule: the throughput ratio
E_s / capture per ablation (prediction: 0.063–0.065 at every schedule under the L4 history), the overflow's
segments, the midpoint-Ψ sensitivity (prediction: E_s within 1 % of the mean-Ψ run).

**Gates of B (if built):** every case of §2.5 asserted exactly as written (tolerances 1e-12 m³ unless stated); the
existing suites unchanged with M20 off. A failing case = **stop** (the law as written is wrong; it is not retuned in
this package).

**Gates of C (if run):**

| gate | PASS / reading |
|---|---|
| **CC-0** (construction) | the three runs complete; `resid_over_rain` ≤ 1e-3 and `ledger_gap_m3` ≤ 1e-3 (RB_LIMITS); 0 negative captures; pending = 0 at every chunk end; the capture residual converged on every unflagged chunk; the flagged and reconciled counts reported *(amended: absolute values; missing or non-finite = FAIL; the two-sided reconciliation's gap `reconcile_gap_m3` counted in `ledger_gap_m3`, its signed and absolute totals reported — §8-2, §8-6)* |
| **CC-1** (the prediction) | the storm wet exchange's d1 ≤ 0.5 d1_c and d2 ≤ 0.5 d2_c; the C1″ rule on the storm set (tol_sci 2.1 L) reported held / not held — a reading, not a validation claim |
| **CC-2** (regression) | the recession set's three passing C1″ quantities (exchange_wet_rec, dS_network, pending — the last now 0 by construction, reported) still pass; R-B's stability reading at L1 holds (flip fraction ≤ 0.25, alternating amplitude ≤ 0.05 m³/d, 0 flagged in the recession). FAIL = M20 changes the recession: reported, M20 not adopted *(amended: the C1″ clause kept for comparability only — `dS_network` is the whole-run inventory and `pending` = 0 is structural; the recession's OWN drawdown, the phase balances and the SAME-LEVEL change from A0 with the baseline-change criterion of §8-6 added as the clause that defines "the recession moved")* |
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
3. A0 (≈ 4 min in three lanes); A0-a read: FAIL = stop; A0-b read: FAIL = stop (§8-4). 4. A1 (15 runs ≈ 30 min in four lanes, §8-5's conditional runs after); A1-a read: a miss = stop and
diagnose (one fix-and-re-run allowed for a construction error of the mode, logged in §7; a miss that is the
mode's genuine behaviour stands). 5. A1-b, then the decision reading. 6. Only on "delivery timing": M20 with the
tests (v)–(xii) — a failing case = stop; then C (≈ 10 min *→ ≈ 15 min with the two-sided pass, §8-2*); CC-0 FAIL = stop. 7. The record, the plan's §12 row, the
memory. Every gate's miss is recorded as a miss; no target, tolerance or physical setting is changed by this package.

## 6. Out of scope, stated

The capture law's chunk dependence itself (the candidate on reading 2 — a separate registration); the host geometry
and the receiving boundary (W4b-1f); the clay's first-wetting chatter (W4b-1d-tol's candidates); the loam sign
diagnosis and any validation claim; the recession ×0.1 host tolerance; a production adoption of M20 (C is a
confirmation, adoption is a later call); R-E, C1″ and T1 keep their failures.

## 7. Deviations (logged as they happen, before the affected gate is evaluated)

**Deviation 1 (2026-10-02, found while building, before A0 ran; affects A0-a).** The W4b-1d L1 and L2 archives lack the
host ledger's `dump_retries` and the archive's `dump_near_misses` (verified: L1 / L2 host ledgers 19 keys, L4 20; the
npz 48 / 48 / 49 keys): the dump near-miss retry was added by `1109ed6` after the L1 / L2 runs and before the L4 run
(the L4 archive's one near-miss at chunk 192, `c0192a0`). §8-4's contract does not name them. Read as: on L4 both
are compared exactly; on L1 / L2 the re-run must carry them at their no-event values (`dump_retries` = 0,
`dump_near_misses` = []) — a near-miss on the re-run would change the path and FAILS; any other host-ledger key the
reference lacks FAILS. Nothing else in the contract changes.

**Deviation 2 (2026-10-02, while building, before any run; affects A1-c and the attribution).** §8-5 leaves four details
of the reading undefined; fixed here before the runs. (a) A clause comparing two runs carries the LARGER of their ε
(each run's ε = the floor, raised by its own δ_flag). (b) "Finer = larger" under lag is the pair of signed clauses
E(L2) − E(L1) ≥ 0 and E(L4) − E(L2) ≥ 0 on the L4 history, read with the margin like any "≥" clause. (c) The
registered reading is §8-5 as written — ANY clause within ε of its threshold makes the reading "inconclusive"; beside
it the record reports the DETERMINATIVE reading (three-valued: a clause within ε is undecided, an outcome is undecided
only where its own clauses leave it so, inconclusive only where the precedence cannot be decided) — reported, not
substituted. A clause of an outcome that fails on another clause (e.g. the direction of a lag drift far below
0.5 d_c) can make the registered reading inconclusive where the determinative one is decided; both are reported.
(d) The attribution's labels are read with the same margins; a deciding clause within ε → "inconclusive". (e) The
midpoint decision set of §8-5: the S = L4 runs are the self path, whose Ψ is the records' own under either
representation — bit-identical by construction, not re-run; `HL4_SL1_lag`'s midpoint run is the registered
`HL4_SL1_lag_mid`.

**Deviation 3 (2026-10-02, while building; affects the readings, not a threshold).** Every phase volume from a rate
series (the wet / dry / accepted exchange, the return) is rate × diff(times) on both sides — the reader of
`run_coupled`'s `exchange_wet_storm_m3` that produced §0's 65.239 / 78.383 / 86.756 L, reproduced by the evaluator
from the W4b-1d archives (`facts_W4b1d`). The schedules themselves are the archived dt (§8-4); diff(times) differs from
them by ≤ 5.33e-17 d, i.e. ≤ 1e-16 m³ on these volumes.

**Deviation 4 (2026-10-03, found while A1 ran, BEFORE A1-b was evaluated; affects A1-b's residual clause).** The network
solver closes each backward-Euler substep to its Newton tolerance (`rtol` 1e-12 × max(V_max, dt·|S|) per segment) and
its clips at 0 and V_max, so its ledger residual accumulates over the run. Measured on the REGISTERED coupled runs (A0,
`~/parflow-runs/w4b1e/V2b_<level>`: Σ network_inflow − dS_network − Q_outlet − return − exchange from the coupler
ledger): **6.546e-10 / 1.508e-9 / 3.044e-9 m³** at L1 / L2 / L4 (0.6 / 1.2 / 2.2e-9 of the delivered volume). A1-b's
"|residual| ≤ 1e-9 m³" was registered without this measurement and lies below the registered path's own closure at
L2 and L4. Seen before this note: one ablation's value (`HL1_SL1_lag`, 4.933e-10 m³). Treatment, fixed now: (a) the
clause is evaluated AS REGISTERED; a miss is recorded as a miss; (b) beside every run's residual the record reports the
registered path's closure on the SAME schedule (A0 at S), and labels a residual ≤ 2 × that value "the solver's closure,
as on the registered path" and a larger one "unexplained — diagnose"; (c) A1-b's other clauses (the conservation of
the prescribed capture, the phase identities, no negative inflow, the representation checks) are exact accounting of
M21's own handoff and keep their registered tolerances; (d) the decision reading is read only if A1-a passes and
every A1-b miss is a residual-clause miss labelled "the solver's closure"; it is then reported LABELLED "A1-b missed on
the network-closure clause at the solver's tolerance". Any other A1-b miss: the decision reading is not read (stop
and diagnose). No threshold is changed.

**Note on deviation 4 (2026-10-03, the Codex review of stage A, finding 4).** Deviation 4 was written after the A1 runs
had begun, while they ran, and before A1-b was evaluated. What had been seen was disclosed. It was committed with the
landing (`7ee0b6e`), not before the evaluation, so the order rests on the session's account. It is a transparent
EXPLORATORY allowance, not an untouched prospective gate. A1-b stays FAIL as registered.

The label "the solver's closure, as on the registered path" is a comparison rule. The residuals are consistent in
scale with the baseline numerical closure (each miss ≤ 1.67 × it). It does not show that the Newton tolerance causes
them: the solver also clips at 0 and V_max and handles active sets. No native tolerance campaign is warranted for a
discrepancy of ≤ 4.59 µL.

**Deviation 5 (2026-10-03, after the landing, the Codex review of stage A, finding 2; no gate affected).** A reading is
added: the storm partition of A0's coupled runs, written to a new file `W4b1e_partition.json` by
`w4b1e_timing.py --gates partition`. It reports:
- the gross capture;
- the overflow returned to the host;
- captured − returned;
- the inventory and pending at rain-off;
- the net wall exchange;
- the spill;
- the storm balance residual;
- the whole-run ledger.

It is post hoc and internal: a diagnostic, not an outcome metric and not a gate. `W4b1e_gates.json` is unchanged.

**Build notes (not deviations).** `w4b_ladder.coupler_for` is `run_coupled`'s Coupler construction extracted unchanged
so M21 cannot drift from it (A0-a's bit identity is the check; the existing suites are unchanged: network 176 passed
+ 3 skipped + 2 xfailed, cases 207). Under `feedback host=False` the coupled loop archives no `capture_diag_m3` (its
host step runs after the loop): the mock tests read the exact per-segment captures from the chunk-start checkpoints'
`removed_prev`; the registered A0 runs use host=True, where the archived capture is the booked pending (asserted
bit-equal on the mock).

## 8. Amendments before the build (the Codex review of the registration, 2026-10-02)

Codex reviewed commit `a7d9b80` (`validation/sanity/W4b-1e_prereg_critical_review__2026-10-02.md`, untracked, Codex's
file): six findings, disposition "retain the staged diagnostic, amend the registration before execution; M20 deferred
until its conservation contract is repaired". Every number of the review was reproduced here from
`~/parflow-runs/w4b1d/V2b_<level>/coupled.npz` and on the network solver (the integration record
`validation/sanity/W4b-1e_prereg_review_integration__2026-10-02.md`). Nothing has been built or run. The amendments
below REPLACE the marked clauses; the registered prediction, the gates' thresholds and the physical settings are
unchanged. These are amendments of a registration before its build, not §7 deviations (nothing was run).

### 8-1 (finding 1, HIGH) — the history is joint; outcome 2 renamed; the crossed-history cases added

- **The history is (C, Ψ) jointly** (§2.1): Δ_H = E(C_L4, Ψ_L4) − E(C_L1, Ψ_L1) is a joint effect of the capture
  history and the pressure history. The near-constant E / capture ratio motivates the hypothesis; it does not
  resolve the confounding, and the decision rule does not require the ratio prediction to hold (it stays a reported
  prediction, §3 — a decision clause on the proportion that motivated the hypothesis would be circular).
- **Two crossed-history cases added to A1** at the schedule S = L4 under the lag handoff: `CL1_PL4_SL4_lag` (the L1
  run's capture, the L4 run's Ψ) and `CL4_PL1_SL4_lag` (the L4 run's capture, the L1 run's Ψ) — with `HL1_SL4_lag`
  and `HL4_SL4_lag` a 2 × 2. **Reported attribution** (no gate): the capture effect Δ_C = E(C_L4, Ψ_L4) − E(C_L1, Ψ_L4),
  the pressure effect Δ_Ψ = E(C_L4, Ψ_L4) − E(C_L4, Ψ_L1), the interaction I = E(4,4) − E(1,4) − E(4,1) + E(1,1); the
  label "capture-history dominated" ⇔ |Δ_C| ≥ 0.5 |Δ_H| and |Δ_Ψ| ≤ 0.25 |Δ_H|, "pressure-history dominated" ⇔ the
  converse, "mixed" otherwise (read with the floor ε of §8-5). No ParFlow beyond A0; ≈ 2 × 10 min of sub-models.
- **Outcome 2 renamed** "history dependence; small direct handoff effect on these prescribed histories" (its clauses
  unchanged). **Its consequence reworded:** this isolated test does not justify building M20; it does NOT show the
  lag irrelevant in the coupled system — holding C and Ψ fixed removes the feedback paths (the network's volume sets
  the drain cap and so the capture; the wall exchange moves the host pressures) through which the lag could change
  those histories, so a feedback-mediated timing effect is not excluded by stage A under any reading; the capture
  law remains a candidate, not an identified cause. Outcome 1 ("delivery timing") is positive evidence FOR the
  coupled confirmation, not its proof. The record carries this limitation verbatim.
- The registered prediction (outcome 2) stands under the new name.

### 8-2 (finding 2, HIGH) — M20's reconciliation made two-sided; the 1 mL gap booked, not assumed away

- **The defect, reproduced on `NetworkSolver`** (one blocked segment, V_max 7 L, 20 sub-steps): the provisional
  capture C = 10 L gives V_end = 7.000 L and the overflow O = 3.000 L (the room V_max − V_end + C − O = 7.000 L — the
  formula is right); the host accepts D = 3.5 L; the network-only re-solve stores 3.500 L with overflow 0; the
  host's inventory change is −3.5 + 3.0 = −0.5 L (it had received the provisional return) — the combined spurious
  gain is **3.000 L**. `_host_step` applies the provisional solve's overflow (`extra[tgt]`) and exchange (`src`) to
  the host before the read-back, so a network-only re-solve books different interface transfers on the two sides:
  (E_old − E_new) + (O_old − O_new), even with exactly D delivered. The registered sentence "no provisionally
  credited water escapes" was false for the one-sided re-solve.
- **The two-sided reconciliation pass (replaces §2.4's "Reconciliation").** After the interface loop (converged or
  not), with D the host's actual removal per segment and C the capture the booked solve received: if
  max_seg |D − C| ≤ 1e-12 m³ the booked state stands (exact: the host received the booked solve's own O and E).
  Otherwise ONE pass: the sub-models restored to their chunk-start states, the network re-solved with inflow D / dt,
  the host restored to its chunk-start snapshot and re-run with the drain request D / (n_cells · area · dt) per cell
  (the cap NOT re-applied), the re-solve's overflow O′ and accepted exchange E′ as its return and sources. The pass
  is **consistent** iff the host's removal D′ equals D within 1e-9 m³ per segment (ParFlow's sink is unconditional —
  `removed = max(−top, 0) · dt · area` — so D′ = D unless the drain policy trips; the mock removes min(request, pond),
  the pond unchanged from the snapshot); then the booked state is the pass's (both sides received the same O′, E′, D;
  the pass's Ψ′ vs the loop's Ψ_in is reported — a tolerance-level inconsistency of the same kind as the registered
  rule's Psi_out − Psi_in ≤ tol_p). If inconsistent, the chunk is **halved** (the existing ladder, `max_halvings` 2);
  at the halving limit it is accepted **FLAGGED** with the two-sided gap booked as the ledger term `reconcile_gap_m3`
  = Σ_seg (D_host − D_net) + (E_host − E_net) + (O_host − O_net) (the volumes the host's booked run removed / received
  minus those the booked network solve booked), carried in the ledger identity and in `ledger_gap_m3`, signed and
  absolute totals reported, counted in CC-0 against RB_LIMITS. No one-sided re-solve is claimed conservative.
- **The converged branch's tolerance gap** (|D − C| ≤ 1 mL per segment, up to 19 mL per chunk, 18.943 L over 997
  chunks in the worst case — an allowance, not a prediction): removed by the same pass (the booked network solve
  receives D exactly whenever |D − C| > 1e-12 m³). The count of chunks that needed the pass and max |D − C| at
  convergence are reported.
- **B6 extended** (joint assertions on the HOST's and the network's meters — the host's `removed`, `inflow`, pond
  and storage change, the network's inflow, storage, overflow, exchange — to 1e-12 m³):
  B6a the review's case verbatim (V_max 7 L, empty, blocked, pond ≥ 10 L, the first iterate's C = 10 L, the mock
  accepting half → the booked state: D = 3.5 L, V_end 3.5 L, overflow 0, return 0, combined inventory change 0);
  B6b availability-limited exchange (an empty vessel, 1 L in, 2 L of wall loss requested → the solver accepts 1 L
  (`E = min(E, V_n / dt + I)`, reproduced: 1.0000 L accepted, V_end 0); after a reduced acceptance the host's source
  is the RE-SOLVE's accepted exchange); B6c a restart with nonzero pending (§8-3).
- Cost: one extra host run per chunk that needs the pass — C ≈ 15 min instead of 10.

### 8-3 (finding 3, MEDIUM) — the phase books; "equal total admission" withdrawn; the restart's P0

- **Reproduced** (`network_inflow` = the delivered volume per chunk; the capture of chunk k = the delivery of chunk
  k + 1; the last chunk's = the ledger's `pending`; storm = t_end ≤ 0.6 + 1e-9): delivered during the storm
  1011.819 / 1218.629 / 1372.536 L (the §0 row reproduces), **captured during the storm 1015.148 / 1220.939 /
  1373.118 L, pending at rain-off 3.329 / 2.310 / 0.582 L**, at 0.9 d 0.103 / 0.051 / 0.024 L; the recession
  delivered 10.748 / 8.452 / 4.554 L, captured 7.521 / 6.193 / 3.996 L. The identity delivered = captured +
  pending_start − pending_end holds to < 1e-6 L in both phases on every level. **§0's "storm capture + spill" row
  added the DELIVERED input to the spill** (2481.9 / 2499.1 / 2512.7 L); captured + spill is **2485.201 / 2501.446 /
  2513.295 L** (within 1.1 %) — the qualitative observation stands, the table is corrected in place.
- **The phase books per ablation (§2.3):** for the storm and the recession: capture, delivery, pending at the start
  and the end, the storage change, the wet exchange, the overflow (return), the outlet, the spill (0 — no host), with
  delivered = captured + pending_start − pending_end asserted to 1e-9 m³. **The handoffs do NOT share the storm
  admission:** the lag handoff moves the rain-off pending across the boundary (3.329 L at L1 in the coupled run,
  ≈ 0.3 % of the storm capture); its exchange-equivalent at the throughput ratio (≈ 0.21 L at 6.4 %) is reported
  beside d1 / d2 as a reading, not subtracted. Both handoffs share the continuation to 0.9 d under the same Ψ
  forcing (the 0.3 d recession is the common window); the only admission difference at 0.9 d is the lag's final
  tail (≤ 0.103 L in the coupled runs). No further terminal window is added, because no claim of equal total
  admission is made: **A1-b's clause is conservation of the prescribed capture** — Σ delivered + pending_end =
  Σ_k C_k (lag) and Σ delivered = Σ_k C_k (same), each to 1e-9 m³ — not equal admission.
- **M20 on a restart with pending P0** (a replay or a checkpoint resume): the first chunk's solve receives
  (P0 + C) / dt; the balance V_end = V_0 + P0 + C − O + (Q_in − Q_out − E) · dt gives room = V_max − V_end + C − O =
  V_max − V_0 − P0 − (Q_in − Q_out − E) · dt (the pending occupies room before the capture; the formula's form is
  unchanged because V_end contains P0); the ledger carries `pending0` = P0 and the identity rain + pending0 = … ;
  B8 under M20: Σ delivered = Σ captured + pending0; the lag rule: Σ delivered = Σ captured + pending0 − pending_end.
  B6c asserts the restart case (P0 > 0, one chunk): delivered = P0 + D, the room reduced by P0, the books closed.

### 8-4 (finding 4, MEDIUM) — the identity contract made explicit; the schedules from the archived dt; the boundary

- **A0-a's contract.** The W4b-1d coupler ledgers lack `pending0`, `runoff0`, `subsurf0` and `ledger_version`
  (verified on all three archives); the host ledger carries `wall_s`. Exact equality (difference 0.0, no tolerance)
  is required on the explicit set: the coupler ledger's `rain, dS_host, dS_pond, dS_network, V_end, V0, runoff_out,
  subsurf_out, Q_outlet, pending, exchange, spill, return, over_pond_on_trip, rejected, trips_accepted, t_end,
  exchange_proposed, exchange_accepted, exchange_gap, exchange_gap_after, exchange_wet, exchange_dry, far_field,
  feedback_flagged, feedback_halvings, feedback_host_restores, feedback_iters_total, resid`; the host ledger's every
  key but `wall_s` (reported, not compared); the archive's every array key (`times, pond_sump, network_full, runoff_rate,
  outlet_rate, outlet_vol, exchange_rate, exchange_wet, exchange_dry, far_rate, exchange_gap, network_inflow, spill,
  V_seg, return_seg, seg_closure, seg_dS_sub, seg_dry, seg_far, seg_head, seg_psi_far, seg_psi_far_dry, seg_s_sum,
  seg_u_sum, seg_wet, seg_wet_frac, picard_iters, picard_change, picard_shift, fb_iters, fb_resid, fb_flag,
  fb_halvings, fb_omega, fb_shift, fb_host_restores, lane_gap, lane_all, press, satur, pond` — the archive has no
  `return_rate`); the JSON fields `rows`, `attempts`, `rejected_rows`, `rejected_reasons`, `feedback_log`,
  `dump_near_misses` (L4) parsed and compared on the W4b-1d keys (`rows`' 32 keys, `source_file` a basename such
  as `src0008r4.pfb`); the keys the host adds since W4b-1d (`name`, `native`, `tol_used` — M19, schema 3) required
  PRESENT on the re-run and reported, not compared. **Required on the re-run** (a separately validated schema migration, not an intersection): `pending0 =
  0.0, runoff0 = 0.0, subsurf0 = 0.0, ledger_version = 2`. A missing expected field on either side = FAIL; the
  comparison never reduces silently to the keys both sides have.
- **A1's schedules** are the archived retained `dt` sequence (the host `rows`' `dt`, = the retained records' dt),
  NOT `diff(times)`: `diff(times)` differs from the archived dt on 250 / 252, 497 / 499 and 995 / 997 chunks by up
  to 5.33e-17 / 4.51e-17 / 3.49e-17 d (reproduced). The sequence is validated against the clock: Σ dt within 1e-9 d
  of t_end, every cumulative sum within 1e-9 d of `times`.
- **The self-history path is separate from the overlap remapping.** For H = S the per-segment inflow per chunk is
  the retained record's own `inflow` (lag) or its `capture_diag_m3` / dt (same) — no overlap arithmetic ((C / dt) ·
  overlap does not reproduce C to the bit); A1-a's bit-equality is asked of this path only. For H ≠ S the overlap
  integration carries a **registered tolerance**: |Σ_spans C − Σ_k C_k| ≤ 1e-12 m³ per segment over the run, every
  span's C ≥ 0, every target chunk's Ψ within the min / max of the Ψ_k it averages.
- **The rain-off boundary** is the existing convention `t_end ≤ 0.6 + 1e-9` (`w4b_ladder.py`): L1's archived
  boundary is 0.6000000000000008 and a literal `t ≤ 0.6` drops one storm chunk (its wet exchange −0.02097 L,
  reproduced). Every phase quantity here uses it.
- **A0-b is read before A1, FAIL = stop** (§5 amended).

### 8-5 (finding 5, MEDIUM) — the numerical floor, the margins and the inconclusive outcome

- **The floor ε** = max over the two self-ablations of |E_s(self) − E_s(coupled)| (A1-a's measured discrepancy; its
  2 % allowance is 1.31 / 1.74 L at L1 / L4 against A1-c's finest-difference threshold 0.25 d2_c = 2.093 L — not
  negligible). Every A1-c clause is read with its margin: a "≥ x" clause holds iff d − ε ≥ x, a "≤ y" clause iff
  d + ε ≤ y; **a clause whose value lies within ε of its threshold makes the reading "inconclusive"**, which takes
  precedence over the three outcomes. Every clause's value, threshold and margin is reported, not only the label.
- **Flags.** An ablation with ≥ 1 flagged chunk in its storm set gets a companion run with `max_iter` 16 (the
  tolerance unchanged); δ_flag = |E_s(16) − E_s(8)| raises that ablation's ε to max(ε, δ_flag). The flagged counts per
  ablation are reported.
- **The representation sensitivity** δ_mid = |E_s(`HL4_SL1_lag_mid`) − E_s(`HL4_SL1_lag`)|: if δ_mid ≤ ε it is
  reported; if δ_mid > ε the six decision runs (H = L4, S ∈ {L1, L2, L4}, both handoffs) are re-run under the
  midpoint Ψ (≈ 25 min, four lanes) and the reading must agree under both representations, else "inconclusive".
- Across schedules the Ψ averaging, the capture rate's piecewise-constant representation, the network's `dt /
  substeps`, the radial model's chunk-relative step cap and the stopping path all change: the schedule drift is
  not exclusively a lag effect, and the record says so; the lag / same pair at a fixed schedule is the direct
  handoff comparison. A1-b's conservation is not evidence of convergence.

### 8-6 (finding 6, MEDIUM) — the M20 contract details; the recession regression's own criterion

- **M20 is a joint timing-and-capacity-treatment intervention:** the registered cap uses the post-solve room plus the
  endpoint outlet rate; the §2.4 law uses the same-solve integrated balance (the axial passage and the wall loss /
  gain over the chunk). Stage C's reading is of both together; stage A is the isolated timing test.
- **B5 with the clamp:** D = min(P, max(V_max − V_0 + E_acc · dt, 0)) with E_acc the ACCEPTED (availability-limited)
  exchange and the integrated axial / outlet volumes, never endpoint rates; the added cases: a full vessel with net
  wall gain (D = 0, the gain overflows: O = −E_acc · dt) and an empty vessel with an availability-limited loss (B6b).
- **B7 per segment:** each segment's room, capture and balance asserted (the upstream's room includes its axial
  outflow, the downstream's excludes its axial inflow and includes the outlet passage), the total clause kept.
- **The capture residual's archive:** the interface vector's C components are archived in m³ with their own scale
  (`resid_units` per component "m" | "m3", `resid_raw` per component in its unit; `tol_C`), not through `raw = rvec ·
  tol_p` as a pressure (`_archive_iterate` today scales every component by tol_p and labels it `_m`).
- **Absolute values** in A1-b and CC-0 (|residual| ≤ …); missing or non-finite evidence = FAIL.
- **CC-2:** the C1″ clause is kept for comparability only (`dS_network` is the whole-run inventory; `pending` = 0 is
  structural; agreement across levels does not show agreement with the registered algorithm). Added: the recession's
  own drawdown V(rain-off) − V(0.9 d) per level (coupled 9.248 / 9.990 / 11.918 L), the phase balances (delivery /
  exchange / return / runoff / storage) per level, and the **same-level change from A0** with the criterion that
  defines "the recession moved": |ΔE_rec| ≤ 0.161 L (the coupled recession wet exchange's own L1 − L4 spread,
  4.235 − 4.074) AND |Δ drawdown| ≤ 2.670 L (the coupled drawdown's own spread, 11.918 − 9.248) per level; either
  exceeded = CC-2 FAIL (M20 not adopted by this package; adoption is a later call in any case, §6).

### 8-7 Pushback

None on the facts; every finding reproduced. One rationale kept: the throughput ratio stays a reported prediction and
not a decision clause (§8-1), because its constancy is the observation that produced the hypothesis under test.

### 8-8 The practical sequence (Codex's) adopted

1. These amendments committed before the build (this section). 2. A0, then A1 with the crossed cases, read as a
conditional direct timing test and a history-sensitivity test; every original validation failure preserved. 3. On
"capture-history dominated": a bounded drain / capacity diagnostic with common forcing (a separate registration); on
"delivery timing": M20's two-sided interface balance built and tested (B incl. B6a–c) before C; mixed: the mechanisms
kept separate. 4. No clay ladder and no wall-physics change is a prerequisite for stage A.
