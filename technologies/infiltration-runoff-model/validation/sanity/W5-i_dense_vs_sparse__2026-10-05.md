# W5-i — the fractional-coverage sparse closure and the quarter-acre dense-vs-sparse comparison (2026-10-05)

**Prereg:** `docs/plans/2026-10-05-W5-i-dense-vs-sparse-prereg.md` (`6ed67a8`, committed before any build or run). Two §7
deviations were each logged before any W5-i reading:
1. `605d337`: S1's sparse runs stopped on cost;
2. `1405425`: sparse S2 stopped, and no L2.

**Authority:** Arik, 2026-10-05: "proceed with d". It ran in parallel with W4b-2
(`validation/sanity/W4b-2_transfer_V8_N_V4__2026-10-05.md`).

**Archive:** `~/parflow-runs/w5i/`:
- `W5i_gates.json`;
- `W5i_dense_S2_L1.json` and `dense_S2_L1/`, `dense_S2_L1_ctl/`;
- the partial run directories of the stopped sparse runs (`sparse_S1_L1/`, `sparse_S2_L1/`), with no JSON;
- the logs.

## 0. Verdict

1. **W5-i is not readable as registered** (`W5i_gates.json`: every comparison missing; `passes` false).
   - S1 was not run: deviation 1, cost.
   - S2 L1's dense half fails G-run on its host books: −11.6 L on 1.0 m³ of rain, −1.16 %, with its featureless control at
     −1.59 %.
   - The sparse S2 run was stopped at chunk 16 (deviation 2).
   - L2 was not run.
2. **The registered sparse closure does not converge on its interface loop.**
   - In every chunk of both sparse runs from chunk 0, `FEEDBACK_1D` (host = True) ran to its limit: 8 iterates at the
     nominal length, half and a quarter, i.e. 24 host runs. **9 of 10 chunks (S1) and 16 of 17 (S2).**
   - Each chunk was then accepted flagged at a quarter length, at about 4 min wall per accepted chunk. The prediction was
     ≤ 10 min per run.
   - The cause is the named risk (§2.3 (e)). The sparse far field is the cell's own band, the cell its exchange is placed
     into, so each iterate's exchange moves the pressure it is read against. At DX 1 with a channel in every cell no ring
     exists.
   - The dense mode's ring at the midlines does converge: one flagged chunk in 31 on dense S2 L1.
3. **Dense S2 L1** (the scoped construction at the new geometry; its readings are not interpreted, because it fails G-run):
   - P = 0, against its featureless control's 0: 25 mm on dry loam makes no runoff, with or without the channels.
   - N_d = 24.2 L per metre of strip (629 L over the quarter acre). It is all exchanged to the soil within the chunk it
     arrives in: the network's peak fill is 0.000.
   - **S2 therefore cannot discriminate the partition** (both modes would give P = 0). Its N_d is the comparison that
     remained.
4. **Where the cost goes:** on dense S2 L1 the sub-models took 1,200 s of 1,449 s and the host 56 s. A 0.25 m field's cost
   is its walls' 1-D models, not ParFlow.

## 1. What was built

All tests first:
- **The host's fractional soil:** porosity and Ks × (1 − f_c) in the channel cells' top 5 layers, written as `PFBFile`
  fields; storage by field. ParFlow's own `perm_x` output reads 0.1875 / 0.25 m/d as built.
- **The coupler's rain split and spill chain:** the host's share on the sump cells, the direct share through `supply`;
  the ledger's rain is the host's.
- **The strips, networks, supply, meters and gates.**

The defaults of every touched module are unchanged: the recorded paths' tests pass (W4b-2 record §4).

## 2. Findings for the next registration (Arik's call)

1. **The sparse far field.**
   - At patent spacing on a 1 m host, no cell outside the channel's own exists to sample. A far boundary that does not
     read the host would remove the feedback that does not converge: no-flow at the symmetry line R_out = S/2 between
     identical channels.
   - It is a new closure, and the comparison then tests the symmetry assumption too.
2. **The 3 m host's books** (shared with W4b-2 V4): the dense strip's −1.2 % and its featureless control's −1.6 % at
   tol 1e-6. The measured remedy is tol 1e-7 (G0 §7.15). Registered with the references' own books standard, it would make
   the dense side readable.
3. **S2 does not discriminate P on dry loam.** A non-filling storm that still makes runoff (e.g. 1.0 m/d × 0.05 d, as G0's
   intense cell, or a wetter antecedent) would.
4. **The cost is the sub-models.** Seasons and sweeps need the batched stack (K1's `PlanarStack`, here extended to
   cylinders) for the lumped contact as well.
5. **The reduction to a 1 m strip stands** as a cheap, exact computation of a uniform quarter-acre plane. It is the
   design choice flagged for Arik (prereg §2.1).

## 3. What is not established

- Any dense-vs-sparse delta.
- Whether sparse mode can carry W5 (ii).
- The fractional closure's partition.

Plan §6 says W5 (ii) stays dense unless a sparse closure passes W5 (i). Nothing here changes that.
