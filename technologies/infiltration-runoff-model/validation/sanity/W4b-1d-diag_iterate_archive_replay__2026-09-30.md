# W4b-1d-diag — the per-iterate archive, a reproducible chunk-start state, and the clay pad's flagged windows replayed

**Date:** 2026-09-30. **Pre-registration:** `docs/plans/2026-09-30-W4b-1d-diag-iterate-archive-replay-prereg.md`
(`572ff53`, committed before any build; §7 deviations 1–6; deviations 7–11 added 2026-10-01 from the Codex review, §10). **Build:** `0f57b10` (tests first; suites green before any
ParFlow run). **Review:** Codex `W4b-1d-diag_critical_review__2026-09-30.md` (untracked), integrated 2026-10-01 — the originals below are
kept, the dated corrections follow them; §10 holds the findings, every number reproduced. **Parent:** W4b-1d (record `W4b-1d_feedback_acceptance_wall_stability__2026-09-29.md`, §9.3 item 1 of the
Codex review's pathway). **Runs:** `~/parflow-runs/w4b1dd/` (X0 `V2_L1`, X1 `A_replay` / `B_replay`, X3 `F19` / `F21` /
`F22` / `F254`, X4 `A_tight` / `B_tight`); the readings in `W4b1dd_gates.json`, the summaries in `W4b1dd.json`, the first
X1 kept in `W4b1dd_gates_X1_first.json` / `W4b1dd_X1_first.json`. Every number below is read from those files or from
the archives named. The W4b-1d archives in `~/parflow-runs/w4b1d/` were read, never written.

## 0. What this package established (the headline; the gates in §1–§6)

The bounded diagnostic prerequisite of the review's pathway is met: the interface loop now archives every iterate of
every attempt (A1 PASS: 643 records = 270 chunks + 373 host restores), the registered clay run is reproduced to the bit
(R0 PASS), and a chunk-start checkpoint restarts the coupled experiment exactly in a fresh process (R1: FAIL as first
registered — the replay's END TIME clipped the last chunks' first attempts, not the checkpoint — then PASS on the one
re-run of deviation 5, 224 iterate records equal). The readings from the archive and the replays: the four flagged
chunks are limited by the host's far band-layer pressures (never a fill head), with no discrete switch inside any
attempt; the Aitken clamp does not bind (P-c not held); the registered halving is non-monotone — at three of the four
flagged rows the attempt before the last halving was nearer the tolerance — and holding the pending's delivery rate
under halving (X3) converts two flags into convergence and worsens one (F1 held, 3 of 4); on X0's accepted schedule at
0.02 mm the three first-wetting flags converge in 5–10 iterates while four other chunks show a floor of 0.05–0.4 mm,
and the window books differ from the registered run by ≤ 40 mL — against the best available iterates, so **T1 is
FAIL-INCOMPLETE** and no bound on the flagged chunks' effect is claimed. Candidates for a separate registration (none
applied): a host-solver tolerance check, the halving's delivery rule, the acceptance of the best rather than the last
attempt.

Nothing physical changed; no gate, target or tolerance of W4b-1d changed; R-E's FAIL stands; no validation claim.

