# DRAFT design — infiltration tunnels + conveyance channels in dry vs wet soil (next phase)

**Status: DRAFT for Arik sign-off (NOT registered, NO runs).** Arik 2026-07-08: after the sand
extension, prepare the next phase — **infiltration tunnels + conveyance channel in DRY
(ψ = wilting point) and WET (ψ = field capacity) soils.** This doc lays out the design, the
physics hypotheses, the minimal deck work, and the open decisions.

## 1. Why this phase — the physics axis it opens

Every PIDS feature couples to the soil by a **potential-driven exchange** (the bidirectional term
in [[pids-feature-physics]]): water moves between the feature and the matrix along the
matric-potential gradient. Everything so far ran on a HYDROSTATIC antecedent (a water table at
0.35 m); the trench sat above it and the exchange was secondary to conveyance. This phase makes
the **antecedent soil wetness the independent variable** — it sets the sign and strength of that
exchange, and it is what separates the two feature roles:

- **Conveyance channel** (what we validated): a high-K trench with a free outlet that moves
  intercepted surface water OUT of the hillslope. The soil exchange is a LOSS — a dry matrix
  steals conveyed water through the trench walls ("a leaky pipe in thirsty ground").
- **Infiltration tunnel**: a high-K feature whose PURPOSE is to put water INTO the soil (recharge)
  — the exchange is the product, not a loss. The one-way / closed-outlet degenerate case.

**Wilting point** (ψ ≈ −150 m ≈ −1.5 MPa): very dry, strong suction — the soil aggressively pulls
water from any feature. **Field capacity** (ψ ≈ −3.3 m ≈ −33 kPa): moist, weak suction.

## 2. Hypotheses (the registered predictions, to be finalized on sign-off)

| feature × soil-wetness | prediction |
|---|---|
| conveyance channel · WET | HIGH outlet delivery, LOW wall-loss (weak gradient) — the validated regime |
| conveyance channel · DRY | REDUCED delivery + HIGH wall-loss — the thirsty matrix intercepts conveyed water |
| infiltration tunnel · DRY | HIGH recharge into soil (strong gradient soaks water from the tunnel) |
| infiltration tunnel · WET | LOW recharge (weak gradient; the matrix can accept little) |

**The headline the phase tests:** the dry/wet axis FLIPS which feature is effective — dry soil
favors infiltration tunnels (recharge), wet soil favors conveyance channels (delivery). A feature
choice is soil-moisture-contingent.

## 3. Proposed realization (minimal new code; reuses the validated construction)

**Recommended (Option A — minimal):** both feature types are the SAME high-K trench, toggled by
its outlet, on the SAME tilted-V hillslope; only the initial condition changes.

- **Conveyance channel** = the free-drainage toe-drop trench (validated FO construction).
- **Infiltration tunnel** = the SAME trench with a CLOSED outlet (no toe drop / no free drain) —
  captured water cannot leave except into the soil = infiltration mode (the `fo4`-closed /
  amputated analog, already built).
- **Dry / Wet** = a new UNIFORM matric-potential IC: `PF_IC_PSI=-150` (wilting) or `-3.3`
  (field capacity), replacing the hydrostatic water table for the first phase (no water table;
  fully unsaturated uniform column). One small deck change (see §4).

**Metrics** (feature-specific):
- Channel: outlet delivery CQ (the validated `vely` meter) + wall-loss = the soil-storage gain
  in a collar around the trench (θ-measured).
- Tunnel: recharge R = the soil-storage gain (the water moved from the tunnel into the matrix),
  θ-measured; delivery ≈ 0 by construction (closed outlet).

**Primary soil:** CLAY is the venture-relevant host (features matter where the soil resists);
loam is the natural second (a matrix that can actually accept tunnel recharge — clay may barely
take water, which is itself a finding). Sand is excluded (the §3b null).

## 4. Deck work required (small; TDD; defaults untouched)

- **`PF_IC_PSI` [m]** — uniform matric-potential IC. When set, the first phase uses
  `ICPressure.Type = "Constant"`, `Value = PF_IC_PSI` (no water table) instead of
  `HydroStaticPatch`. Tag `_ic{v}` (e.g. `_icwp` / `_icfc` aliases for the two standard values).
- A **recharge/collar metric** in the analysis (soil-storage gain in a mask around the feature,
  minus the feature's own fill) — new `feature_analysis` helper, TDD'd.
- Everything else (geometry, outlet toggle, solver ladder, books/overfill/stall audits) already
  exists. Dry high-suction ICs + high-K features may be stiff → solver ladder pre-armed.

## 5. Open decisions (need Arik before registration)

1. **Infiltration-tunnel realization:** Option A (closed-outlet trench — minimal, reuses
   everything, = the one-way degenerate case) vs Option B (a DISTINCT geometry — a buried
   horizontal tube that does not reach the surface, or a vertical shaft per the "tunnels
   vertical" note). A is my recommendation to start; B is a later refinement if A is too
   trench-like. **Which?**
2. **Separate or coupled:** test the two features INDEPENDENTLY (a 2×2: type × wetness), or as a
   COUPLED SYSTEM (a conveyance channel feeding infiltration tunnels — a real installation
   pattern)? I recommend the 2×2 first (clean attribution), then a coupled demo. **Which?**
3. **ψ values:** standard wilting −150 m / field capacity −3.3 m (matric-potential convention),
   or per-soil-retention-curve values (the ψ that gives each soil its θ_fc / θ_wp)? I recommend
   the standard fixed ψ (comparable across soils). **Agree?**
4. **Soils:** clay only, or clay + loam (my recommendation — loam is where tunnel recharge can
   actually express)? **Which?**

## 6. Next step

On Arik sign-off of §5, this becomes a registered plan (expectations + numeric gates + run list),
TDD the `PF_IC_PSI` knob + recharge metric, run, evaluate, Codex-review — the standing loop.
