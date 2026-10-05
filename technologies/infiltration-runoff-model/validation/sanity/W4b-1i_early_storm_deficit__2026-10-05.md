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
   > **Review 2026-10-05 (§9.2):** corrected. Every reading holds at every level **at 0.129 d**. At 0.1005 d, R-out
   > and R-store read the same at every level, but R-where is readable only at L4. L1 and L2 fail G-close there
   > (−2.279 against 1.981 L allowed; −1.933 against 1.926 L), so their R-where is "not readable". The registered
   > result at t* is unaffected.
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
   > **Review 2026-10-05 (§9.1):** recomputed on a consistently paired basis. The split is **+51.178 L at the top and
   > +11.932 L below it** (including the exchange). The 51.5 + 12.4 above used feature-only components against a paired
   > total. This is an accounting decomposition, not a predicted effect. Restoring the top-layer route would change the
   > other fluxes too, so neither number says a correction would recover 51 L, or 82 % of the outcome error.
4. **These causes are ruled out for this deficit:**
   - **Capture timing:** capture starts at 0.020 d, and the represented footprint out-takes the fill at the surface.
   - **Spill or return:** none before 0.140 d.
   - **M26's transient:** the footprint's shortfall is 26.3 L below the top and 7.0 L in the top layer.
   > **Review 2026-10-05 (§9.1):** narrowed. A budget on one coupled trajectory is not an intervention. It excludes
   > less than this list claimed:
   > - **Spill and return** are excluded as direct losses before t*.
   > - **A net shortage of surface intake into FP at t*** is excluded. A wrong capture history or delivery lag is not.
   >   Either can change the vessel head, the exchange and the outside intake. Pending at t* (8.884 / 5.554 / 2.832 L)
   >   is already inside FP's storage, so delivering it sooner cannot simply add to that budget. Any effect would come
   >   through the dynamics.
   > - **M26 is not excluded.** The deficit's location below the top does not rule out M26's storage–head law, and head
   >   drives the wall exchange. At the archived L4 segment inventories, M26 raises the vessel's mean level above the
   >   porosity law's by 14.5 mm at 0.1005 d (97.687 L) and 23.2 mm at t* (156.139 L). These are algebraic comparisons,
   >   not counterfactual runs.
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

> **Review 2026-10-05 (§9.4):** a stable outcome and stable readings do not make the components converged. At 0.129 d
> (L1 / L2 / L4), in L:
> - captured: 211.33 / 218.84 / 222.07;
> - vessel: 146.15 / 152.71 / 156.14;
> - pending: 8.88 / 5.55 / 2.83;
> - exchange: 56.29 / 60.58 / 63.10;
> - the paired supply difference: 56.58 / 60.70 / 63.11. Its below-top part moves (5.13 / 9.42 / 11.93); its top part
>   does not (51.45 / 51.28 / 51.18).
>
> Compensating internal changes exist at the time used to diagnose the error.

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

> **Review 2026-10-05 (§9.5):** G-close cancels the interior lateral flow by construction. It cannot on its own
> establish the regional split. Two independent checks support the split:
> - G-walls integrates the native wall velocities.
> - The printed top-face fluxes, a different storage boundary, give the same direction: paired ΔFP / ΔOUT of
>   +27.58 / −62.47 L at L4, t*.
>
> I includes the pond change, so it is a net intake into the subsurface-and-pond region, not infiltration alone. At L4,
> t*, the paired outside pond differs by only −0.656 L.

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
  > **Review 2026-10-05 (§9.1):** narrowed. Established: spill and return are not direct losses before t*, and FP is
  > not short of net surface intake at t*. Capture history or delivery lag, and M26's storage–head law, are **not**
  > excluded: they act through the vessel head and the exchange. "Contact-pathway error" is the leading target, not a
  > unique cause.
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
  > **Review 2026-10-05 (§9.3):** wrong target cited. The −7.087 L is C1-on's above-fringe contribution **below** the
  > top layer. C1-on's **top-layer** lateral flow is in `W4b1g_review.json` → `contact`. Rain-on filling gives −20.815 L,
  > nearly all through above-fringe cells (−20.824 L dry, +0.009 L wet). That is the matched development target.
  >
  > The 82 % and 12.4 L above carry §0.3's correction: they are 51.18 / 11.93 L on the paired basis.
  >
  > **Continuation 2026-10-05 (§9.8):** the "matched development target" is withdrawn. W4b-1j stage R re-ran C1 at
  > Δx/2 and Δx/4, and this meter read −20.815 / −31.973 / −52.093 L (`W4b1j_R.json`). On the ponded side it is a
  > grid-scale split of edge run-on between the corner and the fill's surface. The trench's total intake does not move.
  > - **By analogy (labelled, W4b-1j §6),** the 51 L route above is the same kind of split.
  > - **What survives refinement on C1** is the pooled trench intake. On V2b at t* it is about 21 L short
  >   (255.49 resolved vs 234.58 L represented). The excess below-top export (12.4 L on the feature-only basis,
  >   11.93 L paired) is a separate part.

