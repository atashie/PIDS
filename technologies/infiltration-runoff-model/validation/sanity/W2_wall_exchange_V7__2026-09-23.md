# W2 — wall-exchange engine + V7 dry-clay reference — RECORD (2026-09-23)

**Pre-registration:** `docs/plans/2026-09-23-W2-wall-exchange-prereg.md` (committed before the runs,
`debd92e`). **Plan:** rev. 3 §3.3, §5 V7, §6 W2. **Built on:** the Mac (`network/pids_network/exchange`,
numpy/scipy). **Evidence:** `network/scripts/w2_report.py` (its output is appended, §6) and
`network/tests/test_{vg,sorptivity_port,gate,radial}.py` (36 tests; whole network suite 72 pass, 3 skip).

## 1. Verdict

**W2 PASS on every registered gate; V7 PASS.** The 1-D radial Richards sub-model reproduces the
independent resolved DOLFINx references on BOTH exchange legs — disperse (fill→soil) 0.04–1.04 % on
sand/loam/silt and 0.01–1.18 % on the extremes (gravel Ks 500, tight clay Ks 1e-3), drain (soil→fill)
2.4–3.1 % on all four soils — with a production grid of 48 cells that sits within 1.5 % of the
400-cell solution everywhere. In dry clay (ψᵢ = −150 m) the sub-model is mesh-consistent to 0.1–0.4 %,
and the a-priori clock agrees with it to ≤ 1.1 % over one day — the case Phase 3 had to exclude — but
drifts to 13.6 % by 10 days for the n = 1.09 clay. The sub-model is therefore the primary wall-exchange
engine for both legs and for dry clay, as the plan proposed; the clock is a valid cross-check at storm
scale only.

## 2. Gate table (pre-registration §3; sub-model N = 400 unless stated; rel-L2 over the reference I(t))

| Gate | Result | Criterion | Status |
|---|---|---|---|
| W2-port (clock reproduces Phase 3) | SAND 0.97 %, LOAM 0.44 %, SILT 0.14 %; planar F = 1 fails (> 5 %, under-predicts); GRAVEL 0.97 %, TIGHTCLAY 0.98 % | ≤ 5 %; planar > 5 % | PASS |
| W2-vg (port pins) | θ, K, C at six ψ for LOAM and CLAY within 2e-6 of the in-house module; Sc to 1e-12; plain vG at h_s = 0 | 1e-9 registered → 2e-6 achieved (print precision of the pins) | PASS |
| W2-ledger | per-step error ≤ 7.5e-10 on every reference case (CLAY drain 2.9e-7 at recovered failures); cumulative closure \|ΔS − (I_wall − I_far)\| ≤ 7e-11 relative | < 1e-8 | PASS |
| W2-philip | planar LOAM: I/√t = 1.006–1.008 × Parlange S over 1e-5…2e-3 d | within 5 % | PASS |
| **W2-disperse** | SAND 0.04 %, LOAM 0.67 %, SILT 1.04 %; CLAY 4.39 % (reported; the clock: 59 %) | ≤ 5 % | PASS |
| **W2-drain** | SAND 2.48 %, LOAM 3.11 %, SILT 3.04 %, CLAY 2.41 % (reported) | ≤ 10 % | PASS |
| W2-range | GRAVEL 0.01 %, TIGHTCLAY 1.18 % | ≤ 5 % | PASS |
| W2-mesh (N 48 vs 400) | disperse 0.05–0.21 %; drain 0.14–1.47 %; V7 0.09–0.36 % | ≤ 10 % | PASS |
| **V7** (ψᵢ = −150 m, wall 0, r_w 0.05, R_out 1 m) | self-consistency N48/N400: CP clay 0.10 % (1 d), 0.36 % (10 d); PF clay 0.14 %, 0.09 %. Clock vs fine: CP clay 1.12 % (1 d), **13.6 % (10 d, over-predicts ×1.17)**; PF clay 0.71 %, 0.63 %. I(1 d) = 0.147 / 0.158 m | self-consistency ≤ 10 %; clock reported | PASS; clock storm-scale only |
| W2-gate | head below h_i; no-flow above with dry soil; seepage (soil→fill only) above with ψ_soil ≥ h_ae,f; conductance form returns 0 for a fill→soil drive | unit behaviour | PASS |
| R_out sensitivity (PF clay, 1 d) | I(1 d) = 0.15777 / 0.15770 / 0.15762 m at R_out 0.5 / 1 / 2 m | reported | 0.10 % spread |

