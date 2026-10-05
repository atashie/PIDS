# W4b-1i — the early-storm deficit by region and pathway (2026-10-05)

**Prereg.** `docs/plans/2026-10-04-W4b-1i-early-storm-deficit-prereg.md` (`34bf94f`, committed before any build or run).
§7 has two deviations: the control reruns (`6d0821b`) and the report-only depth item (`2823baa`, with an addendum).

**Authority.** Arik, 2026-10-04: "Proceed with a then c". Choice (a), the scoped baseline, is adopted in
`docs/plans/2026-10-04-scoped-baseline-M23-M26.md` (`0bd82ab`). This package is choice (c).

**Archive.** `~/parflow-runs/w4b1i/`:
- `W4b1i_E.json` (every number below, unless another source is named);
- `W4b1i_gates.json`;
- `W4b1i_ctl_<lv>.json` and `ctl_<lv>/` (the control reruns);
- the logs.

The dense reference (`~/parflow-runs/w4b1g/T_dense`) and the D m26 runs (`~/parflow-runs/w4b1h/D_m26_<lv>{,_ctl}`) were
read only.

**Units and signs.**
- Volumes in L. Every value is cumulative from t = 0. "Paired" = feature − control on one side; Δ = represented −
  resolved of the paired values.
- FP is the footprint (the represented sump column, rows 0–20; the resolved fill box), every layer. OUT is the rest of
  the domain.
- I is the net intake from the land surface. Lateral flow is + out of FP. E is + network → soil.

## 0. Verdict

1. **The early deficit is generated outside the footprint, by displacement, and held inside it.** All three registered
   predictions hold at every level. The L4 readings at 0.129 d:
   - D_all = −32.39 L.
   - **R-where = "outside":** ΔI_FP = +30.42 L, ΔI_OUT = −64.28 L, s_OUT = 1.90.
   - **R-out = "displacement":** the extra supply into OUT is +63.11 L, the outside storage differs by only −1.17 L,
     and the lateral share is 0.98.
   - **R-store = "footprint storage":** ΔS_FP = −32.70 L; the share is 0.965.
   - L1 and L2 read the same, and so does 0.1005 d at every level.
2. **What happens.**
   - **The represented network takes more from the surface than the resolved fill**, by 30 L, with no spill and no
     return before 0.140 d. But by 0.129 d it has sent 63.1 L through the exchange into the soil beside it.
   - **That soil then takes 64 L less from the land surface.** Against its control, the represented outside takes
     −11.5 L from the surface while receiving +64.9 L laterally.
   - **The resolved fill does the opposite.** Its top layer draws 51.2 L laterally from the soaked topsoil and loses
     50.8 L through its walls below the top. The net is −0.5 L: a conduit from topsoil to subsoil.
   - **So the resolved outside soil, drained near the surface, takes 52.8 L more from the surface than its control.**
     Both outside regions end up holding the same extra storage (+54.5 vs +53.4 L). It came from the surface on one
     side and from the network on the other.
3. **The pathway that matters early is the trench's top layer** (post hoc, labelled). Of the +63.1 L supply
   difference at 0.129 d:
   - +51.5 L is the resolved top-layer lateral inflow, which the represented side lacks (+0.25 L);
   - +12.4 L is the represented below-top export exceeding the resolved one (63.1 vs 50.8 L).
4. **These causes are ruled out for this deficit:**
   - **Capture timing:** capture starts at 0.020 d, and the represented footprint out-takes the fill at the surface.
   - **Spill or return:** none before 0.140 d.
   - **M26's transient:** the footprint's shortfall is 26.3 L below the top and 7.0 L in the top layer.
5. **Gates:** G-ctl, G-parts, G-books, G-src, G-walls and G-close (at t* on every level) all pass. The control reruns
   reproduce the archived controls bit for bit.

## 1. The readings at the common times (L4; L1 and L2 in §2)

| t, d | D_all | ΔI_FP | ΔI_OUT | ΔI_FP + ΔI_OUT (G-close) | R-where | ΔS_FP | ΔS_OUT | ΔSupply_OUT | R-out | R-store |
|---|---|---|---|---|---|---|---|---|---|---|
| 0.0495 | −2.31 | +1.89 | −5.16 | −3.27 (fails) | not readable | −16.70 | +13.43 | +18.59 | displacement | not readable |
| 0.1005 | −19.74 | +19.35 | −40.82 | −21.47 (passes) | outside (1.90) | −29.35 | +7.87 | +48.69 | displacement (1.19) | footprint storage (1.37) |
| **0.129** | **−32.39** | **+30.42** | **−64.28** | **−33.87 (passes; −1.48)** | **outside (1.90)** | **−32.70** | **−1.17** | **+63.11** | **displacement (0.98)** | **footprint storage (0.965)** |
| 0.1995 | +3.44 | +79.19 | −77.08 | +2.11 (fails) | not readable | +3.13 | −1.01 | +76.06 | displacement | not readable |
| 0.6 | +1.98 | +151.66 | −150.83 | +0.83 (fails) | not readable | +1.71 | −0.88 | +149.95 | displacement | not readable |

