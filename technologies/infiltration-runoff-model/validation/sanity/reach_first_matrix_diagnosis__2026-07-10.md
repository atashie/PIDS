# Convergence-reach — first a-e matrix DIAGNOSIS + proposed fixes (2026-07-10)

First real run of the 5 meta-experiments (a-e) on the fine convergence reach (clay, 20x30x10 m @ 1 m
horizontal, NZ=16 uniform DZ=0.625 m, WT 3 m above base, DirEquil gradient-outflow, upslope runon
r~5 via PhaseSources top-band source, 150 mm storm = rate 0.5 m/day x 0.30 d). Ledger closes to
1e-13. The result exposed design flaws BEFORE any science claim.

## What the ledger showed (a-e, ro256)

```
        config   runoff  subsurf  dS_deep  dS_rest   verdict
        a_base     0.00   296.5    122.0    100.3    --
     b_channel     0.00   296.5    122.0    100.3    IDENTICAL to a
       d_basal     0.00   296.5    122.0    100.3    IDENTICAL to a
    c_chan_tun     0.00   401.0     57.2     60.4    signals (drains)
  e_basal_feat     0.00   401.0     57.2     60.4    = c
```

## Diagnosis (three flaws, one dominant)

1. **DOMINANT: the coarse 0.625 m top cell over-infiltrates -> runoff = 0 everywhere (unphysical).**
   A 150 mm storm on clay (Ks 0.148 m/day) MUST produce Hortonian overland flow (Arik). The fat
   surface cell smears the sorptive wetting front -> cell-average saturation stays low -> the cell
   keeps accepting water. Same over-infiltration artifact documented in the partition-bug work
   (there in-house; here ParFlow). CONFIRMED by a refinement sweep (rain-only baseline, same storm):
   - ZGROWTH 1.0 (0.625 m top): infiltrated 89/90 m3, runoff fraction **0.01**
   - ZGROWTH 1.2:               infiltrated 51,      runoff fraction **0.44**
   - ZGROWTH 1.4:               infiltrated 36,      runoff fraction **0.59**
   Hortonian flow appears with refinement and is STILL CLIMBING at 1.4 -> not converged.
2. **The 0.3 m channel and 0.1 m basal layer are vertically UNRESOLVED** (each < 0.625 m cell, no
   cell-center lands inside) -> ParFlow assigns them zero cells -> b == a and d == a EXACTLY.
