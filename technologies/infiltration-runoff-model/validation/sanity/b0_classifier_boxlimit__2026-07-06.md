# B0 classifier battery — BINDING RECORD (2026-07-06): the closed box cannot host Phase B

**Verdict: B0 as registered is UNANSWERABLE in the closed unit-cell box — both cases BOX-LIMITED
(the registered overfill audit fired, correctly); the clay case is additionally SOLVER-INVALID
(saturated-closed-box singularity, storm phase truncated at t = 0.0675 of 0.15 d, caught by the
stalled audit). Escalated to Arik: Phase B needs a domain decision before any further B runs.**

Runs: 8 (`b0_*` tags), registration A0 doc §6 + amendments. Every audit did its job.

## 1. The load-bearing measurement (diagnostics `_b0_diag*.py`, quoted numbers from npz fields)

The closed 3×4×1 m box with the water table at z = 0.35 holds only a small volume of drainable air
under each soil's retention curve, against 1.8 m³ of storm rain:

| soil | initial air space [m³] | absorbed by storm end [m³] | domain saturation at storm end |
|---|---|---|---|
| clay (E1 banked baseline, 0.5 m/d × 0.30 d) | 0.1816 | **+0.1816 (exactly the air)** | 1.0000 |
| clay (B0 short-intense, 1.0 m/d × 0.15 d) | 0.1816 | +0.1816 | 1.0000 |
| loam (B0 long-gentle, 0.125 m/d × 1.2 d) | 0.6490 | +0.6490 (exactly the air) | 1.0000 |

**Every closed-base baseline in this program saturates the box mid-storm.** The baseline runoff
fraction is therefore geometry-determined (1 − air/rain, plus pond dynamics), and any soil/storm
"regime" question asked inside this box gets the same answer: storage, because the box enforces it.

## 2. Consequences, case by case

- **B0's purpose is untestable here.** The classifier asks "is this case storage-dominated?" — in
  this box the answer is structurally yes for every case. The loam battery (41/41 frames, clean)
  shows the signature: rung spread 0.00 pp across a 1000× fill-permeability range — but that is
  the box speaking, not the soil. Benefit shortfall (Δvol 0.146 vs the trench's own 0.200 m³
  storage, −27 %) is the box-fill contamination the Codex #9 audit was registered to catch. It did.
- **The clay short-intense case is solver-invalid on top** — with a corrected mechanism note
  (2026-07-06, second look): the storm phase dt-collapsed at t = 0.0675, at about the moment the
  box filled — but E1's banked baseline COMPLETED at the same full saturation with rain continuing
  (at 0.5 m/d), so full-box + rain is NOT structurally fatal (pond + overland runoff carry it).
  The differentiator is the DOUBLED intensity (1.0 m/d) on the saturated state — a solver stiffness
  pocket of the known class, not a physical singularity. The recession phase restarted from the
  truncated state and mislabeled its time axis (its frames assume the storm completed). The stalled
  flag caught it (storm_reached 0.0675 < 0.95 × 0.15); the numbers were never accepted. Intense
  rain cases anywhere in Phase B carry a pre-registered solver ledger (SUBSTEPS 20 → SMG).
- **E1's banked headline (−41.1 pp per meter of width) STANDS, with an interpretive addendum:**
  the delta is the trench's own air volume (the coarse fill drains far below the water table's
  retention, so the trench adds ~0.19–0.23 m³ of air the matrix lacks), captured once per storm —
  exactly the registered "storage-dominated, supply-limited, unit-cell scope" framing. What
  sharpens: the BASELINE partition is box-controlled, and E1's Ks-independence is in part
  box-enforced (all fills fill, given time) — extrapolation beyond the unit cell was already
  fenced, and stays fenced.
- **B1 inherits the wall for 4 of its 5 registered boundaries:** intake-limited (2.0 m/d) and the
  two-storm sequence hit the saturated-box singularity; WT-rise is trivially "the box fills";
  soil-intake competition cannot express as a rate. Only the rain-capped boundary (0.03 m storm)
  is marginally viable. Running B1 as registered would produce box artifacts, not physics.

## 3. Decision point (Arik): where should Phase B live?

- **(A) Deepen the box / lower the water table** — buys air, keeps the pure-storage archetype;
  clay's retention curve limits how much air depth can buy (~0.7–1 m³ per extra meter of clay);
  storms must still shrink; the singularity returns whenever a storm exceeds the (larger) bathtub.
- **(B) Re-open the downhill groundwater face** (the old lateral-drain boundary) — restores an
  exit, but that face is the documented artifact source for feature deltas; would need its own
  control battery to trust again.
- **(C) Move Phase B onto the VALIDATED conveyance construction (the outlet pad)** — the domain
  has a working, metered exit (no saturation wall: A2's 11 runs all closed their books at 0.6 d
  storms); soils and storms express as rates (intake vs conveyance vs supply); the Phase-B
  questions become "how much does the feature capture and deliver, per soil and storm" — the
  venture-relevant generalization. The storage rule stays testable INSIDE the same construction
  via the outlet-amputated control (sb3 reproduced Δ ≈ S_drain to 3 %). B0/B1 would be
  re-registered on this construction.
- **(D) Hybrid** — tiny storms in the closed box for pure-storage claims; everything else on C.

**Recommendation: (C)** — one validated construction, both regimes accessible (amputated-outlet
control = the storage leg), no known artifact surfaces, same run costs. Roadmap §Phase B would be
re-registered accordingly (Codex design pass before the re-registered battery, per standing rule).

**★ DECISION (Arik, 2026-07-06): "proceed with C"** — Phase B re-registered on the pad
construction: `docs/plans/2026-07-06-phaseB-pad-reregistration.md` (B0′ storage-identity legs via
amputated outlets + mild-contrast licensing restricted to storage quantities; B1′ five boundaries
translated to capture/delivery observables, incl. the two-storm REGENERATION prediction — the
outlet drains the vessel between storms, inverting the closed-box one-shot rule).
