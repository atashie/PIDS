# W4b-2l record — the localization of the coupling-led change at C′, from the W4b-2u archive

**Date:** 2026-11-13. **Prereg:** `docs/plans/2026-11-13-W4b-2l-localization-prereg.md` (registered `2a3ec45`; amended before the build
on Codex's prereg review, §12, `47a3866`; deviations §11-1 `d4ef5fb` and §11-2 `3f3eae7`). **Build:** tests `da80661`, driver `6cd448f`;
the §11-2 fix: tests `3f3eae7`, code `845fe5b`. **Archive:** `~/parflow-runs/w4b2l/` (attempt 2: `W4b2l_B2.json`, `W4b2l_G2.json`,
`W4b2l_Z2.json`, `W4b2l_L.json`, `W4b2l_summary.json`; attempt 1: `W4b2l_B.json`, `W4b2l_G.json`, `W4b2l_Z.json`,
`W4b2l_L_attempt1_refused.log`). Archive only: no ParFlow run.

Units: volumes in L, times in d. b_f = 2/9 L (a total) and b_r = 0.1/9 L (a row). Δ = X − Y. u = −Δ(water in transit + water waiting
in the sump pond) is the delivery timing; c = Δ(captured + waiting) is the arrival amount; D = u + c is the supply to the network; e = −ΔEx
and o = −ΔOut are the losses; ΔV = u + c + e + o (prereg §2, §12-1, §12-4).

## 0. The reading

**Registered (§5, §12-10): "mixed"; the package is complete; no method-directed step.** **[Corrected 2026-11-13, §13.2 item 1]**
- On L_HC = H − C, all 49 storm boundaries above the floor are **supply timing-led**: the delivery timing u carries the supply difference,
  and the arrival difference c is small beside it. But only **31 of the 49** are also storage-consistent (the network-storage difference ΔV
  has the supply's sign and is at least b_f). The rule needs 2/3 of 49, that is 33. So the row is "mixed", not "delivery timing".
- The named peaks pass: at boundaries 44 and 48, the total and row 18 are timing-led and storage-consistent.
- The package is complete: every comparison, window, fine and half boundary, the OBS mapping and the events are read, and every Z gate
  passes on all six arms. **[Corrected 2026-11-13, §13.2 item 1]**
- Eligibility: "no method-directed step", because the reading is "mixed".
- Predictions: P1, P2, P4, P6, P7 and P8 hit; **P3 and P5 miss** (§9).

**What the books show (a description of the archived terms, not a registered label):** the supply difference is delivery timing at
every read storm boundary. Where it goes depends on the network's state. During the first wetting (boundaries 14–31), the network passes
the earlier water on to the host soil through the exchange, and ΔV stays below b_f. While the network fills (34–49), ΔV grows to 3.9 L.
After the outlet starts (from 50), the outlet carries more and more of it. **[Corrected 2026-11-13, §13.2 item 7]** At the two boundaries after K_fo's halved chunks (64 and 70),
ΔV reverses sign. **[Corrected 2026-11-13, §13.2 item 6]** These are the places where W4b-2u's dense ratios reversed.

## 1. Conduct

| stage | record | time (2026-11-13, on AC, under caffeinate) | result |
|---|---|---|---|
| §11-1 scratch check | none (flags printed only) | before B | Z passes on all six arms; pairs pass; 80 half boundaries; depth 5.7e-14 mm; lists match |
| B (attempt 1) | `W4b2l_B.json` | 12:03–12:05 | 79 tests pass; manifest clean; 58 source files, 14,489 inputs |
| G (attempt 1) | `W4b2l_G.json` | 12:05–12:06 | pass |
| Z (attempt 1) | `W4b2l_Z.json` | 12:06 | all six arms pass |
| L (attempt 1) | `W4b2l_L_attempt1_refused.log` | 12:06 | **refused**: `/usr/share/zoneinfo/UTC` not bound at G (§11-2) |
| B2 | `W4b2l_B2.json` | 13:31–13:33 | 82 tests pass (47 + 35); manifest clean; HEAD `845fe5b` |
| G2 | `W4b2l_G2.json` | 13:33–13:34 (57 s) | pass |
| Z2 | `W4b2l_Z2.json` | 13:34 | all six arms pass Z0–Z3, Z4 and Z5 |
| L | `W4b2l_L.json` | 13:34 (10 s) | every comparison read; half boundaries, OBS mapping, depth read |
| S | `W4b2l_summary.json` | 13:34 | "mixed"; complete; reconciled |

- **§11-1:** before B, I ran the real reader paths that the toy archive cannot exercise, and printed flags only. No comparison term,
  label or decision was computed. **[Corrected 2026-11-13, §13.2 item 8]**
- **§11-2, my implementation defect:** L refused because my read registry bound every file that any library opened. Importing
  `parflow.tools.io` makes `dateutil` open the system timezone file, and B's dry read had only noted R_h's pfb files, not read them. L
  wrote nothing, and no term or label was seen. On Arik's call ("Fix, rerun as attempt 2"), the registry binds only files under the
  archive root (§12-9's archive inputs), B's dry read reads the pfb files, and a refused stage leaves an attempt record. The tests came
  first (T21–T23). Attempt 2 wrote new records. The first attempt's records stay; no later stage read them.
- No closure file was edited while a B stage ran, and there was no commit between B2 and S. **[Corrected 2026-11-13, §13.2 item 9]**

## 2. The gates

**B2:** 82 tests pass (W4b-2l 47, W4b-2u 35); the source closure is clean (58 files); 14,489 read inputs are frozen. **[Corrected 2026-11-13, §13.2 item 2]**

**G2 (§12-9):**
- The supplement's sha256 equals the frozen `19ebf8ae…`, its decision is complete, every eligibility record is current, and no audit is
  open. W4b-2u's B5 passed.
- The 14,489 inputs are unchanged since B2, and none is a symbolic link. 32 match the supplement's producer inventory, 14,179 lie in the
  six arm directories whose digests match, and 277 match B5's manifest.
- One input is bound at G only: the supplement itself, which holds no hash of itself. §12-9's frozen sha256 binds it. **[Corrected 2026-11-13, §13.2 item 2]**

**Z2 (largest errors, m³; every tolerance holds):**

| arm | chunks | Z1 per chunk / cumulative | Z2 | Z3 exchange / pond | Z3′ storage / counters | Z4 capture − W / Sh |
|---|---|---|---|---|---|---|
| C_id | 80 | 4.5e-14 / 1.0e-13 | 5.2e-18 | 2.0e-16 / 6.5e-19 | 6.7e-16 / 0 | 1.1e-19 / 5.6e-17 |
| H | 160 | 2.9e-14 / 7.3e-14 | 1.7e-18 | 1.1e-16 / 2.2e-19 | 6.7e-16 / 0 | 5.4e-20 / 5.6e-17 |
| R_h | 80 | 4.5e-14 / 1.0e-13 | 3.5e-18 | 1.8e-16 / 5.4e-20 | 6.7e-16 / 1.4e-16 | 1.1e-19 / 1.1e-16 |
| Q | 320 | 2.6e-14 / 6.6e-14 | 1.3e-18 | 6.1e-17 / 1.6e-19 | 4.4e-16 / 0 | 2.7e-20 / 8.3e-17 |
| Q_K | 320 | 2.6e-14 / 3.4e-14 | 1.3e-18 | 3.9e-17 / 0 | 6.7e-16 / 0 | 2.7e-20 / 1.1e-16 |
| Q_T | 320 | 2.6e-14 / 6.7e-14 | 8.7e-19 | 6.9e-17 / 5.4e-20 | 1.3e-15 / 0 | 2.7e-20 / 8.3e-17 |

- R_h's aggregated rows equal the sums of their pieces exactly.
- Every retained iterate has scale index 0 and no binding cap, so each chunk's capture is the sump pond at its start (Z4).
- Spill, return and a full network are absent everywhere (Z5).
- The pairs agree: rain within 9.8e-15 m³ and the parent times within 1.3e-15 d.
- The recomposition Z6 holds on every comparison: ΔV within 6.0e-14 m³, c within 1.1e-14 m³ and the rows within 3.6e-14 m³.

## 3. L_HC = H − C at the parent boundaries

| boundary | u (wait / transit) | c | ΔV | e | o | supply | storage |
|---|---|---|---|---|---|---|---|
| 0–13 | 0 | 0 | 0 | 0 | 0 | below the floor | below the floor |
| 14 | 0.60 (0.60 / 0.01) | 0.000 | 0.00 | −0.61 | 0 | timing-led | below the floor |
| 24 | 1.53 (0.77 / 0.76) | 0.012 | 0.00 | −1.55 | 0 | timing-led | below the floor |
| 31 | 1.62 (0.81 / 0.81) | 0.023 | 0.11 | −1.53 | 0 | timing-led | below the floor |
| 40 | 3.32 (1.88 / 1.45) | 0.123 | 2.04 | −1.40 | 0 | timing-led | timing-carried |
| 44 | 5.11 (2.68 / 2.43) | 0.205 | 3.35 | −1.96 | 0 | timing-led | timing-carried |
| 48 | 6.28 (3.24 / 3.04) | 0.409 | 3.84 | −2.85 | 0 | timing-led | mixed |
| 49 | 6.53 (3.36 / 3.17) | 0.489 | 3.92 | −3.10 | 0 | timing-led | mixed |
| 52 | 7.27 (3.73 / 3.54) | 0.806 | 2.31 | −3.67 | −2.10 | timing-led | mixed |
| 60 | 8.81 (4.45 / 4.36) | 1.300 | 0.72 | −3.96 | −5.44 | timing-led | mixed |
| 63 | 9.19 (2.32 / 6.87) | 1.381 | 0.59 | −3.96 | −6.02 | timing-led | mixed |
| 64 | 4.76 (4.81 / −0.05) | 1.311 | **−2.62** | −3.71 | −4.98 | timing-led | mixed (not consistent) |
| 70 | 4.99 (5.03 / −0.04) | 1.356 | **−2.78** | −3.57 | −5.55 | timing-led | mixed (not consistent) |
| 72 | 9.76 (4.86 / 4.90) | 1.393 | 0.91 | −3.64 | −6.60 | timing-led | mixed |
| 74 | 9.86 (0.44 / 9.43) | 1.453 | 0.51 | −3.70 | −7.11 | timing-led | mixed |
| 75 | 0.44 (0 / 0.44) | 1.453 | −4.04 | −2.01 | −3.91 | arrival-led | mixed |
| 80 | 0 | 1.453 | −1.29 | +1.17 | −3.91 | arrival-led | mixed |

- **The supply:** 49 of 49 read storm boundaries are timing-led (13 are below the floor, all before the first capture at boundary 13).
  The two parts of u are close to equal: the sump-pond wait carries at least 1/3 of u at every read boundary (P8). **[Corrected 2026-11-13, §13.2 item 7]** c grows to 1.45 L and
  stays after the rain-off. Where it is read (20 storm boundaries, |c| ≥ b_f), its source is host-soil-led.
- **The storage over S (62 boundaries):** 31 below the floor, 23 mixed, 8 timing-carried. The 18 read boundaries that are not
  storage-consistent are exactly 14–31: there ΔV < b_f, because the exchange takes the timing water.
- **The halved chunks (outside S, in the windows):** at boundaries 64 and 70, the two arms hold about the same water in transit (at 64:
  H 4.74 L, C 4.69 L), because C's previous chunks 62 and 68 were halved and captured a half chunk's pond. **[Corrected 2026-11-13, §13.2 item 6]** So u falls to about half. C's
  network holds 2.6–2.8 L more there (ΔV −2.62 and −2.78 L), so ΔV has the other sign.
- **The named peaks (§12-10):** at 44 and 48, the total is timing-led and storage-consistent; row 18 is timing-led and storage-consistent
  (its storage label is "mixed").

## 4. The windows and the increments (L_HC; §12-2)

| window | δu | δc | δΔV | δe | δo | supply | storage | ΔV extremum (boundary) |
|---|---|---|---|---|---|---|---|---|
| W_32 (32–33) | 0.01 | 0.00 | 0.06 | 0.05 | 0 | below the floor | below the floor | 0.24 (33) |
| W_A (62–65) | 0.48 | −0.08 | 1.19 | 0.30 | 0.49 | timing-led | mixed | 2.62 (64) |
| W_B (68–71) | 0.40 | −0.09 | 1.19 | 0.31 | 0.58 | timing-led | mixed | 2.78 (70) |
| W_C (73–76) | −9.77 | 0.03 | −4.04 | 2.74 | 2.96 | timing-led | mixed | 4.04 (75) |

- In W_A and W_B the endpoint increments stay timing-led. The reversal is inside the window, at 64 and 70 (its extremum), not in the
  endpoint increment. In W_C the waiting water is delivered (δu −9.77 L).
- On S, the parent-interval increments are 38 below the floor, 21 timing-led and 3 supply flat (flat share 0.694): the timing offset is
  a persistent inventory difference, and it grows with the arrival rate.

## 5. The other comparisons

- **L_HR = H − R_h:** the same as L_HC within the R_h − C difference: 49 of 49 timing-led, 31 consistent, the same storage counts.
- **L_RC = R_h − C (the control):** every term is below 0.0035 L at every parent boundary **[Corrected 2026-11-13, §13.2 item 3]**: ΔV 0.0032, Pend 0.0022, W 0.0022, Cap 0.0015,
  Ex 0.0035, Out 0.0003 L.
- **L_QH = Q − H:** 49 of 49 timing-led, 29 consistent, so "mixed" on the same rule. At boundary 60 the outlet difference is 2.85 L, with
  a timing-led supply. At boundary 74, row 8 is routing-led and storage-consistent, and the total is "mixed". Its windows: W_A supply
  flat, W_B below the floor, W_C timing-led.
- **L_QC = Q − C:** 49 of 49 timing-led, 31 consistent.
- **L_KQ and L_TQ** (reported): every parent-interval increment on S is flat. The inner refinement and the tolerance at Q do not move
  the supply above the floor.

## 6. The half boundaries (L_HR; states only, §12-6)

All 80 halves are read. Piece 0's removal equals α · Pend(p+1) within 1.7e-18 m³. The M43 sample sits up to 0.5 µd from the piece
boundary (the odd parents). At 45 of the 58 storm parents, R_h holds more water on its way than H by more than b_f **[Corrected 2026-11-13, §13.2 item 5]** (median 1.62 L,
largest 9.40 L; P7). The other 13 are parents 1–13, before the first capture. **[Corrected 2026-11-13, §13.2 item 5]** L_HR at the halves is a comparison in its own right and not a stand-in for L_HC there.

## 7. The OBS mapping (§12-8)

The recomputed exceedance lists equal the supplement's summaries for S_HC and S_QH. The depth relation holds on 960 values within
5.7e-14 mm, so the depth items take their volume rows' labels.

| | S_HC | S_QH |
|---|---|---|
| OBS exceedances | 618 | 496 |
| mapped (V_F and depth) | 240 | 194 |
| supply labels of the mapped items | routing-led 108, timing-led 80, mixed 46, arrival-led 6 | supply flat 98, timing-led 73, mixed 11, arrival-led 6, routing-led 6 |
| storage-consistent | 227 | 129 |
| unmapped | P 156, (iii) out 100, (iii) net 100, X_c 7, (iv) 10, (ii) out 5 | P 103, (iii) out 92, (iii) net 96, X_c 5, (iv) 6 |

- Most mapped row items are routing-led: a downstream row receives the earlier water through the links. **[Corrected 2026-11-13, §13.2 item 4]**
- The largest unmapped groups are P and the trench-wall class (iii). This package does not localize them.

## 8. The arrival source

c is host-soil-led at all 20 read storm boundaries. The windows read no case (|δc| < b_f in each). a_S is the host's storage balance
after the exchange; it is an exact rearrangement of the books, not a separate measurement of a soil process (§12-10).

## 9. The decision and the predictions

**The decision (`W4b2l_summary.json`):**
- reading "mixed" (49 read; timing-led 49; timing-led and consistent 31);
- completeness complete, nothing missing; **[Corrected 2026-11-13, §13.2 item 1]**
- qualifiers: L_QH "mixed"; the windows as §4; L_RC as §5; Z4 holds on all six arms;
- eligibility "no method-directed step".

The reconciliation with the records passes.

| prediction | clauses | result | novelty (§12-11) |
|---|---|---|---|
| P1 | Z0–Z6 on all arms; Z4's scale, cap and Sh | **hit** | a reproduction | **[Corrected 2026-11-13, §13.2 item 10]**
| P2 | L_RC terms < 0.02 L | **hit** (largest 0.0035 L) | a consistency forecast |
| P3 | 2/3 timing-led and consistent; 44; 48 | **miss** (31 of 49 = 0.63; both peaks hit) | new |
| P4 | 2/3 timing-led on L_QH; 60; row 8 at 74 (amended) | **hit** | new |
| P5 | W_A or W_B above the floor and not timing-led (amended) | **miss** (both timing-led) | new |
| P6 | host-soil-led ≥ 2/3 where read | **hit** (20 of 20 boundaries; windows unscored) | new |
| P7 | R_h more on its way at ≥ 2/3 of the halves | **hit** (45 of 58) | a consistency forecast | **[Corrected 2026-11-13, §13.2 item 5]**
| P8 | the sump-pond wait ≥ 1/3 of u at ≥ 2/3 of S_read | **hit** | a consistency forecast |

P3 missed because the network storage does not follow the timing supply during the first wetting. P5 missed because the reversals in
W_A and W_B lie inside the windows, at 64 and 70, while their endpoint increments stay timing-led.

## 10. What this does and does not establish

- **Established, in the accounting:** H − C's supply difference to the network is delivery timing (the water that waits in the sump
  pond and then in transit), at every read storm boundary, with the two waits about equal. The arrival difference is secondary (at most
  1.45 L) and host-soil-led. The restarts carry none of it (L_RC < 0.0035 L).
- **Not established:** that the timing carries the network-storage difference. **[Corrected 2026-11-13, §13.2 item 7]** That depends on the phase: the exchange takes the timing
  water during the first wetting, the storage holds it while the network fills, and the outlet passes it on afterwards. The registered
  rule needed both the supply and the storage, so the row is "mixed".
- **Not established either:** a mechanism for the reversals at 64 and 70 beyond the books. C's halved chunks shorten C's own wait there.
- The split of u is a split of inventory differences, not of waiting times. It does not show which method change would work.
- The interface classes (iii), P and X_c, where many OBS exceedances lie, are not localized here.

## 11. The next step (Arik's call)

§5's row "mixed" names two options:
- **(a)** a reading inside the chunks;
- **(b)** an end to the coupling-interval line.

The accounting adds two facts for that call. First, the supply side is unambiguous. Second, the storage path changes with the network's
state, and the largest unmapped exceedances are in the trench-wall exchange class (iii). Codex's landed review comes first.

## 12. My errors in this package

1. **§11-2:** my read registry bound every file that any library opened. L refused on the system timezone file. The cost was a second B,
   G and Z.
2. **Before the commit (F3):** my first draft took the capture as `q_hat` × dt. A check on C_id showed this was wrong.
3. **Before the build (§12-4):** my "+ ΔRet − ΔSp" extension had the wrong ownership and signs.
4. **Before the build (§12-7):** F5 called the supplement's sump pond "the whole domain's pond". The W4b-2u record had the same error.
5. **Before the build (§12-1, §12-9):** the first registration promoted a supply label into a storage-pathway decision, and G asked for
   a self-hash that does not exist.

## 13. Codex's landed review (2026-11-13), integrated

Codex reviewed the package at `7533209` (`validation/sanity/W4b-2l_critical_review__2026-11-13.md`, untracked): **"Accept with
corrections."** The central numerical result reproduces, "mixed" and "no method-directed step" are correct, and P3 and P5 are honest
misses. The review rejects three claims as recorded: a complete binding, a complete amended output contract, and complete stage-path
testing. No landed JSON is rewritten. The defects (§13.3) are the scope of the next step (§13.5), not fixed in this integration.

### 13.1 What the review confirms

- **The books and identities,** recomputed independently from all six arms and all 1,286 checkpoints, without W4b-2l's constructors:
  Z1–Z3′ within the same maxima (for example C_id's network 4.48e-14 m³ per chunk, 1.03e-13 m³ cumulative); Z4 (scale index 0, no
  binding cap, capture = W) and Z5 on every arm; Z6 within 6.04e-14 m³ (storage), 1.08e-14 m³ (arrival) and 3.62e-14 m³ (rows).
- **The L_HC table** of §3 at its displayed precision, and every parent term within about 1.1e-13 L.
- **The labels:** L_HC 49 read, 49 timing-led, 31 timing-led and storage-consistent; storage 31 below the floor, 23 mixed, 8
  timing-carried; the 18 inconsistent read boundaries are 14–31. L_HR 49/49/31, L_QH 49/49/29, L_QC 49/49/31. "Mixed" is correct: a
  passing peak cannot override the failed share.
- **The peaks:** row 18 at 44 and 48 (row ΔV 0.234 and 0.219 L, storage label "mixed"); L_QH's outlet at 60 (2.85 L); L_QH's row 8 at
  74 is routing-led and storage-consistent with a **negative** routed supply (row ΔV −0.209 L; the total ΔV −3.32 L).
- **The half boundaries:** all 80 reproduce within 3.6e-15 L; piece 0 within 1.7e-18 m³; the canonical M43 samples; the +0.5 µd offsets
  on parents 74–79; the host prefixes at the halves within 6.7e-16 m³.
- **The OBS mapping:** W4b-2u's own comparison path reproduces all six supplement summaries; the 240 and 194 mapped items, their keys,
  boundaries, budgets and labels match; the depth relation holds on 960 values within 5.684e-14 mm.
- **The binding as listed:** all 14,489 listed inputs rehash to their G2 values; the supplement has the frozen sha256; its producer
  inventory and the six directory digests (173,759 files, 7.12 GB) reproduce.
- **The carried fields:** S copies all 80 event entries per arm (23 censoring entries per arm) and the qualifiers.
- **Conduct:** the §11-2 fix and attempt 2 were disclosed and separated; B2 to S record HEAD `845fe5b` with AC power and the caffeinate
  assertion.

### 13.2 Corrections (dated markers above)

1. **"Complete" overstates the amended contract.** S's completeness check is shallow: it still reports complete with L_QC removed, one
   arm's events removed, nonunique OBS keys, a failed L_RC Z6, or a large fine-boundary recomposition error (review diagnostics, in
   memory). L_QH's windows hold only parent boundaries (2 and 4 points instead of 3 and 7), and the extrema change with the fine
   boundaries (for example W_C's outlet term 3.605 L, not 3.553 L). The window recomposition is not recorded. The package holds **a
   reproducible L_HC reading**, not a completed amended contract.
2. **G2's inventory is incomplete.** Stage B called `config()` before the dry read, and `real_config()` caches W4b-2u's comparison
   context. So the files that the configuration reads escaped the hook: a fresh read opens 105 archive files, 103 absent from G2. 98 of
   them match B5's historical hashes now; 5 have no historical hash (`w4b2n/W4b2n_D_rc_fo.json`, `w4b2n/D_rc_fo/coupled.npz`, its
   `iterates.json` and `checkpoints/c0019.npz`, `w4b2w/W4b2w_A_fo.json`). This is not evidence that an input changed. The 14,489 count
   is a historical, incomplete inventory. Also: G accepted an input missing at both B and G (None = None); Z did not verify the
   supplement again; L and S read Z2 and L without binding their hashes; and S's reconciliation passes whenever B and G pass. The
   §11-2 root rule is not the cause and does not cure it.
3. **L_RC:** the six named control quantities are below 0.0035 L (the largest, ΔEx, 0.0035 L). "Every term" is wrong: the arrival-source
   terms reach |a_S| = 0.0194 L and |a_Res| = 0.0187 L, which largely cancel.
4. **The OBS mapping:** 108 of S_HC's 227 mapped row items are routing-led (a plurality, not "most"); for S_QH, 6 of 184 (supply flat
   98). A routing label has a sign: it does not always mean earlier water arriving downstream. In the JSON, an item's `b` is in the
   OBS item's own unit (m³ for V_F, mm for depth) while `floor` is in L; the two must not be compared directly.
