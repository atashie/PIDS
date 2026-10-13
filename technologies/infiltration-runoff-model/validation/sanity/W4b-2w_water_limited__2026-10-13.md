# W4b-2w — the water-limited contact: results (2026-10-13)

**Prereg:** `docs/plans/2026-10-13-W4b-2w-water-limited-contact-prereg.md`
- registered `49c1808`;
- amended before the build on the Codex prereg review: §8, `8e5ff80`;
- §7 deviation 1 and the B reading: `431f2d9`;
- §7 deviation 2, approved by Arik ("a-b) agreed. c) i"): `546436e`.

**Archive:** `~/parflow-runs/w4b2w/` (every number below is read from it).
- `W4b2w_B.json`, `B_junit.xml`, `B_T_reading.json`;
- `W4b2w_B2.json`, `B2_junit.xml`;
- `W4b2w_{I,R,N,A}_{fo,rc}.json`, `W4b2w_M.json`, `W4b2w_gates.json`;
- the run directories and stage logs.

**Read-only sources:**
- W4b-2n's `D_rc_fo` / `D_rc` (checkpoints, records);
- W4b-2e's `C_<w>/iterates.json` and `M_<w>/probe_records.json`.

**Mac:** ParFlow 3.15.0, AC power, `caffeinate`. Native time: I 420 s, R 39 s, M 115 s, N 26 s, A 113 s (≈ 12 min, as
predicted). Mock tests: B 327 s, B2 369 s.

## 0. The result

**Combined reading, both windows: "admissible candidate"** (prereg §3.7 with the §8-5 labels). P2–P8 hit, including both
sub-claims; **P1 is a miss** (the registered T reading failed).

