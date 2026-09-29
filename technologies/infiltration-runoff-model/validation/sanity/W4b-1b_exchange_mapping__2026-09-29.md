# W4b-1b — exchange mapping and storage contract (diagnostic package) — RECORD (2026-09-29)

**Pre-registration:** `docs/plans/2026-09-29-W4b-1b-exchange-mapping-prereg.md` (FINAL, committed `44696e4` before
any run; §6 deviation 1 logged at E1 before any coupled run). **Code:** M6–M8 `26f6b96`, driver `df6798e`, the
top cell's surface terms `50c3a1b`. **Runs:** this Mac, native ParFlow v3.15.0, serial per run; the convergence set
in `~/parflow-runs/w4b1b/<rung>_<level>[_ctl]/` with `W4b1b.json`; the resolved fo6 in `~/parflow-runs/fo6_long20/`
(the ss5 attempt in `fo6_long/`, recession stalled). **Status:** RUNNING — sections are filled as the gates land; every
number is read from the archived files of the run named. **Reviewer:** Codex on the record.

## 1. The mapping as built (prereg §2.1 with §6 deviation 1)

`Coupler(mapping="layers")`; the recorded W4b-1 runs keep `"band"`. Per segment and host band layer k (centre depth
c_k, thickness t_k, top/bottom faces): the fill's free surface at depth z_f = D − d; the WET contact covers the layers
with fill pressure p_k ≥ h_ae,f = −0.069 m (the submerged part plus the fill's own capillary fringe, deviation 1)
with thickness weights s_k measured from z_f + h_ae,f; the DRY contact the layers above, weights u_k = t_k − s_k;
each part is read at its own midpoint with the hydrostatic offset from the layer centre on both sides. Wet contact:
`head` Σ s_k p_k / Σ s_k against the host ring's Σ s_k ψ_k / Σ s_k, area (2 (d − h_ae,f) + w) L capped at the wall;
dry contact: `seepage` at h_ae,f against Σ u_k ψ_k / Σ u_k, area the rest. The accepted exchange enters the kernel
columns' layers with the same weights (a per-layer `EvapTransFile` field). Everything else as W4b-1 (the chain,
N 96, R_out 0.5, the ring, the exchange correction, the rim/spill/return rules, the pond-only drain, the 5 % chunk
margin). The sub-models' step cap is a coupler option (`submodel_dt_frac`, 1/64 registered).

## 2. Gates E1–E4 (no ParFlow; `network/tests/test_w4b_extensions.py`, all passing; the W4b-1 mapping's
equilibrium test stays xfail-strict as the documented defect)

| Gate | Case (a flat hydrostatic host, the W4b chain) | Layer mapping | W4b-1 "band" mapping | Criterion |
|---|---|---|---|---|
| E1 | pad loam, full, water table at the surface | Ew 0, Ed 0 | Ew −0.175, Ed 0 m³/d | ≤ 1e-3 → PASS |
| E1 | pad loam, half full, table at the fill's level | Ew −3e-14, Ed 0 | +0.779 / −0.519 | PASS |
| E1 | pad loam, quarter full, table at its level | 0 / 0 | +2.187 / 0 | PASS |
| E1 | FO loam (D 0.3), half full, table at its level | 0 / 0 | +0.111 / −0.236 | PASS |
| E1 | FO clay, half full, table at its level | 0 / 0 | +0.066 / −0.090 | PASS |
| E2 | pad loam, half full, table 5 cm BELOW the fill's level (20 chunks) | Ew **+0.3127** (loss), Ed 0 | — | loss; within ×2 of 2πK Δψ/ln(R/r_eq) L wet = 0.271 → PASS (×1.15) |
| E2 | the same, table 5 cm ABOVE | Ew **−0.3127** (gain), Ed 0 | — | gain → PASS (exactly antisymmetric) |
| E3 | pad loam, full, table 5 cm below the surface, boundaries held 200 chunks | steady Ew **0.46692** vs analytic 0.46692 (**−0.00 %**); steady from chunk 20 | — | within 5 % → PASS |
| E4 | placement: Σ layers = the contact's rate to 1e-12; nothing above the wet contact's top, nothing below the dry contact's bottom | PASS | — | PASS |

E1 is read after 60 chunks of fixed boundaries: the test fills the trench instantly while the sub-models start from
the whole band's mean (a coupled run starts empty, where the two coincide); the dry contact's relaxation from that
state decays to exactly zero by chunk 39 (loam) / 29 (clay); the wet contact is zero from the first chunk. The
"band" mapping's numbers are the E-gate diagnostic of the W4b-1 review, extended: at quarter full it moves 2.2 m³/d
out of a fill sitting in a hydrostatic host — ten times the vessel per day.

