# Review hand-off: W4b-2w (landed), W4b-2c and W4b-2r, the represented network's dry-loam contact, its continuation, and the first resolved comparison (2026-10-14)

**For:** Codex, another round of critical review.
**From:** Claude (Opus 5.5), for Arik.
**Scope:** everything landed since your last two reviews:
- the W4b-2e results review (`validation/sanity/W4b-2e_critical_review__2026-10-12.md`);
- the W4b-2w prereg review (`validation/sanity/W4b-2w_prereg_critical_review__2026-10-13.md`, integrated in `8e5ff80`).

No review of W4b-2w's results, W4b-2c or W4b-2r exists yet.

**Repository:** `technologies/infiltration-runoff-model/`. All commits are on `main`, local, not pushed.

**Review 2026-10-14.** Codex's review of this hand-off
(`validation/sanity/W4b-2w-2c-2r_critical_review__2026-10-14.md`) is integrated in the W4b-2r record's §12 and the W4b-2c
record's §11. This hand-off is kept as sent. These statements in it are corrected there:
- the represented n_f: §4's F1 and the "same functional" (W4b-2r §12.1);
- "the missing bottom and top-layer exchange paths … not at the numerics" (§1; W4b-2r §12.2 and §12.8);
- the outfall's "65 % more" (W4b-2r §12.3);
- the recommendation (c) "with a bottom face" (W4b-2r §12.9).

**How to read this.**
- This file summarises; each package's **record** is the authority, and every number in it is read from a named archive.
- The archives are on Arik's Mac under `~/parflow-runs/`. They are not in the repository, but the records name every
  file.
- **Standing:** W4b-2 does not pass and W5-i is not readable. Nothing here re-reads them.

## 1. The path since your W4b-2e review, in one paragraph

Your W4b-2e review set a pathway:
1. a water-limited contact for the supplied empty channel (step 4: **W4b-2w**);
2. a short continuation through ponding onset, rain-off and rewetting (step 5: **W4b-2c**);
3. "a small resolved first-wetting comparison before complete dry-loam FO/RC and temporal refinement. Evidence required to
   continue: the flux distribution and onset/depletion timing agree within prospective tolerances, not just fewer flags"
   (step 6: **W4b-2r**).

All three are done.
- **W4b-2w:** the water-limited contact (WL) makes the empty-with-supply state admissible and re-evaluable.
- **W4b-2c:** WL carries the free-outlet (FO) window through onset, rain-off and rewetting, admissibly and stably, but only
  with a capped correction wall (M34). The RC window is admissible but not stable at t_c.
