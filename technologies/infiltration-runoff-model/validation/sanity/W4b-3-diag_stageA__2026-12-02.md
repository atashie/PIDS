# W4b-3-diag — stage A's record (the archive reading), committed before any replay

**Date:** 2026-12-02. **Prereg:** `docs/plans/2026-12-01-W4b-3-diag-flags-prereg.md` (draft `0cb22ee`, amended §11 `83a2130`). **Build:**
tests `a264f05`, `de18fa8`; driver `a593d8d`, `689280b`. **B:** passed on AC (package tests 27, cases 207; the 23 network sources equal
W4b-3's attempt-2 B; manifest 64 source files, 12,431 comparators). **Stage A's record:** `~/parflow-runs/w4b3diag/W4b3diag_A.json`,
sha256 `2e566c8b74367667ad62492f282c6802dc5b954398a2fecff10a60239a9b31f2` (1,165 traced inputs with their digests). This note freezes it
before stage B (§11-7). Nothing below is a replay result.

## The populations (§11-1)

G-A passes for all 15 committed flags (eight records each), the 3 controls (4, 6 and 4 records) and the censored chunk (A1 chunk 20: one
completed evaluation; the failed iterate is not archived). `iterates.json` equals the stream in A2 (230 records) and A3 (483).

## The features of the flagged chunks (§11-2)

r_last is the booked iterate's head residual; q the median of the last three ratios; inc the increases among them; n* the conditional
extrapolation; "host" the census over both pieces, every ladder attempt and dump retry (recovered nonlinear failures / failed runs /
highest ladder attempt).

| arm | chunk | t (d) | last limiting | far iterates | r_last | q | inc | n* | capture (m³) | slices (last 3) | host |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A1 | 15 | 0.0495 | far:13 (channel) | 8 | 1.20 | 1.03 | 2 | — | 2.6e-9 | — | 53 / 0 / 0 |
| A1 | 16 | 0.0526 | far:5 (channel) | 8 | 85.7 | 1.13 | 2 | — | 4.7e-8 | — | 130 / 3 / 2 |
| A1 | 19 | 0.0619 | far:20 (channel) | 7 | 1.22 | 0.645 | 0 | 9 | 1.7e-8 | — | 49 / 1 / 1 |
| A2 | 44 | 0.1528 | far:20 (drywell) | 8 | 21.4 | 0.762 | 1 | 20 | 8.2e-12 | 3, 3, 3 | 0 |
| A2 | 50 | 0.1736 | far:20 (drywell) | 8 | 12.0 | 0.971 | 1 | 92 | 1.1e-10 | 9, 9, 9 | 0 |
| A2 | 51 | 0.1771 | far:20 (drywell) | 8 | 11.4 | 0.970 | 1 | 89 | 8.9e-11 | 10, 10, 10 | 0 |
| A2 | 52 | 0.1805 | far:20 (drywell) | 8 | 10.0 | 0.970 | 1 | 84 | 9.2e-10 | 11, 11, 11 | 0 |
| A3 | 32 | 0.1111 | fill:20 (drywell) | 3 | 12.4 | 0.704 | 1 | 16 | 2.5e-11 | **5, 4, 4** | 0 |
| A3 | 41 | 0.1424 | fill:20 (drywell) | 6 | 1.17 | 0.960 | 1 | 12 | 6.6e-10 | 22, 22, 22 | 0 |
| A3 | 44 | 0.1528 | far:20 (drywell) | 8 | 4.25 | 0.595 | 0 | 11 | 1.8e-11 | 27, 27, 27 | 14 / 0 / 0 |
| A3 | 54 | 0.1873 | far:20 (drywell) | 8 | 2.34 | 0.400 | 0 | 9 | 4.3e-10 | 37, 37, 37 | 2 / 0 / 0 |
| A3 | 72 | 0.2458 | far:20 (drywell) | 8 | 1.23 | 0.080 | 0 | 9 | 2.9e-9 | 43, 43, 43 | 3 / 0 / 0 |
| A3 | 90 | 0.3007 | fill:1 (channel) | 4 | 0.265 | 1.06 | 2 | — | **3.1e-6** | — | 0 |
| A3 | 91 | 0.3037 | fill:0 (channel) | 4 | 0.131 | 0.779 | 1 | — | **2.0e-6** | — | 0 |
| A3 | 92 | 0.3067 | fill:0 (channel) | 4 | 0.027 | 0.390 | 0 | — | **1.3e-6** | — | 0 |

**The controls** (the last converged chunk before each first flag): A1 14 (far:9, channel; host 46 / 6 / 3), A2 43 (far:20, drywell;
r_last 0.052), A3 31 (far:7, channel; r_last 0.64).

**No lumped contact switch** (`contact`, `contact_dry`, `full_seg`, `wet_frac` or U crossing 0) occurs in any flagged chunk's limiting
segment; the only switch in the inventory is A3 chunk 32's drywell slice count (5 → 4 → 4). The branch is constant.

## A1's chunk 20 (A-5)

Seven decks: iterate 0 ran both pieces; in iterate 1, piece 0 failed on ladder attempts a0 to a3 and on the dump retry a3d1. The terminal
abort is `c0020r1p0a3d1` (no "Problem solved"). The archive's own tolerance evidence: `c0020r1p0a2` differs from `c0020r1p0a0` only in
ResidualTol (1e-08 against 1e-09); `c0020r1p0a3d1` differs from `a0` in MaxConvergenceFailures (9 against 3) and InitialStep (7e-6
against 9e-6).

## The predictions scored at stage A (§11-8)

- **P1 miss:** 10 of 15 last iterates are limited on the far side (12 needed); 15 of 15 chunks have a far-limited iterate.
- **P2 miss:** neither A2's nor A3's first flag switches under §3's rule.
- **P3 hit:** no first flag is capture-limited. Three later A3 flags (90–92) are.

## The questions left for stages B and C

- Do the first flags (A1 15, A2 44, A3 32) succeed with 32 iterations (B1), with two or four sub-chunks (B2, B2b), or only combined (B3)?
  A2's and A3's residuals still fall at the end (q 0.76 and 0.70); A1 15's does not (q 1.03).
- Does A1's chunk 20 complete in the coupled run at host_tol_factor 0.1 or 1 (B4)?
- Does a0's native solve complete at ResidualTol 1e-7 or 1e-6 (C1)? The archive already shows 1e-8 failing.

## Correction (2026-12-02, after the landed review; the text above is as frozen)

- **A1's chunk 20:** a3 did not fail its native solve. It completed (to 0.001446 d) but dumped early (0.001445839 d), which started the
  dump retry a3d1, the terminal abort. The failed native runs are a0, a1 and a2. (Codex's landed review, finding 8.)
- **A2's residual** does not "still fall at the end": its last two residuals rise from 6.05 to 21.37 (q = 0.762 is the median of the last
  three ratios). "No lumped contact switch" holds for the registered window (the last three evaluations) only. (Finding 9.)