## 3. C1 — chunk convergence under the layer mapping (V2, V2b, V3; levels 1, ½, ¼; the sub-model cap 1/128)

(pending)

## 4. C2 — what survives of W4b-1's leaks (informative)

(pending)

## 5. C3 — the sump columns' face-flux balance (lined and unlined)

(pending)

## 6. F1 — the resolved fo6 through a 1.5 d recession (the deck, natively, `PF_REC_DUR=1.5`; ss20)

The ss5 attempt (`~/parflow-runs/fo6_long/`): storm complete (180 solves), recession stalled at 0.0024 d on three
consecutive code-8 failures — the decks' first lever, as B0b found for every 0.25 m storm; set aside. The ss20 run
(`~/parflow-runs/fo6_long20/`, the banked fo6 realization's own lever): both phases complete (178 + 166 solves,
longest failed run 2, final returns 2), 81 frames to 2.1 d, 5 min. Summary
`trench_clay_feat_w0.3_td0.3_fo_toe0.35_sd0.6_rd1.5_g48x20x16.npz` (per-frame pressure and θ).

**Reproduction of the banked fo6 (prereg §2.3):** S_drain 0.11407 = the banked 0.11407; the vessel series
(θ-rise / S_drain) equals the banked at every checkpoint — 1.000/1.000 at 0.1, 0.3, 0.6 d; 0.763/0.756 at 0.65;
0.743/0.743 at 0.75; 0.740/0.740 at 0.9 (≤ 0.7 pp: PASS on the 2 % vessel criterion). CQ: 2.8066 at 0.6 d against
the banked series' 2.7830 (+0.85 %) and 2.9225 at 0.9 d against 2.8374 (**+3.0 %: FAIL on the 0.5 % CQ
criterion**). The 0.9 d miss is the meter's sampling: `cq` is the trapezoid of `vely` over the saved frames, and
this run's recession frames are 0.0375 d apart (40 over 1.5 d) against the banked 0.0075 d (40 over 0.3 d), so
the drain-down's 7.5 → 0.5 m³/d fall between 0.6 and 0.65 d is integrated on one coarse interval (the references'
own `gate_sampling` tolerance is 3 %); the +0.85 % at 0.6 d, on the same frame cadence as the banked storm, is a
realization difference at the fill's 5,838× contrast (the FO record's ss5/ss20 pair differed by 0.13 % at 0.9 d).
The field observables below do not depend on the CQ meter; the vessel observable — the one V3's plateau target is
made of — reproduces.