**With WL, the dry-loam first-limit chunks are exact-zero states of the contact rule.** At both k\* chunks, and in every
first-wetting chunk from 14 to D's window end:
- every supplied channel is on WL at V⁺ = 0 exactly;
- it takes its whole inflow (N4: ΣA·dt = ΣI·dt; at the map's zero point \|A − I\| ≤ 1.0e-17 m³/d per channel);
- it ends at V = 0 with the supply-limited pressure condition holding on every accepted sub-model step;
- the loop converges at attempt 0 in exactly 3 evaluations, and the retained iterate re-evaluates bit for bit.

Where WL must change nothing, it changes nothing, bit for bit: the I replays with it off, the dry chunks 10–12 with it on,
the positive ray of the map, and the pre-build mock and solver fingerprints.

**What this does not establish (unchanged from prereg §4):**
- that WL's fringe-inclusive area and placement are physically right at first wetting. The fringe inventory is unbooked
  (F6: 20.7 L over FO's 19 channels at saturation, about 15 k\* chunks of supply);
- anything past D's window ends (ponding onset natively, rain-off, rewetting, the runs to completion);
- the within-chunk timing error natively;
- the booked recharge's accuracy: the host / coupler residual is unchanged, 35 % / 33 % of the accepted exchange;
- any V4, V8 or W5 decision quantity.

**Two findings from B stand beside the result (§1.3):**
- the reused correction's chunk-mean flux wall is not supply-limited step by step on a corrected head segment (T7c (b));
- exact-zero volume clauses are below the network solver's own tolerance.

## 1. B — the build and the mock gates

### 1.1 The build (`431f2d9`)

**M32**, `Coupler(water_limited=)`:
- refused outside its configuration (§8-4);
- `contacts(wl=)` / `_contacts_dw(wl=)`: the head contact at zero depth;
- `_wl_eligibility`: σ's terms 1–3, each compared with exact 0; route eligibility is a Boolean;
- `_iterate_wl`: term 4 from the channels' empty dry prepass, only those segments re-advanced; drywell term 4 not applied;
- `_fb_update`: the projected update.

**M33**, the `wl` record:
- branch, eligibility, and books from `solver.segment_books`;
- the step-wise pressure margin from `radial.WallMonitor` on both sub-models;
- correction, transfer gap, slices and placement.

**Also:** the solver's `routed_in_cum` / `routed_out_cum` / `clip_cum` / `newton_resid`; `Coupler.run(probe_attempt=)`;
`parflow/cases/w4b2w.py`.

**Off is the code before it, bit for bit.** Fingerprints taken at `8e5ff80`, before any change, are reproduced:
- the W4b-2e mock, with and without the correction;
- P1′ and the drywell mock;
- the solver (three runs);
- the radial and stack marches, monitors on and off.

The unchanged suites: network 420 passed, 3 skipped, 2 xfailed; cases 207.

**Found while building.** The W4b-2e mock ran without the exchange correction.
- With it, as the native runs have it (§8-4), WL off cycles head ↔ no-flow every third iterate and is flagged at the
  halving limit on chunks 1 and 3: the native pattern.
- Without it, the mock converged.

### 1.2 The registered T reading: **fails** (`W4b2w_B.json`: 50 of 54; `B_T_reading.json` evaluates every clause)

**Passed:** T1, T2, T2b, T3, T5b, T6, T7 (b), T7c (a), T8, T8b, T8c, T9 and tests 1–4, 6, 7.
- **T2:** chunk 0 converged in 3 iterates, residual 30 → 15 → 0.0 (F2's pattern on the mock); chunk 1 in 1.
- **T2b:** the review's counterexample reproduced: 18 of 82 steps, maximum +2.00225 at 2.64e-6 d, the endpoint passing.

**Failed** (prereg §7):
- **T4:** two depleting segments end at 3.9e-22 / 2.2e-21 m³, not exactly 0. That is below the network solver's Newton
  tolerance, about 1.8e-14 m³ here. They then take the head branch at that trial in the next chunk.
- **T7 (a):** two empty segments hold 3.9e-18 / 1.5e-32 m³ of a substep link cascade that σ's trial heads cannot see.
- **T5:** the registered WL-off contrast. WL off retains a positive trial of 1.09e-6 m³, not a flag or a return. Every
  WL-on assertion passes.
- **T7c (b):** see §1.3.

**No failure shows** water created, negative storage, a balance or ownership failure, or a re-evaluation that does not
reproduce.

### 1.3 Deviation 2 and B2; the two findings

**Deviation 2** (approved):
- (a) the end-of-chunk volume clauses at the balance scale, 1e-12 m³. σ, the contact rule and V⁺ = 0 stay exact;
- (b) T5's contrast reads "does not reach an exact-zero state";
- (c)(i) T7c (b) is pinned as a finding about the reused correction.

**B2 (`W4b2w_B2.json`): 55 of 55 pass.** The registered B reading stands, and P1 is a miss.

**Finding 1, the correction's timing (T7c (b)).**
- Channel 0 is fed only by the full drywell's routed excess and sits on the head branch.
- Its cap binds only through the first substep's routed lag: it accepts 0.258 of a 0.272 m³/d proposal.
- `_correct` re-advances it under the chunk-mean accepted flux. On 29 of 77 accepted steps q exceeds the head capacity at
  p0 = +0.044 m. At the end, q = 1.61 against Q_cap = −6.96: the wall cell is wetter than the fill's head.
- This is Codex's finding 3 materialized in the head branch's registered correction (since W4b-1), not in WL. It matters
  wherever a corrected segment's accepted rate is close to its proposal, which the continuation's depletion cases will
  exercise.

**Finding 2, exactness against the solver's tolerance.** "V_end = 0" and "A = 0" were registered as exact. The solver
closes each substep to rtol 1e-12 × max(V_max, dt Σ|S|), so with link flows exact zero is unobservable. That was my
registration error.

## 2. I and R — the identities (gates)

| | FO | RC |
|---|---|---|
| I (WL off, k\* to D's window end): clauses 1–6 | pass, 72 natives, 188 s | pass, 72 natives, 232 s |
| R (WL on, c0011 → t 0.045136 d, chunks 10–12): clauses 1–6 + every segment "empty" with σ all 0 on every iterate | pass, 9 records, 17 s | pass, 9 records, 22 s |

R's end fields are compared with D's checkpoint at chunk 13's start (deviation 1).

## 3. M — the map at k\* with WL on (`W4b2w_M.json`)

| | FO | RC | W4b-2e (WL off) |
|---|---|---|---|
| M′0 (11 local points s > 0 and the coupled point 1e-6 equal W4b-2e's) | pass | pass | — |
| M1′ at s = 0 | "locally consistent at zero": every supplied channel "wl", V_out = 0, max \|A − I\| 1.0e-17 m³/d, \|r_fill\| 0 | the same; \|A − I\| 5.2e-18 | "inadmissible corner", \|r_fill(0)\| 14.64 / 5.747 |
| M2′: J′ = max \|Ψ_out(0) − Ψ_out(1e-6)\| | 1.60e-9 m, "no jump on this ray" | 3.49e-9 m, "no jump on this ray" | J = 0.0653 / 0.187 m |

## 4. N — the first-limit chunk with WL on (`W4b2w_N_<w>.json`)

**N1, convergence and cost.** It converts at attempt 0 in **3 evaluations** on both windows, against D's 24 and C's 5 / 6.

| | evaluations | native steps / Newton iterations |
|---|---|---|
| N, FO | 3 | 12 / 15 |
| N, RC | 3 | 12 / 18 |
| C (the clamp), FO / RC | 5 / 6 | 20 / 23 and 24 / 36 |
| D (the registered loop), FO / RC | 24 | 72 / 87 and 72 / 101 |

**The trace** (fill residual, far residual, scaled by tol_p; ω):

| window | iterate 0 | iterate 1 | iterate 2 |
|---|---|---|---|
| FO | 0, 17495.8 | 0, 8747.9 (ω0 0.5) | 0.0, 0.0 (ω 1.0000000000000002) |
| RC | 0, 26598.3 | 0, 13299.1 | 0.0, 0.0 |

- Every channel with inflow is "wl" on every iterate. In RC, channel 19 and the drywell are "empty".
- The three iterates' Ψ_out are identical (max difference 0.0): F2's constant far map, realized.

**N2: "admissible" on both windows.** Clauses (a)–(e) and (g) hold, M28 passes, and (f) the re-evaluation at the retained
iterate is bit-identical on M0_COUPLED + wl.
- Z (the capacity-sufficient supplied channels): 19 of 19 at V⁺ = 0 exactly.
- Every WL channel's step-wise margin is negative on all of its ≥ 65 accepted steps. The largest margin is −6.94 (FO) and
  −8.95 (RC): q stays far below the head capacity.

**N3: "agrees with the reference" (C's retained iterate).**
- Accepted volumes are identical (max \|ΔA·dt\| = 0 m³).
- Max \|ΔΨ_out\| is 1.00e-7 m (FO) and 1.09e-8 m (RC). P7 predicted about 1e-7 and 1e-8, from C's ΔΨ/Δwet and its trials'
  wet-fraction excess.

**N4, the books (reported).**

| | FO | RC |
|---|---|---|
| ΣI·dt = ΣA·dt | 1.38263 L | 0.691585 L |
| ΣV_end, Σ balance residual, G | 0 | 0 |
| the correction cut the proposal by | 3.374 L | 4.080 L |
| coupler-ledger host / coupler residual | −0.4831 L | −0.2310 L |

The ledger residuals equal C's to 1.8e-10 m³ (FO) and 5.7e-13 m³ (RC), about 35 % and 33 % of the accepted exchange: a host-tolerance property, not
addressed here (W4b-2e record §10.4).

## 5. A — the approach from chunk 14 (`W4b2w_A_<w>.json`)

Each window was replayed from `c0015` with WL on, to D's window end.
- FO: chunks 14–18, ending at t 0.065968 d.
- RC: chunks 14–17, ending at 0.062496 d.

**On both windows:**
- every chunk converts at attempt 0 in 3 evaluations;
- every chunk is admissible on (a)–(e) and (g);
- every supplied channel is on WL;
- M28 passes;
- no chunk is flagged or halved. D halved from chunk 17 (FO) and chunk 16 (RC).

**A3 against D on the matched chunks: "agrees with D".**
- The start and end times are matched.
- The relative difference in ΣA·dt is 0 to 8.95e-15.
- Max \|ΔΨ_out\| is 6.7e-13 to 5.7e-11 m.

So on the chunks where the registered loop did converge, WL reproduces it to rounding. Beyond them, it converges where D
needed halvings and flagged.

## 6. Predictions (`W4b2w_gates.json`)

| | registered | outcome |
|---|---|---|
| P1 | every T gate passes (moderate) | **miss**: T4, T5's contrast, T7 (a) and T7c (b) failed as registered (§1.2) |
| P2 | I passes (high) | hit |
| P3 | R passes (high) | hit |
| P4 | M′0 passes; "locally consistent at zero" and "no jump on this ray"; J′ < 1e-6 m (high) | hit: J′ 1.6e-9 / 3.5e-9 m |
| P5 | exactly 3 evaluations at attempt 0, the fill residual exactly 0 (high); \|ΔΨ_out\| < 1e-9 m across the iterates (moderate) | hit; sub-claim hit (0.0) |
| P6 | N2 admissible (moderate) | hit |
| P7 | N3 agrees (high); \|ΔΨ\| < 1e-6 m (moderate) | hit; sub-claim hit (1.0e-7 / 1.1e-8 m) |
| P8 | A: attempt 0 and admissible everywhere, every supplied channel "wl", the matched chunks in exactly 3 evaluations, A3 agrees (moderate) | hit |

## 7. What it means, and the next steps (Arik's call)

**Prereg §4, outcome 1: "admissible candidate" on both windows.**
- WL makes the empty-with-supply state at exact zero an admissible, re-evaluable state of the contact rule at these
  chunks, and it leaves untouched states alone.
- The mechanism is the one registered as F2. Under WL the accepted exchange and its placement are the same on every
  iterate, so the far map is constant, and Aitken lands on it at the third evaluation.
- The registered loop's 24-evaluation flag at k\* was the corner at V = 0, not a far-field contraction.

**The registered next step (§4.1): the short continuation (pathway step 5), registered separately.**
- WL through the rest of the dry-loam first wetting to ponding onset, rain-off and rewetting.
- A tighter-tolerance arm (tol_p / 10) and registered common physical endpoints.

**What it must carry from here:**
1. **The correction's timing (finding 1)**, before or inside the continuation. Its depletion and rain-off chunks will put
   corrected head segments near their proposal, where T7c (b) failed. Option (c)(ii) of deviation 2: a flux wall that
   follows the head march's own profile, scaled to the accepted volume.
2. **The wet part's soil-to-fill direction**, which σ cannot see (prereg §8-3). It becomes live at depletion after
   ponding.
3. **The ownership, lag and solver-tolerance conventions of §8-1 and deviation 2**, at the 1e-12 m³ scale.
4. **Then the resolved first-wetting comparison** (step 6), with free water, fringe inventory, soil storage and layer
   exchange measured separately. Only that can test WL's fringe-inclusive area (F6).

**Independent of WL:** the host / coupler residual (35 % at k\*), the event budget, the featureless tolerance pair, and
W5's footprint and routing checks.