- **0.129 d is the registered time.** Its G-close difference (−1.48 L, 4.6 % of D_all) is the storage and lane meters'
  disagreement. The per-run closures at 0.129 d are −0.90 / −0.26 L resolved (feature / control) and −0.92 / −1.77 L
  represented, out of 929 L of rain.
- **At 0.0495, 0.1995 and 0.6 d, |D_all| is a few litres.** The relative G-close fails there. That is the rule working,
  not a finding.
- **The storm-total pattern holds from 0.1 d to rain-off:** ΔI_FP ≈ −ΔI_OUT, growing to ±151 L with the circulation.
  The outcome reverses sign between 0.129 and 0.1995 d, once both footprints are full.

**The paired sides at 0.129 d** (feature − control):

| | resolved | represented | Δ |
|---|---|---|---|
| FP surface intake | +155.11 | +185.52 | +30.42 |
| OUT surface intake | **+52.79** | **−11.49** | −64.28 |
| FP storage (+ V + pending) | +153.36 | +120.66 | −32.70 |
| OUT storage | +54.54 | +53.37 | −1.17 |
| supply into OUT (lateral + E) | +1.75 | +64.86 | +63.11 |

## 2. Every level at 0.129 d

| | L1 | L2 | L4 |
|---|---|---|---|
| D_all | −32.11 | −31.78 | −32.39 |
| ΔI_FP / ΔI_OUT | +28.11 / −61.83 | +30.03 / −63.31 | +30.42 / −64.28 |
| G-close difference | −1.61 | −1.50 | −1.48 |
| R-where (s_OUT) | outside (1.83) | outside (1.90) | outside (1.90) |
| R-out (lateral share) | displacement (0.92) | displacement (0.96) | displacement (0.98) |
| R-store (share) | footprint storage (0.84) | footprint storage (0.92) | footprint storage (0.965) |
| E to 0.129 d | 56.29 | 60.58 | 63.10 |
| pond on the footprint | 11.02 | 5.66 | 2.89 |

The footprint's pond depends on the level (11.0 / 5.7 / 2.9 L). It sits inside FP's storage, and the readings agree
across levels regardless.

## 3. The footprint's disjoint budget (feature runs; resolved = dense amp864, represented = D m26 L4)

| L | t | surface → FP | top storage (+ pond) | top-layer lateral (+ out) | cut (top → below) | below-top storage | below-top out (resolved walls; represented E) |
|---|---|---|---|---|---|---|---|
| resolved | 0.0495 | 28.43 | 5.01 | −7.39 | 30.00 | 32.23 | −1.42 |
| represented | 0.0495 | 30.24 | 9.62 + 1.37 | +0.40 | 18.84 (capture) | 9.25 | +9.59 |
| resolved | 0.1005 | 130.33 | 6.16 | −37.06 | 160.73 | 135.65 | +25.58 (6–14 +12.23, 0–5 +13.35) |
| represented | 0.1005 | 149.73 | 9.62 + 2.35 | +0.30 | 137.46 | 100.00 | +37.46 |
| resolved | **0.129** | **204.25** | 19.48 | **−51.24** | 235.97 | 185.25 | **+50.75** (6–14 +23.21, 0–5 +27.54) |
| represented | **0.129** | **234.83** | 9.62 + 2.89 | **+0.25** | 222.07 | 158.97 | **+63.10** (all wet) |
| resolved | 0.1995 | 208.58 | 24.37 | −55.55 | 239.32 | 185.42 | +53.75 |
| represented | 0.1995 | 288.24 | 9.62 + 3.11 | +0.14 | 436.53 − return 161.16 | 200.45 | +74.92 |
| resolved | 0.6 | 140.79 | 24.37 | −75.72 | 191.73 | 185.42 | +6.14 (6–14 −12.84, 0–5 +18.98) |
| represented | 0.6 | 295.53 | 9.62 + 2.05 | −0.47 | 1,570.41 − return 1,286.08 | 200.09 | +84.24 |

- **Below the top, the resolved fill is full by 0.129 d** (185.25 of its final 185.42 L). The represented vessel is
  then 79 % full.
- **Fill timing.** The fill holds 50 % / 90 % of its rain-off rise at 0.083 / 0.125 d. The footprint (vessel + top
  cells) reaches the same at 0.097 / 0.137 d, and the vessel alone at 0.102 / 0.137 d.
- **Water level below the footprint's mean surface** (deviation 2's addendum):

  | t, d | 0.0495 | 0.1005 | 0.129 | 0.1995 |
  |---|---|---|---|---|
  | resolved, m | −0.626 | −0.313 | −0.079 | −0.039 |
  | represented, m | −0.624 | −0.333 | −0.143 | −0.005 |

- **Early in the storm the resolved fill loses through its deeper walls** (+50.8 L below the top by 0.129 d). It regains
  44.6 L of that by rain-off (+6.1 L net). The represented exchange only grows: +63.1 → +84.2 L.
- **Represented event times** (L4): first capture 0.0200 d, first exchange 0.0208 d, first spill 0.1405 d, first
  return 0.1412 d.