5. **P7's population:** the registered population is the half boundaries of the parents in S (62). The code added "parent + 1 in S",
   an unregistered restriction (58). On the registered population P7 still hits: **49 of 62** (median 1.626 L, largest 9.758 L). The
   45 of 58 is a narrower diagnostic. The 13 below b_f are parents 1–13; parents 1–12 hold no difference, and parent 13 holds 0.036 L
   (both arms have captured water there), so "before the first capture" is wrong for parent 13.
6. **The halved chunks, the booking one step finer:** the halved chunk 62 leaves C a smaller waiting inventory at boundary 63 (C: 4.693 L
   waiting, 9.207 L in transit). Chunk 63 captures it, so C's transit at 64 is 4.693 L, about H's 4.745 L. The same holds for
   68 → 69 → 70. Chunk 62 itself did not capture the smaller pond.
7. **The phase wording:** at the start of the first wetting the two parts of u are not equal (at 14: 0.595 L waiting, 0.010 L in
   transit); the outlet term does not grow monotonically (it falls back at 64, 70 and after the rain-off); "the exchange takes the
   timing water" is an accounting description (−e/u between 0.94 and 1.01 at 14–31), not a tracing of water or an intervention result.
   §10 should read: the timing is **not established as the registered general storage pathway**; there is timing-carried storage at
   eight constant-rain boundaries.
