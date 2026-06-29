# Stage 0 — genuine coupled PIDS feature on the operator-split host (internal review, 2026-06-28)

Plan: `docs/plans/2026-06-28-pids-feature-overland-coupling.md`. Stage 0 builds + validates the genuine
coupled embedded-feature solver BEFORE the surface feed (0.5), pilot (1), and 48-run matrix (2).

**⚠ Codex companion was DOWN** (every model override rejected by the ChatGPT account; runtime pinned to
an unsupported gpt-5.5 even after `/codex:setup` reported ready). This is an INTERNAL (self) review;
Arik will restore Codex for the binding pass. Re-run the Codex review against this record + the diff.

## What was built

`scratch/seq_feature_coupled.py::FeatureSequentialCoupled(SequentialCoupledProblem)` — ONE `EmbeddedFeature`
solved in a **blocked `[ψ, H_f]` Newton** on the FULL operator-split host (implicit Richards + explicit
Manning routing + GHB/inlet/drain + the conserving ledger), on a convergent tilted-V.

The thing that was UNBUILT now works: `CoupledProblem.add_embedded_exchange` is a prescribed-rate well
source (no `H_f` field, coupling.py:593-596); `SequentialCoupledProblem` deferred features
(sequential_coupling.py:66,123-125); the genuine blocked conveyance+exchange existed only on a toy host
(`tests/test_feature_embedding.py`, `scratch/m4_impact_experiments.py`). Stage 0 lifts it onto the real host.

## Architecture (minimal, low-risk override)

- `_finalize_forms`: call `super()._finalize_forms()` (builds `rp.F` + routing graph + ledger baseline,
  sets `rp._problem=None`), then ADD `feat.exchange_into_host(rp._v, ψ)` to `rp.F`, build the blocked
  `NonlinearProblem([rp.F, F_hf], [ψ, feat.Hf])`, and SET `rp._problem = the block`. Because
  `RichardsProblem._ensure_problem` only builds when `_problem is None` (richards.py:250-251), the parent's
  intricate `step` (route → lat_src → picard-retry → ledger) solves the BLOCK with **zero duplication**.
- `step`: clean feature entry (`Hf := Hf_n`), `super().step()`, then on accept advance `Hf_n := Hf` +
  book external feature discharge; on reject restore `Hf`. (The #1 risk — step duplication — was AVOIDED
  by the `rp._problem` swap; the override is ~10 lines.)
- `total_water`/`balance`: extend the conserved total with `feat.stored_water()` (+ baseline
  `_feat_stored0`) and a signed `cum_feature_discharge` term for EXTERNAL feature flux (end-BC).
- Exchange = the validated LINEAR sign-paired σ. **Magnitude is RELATIVE/uncalibrated** (direction + trend
  are real physics — the honest `m4_impact` framing). Sorptive-Kirchhoff closure deferred.

## Tests (8, all green) — `tests/test_feature_coupled_seq.py`

1. baseline convergent (loam): conserves <1e-9·rain AND flow concentrates on the valley line.
2. baseline convergent clay + large storm: the stiff cell completes + conserves (de-risks the matrix).
3. blocked solve, sealed feature: runs + conserves total = soil+pond+feature.
4. conveyance current in the coupled solve = K_feat·A·ΔH/L to <2% (conveyance active + correct).
5. reduce-to-baseline (inert σ=0, FIXED dt): partition matches plain SequentialCoupledProblem <1e-7.
6. disperse: charged feature in dry soil → soil wets, flux>0, storage falls, conserves.
7. drain: low-head feature in wet soil → soil dries, flux<0, storage rises, conserves.
8. **conveyance + distributed downslope exchange (the target physics):** a channel charged at its
   UPSLOPE end conveys down-valley; DOWNSLOPE soil near the channel wets from the conveyed charge;
   conveyance current is downslope; conserves with the end-BC inflow booked.

## Self-review findings (caught + resolved)