**Not established:**
- **The form of a correction.** Any candidate must take water from the soaked topsoil into the trench's top layer
  before the vessel fills. The network must own that water: it is capture by another route. It also needs a predictive
  rule, not the resolved history.
  > **Review 2026-10-05 (§9.3):** sharpened.
  > - **The resolved top layer is unsaturated while the inflow arrives.** Its mean hydraulic head sits 431 / 137 /
  >   0.5 mm above the saturated fill's at 0.0495 / 0.1005 / 0.129 d. At 0.1005 d its saturation is 0.287–0.474 and
  >   its median pressure −0.148 m, against +0.00019 m in the neighbouring topsoil.
  > - **So feeding the vessel's hydrostatic head directly could overstate the early gradient.** A candidate needs a
  >   predictive contact-pressure rule, vertical delivery and storage accounting, and single ownership against the
  >   host's open top cells.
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

> **Review 2026-10-05 (§9.6):** (b) is revised in §9.6. Its development target is C1's top-layer meter, not the
> above-fringe below-top group: W4b-1h's review withdrew "L located". The candidate must meet §9.3's requirements.
> - **"Most of the deficit" needs a number**, fixed at registration.
> - **Component histories are read beside the endpoint.**
> - **H3 (the amp864 storm) is confirmation, not independent held-out evidence.** That history has informed the
>   mechanism choice.
>
> **Continuation 2026-10-05 (§9.8):** M27 is held. W4b-1j took up the revised (b), and its registered first stage
> read decision (iii) before any build. The reviewer's continuation note holds M27 "pending assessment of reference
> resolution and suitable aggregate targets".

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

> **Review 2026-10-05 (§9.5):** two latent evaluator defects were fixed, without changing a reading:
> - The reading rules now guard their own ratios. An all-zero state reads "not readable" instead of raising.
> - The stop gates (G-ctl, G-parts, G-books, G-src, G-walls) are now enforced before any reading. `evaluate` returns
>   `predictions: null` with `invalid` set when one of them failed.
>
> The guarded rules reproduce all 15 archived readings exactly (3 levels × 5 times). +8 tests (16 in
> `test_w4b1i.py`).

## 9. Codex review integration (2026-10-05)

**The review.** `validation/sanity/W4b-1i_critical_review__2026-10-05.md` (untracked, like every review file).

**How it was integrated.**
- One new read-only stage, `w4b1i.py --stage review`, recomputed every number in the review from the archives. It
  wrote `W4b1i_review.json` beside the cited archives in 1 s. No native solver ran.
- **Readings identity:** the guarded reading rules (§9.5) reproduce every archived reading in `W4b1i_E.json` exactly,
  at 3 levels × 5 common times.
- No gate, registered reading, prediction, target or cited archive changed. Corrections to the text above are marked in
  place ("Review 2026-10-05"), with the original wording kept.

**Disposition.** No pushback on the facts: every value reproduces. One addition from the same archive: the paired
top-layer part is level-invariant and the below-top part is not (§9.4).