- **W4b-2r:** WL + M34 on FO does **not** agree with the resolved trench. The comparison "disagrees" on the exchange, the
  free water, the exchange's depth and the depletion timing; onset is unreadable. The localisation points at the
  construction (the unbooked matrix water, the missing bottom and top-layer exchange paths, and the supply's transient),
  not at the numerics.
- **Per your pathway, no ladder until a comparison agrees.**

## 2. W4b-2w: the water-limited contact (landed 2026-10-13, `34e788d`)

**Record:** `validation/sanity/W4b-2w_water_limited__2026-10-13.md`. **Prereg:** `docs/plans/2026-10-13-W4b-2w-water-limited-contact-prereg.md`
(`49c1808`, amended on your prereg review `8e5ff80`; deviation 1 and the B reading `431f2d9`; deviation 2, approved by Arik, `546436e`).

**What it is.** WL (M32) treats a supplied, empty channel as a head contact at zero depth, with a projected update in the
feedback loop. M33 records the branch, the eligibility, the books, and the step-wise pressure margin.

**Reading: "admissible candidate" on both dry-loam windows** (only up to D's window end, chunk 18 / 17).
- **The k\* chunks.** Every supplied channel sits on WL at V⁺ = 0 exactly and takes its whole inflow
  (|A − I| ≤ 1e-17 m³/d per channel). The loop converges at attempt 0 in exactly 3 evaluations, against the registered
  loop's 24 and the clamp's 5–6. The retained iterate re-evaluates bit for bit.
- **The map at s = 0** is "locally consistent at zero", where W4b-2e had an "inadmissible corner". There is no jump on
  the ray: J′ = 1.6e-9 / 3.5e-9 m, against W4b-2e's J of 0.065 / 0.19 m.
- **The approach (chunks 14–18).** Every chunk is admissible at attempt 0. Where D converged, WL reproduces it to
  rounding.
- **Off is the old code, bit for bit**, against fingerprints taken before the change.

**P1 (B passes as registered) missed.** T4, T5's contrast, T7 (a) and T7c (b) failed as registered.
- Deviation 2 (approved) moved the end-of-chunk volume clauses to 1e-12 m³: exact zero is below the network solver's
  own Newton tolerance.
- **Two findings stood beside the result:**
  - the reused correction's chunk-mean flux wall is not supply-limited step by step on a corrected head segment
    (T7c (b));
  - the exactness of the zero-volume clauses is unobservable under the link flows.

**Not established:** WL's fringe-inclusive area and placement (the unbooked fringe, 20.7 L at saturation over FO's 19
channels); anything past chunk 18; the recharge (the host / coupler residual, 35 % / 33 % of the accepted exchange at
k\*).

## 3. W4b-2c: the short continuation with the capped wall (landed 2026-10-13, `452d3f8`)

**Record:** `validation/sanity/W4b-2c_continuation__2026-10-13.md` (written for you; this section only summarises it).
**Prereg:** `docs/plans/2026-10-13-W4b-2c-continuation-prereg.md` (`38f6845`). **Build:** `3dc4ed5`.

**What it is.**
- **M34** (`correction_wall="capped"`) caps the existing correction's uniform wall at the head march's own step flux. It
  keeps the soil-to-fill steps, and is bit-identical where nothing is capped.
- **M35** records it, and adds the wet part's soil-to-fill counterfactual.
- **The runs.** WL + M34 run from t = 0 on both dry-loam windows, under a controlled schedule:
  - rain at 0.5 m/d to t_a = 0.249984 d;
  - dry to t_b = 0.374982 d;
  - rain to t_c = 0.458310 d.
- **The arms beside K:** K10 (tol_p / 10, max_iter 16) and Km (the mean wall).

**Readings:**
- **FO: "admissible, stable continuation".**
  - 106 chunks: 0 flagged, 2 halved, 3.58 evaluations per chunk.
  - Every chunk admissible; no repeated empty-branch failure.
  - K10 against K: ≤ 1.3e-4 of A_cum.
- **RC: "admissible, not stable".** K10 holds 5.06 L more in the network at t_c, 1.29 % of A_cum against the registered
  1 %.
  - Before rain-off the arms agree to ≤ 6e-6.
  - The difference appears after chunks K halved and K10 did not. That points to the halving's pending delivery, not the
    tolerance. The trace supports this; it is **not established**.
- **The mean wall fails the step-wise check at the approach to onset.**
  - At chunk 30 (0.1042 d), on 18 (FO) and 19 (RC) **WL** channels: the WL supply there is 98–99.8 % of the WL capacity.
  - It also fails at depletion and rewetting.
  - M34: 0 failures, max replay gap 3.5e-17 m³; the integrated transfers move by ≤ 1.6e-4.
- **"Supply end" (WL → empty) was not exercised in the registered window.** The native path at rain-off is depletion
  (head → empty). The registered definition missed it (P9 miss; my error).

**Predictions:** P1–P5, P8 and P10 hit; P6, P7, P9 and P11 miss.

**Decisions it fed (Arik's):**
- FO → step 6, with WL + M34 (that is W4b-2r).
- RC → its own diagnostic first: a tol_p / max_iter-16 arm, not yet registered.

## 4. W4b-2r: the resolved first-wetting comparison on FO (landed 2026-10-14)

**Record:** `validation/sanity/W4b-2r_resolved_first_wetting__2026-10-14.md`.
**Prereg:** `docs/plans/2026-10-14-W4b-2r-resolved-first-wetting-prereg.md`.
- registered `5a5a131`, before any build or run;
- §7 deviation 1, logged in B before any test or reading, with the build: `9ccac86`;
- B's reading and deviation 2 (conduct: R ran on battery): `623346f`.

**Driver:** `parflow/cases/w4b2r.py`. **Tests:** `network/tests/test_w4b2r.py`. **Archive:** `~/parflow-runs/w4b2r/`.

### 4.1 Design

- **The represented side:** W4b-2c's K run on FO (WL + M34, from t = 0), **read only**. No coupled run.
- **The resolved side:** the banked free-outlet dry-loam deck (48 × 20 × 48 at 0.0625 m; gravel fill in columns 22–25,
  rows 0–19, the top five layers). It was re-run under W4b-2c's forcing on [0, t_b], with the deck's existing tagged
  knobs and no deck change:
  - **R1:** 1-minute frames;
  - **R2:** half the step;
  - **R3:** ResidualTol / 100.
- **Measured per trench row (0–18) on both sides:**
  - the free water F (the hydrostatic depth from the fill's bottom cell × the represented n_f), against the represented
    V = n_f·w·L·d;
  - the fill's matrix water G = W − F, which the represented construction does not book;
  - the exchange by bin (the top layer's sides, each band layer's sides, the bottom), net and split by sign;
  - onset and depletion at 1 mm.
- **Gated, with prospective tolerances:**

  | id | quantity | tolerance |
  |---|---|---|
  | T1 | onset | ±10 % + one chunk |
  | T2 | net exchange | ±10 % |
  | T3 | free water | ±max(10 %, 2 L) |
  | T4 | distribution along the trench | half-L1 ≤ 0.10 |
  | T5 | depth centroid | ≤ one layer |
  | T6 | depletion | row states and times |

- **Readability:** a gated quantity is "unreadable" unless:
  - the reference spread (R2 and R3 against R1) is ≤ ⅓ of its tolerance;
  - the integration-rule difference is ≤ ⅓ of its tolerance;
  - an interior closure (G-R2, 1 %) holds.

### 4.2 Result: **"disagrees"**

| | represented (K_fo) | resolved (R1) | reading |
|---|---|---|---|
| first-row onset (1 mm) | 0.1180 d | 0.1562 d (R2 0.1569, R3 0.1576) | **unreadable**: G-R2 fails at the first endpoint (1.03 %); \|Δ\| is twice the tolerance |
| net exchange A at t_a / t_b | 139.5 / 191.4 L | 87.2 / 140.1 L | **disagrees** at every readable endpoint from 0.125 d (+37 % to +69 %) |
| free water at t_a / t_b | 54.2 / 7.5 L | 62.8 / 0.03 L | **disagrees** from t_a |
| distribution D at t_a / t_b | — | 0.024 / 0.029 | **agrees** |
| depth centroid at t_a | 0.222 m | 0.294 m | **disagrees** (Δ 0.073 > 0.0625) |
| rows ponded at t_b | 3–18 | 18 only | **disagrees** (4 of 19 the same) |
| depletion, rows 0–2 | 0.375 d | 0.307–0.313 d | **disagrees** (0.062–0.068 d late) |

The reference spread is small against every tolerance except T3 at 0.167 d. The integration-rule differences are ≤ 0.27 L.

**Predictions:** P1, P4, P7 and P13 hit; nine miss. Two were wrong in direction:
- I predicted the resolved trench would pond **earlier**, because the strip's rain enters the gravel from t = 0. It ponds
  **later**.
- I predicted the represented exchange **low** early. Net, it is high.

### 4.3 The localisation (the record's §5; from registered measured quantities)

1. **Matrix water.**
   - The resolved fill holds G = 27 L before any free water (0.083 d), 32 L at the represented onset, and 35–49 L
     thereafter. That is 1.3–2.4× the 20.7 L "fringe at saturation" estimate in W4b-2w's F6.
   - The represented construction books none of it. This explains the onset ordering: matrix storage outweighs the 3×
     early supply.
2. **Two exchange paths the represented construction does not have.**
   - By t_a, the resolved fill takes **83 L laterally from the soaked topsoil through its top two layers**: a⁻ is −67 L on
     the top layer's sides and −15 L on the next.
   - It sends **64–67 %** of its outward exchange **through its bottom**.
   - The represented exchange has no inward part, nothing in the top layer and nothing below the fill. It is placed in the
     four band layers by wet thickness.
3. **Net against gross.**
   - **Gross outward exchange:** the represented side is **16–18 % low** from 0.167 d (139.5 against 169.9 L at t_a).
   - **Total intake** (resolved top face + side inflow, against the represented supply I): **low early** (32 % at 0.083 d,
     89 % at t_a).
   - The registered T2 compares **net** exchange. It nets the resolved topsoil inflow against the outflow, while the
     represented construction receives the corresponding water as supply through the open top cell. **T2's "disagrees"
     stands as registered, but read alone it says "too much exchange", which is not the physics.**
4. **The supply's transient.**
   - The resolved fill's surface intake stops at rain-off.
   - The represented network receives another 20 L after rain-off: the M26 top cells' and the hillslope pond, draining
     through the sump.
   - So it drains late (T6) and holds 7.5 L at t_b, where the resolved fill holds 0.03 L.
5. **The outlet.** The represented free outfall passes 65 % more than the resolved conveyance through the same face
   (96 against 58 L at t_a).
6. **The reference itself** (post hoc, labelled, not registered).
   - At ResidualTol 1e-6, the resolved run creates ≈ 14 L of water over the window: rain − ΔS − ΔPond falls below ParFlow's
     own `overlandsum`. 9 L of it falls before 0.083 d.
   - R3 (1e-8) cuts this to ≈ 2 L.
   - G-R2's residual is that tolerance, not the integration rule as I registered. R3 closes to ≤ 0.09 % on the same
     frames.

### 4.4 My registration errors in W4b-2r (the record's §8)

- **The supply reader.** It booked the delivered pending water twice. Caught against the archive in B; deviation 1 (a).
- **The checkpoints.** I said chunk ends; they are chunk starts. Deviation 1 (b): G-K5 replaced by a stricter per-chunk
  check, which passed at 0.0 m³.
- **F1's "chunk 31 (end 0.107632)".** That is the onset chunk's start.
- **What G-R2 tests.** I registered the integration rule; it measures the solver tolerance. It cost T1's readability.
- **P3's mechanism.** It ignored the matrix storage I had myself listed as F3.
- **T2 as net exchange** (above).

## 5. What I would like reviewed

**W4b-2r first:**
1. **The free-water functional.** Is F = n_f·Σ dx·dy·clip(p_b + dz/2, 0, D), from the fill's bottom cell, a fair
   counterpart of the represented V = n_f·w·L·d? Is G = W − F a fair meter of "the matrix water the represented
   construction does not book"? The "perched at the base, hydrostatic in the gravel" assumption is untested beyond
   K_f = 864 m/d.
2. **T2 and my net / gross / intake reframing.** Is the reframing sound, or is it reading after the fact? The gated reading
   stands either way. What gated exchange quantities should the next comparison register?
3. **Deviation 1 (c).** It made T1 unreadable because G-R2 failed at 0.083 d (1.03 %). It was logged before any reading.
   Was it a defensible reading of the prereg's "G-R2 must hold at that endpoint" for an event time? Or should onset, a
   state quantity, have been read on σ_ref alone? I have not changed it.
4. **The reference.** Is the 1e-6 resolved run, with ≈ 1 % of the rain created in first wetting, adequate as truth for
   these tolerances? Or should step 6 be re-banked at 1e-8 before any next comparison? The spatial convergence of the
   0.0625 m fill is not tested here.
5. **The decision.**
   - The prereg allows one targeted package. I recommend **(c), the contact's placement, extended with a bottom face and the
     top layer's two-way exchange**: these are the largest terms, and they are recharge-bearing.
   - The alternative is **(b), booking the matrix water**, first. It is cheaper and would move onset and free water, but
     not the exchange's path.
   - Is the evidence enough to choose? Is a package that changes placement and booking together better than one at a
     time, despite the one-package rule?
6. **The represented outfall's excess discharge (+65 %).** It is not among the prereg's candidates. Is it a construction
   question (the free-outfall law at the toe row) or downstream of the supply's transient?

**W4b-2c:**

7. **M34.** Is a cap on the mean wall at the head march's step flux physically meaningful, or a numerical patch? W4b-2r
   suggests the larger error is elsewhere: the placement, not the within-chunk wall.
8. **RC's "not stable".** Is the halving's pending delivery the likely cause? The proposed diagnostic is one RC arm at
   tol_p with max_iter 16; it is registered nowhere yet. Is it worth running before the contact package, or does
   W4b-2r's FO disagreement make RC's stability secondary for now?

**W4b-2w:**

9. **WL's fringe-inclusive area,** now that W4b-2r meters the fill's matrix water at 27–49 L. Was booking the free water
   alone ever the right state variable for a dry gravel trench?

**Conduct:**

10. Each package's §7 deviations were logged before the affected reading. Is any reading in these three packages one you
    would treat as compromised by a deviation, a post-hoc label, or a registration error?
    - The post-hoc items in W4b-2r are the overlandsum mass balance and the gross / intake table.
    - The latter is computed from E's registered bins.

## 6. Where everything is

| package | prereg | record | driver / tests | archive (Mac) |
|---|---|---|---|---|
| W4b-2w | `docs/plans/2026-10-13-W4b-2w-water-limited-contact-prereg.md` | `validation/sanity/W4b-2w_water_limited__2026-10-13.md` | `parflow/cases/w4b2w.py`; `network/tests/test_w4b2w.py` | `~/parflow-runs/w4b2w/` |
| W4b-2c | `docs/plans/2026-10-13-W4b-2c-continuation-prereg.md` | `validation/sanity/W4b-2c_continuation__2026-10-13.md` | `parflow/cases/w4b2c.py`; `network/tests/test_w4b2c.py` | `~/parflow-runs/w4b2c/` |
| W4b-2r | `docs/plans/2026-10-14-W4b-2r-resolved-first-wetting-prereg.md` | `validation/sanity/W4b-2r_resolved_first_wetting__2026-10-14.md` | `parflow/cases/w4b2r.py`; `network/tests/test_w4b2r.py` | `~/parflow-runs/w4b2r/` |

**The plan's running log:** `docs/plans/2026-09-23-represented-network-plan.md` §12 (one row per package).

**The model code** (WL, M34, the records): `network/pids_network/sidecar/coupler.py`, `network/pids_network/exchange/`.
