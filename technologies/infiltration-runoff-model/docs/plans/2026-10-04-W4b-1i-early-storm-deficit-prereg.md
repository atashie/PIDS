# W4b-1i — the early-storm deficit by region and pathway (archives only) — PRE-REGISTRATION (2026-10-04)

**Authority.** Arik, 2026-10-04: "Proceed with a then c". Choice (a) is adopted
(`docs/plans/2026-10-04-scoped-baseline-M23-M26.md`, `0bd82ab`). This is choice (c): the W4b-1h record's §10.6, the
review's "one bounded archive diagnostic before selecting the contact correction".

**Committed before any build or run.** The archives are read only, and no native solver runs. Cited archives are not
rewritten. (§7 deviation 1: the represented controls are re-run once with velocity output, under G-ctl.)

**Units.** L (1 L = 1e-3 m³). Wall fluxes + = out of the footprint (fill / network → soil). The represented exchange
+ = network → host.

## 0. Why this package, and the facts read at registration

The scoped baseline's largest remaining outcome error on V2b is the early-storm deficit. The question is where it is
generated and through which pathway. The answer decides between two kinds of correction:
- a contact correction (choice (b));
- a capture / storage-law correction.

Its evidence also feeds (b)'s candidate if one is justified.

| # | fact | value | source |
|---|---|---|---|
| F1 | the paired gap discrepancy at 0.129 d (represented − dense) | −31.572 / −31.210 / −31.805 L (L1 / L2 / L4) = control +0.083 / +0.868 / +0.270 − feature +31.655 / +32.077 / +32.074; all lanes −32.113 / −31.779 / −32.385 L | `~/parflow-runs/w4b1h/W4b1h_review.json` → `early` |
| F2 | dQ_gap at 0.1 d | 105.60 / 106.15 / 105.69 L against the dense 124.73 L | `W4b1h_D_A1.json` |
| F3 | the storm-total pathways (L4, M26) | surface → the footprint 293.49 vs 140.63 L; below the top layer 284.33 vs 191.73 L; top-layer lateral −0.47 vs −75.72 L (side walls −75.26); layers 6–14: E +84.24 vs −12.84 L (side walls −15.72); layers 0–5: none vs +18.98 L (side walls +16.07) | `W4b1h_I2_M26.json`, `W4b1h_review.json` → `pad` |
| F4 | the paired storage at rain-off (L4) | excess +0.834 L = network vs fill −9.694, top +8.708, tail +0.910, outside 0.000, pond +0.902 | `W4b1h_D_storage.json` |
| F5 | the M26 top cells and the vessel | top cells +9.625 L by 0.050344 d; vessel inventory 8.976 / 98.004 / 158.169 / 198.781 L at 0.050 / 0.101 / 0.130 / 0.200 d | `W4b1h_review.json` → `top_storage` |
| F6 | the archives | dense reference: storm frames every 0.0015 d, 401 frames to 0.6 d (frame 86 = 0.129 d), velocities at every frame. Represented D m26: 253 / 503 / 1,002 chunk ends; per-chunk series `network_inflow`, `exchange_rate` / `_wet` / `_dry`, `return_seg`, `spill`, `V_seg`, `seg_head`; the booked attempts' chunk-end faces and source fields (I-2's reader). Matched controls for both | `~/parflow-runs/w4b1g/T_dense/runs/`, `~/parflow-runs/w4b1h/D_m26_<lv>{,_ctl}` |
| F7 | the rain | 0.5 m/d over 14.4 m² (7.2 m³/d): 928.8 L by 0.129 d. F1's deficit is 3.4 % of it | `w4b_ladder.RATE`; `W4b1g_Tdense.json` `area` |
| F8 | the meters' closures | dense whole-domain closure at rain-off +0.55 L (base) / −0.07 L (amp864); represented host residual / rain ≤ 4.5e-4 (G-D) | `W4b1g_Tdense.json`; `W4b1h_D_<run>.json` |
| F9 | the geometry | represented footprint: column 6 (x 1.50–1.75 m), rows 0–20, every layer. Resolved fill: `FILL_BOX` columns 22–25 (x 1.375–1.625 m), rows 0–20, every layer. Equal areas, offset 0.125 m (the convention of W4b-1g §11.6 and W4b-1h D's storage). The exchange is placed outside the footprint: M23 / M26 exclude the sealed cells, and RT's sources are capture and return only (to 3e-11 L, deviation 1) | `w4b_ladder`, `w4b1f_loam.FILL_BOX`; W4b-1h prereg §7 |
| F10 | C1's errors by depth group | already archived (record §10.1): cited, not recomputed | `W4b1h_review.json` → `contact` |

## 1. Hypotheses and the registered predictions

**The identity (one owner per face).**
- **Each run is split into two regions:** the footprint FP (the columns in F9, every layer) and the rest, OUT.
- **Region R's net surface intake** to time t is
  I_R(t) = Δ(subsurface storage_R + pond_R) + L_R + B_R + X_R.
  - **L_R:** the subsurface flow out of R across the interior faces between FP and OUT. L_FP = −L_OUT.
  - **B_R:** the subsurface flow out of the domain through R's outer faces.
  - **X_R:** the network's transfers. On the represented FP the store also holds V + pending, and X_FP = +E (the exchange
    leaves FP for OUT). X_OUT = −E (E arrives as sources in OUT's cells). Capture, return and spill are inside FP.
- **The sum** I_FP + I_OUT = the run's net surface intake (rain − overland outflow, up to the meters' closure). The
  interior faces cancel in it.