| # | review finding | reproduced | disposition |
|---|---|---|---|
| 1 | the causal exclusions are stronger than a budget on one trajectory allows; the 51.5 / 12.4 split mixes bases | yes: pending, M26's 14.5 / 23.2 mm, 51.178 / 11.932 L | accepted. §0.3, §0.4 and §6 narrowed (§9.1) |
| 2 | "0.1005 d at every level" contradicts the archived G-close | yes | accepted. Corrected to "every level at 0.129 d; L4 also at 0.1005 d" (§9.2) |
| 3 | M27 needs the unsaturated top layer's pressure, not just a destination | yes: 431 / 137 / 0.5 mm, S 0.287–0.474, −0.148 vs +0.00019 m | accepted. The requirements are in §9.3 |
| 4 | the matched C1 target is the top-layer meter, not the −7.087 L | yes: −20.815 / −1.124 / +0.296 / +0.003 L | accepted. §6's citation corrected (§9.3) |
| 5 | a stable outcome is not converged components | yes, every value | accepted (§9.4) |
| 6 | I includes the pond; G-close cancels L; two evaluator defects | yes: pond −0.656 L, printed +27.58 / −62.47 L | accepted. Both defects fixed, with no reading changed (§9.5) |
| — | the practical next package | — | accepted as the revised (b). H3's status is noted (§9.6) |
| cont. | continuation note at `4ce2f33`. W4b-1j supersedes the top-layer flux as a fixed development target, so M27 is held pending reference resolution and aggregate targets | the reviewer's 31 tests rerun here: 31 passed | accepted. M27 held; §6, §9.3 and §9.6 marked (§9.8) |

### 9.1 What the budget excludes, and the split (review §1)

**The paired supply split** (`W4b1i_review.json` → `paired`; L, + = more into OUT on the represented side):

| | L1 | L2 | L4 |
|---|---|---|---|
| top layer, 0.1005 d | +37.305 | +37.196 | +37.134 |
| below the top (incl. the exchange), 0.1005 d | +5.919 | +9.797 | +11.560 |
| top layer, 0.129 d | **+51.449** | **+51.276** | **+51.178** |
| below the top (incl. the exchange), 0.129 d | +5.127 | +9.419 | +11.932 |
| supply difference, 0.129 d | +56.576 | +60.696 | +63.110 |

- This is an accounting decomposition. It is not the effect of restoring the top-layer route, which would change the
  other fluxes too.
- §0's 51.5 + 12.4 L used feature-only components against the paired total. The paired values replace them; the
  conclusion does not change.

**What the budget excludes at t*:**
- **Spill and return as direct losses.** Their cumulative volumes are zero before t*.
- **A net shortage of surface intake into FP.** ΔI_FP is +28.1 to +30.4 L at every level.

**What it does not exclude:**
- **Capture history or delivery lag.** Either can change the vessel head, the exchange and the outside intake.
  - Pending at t* is 8.884 / 5.554 / 2.832 L at L1 / L2 / L4.
  - It is already inside FP's storage, so delivering it sooner cannot simply add to FP's budget. Any effect would come
    through the dynamics.
- **M26's storage–head law.** The table compares the vessel's L-weighted mean level under M26 (the chain on S_eff)
  with the porosity law's (the chain on S_drain = 0.21 m³), at the archived segment inventories.
  - Source: `W4b1i_review.json` → `M26_head_shift`.
  - These are algebraic comparisons, not counterfactual runs.

  | t, d | L1: V, L → shift, mm | L2 | L4 |
  |---|---|---|---|
  | 0.0495 | 3.390 → +0.50 | 6.107 → +0.91 | 7.969 → +1.18 |
  | 0.1005 | 89.142 → +13.25 | 95.206 → +14.15 | 97.687 → **+14.52** |
  | 0.129 | 146.151 → +21.73 | 152.709 → +22.70 | 156.139 → **+23.21** |
  | 0.1995 | 198.744 → +29.55 | 198.781 → +29.55 | 198.781 → +29.55 |

  - A higher level at the same inventory steepens the wall gradient, which drives the exchange.
  - At t* the represented level is still 64 mm below the resolved fill's (§3: −0.143 vs −0.079 m).
  - Neither fact sets M26's share of the deficit. It is untested.

**The interpretation:** the budget identifies two leading correction targets: the missing top-layer route and the
excess net export. Capture-history and storage–head interactions remain unresolved. This does not call for another
broad diagnostic before a candidate is tested.

### 9.2 The 0.1005 d claim (review §2)

