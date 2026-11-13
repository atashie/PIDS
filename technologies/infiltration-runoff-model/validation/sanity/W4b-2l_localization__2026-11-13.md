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

**Registered (§5, §12-10): "mixed"; the package is complete; no method-directed step.**
- On L_HC = H − C, all 49 storm boundaries above the floor are **supply timing-led**: the delivery timing u carries the supply difference,
  and the arrival difference c is small beside it. But only **31 of the 49** are also storage-consistent (the network-storage difference ΔV
  has the supply's sign and is at least b_f). The rule needs 2/3 of 49, that is 33. So the row is "mixed", not "delivery timing".
- The named peaks pass: at boundaries 44 and 48, the total and row 18 are timing-led and storage-consistent.
- The package is complete: every comparison, window, fine and half boundary, the OBS mapping and the events are read, and every Z gate
  passes on all six arms.
- Eligibility: "no method-directed step", because the reading is "mixed".
- Predictions: P1, P2, P4, P6, P7 and P8 hit; **P3 and P5 miss** (§9).

**What the books show (a description of the archived terms, not a registered label):** the supply difference is delivery timing at
every read storm boundary. Where it goes depends on the network's state. During the first wetting (boundaries 14–31), the network passes
the earlier water on to the host soil through the exchange, and ΔV stays below b_f. While the network fills (34–49), ΔV grows to 3.9 L.
After the outlet starts (from 50), the outlet carries more and more of it. At the two boundaries after K_fo's halved chunks (64 and 70),
ΔV reverses sign. These are the places where W4b-2u's dense ratios reversed.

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
  label or decision was computed.
- **§11-2, my implementation defect:** L refused because my read registry bound every file that any library opened. Importing
  `parflow.tools.io` makes `dateutil` open the system timezone file, and B's dry read had only noted R_h's pfb files, not read them. L
  wrote nothing, and no term or label was seen. On Arik's call ("Fix, rerun as attempt 2"), the registry binds only files under the
  archive root (§12-9's archive inputs), B's dry read reads the pfb files, and a refused stage leaves an attempt record. The tests came
  first (T21–T23). Attempt 2 wrote new records. The first attempt's records stay; no later stage read them.
- No closure file was edited while a B stage ran, and there was no commit between B2 and S.

## 2. The gates

**B2:** 82 tests pass (W4b-2l 47, W4b-2u 35); the source closure is clean (58 files); 14,489 read inputs are frozen.

**G2 (§12-9):**
- The supplement's sha256 equals the frozen `19ebf8ae…`, its decision is complete, every eligibility record is current, and no audit is
  open. W4b-2u's B5 passed.
- The 14,489 inputs are unchanged since B2, and none is a symbolic link. 32 match the supplement's producer inventory, 14,179 lie in the
  six arm directories whose digests match, and 277 match B5's manifest.
- One input is bound at G only: the supplement itself, which holds no hash of itself. §12-9's frozen sha256 binds it.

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
  The two parts of u are close to equal: the sump-pond wait carries at least 1/3 of u at every read boundary (P8). c grows to 1.45 L and
  stays after the rain-off. Where it is read (20 storm boundaries, |c| ≥ b_f), its source is host-soil-led.
- **The storage over S (62 boundaries):** 31 below the floor, 23 mixed, 8 timing-carried. The 18 read boundaries that are not
  storage-consistent are exactly 14–31: there ΔV < b_f, because the exchange takes the timing water.
- **The halved chunks (outside S, in the windows):** at boundaries 64 and 70, the two arms hold about the same water in transit (at 64:
  H 4.74 L, C 4.69 L), because C's previous chunks 62 and 68 were halved and captured a half chunk's pond. So u falls to about half. C's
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
- **L_RC = R_h − C (the control):** every term is below 0.0035 L at every parent boundary: ΔV 0.0032, Pend 0.0022, W 0.0022, Cap 0.0015,
  Ex 0.0035, Out 0.0003 L.
- **L_QH = Q − H:** 49 of 49 timing-led, 29 consistent, so "mixed" on the same rule. At boundary 60 the outlet difference is 2.85 L, with
  a timing-led supply. At boundary 74, row 8 is routing-led and storage-consistent, and the total is "mixed". Its windows: W_A supply
  flat, W_B below the floor, W_C timing-led.
- **L_QC = Q − C:** 49 of 49 timing-led, 31 consistent.
- **L_KQ and L_TQ** (reported): every parent-interval increment on S is flat. The inner refinement and the tolerance at Q do not move
  the supply above the floor.

## 6. The half boundaries (L_HR; states only, §12-6)

All 80 halves are read. Piece 0's removal equals α · Pend(p+1) within 1.7e-18 m³. The M43 sample sits up to 0.5 µd from the piece
boundary (the odd parents). At 45 of the 58 storm parents, R_h holds more water on its way than H by more than b_f (median 1.62 L,
largest 9.40 L; P7). The other 13 are parents 1–13, before the first capture. L_HR at the halves is a comparison in its own right and not a stand-in for L_HC there.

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

- Most mapped row items are routing-led: a downstream row receives the earlier water through the links.
- The largest unmapped groups are P and the trench-wall class (iii). This package does not localize them.

## 8. The arrival source

c is host-soil-led at all 20 read storm boundaries. The windows read no case (|δc| < b_f in each). a_S is the host's storage balance
after the exchange; it is an exact rearrangement of the books, not a separate measurement of a soil process (§12-10).

## 9. The decision and the predictions

**The decision (`W4b2l_summary.json`):**
- reading "mixed" (49 read; timing-led 49; timing-led and consistent 31);
- completeness complete, nothing missing;
- qualifiers: L_QH "mixed"; the windows as §4; L_RC as §5; Z4 holds on all six arms;
- eligibility "no method-directed step".

The reconciliation with the records passes.

| prediction | clauses | result | novelty (§12-11) |
|---|---|---|---|
| P1 | Z0–Z6 on all arms; Z4's scale, cap and Sh | **hit** | a reproduction |
| P2 | L_RC terms < 0.02 L | **hit** (largest 0.0035 L) | a consistency forecast |
| P3 | 2/3 timing-led and consistent; 44; 48 | **miss** (31 of 49 = 0.63; both peaks hit) | new |
| P4 | 2/3 timing-led on L_QH; 60; row 8 at 74 (amended) | **hit** | new |
| P5 | W_A or W_B above the floor and not timing-led (amended) | **miss** (both timing-led) | new |
| P6 | host-soil-led ≥ 2/3 where read | **hit** (20 of 20 boundaries; windows unscored) | new |
| P7 | R_h more on its way at ≥ 2/3 of the halves | **hit** (45 of 58) | a consistency forecast |
| P8 | the sump-pond wait ≥ 1/3 of u at ≥ 2/3 of S_read | **hit** | a consistency forecast |

P3 missed because the network storage does not follow the timing supply during the first wetting. P5 missed because the reversals in
W_A and W_B lie inside the windows, at 64 and 70, while their endpoint increments stay timing-led.

## 10. What this does and does not establish

- **Established, in the accounting:** H − C's supply difference to the network is delivery timing (the water that waits in the sump
  pond and then in transit), at every read storm boundary, with the two waits about equal. The arrival difference is secondary (at most
  1.45 L) and host-soil-led. The restarts carry none of it (L_RC < 0.0035 L).
- **Not established:** that the timing carries the network-storage difference. That depends on the phase: the exchange takes the timing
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