**Correction 2026-10-01 (the Codex review, §10).** Five phrases of the headline overreach the evidence and are read as
follows. (1) "against the best available iterates" → against the BOOKED LAST iterates: the registered reference for an
unconverged tight chunk (its minimum-residual iterate, prereg §3 T1) was not implemented (deviation 7); T1 stays
FAIL-INCOMPLETE. (2) "the Aitken clamp does not bind" → the clamp binds on 11 of window A's 141 relaxing iterates (P-c's
20 % threshold not met), on none of the four flagged rows' RETAINED attempts, and on 9, 3, 13 and 9 of the 31 updates of
the four unconverged tight attempts (rows 17, 18, 25, 254) — the window percentage does not exclude the relaxation from
the tight replays' persistence. (3) "no discrete switch inside any attempt" → none of the four MONITORED outer indicators
changes; the partly-wet band layer (a kink of the contact weights, which stay continuous) changes within attempts of
rows 19, 21 and 22, and the host's internal wetting and the radial model's internal seepage decisions were not
classified. (4) "a floor of 0.05–0.4 mm" → the residual behaviour observed over 32 iterates (minima 0.042–0.222 mm,
finals 0.083–0.376 mm), not an established solver floor; the ParFlow nonlinear tolerance is not a pressure error in mm.
(5) "never a fill head" → true of window A's 163 iterates and the four retained flagged endpoints; window B has 8
fill-limited iterates (§4.1's table has them). The candidate "the acceptance of the best rather than the last attempt" is
withdrawn as a candidate remedy (§10 finding 6: the attempts are different discrete problems); the next solver
experiment is a host-tolerance check from identical chunk-start states.

## 1. A1 — the archive is complete (PASS)

X0 (`V2_L1`: the clay pad at L1, coupled only, the W4b-1c construction and `FEEDBACK_1D` exactly as W4b-1d's R-E, M17 on, a
checkpoint at every chunk start): 270 chunks, 456 s (host 195.3 s, sub-models 251.6 s, network 3.5 s, correction 4.6 s —
prereg §7 deviation 3: the registration's "206.5 s" was the host's ParFlow wall; ≈ 0.71 s per interface evaluation),
books 9.1e-5 of the rain, ledger gap 2.5e-13 m³, no dump retry. `iterates.json` holds **643 records = 270 chunks + 373
host restores** (the identity of the review's finding 7: every non-final iterate of an attempt restores the host once, a
discarded attempt at the limit once more); every chunk's retained attempt has `fb_iters` records and its last scaled
residual equals `fb_resid` to 1e-12; its attempt index equals `fb_halvings`; every discarded attempt (20) has exactly 8
records; the four flagged rows' retained histories equal `feedback_log`'s. **A1 PASS** (prediction 643, held).

**Correction 2026-10-01 (§10 finding 3).** A1 counts records and checks the retained histories; it does not check every
field §2.1 promised. The archived `E` / `Ew` / `Ed` / `F` are the fluxes AFTER the availability correction, so the
pre-correction proposal is lost on the 8 X0 records where the correction bound (row 4 a0 it1: `gap_m3` 399.825 mL with
max|E − accepted| 1.1e-16 m³/d; the aggregate gap survived, its segment distribution did not). `contact` is the wet
side's kind only; `s_sum` / `u_sum` are sums; `network_full` is chain-wide (deviation 9: schema 2 archives the proposal,
the dry kind and the per-segment full state from here; X0's archive stays as it is).

## 2. R0 — the re-run reproduces the W4b-1d archive (PASS)

X0 against `~/parflow-runs/w4b1d/V2_L1/coupled.npz` over the 270 rows: `times` equal exactly; `V_seg`, `exchange_wet`,
`network_inflow`, `fb_resid` maximum absolute difference **0.0**; `fb_iters`, `fb_halvings`, `fb_host_restores`, `fb_flag`
equal. The build (the archive, the checkpoints, the diagnostic options, the host's row name) leaves the registered path
bit-identical. **R0 PASS** (prediction held). Every reading below is therefore a reading of the registered W4b-1d run.

## 3. R1 — the chunk-start state is sufficient (FAIL as registered on the first X1; PASS on the one re-run of deviation 5)

**First X1, as registered** (the replays to the windows' last chunk ends, 0.064915 d and 0.611093 d): window A (10 chunks,
204 s, 176 iterates) reproduces rows 17–23 to the bit — every series, every attempt's iterate residuals, the host run
names — and differs from row 24 on (18 of 144 iterate records; `times` not equal; `V_seg` off by ≤ 9.4e-5 m³); window B
(4 chunks, 14 s, 44 iterates) reproduces rows 252–253 and differs at rows 254–255 (18 of 29 records). **R1 FAIL as
registered.** The cause, read from X0's archive: the chunk rule caps a chunk at t_end − t, so the first attempt of row
24 ran 2.285e-3 d in the replay against 3.054e-3 d in X0 (row 254: 8.728e-3 against 1.408e-2 d) and iterate 0 differed
(1038 vs 1319 scaled; 181 vs 238; `W4b1dd_gates_X1_first.json`; the first replays' archives were replaced by the re-run,
the JSON readings kept) — a construction
failure of the replay's END TIME, not of the checkpoint (prereg §7 deviation 5; the registered miss stands here).

**The re-run** (the replay's end = the first X0 boundary at or after the latest first-attempt end of the window's rows:
window A to t[27] = 0.067859 d, 11 chunks, 240 s, 192 iterates; window B to t[256] = 0.631926 d, 5 chunks, 24 s, 68
iterates; fresh directories, fresh processes, the host restored from X0's checkpoint through `restore_from` with the
chunk-start pressure PFB copied — `c0015r4a0.out.press.00001.pfb` for A, `c0250a0.out.press.00001.pfb` for B): over the
windows' rows `times` equal, every series' maximum difference **0.0**, the counts equal, **163 and 61 iterate records
compared, none differing**, the host run names repeating X0's (`c0018r16a0` … `c0018r23a0` for row 19's retained attempt).
**R1 PASS** under deviation 5. The checkpoint of §2.2 — the coupler's clock and arrays, the pending volumes, the adaptive
history, every sub-model's state, the host's snapshot with its carried native step — restarts the coupled experiment
exactly; a pressure PFB alone would not (the review's finding 4, now demonstrated rather than asserted).

## 4. X2 — the readings of the windows (prereg §2.4; predictions P-a held, P-b held as registered / not on the discrete indicators, P-c not held)

### 4.1 Every attempt of every window row (X0's `iterates.json`; the scaled residual = the raw residual / 0.2 mm)

Layer index j in `far:<sid>:j` = host layer 6 + j (the band 6–14; centre depths 0.594, 0.531, 0.469, 0.406, 0.344, 0.281,
0.219, 0.156, 0.094 m for j = 0 … 8). The class is the registered rule (deviation 1: it reads the endpoint; the sign
changes are beside it).

| row | t_start → t_end (d) | attempt (dt) | iterates | history (scaled residual) | class / sign changes | limiting component (last) | raw (mm) | ω_out at floor / relaxing |
|---|---|---|---|---|---|---|---|---|
| 17 | | a0 (3.271e-03) ← retained | 5 | 297, 150, 4.77, 3.47, 0.68 | converging / 0 | far:17:3 | -0.14 | 0 / 4 |
| 18 | | a0 (3.264e-03) | 8 | 429, 203, 27.76, 5.92, 5.66, 12.71, 5.71, 4.16 | converging / 2 | far:15:4 | -0.83 | 0 / 7 |
| 18 | | a1 (1.632e-03) ← retained | 5 | 185, 93.13, 1.32, 5.87, 0.35 | converging / 2 | far:10:1 | -0.07 | 1 / 4 |
| 19 | | a0 (3.206e-03) | 8 | 1191, 322, 186, 103, 128, 21.37, 40.60, 240 | chattering / 3 | far:17:3 | -47.98 | 0 / 7 |
| 19 | | a1 (1.603e-03) | 8 | 240, 118, 8.64, 4.57, 6.92, 4.03, 4.61, 4.13 | chattering / 4 | far:6:0 | -0.83 | 0 / 7 |
| 19 | | a2 (8.020e-04) ← retained | 8 | 110, 56.06, 3.25, 4.59, 1.89, 3.64, 1.58, 1.06 | converging / 4 | far:12:6 | 0.21 | 0 / 7 |
| 20 | | a0 (3.163e-03) | 8 | 1208, 396, 333, 248, 77.40, 127, 77.38, 111 | chattering / 3 | far:12:3 | 22.29 | 1 / 7 |
| 20 | | a1 (1.582e-03) | 8 | 472, 228, 68.83, 93.36, 35.53, 66.49, 21.26, 39.13 | chattering / 5 | far:17:2 | 7.83 | 0 / 7 |
| 20 | | a2 (7.910e-04) ← retained | 7 | 132, 63.42, 8.77, 9.50, 6.23, 2.82, 0.55 | converging / 2 | far:6:7 | -0.11 | 0 / 6 |
| 21 | | a0 (3.142e-03) | 8 | 1180, 394, 276, 35.43, 131, 207, 39.77, 225 | chattering / 3 | far:6:3 | 44.92 | 2 / 7 |
| 21 | | a1 (1.571e-03) | 8 | 970, 352, 74.77, 12.56, 5.07, 14.43, 3.14, 2.20 | converging / 2 | far:13:3 | -0.44 | 0 / 7 |
| 21 | | a2 (7.860e-04) ← retained | 8 | 401, 180, 88.85, 15.34, 87.85, 12.73, 11.19, 88.22 | chattering / 3 | far:16:2 | 17.64 | 0 / 7 |
| 22 | | a0 (3.136e-03) | 8 | 1168, 354, 86.96, 300, 54.23, 46.25, 21.16, 239 | chattering / 3 | far:3:3 | 47.78 | 0 / 7 |
| 22 | | a1 (1.568e-03) | 8 | 947, 341, 85.08, 19.33, 13.14, 2.07, 2.45, 1.26 | converging / 2 | far:7:2 | -0.25 | 0 / 7 |
| 22 | | a2 (7.840e-04) ← retained | 8 | 814, 299, 94.45, 116, 176, 68.76, 108, 62.03 | converging / 4 | far:12:3 | 12.41 | 0 / 7 |
| 23 | | a0 (3.112e-03) | 8 | 1205, 338, 120, 78.13, 11.70, 32.00, 58.87, 37.20 | stalled / 2 | far:1:3 | 7.44 | 2 / 7 |
| 23 | | a1 (1.556e-03) ← retained | 7 | 912, 338, 317, 83.83, 32.60, 2.40, 0.28 | converging / 0 | far:4:2 | -0.06 | 0 / 6 |
| 24 | | a0 (3.054e-03) | 8 | 1319, 268, 84.19, 23.17, 5.05, 2.07, 55.93, 1.74 | converging / 2 | far:5:2 | -0.35 | 1 / 7 |
| 24 | | a1 (1.527e-03) | 8 | 954, 343, 97.80, 92.95, 53.78, 5.37, 159, 50.28 | irregular / 2 | far:17:2 | 10.06 | 1 / 7 |
| 24 | | a2 (7.640e-04) ← retained | 6 | 711, 299, 66.00, 7.54, 1.61, 0.08 | converging / 0 | far:2:2 | 0.02 | 0 / 5 |
| 25 | | a0 (3.042e-03) | 8 | 1217, 311, 73.01, 21.40, 70.59, 26.34, 67.64, 6.55 | converging / 4 | far:1:2 | -1.31 | 3 / 7 |
| 25 | | a1 (1.521e-03) ← retained | 5 | 826, 332, 67.42, 12.55, 0.45 | converging / 0 | far:0:2 | 0.09 | 0 / 4 |
| 252 | | a0 (5.500e-04) ← retained | 7 | 40.33, 23.86, 21.42, 2.41, 3.49, 1.92, 0.16 | converging / 2 | far:17:0 | 0.03 | 0 / 6 |
| 253 | | a0 (2.365e-03) ← retained | 6 | 46.50, 21.98, 16.42, 3.30, 3.00, 0.90 | converging / 0 | far:3:0 | 0.18 | 0 / 5 |
| 254 | | a0 (1.408e-02) | 8 | 238, 94.11, 59.35, 27.52, 10.35, 7.97, 7.13, 2.14 | converging / 0 | fill:0 | -0.43 | 1 / 7 |
| 254 | | a1 (7.039e-03) | 8 | 161, 28.56, 35.40, 25.46, 5.79, 7.65, 6.04, 1.81 | converging / 4 | far:0:8 | -0.36 | 0 / 7 |
| 254 | | a2 (3.520e-03) ← retained | 8 | 112, 17.90, 18.98, 15.08, 11.01, 3.90, 3.31, 14.92 | chattering / 3 | far:2:8 | 2.98 | 0 / 7 |
| 255 | | a0 (2.083e-02) | 8 | 326, 259, 28.36, 28.08, 23.45, 5.64, 7.74, 6.57 | stalled / 2 | far:0:8 | -1.31 | 1 / 7 |
| 255 | | a1 (1.042e-02) | 8 | 229, 139, 33.93, 15.25, 8.02, 2.53, 3.94, 2.00 | converging / 2 | far:9:8 | -0.40 | 0 / 7 |
| 255 | | a2 (5.208e-03) ← retained | 8 | 161, 61.14, 17.13, 8.83, 3.48, 1.17, 2.06, 0.75 | converging / 2 | far:0:0 | -0.15 | 0 / 7 |

### 4.2 What the archive shows

- **The limiting component is the far side, in the band's middle layers.** Window A: all 163 iterates are limited by a
  far band-layer pressure (0 by a fill head); the layer index counts j = 3: 82, j = 2: 46, j = 4: 13, j = 0: 9, j = 1: 6,
  j = 6: 5, j = 5: 1, j = 7: 1 — host layers 9 and 8, centre depths 0.41–0.47 m. Window B: 53 far / 8 fill; the far
  components j = 0 (26; layer 6, 0.59 m) and j = 8 (22; layer 14, 0.09 m), on segment 0 mostly. The fill heads' raw
  residuals never exceed 16 mm in window A and 14 mm in window B.
- **The sequential scheme's own residual** (attempt 0, iterate 0 — the chunk-END far pressure against the chunk-START
  reading, under the sequential exchange) is **234–264 mm** at layers 8–9 for rows 19–25 (first attempts of 3.0–3.2e-3 d),
  59 and 86 mm at rows 17–18, and 48 / 65 mm at rows 254 / 255 (layer 8 of segment 0, first attempts of 1.4e-2 and
  2.1e-2 d); at rows 252–253 it is 8–9 mm. Where the loop converged (rows 17, 18, 20, 23–25, 252, 253, 255) it took the
  same 240 mm start down to ≤ 0.2 mm; where it flagged it did not. This is a measurement of how far the host's END far
  pressure moves within a chunk at the dry clay's first wetting; it is not a claim about why the loop fails there.
- **The halving is not monotone.** At three of the four flagged rows the attempt BEFORE the last halving ended nearer the
  tolerance than the retained one: row 21 a1 **2.20** → a2 **88.22**; row 22 a1 **1.26** → a2 **62.03**; row 254 a1
  **1.81** → a2 **14.92**; row 19 improved (4.13 → 1.06). Among the unflagged rows the same non-monotony: row 24 a0 1.74 →
  a1 50.28 → a2 0.08; row 20 111 → 39 → 0.55. Under the registered rule each halving doubles the pending's delivery rate
  (`inflow = removed_prev / dt`), so each attempt is a different problem, not a refinement of the last; §5 (X3) separates
  the rate from the step.
- **P-a held:** rows 21 and 22's retained attempts end limited by `far:16:2` (17.6 mm) and `far:12:3` (12.4 mm) — far
  band pressures, not fill heads.
- **P-b (deviation 4):** as registered, held on 3 of 4 (rows 19, 21, 22) — every one of those by the wet-fraction
  indicator, which moves continuously with V_mid (≤ 0.012 per transition on the first two relaxations of an attempt, ≤
  1e-4 after) and so marks no switch. On the four DISCRETE indicators (contact kind, `network_full`, the cap binding, the
  ladder's scale index) **no transition of any attempt of the four flagged rows changes**: 0 of 4; the coincidence counts
  as registered (2, 2, 3, 0) are the same artefact. Row 254's cap binds on segments 15–18 (the network full) throughout its
  attempts, not switching within them. So the flagged chunks are not explained by a contact / capacity / drain-cap switch
  inside the loop; the residual's rises happen with the discrete state fixed.
- **P-c not held:** ω_out sits at the clamp floor 0.05 on 11 of window A's 141 relaxing iterates (7.8 %; registered ≥
  20 %), 2 of 53 in window B, 20 of 353 over the run (5.7 %); never at the ceiling; the run's median 0.50, window A's
  0.56. The clamp is not what limits these chunks. A registered prediction that failed.

**Corrections 2026-10-01 (§10 finding 4).** "The clamp is not what limits these chunks" is more than P-c's reading
supports: it binds on those 11 updates; the stronger local observation is that NONE of the four flagged rows' retained
attempts uses a clamped update (their discarded attempts: row 21 a0 twice, row 254 a0 once). "No discrete switch" holds
for the four monitored outer indicators; the contact weights, reconstructed from the archived V_mid and the band geometry
(to 0.0 against the archived `s_sum`), show the partly-wet band layer changing within attempts of rows 19 (segments 3–5),
21 (segment 8) and 22 (segment 6) and not within row 254's — a kink the indicator test does not monitor; it does not
diagnose the failure, it limits what the test rules out. "Never a fill head" is window A's and the retained endpoints'
reading; window B's 61 iterates include 8 fill-limited ones (`fill:2` at row 252, `fill:3` at 253, `fill:0` five times at
254 incl. attempt 0's final iterate).

## 5. F1 — the halving confound separated (X3, `halving="hold_rate"`; no pass / fail; the registered prediction HELD, 3 of 4)

X3 replays each flagged row from its checkpoint under the registered loop with ONE rule changed and labelled: a halved
attempt delivers the pending volume at the FIRST attempt's rate (`inflow = removed_prev / dt_0`), the undelivered
remainder carried; the span runs to the first X0 boundary at or after t_start + dt_0 (deviation 2), so the X0 rows and
the `hold_rate` run cover the same interval (the `hold_rate` run's own chunks may differ; its last one may be clipped by
the span end). The first attempt of the flagged row is identical under both rules (the same history — a check that the
replay starts from the same state); the attempts after a halving differ.

| row | dt_0 (d) | span (d) | X0: chunks / flagged / halvings / first-flag residual | hold_rate: chunks / flagged / halvings / first-flag residual | exchange X0 / hold (L) | capture X0 / hold (L) | spill X0 / hold (L) | held |
|---|---|---|---|---|---|---|---|---|
| 19 | 3.206e-03 | 0.057911 → 0.062630 | 5 / 3 / 9 / 1.061 | 5 / 1 / 7 / 23.842 | 3.044 / 2.761 | 17.634 / 19.004 | 0.000 / 0.000 | True |
| 21 | 3.142e-03 | 0.059504 → 0.063394 | 4 / 2 / 7 / 88.216 | 4 / 0 / 4 / — | 2.125 / 2.039 | 14.553 / 14.146 | 0.000 / 0.000 | True |
| 22 | 3.136e-03 | 0.060290 → 0.064915 | 4 / 1 / 6 / 62.029 | 5 / 2 / 7 / 127.473 | 1.923 / 1.949 | 14.530 / 15.946 | 0.000 / 0.000 | False |
| 254 | 1.408e-02 | 0.602365 → 0.631926 | 3 / 1 / 4 / 14.916 | 3 / 1 / 3 / 2.536 | -0.115 / -0.169 | 1.739 / 1.814 | 0.352 / 0.310 | True |

The `hold_rate` runs' attempts (F<row> = the run from that flagged row's checkpoint; its row 1 is the flagged row, in the replay's own numbering; the flagged row's a0 equals X0's):

```
    F19 row 1 a0 dt 3.206e-03: 1191.32, 322.35, 186.29, 102.76, 127.75, 21.37, 40.60, 239.90 → chattering limiting far:17:3
    F19 row 1 a1 dt 1.603e-03: 240.14, 115.92, 10.06, 6.36, 10.74, 3.37, 2.51, 2.83 → chattering limiting far:13:5
    F19 row 1 a2 dt 8.020e-04: 110.48, 54.16, 5.06, 1.01, 0.50 → converging limiting far:12:6
    F19 row 2 a0 dt 3.178e-03: 1161.98, 410.77, 291.20, 142.63, 71.47, 34.48, 77.14, 117.86 → irregular limiting far:11:3
    F19 row 2 a1 dt 1.589e-03: 444.30, 181.15, 19.13, 27.95, 102.34, 20.15, 6.60, 17.75 → chattering limiting far:18:2
    F19 row 2 a2 dt 7.940e-04: 127.44, 61.42, 8.07, 7.80, 4.39, 6.18, 5.41, 0.87 → converging limiting far:5:6
    F19 row 3 a0 dt 3.123e-03: 1131.75, 378.83, 157.00, 33.61, 57.00, 24.92, 14.01, 7.71 → converging limiting far:7:3
    F19 row 3 a1 dt 1.562e-03: 921.01, 330.26, 73.96, 12.76, 6.75, 6.40, 8.39, 3.86 → converging limiting far:16:3
    F19 row 3 a2 dt 7.810e-04: 383.32, 165.75, 89.02, 80.06, 47.36, 96.02, 66.07, 23.84 → converging limiting far:17:2
    F19 row 4 a0 dt 2.342e-03: 1018.29, 347.66, 89.78, 144.61, 112.41, 143.87, 67.57, 104.62 → chattering limiting far:5:2
    F19 row 4 a1 dt 1.171e-03: 856.33, 318.37, 74.43, 15.88, 2.73, 0.43 → converging limiting far:11:2
    F19 row 5 a0 dt 1.171e-03: 815.77, 311.35, 41.46, 5.69, 5.32, 4.45, 0.67 → converging limiting far:3:4
    F21 row 1 a0 dt 3.142e-03: 1179.68, 393.79, 275.54, 35.43, 130.70, 206.86, 39.77, 224.62 → chattering limiting far:6:3
    F21 row 1 a1 dt 1.571e-03: 970.41, 350.80, 69.70, 20.63, 9.65, 7.13, 3.06, 0.44 → converging limiting far:7:5
    F21 row 2 a0 dt 2.319e-03: 1017.01, 345.12, 106.71, 106.00, 151.29, 109.12, 189.66, 73.29 → converging limiting far:2:3
    F21 row 2 a1 dt 1.160e-03: 799.34, 294.52, 30.81, 217.24, 17.32, 15.90, 1.74, 0.52 → converging limiting far:7:4
    F21 row 3 a0 dt 1.159e-03: 820.58, 298.93, 72.99, 147.50, 65.58, 41.01, 115.20, 31.24 → converging limiting far:1:2
    F21 row 3 a1 dt 5.800e-04: 652.85, 192.61, 208.72, 83.11, 56.33, 200.07, 42.24, 166.48 → chattering limiting far:4:3
    F21 row 3 a2 dt 2.900e-04: 467.95, 204.69, 15.24, 2.72, 1.77, 0.67 → converging limiting far:1:5
    F21 row 4 a0 dt 8.690e-04: 729.55, 301.32, 19.19, 4.31, 0.28 → converging limiting far:3:0
    F22 row 1 a0 dt 3.136e-03: 1168.12, 353.72, 86.96, 299.71, 54.23, 46.25, 21.16, 238.89 → chattering limiting far:3:3
    F22 row 1 a1 dt 1.568e-03: 947.49, 339.41, 82.79, 19.15, 8.46, 1.09, 5.19, 4.81 → irregular limiting far:8:3
    F22 row 1 a2 dt 7.840e-04: 813.86, 298.31, 183.51, 216.00, 105.95, 77.72, 201.94, 127.47 → chattering limiting far:12:3
    F22 row 2 a0 dt 3.116e-03: 1197.58, 336.60, 82.93, 64.05, 50.79, 69.47, 32.81, 142.23 → chattering limiting far:0:3
    F22 row 2 a1 dt 1.558e-03: 901.56, 325.48, 202.45, 81.25, 127.33, 98.21, 13.88, 12.27 → converging limiting far:4:2
    F22 row 2 a2 dt 7.790e-04: 751.92, 295.50, 285.89, 32.94, 110.53, 14.22, 13.04, 114.21 → chattering limiting far:7:2
    F22 row 3 a0 dt 3.062e-03: 1166.95, 364.20, 58.61, 59.26, 108.38, 99.51, 123.40, 56.19 → converging limiting far:12:2
    F22 row 3 a1 dt 1.531e-03: 886.50, 325.14, 108.41, 83.10, 126.55, 72.58, 107.85, 62.64 → converging limiting far:2:2
    F22 row 3 a2 dt 7.660e-04: 724.91, 289.24, 32.86, 6.55, 0.29 → converging limiting far:6:0
    F22 row 4 a0 dt 2.296e-03: 1031.84, 353.33, 57.34, 10.40, 35.34, 8.74, 30.58, 8.71 → converging limiting far:10:2
    F22 row 4 a1 dt 1.148e-03: 787.67, 302.58, 51.64, 10.16, 0.97 → converging limiting far:2:2
    F22 row 5 a0 dt 1.148e-03: 640.25, 268.95, 48.87, 4.73, 79.34, 75.21, 15.11, 0.55 → converging limiting far:16:2
    F254 row 1 a0 dt 1.408e-02: 238.46, 94.11, 59.35, 27.52, 10.35, 7.97, 7.13, 2.14 → converging limiting fill:0
    F254 row 1 a1 dt 7.039e-03: 160.72, 30.93, 35.38, 28.61, 7.33, 7.58, 6.42, 3.75 → converging limiting far:2:0
    F254 row 1 a2 dt 3.520e-03: 111.92, 22.99, 16.64, 4.76, 4.70, 3.62, 1.53, 2.54 → irregular limiting far:2:8
    F254 row 2 a0 dt 2.083e-02: 341.17, 293.75, 30.81, 34.75, 18.45, 10.22, 4.63, 2.82 → converging limiting far:0:0
    F254 row 2 a1 dt 1.042e-02: 241.05, 167.73, 26.75, 12.94, 5.99, 0.82 → converging limiting far:0:8
    F254 row 3 a0 dt 1.562e-02: 178.82, 191.85, 13.29, 10.22, 5.66, 3.14, 1.00 → converging limiting far:0:0
```

- **Row 19** (span 0.057911 → 0.062630 d): X0 flagged 3 of its 5 chunks (rows 19, 21, 22) with 9 halvings; under the held
  rate the flagged row itself CONVERGES in 5 iterates on its second halving (0.50 against X0's 1.061 after 8), the span
  carries 1 flag (its third chunk, 23.84) and 7 halvings. Held.
- **Row 21** (0.059504 → 0.063394): X0 flagged 2 of 4 (rows 21, 22; 88.2, 62.0); under the held rate **0 of 4** — the
  row's first halving converges (0.44 after 8 iterates), the following chunks converge after one or two halvings. Held.
- **Row 22** (0.060290 → 0.064915): X0 flagged 1 of 4 (62.0); under the held rate 2 of 5 — the row's second halving ends
  at **127.5** (chattering, 813 → 298 → 184 → 216 → 106 → 78 → 202 → 127), worse than X0's. Not held.
- **Row 254** (0.602365 → 0.631926): X0 flagged 1 of 3 (14.9); under the held rate 1 of 3 at **2.54** (irregular:
  111.9 → 23.0 → 16.6 → 4.8 → 4.7 → 3.6 → 1.5 → 2.5), 3 halvings. Held.

Reading: the forcing-rate change that the registered halving carries is REAL and matters — with the rate held, two of the
four flagged rows converge within the registered budget and a third comes within 2.5 × the tolerance — but it is not
a remedy on its own: row 22 is worse, and the histories after a halving still chatter at 10–200 × the tolerance whether
or not the rate is held. The step size and the forcing rate are two of the things a halving changes; the loop's
contraction at these chunks is marginal under both. The span books move by up to 1.4 L of capture (row 19: 17.634 →
19.004 L; the held rate delays delivery, the pending carried) and 0.3 L of exchange — labelled `hold_rate`, not a
registered quantity.

**Correction 2026-10-01 (§10 finding 5).** "Held, 3 of 4" is the registered counting rule's reading, not a success rate
over four independent episodes: the three first-wetting spans overlap (0.057911–0.062630, 0.059504–0.063394,
0.060290–0.064915 d), F19 still flags its third chunk (23.84), the span end's clipping asymmetry (deviation 5) can touch
the later span chunks, and the carry rule resets its delivery rate at the next adaptive chunk (it is not delivery over one
fixed original interval through the span). F1 is evidence that the halving's delivery rule matters, not grounds to
promote `hold_rate`.

## 6. T1 — the residual related to the flux / volume error (X4; **FAIL-INCOMPLETE** on both windows, as the registered rule reads it)

X4 replays each window from its checkpoint on X0's ACCEPTED schedule (the same chunk lengths, so the same forcing per
chunk; no halving) with `tol_p = 2e-5` (0.02 mm) and `max_iter = 32`. T1 PASSES only if every window difference is ≤ 0.1 L
AND every tight chunk converged; otherwise the bound is not established.

```
window A: T1 FAIL-INCOMPLETE (all converged False; tight iters mean 15.56)
| quantity | X0 (L) | tight (L) | Δ (L) | within 0.1 L |
|---|---|---|---|---|
| exchange_m3 | 6.739 | 6.779 | +0.0395 | True |
| capture_m3 | 50.216 | 50.224 | +0.0075 | True |
| spill_m3 | 0.000 | 0.000 | +0.0000 | True |
| runoff_m3 | 18.985 | 18.988 | +0.0027 | True |
| per chunk | resid_reg | resid_tight | iters_tight | flagged_tight | max ρ (linear factor) | Σ|ΔE·dt| (mL) |
|---|---|---|---|---|---|---|
| 17 | 0.677 | 15.697 | 32 | True | 0.21 | 0.102 |
| 18 | 0.352 | 18.804 | 32 | True | 1.15 | 0.198 |
| 19 | 1.061 | 0.056 | 5 | False | 1.37 | 0.335 |
| 20 | 0.552 | 0.041 | 6 | False | 12.76 | 1.467 |
| 21 | 88.216 | 0.184 | 10 | False | 0.38 | 4.214 |
| 22 | 62.029 | 0.298 | 10 | False | 2.36 | 13.655 |
| 23 | 0.279 | 0.346 | 7 | False | 219.71 | 11.924 |
| 24 | 0.078 | 0.775 | 6 | False | 616.27 | 2.960 |
| 25 | 0.446 | 5.468 | 32 | True | 30.50 | 6.600 |

window B: T1 FAIL-INCOMPLETE (all converged False; tight iters mean 14.75)
| quantity | X0 (L) | tight (L) | Δ (L) | within 0.1 L |
|---|---|---|---|---|
| exchange_m3 | -0.120 | -0.118 | +0.0016 | True |
| capture_m3 | 5.407 | 5.410 | +0.0027 | True |
| spill_m3 | 11.124 | 11.124 | +0.0002 | True |
| runoff_m3 | 28.004 | 27.999 | -0.0055 | True |
| per chunk | resid_reg | resid_tight | iters_tight | flagged_tight | max ρ (linear factor) | Σ|ΔE·dt| (mL) |
|---|---|---|---|---|---|---|
| 252 | 0.162 | 0.702 | 8 | False | 0.38 | 0.022 |
| 253 | 0.905 | 0.868 | 8 | False | 0.54 | 0.756 |
| 254 | 14.916 | 4.152 | 32 | True | 0.02 | 0.296 |
| 255 | 0.753 | 0.648 | 11 | False | 1.48 | 2.169 |
```

- **Every window book is within 0.1 L** of the registered run: window A exchange +0.040 L, capture +0.008 L, spill 0,
  runoff +0.003 L; window B exchange +0.002 L, capture +0.003 L, spill +0.0002 L, runoff −0.006 L. The registered prediction
  ("of order 10–20 mL") was right in order, low by 2 × on the exchange.
- **Four chunks did not converge at 0.02 mm within 32 iterates:** rows 17 and 18 (the tight loop reaches 0.22 mm at
  iterate 4 and 0.04 mm at iterate 26 respectively, then wanders between 0.04 and 1 mm; last residuals 15.7 and 18.8 ×
  0.02 mm), row 25 (5.47 × 0.02 = 0.11 mm at its best, iterate 31), row 254 (alternating 4 ↔ 38 × 0.02 mm = 0.08 ↔ 0.77
  mm over its last eight iterates with ω at the clamp floor). **So T1 reads FAIL-INCOMPLETE:** the differences above are
  against the best AVAILABLE iterates, and no bound on the flagged chunks' effect is claimed from them.
- **The three first-wetting rows that were flagged at 0.2 mm converge at 0.02 mm** on the same schedule and forcing —
  row 19 in 5 iterates (0.056), row 21 in 10 (0.18), row 22 in 10 (0.30) — from a chunk-start state that differs from
  X0's by the earlier chunks' accepted iterates (X4's rows 17–18 ended at 0.3–0.4 mm raw, X0's at 0.14 / 0.07 mm). The
  loop can contract at these chunks; what X0 accepted there after two halvings was not its fixed point.
- **The per-chunk linear factor ρ** = |ΔE·dt| / (g·r_reg·tol_p·dt) is not a clean reading: it ranges from 0.02 to 616 because
  the per-chunk difference carries the state drift from the earlier chunks' different accepted iterates (rows 23–24, where
  X0's own residual was 0.28 and 0.08, show the largest ρ with 12 and 3 mL of exchange difference). The window-level
  differences are the usable numbers; the residual-to-flux relation per chunk needs the same accepted state on both
  sides, which the design here does not give.
- **A floor of the loop of 0.05–0.4 mm** shows at rows 17, 18, 25 and 254 under the tight tolerance (the Aitken loop does
  not contract below it in 32 iterates; the ParFlow nonlinear tolerance and the sub-models' own steps are candidates —
  the review's "host-solver tolerance check" belongs before any tighter interface tolerance).
- The replays' coupler ledgers (re-derived with the checkpoint's meters, deviation 6) agree with their hosts' to ≤ 7.7e-15
  m³ on every replay (`replay_ledger`).

**Corrections 2026-10-01 (§10 findings 1, 2, 4, 5).**

- **The reference.** The numbers above compare the BOOKED LAST-ITERATE trajectories, not the registered minimum-residual
  reference (deviation 7). From X4's archives (raw residual at tol 2e-5; iterates zero-based; `W4b1dd_gates.json`
  `T1/<window>/unconverged_min_resid`):

  | X0 row in the tight replay | minimum residual (mm) | its iterate | booked last residual (mm) | net accepted exchange, last − minimum (mL) |
  |---|---:|---:|---:|---:|
  | 17 | 0.222192 | 4 | 0.313939 | +0.069 |
  | 18 | 0.042422 | 26 | 0.376073 | −0.067 |
  | 25 | 0.109364 | 31 | 0.109364 | 0 |
  | 254 | 0.077014 | 29 | 0.083033 | −0.110 |

  The within-attempt exchange differences are small (≤ 0.111 mL), but that does not establish the downstream effect of
  accepting a different state; no trajectory is reconstructed from the minimum iterates. "Against the best available
  iterates" is withdrawn; **T1 FAIL-INCOMPLETE stands.**