| level at 0.1005 d | G-close difference, L | allowed, L | R-where | R-out | R-store |
|---|---|---|---|---|---|
| L1 | −2.279 | 1.981 | not readable | displacement (1.05) | footprint storage (1.09) |
| L2 | −1.933 | 1.926 | not readable | displacement (1.15) | footprint storage (1.29) |
| L4 | −1.738 | 1.974 | outside (1.90) | displacement (1.19) | footprint storage (1.37) |

L2's miss is small, but the registered rule applies. §0.1 is corrected. The plan §12 row's "same at L1 / L2 and at
0.1005 d" is corrected the same way in the review's row. The registered result at t* is unaffected.

### 9.3 What a top-layer candidate needs (review §3, §4)

**The resolved top layer** (dense amp864, the fill box's 84 top cells; `W4b1i_review.json` → `top_layer`). The heads are
z + ψ on the resolved grid's datum.

| t, d | top-layer mean head, m | saturated fill head, m | difference, mm | top S range | top median ψ, m | neighbouring topsoil median ψ, m (46 cells) | top cells with ψ ≥ 0 |
|---|---|---|---|---|---|---|---|
| 0.0495 | 0.7650 | 0.3335 | 431.5 | 0.270–0.406 | −0.168 | +0.00009 | 0 |
| 0.1005 | 0.7836 | 0.6464 | 137.2 | 0.287–0.474 | −0.148 | +0.00019 | 0 |
| 0.129 | 0.8810 | 0.8805 | 0.5 | 0.531–0.9995 | −0.047 | +0.00024 | 0 |
| 0.1995 | 0.9206 | 0.9203 | 0.3 | 0.925–1.000 | −0.002 | +0.00035 | 28 |

- **The lateral inflow enters an unsaturated, vertically transmitting top layer.** Its head is not the saturated
  fill's head. The two converge only by 0.129 d.
- **Connecting the soaked topsoil directly to the vessel's hydrostatic head could overstate the early gradient.** This
  is a risk to test, not a finding about a candidate that does not exist.

**C1's matched development target** (`W4b1g_review.json` → `contact`; L, + = out of the fill):

| C1 phase | top layer | of which above the fringe (dry) / wet | below the top (non-regression) | of which above the fringe |
|---|---|---|---|---|
| rain-on filling | **−20.815** | −20.824 / +0.009 | +10.763 | −7.087 |
| rain-on full | −1.124 | −1.703 / +0.580 | −0.835 | 0.000 |
| rain-on drain-down | −0.020 | −0.020 / 0.000 | +0.311 | 0.000 |
| rain-off filling | +0.296 | +0.296 / 0.000 | +74.769 | +2.320 |
| rain-off drain-down | +0.003 | +0.003 / 0.000 | +39.140 | −0.565 |

- **§6 cited −7.087 L**, which is the above-fringe part **below** the top. The top-layer meter is the right target.
  > **Continuation 2026-10-05 (§9.8):** not as a fixed target. W4b-1j stage R found this meter resolution-sensitive:
  > −20.8 / −32.0 / −52.1 L at Δx, Δx/2 and Δx/4.
  > - **The below-top groups stay as non-regression diagnostics, with one qualification.** C1-on's below-top lateral
  >   during wetting is not z-converged either: it doubles at Δz/2 (W4b-1j §6). C1-off's below-top export is
  >   converged (0.8 %).
  > - **The requirements below are unchanged.** They apply to any candidate, whatever its target.
- **Keep the below-top groups as non-regression diagnostics.** Otherwise a lower whole-contact error could hide
  cancellation between a new top inflow and the existing wrong band export, the W4b-1h failure mode.
- **The rain-off reference has a small top flux of the opposite sign.** A one-way topsoil → network candidate must state
  that scope. It is not a validated general top-layer contact.

**What any candidate must specify** (review §3):
- **A predictive constitutive rule** with an explicit contact pressure (a seepage face, a reduced top-layer state, or
  another rule), vertical delivery, and storage accounting. The resolved pressure history may diagnose but not drive.
- **Ownership:**
  - every accepted transfer is subtracted from the host donor once and credited to one network store once;
  - any top-layer inventory sits inside the existing total capacity;
  - the transfer couples to the existing host feedback and donor-availability check.
- **Its relation to the host's open top cells.** In the represented runs those 21 cells are loam (W4b-1h: their
  9.625 L capacity is deducted from V_max). They already exchange laterally and hold water. The candidate must not add a
  parallel lateral path or an uncounted store beside them.
  - Two forms meet this differently, and the registration chooses one:
    - a transfer across the trench's top-layer faces;
    - a drain from those top cells into the vessel, leaving the lateral flow to the host.
  - The second makes the top cells' storage transient, so M26's full-capacity deduction would have to be restated
    under it.