## 4. Gates (`W4b1i_gates.json`)

| gate | result |
|---|---|
| G-ctl (deviation 1) | the reruns reproduce the archived controls bit for bit (max \|Δp\| = max \|ΔS\| = max \|Δlane\| = 0) at L1 / L2 / L4: 252 / 502 / 1,001 chunks, no retries; 32 / 59 / 123 s |
| G-parts | at 0.6 d the region storages reproduce `W4b1h_D_storage.json` (each level, feature and control) and `W4b1g_review_storage.json` (amp864, base) to 1e-9 m³ |
| G-books | the cumulative books at 0.6 d reproduce `w4b1e_timing.books`' storm values to 1e-9 m³ |
| G-src | OUT's sources = the booked exchange (e.g. L4 84.2365 L each); FP's = −(captured − return) (L4 −284.3306 L), each to 1e-8 m³ |
| G-walls | the resolved fill's interior lateral flow to 0.6 d = I-2's FT + FB walls (−69.585 L) to 1e-9 m³. The row-0 face is on the domain boundary and carries nothing |
| G-close | at 0.129 d: −1.61 / −1.50 / −1.48 L against 10 % of \|D_all\| (3.2 L) |

There is no domain-boundary subsurface flow (ΔB_OUT = 0.000).

## 5. Deviations (prereg §7)

1. **The represented controls had no face velocities.** They were re-run once with velocity output into fresh
   directories, on their archived schedules, under G-ctl, which passes bit for bit. Logged before the build of that
   piece and before any reading.
2. **The vessel's depth (report-only)** is computed from the segments' own law, not from `seg_head`, which is the
   wall's head. Logged before the stage ran. An addendum, logged after the values were seen, converts both sides to
   the level below the footprint's mean surface. No rule reads it.

## 6. What this establishes, what it does not, and the next choices

**Established (registered readings, every level):**
- V2b's early deficit is a **contact-pathway error**. It is not capture timing, not spill or return, and not M26.
- It is generated **outside** the footprint, in the land-surface intake of the soil beside the trench. It is held
  **inside** the footprint, as a slower-filling vessel.
- **The mechanism is displacement.** The network's exchange into the near-trench soil replaces infiltration there. The
  resolved fill instead drains the topsoil laterally through its top layer and passes that water to the subsoil.

**Post hoc, labelled:**
- **The missing top-layer lateral inflow** (the soaked topsoil into the trench's top) carries about 82 % (51.5 L) of
  the supply difference at 0.129 d.
- **The represented below-top export's excess** carries the rest (12.4 L).
- **This is the same top-layer pathway** that I-2 found over the whole storm (−75.7 L resolved, −0.5 L represented).
- **It runs the same direction as C1-on's filling,** where the resolved soil above the fringe fed the fill (−7.09 L,
  W4b-1h record §10.1).

**Not established:**
- **The form of a correction.** Any candidate must take water from the soaked topsoil into the trench's top layer
  before the vessel fills. The network must own that water: it is capture by another route. It also needs a predictive
  rule, not the resolved history.
- **Whether a corrected top-layer pathway also fixes the mid-storm overshoot** (+2.3 L at L4, chunk-sensitive) or the
  later band reversal.
- **Transfer** to the contour box or to other storms.

**The next choices (Arik's call):**
- **(b) One registered candidate, M27: a top-layer lateral inflow into the network.**
  - It moves the soaked topsoil beside the trench into the network, through the trench's top layer, with the network as
    the owner.
  - It would be developed on C1 (where L located the related above-fringe pathway), with its rule and matched meters
    frozen there.
  - Then it would be tested once on V2b at L1 / L2 / L4 against this package's budget and the registered outcome
    metrics, with H1–H5 untouched.
  - The registered prediction would be that it removes most of the 0.129 d deficit without moving the end arrest out of
    T′.
- **(d)** V4 / V8 and the sparse closure on the scoped baseline, with this deficit named as a contact-pathway
  limitation.
- **Or both,** in sequence.

## 7. Cost and reproduction

**Awake compute:** about 6 min (the control reruns 214 s, stage E 150 s), against the 1 h ceiling.

```
PARFLOW_DIR=~/parflow/install .venv/bin/python parflow/cases/w4b1i.py --stage ctl --out ~/parflow-runs/w4b1i
.venv/bin/python parflow/cases/w4b1i.py --stage E,W4b1i_summary --out ~/parflow-runs/w4b1i
```

## 8. What was built and the suites

- **`parflow/cases/w4b1i.py`:**
  - the regions and their faces, one owner each (`region_faces`);
  - the trapezoid with A2's initial rule (`cumulate`);
  - the identity (`region_intake`);
  - the cumulative books (`cum_books`);
  - the readings' rules;
  - the control reruns with G-ctl;
  - stage E and the evaluator.
- **`network/tests/test_w4b1i.py`:** 8 tests.
- **Suites:** `test_w4b1i.py` + `test_w4b1h.py` 23 passed; cases 207 passed. No library code changed.