- **Discharge sign bug (caught by reasoning, fixed before test 8):** `_feature_discharge_rate` first
  returned the inflow while `balance()` subtracts it as an outflow → would double the residual. Fixed to
  return the signed `Q_end = -host_exchange_flux - d(stored)/dt` (+ = water LEAVES via the end-BC),
  consistent with `cum_outflow`/`cum_drainage`. Test 8 conserves → the sign path is validated.
- **dt-controller artifact (caught by test 5 failing at 3e-5):** reduce-to-baseline at ADAPTIVE dt
  diverges ~1e-5 because the blocked SNES count can differ by 1, so the band controller picks a different
  dt sequence (temporal-sampling drift, NOT a physics perturbation). At FIXED dt the inert feature matches
  <1e-7 → confirmed inert. Documented in the test.
- **Linear-σ is relative:** every result must say so; σ ≈ Ks·perimeter/r_w is the physical scale to sweep
  in the pilot. The calibrated sorptive closure is the deferred refinement.

## Open for the Codex pass + Stage 0.5

- Re-run the Codex adversarial review against this record (the architecture, the `rp._problem` swap, the
  discharge sign, the within-step-retry `Hf` carry — currently the per-step entry is clean but a within-step
  retry carries the failed `Hf` iterate; acceptable for mild cells, watch on stiff/large).
- Stage 0.5 = the surface→feature feed (transfer ponded depth into `H_f`, conserving) so the features act
  on RUNOFF (the partition story). Then the pilot.

## Verdict (Stage 0)

PROCEED to Stage 0.5 after Arik sign-off. The genuine coupled feature physics (conveyance + distributed
downslope soil exchange + disperse/drain) is validated and conserves on the full convergent host.

---

# Stage 0.5 — surface -> feature feed (2026-06-28)

`FeatureSequentialCoupled.add_feature_feed(locator, coeff)`: capture ponded runoff `q=coeff*d` at a
top-surface footprint and transfer the VOLUME into `H_f` (uniform over Gamma; conveyance redistributes).
This is how the features act on RUNOFF: pond -> feature -> (conveyance + dispersal) soil/discharge.

**Conservation: the feed is an INTERNAL transfer** (pond removed == feature storage added, machine-exact:
`dHf = V/(phi*A*|Gamma|)` so `phi*A*dHf*|Gamma| == V`), so it does NOT touch `cum_feature_discharge`; the
conserved total (soil+pond+feature) is invariant. Sequencing in `step`: book the end-BC discharge from the
SOLVED state FIRST (pre-feed), THEN apply the feed, then re-sync `psi_n`/`Hf_n` to the post-feed state.

**2 tests (green), total 10/10:** (0.5.1) feed conserves over a storm; (0.5.2) feature ON vs OFF =
runoff captured (down) + the captured runoff NET-DISPERSES into the soil (`cum_feature_feed - stored > 0`).

**Honest findings (caught while building):**
- **Linear-sigma MAGNITUDE fragility (real, expected):** aggressive params (coeff=100, sigma=0.5, tiny
  channel) over-charge `H_f` -> a huge unbounded `sigma*(H_f-psi)` flux slams the near-surface soil to the
  no-Ss saturation wall -> dt-collapse at recession. The fix is a physically GENTLE regime (bigger channel
  storage, sigma=0.1, coeff=10, milder storm) keeping the soil sub-saturated. The unbounded linear flux is
  the known limitation the sorptive-Kirchhoff closure (deferred) would cap. **For the matrix, clay+large is
  the stiff cell to watch; sub-step/cap the dispersal if it collapses.**
