# Arm A's network rules read from the archives: C1's +2.6 %, C2's S_eq, and the spill rule (2026-12-17)

**Registration:** `docs/plans/2026-12-14-architecture-comparison-registration.md` §6.5 item 5 (Arik, 2026-12-17: "Yes,
proceed as suggested"). Arm A's sidecar line is read, not changed (§2's freeze). **No run** was launched and no tracked
file other than this record was edited. Analysis by the executing session; accepted in draft by the reviewer session
(pids-5d) with three wording conditions, which are applied here.

**Who checked what:**
- **Recomputed by the reviewer:**
  - the C1 budget row: reference edge 0.8050, R 2.7706 and `vessel_V` 0.0245 m³; arm A edge 0.7310 and spill 0.3706 m³;
  - C2's V_net and S_eq (its own run of 2026-12-16).
- **Not recomputed by the reviewer (the executing session's figures):** the spatial maps and region table of (a), the
  drywell rates of 1.70 and 1.42 m³/d, the reference fill's row deficits and water table in (b), and the `m49_pieces`
  counts in (c) and (d).

**Reproduce:** the scripts are in `armA_network_rules__2026-12-17/` beside this record. Each reads only the archives listed
in the last section. From any directory, run `Q65_OUT=<dir> <repo>/technologies/infiltration-runoff-model/.venv/bin/python
<script>`, where `<dir>` receives `c1_maps.npz`. All four were rerun from that folder before this commit; they print
every number in this record.

## (a) C1: where arm A's +2.6 % in R comes from

**Sources (read only):** the reference run's full fields
(`~/parflow-runs/trench_v1/summaries/trench_clay_feat_w0.3_td0.3_well0.25_nogw_ic-150_sd0.6_h3_g48x20x48.npz`: θ and
pressure at 41 frames on 48 × 20 × 48 cells) and its series (`reference_series/rc_clay_dry_ref.npz`). On the arm A side,
the reviewer's baseline (`~/parflow-runs/armA_baseline/C1`): the chunk-end pressure files and `coupled.npz`. Scripts:
`c1_maps.py` and `c1_timeline.py` in this record's folder.

**Method.** The reference's soil gain is Δθ × cell volume over its soil cells (`feature_analysis.soil_recharge`'s mask:
every cell outside the trench and well boxes). It is summed over each group of 4 fine x-columns, so that it lies on arm A's
12 × 20 × 48 grid. The y rows and z layers of the two grids are the same. Arm A's gain is (φS + Ss S p) V over
`w4b2.v4_soil_mask` (`w4b2.recharge`, per cell). Both totals reproduce the registered numbers: reference 2.7706 m³
(`recharge_end`), arm A 2.8424 m³ (the Ss term is 0.85 L of it). Units: arm A's `seg_wet`, `seg_dry`, `exchange_rate`
are m³/d and integrated over the chunk; `seg_capture` and `spill` are m³ per chunk and summed.

### The budget at 0.9 d [m³]

| Term | Reference | Arm A baseline | Arm A − reference |
|---|---|---|---|
| Rain | 3.6000 | 3.6000 | 0 |
| R (soil) | 2.7706 | 2.8424 | **+0.0718** |
| Edge outflow | 0.8050 | 0.7310 | **−0.0740** |
| Feature or network storage | 0.0245 (drainable fill, `vessel_V`) | 0.0105 (network V) | −0.0140 |
| Rest | 0.0000 | 0.0161 (cells outside R's mask, pond, books) | +0.0161 |

So the extra R is the water that the reference sends off the edge. ΔR +71.8 L and Δedge −74.0 L are two views of ONE
difference in where the rain goes, not two effects. The other two terms nearly cancel.
Note: the reference's fill gains 0.0443 m³ in θ at 0.9 d, against 0.0245 drainable. Its series books only the drainable
part, and with it they close to 1e-5 m³.

### When the difference arises

| t [d] (reference / arm A) | ΔR [L] | Δ deep soil, z < 2 m [L] | Δ edge outflow [L] | Arm A: channel exchange, drywell exchange, spill [m³] |
|---|---|---|---|---|
| 0.12 / 0.1215 | +1.6 | +3.7 | +6.4 | 0.032, 0.004, 0 |
| 0.18 / 0.1805 | −5.2 | +34.7 | +20.7 | 0.070, 0.096, 0 |
| 0.24 / 0.2396 | −25.4 | +28.1 | +36.6 | 0.112, 0.244, 0 |
| 0.30 / 0.3007 | −11.8 | +47.3 | +16.1 | 0.171, 0.401, 0 |
| 0.42 / 0.4204 | +29.3 | +85.6 | −31.2 | 0.298, 0.665, 0.094 |
| 0.60 / 0.6000 | +52.8 | +129.6 | −55.5 | 0.407, 0.991, 0.370 |
| 0.66 / 0.6655 | +69.4 | +147.1 | −74.0 | 0.420, 1.075, 0.371 |
| 0.90 / 0.9000 | +71.8 | +150.4 | −74.0 | 0.426, 1.120, 0.371 |

- **Before the features fill** (to about 0.27 d in the reference and 0.24 d in arm A), arm A runs off MORE than the
  reference (+36.6 L at 0.24 d) and has less R (−25 L).
- **While they are full** (0.30 to 0.60 d), arm A runs off less and stores more (+65 L in R over this window).
- **After the rain**, the reference's surface sends 19.6 L more to the edge (0.7854 to 0.8050 m³); arm A sends 1.1 L.
  That tail is 18.5 L of the 74 L.
- **Below 2 m**, where only the drywell or the well can supply water within 0.9 d, arm A is wetter from 0.12 d on.
  The difference grows to +150 L (+18 %: 0.994 against 0.844 m³).

### Where the difference sits (0.9 d)

| Region | Reference [L] | Arm A [L] | Arm A − reference [L] |
|---|---|---|---|
| Drywell end, rows 16–19, z 0–1 m | 379.1 | 470.6 | +91.5 |
| Drywell end, rows 16–19, z 1–2 m | 268.2 | 333.4 | +65.3 |
| Drywell end, rows 16–19, z 2–2.5 m | 150.1 | 171.8 | +21.7 |
| Drywell end, rows 16–19, z 2.5–3 m | 272.3 | 275.8 | +3.5 |
| Channel line, rows 0–12, z 2.0–2.5 m (0.5 to 1.0 m below the surface) | 328.1 | 243.6 | **−84.5** |
| Channel line, rows 0–12, other depths | 893.1 | 891.3 | −1.9 |
| Rows 13–15, all depths | 479.6 | 455.0 | −24.7 |
| **Total** (θ terms; arm A's Ss term adds 0.85 L) | 2770.6 | 2841.5 | **+71.0** |

- In rows 0–12, the deficit is −6.6 L per row. Most of it is under the channel: the coarse column 6, below arm A's seal,
  holds 4.3 L per row against the reference's 9.5 L.
- In the reference, the soil below the trench bottom is wetted from the trench. Under the trench's four fine columns
  (all depths below 2.69 m) this is 7.8 L per row, and the gain is smooth across x with its peak under the trench.
- In arm A, the channel's exchange enters the soil only beside the channel. It goes into columns 5 and 7, at the
  layers of the wall's contact bands (B11), and none goes through the bed.

### What this points to (closures, not convergence)

1. **Leading candidate, not shown: the drywell's wall exchange is larger than the reference well's exfiltration.** This
   is the largest term, +180 L at the drywell end.
   - **What points to the wall law rather than the supply:** while the drywell is full (0.30–0.60 d), water is spilled
     (0.37 m³), so the supply exceeds what the walls take. In that window the deep soil gains 1.70 m³/d in arm A against
     1.42 m³/d in the reference (+20 %).
   - **Why it is not shown:** the comparison rests on one window. The deep soil's gain also includes vertical
     redistribution of water that is already in the soil, not only the wall flux.
   - **Candidate parts, not separated:**
     - the radial slice columns: their geometry, r_out 0.5 m, the far pressure from the coarse host, and no vertical
       flow between slices;
     - the full-drywell head (B9);
     - the placement into (19,5), (19,7), (18,6).
   - **Before the fill**, the drywell's early surplus (+28 L deep at 0.24 d) also reflects supply. Arm A's channels
     pass more water down (item 2), and arm A's drywell fills 0.03 d sooner.
2. **The channel loses no water through its bed.** This gives −85 L at 0.5 to 1.0 m depth along rows 0–12. The
   reference's trench exfiltrates downward. Arm A's radial wall columns put the channel's exchange beside the channel,
   at the band layers, so the soil under the sealed column dries relative to the reference. The water that the channel
   does not lose there flows on to the drywell.
3. **After the rain:** the reference's surface water drains 19.6 L to the edge after 0.6 d; arm A sends 1.1 L, and its
   sumps capture 4.5 L more (1.5515 to 1.5560 m³). This tail is 18.5 L of the edge deficit. Where the rest of arm A's
   surface water at 0.6 d goes is not separated.
4. **Spill:** arm A's 0.371 m³ goes to EXIT and leaves at the edge. It is inside arm A's edge outflow (0.731 m³), so
   arm A's other runoff is 0.360 m³. Spill moves water but does not enter R directly.

### Not shown

- Which part of the drywell closure gives the +20 %. Each part needs a run (see Runs).
- Why arm A runs off more before the fill (+36.6 L at 0.24 d). The capture series of the two arms are not comparable:
  the reference's trench intake is not in its archive.
- Whether the bed loss and the drywell surplus are independent. Some of the water that the channel does not lose under
  its bed reaches the drywell, so the two terms are linked.

### Runs

- None was launched for this record.
- The executing session proposed one run: the baseline's call with `w4b_ladder.chain(..., r_out=0.25)` (a driver
  argument, about 5,400 s lone). The reviewer declined it for now. It moves the channel columns as well, so it does not
  separate the drywell part, and at 1.5 h it is Arik's call. The reviewer lists it for him in the final record.
- The full-drywell head (B9) and the slices' lack of vertical flow are in the coupler's code. They cannot be changed
  under §2's freeze.

## (b) C2: where S_eq(0.50) of 0.9564 against 0.98 comes from

**Sources (read only):** the reviewer's C2 baseline (`~/parflow-runs/armA_baseline/C2`: `coupled.npz` and the checkpoints
at 0 and 0.5 d), and the reference run's full fields
(`~/parflow-runs/trench_v1/summaries/trench_clay_feat_w0.3_sb1_pad_ps0.1_2storm_g48x24x16.npz`; the fill is fine columns
22–25, rows 0–22, all 16 layers). The construction is from `w4b3.case_spec("v8_open")` and `w4b_ladder.chain`. Script:
`c2_seq.py`.

**Reproduced:** V_net(0.5) 0.20516 m³ and ΔS_top 0.00304 m³, so V_tot 0.20819 m³ and S_eq 0.95640. The deficit
against S_drain 0.22976 m³ is 21.57 L: 21.45 L in the network and 0.11 L in the open top cells. The reference's
vessel_S of 0.9870 is a deficit of 6.42 L (Σ(φ_f − θ)V over the fill, recomputed from its fields).

**Where the network's deficit sits:**

| | Row or segment 0 (upstream) | 8 | 14 | 17 | 19–20 / rows 21–22 (outlet end) | Total |
|---|---|---|---|---|---|---|
| Arm A, V_max − V [L] | 1.59 | 1.10 | 0.74 | 0.56 | 0.47, 0.17 | 21.45 |
| Reference, (φ_f − θ)V [L] | 0.72 | 0.36 | 0.13 | 0.05 | 0.03, 0.00 | 6.42 |
| Ratio | 2.2 | 3.1 | 5.7 | 11 | | 3.3 |

- **Both arms have a level water surface across the sloping fill.**
  - Arm A: z_bed + (V/V_max) D is 0.8952 to 0.8953 m in channel segments 0 to 17.
  - Reference: the fill's top-cell pressure falls by 4 mm per row, which is the bed slope (0.02 × 0.2 m). That means a
    level water table, at 0.875 m.
  - So in both arms the upstream rows drain most, and the deficit has the same shape.
- **The size differs because of the storage law.**
  - Arm A's segments store V = n_f A (h − z_bed) (`geometry.py:50`), with one drainable porosity
    n_f = V_max / (A D) = 0.303 at every height. This is S_drain spread evenly over the 0.65 m above the IC water table.
  - The reference's fill keeps the zone just above its water table nearly saturated. In row 0 at 0.5 d, the two top layers
    are at S 0.938 and 0.53. In row 11 only the top layer is unsaturated, at S 0.823.
  - A small drop of level therefore drains little in the reference. In arm A it drains at 0.303 per metre. The ratio rises
    from 2.2 upstream to 11 near the outlet, where the drop is smallest.
- **The level is not the cause.** Arm A's volume-equivalent level is 2 cm ABOVE the reference's water table. At the
  reference's level, arm A's law would give a deficit of 28.6 L, not 21.45 L.

**Reading:** the registered hypothesis holds in a sharper form. The sloping chain sets WHERE the fill drains (the level
surface leaves the upstream end unsaturated in both arms). The linear storage law with one drainable porosity sets HOW
MUCH: about 3.3 times the reference's deficit at 0.5 d. The miss repeats at 4 and at 220 flagged chunks, so it does not
depend on the coupling's convergence. **Hypothesis, not tested:** a storage law V(h) built from the fill's retention curve above the water table would remove
most of the miss. That is a change to the frozen line, so this reading does not propose it as a run.

## (c) The spill hypothesis: tested, and corrected

**Source:** the per-piece drain records `m49_pieces` in both archives (per chunk, per drain piece, per sump cell:
`W_start_m` (the pond at the piece's start), `request_m_d`, `drain_m_d`, `spill_m_d`, and the cap `cap_m_d`). Sump-cell
area 0.05 m². Script: `spill_pieces.py`.

**The executing session's hypothesis (2026-12-16) was:** a pond grows during an uncapped full chunk and is released all at once when the cap binds at the
next chunk's start.

**What the records show:**
- The pond does not grow across a chunk. At each piece's start, the pond is the previous piece's inflow and nothing more:
  6.04 L after a full-length piece (0.00149 d), 1.51 L after a quarter piece, 3.03 L after a half piece. An uncapped drain
  takes all of it.
- **The release comes from the change of piece length.** The first piece of a refined quarter chunk starts with the pond
  of a full-length piece (6.05 L). The drain must take it within a piece one quarter as long, so it asks for 4 times the
  rate. The capacity cap is a rate, and it binds for 14 or more of the 19 cells (14 to 17 in the first twelve transitions). With the rim then at 0, the excess spills:
  2.37 L at 0.30148 d, 2.52 L at 0.30740 d, and so on. The full-length pieces before each release are uncapped, take
  their whole pond, and spill nothing.
- In G4, on (0.30, 0.4377] d, there are 24 such transitions, all with a length ratio of exactly 4. They carry 77.2 L of
  G4's 118.5 L spill. The baseline has none; its 113.5 L spills steadily through the 4 to 5 capped cells of every
  equal-length piece.
- **The totals:** over the window both runs bring nearly the same pond to the sumps (Σ W_start: 0.5767 m³ G4, 0.5743
  baseline). G4 drains 2.6 L less (0.4582 against 0.4608 m³) and spills 5.0 L more.
  - The extra spill fits the rule's inability to carry capacity from one piece to the next. In a long piece before a
    release, the drain is uncapped and leaves capacity unused. In the short piece after it, the pond exceeds the capacity
    and spills.

**Reading:** arm A's spill depends on the sequence of drain-piece lengths, not only on the inflow and the capacity. M50's
refinement creates long-to-short transitions. Each one moves a pond accumulated at one rate into a piece with a quarter of
the time, so the drain-on-the-piece-start rule spills where a rate-continuous rule would not. Here it changes the total by
5 L (about 4 % of the spill) and the timing strongly: 65 % of G4's spill is in 24 pieces. This is also why G4's edge
outflow is 5.8 to 6.3 L above the baseline's at 0.437 d (part (d): the edge difference follows the spill difference to
0.1 L up to 0.35 d).

## (d) G4 against the G3-flag baseline: the 5 L of spill (the no-run note of 2026-12-16)

`spill` is m³ per chunk and is summed. Cumulative values between chunk ends are linear interpolations. Source:
`spill_pieces.py`, last two blocks.

| t [d] | Spill, G4 / baseline [m³] | G4 − baseline, spill [L] | G4 − baseline, edge outflow [L] |
|---|---|---|---|
| 0.11, 0.20, 0.30 | 0 / 0 | 0.00 | 0.00 |
| 0.31 | 0.0051 / 0.0018 | +3.31 | +3.33 |
| 0.32 | 0.0113 / 0.0065 | +4.87 | +4.87 |
| 0.35 | 0.0316 / 0.0265 | +5.08 | +5.04 |
| 0.40 | 0.0745 / 0.0717 | +2.79 | +3.31 |
| 0.437363 | 0.1185 / 0.1131 | +5.41 | +6.32 |

- The difference starts when spill starts, near 0.30 d. The edge-outflow difference follows the spill difference to within
  0.1 L up to 0.35 d, so G4's extra edge outflow is its extra spill, which leaves through EXIT and the edge.
- On (0.30, 0.4377] d, G4 has 100 chunks (39 flagged). 57 are quarter-length refined chunks with 98.5 L of its 118.5 L;
  19 half-length chunks have 6.7 L; 24 full-length chunks have 13.3 L. The baseline has 48 full-length chunks (47 flagged)
  with 113.5 L.
- The mechanism is part (c). The note's first hypothesis (a pond that grows across a full chunk) did not hold.

## Archives read (sha256)

| File | sha256 |
|---|---|
| `~/parflow-runs/trench_v1/summaries/trench_clay_feat_w0.3_td0.3_well0.25_nogw_ic-150_sd0.6_h3_g48x20x48.npz` (C1 reference fields) | b214e33229edb32024d23810fd598556f8fa2c462e5631761263c04d839cfced |
| `~/parflow-runs/trench_v1/summaries/trench_clay_feat_w0.3_sb1_pad_ps0.1_2storm_g48x24x16.npz` (C2 reference fields) | 395e5499e405b9a895a162dd3a6d2ad9487373af05b4a99a79b9019709239afd |
| `validation/sanity/reference_series/rc_clay_dry_ref.npz` | b38482c698003d63719c05bd1293bac22cabdd7205e415083df1a3633617a2aa (registration §3) |
| `~/parflow-runs/armA_baseline/C1/coupled.npz` | 9c895d7e66783695743c7091a1c82d25eb9c67758d2d46c116ec3f04750a6452 |
| `~/parflow-runs/armA_baseline/C2/coupled.npz` | 1dd336a9f64670d4ec0c3ee95a41583bc29daec22b82be12e4b7ddadbaaf8a8b |
| `~/parflow-runs/w4b3e/A3/coupled.npz` (G4) | 8b9b89d34bc134fdb703c6b95a01a4555db860a76ed07b9780d2f0342b20b125 |

The baseline's chunk-end pressure files and checkpoints (`~/parflow-runs/armA_baseline/C1`, `C2`) are read by name. The
two `trench_v1/summaries` files are not on the never-clean list yet.

Scripts in `armA_network_rules__2026-12-17/` (sha256):

| Script | sha256 |
|---|---|
| `c1_maps.py` | bf3e19c744f52b501bf42e2e2f8b36a26b607314481b5398d910414cfd61c49a |
| `c1_timeline.py` | 47c802be5dd9a6ea22329c35d9ee74a5ef164c66b47de4dbf66ba13003ac49db |
| `c2_seq.py` | 5c1ff91f5a067aa380616a1438d282ff38ae4d0f7d682575ab62feb2f7cb9fb4 |
| `spill_pieces.py` | 4e98fc337a18c4df94f8f8ecd4b5f0df3f62b70f4211c086a24a3762cd917ef1 |