- **Paired, represented − resolved:** ΔI_R = (I_R,feature − I_R,control)_rep − (I_R,feature − I_R,control)_res. Then
  ΔI_FP + ΔI_OUT ≈ D_all(t), the all-lane discrepancy (F1).

**The hypotheses.**
- **H-export (the leading one).** The deficit is generated **outside** the footprint. The represented network exports to
  the soil beside it (E), where the resolved fill draws water from that soil (its top-layer lateral gain). So the
  represented near-trench soil is wetter and takes less from the surface.
  - Over the storm this is F3 + F4's pattern: ΔI_FP ≈ +153 L and ΔI_OUT ≈ −154 L, with no outside storage difference at
    rain-off.
  - H-export says this pattern already dominates at 0.129 d.
- **H-intake (the alternative).** The footprint takes **less** from the surface early, and the outside matches. Possible
  causes: spill or return to the exit while the vessel still has room, or the top cells' loam infiltration before they
  pond.
- **The storage location.** Whatever the generating region, the deficit is **held** in the footprint: the represented
  vessel + top cells hold less than the resolved fill at 0.129 d (F5: the vessel is 79 % full).

**The readings (registered rules).** The time is t* = 0.129 d (dense frame 86). The represented scalars are interpolated
linearly between the bracketing chunk ends. Every level is read; **L4 is the registered one.**
- **R-where.** s_FP = ΔI_FP / (ΔI_FP + ΔI_OUT) and s_OUT = 1 − s_FP.
  - "outside" iff s_OUT ≥ 0.75; "footprint" iff s_FP ≥ 0.75; "shared" otherwise.
  - Readable iff G-close holds and |D_all| ≥ 10 L.
- **R-out.** ΔI_OUT = ΔS_OUT − ΔL_OUT.
  - ΔS_OUT is the paired outside storage + pond change.
  - ΔL_OUT is the paired supply into OUT: L_FP + E on the represented side, L_FP on the resolved side.
  - "displacement" iff −ΔL_OUT / ΔI_OUT ≥ 0.75; "outside storage" iff ΔS_OUT / ΔI_OUT ≥ 0.75; "mixed" otherwise.
  - Read iff |ΔI_OUT| ≥ 5 L.
- **R-store.** s_store = ΔS_FP / (ΔS_FP + ΔS_OUT), where ΔS_FP is the paired footprint storage (host + pond + V +
  pending).
  - "footprint storage" iff s_store ≥ 0.75; "outside storage" iff ≤ 0.25; "shared" otherwise.
  - Read iff |ΔS_FP + ΔS_OUT| ≥ 10 L.

**Registered predictions.**
- **P1.** R-where reads **"outside"** at L4, and gives the same verdict at L1 and L2.
- **P2.** R-out reads **"displacement"** at L4.
- **P3.** R-store reads **"footprint storage"** at L4.

**What the readings decide (stated now).**
- **"outside" + "displacement".** The early deficit is a contact-pathway error. (b)'s candidate targets the near-wall
  pathways: the export and the missing lateral draw from the topsoil.
- **"footprint".** The deficit is intake timing: capture, spill, return or the top cells. Its correction belongs to the
  capture / storage law, not the contact.
- **"shared" or "mixed".** Both. No single candidate is justified by this reading alone.
- **Not readable** (G-close fails). No candidate is justified, and the meter is named as the obstacle.

## 2. Construction

**Stage E (archives only; `parflow/cases/w4b1i.py --stage E`).**
- **Runs.**
  - Resolved: the dense amp864 (feature) and base (control) reruns in `~/parflow-runs/w4b1g/T_dense/runs/`, storm
    frames 0–400.
  - Represented: D m26 L1 / L2 / L4 and their controls (`~/parflow-runs/w4b1h/D_m26_<lv>{,_ctl}`), every chunk end.