- **Partition direction is feature-type + sigma dependent (the relative-magnitude caveat, reaffirmed):** a
  near-surface CHANNEL with gentle sigma INTERCEPTS+HOLDS (soil water slightly DOWN -- the plan's 'less
  on-slope infiltration'); the deep TUNNEL is the 'more infiltration' mode. So 0.5.2 pins the robust,
  non-tautological shift (captures runoff + net-disperses to soil + conserves), NOT a specific soil-water
  sign. The channel-vs-tunnel + sigma split is to be characterized in the pilot.

## Verdict (Stage 0.5)

PROCEED to Stage 1 (pilot) after Arik sign-off + the binding Codex pass once restored. The feed works,
conserves, and shifts the partition; the magnitude is relative (sweep sigma in the pilot; watch clay+large).

---

# Stage 1 pilot — findings + the capacity-capped exchange fix (2026-06-28)

Pilot harness `scratch/seq_feature_matrix.py` (convergent tilted-V, build(soil,config,domain)). Ran loam ×
{small,large} × {none,channel,tunnel,both}; all conserve. Arik reviewed the viz and asked three sharp
questions that drove the fixes below.

## Q1/Q3 (jagged saturation; "depth looks ~180 mm but you said 1500 mm") — the coarse mesh + zoom
The domain IS 1500 mm; the cross-section zooms to the top 300 mm. The pilot used a UNIFORM nz=8 mesh →
z-levels at 0,187.5,375,…,1500 mm, so only ONE node row (187.5 mm) sits in the 300 mm window → white below
+ a 2-row triangulation that LOOKS jagged. The underlying profile is smooth + physical (centre column:
S=1.00 ponded surface → 0.81 drier middle ~375 mm → 1.00 capillary fringe at the WT ~700 mm). The r=3
near-surface package fixes both (fine near-surface rows, accurate partition).

## Q2 (tunnel/layer interaction) — a REAL physics problem the pilot caught
`scratch/_tunnel_diag.py` printed H_f vs soil ψ along the tunnel: the linear-σ exchange had NO CAP, so the
feed over-charged the feature (**H_f → +26..+40 m** in a 1.5 m domain) and forced water into the no-Ss
saturated soil (**ψ → +0.9..+4.3 m**, unphysical). Conservation held (sign-paired) but the STATE was wrong
→ the tunnel + large-storm results were untrustworthy.

**THE FIX (`scratch/seq_feature_coupled.py`, commit `ca545fb`):**
`exch = eff·(2π·Ks)·w(ψ)·(H_f−ψ)` per ridge length. `2π·Ks` = saturated cylindrical wall conductance
(derived scale, not a knob); `eff`=feat.sigma∈[0,1] = wall efficiency/lining (0=sealed); `w(ψ)` =
DIRECTIONAL capacity throttle — disperse (H_f>ψ) limited by soil AIR capacity (θs−θ)/(θs−θr)→0 at
saturation (the no-Ss storage cap, so the feature cannot over-pressurize saturated soil), drain (H_f<ψ)
limited by kr. **Feature OVERFLOW:** the feed is capped at the feature headroom (H_f≤h_max); un-captured
pond stays on the surface→runs off. Sign-paired host/feature → conserves. Verified: H_f→+0.1..+1.3 m,
ψ→O(1 m). 11 TDD tests pass. Feature diameter → **150 mm** (min auger bore) per Arik.

## What the FIXED model shows (loam, large; `scratch/_drain_domain_diag.py`)
| domain | runoff | infil | matrix-drain | ψ_max | single-feature Δrunoff |
|---|---|---|---|---|---|
| closed | 0.133 | 0.677 | 0 | +1.54 | +0.3..+0.6 pp |
| draining | 0.115 | 0.885 | 0.51 | +0.54 | +0.5..+1.2 pp |

- **Domain dominates:** the Darcian base GHB sheds ~51% and relieves saturation — the draining domain is
  the realistic, well-behaved setting (closed = worst-case contrast).
- **One 150 mm feature is UNDERSIZED** for a 7.2 m³ hillslope storm (wall ~0.5 m², conveyance K·A ~0.02
  m³/day → handles ~5%, overflows ~95%; ≈ 1/20th of a real ~2 m-spaced network). Floor siting → slight
  +runoff (locally saturates the wet floor). This is correct physics, not a bug.

## Disposition + next
Model is physically sound (bounded, conserving, realistic). The small single-feature effect is correct
(undersizing) — PIDS value needs a NETWORK. **GOAL reaffirmed (Arik): realism above all; size/density/
placement optimization is FUTURE.** Next deliverable: a comparison HTML — single central channel+tunnel
vs a parallel network (channels+tunnels every 1 m upslope on both sides). The sorptive-Kirchhoff closure
remains the deferred exchange refinement; the binding Codex review is pending the companion restore.