- **The hydrostatic zero-exchange check and the rain-off case** come before any V2b run.

### 9.4 A stable outcome is not converged components (review §5)

At 0.129 d (`W4b1i_review.json` → `paired.<lv>.0.129`; the represented feature run; L):

| | L1 | L2 | L4 |
|---|---|---|---|
| D_all | −32.11 | −31.78 | −32.39 |
| captured | 211.33 | 218.84 | 222.07 |
| exchange | 56.29 | 60.58 | 63.10 |
| vessel | 146.15 | 152.71 | 156.14 |
| pending | 8.88 | 5.55 | 2.83 |
| pond on FP | 11.02 | 5.66 | 2.89 |
| paired supply split, top / below | 51.45 / 5.13 | 51.28 / 9.42 | 51.18 / 11.93 |

- **The outcome and the readings are stable across levels, but the components are not.** Compensating internal changes
  exist at the diagnosis time.
- **The top-layer part is level-invariant** because the represented side has almost no top-layer flow at any level.
  The below-top part tracks the level's exchange.
- **A candidate is assessed on component histories as well as the cumulative outcome:** separate top intake,
  below-top exchange, capture, pending, vessel head and storage, and pond.
- **The endpoint target (T′) stays.** Staying inside it does not show component convergence.

### 9.5 The meter and the evaluator (review §6)

- **I is a residual.** It is the net intake into the combined subsurface-and-pond region, not infiltration alone.
  - At L4, t*, the paired outside pond is −0.656 L (−0.68 / −0.665 at L1 / L2). It does not explain the −64.28 L.
- **G-close cancels the interior lateral flow by construction.** It cannot on its own establish the regional split.
- **Two checks give independent support:**
  - G-walls integrates the native wall velocities.
  - The printed top-face fluxes give paired ΔFP / ΔOUT of +27.58 / −62.47 L at L4, t*: same direction, on a different
    storage boundary. They are checks, not replacements for the registered meter.
  - The review's independent integration of the dense velocities reproduces −51.239468 / +23.214724 / +27.539586 L.
- **Code** (`parflow/cases/w4b1i.py`). Neither fix changes a present reading.
  - **The readings' ratios are guarded.** The rules return a null share and "not readable" on a zero denominator.
    `_readings` fixes the floors before setting any verdict. Below a floor the ratio is report-only, as archived.
  - **The stop gates are enforced.**
    - `stop_gates` names any failed G-ctl, G-parts, G-books, G-src or G-walls.
    - `stage_E` stops before the resolved readings on G-parts / G-walls, and before each level's readings on its
      G-parts / G-books / G-src.
    - `evaluate` writes `predictions: null` and `invalid` when a stop gate failed.

### 9.6 The next package and the choices (the review's practical next package)

**(b), revised: one bounded M27 development-and-confirmation package on the scoped baseline.**
1. **Done here:** the 0.1005 d claim is corrected and the exclusions are narrowed.
   - Frozen for the package:
     - the baseline (`docs/plans/2026-10-04-scoped-baseline-M23-M26.md`, `0bd82ab`) and T′ [142.8, 155.1] L;
     - V2b's early budget (`W4b1i_E.json`, `W4b1i_review.json`);
     - C1's top-layer meter (`W4b1g_review.json` → `contact`).
2. **On C1:** register one predictive top-layer rule meeting §9.3.
   - Measure it on the top-layer meter with matched control-volume closure and fixed absolute and relative tolerances.
   - Read the below-top groups as non-regression.
   - Check hydrostatic zero exchange and the rain-off case before going further.
3. **Freeze the candidate before V2b.** Test L1 / L2 / L4 once.
   - Fix at registration a numerical "most of the deficit". The review proposes at least a 50 % reduction of |D_all|
     at t*, a new criterion, not an existing gate.
   - Alongside it:
     - the unchanged end band T′;
     - the full early cumulative curve;
     - component convergence across levels;
     - conservation;
     - no new solver flags.
   - Archive the separate histories (§9.4).
   - Do not tune a conductance to recover 32 L.
