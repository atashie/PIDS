# A2 conveyance battery — BINDING RECORD (2026-07-05)

**Registration:** A0 doc §11 re-registration (+ the pre-run sb3 correction, commit `456da21`).
**Evidence:** 11 valid runs (4 banked b-series + 7 battery, gapr rerun at the registered SUBSTEPS-20
lever), all **81/81 frames**, construction `_pad_ps0.1 sb1 sd0.6` at 48×24×16.
**Verdict: G-metered-outlet PASS · G-reachability PASS (7.20×) · G-regime PASS (81× dynamic range)
· sb3 negative control AS REGISTERED · G-BC: PASS on the arbitrary choice (gap mirror, 0.00 pp) but
FAIL AS REGISTERED on the outlet variants (18–42 pp) → the registered kill criterion (ii) formally
triggers → ESCALATED TO ARIK with the physical attribution below.**

## 1. The table (CQ = ParFlow-native vely plane flux; S_drain = 0.230 m³ θ-measured)

| run | CQ [m³] | CQ/S_drain | Q_gap [m³] | books v2 end/drift | meter | lane (signed) |
|---|---|---|---|---|---|---|
| base | — | — | 3.708 | PASS 0.98 %/0.002 % | n/a | −0.27 % |
| ks8.64 | 0.038 | 0.17 | 3.457 | PASS 0.31/0.000 | PASS | −0.31 |
| ks86.4 | 0.208 | 0.90 | 3.301 | PASS 0.54/0.001 | PASS | −0.32 |
| **ks864 (ref)** | **1.654** | **7.20** | **1.850** | PASS 0.40/0.001 | PASS | −0.32 |
| ks8640 | 3.087 | 13.70 | 0.417 | PASS 0.38/0.002 | PASS | −0.37 |
| pl1.2 | 3.101 | 12.00 | 0.502 | PASS 0.37/0.003 | PASS | −0.78 |
| bs0.10 | 1.033 | 4.49 | 2.473 | PASS 0.44/0.002 | PASS | −0.37 |
| ps0.06 | 0.906 | 3.94 | 2.597 | PASS 0.40/0.002 | PASS | −0.37 |
| gapr (ss20 rerun) | 1.6544 | 7.20 | 1.850 | PASS 0.41/0.002 | PASS | −0.30 |
| sb3 (neg. control) | 0.0028 | 0.01 | 3.485 | PASS 0.13/0.007 | PASS | −0.28 |
| sd0.3 | 0.738 | 3.21 | 0.815 | PASS 0.03/0.005 | PASS | −0.78 |

## 2. Gates

- **G-metered-outlet: PASS.** Books v2 ≤ 0.98 % end + ≤ 0.007 % late drift on every valid run;
  G-meter (vely vs reconstruction vs vessel sub-budget) passes everywhere incl. the floor-mode
  low-CQ rungs; sampling self-checks ≤ 3 %.
- **G-reachability: PASS** at the 864 reference (7.20×; also 3.2–13.7× across every outlet variant
  and the short storm — the regime is robustly reachable in this construction).
- **G-regime: PASS.** CQ strictly increasing over {8.64, 86.4, 864, 8640} = {0.038, 0.208, 1.654,
  3.087} m³; range 89.1 pp of catchment rain (gate ≥ 5). At 8640 the trench intercepts ~89 % of the
  catchment stream (Q_gap 0.42 vs base 3.71). **Conveyance-limited behavior exists, is measurable,
  and spans the full deployment-relevant range — the complement of E1's storage-regime
  Ks-independence is established.**
- **sb3 negative control: AS REGISTERED.** Outlet amputated ⇒ CQ = 0.01× S_drain (≤ 0.1 gate);
  ΔQ_gap vs base = −0.223 m³ ≈ S_drain (0.230, −3 %) — with the outlet gone the feature reverts to
  the E1 storage rule Δ ≈ S_drain, a clean cross-archetype consistency check. Also falsifies any
  phantom-flux worry about the meter (it reads ~0 when there is nothing to convey).
- **G-BC:** two parts with opposite outcomes —
  - **Arbitrary-choice invariance: PASS.** The gap-side mirror (the one variant that is purely a
    modeling choice) reproduces the reference to **0.00 pp CQ / +0.01 pp Q_gap** (1.6544 vs 1.6543
    m³) — and it ran at SUBSTEPS 20 vs the reference's 5, so it doubles as an in-battery
    answer-invariance control for the solver lever.
  - **Outlet variants: FAIL AS REGISTERED** (tolerance 1 pp of catchment rain): pl1.2 +42.3 pp,
    bs0.10 −18.2 pp, ps0.06 −21.9 pp. The registered kill criterion (ii) ("BC-coupling
    irreducible → construction problem → escalate") formally triggers. **Escalation with
    attribution:** the sensitivity is quantitatively the OUTLET-CAPACITY control the archetype
    exists to measure, not a numerical-boundary artifact — CQ(ps0.06)/CQ(ref) = 0.548 ≈ the grade
    ratio 0.6; CQ(pl1.2)/CQ(ref) = 1.88 vs 2.5× daylight length (sublinear, supply competition);
    bs0.10 = 0.62 (a +1 cm crest against a few-cm driving head); every variant still reaches the
    regime (3.9–12×) and preserves the Ks-ordering. The DirEquil-era artifact signature (sign
    flips, discontinuity on construction detail) is absent.
- **Solver ledger:** PFMG + analytic Jac + tol 1e-6 throughout; SUBSTEPS 5 everywhere except gapr
  (stall pocket at 5 → completed at 20 = registered lever #1; the ss5 stalled npz is kept aside as
  `STALLED_ss5_*`); no SMG needed; ~4–8 min/run.

## 3. Metric clarity worth recording (for Phase B/C framing)

Total-runoff fraction is the WRONG conveyance observable, by design: with the outlet working, the
conveyed water still leaves the domain (rerouted, not retained) — frac(ks864) = 0.9030 vs frac(sb3,
amputated) = 0.9064 vs base 0.9501: the frac delta (~ −4.5 pp) is the STORAGE term in every case.
The conveyance signal lives in **Q_gap** (catchment-runoff arrest: −50 % at 864, −89 % at 8640) and
**CQ** (delivery to the outlet: 7.2× storage per storm at 864). These are the venture observables
("how much flow the feature intercepts and delivers safely"), per the archetype definition (A0 doc
§2/§3).

## 4. Decision point (Arik) — Phase A close-out

Registered-kill-criterion escalation + the phase gate coincide: Phase A (A0 + A2) evidence is
complete. Proposed disposition for sign-off (subject to a Codex pass on the reframing):
1. Accept G-BC as **split**: arbitrary-choice invariance (gapr) = the artifact gate (PASS);
   outlet-variant sensitivity = the **outlet-design response surface** (physics, reported as such —
   monotone, regime-preserving, quantitatively attributed).
2. Declare the conveyance archetype VALIDATED (T-R2): regime reachable, metered, Ks-discriminating,
   outlet-necessity negative control clean.
3. Proceed to Phase B (B0 classifier first, per the roadmap; PF_RAIN_RATE plumbing already TDD'd).

**★ DECISION (Arik, 2026-07-05): Option 1 ACCEPTED** — reclassification adopted (G-BC split into
the arbitrary-choice artifact gate [PASS] + the outlet-design response surface [reported physics]);
**conveyance declared VALIDATED**, subject to the Codex adversarial pass on this reasoning (run
immediately after this decision; findings dispositioned below/§5); then Phase B. Standing
consequence for all future conveyance claims: **every conveyance number is quoted FOR a stated
outlet design** (outlet geometry is a design variable, never an implicit default).
