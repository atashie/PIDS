# W4b-2g — the sump-pond wait (M49, the piece-wise drain): the record

**Date:** 2026-11-22 (the runs and the readings ran on 2026-11-20). **Prereg:** `docs/plans/2026-11-19-W4b-2g-pond-wait-prereg.md`
(draft `74c8b5b`; amended §10 `fed226f` and §11 `6ea4603` on two Codex prereg reviews; build readings §8-1 `73b4323`; deviation §8-2
`efe95da`). **Build:** host tests `fb39862`, `b3a03e4`; host `7b89f96`, `b888717`, my fix `02a0fdb`; coupler tests `a6cbb4c`; coupler
M49 `47be373`; ladder test `f4be77a`, ladder `e5d07ad`; driver tests `bbabc00`, `76736a3`, `fa7a786`; driver `9d60c12`. **§8-2 (post
hoc):** tests `dfe3da8`, driver `037d7f5`. **Archive:** `~/parflow-runs/w4b2g/`. **References:** W4b-2d's D80, D160 and D320
(`~/parflow-runs/w4b2d/`) and W4b-2u's C_id, H and Q (`~/parflow-runs/w4b2u/`), read only. Every native run and meter ran on AC under
`caffeinate -s -i`, with `pmset -g batt` read before each launch; their records hold the power at both ends. The E, S, E2 and S2
records hold no power or assertion evidence, so for those stages this is my report, not an audited fact. *[Corrected 2026-11-22 on Codex's landed review, finding 9.]*

## 0. The result

- **The registered decision row: "not read".** I1 fails for G2 and G4 on the Z item, so I2 is unread for both treatments. The cause is
  two of my registration errors (§4, prereg §8-2). The native runs and the meters themselves are clean.
- **The post hoc decision row (§8-2, Arik's call before E): "read".** G2 and G4 read **"small residual distance"** in every population.
  This reading is post hoc. It does not replace the registered row.
  - G2 against D160: ρ = **0.0052** on the 413 eligible OBS items, and 0.0127 to 0.0150 on the four dense kinds.
  - G4 against D320: ρ = **0.0038** on the 505 eligible OBS items, and 0.0097 to 0.0123 on the four dense kinds.
  - On the median, G stays within 0.4–1.5 % of D80's distance from the M47 arm with the matching sump delay (Y). It is the response
    to a numerical intervention, not a separated physical contribution (§10).
- **The tail is not small.** About half of the eligible items overshoot (s > 1). None moves the wrong way on OBS. The largest
  differences remain:
  - G4 − D320 reaches **2.90 b** on OBS, with 109 of 1,640 items above b (D80 − D320: 19.32 b, 505 items).
  - On the dense kinds, G4 − D320 reaches **10.16 b**, with 12,218 items above b (D80 − D320: 34.20 b, 65,329). The maximum is at
    depth row 8 in chunk 73 (0.251 d), the chunk where the refresh arms' sump pond dries out. The maxima and nearly all values above
    5 b are in chunk 73, but most dense items above b are later (G2 8,098 of 12,587; G4 8,680 of 12,218), and both OBS maxima are at
    0.29165 d. The tail persists after the dry-out. *[Corrected 2026-11-22 on Codex's landed review, finding 7.]*
  - G2 − D160: 2.61 b on OBS (109 above b); 12.17 b on the dense kinds (12,587 above b).
- **The restart effects are small relative to the budgets.** R2 and R4 read ρ between 0.9998 and 1.0000 in every population. Their
  largest difference from G1 is 0.011 b on OBS and 0.034 b on the dense kinds. So the host's restart split alone moves the result very
  little; the refresh drain moves it. *[Corrected 2026-11-22 on Codex's landed review, finding 7.]*
- **The pieces' books close.** I0 passes (G1 equals D80 bit for bit). Every meter replays exactly, and every per-piece check
  passes. The per-piece checks are upper bounds only (§4), and some registered per-piece exports and one registered report are missing
  (§12). *[Corrected 2026-11-22 on Codex's landed review, finding 3.]* In the refresh arms, M47's carry is nonzero but within tol_cap: the maximum per segment is 8.65e-08 m³ (G2) and 9.98e-08 m³
  (G4), against 1e-7 m³. The carry is zero at the end.
- **The cost:** G2's stage wall is 1.209 × G1's and G4's is 1.382 × G1's (P5's limits: 1.4 and 2.2).

## 1. What ran

| stage | when (2026-11-20) | outcome |
|---|---|---|
| B | to 12:05 | all pass: the package's tests 62 / 62 (none skipped); the network suite 1,375 passed, 2 skipped (native ParFlow host tests); the cases suite 207; the source frozen; the manifest (60 source and 611,465 comparator files, clean) |
| freeze | 12:07 | pass: the frozen populations reproduce RD-P |
| G1 | to 12:28 | 80 chunks, t_b reached, no flag, rung 0; at most 5 iterates, mean 3.375; 274 native runs; stage 1,157.3 s; child 1,237 s of 10,800 s |
| M2 G1 | 12:43 | 80 / 80; I1, I2, logs and norms pass; no no-solve use; 71 s |
| I0 | 13:00 | **pass** on every part |
| gate | 13:02 | I1(G1) **pass** |
| R2 | to 13:23 | 80 chunks (160 pieces), no flag; at most 5 iterates, mean 3.375; 557 native runs; stage 1,218.0 s; child 1,297 s of 14,400 s |
| M2 R2 | 13:43 | 160 / 160; all pass; no no-solve use; 102 s |
| G2 | to 14:08 | 80 chunks (160 pieces), no flag; at most 5 iterates, mean 3.862; 639 native runs; stage 1,399.1 s; child 1,478 s of 14,400 s |
| M2 G2 | 14:28 | 160 / 160; all pass; no no-solve use; 104 s |
| (check) | 14:30–19:10 | the read-only evidence check of G2 found the two reader errors; Arik's call "Post hoc reader" (§4, prereg §8-2) |
| R4 | to 19:41 | 80 chunks (320 pieces), no flag; at most 5 iterates, mean 3.362; 1,110 native runs; stage 1,305.5 s; child 1,382 s of 21,600 s |
| M2 R4 | 20:02 | 320 / 320; all pass; one no-solve use, valid (a 2.2e-19 d remainder step in chunk 73, piece 2; booked = replay); 132 s |
| G4 | to 20:31 | 80 chunks (320 pieces), no flag; at most 5 iterates, mean 4.112; 1,352 native runs; stage 1,599.6 s; child 1,678 s of 21,600 s |
| M2 G4 | 20:52 | 320 / 320; all pass; one no-solve use, valid (the same step as R4's, chunk 73, piece 2); 136 s |
| E (registered) | 20:54 | I2 G2 and G4 unread; R2 and R4 "large residual distance" |
| S (registered) | 20:55 | **"not read"**; P1 hit, P2 miss, P3 and P4 unscored, P5 hit, P6 hit |
| §8-2 | 21:11–21:46 | prereg `efe95da`; tests `dfe3da8` (they failed before the code); driver `037d7f5` |
| B2 | 21:54 | all pass: the package's tests 68 / 68 (none skipped); the shared run path unchanged since B; the manifest (60 source and 1,107,530 comparator files, now with this package's own archive) |
| E2 (post hoc) | 22:14 | I1 passes for all five arms; I2 G2 and G4 "small residual distance" in every population |
| S2 (post hoc) | 22:31 | **"read"**; P1–P6 all hit (post hoc) |

During G2, R4 and G4 I ran only file listings and wrote draft files, so those I4 walls are not loaded by other work.
The allowance was not limiting: each child's deadline was its arm's cap.

## 2. The build (before B)

Prereg §8-1 lists the build readings. The one error of mine: the host's m-piece commit `7b89f96` was tested against W4b-2u's U3 tests
only. U23 then failed; `02a0fdb` fixed it before B. No build reading changed a registered threshold, arm or reading.

## 3. I0 and the gate

- **I0 passes on every part:** G1 equals D80 bit for bit, and G1's M2 meter equals D80's M meter under §11-3's normalization (zero
  no-solve uses).
- **I1(G1) passes** (the gate, before the controls and the treatments).

## 4. I1, the gates (registered and post hoc)

**Registered (E, S):** I1 passes for G1, R2 and R4. It fails for G2 and G4, on the Z item only. Every other D4 item passes on every
arm: t_b reached, no stop, no flag, the stream, strict M43, V, M47's books and the piece checks.

My read-only evidence check of G2 (after M2 G2, before R4) found two registration errors:

1. **A5's meter identity is not carry-aware.** W4b-2v's A5 compares the booked T (the delivered view) with the metered T (the captured
   meter, through `cap_src`). Their difference is M47's pending carry c. In G2, T_booked − T_metered = −c on every row at every
   endpoint, to 2e-17 m³. A5 fails at the four storm endpoints (3.9e-12 to 7.1e-08 m³, against 1e-12 m³). G2 is then "incomplete
   (meters)" and every P item is unread, so I2 is unread. In the refresh mode the capture depends on the iterate, so M47 converges to
   within tol_cap and not exactly. In every W4b-2d arm and in G1, R2 and R4 the carry is exactly 0, so A5 held there. In R2 and G2
   (the arms I checked), the booked capture equals the applied sink in every chunk (|cap + src_R| ≤ 1e-12 m³).
2. **Z4's coarse drain-law clause cannot hold in the refresh mode.** W4b-2l's Z4 requires the chunk's capture to equal the sump pond at
   the chunk's start. In the refresh mode each later piece drains water that arrived during the earlier pieces, by design (G2: 0.000294
   m³). The refresh mode's own law is I1's per-piece law, and it passes.

Arik chose "Post hoc reader". R4, G4, their meters, E and S then ran unchanged. §8-2 was written after S; its tests failed before the
code and pass after it.

**Post hoc (E2, S2):** A5′ adds the archived carry to the identity, and Z4′ removes only the coarse clause for the refresh arms. I1
passes for all five arms. The code also applied Z4′ to G1, whose mode is labelled "refresh" with one piece; §8-2 keeps G1 on the
registered Z4. G1 passes the registered Z4, so no reading changes. *[Corrected 2026-11-22 on Codex's landed review, finding 2.]*


| arm | A5′ max identity (m³) | carry max per segment (m³) | boundaries with a carry | the carry summed over segments (m³) |
|---|---|---|---|---|
| G1 | 3.1e-17 | 0 | 0 / 81 | 0 |
| R2 | 2.1e-17 | 0 | 0 / 81 | 0 |
| G2 | 2.8e-17 | 8.65e-08 | 48 / 81 | −1.08e-06 to +1.33e-06 |
| R4 | 2.1e-17 | 0 | 0 / 81 | 0 |
| G4 | 3.1e-17 | 9.98e-08 | 59 / 81 | −1.43e-06 to +1.54e-06 |

G4's largest carry is 99.8 % of tol_cap. M47's books item (registered, in D4) passes on both refresh arms.

**The pieces (I1, registered, every pieced arm passes):**
- In the refresh arms, the drain is active in 62 of 80 chunks. The last piece drains more than the first in 57 (G2) and 59 (G4) of
  them. No piece spills, and the policy scale is 1.0 everywhere.
- The restart arms hold the coarse drain rate in every piece. Their records leave the later pieces' starting ponds null (R2 80 of
  160, R4 240 of 320): the restart mode does not read them. *[Corrected 2026-11-22 on Codex's landed review, finding 8.]*
- The per-piece checks are upper bounds. They do not establish the drain law: Codex's memory-only counterexample with every G2 drain set
  to zero (and the tops adjusted) passes them, and so does a record with its cells deleted. So they do not fully replace Z4's coarse
  clause. The law held on the archive by Codex's arithmetic: in all 960 retained pieces the drain is W_start / d_i exactly (no cap
  binds), and the drains agree with the metered sinks within 2.17e-19 m³. *[Corrected 2026-11-22 on Codex's landed review, finding 3.]*
- `dry_out` per piece: G1 at chunk 74 (as D80); G2 and G4 at chunk 73, piece 1; R2 at chunk 74, pieces 0–1; R4 at chunk 74,
  pieces 0–3. The refresh arms' sump pond dries one chunk earlier.

## 5. I2, the pond-wait share

**Registered (E):** unread for G2 and G4 (I1). R2 and R4 read "large residual distance" (ρ 0.9998–1.0000).

**Post hoc (E2):** ρ is the median over the frozen eligible items of |G − Y| / |D80 − Y|, with Y = D160 for G2 and R2, and Y = D320
for G4 and R4.

| arm (Y) | OBS | V_F rows | V_F totals | depth rows | depth means |
|---|---|---|---|---|---|
| G2 (D160) | 0.0052 (413) | 0.0138 (23,760) | 0.0127 (1,256) | 0.0150 (26,381) | 0.0138 (1,375) |
| G4 (D320) | 0.0038 (505) | 0.0118 (29,857) | 0.0097 (1,535) | 0.0123 (32,224) | 0.0108 (1,713) |
| R2 (D160) | 1.0000 (413) | 0.9998 | 0.9998 | 0.9998 | 0.9998 |
| R4 (D320) | 1.0000 (505) | 1.0000 | 1.0000 | 1.0000 | 1.0000 |

The counts in parentheses are the eligible items (|D80 − Y| > b). Every G cell reads "small residual distance" (ρ ≤ 1/3). Every R cell
reads "large residual distance" (ρ ≥ 2/3).

**The signed progress s = (D80 − G) / (D80 − Y), OBS:**
- G2: the quantiles 0.1 / 0.25 / 0.5 / 0.75 / 0.9 are 0.986 / 0.993 / 1.000 / 1.004 / 1.012. 54 % overshoot (s > 1); none moves the
  wrong way.
- G4: 0.992 / 0.996 / 1.001 / 1.003 / **2.128**. 51 % overshoot; none moves the wrong way. The top decile of G4's items passes D320 by
  more than D80's own distance from it.
- On V_F rows and depth rows (the dense kinds I read for this), 70–74 % overshoot and 0.5–1.5 % move the wrong way.

**The maxima over the full populations (|d| / b, and the count above b):**

| comparison | OBS max | OBS > b | dense max | dense > b |
|---|---|---|---|---|
| D80 − D160 | 12.78 | 413 | 23.35 | 52,772 |
| G2 − D160 | 2.61 | 109 | 12.17 | 12,587 |
| D80 − D320 | 19.32 | 505 | 34.20 | 65,329 |
| G4 − D320 | 2.90 | 109 | 10.16 | 12,218 |

The dense maxima of G2 − D160 and G4 − D320 are at depth row 8 in chunk 73 (0.251–0.252 d), the chunk in which the refresh arms'
pond dries out (§4). The maxima and nearly all values above 5 b are in chunk 73. But most dense items above b come after it (G2 8,098
of 12,587; G4 8,680 of 12,218), and both OBS maxima are at 0.29165 d. So the largest differences are at the dry-out, and the tail
continues after it. *[Corrected 2026-11-22 on Codex's landed review, finding 7.]*

## 6. Reported: I3, I4, P6, Z9 and the pathway

- **I3, the distance to Q (OBS max / count above b; dense max):** G2 − Q 3.32 b / 111 (12.20 b); G4 − Q 6.57 b / 371 (18.27 b);
  D80 − Q 12.81 b / 403 (23.58 b); H − Q 12.81 b / 496 (23.69 b). G2 is nearer Q than G4 is. G4 − Q (6.57 b) is near W4b-2d's
  D320 − Q (6.52 b). Q is a fixed cross-method comparator, not a converged reference.
- **I4, the cost:** stage walls of 1,157.3 s (G1), 1,399.1 s (G2, 1.209 ×) and 1,599.6 s (G4, 1.382 ×), measured alone on AC. The
  restart controls: R2 1,218.0 s and R4 1,305.5 s. The mean iterates per chunk increase from 3.375 (G1) to 3.862 (G2) and 4.112 (G4).
- **P6, the restart effects (|R − G1| / b, max):** R2 0.0063 (OBS) and 0.0083 (dense); R4 0.0108 and 0.0340. No item is above b.
- **Z9 (reported, not a gate):** it passes on G1, R2 and R4. On G2 and G4, its P family fails by 1.016e-06 m³ and 8.023e-07 m³. These
  values equal the carry summed over the segments at the 0.208 d boundary. So Z9 is another reader that does not account for the carry.
  §8-2 did not correct it. Its other families pass on both arms.
- **The capture totals:** G1 305.794 L, R2 305.793 L, R4 305.792 L, G2 306.536 L and G4 306.914 L. Captured equals delivered in
  every arm (to 6e-14 L).
- **The pathway report (W4b-2p's reader through the views; litres; cumulative net partitions, not the fate of the same water):**

  | boundary | G4 − R4: delivered | exchange | outlet | storage | G2 − R2: delivered | exchange | outlet | storage |
  |---|---|---|---|---|---|---|---|---|
  | 14 | +0.90 | +0.90 | 0 | 0 | +0.60 | +0.60 | 0 | 0 |
  | 24 | +1.18 | +1.18 | 0 | 0 | +0.79 | +0.79 | 0 | 0 |
  | 36 | +1.43 | +1.00 | 0 | +0.43 | +0.94 | +0.67 | 0 | +0.28 |
  | 48 | +5.35 | +2.32 | 0 | +3.03 | +3.54 | +1.53 | 0 | +2.01 |
  | 60 | +7.76 | +2.98 | +4.31 | +0.47 | +5.16 | +1.98 | +2.86 | +0.32 |
  | 73 | +8.54 | +2.78 | +5.41 | +0.36 | +5.68 | +1.84 | +3.61 | +0.24 |
  | 80 | +1.12 | +0.46 | +0.99 | −0.32 | +0.74 | +0.27 | +0.70 | −0.23 |

  - Through the first wetting (boundaries 14–24), the extra delivery of the refresh arms all goes to the exchange, as in W4b-2d's
    D80 − C0.
  - During the storm the refresh arms capture earlier. By boundary 73, G4 has delivered 8.54 L more than R4. The restart arm catches up
    later. Over the run, G4 captures 1.12 L more than R4 and G2 0.74 L more than R2.
  - The pending difference is at most 0.0015 L (G4 − R4) and 0.0013 L (G2 − R2) at the named boundaries. *[Corrected 2026-11-22 on Codex's landed review, finding 8.]*
  - R4 − G1's delivery differs by at most 0.002 L at every boundary. Its exchange and storage differ by up to 0.0040 L and 0.0039 L
    (boundary 45). *[Corrected 2026-11-22 on Codex's landed review, finding 8.]*

## 7. The decision

- **Registered (S): "not read"** (I1 fails for G2 and G4).
- **Post hoc (S2, §8-2): "read".** G4: "small residual distance" for OBS and for every dense kind. G2: the same. In §3's words: the
  pond wait carries most of M47's coarse-interval difference, on the median. The tail of §5 stays.

## 8. The predictions

| | prediction | registered (S) | post hoc (S2) |
|---|---|---|---|
| P1 | I0 holds | hit | hit |
| P2 | I1 passes and no chunk is flagged, on all five arms (§11-5) | **miss** (I1 fails for G2 and G4) | hit |
| P3 | G4's OBS ρ ≤ 1/3 | unscored | hit (0.0038) |
| P4 | G2's OBS ρ ≤ 1/3 | unscored | hit (0.0052) |
| P5 | G2's wall ≤ 1.4 × G1's and G4's ≤ 2.2 × | hit (1.209, 1.382) | hit |
| P6 | the restart effects (§11-5) | hit | hit |

P2's registered miss is my registration error, not a physics result. The iterates are reported apart: at most 5 per chunk on every
arm. *[Corrected 2026-11-22 on Codex's landed review, finding 8.]*

## 9. Deviations and my errors

1. **My error (build):** the host commit `7b89f96` was tested against U3 only; U23 failed; fixed in `02a0fdb` before B (§8-1).
2. **My registration error:** I1 carried W4b-2v's A5 identity to the refresh arms, which have a nonzero M47 carry. A5 assumes a carry of
   exactly 0 (§4, item 1).
3. **My registration error:** I1 carried W4b-2l's Z4 coarse clause to the refresh arms, whose drain law replaces it by design (§4, item
   2). I wrote in prereg §3 that I1 carries "W4b-2f's Z gates on the three views" without checking each gate against the refresh law.
4. **Not corrected:** Z9's P family is also not carry-aware (§6). It is reported only, so it does not change a reading.
5. Every launch was on AC; `pmset -g batt` was read before each; no record was rewritten; no commit was made between B and S. That no
   closure file changed during B, a run or a meter is my report; the endpoint hashes support it but cannot prove it. *[Added 2026-11-22 on Codex's landed review, finding 9.]*
6. **My binding gaps.** The manifests do not bind 85 files that the readers open: the 80 H32' decks that the deck gates read (their
   hashes match the bound W4b-2u B records, but `manifest_verify` does not check nested hashes), and five files opened through
   configuration helpers (W4b-2n's `D_rc_fo` coupled archive, iterates, checkpoint `c0019.npz` and run record; `W4b2w_A_fo.json`),
   with no hash evidence. S2 reads E2 without recording E2's digest. All 1,107,530 files that B2 lists still match. A passing
   manifest check therefore says less than full input coverage. *[Added 2026-11-22 on Codex's landed review, finding 1.]*
7. **My omissions in the M49 exports and reports.** §10-3 promised each piece's numeric cap and read-back in the record; neither is
   exported. §10-5 registered a per-cell, per-step balance report (the sink against the infiltration out of the pond); I did not
   produce it. *[Added 2026-11-22 on Codex's landed review, finding 3.]*
8. **My contract gaps (no effect on these runs).** At m = 1 the coupler refuses every tagged checkpoint, where §11-4 accepts tags
   equal to the run's; an explicit null tag is read as no tag. The ladder converts `drain_pieces` with `int()` before the Coupler's
   validator sees it (2.5 becomes 2). *[Added 2026-11-22 on Codex's landed review, finding 4.]*
9. **My test gaps.** B and B2 freeze the three package test files but not the six test-helper files that they import. Test C1
   compares the current code with the option omitted against the option set to 1, not against pre-M49 goldens or checkpoint
   contents; the actual identity evidence is I0, which Codex recomputed (all nine parts pass). *[Added 2026-11-22 on Codex's landed review, finding 5.]*

## 10. What this does not establish

- That the refresh drain is the right physics: it is a numerical scheme for the same drain law (prereg §9).
- A separated physical contribution: I2 is the response of a numerical intervention, read as a residual distance (§10-2, §10-6).
- An attribution of the remainder. The residual distance of G from D160 or D320 is about 1 % on the median, but it includes every
  remaining difference between the coarse refresh scheme and the finer M47 arm, not only the exchange's coupling interval. *[Corrected 2026-11-22 on Codex's landed review, finding 7.]*
- That the coupling interval of the exchange is adequate: the tail (§5) is up to 2.90 b on OBS and 12.17 b on the dense kinds.
- That D160 or D320 is converged: they are M47 arms at finer coupling intervals, not references. Q is a fixed cross-method comparator.
- Anything about other storms, soils or geometries.
- The post hoc rows rest on readers chosen after G2 was seen. The A5′ correction is exact on the archive (to 3e-17 m³). It still is
  post hoc.

## 11. Next

Arik's call. Possible next steps, none registered:
- The remaining tail: a bounded localization on the archives. Its maxima are at the chunk-73 dry-out (depth row 8), but most items
  above b come later (§5).
- M49 refresh as the default for coarse coupled runs, to be decided with its cost (1.2–1.4 ×) against M47 at finer intervals.

**The carry-forward list for any later package with M49** (from §9 and §12):
- Every reader that compares the delivered view with the captured view is carry-aware before the runs: A5 (done post hoc here) and
  Z9's P family (not corrected).
- §10-5's per-cell, per-step balance report (the sink against the infiltration out of the pond), produced and read.
- The piece checks as now fixed (the law, the cells, the exported cap and read-back), with the realized sink linked to the drains
  through the piece meter (Codex's RD-PIECE: within 2.17e-19 m³ here).
- A pre-M49 golden regression for one piece, with the checkpoint contents.
- The binding traces every file that the readers open (here 85 were outside the manifests), binds the test helpers, and records the
  digest of every stage record that a later stage reads.

## 12. Codex's landed review, integrated (2026-11-22)

**The review:** `validation/sanity/W4b-2g_landed_critical_review__2026-11-22.md` (untracked; sha256 9a58c345...). **Verdict:** "Accept
with corrections". It reproduces the archived numbers. It keeps the registered "not read" and the post hoc "read" apart. It confirms
§8-2's carry diagnosis (A5′ is exact to 3.1e-17 m³, with no hidden discrepancy), the ten I2 medians (exactly), I0 (all nine parts,
recomputed), I3, I4, P6, the pathway table (to 1.2e-13 L) and the registered order. It finds no error that changes a reading.

| finding | class | action |
|---|---|---|
| 1 [P2] 85 reader inputs outside both manifests (80 H32' decks, 5 configuration files); S2 reads E2 without its digest | binding | §9 item 6; the carry-forward list (§11) |
| 2 [P2] Z4′ also applied to G1 (mode "refresh", one piece) | scientific reading | §4 noted (no reading changes: G1 passes Z4); fixed: `post_mode` (`92eb0eb`; test G25 `bf20272`) |
| 3 [P2] the piece audit incomplete: no exported cap or read-back, no §10-5 balance report; the piece checks are upper bounds (zeroed drains pass) | method | §0, §4, §9 item 7; the coupler exports the cap and each refresh piece's read-back (`d060468`; test C14 `62ddc64`); the piece checks establish the law (`92eb0eb`; tests G26, G26b); the balance report is carried forward |
| 4 [P2] the checkpoint table at one piece and explicit nulls; the ladder's `int()` before validation | method | §9 item 8; fixed (`d060468`; tests C13, C15 `62ddc64`) |
| 5 [P2] the source closure omits the test helpers; C1 is not a pre-M49 regression | tests | §9 item 9; `source_files` binds the helpers (`92eb0eb`; test G27); the golden regression is carried forward |
| 6 [P3] the carry diagnosis confirmed | scientific reading | none |
| 7 [P2] "the exchange interval carries about 1 %" not identified; the dry-out localization; "change nothing" | scientific reading | §0, §5, §10 corrected |
| 8 [P3] the pending bound, R4 − G1's components, the restart "drain sums", P2's wording | record | §4, §6, §8 corrected |
| 9 [P3] the E, S, E2 and S2 records hold no power evidence; the absence of transient edits is a report | conduct | the header and §9 item 5 corrected |

**My error during the integration:** my first G26 test defined a helper `_piece_rows` that replaced the module's own helper of the
same name, so G4 and G5 built wrong rows and failed. I renamed it (`fd34423`) before the driver code. On the old driver, G25–G27 fail
and G4 and G5 pass.

**The tests after the fixes:** `test_w4b2g_coupler.py`, `test_w4b2g_host.py` and `test_w4b2d_coupler.py` 91 passed; `test_w4b2g.py` 40
passed. The full suites: the cases suite 207 passed; I stopped the network suite at about 40 % (608 passed, none failed) because it
ran on battery (below). On Arik's "Wait for AC", the full network suite ran again on AC (15:39–18:10, the launch gated on the
`pmset` line): 1,458 passed, 0 failed, 2 strict xfails (the 2 that B counts as skipped). That is B's 62 package tests and 1,375 network
tests plus the 21 new ones.

**My conduct error during the integration.** From 13:22 on 2026-11-22 the machine was on battery. After that I launched the Codex
review (13:28; its `pmset` line read battery, and I did not stop), the coupler test runs (13:47–14:10, with no `pmset` read) and the
full suites (14:12) on battery, with no logged deviation and no authorization from Arik. I saw it at 15:13 and stopped the network
suite. Power does not change these test results or the review's content. No native run, meter or registered reading was affected:
they ran on 2026-11-20 on AC. From now on, a launch is gated on the `pmset` line, not only preceded by it.

The registered row stays "not read", and the post hoc row stays "read".

**The integration is complete (2026-11-22).** Next: Arik's call on the next package (§11).

## 13. Closed (2026-11-22)

Arik chose "Adopt G2, return to V4/V8".

- **The adopted coarse-run configuration:** G2's. That is M47 (the same-chunk delivery, `native_handoff="same"`) with M49 in the refresh
  mode at two pieces (`drain_pieces=2`, `drain_mode="refresh"`, `host_restart_split=2`), at C_id's 80 coupled chunks with D80's other
  settings. Its cost is 1.21 × G1's stage wall.
- **Its known limits, carried with it:**
  - On the median, it is within 0.5 % of D80's distance from D160.
  - The tail is up to 2.61 b on OBS and 12.17 b on the dense kinds against D160. It is largest at the chunk-73 dry-out and continues
    after it.
  - D160 is an M47 arm at a finer interval, not a converged reference.
  - Q is a fixed cross-method comparator.
  - The registered row of this package is "not read"; the adoption rests on the post hoc row (§8-2).
- **Built into the next driver:** the carry-forward list of §11.
- **Next:** the approved climb (plan §12, 2026-10-02) resumes. Its loam physics registration is already done (W4b-1f, 2026-10-03).
  What remains is V4 and V8 and, in parallel, the sparse-mode closure and W5's quarter-acre dense-vs-sparse comparison. Their
  registration comes first, as for every package. *[Corrected 2026-11-22: I first wrote "loam physics, then V4 and V8, then the
  sparse-vs-dense comparison", which misstates the approved order.]*
- **The adopted configuration does not transfer directly.** It exists for the FO window only (K_fo's 80 forced chunks to 0.375 d,
  loam, a dry start). V4 (the RC drywell boxes, clay and loam, dry and wet starts, 0.9–1.5 d) and V8 (the clay pad, 1.1 d) need
  their own schedules under its rules. The drivers of W4b-2 and W5-i also conflict with it: M47 refuses on_limit "halve";
  `final_checkpoint` refuses `top_cells`; M47 refuses the sparse `supply`. The open conditions from W4b-2n and W4b-2q stand: the
  3 m hosts' books, convergence on dry loam, a qualified reference, and book tolerances set against the decision metric.

