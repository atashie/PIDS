# W3 (Mac part) — sidecar core on a mock host — RECORD (2026-09-23)

**Pre-registration:** `docs/plans/2026-09-23-W3-sidecar-core-prereg.md` (committed before the runs,
`05ef08c`; deviations in its §4). **Plan:** rev. 3 §3.4–§3.7, §6 W3. **Built on:** the Mac
(`network/pids_network/sidecar`). **Evidence:** `network/tests/test_pfb.py`, `test_sidecar.py`
(9 gates); whole network suite 81 pass + 3 skip. **Not done here (WSL list):** the ParFlow-side W3
items — verify each §3.7 key in the container, the pfb writer against pftools, restart overhead,
Δt_h-halving at the acre grid with the G0 skin.

## 1. Verdict

The engine-agnostic sidecar mechanics work and close their books: the chunk driver, the kernel, the
sump drain/return round trip and the wall-exchange booking run on a two-column mock host with ledger
residuals ≤ 1e-10 of rain, and the coupling error converges at first order in Δt_h (successive
differences halve: 4.4e-3 → 2.4e-3 → 1.2e-3 m³). Two mechanics had to change from the registered
description, both logged before the gates were called (prereg §4): the net-top-flux capture rule and
the capacity-capped drain. They are host-independent findings and carry into the ParFlow adapter.

## 2. Gate table

| Gate | Result | Status |
|---|---|---|
| pfb round trip | exact (doubles bit-identical, header, z-major big-endian layout checked byte-wise) | PASS (pftools cross-check pending on WSL) |
| kernel weights | weights sum to 1; total exact at DX 1 m and 0.5 m; footprint within 15 % of the analytic band 2ρL + πρ² (6 % / 3 %) | PASS |
| kernel drain limit | capped at the cell's drainable water over the chunk | PASS |
| chunk rule | min(Δt_max, t_response, 0.3 d_s/q_in,max) | PASS |
| **two-cell round trip** | rain on the upslope cell routes into the lined sump; drained into a 0.036 m³ segment with a weak outfall; the segment fills (t_full) before the sump overtops (t_run); pond peaks exactly at the rim d_s; every volume ≥ 0; resid/rain 3.8e-12; return = 0 (no circulation) | PASS |
| blocked outlet | dS_network = V_max to 1e-9; resid/rain < 1e-10 | PASS |
| **Δt_h-halving** | Δt_h = 1/48, 1/96, 1/192, 1/384 d: Q_outlet 0.07428 → 0.07769 → 0.07947 → 0.08037 m³; runoff_out 0.10152 → 0.10054 → 0.09997 → 0.09969; successive \|ΔQ\|+\|Δrunoff\| = 4.38e-3, 2.36e-3, 1.18e-3 (ratios 0.54, 0.50) | PASS (first order) |
| exchange in loop | one radial sub-model (loam, ψ_far = −1 m, r_eq = (2D + w)/2π = 0.143 m, N = 32) on the segment: exchange 0.1313 m³ left the network over 0.375 d and arrived in the host soil (source_total identical); resid = 0; sub-model closure 5e-13 | PASS |

Timing: the two-cell toy runs 54 chunks of 1/144 d with a sub-model in well under a second.

## 3. What the mock host taught (host-independent)

1. **A host sees one net top flux per cell.** Rain (and return) landing on a sump cell while its drain
   is on never reach the pond; the drain consumes them. The captured volume the network must receive is
   `removed_from_pond + min(rain + return, drain) × Δt`, not the removed pond alone. In ParFlow the same
   holds for the OverlandFlow BC, so the sidecar books the sump cells' rain as captured whenever the
   drain is on (the ledger leaked one cell-chunk of rain before this).
2. **Drain no more than the network can take.** Draining the whole pond every chunk into a full,
   outlet-limited network and returning the overflow produces a capture → overflow → return → capture
   loop whose booked volume grows ∝ 1/Δt_h (0.35 → 0.66 → 1.29 → 2.55 m³ across the halving ladder —
   conserved, but a circulation). Capping each sump cell's drain at
   `[(V_max − V)/Δt + Q_out(now)] / (n_cells · A_cell)` removes it: the sump fills to the rim and the
   host overtops it, which is the plan's §3.4 return mechanism realized by topography. The return
   top flux is kept only for overflow produced inside a chunk (zero in the steady case).
3. **The Q̂_in term does what rev. 3 R3-2 intended:** the steady sump pond is one chunk of inflow, and
   the drain lag is the only first-order term left (the halving ladder shows it).

## 4. Declared closures used here (carried into W4)

- Wetted channel wall = one cylindrical sub-model per segment at r_eq = (2D + w)/(2π), wall head =
  half the submergence, area scaled by the wetted fraction (2d + w)/(2D + w); the dry part of the wall
  (entry gate) is not exercised on the mock host (its far field is dry) — V2b in W4 exercises it.
- Far field = Dirichlet at the mean kernel-cell pressure, read at the start of each chunk.
- Exchange is explicit per chunk (network step first with last chunk's capture, host chunk second with
  this step's exchange as its source); the last chunk's capture is a `pending` ledger term.

## 5. Open for the WSL box (added to `scratch/NEXT-SESSION-PROMPT.md`)

pfb cross-check with `parflow.tools.io.read_pfb`; `OverlandFlowPFB` / `EvapTransFileTransient` /
`Mannings PFBFile` / `OverlandDiffusive` / `FlowBarrierZ` key verification on a 2 × 2 column deck;
restart-chunk overhead vs monolithic; then the ParFlow `Host` adapter (unwritten: it needs those keys).
