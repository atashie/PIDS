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
numbers to within the print precision** (most to ≤ 0.1 %, all ladder targets ≤ 0.4 %; the two
0.002×-class amputated-trench deliveries to 2–5 %, i.e. within their own print precision):

| target | banked | regenerated |
|---|---|---|
| fo7 CQ/S_drain (dead-flat open toe) | 12.64 | 12.64 (0.01 %) |
| fo6 CQ | 2.838 m³ | 2.837 |
| fo9 CQ (one clay row) | 0.0063 | 0.00625 (0.8 %) |
| A2 CQ ladder | 0.038 / 0.208 / 1.654 / 3.087 | 0.0386 / 0.208 / 1.655 / 3.086 |
| B′ two-storm open CQ | 1.657 | 1.657 (0.00 %) |
| RC clay dry ref recharge | 2.770 | 2.771 (0.01 %) |

So the native build and the container are the same solver to the digit on the reference science, and
the archived series carry the records' realizations.

## 2. Solver-lever bookkeeping (native build)

- All runs at `PF_SUBSTEPS=20` (the registered answer-invariant lever). Three stalled at ss20 where the
  container's ss5 realization had completed (fo9, bp0_loam_amp864, bp1_wt_base): stall pockets are
  lever- and build-specific, as the records warned. fo9 and bp0_loam_amp864 completed at ss5 and match
  their banked numbers.
- **bp1_wt_base** (bare clay, 1.2 d storm, pad baseline) stalled at both ss5 and ss20 natively (43 of 81
  frames; the container completed it at ss5). It is a series-only reference (the B′ WT-rise boundary),
  not a ladder target. Rerun at SMG: also stalled (43 of 81 frames). It is therefore outside the native
  build's solver envelope at ss5, ss20 and SMG — the same bare-clay class the B′ record fenced for the
  two-storm baseline (§4 there). The manifest keeps it STALLED; its archived series ends at frame 43 and
  must not be used as a target. Container-vs-native difference noted (HYPRE 3.2 here), not investigated.
- Set-aside realizations stay in `~/parflow-runs/trench_v1/summaries/` prefixed `STALLED_ss20_` /
  `STALLED_ss5_`; the archived series come only from clean realizations.

## 3. What the series hold (per run; `extract_reference_series.py` docstring)

`times`, `cum_rain`, `W_soil`, `pond`, `pond_trench`, `edge_cum`, `vessel_V`, `vessel_S`, `cq_cum`,
`intake_cum` (= vessel rise + metered delivery: the standalone V1 forcing), pad lanes, `recharge`
(RC), stall flag, and every geometry / forcing / solver metadata field the ladder needs (`meta_*`).
Fields are the records' own meters (`feature_analysis`, `fo_report`, `spike_a0_analyze`), never
re-derived.