- **"The same chunk lengths, so the same forcing per chunk"** is not exact on two counts. The schedule was built by
  subtracting X0's timestamps, so 12 of the 13 tight chunks' dt differ from the archived ones in their last bits (row 17:
  0.003271000000000003 against 0.003271 d; deviation 10, the tool corrected, X4 kept as run). And the capture is
  recomputed and becomes the next chunk's delivery: the pending delivered in window A's last compared chunk (row 25)
  differs by +4.234 mL (5825.244 against 5821.010 mL), the window's end network inventory by **−35.064 mL** and its end
  pending by **+3.066 mL** — these sit beside the flux differences when the experiment is read.
- **Sensitivity, not an isolated flag-error bound.** Rows 19, 21 and 22 converging at 0.02 mm establishes convergence
  from nearby, altered chunk-start states under the accepted durations — not from their X0 checkpoints with only a
  tighter tolerance and a larger budget. A row-17 observation from the two archives: X0's and X4's inputs agree through iterate 3 to ≤ 2.9e-14 m (far
  pressures), ≤ 1.0e-16 m³ (V_mid) and ≤ 1.7e-15 m³/d (the accepted exchange), with the host outputs agreeing to ≤ 5.7e-14
  m — rounding-level, not bit-equal (corrected 2026-10-01, W4b-1d-tol prereg §7 deviation 1) — at
  iterate 4 the inputs still agree to 3.1e-14 m and 6.3e-16 m³/d, yet the host's output far pressures differ by
  **0.086791 mm** (X0's residual 0.135401 mm, X4's 0.222192) — before X0 stops. Evidence of sensitivity to a tiny
  numerical perturbation in that evaluation, which supports checking the inner solve's accuracy and the native step
  histories; it does not by itself identify which numerical decision differs.
