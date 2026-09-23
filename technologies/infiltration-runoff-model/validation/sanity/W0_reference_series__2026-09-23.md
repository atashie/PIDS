# W0 — reference series regenerated natively and archived — RECORD (2026-09-23)

**Plan:** rev. 3 §6 W0 (restated for local execution). **Machine:** this Mac, native ParFlow v3.15.0
(`parflow/LOCAL-MAC.md`). **Driver:** `parflow/cases/run_reference_set.py` (tag → environment
inversion round-trip-checked against the deck's own tag rule, 47 tests); **extractor:**
`parflow/cases/extract_reference_series.py` (15 tests). **Output:** `validation/sanity/reference_series/`
— one small npz per run (1-D series + metadata, 47 files, ~1 MB) and `MANIFEST.md` with the
banked-vs-extracted checks.

## 1. Verdict

46 reference decks (FO spike, FO-SS battery, A2 conveyance ladder, B′ pad batteries incl. two-storm,
RC drywell) were rerun natively in about one hour of wall-clock (three at a time; 0.2–1 min each for
the 3 × 4 m boxes, 2–54 min for the 3 m-deep RC columns). **45 of 46 reproduce the binding records'
numbers**: 45 runs now carry banked checks in the manifest (the FO-SS battery's CQ and baseline edge
values were added after the adversarial review, W0-4), all ladder targets to ≤ 0.4 %, most to ≤ 0.1 %;
the two 0.002×-class amputated-trench deliveries differ by 0.07 and 0.19 L (−2.3 % of 0.0028 m³,
+4.6 % of 0.0040 m³ — outside their print precision, negligible in volume). The 46th
(`bp1_2s_base_REJECTED`) has nothing to check against and `bp1_wt_base` is the one stall (§2):

| target | banked | regenerated |
|---|---|---|
| fo7 CQ/S_drain (dead-flat open toe) | 12.64 | 12.64 (0.01 %) |
| fo6 CQ | 2.838 m³ | 2.837 |
| fo9 CQ (one clay row) | 0.0063 | 0.00625 (0.8 %) |
| A2 CQ ladder | 0.038 / 0.208 / 1.654 / 3.087 | 0.0386 / 0.208 / 1.655 / 3.086 |
| B′ two-storm open CQ | 1.657 | 1.657 (0.00 %) |
| RC clay dry ref recharge | 2.770 | 2.771 (0.01 %) |

So the native build is answer-invariant with the container to 0.02–0.4 % on every completing case,
and the archived series carry the records' realizations. It is NOT the same solver in its stall
envelope: three decks stalled at ss20 natively where the container completed at ss5, and one
(`bp1_wt_base`) fails natively at every lever (§2). Stalls are build-specific; they must not be read as
physics.

## 2. Solver-lever bookkeeping (native build)

- All runs at `PF_SUBSTEPS=20` (the registered answer-invariant lever). Three stalled at ss20 where the
  container's ss5 realization had completed (fo9, bp0_loam_amp864, bp1_wt_base): stall pockets are
  lever- and build-specific, as the records warned. fo9 and bp0_loam_amp864 completed at ss5 and match
  their banked numbers.
- **bp1_wt_base** (bare clay, 1.2 d storm, pad baseline): natively the STORM dies at 0.06–0.07 d at
  every lever (ss20: 2 frames; ss5: `Total Timesteps: 2`, and its frames 1–2 were the ss20 attempt's
  leftover dumps in the same directory; SMG: 64 steps to 0.073 d), after which the deck ran the full 0.3 d
  recession from that state — so the archived "43 frames" are 3 storm frames + 40 recession frames from
  a 0.06 d state, not a half-completed storm. The container completed it 81/81 at ss5. It is a
  series-only reference (the B′ WT-rise boundary), not a ladder target; the manifest keeps it STALLED and
  it must not be used. This is the same bare-clay class the B′ record fenced for the two-storm baseline
  (§4 there). Build-specific (HYPRE 3.2 here), not investigated.
- **Provenance (review W0-3):** the substep lever was not stored in the summaries at the time of this
  regeneration; the levers above are from the driver logs (`~/parflow-runs/trench_v1/logs/*.log`, first
  line = the environment; `reference_set*.log`). The deck now saves `substeps`, `rec_precond`,
  `phases_reached` and `phases_complete` in every summary, the extractor archives them, and the manifest
  shows the lever (`n/a (pre-2026-09-23 deck)` for these files).
- **Hygiene (review W0-7):** the deck used to restart its recession from the highest-numbered dump in the
  directory and read every dump present, so a rerun in a used directory inherited stale frames. Both
  drivers now clean `runs/<tag>` before a run, the deck reads only dumps newer than its own `.pfidb`,
  and it stamps each phase's reached time from the ParFlow log (a phase short of its StopTime marks the
  summary stalled).
- Set-aside realizations stay in `~/parflow-runs/trench_v1/summaries/` prefixed `STALLED_ss20_` /
  `STALLED_ss5_`; the archived series come only from clean realizations.

## 3. What the series hold (per run; `extract_reference_series.py` docstring)

`times`, `cum_rain`, `W_soil`, `pond`, `pond_trench`, `edge_cum`, `vessel_V`, `vessel_S`, `cq_cum`,
`intake_cum` (= vessel rise + metered delivery: the standalone V1 forcing), pad lanes, `recharge`
(RC), stall flag, and every geometry / forcing / solver metadata field the ladder needs (`meta_*`).
Fields are the records' own meters (`feature_analysis`, `fo_report`, `spike_a0_analyze`), never
re-derived.
