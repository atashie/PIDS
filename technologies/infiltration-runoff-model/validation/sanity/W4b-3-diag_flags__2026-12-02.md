# W4b-3-diag — the flags and the host abort on G2r (archive first): the record

**Date:** 2026-12-02. **Prereg:** `docs/plans/2026-12-01-W4b-3-diag-flags-prereg.md` (draft `0cb22ee`; amended §11 `83a2130` on Codex's
prereg review). **Build:** tests `a264f05`, `de18fa8`; driver `a593d8d`, `689280b`. **Stage A's note:** `validation/sanity/W4b-3-diag_stageA__2026-12-02.md`
(`64dbecc`, committed before any replay). **Archive:** `~/parflow-runs/w4b3diag/` (records `W4b3diag_*.json`; A sha256 `2e566c8b...`,
C `2ae1e713...`, R `03569aed...`). **Source archive, read only:** `~/parflow-runs/w4b3_a2/` (W4b-3's attempt 2); every replay ran on
copies. **Power:** every stage and replay launched on AC from a gated command. Each coupled replay's launch record and record hold the
power, and stage C's record holds it at both ends; stages A and R and C's launch record hold no power field, so for them the AC launch is
my report. *[Corrected 2026-12-02 on Codex's landed review, finding 11.]*

## 0. The result

- **Refinement resolves every first flag.** Each arm's first flagged chunk converges (heads r ≤ 1 and the M47 capture ≤ 1e-7 m³) when
  its interval is run as two sub-chunks under G2r's rules (B2): A1 chunk 15, A2 chunk 44 and A3 chunk 32. Each sub-chunk converges in 4
  or 5 iterates. In one run each, B2's replay took about the same wall time as B0's replay of the same chunk or less (A2 40.9 s against
  40.8 s, A3 26.5 s against 29.1 s, A1 74.1 s against 103.9 s). This is a single-run replay comparison, not the archive's cost and not
  efficiency evidence: A2's summed native solver time is 4.35 s in the source chunk against 4.79 s in B2. *[Corrected 2026-12-02 on Codex's landed review, finding 10.]*
- **More iterations resolve two of the three.** With max_iter 32 (B1), A2's chunk 44 converges at the 10th evaluation (`it` = 9) and A1's
  chunk 15 at the 9th (`it` = 8). Extending the budget achieved convergence; this does not show a monotone or geometric contraction (A1's
  q was 1.03). *[Corrected 2026-12-02 on Codex's landed review, finding 9.]* **32 evaluations did not resolve A3's chunk 32.** Its first evaluations are far-limited (r 48,233, 24,117,
  71); later it is limited on the drywell's fill (`fill:20`) and does not settle. In the last evaluations the head residual's magnitude
  alternates between about 17.6 and 11.1, while the signed `fill:20` residual follows a four-evaluation pattern (+3.5, +2.2, −3.6,
  −2.2 mm) and the drywell's head-slice count switches 4 ↔ 5 every two evaluations. Evaluations 19–21 interrupt the pattern. This is an
  unconverged oscillation, not an established period-2 cycle, and its cause is not shown. *[Corrected 2026-12-02 on Codex's landed review, finding 1.]*
- **The readings per arm:** A1 "either", A2 "either", A3 "refinement only". B2b and B3 were not due.
- **A1's chunk 20 and the host tolerance.** The chunk's failed native runs were a0, a1 and a2; a3 completed its solve (to 0.001446 d) but
  dumped early (0.001445839 d), which started the dump retry a3d1, the terminal abort. *[Corrected 2026-12-02 on Codex's landed review, finding 8.]*
  - a0's native solve fails at ResidualTol 1e-9 (the archive, reproduced) and a2's at 1e-8 (reproduced).
  - **a0's solve completes**, with its endpoint dump, at 1e-7 and at 1e-6 (C1). C1 did not loosen a3d1. "Tolerance-bound" means only
    this: a0 completes at the looser tolerances tested. *[Corrected 2026-12-02 on Codex's landed review, finding 8.]*
  - In the coupled chunk (B4), **the chunk completes at both factors** (the registered B4 success). At host_tol_factor 0.1 (ResidualTol
    1e-7) it also converges in 8 iterates; at factor 1 (1e-6) it is flagged (r 7.2). R records B4_1's success as false: my code applied
    the M47 criterion to B4 (§9). *[Corrected 2026-12-02 on Codex's landed review, finding 2.]* B4 changes the host-tolerance policy; the later decks also differ (piece 1's initial step
    1.5e-5 → 8.7e-5 d, its pressure and source inputs) as responses to it. C1 is the fixed-input, one-key comparison.
- **Every identity replay reproduced the archive exactly** (gate I): the iterate records, all 16 native decks and pressure files and the
  end state of each first flag; for A1's chunk 20, the same seven decks and the same terminal abort. *[Corrected 2026-12-02 on Codex's
  landed review, finding 11.]*
- **Stage A** (frozen before the replays): no lumped contact switch occurs in the registered window (the last three evaluations) of any
  flag. Earlier in the chunks there are some: in A1 chunk 19's limiting segment 20, `contact_dry` goes from seepage to noflow and U to 0;
  A3 chunks 44 and 72 have earlier switches; fullness changes in A3 chunks 91–92. *[Corrected 2026-12-02 on Codex's landed review, finding 9.]* All four of A2's flags are limited on the
  drywell's far side. A3's last three flags (90–92) are capture-limited (M47). A1's flags are on channel far components, with host failures
  in chunks 16 and 19, and also in its converged control chunk 14.
- **The predictions:** P1 miss, P2 miss, P3 hit, P4 hit, P5 hit, P6 miss. P1, P2 and P6 were known misses before the build (§11-0).

## 1. What ran

| stage | what | outcome | wall (s) |
|---|---|---|---|
| B | package tests 27, cases 207; the 23 network sources as at W4b-3's attempt-2 B; manifest 64 source files, 12,431 comparators | pass | — |
| A | the archive reading (no model run) | written, frozen (`64dbecc`) | — |
| B0_A2, B1_A2, B2_A2 | A2 chunk 44: identity; max_iter 32; two sub-chunks | I pass; success; success | 45, 55, 45 |
| B0_A3, B1_A3, B2_A3 | A3 chunk 32 | I pass; not converged; success | 35, 120, 35 |
| B0_A1, B1_A1, B2_A1 | A1 chunk 15 | I pass; success; success | 110, 125, 80 |
| B0p_A1 | A1 chunk 20, G2r unchanged | the same abort (I pass) | 35 |
| B4_0.1_A1, B4_1_A1 | A1 chunk 20 at host_tol_factor 0.1 and 1 | success; completed, flagged | 30, 20 |
| C | five deck runs (C0 ×3, C1 ×2) | H passes for C0; C1 completes | 12 |
| R | the readings | written | — |

The native runs used 748 s of the 2 h allowance. The walls are the launch walls (with process start).

## 2. Stage A

See the stage A note for the full table. In brief:
- G-A passes for every population: the 15 flags (eight records each), the 3 controls (4, 6 and 4) and the censored chunk (one evaluation).
- The last iterate is limited on the far side in 10 of 15 flags, and 15 of 15 have a far-limited iterate.
- A2: every flag ends on `far:20` (the drywell's far side); q 0.76–0.97, one rise among the last three ratios; no host difficulty.
- A3: chunks 32 and 41 end on `fill:20` (the drywell's fill), 44–72 on `far:20`, and 90–92 on a channel fill with the heads converged
  and the M47 capture not (3.1e-6, 2.0e-6 and 1.3e-6 m³).
- A1: channel far components; recovered nonlinear failures in every flag (49–130 per chunk) and failed runs in chunks 16 (3) and 19 (1).
  The converged control chunk 14 has them too (46 recovered, 6 failed).

## 3. Stage B

| arm, chunk | B0 (G2r) | B1 (max_iter 32) | B2 (two sub-chunks) | outcome |
|---|---|---|---|---|
| A2, 44 | flagged, r 21.4; I pass | converged at the 10th evaluation, `it` 9 (r 0.154) | 5 + 5 iterates (r 0.065, 0.192) | either |
| A3, 32 | flagged, r 12.4; I pass | **not converged** in 32 evaluations: an unconverged oscillation on `fill:20` (§0) | 4 + 4 iterates (r 0.382, 0.248) | refinement only |
| A1, 15 | flagged, r 1.20; I pass | converged at the 9th evaluation, `it` 8 (r 0.396) | 5 + 5 iterates (r 0.077, 0.192) | either |

The M47 capture residual of every converged replay is at most 1.6e-8 m³ (B4 at ×0.1); in stage B's first-flag replays it is at most 4.8e-9 m³. B2's sub-chunks are 0.001736 + 0.001736 d (A2, A3) and 0.001562 +
0.001561 d (A1). Their M41′ caps and M49 pieces follow each sub-chunk, so B2 changes several controls together (§7).

**A1's chunk 20 (B0′, B4):** B0′ reproduces the archive: the same seven decks, the iterate-0 record, and the terminal abort in
`c0020r1p0a3d1`. At host_tol_factor 0.1, the chunk completes in 8 iterates, unflagged (r 0.529). At factor 1, it completes in 8 iterates
and is flagged (r 7.21, M47 capture 1.3e-7 m³). Both complete (the registered B4 success). **The carry debt** at the end (minimum; summed
negative part): ×0.1 −1.56e-8 and −1.86e-7 m³; ×1 −1.28e-7 and −4.54e-7 m³; B1/B2 of A2 0; of A3 −3.5e-13 / −1.5e-12 (B1) and −6.4e-11 /
−8.7e-10 (B2); of A1 −5.6e-10 / −7.1e-9 (B1) and −3.3e-9 / −2.6e-8 (B2). *[Corrected 2026-12-02 on Codex's landed review, finding 7.]*

## 4. Stage C (A1's chunk-20 decks)

| run | ResidualTol | gate H | solve reaches its stop time (0.001446 d) | endpoint dump | table rows | KINSOL failures |
|---|---|---|---|---|---|---|
| C0 a0 | 1e-9 | pass | no (0.00121 d) | no | 32 | 11 |
| C0 a2 | 1e-8 | pass | no (0.00067 d) | no | 15 | 4 |
| C0 a3d1 | 1e-9, MaxConvergenceFailures 9, InitialStep 7e-6 | pass | no (no step table) | no | 0 | 17 |
| C1 a0 | 1e-7 | — | yes | yes | 23 | 1 |
| C1 a0 | 1e-6 | — | yes | yes | 22 | 0 |

"Table rows" include the zero-time row: C1 made 22 and 21 advances; a3d1's zero rows are not zero attempted steps. *[Corrected 2026-12-02 on Codex's landed review, finding 11.]* a0's
solve completes at 1e-7 and 1e-6; a3d1 was not loosened. This holds the coupling's forcing fixed (the deck's
source fields). B4 reads the coupled chunk.

## 5. The predictions (§6, scored by §11-8)

| | prediction | score | note |
|---|---|---|---|
| P1 | ≥ 12 of 15 last iterates far-limited | miss | 10 of 15 (15 of 15 at some iterate) |
| P2 | A2's and A3's first flags switch (§3's lumped rule) | miss | no lumped switch; A3's drywell slices change |
| P3 | no first flag capture-limited | hit | |
| P4 | gate I passes for all three arms | hit | |
| P5 | A2 and A3 "refinement only" or "either" | hit | the registered basis was wrong for A2: it also converges with more iterations |
| P6 | A1's abort completes at host_tol_factor 0.01 | miss | 1e-8 fails (a2); 1e-7 completes |

## 6. Deviations and my errors

- No deviation was logged after the amendment. Stage A's note was committed between B and the replays, as §11-7 asks; `require_B`
  admitted the later head only because that commit changed nothing else.
- **My registration error (kept as registered):** P5's basis ("a switch does not settle with more iterations") conflicted with W4b-2t's
  C64, as the review noted. A2 did converge with more iterations; P5 still hits because A2 also converges with refinement.
- **My registration error (known before the build):** P6 named the ×10 arm, which the archive already held (`a2`, failed).

## 7. What this does not establish

- **One chunk per arm.** Stages B and C replay each arm's first flag and A1's chunk 20 only. The later flags (A2 50–52; A3 41–92) are read
  from the archive alone. A3's capture-limited flags 90–92 were not replayed.
- **Refinement is not the chunk length alone.** B2 halves the chunk and, with it, the M41′ host cap, the sub-model step ceiling, the
  network step and the M49 piece lengths. It shows that G2r's rules on a finer prescribed schedule converge these chunks, not which of
  those controls matters.
- **A3's oscillation has no demonstrated cause.** It occurs on the drywell's fill, and the drywell's head-slice count switches in the
  same evaluations. The replays do not separate the slices from the relaxation, the far pressures or the drywell's storage law. *[Corrected 2026-12-02 on Codex's landed review, finding 1.]*
- **No fix is adopted or tested against W4b-3's screen.** A finer schedule, a larger iteration cap or a looser host tolerance is a
  candidate only. None is tested for A0's identity with G2, for the whole screen runs, or for accuracy. A looser host tolerance conflicts
  with the tolerance results that set G2r's ×0.001 (W4b-2k, W4b-2m).
- **The host deck replay holds the forcing fixed;** B4 shows only that one coupled chunk completes at ×0.1.
- **L1 only**, and these constructions, initial states and forcing only.

## 8. Next

This is Arik's call after Codex's landed review. The readings name candidates for a later registration; none is chosen here:
- **a finer schedule where a chunk flags** — under M47, a registered algorithm change (M47 refuses `on_limit` "halve"), for example a
  prescribed split of a flagged chunk into two sub-chunks, with W4b-3's screen and A0 repeated;
- **a larger iteration cap:** 32 evaluations did not resolve A3's first flag; *[Corrected 2026-12-02 on Codex's landed review, finding 1.]*
- **the host tolerance on V8's first wetting** (×0.1 completes chunk 20), weighed against the tolerance results behind ×0.001;
- **A3's unconverged oscillation on the drywell's fill,** a bounded study of the drywell's slice switching, the relaxation and the far
  pressures under the iteration. *[Corrected 2026-12-02 on Codex's landed review, finding 1.]*

## 9. Codex's landed review, integrated (2026-12-02)

**The review:** `validation/sanity/W4b-3-diag_landed_critical_review__2026-12-02.md` (untracked; sha256 9b43bae1...; read again from disk at
integration). **Verdict:** "Accept with corrections — The registered first-flag outcomes and prediction scores reproduce, but the A3 cycle
diagnosis, B4 success flag, and several enforcement and reporting claims need correction." Codex reproduced the populations, P1–P3, the
head and capture norms of 925 evaluations, the 285-deck census, gate I, stage C, the outcomes and the scores, and the archive digests.

**What I did** (tests first: T12a–f `20a2cd5`; code `4c24866`; `test_w4b3diag.py` 33 pass; the registered records stay as written):
1. **[P1] A3's cycle:** corrected in §0, §3, §7 and §8 (an unconverged oscillation; the four-evaluation signed pattern with the slice
   count switching 4 ↔ 5 every two evaluations, read again from B1's stream).
2. **[P1] B4's success:** corrected in §0 and §3: both factors complete, the registered success. **Code:** `replay_success` keeps
   completion and M47 apart; B4's success is its completion.
3. **[P2] Gates passing on missing evidence. Code:** records need the registered fields and iterates 0 .. n−1; an end state needs its
   scientific keys; a press is required for every deck whose archived run completed; G-A checks nested fields and the controls' accepted
   counts; a json/stream mismatch refuses stage A; `gate_H` compares the `.out.txt` and KINSOL log byte for byte, the table, and an
   uncapped launch. **Re-check (read only):** all landed identity gates and gate H still pass under these rules.
4. **[P2] Git checks. Code:** `_git_checked` fails on a git error; `commits_since` checks ancestry and each intervening commit. The actual
   `689280b → 64dbecc` changed the note alone.
5. **[P2] Order and censoring. Code:** B4 needs B0′'s identity; B3 needs explicit failures of B1, B2 and B2b; every stage after A needs
   the committed note naming A's sha256; a censored or absent B0 leaves the identity unknown (P4 unscored); a capped deck run is censored.
6. **[P2] Binding. Code:** strict digests (a missing input refuses); every staged input needs its `.dist`; stage C binds the outputs it
   reads. Not done: an inventory of the whole source directories; the bound 12,431 files all still match B.
7. **[P2] Omitted diagnostics. Code:** `eval_diagnostics` (relaxation weights, raw limiting residual, capture, tolerance, native summary,
   head and seepage masks) and `carry_debt`. **Supplied here from the archives (read only):** the carry debts in §3; the first flags'
   `omega_in` and head-slice counts per evaluation (A2 44: counts 3, 3, 4, 3, 3, 3, 3, 3; A3 32: 4, 4, 5, 4, 5, 5, 4, 4); A1 15's host
   Newton maximum per step 54–92 in every evaluation (2 in A2's and A3's).
8. **[P2] a3:** corrected in §0 and in an appended correction to stage A's note.
9. **[P2] Switching and contraction claims:** corrected in §0 and the stage A note (the registered window only; A2's last residual
   rises 6.05 → 21.37).
10. **[P2] Cost:** corrected in §0.
11. **[P3] Wording:** corrected (table rows, identity replays, the evaluation index, the power evidence).

**The readings and the scores do not change:** A1 "either", A2 "either", A3 "refinement only"; P1 miss, P2 miss, P3 hit, P4 hit, P5 hit,
P6 miss. **The integration is complete (2026-12-02).** Next: Arik's call (§8).

## 10. Closed (2026-12-02)

**Arik's call (2026-12-02): "Refine on flag".** W4b-3-diag closes with its readings: A1 "either", A2 "either", A3 "refinement only"; A1's
chunk 20 completes in the coupled run at host_tol_factor 0.1 (and at 1, flagged). The next package registers an algorithm change under
M47: a flagged chunk is rerun as two (then four) prescribed sub-chunks instead of booking its last iterate, with a rule for A1's host
abort registered with it, and then repeats W4b-3's screen and A0.