- **The replay ledgers' closure** was computed by adding the checkpoint's pre-window meters unconditionally — right for
  these eight schema-1 archives, a double count on a ledger the landed coupler writes (deviation 8, fixed and tested; the
  values above unchanged, `migrated = true` reported).
- **"A floor of the loop"** → the residual behaviour observed over 32 iterates (the table above); neither the minima nor
  the finals separate an inexact inner solve from the relaxation dynamics or a sensitive response map.

## 7. What this package establishes, and what it does not

Established (the gates): the per-iterate archive is complete (A1); the re-run reproduces the registered run to the bit
(R0); the chunk-start state restarts the coupled experiment exactly, in a fresh process and directory (R1 — after the
replay's end-time rule was corrected, the miss as registered kept). The readings (no claim beyond them):

1. The flagged chunks are limited on the FAR side of the wall — the host's band-layer pressures at 0.41–0.47 m depth at
   the dry clay's first wetting (all 163 window-A iterates), at 0.09 / 0.59 m on segment 0 at rain-off — never by a fill
   head. The sequential scheme's own step moves those pressures by ≈ 240 mm within a 3e-3 d chunk at first wetting.
2. No discrete switch (contact kind, network full, cap binding, ladder scale) changes inside any attempt of the flagged
   rows; the wet fraction moves continuously and the registered indicator on it is not a switch test (deviation 4).
3. The Aitken clamp is not what binds (P-c not held: 5.7 % of relaxations at the floor over the run).
4. The registered halving is non-monotone: at three of the four flagged rows the attempt before the last halving was the
   better one (2.20 → 88.2; 1.26 → 62.0; 1.81 → 14.9), and each halving doubles the pending's delivery rate. Holding the
   rate (X3) converts two of the four flags into convergence and worsens one (F1 held, 3 of 4).
5. At 0.02 mm on the accepted schedule the three first-wetting flags converge in 5–10 iterates, while four other chunks
   show a floor of 0.05–0.4 mm; the window books differ from the registered run by ≤ 40 mL — against the best available
   iterates, so T1 is FAIL-INCOMPLETE and no bound is claimed.

Not established: the mechanism of the chatter (why the contraction is marginal at these chunks); a bound on the flagged
chunks' effect on the run's books (the registered rule withholds it); any remedy. The candidates the readings point to,
for a SEPARATE registration (none is chosen or applied here): a host-solver tolerance check to locate the 0.05–0.4 mm
floor before any tighter interface tolerance; the halving's delivery rule (deliver the pending at the first attempt's
rate, as X3 did, or over the original chunk); the acceptance at the limit (keep the attempt with the smallest residual
rather than the last); a replay design that holds the accepted state on both sides for the residual-to-flux relation.
The pathway's next item, W4b-1e (capture timing by fixed-history ablations), is not gated on these; the clay pad's flags
stand as R-E's FAIL, with their effect on the window books now measured but not bounded.