8. **§11-1:** "No comparison term was computed" is literally false. `half_boundaries` computes cross-arm inventory differences, and
   `_compare` computes differences internally. Only flags were displayed; no L_HC localization label or decision was evaluated or
   inspected. No transcript of the scratch check is archived, so this cannot be verified independently.
9. **The conduct records:** B hashes the closure after its tests, so it does not prove that no transient edit occurred during B. The
   records hold a provenance timestamp and an elapsed time, not the explicit start and end times of §12-14.
10. **The scorer:** P1's clauses omit Z4's capture-against-W check (a failing value leaves P1 a hit); on this archive Z4 passes, so P1's
    hit stands. The eligibility code checks opposed peaks on L_HC's totals only, not "no named peak". P6's window clause stays unscored.
11. **The tests:** §12-12's "complete stage paths, no mocked reader" was not met. `_setup` replaces the OBS path with a fixture that
    manufactures exceedances; the host storage is the toy's `S_toy`; T14 and T15's classifier cases are helper level; several tests stop
    at Z or L; TI checks C_id and R_h only; T18's budget assertion (`b >= floor or b < floor`) is always true. The 47 + 35 passing tests are
    genuine results; they do not establish the stronger coverage claim.

### 13.3 The defects that remain (the scope of a correction package)

| review | defect | the correction |
|---|---|---|
| §1 | the inventory misses the configuration's reads; None = None accepted; Z does not verify the supplement again; Z2 and L unbound in L and S; S's reconciliation tautological | discover the inputs from a cold process (or inventory the cached configuration explicitly); reject a missing hash; verify the supplement at every stage; bind the consumed records; reconcile S against an explicit evidence inventory |
| §2 | `half_boundaries` returns read with a bad piece allocation, a displaced or NaN M43 sample, or Z4 false; the aggregate check omits `dS_sump_soil` and `over_total`; few host states at the halves | make every registered condition operative; check every consumed value and timestamp; add the host-state and prefix evidence (still states only) |
| §3 | the completeness check; L_QH's windows without fine boundaries, rows or arrival terms; no window recomposition | an explicit required-output inventory, validated by content; the fine-window trajectories and extrema; the recomposition recorded |
| §4 | the tests substitute the OBS reader and the storage; helper-level cases; TI two arms; T18 tautological | real-reader stage-path fixtures for the named failures; TI on all six arms |
| §7, §8, §10, §11 | units in the OBS items; P7's population; P1's Z4 clause; the peak eligibility; explicit start and end times | as listed |