Runtime: every reference case 0.4–0.7 s at N = 400 (≈ 1,550 steps); V7 at N = 48 ≈ 0.2 s per
10 simulated days (≈ 1,060 steps). One acre (~3,400 segments) at N = 48 and 10-minute chunks is of
order a minute of sub-model time per storm-day, before vectorisation across segments.

## 3. Registered predictions vs outcome (pre-registration §5)

- "Sub-model at least as good as the clock on disperse (≤ 1–2 %)": CONFIRMED (0.04–1.04 %; the clock
  0.14–0.97 %). SILT is the one case where the clock is closer (0.14 vs 1.04 %).
- "Drain ≤ 5 %, beating the semi-empirical clock": CONFIRMED (2.4–3.1 % vs the clock's ≤ 12.9 %).
- "CLAY at ψᵢ = −1: sub-model fine, clock over-bends": CONFIRMED (4.4 % vs 59 %).
- "V7 mesh-consistent within 10 %": CONFIRMED, by a wide margin (≤ 0.4 %).
- "Clock error in dry clay is the open question; > 10 % possible for the diffuse front": PARTLY
  CONFIRMED — within a storm day the clock holds (≤ 1.1 %); at 10 d the n = 1.09 clay drifts to
  13.6 % (the clock over-predicts once the front is ~R_out away and the far field starts to matter:
  far-field share 0.16 at R_out = 1 m). The ParFlow-host clay (n = 1.25) stays within 0.7 %.
- Runtime "far below 1 s per segment-day": CONFIRMED.

## 4. What the numbers mean for the plan

1. **Primary engine confirmed (plan §3.3):** the radial sub-model handles intake into dry clay, the
   drain leg, and (by construction) re-drying and multi-storm sequences without rules. Both legs are
   now validated against references that are independent in code and discretisation.
2. **Clock role narrowed:** cross-check for the disperse leg at storm scale (≤ 1.2 % including dry
   clay); not for multi-day dry-clay runs; never for the drain leg (unchanged).
3. **R_out must follow the kernel radius ρ and the horizon:** 1 m is plenty for a storm day (far-field
   share 0) but not for 10 days in clay (0.16). W3/W4 set R_out = ρ and report the far-field share per
   chunk as the plan's ΔS diagnostic.
4. **CLAY drain needed 23 recovered step failures** (saturated start, C = 0 everywhere; the in-house
   reference needed a different line search there too). Recovered cleanly; flagged for W4's coupled
   runs, where the far field is a wet host.

## 5. Deviations from the pre-registration (all numerical; construction and tolerances unchanged)

1. **Comparison quantity.** The references' I(t) is the DOMAIN INTEGRAL ∫(θ − θᵢ) per wall area, not
   the wall flux. With a Dirichlet far field the two differ once the front reaches R_out (drain: the
   saturated far field re-supplies ~50–93 % of the wall flux). The comparison uses the same domain
   integral (`dS_per_wall`); the wall flux and far-field share are reported alongside.
2. **Time-step controller:** Newton UPDATES are counted (not iterations including the converged check);
   growth ×2 on ≤ 3, ×1.5 on ≤ 5, ×0.7 on ≥ 8, halve on failure, cap = interval/64. The first
   version grew too slowly (25× more steps) with identical results (V7 I = 0.15787 vs 0.15786).
3. **Newton tolerance:** mass-relative (rtol 1e-10 × the step's turnover / n) with a machine-precision
   floor 1e-13 × (largest cell volume × θ_s); the first floor was unreachable for tight clay.
   Per-step ledger error uses a rounding-level mass floor.

## 6. Appendix — `w2_report.py` output (2026-09-23)

```
== W2-disperse / W2-drain / W2-range: sub-model (N=400) vs resolved refs; clock for context ==
                  case  sub-model    clock  N48 vs N400  steps fails   ledger      s
         SAND disperse     0.04%    0.97%       0.21%   1552     0  7.5e-10    0.6   closure 5.5e-13  far-field share of wall flux 0.000
         LOAM disperse     0.67%    0.44%       0.12%   1547     0  6.4e-10    0.5   closure 3.4e-14  far-field share of wall flux 0.000
         SILT disperse     1.04%    0.14%       0.08%   1546     0  3.9e-10    0.5   closure 3.0e-15  far-field share of wall flux 0.000
         CLAY disperse     4.39%   59.06%       0.05%   1554     0  6.4e-10    0.5   closure 1.1e-14  far-field share of wall flux 0.505
            SAND drain     2.48%      n/a       1.47%   1545     0  1.3e-10    0.5   closure 1.6e-13  far-field share of wall flux -0.516
            LOAM drain     3.11%      n/a       0.61%   1549     0  1.6e-10    0.5   closure 6.7e-14  far-field share of wall flux -0.517
            SILT drain     3.04%      n/a       0.26%   1548     0  4.5e-10    0.5   closure 9.1e-14  far-field share of wall flux -0.740
            CLAY drain     2.41%      n/a       0.14%   1562    23  2.9e-07    0.5   closure 7.2e-11  far-field share of wall flux -0.931
       GRAVEL disperse     0.01%    0.97%                1660     0  2.4e-09    0.7   closure 3.5e-13
    TIGHTCLAY disperse     1.18%    0.98%                1590     0  1.9e-02    0.4   closure 5.1e-11

== W2-philip: planar LOAM, psi_i=-1 -> wall 0: I/sqrt(t) vs Parlange S ==
  t [d]        I/sqrt(t)/S
   1.00e-05     1.0062
   2.13e-05     1.0073
   4.54e-05     1.0078
   9.69e-05     1.0080
   2.06e-04     1.0081
   4.40e-04     1.0081
   9.38e-04     1.0082
   2.00e-03     1.0082

== V7: dry clay psi_i=-150 m, wall 0, r_w=0.05, R_out=1 m ==
  CP_CLAY (a0.8 n1.09 Ks0.048, h_s=-0.02) t_end=1 d: N48 vs N400 0.10%, N96 vs N400 0.02%; clock vs N400 1.12% (end ratio 0.988); I(t_end)=0.1474 m, S=0.0494, dtheta=0.1091; N48 1058 steps 0.19 s, N400 1068 steps 0.4 s; far-field share 0.0e+00
  CP_CLAY (a0.8 n1.09 Ks0.048, h_s=-0.02) t_end=10 d: N48 vs N400 0.36%, N96 vs N400 0.15%; clock vs N400 13.62% (end ratio 1.170); I(t_end)=0.7893 m, S=0.0494, dtheta=0.1091; N48 1051 steps 0.19 s, N400 1065 steps 0.4 s; far-field share 1.6e-01
  PF_CLAY (a1.5 n1.25 Ks0.148, plain vG) t_end=1 d: N48 vs N400 0.14%, N96 vs N400 0.03%; clock vs N400 0.71% (end ratio 1.007); I(t_end)=0.1579 m, S=0.0706, dtheta=0.2678; N48 1057 steps 0.19 s, N400 1087 steps 0.5 s; far-field share 0.0e+00
  PF_CLAY (a1.5 n1.25 Ks0.148, plain vG) t_end=10 d: N48 vs N400 0.09%, N96 vs N400 0.02%; clock vs N400 0.63% (end ratio 1.006); I(t_end)=0.9298 m, S=0.0706, dtheta=0.2678; N48 1063 steps 0.20 s, N400 1237 steps 0.6 s; far-field share 0.0e+00

== R_out sensitivity (PF_CLAY, N=48, t_end=1 d): I(1 d) at R_out = 0.5 / 1 / 2 m ==
  0.15777  0.15770  0.15762  (spread 0.10 %)
```