**Correction 2026-10-01 (§10).** Items 2, 3 and 5 read with §0's corrections (the monitored indicators only; the clamp
binds on 7.8 % of window A's relaxations and on 9–13 of 31 updates in the unconverged tight attempts; the window
differences are the booked last iterates' and carry a −35 mL inventory and +3 mL pending difference). Of the
candidates: "keep the attempt with the smallest residual rather than the last" is WITHDRAWN as a remedy — the attempts
after a halving have different durations, delivery rates, rain volumes and endpoint states, so ranking them by the
interface residual compares different discrete problems (§10 finding 6 separates "the best iterate within one
fixed-duration attempt", a flagged fallback needing state / ledger restoration tests, from "the best attempt across
halvings", which must specify the accepted time endpoint, the delivered pending and the remaining interval's schedule);
neither follows from this record. The next solver experiment is the host-tolerance check from identical chunk-start
states (§10, practical step 2); W4b-1e's capture-timing experiment proceeds independently (step 3).

## 8. Reproduction (this Mac; the project venv from `technologies/infiltration-runoff-model`)

```
# the mock tests (no ParFlow): the archive identity, the checkpoint replay, hold_rate, schedule, the classification rule, the evaluator
cd network && ../.venv/bin/python -m pytest tests/test_w4b1dd_diag.py -q
# X0 (≈ 8 min), then each replay set in its own process (X1 ≈ 4.5 min, X3 ≈ 5 min, X4 ≈ 3 min), then the readings and gates
PARFLOW_DIR=~/parflow/install .venv/bin/python parflow/cases/w4b1dd_diag.py --gates X0 --out ~/parflow-runs/w4b1dd
PARFLOW_DIR=~/parflow/install .venv/bin/python parflow/cases/w4b1dd_diag.py --gates X1 --out ~/parflow-runs/w4b1dd
PARFLOW_DIR=~/parflow/install .venv/bin/python parflow/cases/w4b1dd_diag.py --gates X3 --out ~/parflow-runs/w4b1dd
PARFLOW_DIR=~/parflow/install .venv/bin/python parflow/cases/w4b1dd_diag.py --gates X4 --out ~/parflow-runs/w4b1dd
.venv/bin/python parflow/cases/w4b1dd_diag.py --gates W4b1dd_summary --out ~/parflow-runs/w4b1dd      # W4b1dd_gates.json (2026-10-01: the landing's copy kept as W4b1dd_gates__landing_2026-09-30.json; the regenerated file changes no gate value, adds the §10 readings)
# the numbers of this record, from the JSON
.venv/bin/python -c "import json;g=json.load(open('$HOME/parflow-runs/w4b1dd/W4b1dd_gates.json'));print({k:g[k].get('pass_',g[k].get('status')) for k in ('A1','R0','R1','T1')},g['X2']['predictions'],g['F1']['held_count'])"
```

## 9. What was built (commits `0f57b10`, and the landing commit)

`coupler.py`: `Coupler(archive_iterates=)` and `fb_iterates` (M17); `checkpoint()`, `run(start=, src_dir=, schedule=,
on_chunk_start=)`, the ledger's `pending0` and start-relative runoff / subsurface meters (deviation 6); the diagnostic
options `feedback["halving"] = "hold_rate"` and `schedule=` (both off in the registered algorithm; R0 shows the
registered path bit-identical). `parflow_host.py`: `restore_from(snap, src_dir)`, the run name on each row.
`w4b_ladder.py`: `run_coupled(archive_iterates, checkpoints, start, src_dir, schedule, t_end)` writing `iterates.json` and
`checkpoints/c<row>.npz`. `w4b1dd_diag.py`: X0–X4, the readings, the gates, `replay_ledger`. Tests: `test_w4b1dd_diag.py`
(6). Suites after the build: network 165 passed + 3 skipped + 2 xfailed, cases 205; re-run after deviation 6's fix —
see the landing commit.

**Added 2026-10-01 (the review integrated; the registered path still bit-identical — the copies are taken only with the
archive on, and the mock test checks the series equal with the archive off).** `coupler.py`: archive schema 2
(`E_proposal` … `F_proposal` kept before `_correct`, `correction_applied`, `contact_dry`, `full_seg`); the ledger's
`runoff0` / `subsurf0` / `ledger_version = 2`. `w4b_ladder.py`: `ITERATES_SCHEMA` written into `iterates.json`.
`w4b1dd_diag.py`: `replay_ledger(Lz, Hz, hk)` migrating a schema-1 ledger once; `min_resid_iterate` and T1's `reference`
/ `registered_reference` / `unconverged_min_resid` / `dt_from_timestamps`; `schedule_from_records` (X4's schedule from
the archived dt); `window_limiting`; P-c's `retained_flagged_at_floor`; `_fresh_dir` (a replay never overwrites a run
directory). Tests: `test_w4b1dd_diag.py` 6 → 10 (the proposal under a binding correction on the mock, the ledger's
fresh / legacy reading with a nonzero baseline, the minimum-residual reading / the archived schedule / the limiting
kinds, the fresh-directory rule).

