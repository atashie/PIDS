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
- `W5i_review.json` (the Codex review's numbers, read only from the above; §4).

## 0. Verdict

1. **W5-i is not readable as registered** (`W5i_gates.json`: every comparison missing; `passes` false).
   - S1 was not run: deviation 1, cost.
   - S2 L1's dense half fails G-run on its host books: −11.6 L on 1.0 m³ of rain, −1.16 %, with its featureless control at
     −1.59 %.
   - The sparse S2 run was stopped at chunk 16 (deviation 2).
   - L2 was not run.
   > **Review 2026-10-06 (§4.1):** keep this verdict. The registered S2 N_d criterion also compares two different accounting
   > boundaries (dense: the network after the host's footprint top cells; sparse: the network from the first drop), so its
   > reading would not have been a spatial-resolution error even with both runs readable.
2. **The registered sparse closure does not converge on its interface loop.**
   - In every chunk of both sparse runs from chunk 0, `FEEDBACK_1D` (host = True) ran to its limit: 8 iterates at the
     nominal length, half and a quarter, i.e. 24 host runs. **9 of 10 chunks (S1) and 16 of 17 (S2).**
   - Each chunk was then accepted flagged at a quarter length, at about 4 min wall per accepted chunk. The prediction was
     ≤ 10 min per run.
   > **Review 2026-10-06 (§4.3):** counted again from the native decks (`W5i_review.json` → `ladders`). "9 of 10" and "16 of 17"
   > read as if one chunk were an exception; none was. **Completed chunks:** S1 0–8 and S2 0–15, each with exactly 24
   > evaluations (8 each at 0.003472 / 0.001736 / 0.000868 d), and each next chunk started from that chunk's 24th
   > evaluation (its ICPressure file). So every completed chunk was accepted at the quarter length after at least 23
   > iterates above tol_p. **Started, not completed:** S1 chunk 9 (4 evaluations) and S2 chunk 16 (2), stopped by hand. No
   > coupled result, iterate archive or checkpoint exists for either run, so whether the 24th iterate met the tolerance
   > (accepted converged or flagged) is not archived. "Accepted flagged" is withdrawn; "accepted at the quarter length
   > after 23 non-converged iterates" stands.
   - The cause is the named risk (§2.3 (e)). The sparse far field is the cell's own band, the cell its exchange is placed
     into, so each iterate's exchange moves the pressure it is read against. At DX 1 with a channel in every cell no ring
     exists.
   > **Review 2026-10-06 (§4.3):** narrowed. The own-cell far field is a **plausible hypothesis**, not an established cause. The
   > sparse runs also differ from dense S2 in direct supply, the fractional soil, the coupling geometry, the far-field
   > feedback and the surface routing (§4.2). Without per-iterate residual components the limiting interface term is not
   > identified.
   - The dense mode's ring at the midlines does converge: one flagged chunk in 31 on dense S2 L1.
   > **Review 2026-10-06:** confirmed from the decks: dense chunk 16 is the one chunk with 24 evaluations, and it is the one
   > `fb_flag` marks. The other 30 used 3 or 7.
3. **Dense S2 L1** (the scoped construction at the new geometry; its readings are not interpreted, because it fails G-run):
   - P = 0, against its featureless control's 0: 25 mm on dry loam makes no runoff, with or without the channels.
   - N_d = 24.2 L per metre of strip (629 L over the quarter acre). It is all exchanged to the soil within the chunk it
     arrives in: the network's peak fill is 0.000.
   - **S2 therefore cannot discriminate the partition** (both modes would give P = 0). Its N_d is the comparison that
     remained.
   > **Review 2026-10-06 (§4.1, §4.2):** corrected. Only dense and its featureless control completed; **sparse P on S2 is
   > untested.** "Both modes would give P = 0" is withdrawn. And N_d was not a like-for-like comparison: per metre of
   > strip, sparse's direct supply is fixed at 243.75 L, while dense N_d was 24.198 L. To come within dense's +10 %
   > (26.617 L) with zero capture, sparse would have had to **return at least 217.133 L, 89 % of its supply**, in a
   > storm registered as non-filling. That is an accounting constraint, not a prediction; my registration did not check
   > it.
4. **Where the cost goes:** on dense S2 L1 the sub-models took 1,200 s of 1,449 s and the host 56 s. A 0.25 m field's cost
   is its walls' 1-D models, not ParFlow.
   > **Review 2026-10-06 (§4.5):** narrowed to this strip and this storm. Other geometries and seasons are not shown to have the
   > same bottleneck. Profile and batch after a closure is chosen.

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
   > **Review 2026-10-06 (§4.3):** a no-flow boundary is a **separate candidate closure**, not a fix to this one. Equal spacing
   > does not make this finite, sloping, spill-connected field reflection-symmetric, and a cylinder's outer boundary is not
   > the plane halfway between trenches. If registered, it needs its own represented soil volume, initial state, response
   > to host rain and redistribution, and relation to host storage; sub-model storage is a diagnostic here, not a
   > reservoir. Test it first on a genuinely symmetric cell, then on a downslope case. Better convergence would not
   > validate it.
2. **The 3 m host's books** (shared with W4b-2 V4): the dense strip's −1.2 % and its featureless control's −1.6 % at
   tol 1e-6. The measured remedy is tol 1e-7 (G0 §7.15). Registered with the references' own books standard, it would make
   the dense side readable.
   > **Review 2026-10-06 (§4.4):** too strong. Tol 1e-7 is a **candidate** remedy on these decks, supported by G0 and N′, not a
   > measured guarantee. It needs one short featureless/coupled pair at both tolerances on this geometry, with the
   > sub-model gate checked too. And "the references' own books standard" is the wrong yardstick here: 1 % of the 1 m³ rain
   > is 10 L, more than four times the 2.420 L that 10 % of dense N_d allows. Tolerances must be set against the smallest
   > decision-relevant metric.
3. **S2 does not discriminate P on dry loam.** A non-filling storm that still makes runoff (e.g. 1.0 m/d × 0.05 d, as G0's
   intense cell, or a wetter antecedent) would.
   > **Review 2026-10-06 (§4.2):** the example is withdrawn. 1.0 m/d × 0.05 d supplies 50 mm, more than the channels' storage
   > (29.33 mm per m² of field; prereg §2.1 printed 29.4). It may still not fill, through infiltration, but capacity no
   > longer shows that. Screen candidate storms for both measurable runoff and non-filling behaviour before registering.
4. **The cost is the sub-models.** Seasons and sweeps need the batched stack (K1's `PlanarStack`, here extended to
   cylinders) for the lumped contact as well.
   > **Review 2026-10-06 (§4.5):** after a closure is selected, not before.
5. **The reduction to a 1 m strip stands** as a cheap, exact computation of a uniform quarter-acre plane. It is the
   design choice flagged for Arik (prereg §2.1).
   > **Review 2026-10-06:** the reviewer agrees that it is a sensible economy for this deliberately uniform plane. Its exact
   > symmetry does not validate heterogeneous fields, collectors, convergent terrain or the sparse closure.

## 3. What is not established

- Any dense-vs-sparse delta.
- Whether sparse mode can carry W5 (ii).
- The fractional closure's partition.

Plan §6 says W5 (ii) stays dense unless a sparse closure passes W5 (i). Nothing here changes that.

## 4. Codex review integration (2026-10-06)

**The review.** `validation/sanity/W4b-2_W5-i_critical_review__2026-10-06.md` (untracked, like every review file). It
covers this record and W4b-2's.

**How it was integrated.**
- One new read-only stage, `w5i.py --stage review`, recomputed every W5-i number in the review from the construction and
  the archives. It wrote `W5i_review.json` in under 1 s; no native solver ran.
  - Its first write labelled the finished dense run's last chunk "started". The ladder was fixed to count a finished
    run's last chunk as completed (+1 test assertion), that JSON moved aside (`W5i_review__superseded_20261006-101025.json`)
    and the stage re-run. No other value changed.
- +4 tests in `test_w5i.py`.
- No gate, criterion, reading, prediction or cited archive changed. Corrections above are marked in place ("Review
  2026-10-06"), with the original wording kept.

**Disposition.** No pushback on the facts: every value reproduces. Two additions from the same archives: the IC chain
proves each completed sparse chunk was accepted at the quarter length (§4.3), and dense chunk 16, the one flagged chunk,
is the only dense chunk at the loop's limit.

| # | review finding | reproduced | disposition |
|---|---|---|---|
| 1 | dense and sparse N_d cross different accounting boundaries | yes: 243.75 / 24.198 / 26.617 / 217.133 L; footprint top cells +158.989 of 208.191 L | accepted. My registration error (§4.1) |
| 2 | sparse turns the surface into pits; "P = 0 in both modes" untested; the suggested storm exceeds capacity | yes: 24.375 % / 97.5 %; −0.015125 / −0.000500; 50 vs 29.33 mm | accepted (§4.2) |
| 3 | completed vs started chunks; the own-cell cause not isolated; no-flow is a new closure | yes: 9 + 1 started, 16 + 1 started | accepted, with the IC-chain addition (§4.3) |
| 6 | dimensional closure meters; tol 1e-7 is a candidate; tolerances against the metric | yes: 2.420 L vs 2 L floor vs 10 L | accepted (§4.4) |
| — | cost and the strip reduction | — | accepted. Narrowed (§4.5) |

(Findings 4 and 5 are W4b-2's: W4b-2 record §9.)

### 4.1 The accounting boundary (review §1)

`W5i_review.json` → `accounting`, per metre of strip, S2 L1:

| quantity | value |
|---|---|
| sparse direct supply, fixed by construction (39 × 0.25 m² × 25 mm) | **243.750 L** |
| dense N_d | 24.198 L |
| dense N_d + 10 % (the criterion's upper limit) | 26.617 L |
| the return sparse would need, with zero capture, to reach that limit | **217.133 L (89.1 % of its supply)** |
| dense: rain on the channel footprint (the same 24.375 % of the field) | 243.750 L |
| dense: storage gain of the footprint's 156 top cells at the end | **158.989 L** |
| dense: M26's capacity assigned to those cells (39 × C_top) | 208.191 L |

- **Dense** rains onto open top cells over the channel and captures their ponded water into a capacity-reduced network.
  **Sparse** puts the trench's share of the rain straight into a full-capacity network. Both books close, and both reach
  full capacity, but they are different transient intake and storage constructions.
- **So N_d is not one physical boundary in the two modes.** Dense's footprint top cells held 159 L at the end; that water
  is outside dense N_d. Sparse's equivalent water enters N_d immediately.
- Adding the top-cell storage to dense N_d is not a complete correction. Lateral transfers through those cells would also
  need counting.
- The dense value carries its failed books (−11.6 L).
- **My registration error:** the prereg's N_d (§2.4) was defined per mode without checking that it measured the same
  control volume. For a non-filling storm the S2 criterion was close to unpassable by construction.

**For the next registration:** a common trench-footprint control volume, with top storage, network and pending storage,
external intake, soil exchange and return each counted once. Legacy N_d is a construction-specific diagnostic. If literal
vessel entry is the target, require equivalent intake dynamics and treat their difference as a closure error. Runoff and
soil-water outcomes stay as additional metrics.

### 4.2 The sparse surface (review §2)

`HostConfig.slope_fields()` gives every sump cell zero slope (`W5i_review.json` → `routing`):

| | dense | sparse |
|---|---|---|
| share of the surface routed as pits | 24.375 % | **97.5 %** |
| mean prescribed y slope | −0.015125 | **−0.000500** |
| physical channel footprint | 24.375 % | 24.375 % |

- Scaling porosity, conductivity and rain does not undo turning the sparse surface into a chain of pits. Most of its water
  must move through the spill / return logic, not the sloping-soil routing. A converged sparse run could still have the
  wrong partition.
- The mean slope is a construction diagnostic, not an effective runoff coefficient.
- **Before another full S1:** a short surface-routing test with controlled infiltration (ponding, travel time, overflow,
  the outlet hydrograph). A usable sparse closure needs a stated way to keep the non-channel surface's routing.
- **Storms:** the channels store 29.33 mm per m² of field (the prereg's 29.4 is a rounding slip). Candidates must be
  screened for measurable runoff and non-filling behaviour before registration.

### 4.3 The sparse loop (review §3)

`W5i_review.json` → `ladders`, from the native decks (`c<k>[r<n>]a0.out.pftcl`):

| run | completed chunks | evaluations each (8 / 8 / 8 at 0.003472 / 0.001736 / 0.000868 d) | accepted on | started, not completed |
|---|---|---|---|---|
| sparse S1 L1 | 0–8 (9) | 24 | the 24th evaluation, quarter length, every chunk | chunk 9: 4 evaluations |
| sparse S2 L1 | 0–15 (16) | 24 | the same | chunk 16: 2 evaluations |
| dense S2 L1 (finished) | 0–30 (31) | 3, except chunk 14 (7) and chunk 16 (24) | — | — |

- **Established:** the loop (`coupler.py`: stop on `fb_resid ≤ 1`, halve after `max_iter`) ran its first 23 iterates in
  every completed sparse chunk without meeting tol_p. Each next chunk's ICPressure file is that chunk's 24th evaluation.
- **Not established:** whether the 24th iterate met tol_p; which interface term limits; the cause. `w5i.coupler` left
  `archive_iterates=False`, and the coupled summary is saved only after `c.run` returns.
- **For the next sparse replay:** persist per-iterate residual components, proposals and accepted exchange, relaxation
  weights and a restart checkpoint as it runs (the W4b-1d-diag schema), and diagnose the first failed chunk instead of
  paying for a full failed event.
- **No-flow at the midline** is a separate candidate closure (§2.1's marker).

### 4.4 The numerical meters (review §6)

`W5i_review.json` → `tolerances`:
- 10 % of dense S2 N_d is **2.420 L**. The 2 L absolute floor already consumes most of it, and 1 % of the 1 m³ rain is
  10 L. A global balance tolerance cannot guarantee a pathway metric's accuracy.
- Tol 1e-7 is a candidate remedy; one short featureless/coupled pair at both tolerances on this geometry should measure
  it, with the sub-model gate.
- Tightening the solver tolerance cannot be presumed to cure dry-soil interface flags (W4b-1d-tol: clay's row-21 flag was not resolved by tightening alone).

### 4.5 Scope

- The 1,200 / 1,449 s sub-model cost is evidence for this strip and storm only.
- The x-invariant strip stands as an economy for the uniform plane.
- **The verdict is unchanged:** W5-i supplies no readable dense/sparse comparison. Plan §6: W5 (ii) stays dense. Dense
  at this geometry has not cleared its own construction gate either, so neither mode is ready for seasons or sweeps.
