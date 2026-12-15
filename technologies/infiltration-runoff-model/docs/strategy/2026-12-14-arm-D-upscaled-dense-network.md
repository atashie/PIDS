# Arm D: the upscaled dense network, paper study (2026-12-14)

**For:** `docs/plans/2026-12-14-architecture-comparison-registration.md` §4, arm D. **By:** the reviewer session.
No run was made. The hypothesis was the reviewer's own (strategic review §5), so Codex read this page against the
records (2026-12-15, read-only). It found errors in §2 to §5; they are corrected below and listed in §7. The reviewer
checked each cited line before changing the page. Statements about the records cite them; the rest is argument.

## 1. The idea

At patent spacing the channels are 0.25 to 0.3 m wide and 0.9 to 1.5 m apart (plan R3-1, line 429). A field of them repeats
every metre. A model of the whole field does not need to see each channel if one repeat unit can be described well enough.
The host then uses cells of a metre or more, and each cell carries the channels inside it as extra terms.

## 2. What each host cell would have to carry

| Term | Content | Evidence in the records |
|---|---|---|
| 1. Fill storage | A store per unit area, `phi_d * w * D / s`: 29.33 mm for the W5-i design (39 channels over 40 m; W5-i record line 197). One unknown per column: the fill level | Storage identity holds in clay and is independent of fill conductivity over 5.8x to 58,000x (plan §1, E1/E2 record) |
| 2. Capture | Ponded water enters the store before it runs off, while the store has room. No cell is more than half a spacing from a channel | Sump capture is the mechanism of V2. The sidecar's flags are capture-limited (W4b-3e), but their cause is not established: W4b-3f found the residual still falling smoothly at every flag |
| 3. Fill to soil, and back | Lateral exchange through the channel walls and base, with memory of earlier wetting | The storage rule breaks in loam by -23 % (the matrix wicks sideways) and storm 2 delivers +22 % against storm 1 (plan §1, B' batteries R1, R2). So this term is load-bearing. The two-storm result shows history in the system; it does not show that the history sits in the wall exchange alone |
| 4. Conveyance | Darcy flow along the channels: a layer with transmissivity `K_f * w * h_f / s` in the channel direction only, with outlets and blocks at their true places | Delivery is head-driven and outlet-controlled; one row of clay cuts it 500x (plan §1, FO spike §5) |
| 5. Soil between channels | Ordinary infiltration on the fraction `1 - w/s` of the surface | G0 tests the partition of a featureless host only, not infiltration beside channels |

Term 3 decides the method. Three forms, in rising cost:

- **(a) Transfer coefficient** between a fill continuum and the soil (dual-permeability form, Gerke and van Genuchten 1993).
  Cheap. It cannot hold a sharp wetting front, so it will be poor at first wetting of dry clay, which is case C1's regime.
- **(b) Table** from unit-cell runs. No memory unless the table has state variables; the two-storm result argues against it.
- **(c) Nested lateral grid:** each column carries a short 1-D Richards grid from the channel wall to the mid-spacing plane,
  solved inside the host's Newton iteration (the MINC idea, Pruess and Narasimhan 1985). It keeps the front and the memory.
  The repository's 1-D Richards machinery (`exchange.radial.RadialRichards`: residual, Jacobian, Kirchhoff mean) can be reused
  for it. The closure is not the one V7 tested: V7 is cylindrical and gravity-free, with a prescribed far pressure at
  R_out = 1 m and no coupled host (W2 record line 32); in production the sub-model also overlaps soil that the host cells
  hold (plan line 157). A nested grid must own the soil between channels, end at the mid-spacing plane, and carry gravity
  drainage. None of the three is tested.
- **The no-flow mid-plane is itself an assumption.** Equal spacing does not make a finite, sloping, spill-connected field
  reflection-symmetric; water can cross the mid-plane. The W5-i review says so of the same idea (record lines 87 to 88).
  So form (c) needs either a mid-plane exchange term or a test that shows the no-flow plane is good enough.

## 3. Relation to the present plan and to arm B

*Rewritten on the executing session's correction, checked against plan §3.1 lines 114 to 117 and the W5-i record §0.2.
The first draft called arm D "the sparse mode solved in one system". That was wrong.*

- **Arm D is not the plan's general sparse mode.** Plan §3.1 limits the lined-sump sparse scheme (1 m cells) to spacings
  of about 3 cells or more, because at patent spacing it "would line and roughen most of the surface, erasing the host
  partition".
- **But a fractional closure at patent spacing was authorised and built: W5-i.** Plan revision 3.1 (line 336) ordered a
  dense-vs-sparse comparison at patent spacing "with the fractional-coverage capture closure". Its sparse cell has no liner
  and no seal, soil porosity and conductivity scaled by 0.75 in the channel's layers, and capture into a pit (W5-i prereg
  §2.3, lines 108 to 112). So terms 2 and 5 are not wholly new. Arm D overlaps that construction and differs from it in
  who owns the soil, the wall boundary, and conveyance.