## 10. The Codex review integrated (2026-10-01; `W4b-1d-diag_critical_review__2026-09-30.md`, untracked)

The review confirms A1, R0 and the corrected R1 independently (the saved gate summary recomputed from the archives;
all 41 common numeric arrays of X0 and the W4b-1d reference identical incl. NaNs; R1's 163 + 61 iterates equal on every
field; 1,386 archived interface evaluations over the nine runs and their 316 accepted chunks audited against the native
solves — source totals within 5.82e-17 m³) and finds the package's capability real and its wording in places beyond its
evidence, with two implementation defects. Every number below was reproduced here from the archives before the
corrections above were written (counts: 643 + 192 + 68 + 90 + 59 + 90 + 45 + 140 + 59 = 1,386 records; 270 + 11 + 5 +
5 + 4 + 5 + 3 + 9 + 4 = 316 chunks). Nothing in the registered algorithm, the gates, the targets or the archived results
changed; no new ParFlow run.

| # | Finding | Reproduced | Conceded / action |
|---|---|---|---|
| 1 (high) | T1 compared the booked LAST iterates, not the registered minimum-residual reference for an unconverged chunk | yes: rows 17 / 18 / 25 / 254 minima 0.222192 / 0.042422 / 0.109364 / 0.077014 mm at iterates 4 / 26 / 31 / 29, the booked last 0.313939 / 0.376073 / 0.109364 / 0.083033; window exchange +39.470 / +1.556 mL; the within-attempt net exchange between the two iterates ≤ 0.111 mL | conceded; deviation 7; the record relabelled (§0, §6); the evaluator reports the minimum iterate beside the booked last and labels the reference; T1 FAIL-INCOMPLETE kept; no trajectory reconstructed |
| 2 (medium) | `replay_ledger` migrates unconditionally — right for the schema-1 archives, a double count on a fresh ledger | yes: A_tight 0.062028089 m³ (correct 0.000217808), B_tight 3.872193473 (correct −0.000001845) if a corrected ledger were supplied | conceded; deviation 8; `ledger_version` / `runoff0` / `subsurf0` in the coupler's ledger, the evaluator migrates only without them; tested fresh and legacy with a nonzero baseline; the landing JSON kept beside the regenerated one |
| 3 (medium) | the archive's E / Ew / Ed / F are post-correction; the proposal lost where the correction bound; `contact` wet-side only; `s_sum` / `u_sum` sums; `network_full` chain-wide | yes: X0 row 4 a0 it1 `gap_m3` 399.825 mL with max\|E − accepted\| 1.1e-16 m³/d; 8 such X0 records; the radial model's internal seepage → noflow re-solve (`radial.py`, `step`) not observable from the archive; the per-segment full state changes on no transition of the flagged rows' attempts (segment 18 full throughout row 254) | conceded; deviation 9; schema 2 (`E_proposal` … `F_proposal`, `correction_applied`, `contact_dry`, `full_seg`, the schema in `iterates.json`); a mock test with the correction binding (a deep water table, a 2 % full chain: gap 4–11 mL per chunk); X0's archive immutable |
| 4 (medium) | the clamp / switch / floor conclusions need narrower wording; X4's schedule from timestamp subtraction; a row-17 sensitivity observation; "never a fill head" needs its scope | yes: 11 of 141 at the floor; 0 clamped updates on the four retained flagged attempts (discarded: row 21 a0 2, row 254 a0 1); 9 / 3 / 13 / 9 of 31 in the unconverged tight attempts; the partly-wet band layer changes within attempts of rows 19 (segments 3–5), 21 (8), 22 (6), not 254 (reconstruction error 0.0 vs the archived `s_sum`); dt 0.003271000000000003 vs 0.003271 (12 of the 13 X4 chunks differ in their last bits; the archived dt tile the windows to ≤ 4e-17 d); row 17 iterate 4: inputs within 3.051e-14 m and 6.349e-16 m³/d, outputs 0.086791 mm apart, residuals 0.135401 vs 0.222192 mm, iterates 0–3 bit-equal; window B 8 fill-limited of 61 incl. row 254 a0's last (`fill:0`) | conceded; the wording corrected (§0, §4.2, §6, §7); deviation 10 (the schedule from the archived dt, X4 kept as run and labelled); the limiting kinds and the retained-attempt clamp counts added to the evaluator |
| 5 (medium) | the replays show sensitivity, not an isolated flag-error bound; "the same forcing per chunk" not exact; F1's 3 of 4 not independent episodes; a T1 PASS would not ensure the flags cannot change C1″ | yes: row 25's delivered pending +4.234 mL (5825.244 vs 5821.010), window A's end inventory −35.064 mL, end pending +3.066 mL; the three spans overlap; F19 flags its third chunk (23.84) | conceded; §5, §6 and §7 corrected; T1's scope kept distinct from C1″ (loam) |
| 6 | selecting the best attempt across halvings is not a justified remedy; distinguish "best iterate within one fixed-duration attempt" (a flagged fallback needing state / ledger restoration tests) from "best attempt across halvings" (a time-discretization change) | no numbers | conceded; the candidate withdrawn from §7 (correction); the host-tolerance check is the next solver experiment |
| practical 1 | the first X1's native directories were replaced | yes (only the JSON readings were kept) | deviation 11; `_fresh_dir`: a replay never overwrites a run directory (tested) |

