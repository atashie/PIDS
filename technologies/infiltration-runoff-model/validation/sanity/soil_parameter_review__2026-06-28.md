# Soil-hydraulic parameter review — storage as a fraction of porosity (2026-06-28)

Arik flagged that the soils' pre-storm storage looked too high (clay especially) and asked for a
literature review of the van Genuchten params for sand / silt / loam / clay. Subagent review (WebSearch,
48 tool calls) vs **Carsel & Parrish 1988** (the canonical USDA-textural VG table = HYDRUS catalog),
**Rosetta** (Schaap, Leij & van Genuchten 2001 — the modern USDA-ARS pedotransfer standard), and
**USDA-NRCS / textbook** field-capacity / wilting-point / available-water / porosity ranges.

## Finding: Arik was right — clay was unphysical
The in-use params were Carsel & Parrish (correct provenance), but with the model
(`pids_forward/physics/constitutive.py`, standard VG–Mualem, m=1−1/n, Vogel air-entry h_s=−0.02 m,
immaterial at FC/WP) they gave:

| soil | θs | S_FC (−33 kPa) | S_WP (−1500 kPa) | verdict |
|---|---|---|---|---|
| clay (Carsel) | 0.38 | **0.91** | 0.71 | **WRONG** — 91% of porosity at FC = only 9% air (waterlogged). Real clay ≈0.75–0.80. Cause: Carsel clay's **flat n=1.09** (curve barely drops to −33 kPa) + **low θs=0.38** (a *sand* porosity). |
| sand (Carsel) | 0.43 | 0.11 | 0.11 | questionable — PAW≈0 (artifact of −33 vs sand's −10 kPa); and in-use **Ks=1.5 m/day was ~4.75× below** Carsel 7.13 m/day (a down-rate I'd carried over). |
| loam (Carsel) | 0.43 | 0.38 | 0.21 | realistic — keep (validated reference). |
| silt (Carsel) | 0.46 | 0.56 | 0.20 | realistic — added. |

Note clay can't be fixed by raising θs alone (Rawls θs=0.475 with n=1.09 still gives S_FC=0.914) — the flat
n is the dominant cause; n must steepen.

## Fix applied (`scratch/seq_feature_matrix.py` SOILS) — Rosetta for clay+sand, Carsel for loam+silt
```
loam: theta_r=0.078, theta_s=0.43,  alpha=3.6,  n=1.56, Ks=0.25   # Carsel (validated reference)
silt: theta_r=0.034, theta_s=0.46,  alpha=1.6,  n=1.37, Ks=0.06   # Carsel
sand: theta_r=0.053, theta_s=0.375, alpha=3.52, n=3.18, Ks=6.43   # Rosetta (Ks now literature)
clay: theta_r=0.098, theta_s=0.459, alpha=1.50, n=1.25, Ks=0.148  # Rosetta (S_FC 0.91 -> 0.72)
```
Rosetta clay: **S_FC 0.91→0.72** (28% air at FC — realistic), θ_WP=0.189, PAW=0.143 (NRCS range); θs=0.459
matches field clay porosity; the steeper **n=1.25** does the work.

## Antecedent IC = FIELD CAPACITY (Arik 2026-06-28): uniform ψ = −33 kPa = −3.36 m
Replaces the prior hydrostatic IC (water table at z=0.8 m → saturated below 700 mm + near-surface S 0.6–1.0,
i.e. far too wet, which was why the soil saturated easily and features backfired). At uniform −3.36 m each
soil sits at its texture-dependent θ_FC: loam S=0.38, silt 0.56, sand 0.11 (sand drains hard), clay 0.72.
(Units nuance corrected for Arik: −33 kPa IS field capacity, the *wet* end of plant-available water; the
*dry*/wilting end is −1500 kPa = −153 m. "FC / dry-wilting / wet" are the three antecedents; FC only for now,
dry+wet later.) Base GHB external_head set to −3.36 (FC-consistent: a FC soil starts in equilibrium, drains
only storm percolation above FC).

## Realism consequences (verified in smoke runs, FC IC, large storm, all conserve ~1e-11)
- **sand: 0% runoff, 100% infiltration** (Ks=6.4 ≫ rain 1.5) — realistic; sand drains, doesn't run off, so
  drainage features have little to act on there. (Old down-rated Ks=1.5 forced artificial sand runoff.)
- **loam ~17% runoff / 83% infil** at FC (vs 68% infil under the old wet IC — drier soil absorbs more).
- **clay ~21% runoff** — still sheds.
- **draining domain is DORMANT at FC for loam/clay** (mdrain=0 — the wetting front doesn't reach the 1.5 m
  base within these storms); it activates for sand (fast percolation) and will matter for the wet antecedent.

Sources: Carsel & Parrish 1988 (WRR 24:755) via HYDRUS catalog; Schaap/Rosetta 2001 manual (U. Arizona);
USDA-NRCS / VCE / Cornell-NRCCA FC-WP-AWC-porosity ranges. Full subagent report in the session transcript.
