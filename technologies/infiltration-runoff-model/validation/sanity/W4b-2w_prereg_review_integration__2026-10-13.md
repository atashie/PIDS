# W4b-2w — the Codex review of the registration, integrated (2026-10-13)

**What this is.** Codex reviewed the W4b-2w pre-registration at commit `49c1808`
(`validation/sanity/W4b-2w_prereg_critical_review__2026-10-13.md`, Codex's file, untracked) before anything was built or
run. Its recommendation: "proceed with this candidate after a small specification amendment, before implementing its
gates or running native cases".

This record reproduces the review's counterexamples and configuration facts on the actual code, and lists the amendments
made to `docs/plans/2026-10-13-W4b-2w-water-limited-contact-prereg.md` (its §8; the originals kept with markers).
**Nothing has been built or run; no gate has a value.** The candidate, the stages, the stop rules, the costs, every
prediction's content and every original threshold are unchanged.

**Sources.**
- `network/pids_network/solver.py`: `NetworkSolver.step` (the cap, the clip, `_sink`, the signed `routed`) and `run`
  (`routed_cum`, `link_cum`).
- `network/pids_network/exchange/radial.py`: `RadialRichards`, its face law and `step`.
- `network/pids_network/exchange/planar_stack.py`: `PlanarStack.advance`, one common adaptive step.
- `network/pids_network/sidecar/coupler.py`: `Coupler.__init__`'s defaults, `_contacts_dw`, `_advance_dw`,
  `_advance_submodels`, `_correct`, `_probe`, `run(probe=)`.
- `network/tests/test_w4b2.py` (`_rc_cfg`, `_dw_coupler`); `network/tests/test_w4b1d_stability.py` (`_chain`, the W4b-2e
  mock's construction); `parflow/cases/w4b_ladder.py` (`coupler_for`); `parflow/cases/w4b2.py` (`v4_kw`).
- The reproduction scripts ran in the session scratchpad with `.venv/bin/python` and `PYTHONPATH=network`. They wrote
  nothing to the repository or to any archive.

## 1. The findings, reproduced

| # | Codex's finding | Reproduced here | Amendment (prereg §8) |
|---|---|---|---|
| 2 HIGH | The ownership gate omits routed inflow: `routed_cum` is signed (+ donor, − receiver). The review's case (two unlinked channels, donor full, `overflow_to` {0: 1}, donor inflow 0.1 m³/d, receiver proposal 1 m³/d, ten 0.001 d substeps) gives the receiver 0.001 m³ routed, 0.0009 accepted, 0.0001 stored, with a global residual of −2.17e-19 m³, and the registered bound rejects it. Directional volumes need substep increments split by sign; the lag covers routed inflow; "at most the last substep's inflow" needs sufficient capacity; complementarity needs qualifying; a balance failure is not necessarily a clip. | **Reproduced to the digit** (channels L 0.2, w 0.25, D 0.3 m, n_f 0.4): `routed_cum` end [+0.001, −0.001]; the receiver's routed inflow 1e-4 m³ per substep; its accepted volume 0 at substep 1 and 1e-4 at each of substeps 2–10 (9.0e-4 m³ in all); V_end 1.0e-4 m³; the global residual −2.168e-19 m³; the receiver's local balance with signed R −2.4e-18 m³, the donor's 2.6e-18 m³. The registered bound's right side is 0. The cap in the code is `E = min(E, max(V_n/dt + I, 0))`, with no same-substep link or routed inflow; the clip is `np.clip(V, 0, V_max)` after the active-set loop. | §8-1: the balance with gross L and R; ownership + R_in; the lag extended to routed inflow under a capacity condition; complementarity qualified; a balance failure attributed from the added `clip_cum` / `newton_resid`; the solver's `routed_in_cum` / `routed_out_cum` added; outlets mapped by `net.outlets`; T7c (a) on the solver, with the original bound asserted failing, and (b) coupled on `_dw_coupler`. |
| 3 HIGH | The endpoint pressure check is not interval admissibility. On `RadialRichards` (the `_dw_coupler` loam, planar, r_w 0.1, r_out 0.12 m, 12 cells, ψ_i −0.02 m, far −150 m, p0 −0.03125 m, q 1e-5, 0.003472 d): the first Q_cap −2.00223, the last 12.9472, 18 of 82 steps in violation. | **Reproduced to the digit:** 82 accepted steps, 0 failed; Q_cap −2.00223 at the first and 12.9472 at the last; 18 steps with q > Q_cap, the last at t 7.0e-5 d; the maximum q − Q_cap +2.00225 at t 2.64e-6 d; the wall cell from −0.0200 to −0.2505 m (it drains to the far boundary under the positive flux). | §8-2: the check is made on every accepted step of the booked march, with the signed margin and a tolerance of 1e-9 relative; the endpoint values become diagnostics; sign classes are archived and no ratio is used; it applies to WL and corrected head segments; it is built as a monitor (no extra solve); T2b is the monitor's test on this case. |
| 4 HIGH | The soil-supply selector is not branch-independent for drywells: at V = 0 every slice is seepage, while the zero-depth head makes the bottom slice head, so at a wall cell of −0.0501078 m the flux reverses. The channel's total dry gain changes weight from 1 to 1 − w0. Term 3's fullness test is eligibility, not a source rate. Mixed-sign head slices break "Ew = the gross fill-to-soil transfer". | **Reproduced** on `_dw_coupler` (`h_ae_f` −0.0689655 m, 43 slices, bottom centres 0.03125 / 0.09375 / 0.15625 m above the bed): at V = 0, `('seepage', −0.0689655)` on all 43; the zero-depth limit has 1 head slice at p −0.03125 m, wet 0.023256 (V = 1e-15 m³: head −0.03125 m to 5e-14 m). At ψ0 −0.0501078 m the face law gives −0.7017 under the seepage face (soil → fill) and +0.8956 under the head (into the soil). **Also found:** `PlanarStack.advance` marches all slices with one common step on the worst column's Newton count, so even an unchanged slice's advance depends on the others' kinds. `_sink` follows full targets. `_advance_dw` shares a correction in proportion to the *signed* proposals. | §8-3: σ is an eligibility test, with `wl.eligibility` separate from `wl.books`; term 3 (b) is Boolean route eligibility ("eligible, unsupplied" WL books A = 0); term 4 for channels on the dry model, whose per-area advance is bit-identical between the branches (B asserts it) and whose total weight changes; **term 4 is not applied to drywells** (disclosed; the prepass gain archived as `soil_gain_empty`); directional books from each sub-model step split by sign; T5b, T8b, T8c added. |
| 5 MEDIUM | WL's guard does not require `exchange_correction=True` (default False), without which `_correct` books the gap but does not re-advance; the entry gate where the two-part rule needs it; a transfer-agreement check beside M28. | **Reproduced:** `Coupler.__init__` has `exchange_correction=False` and `entry_gate=False`; `_correct` re-advances only `if self.exchange_correction`. `w4b_ladder.coupler_for` (through `w4b2.v4_kw`) passes `exchange_correction=True` and `entry_gate=True`. **Also found:** the W4b-2e mock (`test_w4b1d_stability._chain`) and `test_w4b2._dw_coupler` leave the correction at False, so the registered T mocks would have been refused under the amended guard. | §8-4: WL requires a sub-model, `exchange_correction=True`, and `entry_gate=True` where a channel has a sub-model, with one refusal test each; the T mocks (and T9's runs) built with the correction in both arms; the W4b-2e test bed's return to the empty branch re-asserted on that construction; the per-segment transfer agreement \|E − A\|·dt ≤ 1e-12 m³ added. |
| 6 MEDIUM | N3 and the re-evaluation must use the retained attempt; A3 needs matched times; M2′ is a two-point threshold and M1′ local; exact-zero realization needs its own assertion; a slow N1 does not by itself contradict F2. | A reading of the registration (§3.4–§3.8, §4): correct as read. **Also confirmed:** `run(probe=)` calls the probe only "at the first chunk's attempt 0" (coupler `run` docstring and line 1390), so a re-evaluation after a halving needs the probe extended. | §8-5: N3 only at attempt 0, otherwise "unmatched (attempt a)"; M31 extended with an attempt index (default 0, bit-identical); A3 checks matched times first and reports the inflow and capture differences; the labels become "locally consistent at zero" and "no jump on this ray" / "jump on this ray"; N2(g) / A2(g) require exact zero on the capacity-sufficient, prescribed-supply channels; P5's basis and decision 3 reworded, the prediction unchanged. |

Finding 1 is the review's statement of what to keep; nothing to reproduce. The review's §7 pathway is adopted (prereg
§8-6).

## 2. Choices made here, and one addition

- **Drywell term 4: restricted rather than redefined.** The review offered two options: a precise selector contract
  with tests, or a disclosed narrower scope. For channels the contract holds: a separate dry model with an identical
  boundary, far pressure and state. For drywells no source-preserving test exists under the current stack, because the
  bottom slice changes kind and the slices share one step. So term 4 is not applied to drywells in this package; the
  windows do not need it (F3: Ed = 0 on every iterate).
- **The step-wise tolerance** (1e-9 of max(|q|, |Q_cap|) per step) is my choice. The head-wall case equals Q_cap bit for
  bit, so the tolerance only decides genuine flux-wall comparisons.
- **Corrected head segments are gated** by the step-wise check (the review: "apply the same diagnostic").
- **An addition, not in the review: the wet part's soil-to-fill direction.**
  - WL's head admits soil → fill flow where the wet model's wall cell is wetter than p0. σ cannot see that source,
    because the empty branch's wet wall is no-flow.
  - So a supply-less segment at V = 0 with a wet wall cell keeps the empty branch, while the head limit would drain the
    soil into the fill.
  - That is the registered rule's behaviour, unchanged by WL. It is registered as a limitation, with T5b, for the
    continuation's depletion and rain-off.
  - It is the soil-to-fill face of the fringe convention (F6): whether the fill's fringe is full or drained at V = 0 is
    not defined by the books.

**Pushback:** none on the facts.

## 3. What changed in the registration, in one list

- **Books:**
  - the gross L_in / L_out from substep increments; gross R_in / R_out from new solver fields; outlets mapped to their
    segments;
  - ownership + R_in;
  - the transfer lag (links and routes, under a capacity condition); complementarity qualified;
  - a balance failure attributed from the clip and Newton records.
- **Pressure:** the condition checked on every step of the booked march for WL and corrected head segments; endpoint
  values as diagnostics; signed margins.
- **Selector:**
  - σ as eligibility, recorded apart from the booked sources;
  - term 3 (b) Boolean;
  - term 4 on the channel's dry model only; the drywell's term 4 not applied;
  - directional books per part.
- **Setting:** the prerequisites (a sub-model, the correction, the entry gate); the mocks built with the correction; the
  transfer agreement.
- **Readings:**
  - N3 and the re-evaluation follow the retained attempt; A3 matched times;
  - the M1′ / M2′ labels renamed;
  - N2(g) / A2(g) exact zero; P5's premises.
- **Added T cases:** T2b, T5b, T7c, T8b, T8c.
- **Unchanged:**
  - the candidate and the projection; the stages, the stop rules and the costs;
  - P1–P8's content; every original threshold (1e-12 m³, 2e-5 m, 1e-6 relative, tol_p);
  - the W4b-2e, W4b-2n and W4b-2 readings.

## 4. Verification performed here

**Run here** (the session scratchpad; nothing written to the repository or any archive):
- the routed counterexample on `NetworkSolver`;
- the pressure counterexample on `RadialRichards`, with a per-accepted-step hook on `step` that computed Q_cap from the
  accepted ψ[0];
- the drywell contacts and face fluxes on `_dw_coupler(1.5, exchange_correction=True)`.

**Read here:** the defaults, `coupler_for`, `v4_kw`, the two mock constructors, `PlanarStack.advance`, `_advance_dw`,
`_correct` and `run(probe=)`.

**Not done:** no test suite was re-run (no code changed), and the review's targeted selection (11 passed) was not
repeated. No W4b-2w code exists; no native run was launched.
