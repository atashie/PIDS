# W3 (Mac part) — sidecar core: chunk driver, kernel, sump round trip, pfb I/O — PRE-REGISTRATION (2026-09-23)

**Parent:** represented-network plan rev. 3 §3.4–§3.7, §6 W3. **Scope split:** W3's ParFlow-side items
(verify each §3.7 key in the container, restart overhead, Δt_h-halving at the acre grid with the G0
skin) need the WSL box and stay on its handoff list. This registration covers the ENGINE-AGNOSTIC
core that every host adapter uses, built and tested on the Mac against a mock host.

## 1. What is built (`network/pids_network/sidecar/`)

| Module | Content |
|---|---|
| `pfb.py` | pure-numpy ParFlow binary (`.pfb`) reader/writer: big-endian header (X Y Z, NX NY NZ, DX DY DZ, n_subgrids) + one subgrid (ix iy iz nx ny nz rx ry rz) + z-major doubles, arrays as `[z, y, x]` like pftools |
| `kernel.py` | distribution kernel: for a segment centreline, the host columns whose centres lie within ρ = max(DX, 2 r_w); uniform normalized weights (mesh-independent totals by construction); per-cell drain limit = drainable water over the chunk |
| `host.py` | the `Host` interface a sidecar needs (grid, `run_chunk(dt, top_flux, sub_source)`, reads of pond, removed-drain volume, kernel pressure) and `MockHost`: bucket columns (pond, soil store with capacity and infiltration capacity; lined cells infiltrate nothing), instant downslope sheet routing into the sump column, sump overtopping above the rim d_s → runoff_out; closed subsurface |
| `coupler.py` | the §3.6 loop: per chunk set drain (= pond/Δt + Q̂_in, zeroed after dry-out), return (overflow of full segments), kernel-distributed wall-exchange sources from the previous chunk; run the host; read what the host actually removed from the sumps and feed it to the network (so capture is exact by construction; the lag is in the drain term only); integrate network + per-segment radial sub-models (far field Dirichlet = kernel-cell pressure, wall head from the segment level); global ledger `rain + runon = ΔS_host + ΔS_pond + ΔS_network + runoff_out + subsurf_out + Q_outlet + resid` |
| `chunking.py` | adaptive chunk length: min(Δt_max, 0.3 d_s / q_in,max) during rain (rev. 3 R3-2) and the network response time n_f w D L / Q_out,max |

Wall geometry closure (declared): a channel segment's wetted wall = two sides of height (h − z_bed) plus
the bottom, modelled as ONE cylindrical sub-model at the equivalent radius r_eq = (2D + w)/(2π) with
wall head ψ_w = (h − z_bed)/2 (mean submergence) and wall area = (2(h − z_bed) + w)·L; the dry part of
the wall (height D − (h − z_bed)) is a second sub-model under the entry gate. Tunnels: r_w = r_t.

## 2. Gates (Mac part)

| Gate | Test | Criterion |
|---|---|---|
| pfb | write→read round trip of a random (nz, ny, nx) field + header | exact (bit-identical doubles, header values) |
| kernel-weights | weights sum to 1 per segment; refining DX by 2 leaves the distributed TOTAL unchanged; the footprint equals the analytic band 2ρL + πρ² within 15 % (ρ = max(DX, 2 r_w) shrinks with DX by design) | as stated |
| kernel-limit | a drain sink larger than a cell's drainable water is capped at that water | as stated |
| chunk-rule | chunk length obeys Δt·q_in,max/d_s ≤ 0.3 and ≤ the network response time | as stated |
| **round-trip (two-cell toy)** | rain on an upslope cell routes into a lined sump cell; the sidecar drains it into a one-segment network with a weak outfall; the segment fills, overflows, returns to the sump, the sump overtops to runoff_out | ledger residual < 1e-10 of rain; every volume non-negative; return only while the segment is full; runoff_out > 0 only after the return starts |
| **Δt_h-halving** | the same toy at Δt_h, Δt_h/2, Δt_h/4: outlet volume and runoff_out converge | successive differences shrink by a factor 0.35–0.65 (first-order lag) |
| exchange-in-loop | the toy with a radial sub-model on the segment (dry loam far field): wall exchange is booked as a host source, ledger closes, sub-model ΔS diagnostic reported | residual < 1e-8; diagnostic printed |

## 3. Registered expectations
- Capture is exact by construction (the host's own removed volume is what the network receives), so
  the only chunk-lag error is in the drain-rate setting; halving Δt_h halves it (first order).
- The Q̂_in term makes the steady sump pond ≈ one chunk of inflow rather than 5× (rev. 3 R3-2).
- The pfb writer cannot be verified against pftools here; the WSL box does that first (a file written
  here must load with `parflow.tools.io.read_pfb` and match to the bit). Registered as the first W3
  container check.

## 4. Deviations
1. **Net top flux (found on the two-cell toy, logged before the gates were called):** a host sees ONE net
   top flux per cell, so rain and return that land on a sump cell while the drain is on are consumed
   by the drain before they reach the pond. Captured volume = what the host removed from the pond +
   min(rain + return, drain) × Δt. Without this the ledger leaked exactly one cell-chunk of rain.
2. **Drain capped at the network's remaining capacity + current outlet rate:** the registered
   mechanism (drain everything, return the overflow) produced a capture → overflow → return →
   capture circulation whose booked return volume grew ∝ 1/Δt_h. With the cap, a full outlet-limited
   network leaves water in the sump, which overtops in the host (the plan's §3.4 intent); the return
   path is kept for overflow produced inside a chunk. The round-trip gate's event ordering became
   fill → overtop, return = 0 in the steady case.