3. **The runon was injected as a subsurface top-band PhaseSources source** -> it enters the soil
   below the surface, bypassing infiltration, so it cannot generate the surface flow a conveyance
   channel needs. (Compounds #1; even so, #1 alone suppresses the rain-driven Hortonian flow.)
   Only the tunnel (full-depth column, resolved) signals -- and as a DRAIN (routes water down and
   laterally out the gradient BC; D_retained negative), not a recharge feature, because there is no
   surface water to capture.

## Proposed fixes (for Codex review BEFORE implementing)

1. **Custom vertical grid**: a fine near-surface package (mm-scale top cell, geometric growth, per
   the partition-bug package) to (a) converge the infiltration partition and (b) resolve the 0.3 m
   channel; PLUS a thin (~0.1 m) BOTTOM cell to resolve the basal layer; at a higher NZ (~24). The
   deck's ZGROWTH only thins the top at constant NZ (and thickens the bottom -> worsens the basal),
   so a bespoke dz profile is needed.
2. **Surface-delivered runon**: replace the subsurface PhaseSources source with runon delivered at
   the SURFACE of the upslope inlet (spatially-concentrated rain flux on the inlet rows) so it routes
   overland and the channel can convey it.
3. **Converge the near-surface partition**: refine until the runoff fraction stabilizes; report the
   converged value + fence to it.

## Open questions for the reviewer

- Is the over-infiltration diagnosis + the near-surface-refinement fix correct and sufficient, or is
  there a deeper issue (e.g., ParFlow surface-BC formulation, the OverlandFlow vs OverlandKinematic
  scheme, the storm intensity, the antecedent)?
- Does the reach design still make sense once we need mm-scale surface cells to converge? (cost,
  stiffness, whether the feature-vs-baseline deltas are robust to the near-surface package.)
- The tunnel acting as a drain (not recharge) under a no-free-drainage base + gradient-BC exit -- is
  that the physically-correct behavior, or an artifact of where the water can exit?
- Surface-runon mechanism: is spatially-concentrated inlet rain the right way, or is a wetter
  antecedent / a longer contributing hillslope better?

## SESSION STATE / RESUME (2026-07-11 — cross-VM handoff)

> **2026-09-23: the reach experiment is RETIRED as a forward path** (represented-network plan rev. 3,
> §2.3). The "EXACT NEXT STEP" below is NOT to be resumed; this record stays as evidence for plan §1
> (1 m / 18 mm-top reach still climbing 0.44→0.59). Tooling (ledger, gates, run scripts) is kept.

Codex reviewed this diagnosis (4th pass) = **PROCEED WITH MODIFICATIONS**; the plan
(`docs/plans/2026-07-09-nested-convergence-reach-pids-features.md`) was reconciled accordingly
(surface runon; new PRIMARY gate **G-gridconv** = feature-DELTA convergence, not baseline-runoff;
**G-tunnel-BC**; storm → ~50 mm/2 h; solver diagnostics at mm dz).

**★ EXACT NEXT STEP (resume here):**
1. **Surface runon** — retire the top-band PhaseSources *subsurface* source (`PF_RUNON` currently
   injects below the surface → bypasses infiltration → the runoff=0 artifact). Re-implement as an
   **overland/surface inlet flux** on the inlet top face (spatially-concentrated inlet rain) so it
   can pond and route before infiltrating.
2. **Custom vertical grid** — a bespoke dz profile: a fine **mm-scale near-surface package**
   (converge infiltration + resolve the 0.3 m channel) PLUS a thin **~0.10 m bottom cell** (resolve
   the basal layer), at higher **NZ ≈ 24**. The deck's `PF_ZGROWTH` only thins the top at constant
   NZ (worsens the basal) → a new dz knob/profile is needed.
3. **Re-run a–e across ≥2 near-surface packages** → test **G-gridconv** (do b−a, c−b, d−a, e−c
   converge?) before calling any gate. Then up-scale (`D_retained·A_treated` → LW sink-only external
   ledger) + LW-storm baseline (`Q_head` at the locked cells) → LW with-feature → record → Codex → viz.

**What is built (committed):** reach deck (`parflow/cases/feature_trench_tiltedv.py`, knobs
`PF_L/W/SLOPE_X/Z_WT/H_EXT/BASAL_KS/BASAL_THICK/RUNON/INLET_*`, all OFF by default); TDD ledger
(`convergence_ledger.py`+`test_`, 7 green: masks/storage/h2_balance/d_retained/runoff_decomposition);
`reach_gates.py` (a–e gate eval). Reproducibility scripts in `parflow/cases/canonical/`: `run_ae.sh`
(a–e matrix), `run_zg.sh` (ZGROWTH sweep), `reach_calib.py`, plus the LW probes.

**Key numbers:** runon calib `PF_RUNON=40 → ~67–70 m³` injected (r≈0.75); `r=5 → PF_RUNON≈256`. Runon
is **hillslope-scale (r≈3–8)**, NOT stream-cell Q_head — locked LW cells (q50=(y14,x6) 36 km²;
q90=(y21,x31) 500 km²) are **up-scale anchors only**. `D_deep=1.0 m`, `f_treat=0.10`.

**Run pattern (per-VM setup needed):** ParFlow `parflow/parflow:latest` via Docker-in-WSL; reach
runs in WSL `/root/parflow-runs/reach` (gitignored, regenerate via `run_ae.sh`); ledger tests via
`/root/miniforge3/envs/pids-fem/bin/python -m pytest` from the cases dir; use the **PowerShell tool**
(Git Bash MSYS mangles `/usr` paths); fetch web inputs via PowerShell `Invoke-WebRequest` (WSL curl
hangs). Commits `9240d3e → <handoff>` on `main`.
