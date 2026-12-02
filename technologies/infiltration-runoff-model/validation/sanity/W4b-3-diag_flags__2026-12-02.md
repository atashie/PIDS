# W4b-3-diag — the flags and the host abort on G2r (archive first): the record

**Date:** 2026-12-02. **Prereg:** `docs/plans/2026-12-01-W4b-3-diag-flags-prereg.md` (draft `0cb22ee`; amended §11 `83a2130` on Codex's
prereg review). **Build:** tests `a264f05`, `de18fa8`; driver `a593d8d`, `689280b`. **Stage A's note:** `validation/sanity/W4b-3-diag_stageA__2026-12-02.md`
(`64dbecc`, committed before any replay). **Archive:** `~/parflow-runs/w4b3diag/` (records `W4b3diag_*.json`; A sha256 `2e566c8b...`,
C `2ae1e713...`, R `03569aed...`). **Source archive, read only:** `~/parflow-runs/w4b3_a2/` (W4b-3's attempt 2); every replay ran on
copies. **Power:** every stage and replay launched on AC from a gated command; each replay's launch record and record hold the power.

## 0. The result

- **Refinement resolves every first flag.** Each arm's first flagged chunk converges (heads r ≤ 1 and the M47 capture ≤ 1e-7 m³) when
  its interval is run as two sub-chunks under G2r's rules (B2): A1 chunk 15, A2 chunk 44 and A3 chunk 32. Each sub-chunk converges in 4
  or 5 iterates. B2 costs about the same as the archived chunk or less (A2 41 s against 41 s, A3 27 s against 29 s, A1 74 s against
  104 s).
- **More iterations resolve two of the three.** With max_iter 32 (B1), A2's chunk 44 converges at iterate 10 and A1's chunk 15 at
  iterate 9: their iterations were still contracting when the cap of 8 cut them. **A3's chunk 32 does not converge in 32 iterates.** Its
  residual alternates between about 17.8 and 11.1 for all 32 iterates, limited on the drywell's fill (`fill:20`). The archive shows the
  drywell's head-slice count changing 5 → 4 → 4 over that chunk's last three iterates.
- **The readings per arm:** A1 "either", A2 "either", A3 "refinement only". B2b and B3 were not due.
- **A1's host abort is tolerance-bound in the host deck.**
  - The first failed native solve of chunk 20 (`c0020r1p0a0`) fails at ResidualTol 1e-9 (the archive, reproduced) and at 1e-8 (the
    archive's own `a2`, reproduced).
  - It completes, with its endpoint dump, at 1e-7 and at 1e-6 (C1).
  - In the coupled chunk (B4): at host_tol_factor 0.1 (ResidualTol 1e-7), chunk 20 completes and converges in 8 iterates. At factor 1
    (ResidualTol 1e-6), it completes but is flagged (r 7.2).
- **Every replay reproduced the archive exactly** (gate I): the iterate records, all 16 native decks and pressure files and the end state
  of each first flag; for A1's chunk 20, the same seven decks and the same terminal abort.
- **Stage A** (frozen before the replays): no lumped contact switch occurs at any flag. All four of A2's flags are limited on the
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
| A2, 44 | flagged, r 21.4; I pass | converged at iterate 10 (r 0.154) | 5 + 5 iterates (r 0.065, 0.192) | either |
| A3, 32 | flagged, r 12.4; I pass | **not converged**: r alternates ≈ 17.8 / 11.1 to iterate 32 (`fill:20`) | 4 + 4 iterates (r 0.382, 0.248) | refinement only |
| A1, 15 | flagged, r 1.20; I pass | converged at iterate 9 (r 0.396) | 5 + 5 iterates (r 0.077, 0.192) | either |

The M47 capture residual of every converged replay is at most 1.6e-8 m³ (B4 at ×0.1); in stage B's first-flag replays it is at most 4.8e-9 m³. B2's sub-chunks are 0.001736 + 0.001736 d (A2, A3) and 0.001562 +
0.001561 d (A1). Their M41′ caps and M49 pieces follow each sub-chunk, so B2 changes several controls together (§7).

**A1's chunk 20 (B0′, B4):** B0′ reproduces the archive: the same seven decks, the iterate-0 record, and the terminal abort in
`c0020r1p0a3d1`. At host_tol_factor 0.1, the chunk completes in 8 iterates, unflagged (r 0.529). At factor 1, it completes in 8 iterates
and is flagged (r 7.21, M47 capture 1.3e-7 m³).

## 4. Stage C (A1's chunk-20 decks)

| run | ResidualTol | gate H | solve reaches its stop time (0.001446 d) | endpoint dump | steps | KINSOL failures |
|---|---|---|---|---|---|---|
| C0 a0 | 1e-9 | pass | no (0.00121 d) | no | 32 | 11 |
| C0 a2 | 1e-8 | pass | no (0.00067 d) | no | 15 | 4 |
| C0 a3d1 | 1e-9, MaxConvergenceFailures 9, InitialStep 7e-6 | pass | no (no step table) | no | 0 | 17 |
| C1 a0 | 1e-7 | — | yes | yes | 23 | 1 |
| C1 a0 | 1e-6 | — | yes | yes | 22 | 0 |

The host deck alone is tolerance-bound: its first failed solve completes at 1e-7. This holds the coupling's forcing fixed (the deck's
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
- **A3's 2-cycle has no demonstrated cause.** It occurs on the drywell's fill, and the archive shows a drywell slice change in the same
  iterates. The replays do not separate the slices from the relaxation or the drywell's storage law.
- **No fix is adopted or tested against W4b-3's screen.** A finer schedule, a larger iteration cap or a looser host tolerance is a
  candidate only. None is tested for A0's identity with G2, for the whole screen runs, or for accuracy. A looser host tolerance conflicts
  with the tolerance results that set G2r's ×0.001 (W4b-2k, W4b-2m).
- **The host deck replay holds the forcing fixed;** B4 shows only that one coupled chunk completes at ×0.1.
- **L1 only**, and these constructions, initial states and forcing only.

## 8. Next

This is Arik's call after Codex's landed review. The readings name candidates for a later registration; none is chosen here:
- **a finer schedule where a chunk flags** — under M47, a registered algorithm change (M47 refuses `on_limit` "halve"), for example a
  prescribed split of a flagged chunk into two sub-chunks, with W4b-3's screen and A0 repeated;
- **a larger iteration cap,** which would not have helped A3's first flag;
- **the host tolerance on V8's first wetting** (×0.1 completes chunk 20), weighed against the tolerance results behind ×0.001;
- **A3's drywell 2-cycle,** a bounded study of the drywell's slice switching under the iteration.