- **What W5-i showed.** Coupling: every completed sparse chunk ran all 24 evaluations and was accepted at a quarter
  length; whether the last iterate met the tolerance is not archived (record line 210). Closure: the sparse construction
  routed 97.5 % of the surface as pits against 24.375 % in the dense run, flattened the mean slope from -0.0151 to -0.0005,
  and booked rain into the network differently (record lines 165 to 167, 187 to 188). Its own conclusion is that a usable
  sparse closure "needs a stated way to keep the non-channel surface's routing" (line 196). Arm D's term 2 must answer that.
- **Arm D shares arm B's solver but not its fate.** It needs one implicit system, so it needs what arm B builds. But arm B's
  switches are per segment (full or empty, the wall gate, the sump), while arm D's terms are per cell and can take smoother
  forms. A stall of arm B does not condemn arm D, and a success of arm B does not validate arm D's terms.

So arm D is a variant of a closure that has been tried once, at patent spacing, and did not pass. It has no test of its own.

## 4. Limits

- **Only dense, repeating fields.** A drywell or a single trench is not periodic. Those need arm B's represented feature
  or a meshed feature (arm C).
- **Edges.** The first and last channels, outlets and the daylight return (intake over the upper 2.8 m, return over the last
  metre: plan §1) vary over metres along the channel. A 1 m cell along the channel resolves that; a coarser one does not.
- **Along-slope surface routing between channels** is lost below the spacing. With contour channels this is the point of
  the design, but a channel that overflows spills to the next one; term 2 must pass the overflow on.
- **No resolved reference at patent spacing exists.** The references are single features (trenches, drywells, outlet
  cases) in 3 m x 4.8 m pad boxes or 3 m x 4 m outlet boxes (`validation/sanity/reference_series/MANIFEST.md`;
  `parflow/cases/w4b_ladder.py` line 112). A closed box is a repeat unit at the box's width, not at 1 m.
  The W5-i dense run is not a reference: it is the sidecar's dense mode and failed its own balance check (-1.16 %).

## 5. What would test it, and at what cost

1. **With no new reference:** run C3 (loam trench) in arm B's solver twice, once with the host cell at the trench width and
   once with a 1 m cell carrying terms 1 to 3. The difference is an upscaling error for a single trench in a closed box; it says nothing about neighbours or slope.
   This is one extra run of arm B, if arm B reaches C3.
2. **With one new reference:** a resolved 2-D cross-section of one repeat unit at 1 m spacing (16 x 48 cells at 0.0625 m),
   loam and clay, the 300 mm storm, the 25 mm storm and the two-storm sequence. Small, but the resolved ParFlow runs stalled
   on some cases (plan §1), so its cost is not known in advance. A single repeat unit with no-flow sides assumes the symmetry questioned in §2; the
   test needs a sloping strip of several channels beside it.

## 6. Recommendation

Spend nothing more on arm D in this comparison: arm B's ten days are not expected to cover its own three cases (the executing session's estimate, registration §6).
If the route chosen is monolithic, take up test 2 first, because it is the only test of terms 2, 3 and 5 at patent spacing.

Size of the gain if it works, by cell count only (no run time is claimed): a quarter acre at 3 m depth and 0.0625 m layers
is about 800,000 cells at 0.25 m and about 50,000 at 1 m (W5-i's 1,040 m² field: 798,720 and 49,920).

## 7. Codex read, 2026-12-15

Read-only, against the records. Each point was checked by the reviewer at the cited line before the page was changed.

| Codex finding | Action |
|---|---|
| §3 misread W5-i: the fractional closure at patent spacing was authorised (plan line 336) and has no liner or seal | §3 rewritten |
| "W5-i says nothing about the closure" overstated: the record names the pit coverage, slope and delivery-booking differences | §3 rewritten |
| V7 used R_out = 1 m, prescribed far pressure, no host; overlap belongs to the production evaluator | §2 (c) corrected. Plan line 157 not re-opened by the reviewer |
| Capture flags do not establish switching as cause; G0 is featureless; two-storm history is not uniquely wall memory | §2 table corrected |
| 29.4 mm is 29.33 mm | corrected |
| References include drywells and outlets; pad boxes are 3 x 4.8 m | §4 corrected |
| Periodic spacing does not imply reflection symmetry (omitted objection) | added to §2 and §5 |
| "Ten days will not cover" is an estimate | §6 reworded |

Confirmed by Codex without change: the clay storage identity over 5.8x to 58,000x, the loam -23 % and storm-two +22 %, the
500x blockage effect, the dense run's -1.16 % balance failure, and the cell counts.