### 13.4 The reading after the integration

**Unchanged:** registered "mixed"; "no method-directed step"; P3 and P5 miss; P7 hits on its registered population (49 of 62). The
accounting result stands: at every read constant-rain boundary, H − C's supply difference to the network is delivery timing (the
waiting and transit inventories). The arrival difference is secondary (at most 1.45 L, host-soil-led as a rearranged balance). The named
restart-control quantities are below 0.0035 L. Where the timing water shows up in the network storage depends on the phase. The package
is a reproducible L_HC reading, not a completed amended contract (§13.2 items 1, 2, 11). **A delivery or drain timing candidate is not
justified by this package** (review §12).

### 13.5 The next step (review §12; Arik's call)

1. An **archive-only correction package** for §13.3, which preserves this landed attempt and names all new binding work.
2. If the coupling-interval line continues, a narrow **within-chunk diagnostic** with the available M43 network states and R_h's piece
   evidence, with the unavailable quantities stated and a validation against the full-chunk books: the first wetting, the named peaks,
   the halved-chunk windows and the rain-off/dry-out.
3. If the within-chunk evidence cannot be recovered: say so, and decide between a separately justified evidence-collection package and an
   end to the line.

### 13.6 My errors that the review found

1. The inventory missed the configuration's reads (stage B called `config()` before the dry read).
2. P7 used an unregistered population restriction.
3. The completeness check, the half-boundary validation and the scorer did not enforce what the registration required.
4. The tests did not meet §12-12's stage-path requirement, and one assertion was always true.
5. Wording: "complete", "every term", "most routing-led", the halved-chunk booking, the phase statements, "no comparison term computed".