**The call, adopted.** A1 and R0 PASS; R1 PASS on the corrected end rule with the registered miss recorded; F1 held
under its counting rule and read as sensitivity evidence; T1 FAIL-INCOMPLETE; R-E's and C1″'s FAILs in force; the
difficult chunks can now be examined and reproduced, their cause is not identified and their effect is not bounded.
Next, in the review's order and without a new ladder: (1) these corrections (done here); (2) one bounded solver
diagnostic from the original checkpoints of rows 17, 21 and 254 — the archived `dt`, the pending input, the host restart
and carried step, the network and radial states held fixed; the baseline, then only the host's nonlinear tolerance
tightened by pre-declared factors; the native step / iteration histories, the full residual vectors, the integrated
exchange / capture / runoff and the endpoint inventories archived; no pressure error inferred from the host's algebraic
residual threshold; (3) W4b-1e's isolated capture-timing experiment, which need not wait for the clay's R-E; (4) the
physical-validation boundary kept (W4b-1f / W4b-1g before any physical inference). Arik's call between (2) and (3)
first.

**Verification of this integration.** `test_w4b1dd_diag.py` 10 tests; the evaluator regenerated `W4b1dd_gates.json`
with every gate value equal to the landing's copy (`W4b1dd_gates__landing_2026-09-30.json`; fields added only). Suites:
network 169 passed + 3 skipped + 2 xfailed, cases 205.
