# W1 — represented feature network module (`network/pids_network`) — RECORD (2026-09-23)

**Plan:** `docs/plans/2026-09-23-represented-network-plan.md` rev. 3, §3.2 (network), §3.4 (sump rules),
§6 W1, §5 V1a–V1c. **Built on:** the Mac (`uv` venv, Python 3.12, numpy/scipy/pytest; no ParFlow).
**Status:** analytic gates GREEN; **V1a PASS, V1b PASS, V1c 3 of 4 rungs PASS** (§6, evaluated 2026-09-23 on the natively regenerated series) — they read the W0 series that
only the WSL box can archive, and skip until then. Nothing coupled has run.

## 1. What was built (engine-agnostic Python; plan §2.4)

| Module | Content | Tests |
|---|---|---|
| `geometry.py` | `Segment` (channel prism / tunnel cylinder): V ↔ h, V_max = n_f·A_plan·D, upwind wetted area w·min(d, D) and its slope; `channel_chain` | 5 |
| `graph.py` | `Network`: links with `Q_ij = K_f·A_w(h_up)·(h_i−h_j)/L_ij` (upwind area of the higher head, that segment's K_f), outlets, per-segment rates, analytic Jacobian dQ/dh | 9 (incl. finite-difference Jacobian check) |
| `outlets.py` | `FreeOutfall(z_out, L_end, K=None)`: `Q = K·A_w(h)·(h−z_out)⁺/L_end` (K defaults to the fill; a soil K makes it a plug); `Blocked` | in graph tests |
| `solver.py` | backward Euler, Newton on V with backtracking, active set for FULL segments (V pinned at V_max, excess booked as overflow = the §3.4 return) and DRY segments (V ≥ 0); external wall-exchange rate capped at availability; `run()` with fixed sub-steps; `Result` | 12 |
| `ledger.py` | in = ΔS + outlets + overflow + exchange + residual | 2 |
| `sump.py` | rev. 3 R3-2 rules as pure functions: `drain_rate = pond/Δt + Q̂_in` (inflow term dropped after a dry-out; never negative), `max_chunk_length = 0.3·d_s/q_in,max`, `capture`, `return_rate` | 6 |
| `reference.py` | V1 harness: builds a chain + outfall from an archived run's metadata, forces it with the run's `intake_cum`, compares CQ with the banked meter | 3 synthetic + 3 rungs (skipped) |

## 2. Analytic gates (all PASS; `network/tests/`)

- **Conservation:** two-segment equalisation conserves total volume to 1e-12; every run's ledger
  residual < 1e-9 (relative), including capped and exchange-limited cases.
- **Drain-down to an outfall at bed level:** `1/d = 1/d₀ + K t/(n_f L²)` reproduced to 2e-3 at
  dt = 1e-5 d (≈ τ/185); BE is monotone and stable at dt = 0.05 d (≈ 27 τ).
- **Equalisation rate:** linearised exponential `2 K d̄/(n_f L²)` reproduced within 2 %.
- **Steady states:** single segment `d = √(I L_end/(K w))` (1e-3); flat six-segment chain satisfies
  the discrete Dupuit identity `K w d_i (h_i − h_{i+1})/L = I` on every link (2e-3).
- **Capping:** inflow beyond outfall capacity → V = V_max, overflow = I − Q_out(full); blocked
  outlet → stores exactly its air volume then overflows (E1 storage rule).
- **Wall exchange:** booked as prescribed while water is available; capped at what the segment
  holds + receives (a sink cannot create negative storage), ledger closed either way.
- **Binary connectivity (fo9 analog):** a saturated clay plug (K_s = 0.148) cuts delivery to
  < 0.1× the open toe; at the plug's antecedent k_r (≈ 0.025 at ψ ≈ −0.5 m) to < 0.005×. The
  banked 0.002× therefore needs the plug's UNSATURATED conductance — that is W2's leg. **Registered
  expectation: V1b as specified in §5 (< 0.05× with a saturated plug) may FAIL on that basis; the
  right fix is the k_r-weighted plug from W2, not a tuned K.**
- **Conveyance regime (A2 analog):** delivery increases monotonically over K_f ∈ {8.64, 86.4, 864, 8640}.

Solver behaviour on the analytic drain-down: Newton 3 iterations per step (max 3), no
backtracking, drain-down error 1.1e-3 at dt = 1e-5 d, ledger 2.5e-16. The dense Jacobian is fine for the ladder's chains (≤ 30 segments); the
acre-scale network (~3,400 segments) needs the sparse assembly (registered W3/W5 item, not built).

## 3. V1 modeling choices, declared before the series exist (`reference.py` docstring)

1. One channel segment per trench row (length DY, width = `eff_width`, depth = feat_box z-extent);
   bed = terrain-following surface − D along the valley line; toe-drop row lowered by `toe_drop`.
2. Drainable porosity `n_f = feat_porosity·(1 − S_vessel(t=0))` — the run's own antecedent.
3. Forcing = the run's `intake_cum` (vessel rise + metered delivery) differentiated on the frame axis,
   spread uniformly per unit length. Sensitivity registered: proportional-to-row-rain weighting.
4. fo6/fo7: `FreeOutfall` over the dropped row (z_out = its bed, L_end = DY, K = K_f).
   fo9: the dropped row is soil → plug with K = K_s,soil (see §2 on k_r).
5. A2/B′ pad: chain through the berm row; outfall = pad daylight, z_out = mean pad surface elevation,
   L_end = DY, K = K_f (the A0 record: the pad-reach head pins at its daylight elevation).
   Amputated (sb3) runs end in soil before the berm → soil plug.

Tolerances as committed in the plan: V1a ±10 % on CQ/S_drain (12.64), V1b < 0.05×, V1c monotone and
each ±10 %.

## 4. What is NOT done / open

- V1a–V1c await `validation/sanity/reference_series/` (W0 on the WSL box; handoff in
  `scratch/NEXT-SESSION-PROMPT.md`). Run: `cd network && ../.venv/bin/python -m pytest -q -rs`.
- Sparse Jacobian for acre-scale graphs; tunnels are geometrically supported (constant cross-section)
  but no tunnel test beyond geometry — W5's business once V4 exists.
- Sump rules are pure functions; their round-trip with a host is W3.

## 5. How to run

```
cd technologies/infiltration-runoff-model
uv venv --python 3.12 .venv && uv pip install --python .venv/bin/python numpy scipy pytest
cd network && ../.venv/bin/python -m pytest -q -rs
```

## 6. V1 rungs, evaluated blind on the archived series (2026-09-23; `tests/test_v1_rungs.py`)

The series come from `validation/sanity/reference_series/` (W0 record); the closures are the ones
declared in §3 before any series existed; nothing was tuned.

| Rung | Model | Banked | Tolerance | Status |
|---|---|---|---|---|
| V1a fo7: CQ / S_drain, dead-flat channel, open toe | 13.40 (CQ 1.538 m³) | 12.64 (1.451 m³) | ± 10 % | **PASS (+6.0 %)** |
| (fo6, 2 % grade, open toe — not a rung, reported) | 25.49 (2.907 m³) | 24.88 (2.837 m³) | — | +2.5 % |
| V1b fo9 / fo6 (one clay row before the drop) | 0.0095 | 0.0022 | < 0.05 | **PASS**; the saturated plug over-delivers the fo9 CQ 4× (0.0275 vs 0.0063 m³), the k_r effect §2 predicted (W2's leg) |
| V1c A2 ladder, K_f = 86.4 / 864 / 8640 | 0.2065 / 1.671 / 3.098 m³ | 0.208 / 1.654 / 3.087 | each ± 10 %, monotone | **PASS (−0.8 / +1.0 / +0.4 %)** |
| V1c A2 ladder, K_f = 8.64 | 0.0303 m³ | 0.0386 | ± 10 % | **FAIL (−21 %)**; the segment overflows 0.033 m³ — at the weakest fill the delivery is limited by the resistance of the 0.6 m pad reach the lumped outfall (z_out = mean pad surface, L_end = DY) does not carry |

Ledger residuals 1e-9 to 1e-13. Vessel-series RMS 0.02–0.07 m³ (not gated; the declared drainable
porosity n_f = φ_f(1 − S₀) gives V_max 0.105 vs the θ-measured 0.115 m³ on fo7 and 0.210 vs 0.230 on
A2, i.e. 8–9 % under — a candidate cause of the +6 % on V1a as well as the fill-time mismatch).

Registered next step (not applied): extend the chain through the pad rows with a distributed
daylight (seepage) outlet per pad segment — the same construction V5 needs — and re-evaluate V1c's
weakest rung; if the 8–9 % storage bias matters, measure n_f from the series' own vessel rise (the
records' rule) instead of the antecedent-saturation closure. Both changes are closure refinements to
be pre-registered before running; the ±10 % tolerances stay.
