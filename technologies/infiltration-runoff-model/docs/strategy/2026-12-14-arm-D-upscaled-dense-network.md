# Arm D: the upscaled dense network, paper study (2026-12-14)

**For:** `docs/plans/2026-12-14-architecture-comparison-registration.md` §4, arm D. **By:** the reviewer session.
No run was made. The hypothesis was the reviewer's own (strategic review §5), so this page is to be read against the
records by Codex before it is relied on. Statements about the records cite them; the rest is argument.

## 1. The idea

At patent spacing the channels are 0.25 to 0.3 m wide and 0.9 to 1.5 m apart (plan R3-1, line 429). A field of them repeats
every metre. A model of the whole field does not need to see each channel if one repeat unit can be described well enough.
The host then uses cells of a metre or more, and each cell carries the channels inside it as extra terms.

## 2. What each host cell would have to carry

| Term | Content | Evidence in the records |
|---|---|---|
| 1. Fill storage | A store per unit area, `phi_d * w * D / s`: 29.4 mm for the W5-i design (prereg §2.1). One unknown per column: the fill level | Storage identity holds in clay and is independent of fill conductivity over 5.8x to 58,000x (plan §1, E1/E2 record) |
| 2. Capture | Ponded water enters the store before it runs off, while the store has room. No cell is more than half a spacing from a channel | Sump capture is the mechanism of V2; its switching is where the sidecar flags (W4b-3e, W4b-3f) |
| 3. Fill to soil, and back | Lateral exchange through the channel walls and base, with memory of earlier wetting | The storage rule breaks in loam by -23 % (the matrix wicks sideways) and storm 2 delivers +22 % against storm 1 (plan §1, B' batteries R1, R2). So this term is load-bearing and has history |
| 4. Conveyance | Darcy flow along the channels: a layer with transmissivity `K_f * w * h_f / s` in the channel direction only, with outlets and blocks at their true places | Delivery is head-driven and outlet-controlled; one row of clay cuts it 500x (plan §1, FO spike §5) |
| 5. Soil between channels | Ordinary infiltration on the fraction `1 - w/s` of the surface | G0 |

Term 3 decides the method. Three forms, in rising cost:

- **(a) Transfer coefficient** between a fill continuum and the soil (dual-permeability form, Gerke and van Genuchten 1993).
  Cheap. It cannot hold a sharp wetting front, so it will be poor at first wetting of dry clay, which is case C1's regime.
- **(b) Table** from unit-cell runs. No memory unless the table has state variables; the two-storm result argues against it.
- **(c) Nested lateral grid:** each column carries a short 1-D Richards grid from the channel wall to the mid-spacing plane,
  solved inside the host's Newton iteration (the MINC idea, Pruess and Narasimhan 1985). It keeps the front and the memory.
  The repository's 1-D Richards machinery (`exchange.radial.RadialRichards`: residual, Jacobian, Kirchhoff mean) can be reused
  for it. The closure is not the one V7 tested: that sub-model is cylindrical, ends at 0.5 m on the host's pressure, overlaps
  soil that the host cells also hold, and runs without gravity. A nested grid must own the soil between channels, end at the
  mid-spacing plane with no flow, and carry gravity drainage. None of the three is tested.

## 3. Relation to the present plan and to arm B

*Rewritten on the executing session's correction, checked against plan §3.1 lines 114 to 117 and the W5-i record §0.2.
The first draft called arm D "the sparse mode solved in one system". That was wrong.*

- **Arm D is not the plan's sparse mode.** The plan limits sparse mode (1 m cells) to spacings of about 3 cells or more, because
  at patent spacing "the sump scheme would line and roughen most of the surface, erasing the host partition". A sparse column
  with a channel is lined under its top cell and has no soil infiltration. Terms 2 and 5 above are therefore new closures.
- **W5-i says nothing about them.** It ran the sparse closure on a patent-spacing design, outside the plan's own range. Every
  completed chunk ran all 24 evaluations of the interface loop and was accepted at a quarter length; whether the last iterate
  met the tolerance is not archived. That is evidence about the coupling, not about arm D's terms.
- **Arm D shares arm B's solver but not its fate.** It needs one implicit system, so it needs what arm B builds. But arm B's
  switches are per segment (full or empty, the wall gate, the sump), while arm D's terms are per cell and can take smoother
  forms. A stall of arm B does not condemn arm D, and a success of arm B does not validate arm D's terms.

So arm D is a new closure set with no test behind it. Its terms need their own unit-cell test (§5, test 2).

## 4. Limits

- **Only dense, repeating fields.** A drywell or a single trench is not periodic. Those need arm B's represented feature
  or a meshed feature (arm C).
- **Edges.** The first and last channels, outlets and the daylight return (intake over the upper 2.8 m, return over the last
  metre: plan §1) vary over metres along the channel. A 1 m cell along the channel resolves that; a coarser one does not.
- **Along-slope surface routing between channels** is lost below the spacing. With contour channels this is the point of
  the design, but a channel that overflows spills to the next one; term 2 must pass the overflow on.
- **No reference at patent spacing exists.** The references are single trenches in a closed 3 m x 4 m box
  (`validation/sanity/reference_series/MANIFEST.md`). A closed box is a repeat unit at the box's width, not at 1 m.
  The W5-i dense run is not a reference: it is the sidecar's dense mode and failed its own balance check (-1.16 %).

## 5. What would test it, and at what cost

1. **With no new reference:** run C3 (loam trench) in arm B's solver twice, once with the host cell at the trench width and
   once with a 1 m cell carrying terms 1 to 3. The difference is the upscaling error for a single trench in a closed box.
   This is one extra run of arm B, if arm B reaches C3.
2. **With one new reference:** a resolved 2-D cross-section of one repeat unit at 1 m spacing (16 x 48 cells at 0.0625 m),
   loam and clay, the 300 mm storm, the 25 mm storm and the two-storm sequence. Small, but the resolved ParFlow runs stalled
   on some cases (plan §1), so its cost is not known in advance.

## 6. Recommendation

Spend nothing more on arm D in this comparison: arm B's ten days will not cover its own three cases (registration §6).
If the route chosen is monolithic, take up test 2 first, because it is the only test of terms 2, 3 and 5 at patent spacing.

Size of the gain if it works, by cell count only (no run time is claimed): a quarter acre at 3 m depth and 0.0625 m layers
is about 800,000 cells at 0.25 m and about 50,000 at 1 m.
