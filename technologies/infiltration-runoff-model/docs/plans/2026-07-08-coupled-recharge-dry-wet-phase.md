# Coupled capture-and-recharge — channel → drywell in dry vs wet soil (REGISTERED)

**Status: REGISTERED 2026-07-08 (Arik signed off with one caveat: soil profile ≥ 3 m deep).**
Arik decisions (AskUserQuestion): infiltration feature = a VERTICAL drywell ("tunnels vertical");
tested as a COUPLED system (channel feeds the drywell). Soil profile **H = 3.0 m** (was 1.0;
a shallow column masks recharge the way it masked the sand null — §6b). This doc = the registered
plan (physics, deck work, run list, gates); build → run → Codex per the standing loop.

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

**Geometry (on the tilted-V hillslope, deepened to H = 3.0 m; grid 48×20×48 so DZ 0.0625 keeps
the validated channel resolution ≈ 5 cells over the 0.3 m channel):**
- **Channel** = the horizontal high-K trench along the valley line (0.30 m wide × 0.30 m deep at
  the TOP of the column, z ∈ [2.7, 3.0], Ks 864), as validated — but instead of daylighting to a
  free outlet, its downhill end connects to a drywell.
- **Drywell** = a VERTICAL high-K prism (Ks 864) at the channel's downhill (toe) end, penetrating
  from the channel bottom (z = 2.7) DOWN to the base (z = 0) — a full-depth 2.7 m shaft, footprint
  ≈ 0.25 m (x) × one y-row, centered on the valley line. It receives the channel's water and
  pushes it down/out into the surrounding soil (recharge). Channel + drywell touch at z = 2.7 →
  resolved Darcy flow between them.
- **No free outlet, closed subsurface** (`PF_NOGW=1`) — water leaves the features only by exchange
  into the soil (recharge R), or backs up and overflows to the surface / runs off overland. This
  makes the recharge metric clean: rain = ΔsoilStorage + ΔPond + overland_out.
- **Dry / Wet** = a UNIFORM matric-potential IC (`PF_IC_PSI`): dry = wilting point (−150 m),
  wet = field capacity (−3.3 m); no water table (fully unsaturated uniform column). The deep
  unsaturated profile is what the caveat protects — 3 m of soil to recharge into. (Same knob
  enables the field-scale sand-null follow-up, §6b.)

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

1. **`PF_DOMAIN_H` [m]** (default 1.0) — column depth; the recharge phase uses 3.0 (with NZ 48 so
   DZ stays 0.0625). Tagged `_h{v}` when ≠ 1.0 (no collision with validated H=1 runs).
2. **`PF_IC_PSI` [m]** — uniform matric-potential IC (no water table). When set, phase 1 uses
   `ICPressure.Type = "Constant"`, `Value = PF_IC_PSI` instead of `HydroStaticPatch`. Tag `_ic{v}`.
3. **`PF_WELL_W` [m]** (default 0) — the vertical drywell: a high-K prism at the channel toe row,
   x = XC ± W/2, z ∈ [0, channel-bottom], same fill (Ks/porosity) as the channel, connected to it.
   New GeomInput box + per-cell porosity/Ks assignment. Tag `_well{w}`. (The biggest piece.)
4. **Recharge metric** — `feature_analysis` helper: soil-storage gain θ-integrated over the soil
   EXCLUDING the channel + drywell fill cells (recharge R); + backup = surface pond + overland out.
   TDD'd.
5. Solver: dry high-suction IC (ψ −150 m) + high-K vertical shaft = a sharp, stiff wetting front;
   the ladder (ss20 → SMG → tol) is pre-armed. **Registered fallback:** if ψ −150 m is intractable
   at all levers, report the solver envelope and run "dry" at the driest tractable ψ (documented),
   NOT a silent change.

## 5. Registered specifics (Arik-approved defaults + the 3 m caveat)

- Domain **H = 3.0 m**, grid 48×20×48 (DZ 0.0625). Drywell FULL depth below the channel (2.7 m).
- Drywell footprint **0.25 m (x) × one y-row** at the channel toe, on the valley line. ONE drywell.
- ψ: **dry = −150 m** (wilting), **wet = −3.3 m** (field capacity). Matrix: **clay + loam**.
- Storms: **ref 0.5 × 0.6 d + long 0.5 × 1.2 d** (recharge accumulates — the revealing case).
- **Run list (12):** {clay, loam} × {dry, wet} × {ref, long} = 8 coupled (channel+drywell) +
  a FREE-OUTLET-CHANNEL control per {soil × wetness} at the ref storm = 4 (does routing to a
  drywell keep more water on the land than a free outlet drains off-site?).

## 6. Registered gates + predictions

- **G-recharge-dry-wet (PRIMARY):** R(dry) > R(wet) per soil — the moisture-contingent headline.
  Predict dry ≫ wet (the wet profile can accept little; expect wet backup/overflow > dry).
- **G-backup:** wet overflow (surface pond + overland) > dry overflow — the "soil can't accept it"
  signal binds in wet, not dry.
- **G-capture-vs-drain:** coupled recharge R > the free-outlet control's off-site loss for the
  same {soil, wetness} — routing to a drywell keeps more water on the land than draining off-site
  (register the comparison; magnitude uncertain, esp. in wet soil where the well backs up).
- **G-soil (clay vs loam):** report whether clay is too tight to accept meaningful recharge even
  when dry (R_clay,dry ≪ R_loam,dry would be the finding — clay ≈ impermeable to the exchange).
- **Books:** rain = ΔsoilStorage + ΔPond + overland_out, closed subsurface → end-closure ≤ 1 % +
  flat drift. Overfill/stall audits armed; the deep dry profile should NOT box-limit (that is the
  point of H = 3 m — if it saturates, that is a finding).

## 7. Next step

Registered → TDD the four deck pieces → run the 12 → evaluate → binding record → Codex review.

## 8. Results (2026-07-08) — binding record `validation/sanity/coupled_recharge_dry_wet__2026-07-08.md`

Build DONE (PF_DOMAIN_H + PF_IC_PSI + PF_WELL_W drywell + soil_recharge metric; 91 tests;
smoke-validated). 11/12 clean first pass; clay·dry·long stalled at ss20 → SMG.

- **G-capture-vs-drain PASS all 4** — the drywell keeps 1.1–3.6× more water in the soil than the
  free-outlet control drains off-site (the headline: routing to a drywell works).
- **G-recharge-dry-wet PASS** (R_dry > R_wet), but SOIL-DEPENDENT: clear in clay (ref +23 %),
  weak in loam (< 2 % — a 3 m loam column has ample capacity even at field capacity).
- **G-backup PASS** — wet overflows more than dry; dramatically so for clay·wet·long (7.2 m³
  storm exceeds wet-clay capacity → 3.45 m³ backs up).
- **G-soil** — clay accepts less recharge than loam (2.77 < 3.43), the tight-matrix finding.
- Books ≤ 0.68 % (closed subsurface); the deep column did NOT box-limit (the caveat worked).
- Solver: only clay·dry·long (wilting + long = stiffest) needed > ss20 → SMG rung.