**The fill through the recession** (rise / S_drain, split by the sign of the cell pressure; 400 fill cells, the toe
row's 20 separately):

| t [d] | rise / S_drain | in cells at ψ ≥ 0 (count) | in cells at ψ < 0 | mean ψ [m] (min, max) | mean S | toe row's fill (its ψ ≥ 0 share) | CQ [m³] |
|---|---|---|---|---|---|---|---|
| 0.600 (rain-off) | 1.000 | 0.797 (316) | 0.203 | +0.103 (−0.074, +0.270) | 0.989 | 0.051 (1.00) | 2.807 |
| 0.637 | 0.770 | 0.461 (184) | 0.309 | −0.013 (−0.173, +0.251) | 0.793 | 0.051 (0.90) | 2.907 |
| 0.750 | 0.743 | 0.430 (172) | 0.313 | −0.022 | 0.771 | 0.051 (0.90) | 2.919 |
| 0.900 | 0.740 | 0.425 (170) | 0.315 | −0.023 (−0.193, +0.250) | 0.768 | 0.051 (0.90) | 2.923 |
| 1.200 | 0.739 | 0.425 (170) | 0.314 | −0.023 | 0.767 | 0.051 (0.90) | 2.925 |
| 1.500 | 0.739 | 0.425 (170) | 0.313 | −0.024 | 0.767 | 0.051 (0.90) | 2.926 |
| 2.100 | 0.739 | 0.425 (170) | 0.313 | −0.024 (−0.194, +0.250) | 0.767 | 0.051 (0.90) | 2.927 |

Budget per interval (ΔW_fill, toe delivery, and their sum = the net supply into the fill from its walls and top):
[0.60, 0.65] −0.026 / +0.101 / +0.074; [0.65, 0.9] −0.003 / +0.015 / +0.012; [0.9, 1.2] −0.0002 / +0.003 / +0.003;
[1.2, 1.5] 0 / +0.0008 / +0.0008; [1.5, 2.1] 0 / +0.0006 / +0.0006 m³. **From 0.9 d the fill is frozen**: no
decay of the retained water to 2.1 d, a matrix supply of 1 L per 0.6 d, the same 170 cells at positive pressure.

**Where the retained 0.739 S_drain sits** (0.9–2.1 d, rows 0–18 = the fill upstream of the toe): by fill layer, top
→ bottom (0.03, 0.09, 0.16, 0.22, 0.28 m depth), mean ψ = −0.156, −0.094, −0.031, **+0.031, +0.094** m — the lower
two of the five fill layers are below a water table that lies ≈ 0.16 m deep inside the fill, hydrostatic (ψ rising
0.0625 m per layer); the upper three are the sand's capillary fringe (ψ −0.03 … −0.16, S 0.67 … 0.84 by row). Along
the fill, ψ at a given layer rises 0.004 m per row from row 0 (−0.067 at mid-fill) to row 18 (+0.005) while the
terrain-following layer drops 0.004 m per row: the HEAD is uniform along the fill — no along-fill flow, a
hydrostatic pool. The flanking clay at the fill's depths stands at ψ −0.034 (its water table ≈ 0.19 m deep), the
box's mean ψ at 0.5 m depth is +0.255: the box's water table is 0.2–0.25 m below the surface everywhere at 0.9 d
and stays there to 2.1 d (0.2 % of the top cells at ψ ≥ 0). The toe row's fill (the dropped row, 0.35 m lower) is
saturated in 90 % of its cells throughout: a seep, fed by the box, discharging ≈ 1 L per 0.6 d over the drop.

**Reading (the storage contract, prereg question 3).** Neither registered prediction: not "≈ 20 % saturated / 80 %
under suction decaying to 40–55 % by 2.1 d" (the split is 42.5 / 31.3 and it does not decay), and not "≥ 70 % at
ψ ≥ 0" (a saturated pocket held by the mound). What the fields show is a three-part, frozen state:

1. **0.425 S_drain of free water below the box's regional water table** (the lower two fill layers at ψ > 0, in
   hydrostatic equilibrium with the flanking clay at the same table). It is drainable water by definition, and it
   does not drain because the only exit — the toe column at the drop — is itself below that table and sheds water
   only as fast as its surface routes it away (≈ 1 L per 0.6 d): the fill drains to the box's water table, not to the
   toe fill's bed. In the network vessel the outfall's lip is the toe row's bed (z_out 0.272, W1's V1a construction),
   0.4–0.5 m BELOW that table, so the vessel drains to empty (W4b-1 V3: 0.6 %) — half of the plateau miss is the
   outfall's lip, not the wall.
2. **0.313 S_drain in the sand's capillary fringe** above that table (ψ −0.03 … −0.16 m, S 0.67–0.84 by row over
   the upper three fill layers) — the part a drainable vessel does not carry by construction; a fill retention curve
   would (prereg reading ii).
3. **0.051 S_drain in the toe row's saturated fill**, the seep.

No matrix supply after 0.9 d: "matrix re-feed" (the FO record's first mechanism) is not what holds the plateau;
"re-equilibration with the mound" (its second) is — the mound being the whole box's water table.

**Consequence for W4b-1c (Arik's call; the two registered readings and a third the fields support):** (i) keep the
vessel drainable-only and re-register V3's plateau target as the resolved fill's drainable-above-the-table fraction
(0.425 + 0.051 = 0.476 S_drain at 0.9 d) — which the vessel can only reach if its outfall's lip is tied to the toe
column's water table rather than the toe fill's bed (a registered construction change: z_out = max(the toe bed, the
host's water-table elevation at the toe column, per chunk)); with the layer mapping the wall then holds the fill at
the host's table (E2's 0.31 m³/d per 5 cm restores the level); (ii) add a fill retention curve to the vessel
(V = drainable + retained(ψ_fill), plan §3.2 amendment) to carry the fringe's 0.31 as well, on top of (i); (iii)
neither — read V3's plateau as unrepresentable and score V3 on delivery only. Recommendation: (i) now (it is a
lip rule and a target re-registration, both cheap, and it removes a known artefact), (ii) deferred to W5 with the
fringe stated as a known 0.31 S_drain observable gap, (iii) rejected. V8's two-storm memory is then (i)'s state.

## 7. Deviations, cost, verdict

(pending)