- **Common times:** the dense frames t = 0.0495, 0.1005, 0.129, 0.1995 and 0.6 d (frames 33, 67, 86, 133, 400).
  - The represented values are interpolated linearly in time between the bracketing chunk ends. The nearest chunk end's
    offset is reported.
  - At 0.6 d a chunk ends exactly (M25), so no interpolation is needed there.
- **The meters** (A2's conventions, as in W4b-1h's `cv_meter`):
  - Face rates come from each frame's velocities, with the initial zero-velocity rule and the trapezoid.
  - Represented frames are the booked attempts' chunk-end faces. Source fields are piecewise constant over each chunk.
  - Storage is `fl.storage`; the pond is `fl.pond_volume`, over each region's columns.
  - L_R is integrated over the interior faces of the FP box (`fl.face_rates` on the box, minus faces on the domain
    boundary). B_R is integrated over the domain's outer faces, owned by the region of the cell inside them.
- **The network's books** to t, cumulated from the per-chunk series as `w4b1e_timing.books` does: captured, delivered,
  pending, the exchange (wet / dry), return, spill, outlet and V.
- **The lanes:** D_gap and D_all and their control / feature split (`w4b1h.paired_components`), on the review's series.

**Also reported, unread** (the review's list):
- **The footprint's disjoint top / below-top budget:**
  - top: ΔS_top = I_FP − cut − L_top (+ the represented RT's capture / return sources);
  - below: ΔS_below = cut − L_below − E.
  - The resolved cut is FT → FB. The represented cut is RT's bottom face + (captured − return).
  - L_below is split by band (6–14 / 0–5), side / end.
- **The top cells' storage** (RT vs FT).
- **The vessel inventory + pending** (vs FB's storage).
- **Water depths:** the vessel's mean depth (`seg_head` − z_bed); the resolved fill's head (mean z + ψ over its
  saturated cells) above the box's bottom. Each is on its own datum.
- **Event times:**
  - the first chunk with capture, spill, return and E > 0 (represented);
  - the first frame at which the fill holds 50 % / 90 % of its rain-off rise, and the same for the vessel inventory.
- **The C1 grouped-depth errors,** cited from `W4b1h_review.json` (F10).

## 3. Gates (correctness) and readings (physics)

| gate | test | on failure |
|---|---|---|
| G-parts | at 0.6 d the region storages reproduce `W4b1h_D_storage.json`'s rain-off sides (each level: sealed + sump_top + tail = FP; outside; pond; network) and `W4b1g_review_storage.json`'s resolved ones (fill, outside, pond), to 1e-9 m³ | the stage stops |
| G-books | the cumulative books at 0.6 d reproduce `w4b1e_timing.books`' storm values (captured, delivered, exchange, return, spill, dS) to 1e-9 m³ | the stage stops |
| G-src | on each represented feature run at 0.6 d, the source fields' integral over OUT = the booked exchange, and over FP = −(captured − return), each to 1e-8 m³ | the stage stops |
| G-walls | the resolved fill's lateral flow to 0.6 d (L_FP, every layer) = W4b-1h I-2's FT + FB walls (`W4b1h_I2.json`), to 1e-9 m³ | the stage stops |
| G-close | at t* on each level, \|ΔI_FP + ΔI_OUT − D_all\| ≤ 0.1 \|D_all\| | that level's readings are "not readable" |

**Each run's own closure** (rain − overland outflow − I_FP − I_OUT) is reported at every common time, not gated.

## 4. What is built (TDD; tests first; synthetic fields, no ParFlow)

`parflow/cases/w4b1i.py` and `network/tests/test_w4b1i.py`:
- `region_masks`: FP and OUT on each side, partitioning the domain.
- `region_faces`: L_FP over the interior faces only; B by region. Tests: L_FP + the box's domain-boundary faces = the
  box's walls (W4b-1h `cv_rates`); faces between two OUT cells are not counted.
- `region_intake`: I_R by the identity. Test: on synthetic fields with known surface sources, I_FP + I_OUT = the imposed
  surface intake, and L cancels in the sum.
- `interp_at`, `cum_books`. Tests: the books at the last chunk end = `w4b1e_timing.books`' storm totals on a synthetic
  ledger; interpolation is exact at chunk ends.
- `where_reading`, `out_reading`, `store_reading`. Tests: each rule's branches, including the offsetting case (s_OUT > 1).
- **The stage** writes `~/parflow-runs/w4b1i/W4b1i_E.json` (written once); `--stage W4b1i_summary` writes
  `W4b1i_gates.json`.

## 5. Order, cost, stop rules

1. Commit this prereg.
2. Build: tests first, then code. Commit.
3. Run E. Estimate ≤ 15 min awake: about 1,800 + 800 frames of small grids. Ceiling 1 h.
4. Evaluate, write the record, commit. Then **stop** for Arik's call on (b) / (d).

**Stop rules.**
- **A gate fails:** stop and report. No reading is taken around a failed gate.
- **G-close fails at L4:** the registered readings are "not readable". The other levels are reported, and the package
  stops.

## 6. Out of scope, stated

- **No native run and no contact candidate.** (b) waits for this reading and Arik's call.
- **No change to the baseline.**
- **No retrospective gate** on W4b-1h's registered readings.
- **No change to T′.**

## 7. Deviations (logged as they happen, before the affected reading is evaluated)

**Deviation 1 (2026-10-04, during the build, before any stage ran and before any reading): the represented controls
have no face velocities.**
- **What was found.** `D_m26_<lv>_ctl` archived only pressure and saturation. `w4b_ladder.pair` builds the control host
  as `box(kind, soil, dx, sumps=False, liner=True, skin=...)`, whose `velocities` defaults to False.
  - The identity (§1) needs every run's L_FP, and so does each region's paired intake.
  - The resolved controls (the dense base) have velocities at every frame; the represented ones do not.
- **The fix.** Re-run each represented control once with velocity output:
  - `run_control(replace(cfg_ctl, velocities=True), "pad", ~/parflow-runs/w4b1i/ctl_<lv>, times)`, where `times` is the
    archived `control.npz` schedule. The directory is fresh; nothing is re-run into a shared directory.
  - This is a native run, but of an already-archived run, with one output flag changed.
  - Cost: the archived controls took 49 / 82 / 130 s with no retries.
- **A new gate, G-ctl.** The rerun must reproduce the archived control:
  - the same chunk count and no retries;
  - the schedule identity;
  - pressure and saturation at every chunk end equal to the archived ones (max |Δp| ≤ 1e-10 m, max |ΔS| ≤ 1e-12);
  - the `lane_gap` / `lane_all` series equal to 1e-12 m³.
  If it fails, the stage stops and no reading uses the rerun's faces.
- **What each part uses.** The represented controls' faces come from the rerun. Their storage terms and lanes come from
  the archive (equal by G-ctl).
- **Rejected:** taking the represented control's L_FP to be the resolved control's. That is an assumption on exactly
  the split being read.
- **Nothing registered changes,** and no reading has been seen. §5's cost ceiling (1 h) stands.

**Deviation 2 (2026-10-05, during the build, before any stage ran): the vessel's depth (report-only) is computed from
the segments' own law, not from `seg_head`.**
- **Why.** `seg_head` is the coupler's "submerged wall's head" (`coupler.py`), not the vessel's water depth. At L4 it
  reads about 0.05 m at 0.087 d, while the inventory then implies a mean depth of about 0.3 m.
- **The change.** The depth is `Network.h_of_V(V_seg)` on D's chain (S_drain − C_top), L-weighted over the segments.
- **Nothing read changes.** This is a report-only item, unread by any rule.

- **Addendum (2026-10-05, after stage E ran and its archived values were seen; report-only, unread by any rule).**
  `Network.h_of_V` returns the level's **elevation** (z_bed + depth), not a depth. The resolved box spans the domain's
  full 1.0 m (bottom −0.041 m, top 0.959 m on its own datum).
  - The record therefore reports both as the **water level below the footprint's mean land surface**:
    - represented: minus the chain's L-weighted mean (z_bed + D) = 0.9586 m;
    - resolved: minus the box's 1.0 m height.
  - Both are converted from the archived values in `W4b1i_E.json` (`vessel_depth`, `fill_depth`), which stay as
    written.

## 8. Post-landing review note (2026-10-05)

**Source.** The Codex review `validation/sanity/W4b-1i_critical_review__2026-10-05.md` (untracked), integrated in the
record's §9.

**Nothing registered changed:**
- no gate, reading, prediction or target;
- no cited archive.

**Qualified here:**
- **§1's "what each reading decides" is narrower than the record first stated.** A disjoint budget on one coupled
  trajectory locates the deficit and its pathway.
  - It does not exclude capture history or delivery lag, or M26's storage–head law. Both act through the vessel head
    and the exchange.
  - It excludes only spill and return as direct losses before t*, and a net shortage of FP surface intake at t*.
- **G-close is registered at t* only.** The record's claim that the readings agree "at 0.1005 d at every level" was
  wrong: L1 and L2 fail G-close there. Corrected in the record.
- **§3's stop rules ("the stage stops") were not enforced by the code.** The evaluator also computed ratios before
  its readability floors. Both are fixed: `stop_gates` and guarded rules. They reproduce every archived reading
  exactly. The gates passed, so no reading was affected.

**Continuation (2026-10-05).** The review file gained a continuation note after W4b-1j landed (record §9.8). It
withdraws the top-layer meter as M27's fixed development target, since W4b-1j found it resolution-sensitive. It holds
M27 pending assessment of reference resolution and suitable aggregate targets. Nothing registered here changed.