4. **Transfer evidence comes from new forcing histories,** including one that leaves the vessel partly filled.
   - H1 and H2 (new resolved contour runs, still unrun) can be prospective tests.
   - H3 (the amp864 storm) has informed the mechanism choice repeatedly. It remains a confirmation check, not
     independent held-out evidence.
5. **If the candidate passes its declared checks,** retain it and move to (d). **If it fails,** record the specific
   failure and continue (d) on the scoped baseline. Another contact variant would need a new decision.

**(d)** is unchanged: V4 / V8 and the sparse closure on the scoped baseline, with this deficit named as a
contact-pathway limitation.

**Recommended order (the review's):** (b) as above, then (d) whatever (b)'s outcome. Arik's call.

> **Continuation 2026-10-05 (§9.8):** (b) as revised here was taken up as W4b-1j. Its registered first stage, R, read
> decision (iii) and stopped before any build.
> - **Withdrawn:** item 1's frozen C1 top-layer meter, and item 2's measurement on it.
> - **Held:** M27, pending assessment of reference resolution and suitable aggregate targets (the reviewer).
> - **The next choices** are W4b-1j record §6's: (d), (e) and (b′).

### 9.7 Files

- **Code.**
  - `w4b1i.py`:
    - the guards: `_ratio`, `STOP_GATES`, `stop_gates`, the enforcement in `stage_E` and `evaluate`;
    - the review: `paired_supply_split`, `neighbour_top_mask`, `top_layer_heads`, `vessel_head_shift`, the stage
      `review`, and `DENSE_FRAMES`.
  - `test_w4b1i.py`: +8 tests (16). With `test_w4b1h.py`, 31 passed.
  - No library code changed.
- **Archives** (new, beside the cited ones): `W4b1i_review.json`, `review.log`.

```
.venv/bin/python parflow/cases/w4b1i.py --stage review --out ~/parflow-runs/w4b1i
```

### 9.8 The reviewer's continuation note (2026-10-05, at `4ce2f33`)

**What it is.** The review file gained a dated note at its top (written 13:34), after W4b-1j landed (`4ce2f33`,
12:55). The body below the note is byte-identical to the version integrated in §9.1–§9.7.

**What the reviewer did.**
- **Inspected this section's changes** (the ratio guards and the stop-gate enforcement) and reran `test_w4b1i.py` +
  `test_w4b1h.py`: 31 passed. Rerun here: 31 passed.
- **Read the W4b-1j record.** The note says plainly that this is **not an independent audit** of W4b-1j's
  implementation or native results.

**What it changes.**
- **The top-layer meter is withdrawn as M27's fixed development target.**
  - §6, §9.3 and §9.6 named it.
  - W4b-1j stage R found it resolution-sensitive on C1: −20.815 / −31.973 / −52.093 L at Δx, Δx/2 and Δx/4
    (`W4b1j_R.json`).
  - The reviewer's position: **hold M27 pending assessment of reference resolution and suitable aggregate targets.**
- **§9.6's revised (b) is closed in its registered form.** W4b-1j took it up, and its stage R stopped at (iii).
- **Unchanged:**
  - §9.1's narrowed exclusions and §9.2's correction;
  - §9.3's requirements on any candidate: contact pressure, ownership, the open top cells, hydrostatic zero exchange
    and the rain-off scope;
  - §9.4 and §9.5.
  - These apply to any future candidate, whatever its target.

**Disposition.** Accepted. It matches W4b-1j's registered decision (iii). No gate, reading, prediction or archive
changed. Markers are at §6 (twice), §9.3 and §9.6.

**What it does not do.**
- **It does not choose among W4b-1j §6's next choices.**
  - "Hold M27" fits (d), which holds M27.
  - "Pending assessment of reference resolution" is what (e) would do.
  - "Suitable aggregate targets" are the kind (b′) proposes: the pooled trench intake and the paired outcome.
- **It does not review W4b-1j.** Every W4b-1j reading remains that package's own until W4b-1j itself is reviewed.
