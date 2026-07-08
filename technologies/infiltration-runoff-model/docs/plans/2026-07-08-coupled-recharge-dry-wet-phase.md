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

## 2. Hypotheses (coupled capture-and-recharge system; finalized on sign-off)

| soil-wetness | prediction for the coupled channel→drywell system |
|---|---|
| DRY (wilting) | HIGH recharge — the channel captures runoff, the drywell pushes it into the thirsty deep soil (strong gradient); little backs up |
| WET (field capacity) | LOW recharge + BACKUP — the near-saturated soil cannot accept much, so the drywell fills, the channel backs up, and water overflows to the surface / runs off |

**The headline the phase tests:** whether the capture-and-recharge system's effectiveness is
soil-moisture-contingent — it recharges strongly into dry soil and stalls/overflows in wet soil.
Secondary: does the coupled system recharge MORE than the channel alone would deliver off-site
(i.e., does routing to a drywell beat a free outlet for keeping water on the land)? And is clay
too tight to accept meaningful recharge even when dry (a soil-dependence finding)?

## 3. Realization — the COUPLED capture-and-recharge system (Arik decisions 2026-07-08)

**Arik chose (1) a VERTICAL infiltration shaft / drywell (matches "tunnels vertical") and
(2) a COUPLED system (channel feeds tunnels).** So the phase tests a real installation pattern:
a conveyance channel intercepts convergent runoff and routes it into vertical drywells that
recharge the soil profile, under dry vs wet antecedent conditions.

**Geometry (on the validated tilted-V hillslope):**
- **Channel** = the horizontal high-K trench along the valley line (0.30 m wide × 0.30 m deep,
  Ks 864), as validated — but instead of daylighting to a free outlet, its downhill end connects
  to a drywell.
- **Drywell** = a VERTICAL high-K prism (Ks 864) at the channel's downhill end, penetrating from
  the channel bottom DOWN through the soil column to the base — a full-depth vertical shaft
  (footprint ≈ 0.25 m × one row). It receives the channel's water and pushes it down/out into the
  surrounding soil (recharge). Physically connected to the channel (both high-K, touching) so
  channel→drywell flow is resolved Darcy.
- **No free outlet** — the point is to recharge, not to drain off-site; water leaves the features
  only by exchange into the soil (or, if the soil is full, backs up and overflows to the surface).
- **Dry / Wet** = a UNIFORM matric-potential IC (`PF_IC_PSI`): dry = wilting point (−150 m),
  wet = field capacity (−3.3 m); no water table (fully unsaturated uniform column). This is ALSO
  the capability that would let us test the true field-scale sand null later (deep-unsaturated,
  no WT — the §6b domain-limit follow-up).

**Metrics:**
- **Recharge R** (the headline) = soil-storage gain θ-integrated over the soil, EXCLUDING the
  channel + drywell fill volumes = water the system moved into the ground.
- **Channel→drywell junction flux** (`vely` at the interface) = how much the channel delivers to
  the shaft.
- **Backup / overflow** = surface ponding + any overland loss = the "soil can't accept it" signal
  (expected in wet soil).

**Soils:** CLAY + LOAM (the venture hosts; loam is where recharge can actually express — clay may
barely accept water, itself a finding). Sand excluded (§6b).

## 4. Deck work required (larger than a spike; TDD; defaults untouched)

1. **`PF_IC_PSI` [m]** — uniform matric-potential IC (no water table). When set, phase 1 uses
   `ICPressure.Type = "Constant"`, `Value = PF_IC_PSI` instead of `HydroStaticPatch`. Tag
   `_ic{v}`. (Small.)
2. **Vertical drywell geometry** — a NEW high-K feature region: a vertical prism at the channel's
   downhill end (footprint `PF_WELL_W` × one row, full z below the channel bottom). New GeomInput
   box + porosity/Ks assignment; the channel + drywell are one connected high-K network. Tag
   `_well{w}`. (Moderate — a second feature box; the biggest piece.)
3. **Recharge metric** — a `feature_analysis` helper: soil-storage gain θ-integrated over the
   soil EXCLUDING the channel + drywell fill cells; plus the channel→drywell junction `vely`
   flux; plus the backup/overflow (surface pond + overland). TDD'd. (Moderate.)
4. Solver: dry high-suction IC + high-K vertical shaft is a sharp wetting front → STIFF; the
   ladder (ss20 → SMG) is pre-armed, and a very-negative ψ IC may need the tol lever too.

## 5. Remaining geometry specifics (my proposed defaults — confirm or adjust)

- **Drywell depth:** full column below the channel (channel bottom 0.70 m → base 0.0), a
  full-depth shaft. *Default: yes.*
- **Drywell footprint:** ≈ 0.25 m across (4 x-cells) × one y-row at the channel toe. *Default:
  0.25 m × 0.2 m.*
- **Number of drywells:** ONE at the channel toe to start (clean attribution); a multi-well
  variant later. *Default: 1.*
- **Storms:** the reference 0.5 × 0.6 d + a LONG 0.5 × 1.2 d (recharge accumulates over a longer
  storm — the more revealing case). *Default: both.*
- **ψ values:** standard wilting −150 m / field capacity −3.3 m (comparable across soils).
  *Default: these.*
- **Matrix:** clay + loam. *Default: both.*
- **Run list (draft):** {clay, loam} × {dry, wet} × {ref, long} = 8 coupled runs + a
  free-outlet-channel control per soil/wetness (does routing to a drywell beat draining off-site?)
  → ~12 runs.

## 6. Next step

On Arik sign-off of §5, this becomes the registered plan (numeric gates + final run list), then
the standing loop: TDD (`PF_IC_PSI` + drywell geometry + recharge metric) → run → evaluate →
Codex review. **Status: awaiting Arik go / geometry adjustments.**
