# W4b-2i — the Codex review of the registration, integrated (2026-10-29)

**What this is.** Codex reviewed the W4b-2i pre-registration at commit `ee4c4e4`
(`validation/sanity/W4b-2i_prereg_critical_review__2026-10-29.md`, Codex's file, untracked) before anything was built or
run. Its recommendation: "Amend first. Retain the bounded diagnostic approach, R's radial-cap comparison, and H2's
fine-schedule tolerance check. Do not build the present registration unchanged."

This record reproduces the review's diagnostics on the code and the read-only archives. It lists the amendments made to
`docs/plans/2026-10-29-W4b-2i-inner-integrators-prereg.md` (its §9; the originals kept with dated markers). **Nothing has
been built or run, and no gate has a value.**

**Sources.**
- `network/pids_network/sidecar/coupler.py`: `Coupler.__init__` (`substeps=20`), `_iterate` and `_iterate_wl` (the network
  solve, dt/substeps), `_advance_submodels` (the wet and dry `RadialRichards` marches, M34's replay).
- `network/pids_network/solver.py`: `NetworkSolver.step` (backward Euler) and `run`.
- `network/pids_network/exchange/radial.py`: `state`, `advance_to` (the cap, the truncation, the carry), `replay`.
- `network/pids_network/sidecar/parflow_host.py`: `ladder_settings`, `build_host_run` (InitialStep, MaxStep, MinStep),
  `run_chunk` (the carry, the ladder, the dump retries), `snapshot` (the carry restored).
- `parflow/cases/w4b_ladder.py` (`coupler_for`, `run_coupled`); `parflow/cases/w4b2v.py` (`halve`, `_id_checkpoints`,
  `arm_acceptance`, `events_of`, `paired_bracket`); `parflow/cases/w4b2q.py` (`log_rows`, `_ledger_rows`).
- The read-only archives `~/parflow-runs/w4b2v/` (`Wp/`, `S1/`, `S2/`, `W4b2v_E.json`) and `~/parflow-runs/w4b2q/`.
- The scripts ran in the session scratchpad with `.venv/bin/python -B`. They wrote nothing to the repository or to any
  archive.

## 1. The findings, reproduced

| # | Codex's finding | Reproduced here | Amendment (prereg §9) |
|---|---|---|---|
| 1 HIGH | The inventory omits the network integrator: `Coupler(substeps=20)`, backward Euler, chunk/20; S1 halves it too (1.736e-4 → 8.68e-5 d on a 0.003472 d chunk). Neither R nor N tests it, so "by elimination" does not hold. | **Confirmed in the code:** `substeps=20` at `coupler.py:204`, `self.solver.run(V, t_end=dt, dt=dt / self.substeps, ...)` at `:1011` and `:1092` (`_iterate_wl`, the path W uses: W4b-2v's `_arm_run` passes `water_limited=True`); `coupler_for` passes no `substeps`. The omission was mine, carried over from W4b-2v record §15.2. | §9-1: arm Q (network substeps 40 on W′), M42 (`run_coupled(network_substeps=None)`, default bit-identical), "by elimination" withdrawn and replaced by the review's wording. |
| 2 HIGH | N's M41 does not halve the host's steps: the carry is the last printed step, so N's march is not a bisection. The clock: 446 steps against 366 (×1.219), 23 of 80 chunks with fewer steps, 20 with a larger maximum. A cap of chunk/8 with the start clamped: 673 steps, no chunk with a larger maximum. MinStep is rnd(InitialStep · 1e-3). | **Reproduced to the digit** with a failure-free clock (Growth: the step grown before the first step, clamped to [MinStep, MaxStep], truncated at the stop; the carry the printed last step, then min with dt). It reproduces 80 / 80, 160 / 160 and 320 / 320 accepted step tables (366, 665, 1,193 steps). M41 at 0.5: 446 (×1.219), 23 / 80 fewer, 20 / 80 larger maximum. Cap chunk/8: 673 (×1.839), 0 / 80 larger maximum. **Added here:** 13 / 80 chunks still take fewer steps under the cap (smallest ratio 0.80); chunk/4 gives 374 steps with 13 larger maxima; chunk/16 gives 1,360. MinStep's rule confirmed at `parflow_host.py:642`. | §9-2: M41 withdrawn, not built; M41′ (`max_step_frac`: h = rnd(chunk · f), the starting step clamped once before the ladder, MaxStep = h on every rung and retry, MinStep's rule kept); N at f = 1/8; the rung rule for every arm; the step tables, carries, rungs and retries reported. |
| 3 HIGH | F2 understates the archives: checkpoint differences give W′ 97,546 wet and dry steps with 0 failures, 64 steps in 1,482 of 1,520 segment-chunks; the wet monitors match. M40 misses `replay()`: 20 retained replay marches on W′, 21 on S1, 19 on S2. | **Reproduced to the digit:** W′ 97,546 / 97,546, S1 194,806 / 194,807, S2 389,345 / 389,343, 0 failures; W′ 64 steps in 1,482 of 1,520, chunk 0 at 76 and chunk 74 at 66 per segment, wet = dry on all 1,520; the wet monitor sums equal the checkpoint differences on all three; replay marches 20 (chunks 30, 32, 79), 21, 19. **The P5 premise:** the wet carry exceeds the chunk's nominal cap at 1,444 of 1,520 chunk starts. | §9-3: F2 withdrawn; M40 specified (a `steplog` hook in `advance_to` and `replay`; the booked march, the proposal and the other marches apart; the fields and NaN conventions; the reconciliation with the checkpoints); the arrays renamed `m40_*`, so nothing reuses `Coupler.substeps`' name. |
| 4 MEDIUM | R matches S1's nominal cap only approximately: six odd chunks differ by ±7.8125e-9 d (≤ 0.00597 %); equal caps do not make the marches equal. | **Reproduced:** the odd chunks are 74–79; the cap differences are exactly ±7.8125e-9 d; the largest relative difference is 5.96e-5. | §9-5: R described as "halving the radial cap at fixed coupling boundaries, approximately matching S1's nominal cap"; F1 marked; wet and dry reported apart. |
| 5 MEDIUM | W″ is a strong gate, but the old checkpoint comparator expects one extra checkpoint (`w4b2v.py:195`); identity does not validate M40's counts or unexercised ladder branches. | **Confirmed:** `_id_checkpoints` requires `nn == want + [c<n+1>]`. W′ uses rung 0 throughout. | §9-4: exact checkpoint name sets; the `m40_*` key exemption exactly; M40 reconciled with the checkpoints; tests U9–U16. |
| 6 MEDIUM | H2's rung-2 exclusion is right, but `arm_acceptance` collects rung-2 chunks only when `arm == "T"` (`w4b2v.py:845`). | **Confirmed** at that line. | §9-2: the rule wired for every arm of this package (inclusive endpoint, accepted runs only, no restoration); U14. §9-5: H2's outcomes narrowed. |
| 7 HIGH | The attribution is not causal; §5's decisions need stricter limits. | A reading of §3.5 and §5: correct as read. | §9-5: signed raw differences, no clipping, unread items with causes and the coverage, rows and totals apart; §9-6: §5 replaced. |
| 8 MEDIUM | P5 and P10 add little independent evidence; event timing stays unresolved even on a fixed schedule: W′ against itself leaves 15 of 57 timing items unresolved. | **Reproduced:** 349 of the 616 exceptions have \|d_S\| ≥ 4b; the median of 1 − 2b/\|d_S\| is 0.5573. W′ against itself: 57 both observed, 42 within the bracket-based budget, 15 unresolved; S2 against itself: 60 of 60 within. **Added here:** with Q, the bound 1 − 3b/\|d_S\| has the median 0.336, so ρ₃ ≥ 0.5 would not be implied. | §9-7: P5's denominators and confidence; P10's scoring rule and its redundancy disclosed; §9-5: unresolved timing labelled. |
| 9 LOW | Costs and conduct adequate; the power check should cover B; an ordinary "proceed" is not an AC exception. | Agreed. My S2 launch on battery under W4b-2v (its deviation 2) is the case in point. | §9-7: the power check before B and every native launch; a battery launch needs a deviation first. |

## 2. Choices made here

- **Q is added, not deferred.** The review allowed either. Q is one more W′-class run, the plumbing is one keyword, and
  without it the package's main question stays open.
- **N's cap is chunk/8, the review's example.** On the failure-free clock it is the coarsest of the tested fractions that
  never exceeds W′'s largest step in any chunk (chunk/4 does on 13 chunks). It is a fraction of N's own chunk, and those
  are K_fo's coarse intervals.
- **The clamp is applied once, before the ladder.** Every rung and retry then starts from the clamped step as today, and
  MaxStep = h bounds the march. A clamp after the ladder would differ on rung 1 and on the dump retries.
- **The rung-2 rule covers every arm.** It is stricter than §3.3 for R, N and Q, and it is registered before any run.
- **P10 is kept on ρ (R and N), as registered.** Q's share enters ρ₃, reported and gating nothing, so P10's content does
  not change.
- **P9 is replaced, not re-ranged.** Its arm changed. The new P9 is the sharp form the clock allows: equal step tables.
- **iterates.jsonl is excluded from W″'s identity,** by name and with the reason, rather than compared with a weakened rule.

**Pushback:** none on the facts.

## 3. What changed in the registration, in one list

- **Arms:** Q added (network substeps 40); N redefined (a host step cap chunk/8, the start clamped).
- **Constructions:** M40 specified (the hook, the roles, the booked march, the reconciliation, `m40_*`); M41 withdrawn;
  M41′ and M42 added; each off or default bit-identical.
- **Facts:** F1 qualified (approximately S1's cap); F2 withdrawn (the checkpoint counts and the replay marches); F3
  corrected (MinStep's rounding and floor); F4's inference marked.
- **Gates:** W″'s exact checkpoint set and key exemption; the M40 reconciliation; the rung-2 rule on every arm.
- **Tests:** U9–U16 added.
- **Readings:** R's description; H2's outcomes; the attribution's rules; unresolved timing labelled; §5 replaced.
- **Predictions:** P5 amended (high); P9 replaced; P10's scoring rule; P11 and P12's arm sets; P13 and P14 added.
- **Conduct:** the power check before B; a battery launch needs a deviation first.
- **Unchanged:** R and H2 and their bases; the budgets (b = τ/9, events τ/3, closure ≤ τ/3); τ; the stages' order and the
  stop rules; the readers carried from W4b-2v; P1–P4, P6–P8's content.

## 4. Verification performed here

**Run here** (the session scratchpad; nothing written to the repository or any archive):
- the failure-free host clock on W′, S1 and S2's accepted runs, the registered M41 and the caps chunk/4, /8 and /16;
- the checkpoint n_steps and n_fail differences on W′, S1 and S2, the carry against the next cap, the retained wet monitor
  sums, and the M34 replay marches from iterates.json;
- the odd chunks and the cap differences from `w4b2v.halve`;
- the P10 bounds on `W4b2v_E.json`'s 616 S1 exceptions;
- the events of W′ and S2 against themselves through `w4b2v.events_of` and `paired_bracket` (`w4b2v._readings` on the
  archive).

**Read here:** the network integrator's call sites, `coupler_for`, `run_coupled`, `run_chunk`, `build_host_run`,
`ladder_settings`, `snapshot`, `RadialRichards.state` / `advance_to` / `replay`, `_advance_submodels`, `_id_checkpoints`,
`arm_acceptance`.

**Not done:** no test suite was run (no code changed). No W4b-2i code exists, and no native run was launched.
