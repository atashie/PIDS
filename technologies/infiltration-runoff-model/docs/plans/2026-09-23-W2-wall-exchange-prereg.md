# W2 — wall-exchange engine (radial sub-model, clock port, entry gate) + V7 — PRE-REGISTRATION (2026-09-23)

**Parent:** represented-network plan rev. 3 §3.3 (wall exchange), §5 V7, §6 W2. **Runs on:** the Mac
(`network/` package, numpy/scipy). **Status:** REGISTERED before the gates run; tests written first.

## 1. What W2 builds (`network/pids_network/exchange/`)

| Module | Content |
|---|---|
| `vg.py` | van Genuchten–Mualem θ(ψ), K(ψ), C(ψ) with the Vogel/Ippisch air-entry cap `h_s` as an OPTION (`h_s = −0.02` reproduces the in-house engine the references were made with; `h_s = 0` is ParFlow's plain vG); Kirchhoff matric-flux potential Φ(ψ) = ∫K dψ (tabulated) |
| `sorptivity.py` | straight port of `forward-model/pids_forward/physics/sorptive_closure.py`: Parlange S, `F_cyl = 2ζ/ln(1+2ζ)`, the clock, rel-L2 |
| `radial.py` | 1-D Richards sub-model, cylindrical (tunnel / channel wall at radius r_w) or planar (wide trench wall), cell-centred finite volume on a log-graded grid r_w → R_out, mixed form, mass-lumped, backward Euler, Newton with an exact tridiagonal Jacobian; **inter-cell conductivity = the Kirchhoff mean** `[Φ(ψ_{i+1}) − Φ(ψ_i)]/(ψ_{i+1} − ψ_i)` (exact for 1-D steady flow; keeps coarse grids honest at steep fronts). Wall BC: head (Dirichlet ψ_w = h_i − z), or the capillary-barrier gate above the water level; far-field BC: Dirichlet (host-slaved, the plan's choice) or no-flow (closed box, for the R40 references). Outputs per step: wall flux, far-field flux, ΔS; diagnostic ΔS − (I_wall − I_far) |
| `gate.py` | the §3.3 partition: below h_i the wall is a head BC (both legs); above h_i: soil→fill seepage only where ψ_soil,wall ≥ h_ae,f (= −1/α_f ≈ −0.069 m for the Carsel–Parrish sand fill), otherwise no-flow |
| `conductance.py` | the cross-check conductance form `q = C_d · k_r(ψ_wall) · (H_soil − h_i)`, `C_d = K_s · Ω/ℓ`, Ω = 2π/ln(ℓ/r_w) per unit length (Thiem) — the soil→fill leg of the CLOCK engine only |

## 2. References (independent, committed; copied to `network/tests/data/`)

The Phase-1/3 resolved references were produced by the in-house DOLFINx engine (P1 FEM, 400 cells,
adaptive backward Euler; `forward-model/scratch/m4_phase1b_disperse_reference.py`,
`m4_phase1c_drain_reference.py`, `m4_extended_range_refs.py`): tunnel r_w = 0.05 m, R_out = 0.55 m,
Carsel–Parrish SAND / LOAM / SILT / CLAY with `h_s = −0.02`; disperse = wall ψ = 0 into ψ_i = −1 m;
drain = wall ψ = −1 into ψ_i = 0; extended range GRAVEL (Ks 500) and TIGHTCLAY (Ks 1e-3) disperse.
I(t) = cumulative uptake per unit wall area [m] on a 24-point log time grid. These are the numbers
the validated clock was scored against (Phase-3 record: tunnel 0.97/0.44/0.14 %). They are
INDEPENDENT of the sub-model (different discretisation, different code).

## 3. Gates (tolerances fixed now)

| Gate | Test | Criterion |
|---|---|---|
| W2-port | clock port reproduces the Phase-3 gate on the copied fixtures | SAND/LOAM/SILT tunnel rel-L2 ≤ 5 % (expect 0.97/0.44/0.14 %); planar F = 1 FAILS (> 5 %, under-predicts); GRAVEL/TIGHTCLAY ≤ 5 % |
| W2-vg | vG port pins the in-house values | θ, K, C at six ψ for LOAM and CLAY to 1e-9 relative (values printed 2026-09-23 from the in-house module); `h_s = 0` recovers plain vG |
| W2-ledger | sub-model conservation | \|ΔS − (I_wall − I_far)\| / ΔS < 1e-8 every step |
| W2-philip | planar sorption into dry LOAM at ψ_i = −1 m | early-time I/√t within 5 % of Parlange S (the Phase-1a check) |
| **W2-disperse** | sub-model (fine grid, N = 400) vs the resolved disperse tunnel refs | SAND/LOAM/SILT rel-L2 ≤ 5 %; CLAY reported |
| **W2-drain** | sub-model vs the resolved drain tunnel refs | SAND/LOAM/SILT rel-L2 ≤ 10 % (the semi-empirical clock managed ≤ 12.9 %); CLAY reported |
| W2-range | GRAVEL / TIGHTCLAY disperse | rel-L2 ≤ 5 % |
| W2-mesh | production grid (N = 48, log-graded) vs fine (N = 400) | rel-L2 ≤ 10 % on LOAM disperse, LOAM drain, and both V7 clay cases |
| **V7** | dry clay ψ_i = −150 m, wall ψ = 0, r_w = 0.05 m, two clays (Carsel–Parrish clay α 0.8 / n 1.09 / Ks 0.048; the ParFlow-host clay α 1.5 / n 1.25 / Ks 0.148), t ≤ 1 d and ≤ 10 d, R_out = 1 m | sub-model self-consistency (N 48 vs 400) ≤ 10 %; clock rel-L2 vs the fine sub-model REPORTED (≤ 10 % = the clock may be used as the dry-clay cross-check; otherwise the sub-model is the only dry-clay engine and the plan says so) |
| W2-gate | entry gate unit behaviour | below h_i: head BC; above h_i with ψ_soil < h_ae,f: no flow; above with ψ_soil ≥ h_ae,f: seepage soil→fill only, never fill→soil |

## 4. Modeling settings frozen by W2 (with the ranges the W4/W5 sensitivity must sweep)

| Setting | Frozen value | Range | Pass rule (plan §4) |
|---|---|---|---|
| Sub-model cells N | 48, log-graded from r_w | 32 / 48 / 96 | ladder deltas move < 2 pp |
| R_out | kernel radius ρ (≥ 0.5 m) | 0.5 / 1 / 2 m | same |
| Inter-cell K | Kirchhoff mean | (fixed) | — |
| Far field | Dirichlet, slaved to the kernel-cell pressure | (Neumann registered as the alternative) | — |
| Time control | first step 1e-8 d, growth 1.5 on ≤ 4 Newton iterations, shrink 0.7 on ≥ 8, halve on failure, max = chunk/10 | — | — |
| h_ae,f | −1/α_f = −0.069 m (Carsel–Parrish sand) | −0.03 … −0.15 m | same |
| Ω (conductance form only) | 2π/ln(ρ/r_w) | — | cross-check only |

## 5. Registered predictions

- The sub-model matches the disperse references at least as well as the clock (≤ 1–2 %): same physics,
  fine grid, gravity-free 1-D radial on both sides.
- Drain: the sub-model beats the semi-empirical clock (≤ 5 % expected vs ≤ 12.9 %), because the
  self-limiting near-wall desaturation is solved, not modelled.
- CLAY at ψ_i = −1: sub-model fine (it is Richards), clock over-bends (Phase-3 finding).
- V7 dry clay (ψ_i = −150 m): sub-model mesh-consistent within 10 % at N = 48; the clock's error is
  the open question — Parlange S is defined at any ψ_i but the cylindrical Green-Ampt shape assumes a
  sharp front; dry clay's diffuse front (small n) may bend I(t) off the clock by > 10 %.
- Runtime: N = 48 sub-model, 100 chunks/day → far below 1 s per segment-day.

## 6. Deviations
Logged in the record (`validation/sanity/W2_wall_exchange_V7__2026-09-23.md` §5), all numerical: the
comparison quantity is the references' domain integral (`dS_per_wall`), the time-step controller
counts Newton updates and grows faster, and the Newton tolerance floor is machine-precision-relative.
No construction, reference, or tolerance in §2–§4 changed.
