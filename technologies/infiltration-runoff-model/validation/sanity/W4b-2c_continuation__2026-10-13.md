# W4b-2c — the short continuation: the water-limited contact with the capped mean wall (M34) through ponding onset, rain-off and rewetting (2026-10-13)

**What was registered.**
- **Prereg:** `docs/plans/2026-10-13-W4b-2c-continuation-prereg.md`, committed `38f6845` before any build or run.
- **§7 deviation 1 and its addendum** were logged during B, before the B reading.
- **The build:** `3dc4ed5`.

**Approval.** Arik, 2026-10-13: "proceed with the next step", then "proceed; then write up the results in a md to pass
along to codex". This record is that write-up.

**The archive:** `~/parflow-runs/w4b2c/`.
- **Stage JSONs:** `W4b2c_B.json`, `W4b2c_I_{fo,rc}.json`, `W4b2c_K_{fo,rc}.json`, `W4b2c_K10_{fo,rc}.json`,
  `W4b2c_Km_{fo,rc}.json`, `W4b2c_gates.json` (the summary).
- **Run directories:** `I_*`, `K_*`, `K10_*`, `Km_*`, `K6_*` (with `iterates.json` / `.jsonl`, `coupled.npz`, and K's
  checkpoints).
- **Logs:** `stage_*.log` and `chain.log`.

Every number below is read from these files. Units: m³ unless stated; 1 L = 1e-3 m³.

**Label.** W4b-2c. W4b-2 does not pass and W5-i is not readable; both stand. No earlier gate or reading is re-read.

**Review.** Codex's review of W4b-2w, W4b-2c and W4b-2r (2026-10-14) is integrated in §11 here and in the W4b-2r record's
§12. Narrowed claims are marked in place ("Review 2026-10-14"), with the original wording kept. No registered gate,
reading or prediction changes.

## 0. The result

| | FO (`rc_fo`, 19 channels) | RC (`rc`, 20 channels + drywell) |
|---|---|---|
| **combined reading (§3.6)** | **"admissible, stable continuation"** | **"admissible, not stable"** |
| I (WL + mean wall reproduces D 0–13 and A 14–18 / 14–17) | pass | pass |
| K0, K–A (all of A's chunks), K6 (re-evaluation at the transitions) | pass, pass, pass | pass, pass, pass |
| K: chunks / flagged / halved / evaluations per chunk | 106 / 0 / 2 / 3.58 | 108 / 0 / 5 / 5.37 |
| K: every retained chunk admissible, M28 | yes, closes | yes, closes |
| K: repeated empty-branch failure | none | none |
| first ponding onset | 0.107632 d (chunk 31) | 0.107632 d (chunk 31) |
| transitions exercised (onset / depletion / supply end / rewetting) | yes / yes / **no** / yes | yes / yes / **no** / yes |
| S: K10 against K, max over endpoints and quantities | 1.3e-4 of A_cum: **stable** | 1.29e-2 at t_c (V_tot, 5.06 L): **not stable** |
| Tm: Km against K | 1.6e-4: immaterial | 8.2e-5: immaterial |
| clause (d) failures: K / Km | 0 / 3 chunks | 0 / 7 chunks |
| K5, the wet part's soil-to-fill counterfactual | 0 (no advance needed) | 0 |

**Predictions: P1–P5, P8, P10 hit; P6, P7, P9, P11 miss.**

**The four findings that matter:**
1. **WL with the existing mean wall is not admissible at the approach to ponding onset.**
   - At chunk 30 (t 0.1042 d), the last WL chunk before onset, Km fails W4b-2w's step-wise supply-limited check on every
     supplied channel: 18 on FO, 19 on RC.
   - There the WL supply is 98–99.8 % of the WL capacity. The mean wall reaches q = 0.278, while the head can drive
     Q_cap = 0.059 (FO) or 0.18 (RC) late in the chunk.
   - W4b-2w's native windows ended at chunk 18, before this state. Its "admissible candidate" stands for those windows
     only.
   - The capped wall (M34) passes on every step, on both windows.
2. **The capped wall does what it was registered to do.**
   - Zero clause (d) failures in K, against 3 (FO) and 7 (RC) chunks in Km.
   - The replay volume gaps are ≤ 3.5e-17 m³; no subdivision, no fallback.
   - The integrated transfers are unchanged at the 1 % scale (Tm ≤ 1.6e-4).
   - Where nothing is capped it is the old path, bit for bit: K–A passes on all of A's chunks.
   - *Review 2026-10-14:* this is pressure-admissibility under the registered tests (the step-wise check plus the
     whole-chunk ownership). It is not a shared within-chunk trajectory: at chunk 30 the soil runs up to 1.348 mL ahead of
     the network's delivery (§11.1).
3. **RC is "not stable" at t_c.** K10 holds 5.06 L more in the network, 1.29 % of the cumulative accepted exchange against
   the registered 1 %.
   - Every endpoint before rain-off agrees to ≤ 6e-6.
   - The difference appears only at endpoints after chunks that K halved and K10 (with max_iter 16) did not.
   - That points to the chunk partition and the pending delivery under halving rather than the tolerance itself. The trace
     supports this; it is not established (§4.3).
   - *Review 2026-10-14:* the max_iter change is a confound (§11.2). A tol_p / max_iter 16 arm would discriminate
     iteration-limit and partition sensitivity. It would not isolate the pending-delivery rule.
4. **"Supply end" (WL → empty) was not exercised in the registered window on either window.**
   - FO has no such event: its ponded channels stay ponded or deplete straight to empty.
   - RC's one event falls exactly at t_b, the first chunk of the second rain, outside [t_a, t_b).
   - The registered definition missed the native path, which is depletion: head → empty, or head → WL by σ's chunk-start
     term. That is my registration's error (§7).

## 1. B: the build and the mock gates (`W4b2c_B.json`)

### 1.1 What was built (`3dc4ed5`)

**M34** (`Coupler(correction_wall="capped")`; the default "mean" is unchanged).
- **Recording.** Every column's contact march records its accepted steps (h_i, Q_i): `RadialRichards.recorder`,
  `PlanarStack.recorder`.
- **The cap.** `capped_wall` solves the one c ≥ 0 with Σ w·min(Q⁺, c) = W − G on the sorted breakpoints, keeping the gain
  steps.
- **The path.** A channel whose march has no Q ≤ 0 step, and whose mean rate is ≤ min Q, takes the existing ("flux", q0)
  code path. Otherwise its column is replayed (`replay`):
  - under its contact's own wall up to its first capped step (addendum (f)), so the march itself is reproduced bit for
    bit;
  - then under the capped flux walls.
- **Drywells** replay with one common c over the head slices, the gains kept, and the seepage slices on their own walls.
- **Guards:** `exchange_correction=True`, contact "lumped" and a sub-model.

**M35.**
- `rec["m34"]` per segment: path, c, W, G, P, realized, gap, n_steps, n_capped, n_gain, subdivisions, first_capped; and
  per slice for drywells.
- `wl.wet_gain_cf` under `wet_gain_diag` (needs WL): the empty-branch channel's wet model under the WL head on a deep
  copy. It is 0 with no advance when every cell and the far pressure are ≤ p0.

**The driver** `parflow/cases/w4b2c.py`.
- Stages B, I, K, K10, Km, summary.
- Readers: `census`, `empty_boundary`, `k1_reading`, `integrated`, `stability` / `timing`, `sub_identity`, `a_identity`,
  `k5_reading`, `combined_reading`, `score_predictions`.

**The ladder** passes `correction_wall` and `wet_gain_diag` through `coupler_for` / `run_coupled`.

### 1.2 Deviation 1 and its addendum (prereg §7; all before the B reading)

- **(a) U8's schedule (my registration error).** The registered schedule could not produce a "supply end" (WL → empty). It
  was corrected to four phases: onset, depletion while supplied then WL, supply end, rewetting.
- **(b) U11's scope (my registration error).** Two tests of `test_w4b2w.py` assert fingerprints of the code *before*
  W4b-2w. They cannot match once records carry `m34`, so they are excluded from U11 and pass unchanged under the default.
- **(c)** `wet_gain_diag` is a setting, so default records are unchanged. I and K–A compare `wl` on W4b-2w's keys.
- **(d)** I is read with a sub-range identity: D's chunks 0–13 plus the checkpoint at chunk 14's start.
- **(e)** U11's plugin switches the default only where the correction is on.
- **(f) The replay's leading uncapped steps run under the contact wall.**
  - Found in B on U7: re-imposing a column's own fluxes as flux walls reproduced its state only to the sub-model's Newton
    tolerance.
  - So the monitor's registered 1e-9 relative threshold flagged noise on uncapped slices: 3 steps at relative 1.3–2.3e-9,
    m ≤ 5.5e-13.
  - The delivered fluxes are unchanged, and the check and its threshold are unchanged. U7's maximum margin became exactly
    0.0.
- **(g) Mock values chosen in B,** asserted in the tests:
  - **U4:** V0 = 1.0 × the WL capacity's chunk volume, on soil at −3 m. The accepted fraction is 0.92, and the mean wall
    fails on 19 of 19 segments.
  - **U7:** level 0.3 m; slices 0–1 at −60 m and 2–11 at −0.002 m; one 0.2-d chunk. A saturated slice cannot feed a fill
    with positive pressure, because it re-equilibrates within a step.
  - **U8:** 1.5× capacity for 1 chunk, 0.1× for 4, 0 for 1, 0.3× for 2. Deviation (a)'s values left every segment ponded
    through chunk 7.
- **(h)** U7's non-vacuity clause is T8c's: both gross directions on the head slices.

### 1.3 The B reading: passes as registered on its first reading (P1 hit)

- **U:** 20 of 20, in 462 s.
  - U1: the default equals "mean", and all five guards.
  - U2: T2's WL chunks take the mean path, bit for bit.
  - U3: T7c (b) passes under the capped wall, every clause, no allow.
  - U4: a depleting segment fails under mean and passes under capped.
  - U5: the c solver.
  - U6: subdivision.
  - U7: the drywell.
  - U8: onset, depletion, supply end and rewetting, in order.
  - U9: item 2.
  - U10: records and readers.
  - U11: W4b-2w's T suite under "capped". It passes, and T7c's pinned allow is never invoked.
- **The network suite:** 498 passed and 2 skipped (junit counts xfails as skipped).
- **The cases suite:** 207 passed.
- **B's wall time:** 2901 s.

## 2. I: identity (`W4b2c_I_{fo,rc}.json`; gate; both pass)

- **I (1), against D's chunks 0–13.** Km's construction from t = 0 reproduces D bit for bit on every clause:
  - 42 records;
  - 42 native decks and press files;
  - the times, the 14 host rows and 42 series;
  - the full chunk-14 start state against D's `c0015.npz`: host fields, every wet / dry / drywell sub-model state, t, V.
- **I (2), against A.** A's chunks 14–18 (FO, 15 iterate records) and 14–17 (RC, 12) are equal on the R0 fields and the
  `wl` block.
- **The wall time:** 138 s (FO) and 168 s (RC).

## 3. K: WL + the capped wall at tol_p (`W4b2c_K_{fo,rc}.json`)

### 3.1 Identities and re-evaluation (gates)

- **K0:** chunks 0–13 reproduce D on every clause (42 records, 42 decks, the state at chunk 14's start), on both windows.
- **K–A:** every corrected segment of K took the "mean" path on all of A's chunks, so the prefix covers 14–18 (FO) and
  14–17 (RC). K's records equal A's there, on the R0 fields and `wl`. P3 hit.
- **K6:** the first chunk of each exercised transition was re-evaluated once from K's checkpoint at its attempt. It is
  equal on M0_COUPLED + `wl` + `m34`, bit for bit.
  - FO: onset at chunk 31, depletion at 79, rewetting at 82 (no supply-end chunk).
  - RC: onset at 31, depletion at 78, supply end at 81, rewetting at 83.

### 3.2 K1: convergence and cost

| phase | FO: chunks, evals mean (max), halved | RC: chunks, evals mean (max), halved |
|---|---|---|
| dry start (0–0.0486 d) | 14, 3.00 (3), 0 | 14, 3.00 (3), 0 |
| rain 1 (to t_a) | 59, 3.78 (12), 2 | 58, 4.98 (8), 0 |
| dry (t_a–t_b) | 7, 3.86 (4), 0 | 9, 10.22 (23), 2 |
| rain 2 (t_b–t_c) | 26, 3.35 (4), 0 | 27, 5.81 (21), 3 |
| **all** | **106, 3.58 (12), 2; 838 s** | **108, 5.37 (23), 5; 1791 s** |

- **Flagged: 0. "Repeated empty-branch failure": none,** on both windows. 23 (FO) and 24 (RC) chunks were empty-boundary
  chunks.
- **FO's halvings** (chunks 62 and 68, attempt 1) fall during ponded rain, away from the empty boundary.
- **RC's halvings** (73, 74 at rain-off; 104, 105, 106 near t_c) are all limited by the drywell's far field
  (`far:20:*`), with all 21 segments ponded.
  - That is W4b-2n's "drywell slice × slow contraction" class, persisting into the ponded drywell. It is not an empty
    corner.
  - The same class drives RC's mean of 5.37 evaluations per chunk (P11 registered ≤ 5).

### 3.3 K2: admissibility

**Every retained chunk is admissible on both windows** (clauses (a)–(e), (g) at 1e-12 m³), and M28 closes.

On every corrected head segment, the step-wise check passes on every step, with the worst margin exactly 0.0. That is an
equality on the leading steps run under the contact wall.

### 3.4 K3: the transitions

**FO:**
- WL on all 19 channels from chunk 14 (0.0486 d), at accepted = inflow, rising from 0.177 to 0.466 m³/d.
- Ponding onset on all 19 at chunk 31 (0.1076 d).
- Storage 54.2 L at t_a. Inflow climbs to 2.9 m³/d, while the accepted exchange levels at about 1.0 m³/d as the soil
  near the wall wets.
- In the dry period the network drains through the wall and the free outlet, from 54.2 L to 7.5 L at t_b. But only
  channels 0–1 deplete before t_b, and 2–3 just after.
- Rewetting at 0.3819 d (3 segments); onset again at 0.3854 d.
- At t_c: A_cum 0.2431, I 0.4977, Q (outlet) 0.1898, runoff off the edge 0.0765, V_tot 0.0648.

**RC:**
- The same early path: WL from chunk 14, onset on all 21 segments (with the drywell) at chunk 31.
- Storage 67.9 L at t_a.
- In the dry period all 20 channels deplete: channel 19 at 0.3125 d, 4–18 at 0.3333 d, 0–3 at 0.3541 d. The drywell
  stays ponded.
- The one supply end: channel 5, chunk 81 at t = t_b.
- Rewetting on all 20 channels at 0.3819 d, onset again at 0.3854 d.
- At t_c: A_cum 0.3917, I 0.4725, Q 0, runoff 0.0777, V_tot 0.0808.

**How depletion reaches empty.** A segment depleting within a chunk sits on the head branch (its trial is ≥ V0/2 > 0).
The next chunk, at V0 > 0 with the trial projected to 0, is WL by σ's term 1 (e.g. RC chunk 80: 1 WL, 6 head, 14 empty),
then empty. The "supply end" the census defined (WL → empty) therefore happened once, on RC, at t_b.

### 3.5 K4: conservation (reported)

- **M28** closes on both windows.
- **The coupler ledger's residual at t_c:** −17.3 L (FO) and −9.6 L (RC). That is −0.86 % and −0.48 % of the rain, and
  7.1 % / 2.5 % of the accepted exchange.
- **The host / coupler gap:** 7.2e-14 and 3.3e-16 m³.
- This residual is W4b-2e record §10.4's, not changed here.

### 3.6 K5: item 2

**0.0 m³ on both windows, with no advance at all.** No empty-branch channel's wet model ever held soil wetter than the
zero-depth head (−0.0345 m), nor a far pressure above it, so the maximum-principle shortcut applied every time. Reading:
"immaterial here". P10 hit.

### 3.7 M34's own record

| | FO | RC |
|---|---|---|
| corrected segments, all iterates: mean / replay / fallback | 941 / 64 / 0 | 1144 / 188 / 0 |
| retained: mean / replay | 313 / 20 | 357 / 50 |
| subdivisions | 0 | 0 |
| max replay gap | 3.4e-17 m³ | 3.5e-17 m³ |
| replays with gain steps | 0 | 0 |

**Where replays happen:**
- **The approach to onset** (chunk 30), where the WL supply reaches 98–99.8 % of capacity:
  - FO channel 0: c = 0.316 caps 2 of 64 steps, the early sorptive ones, and the head's own flux is kept after them;
  - RC channel 0: c = 0.281 caps 23 of 64.
- **The drywell's first wetting** (RC chunks 31–39): a tiny accepted volume against its head march, with c ≈ 0.
- **Channel 19** (RC chunk 43; it has no prescribed inflow).
- **Depletion** (FO chunk 79; RC 78–79): c ≈ 0.07–0.10, capping 40–63 of 64 steps.
- **Rewetting** (RC chunks 84, 88).

## 4. S: stability under the tighter interface tolerance (K10 against K)

### 4.1 K10's own readings (`W4b2c_K10_{fo,rc}.json`)

**FO:**
- 106 chunks, 0 flagged, 2 halved, 4.29 evaluations per chunk (max 20), 997 s;
- admissible; "repeated empty-branch failure": none; K5 immaterial.

**RC:**
- 105 chunks, 0 flagged, **0 halved**, 5.37 evaluations per chunk (max 11), 1763 s;
- admissible; none; immaterial.

**With max_iter 16, K10 converged every RC chunk without halving.** K, at tol_p with max_iter 8, halved five.

### 4.2 The reading (scale s(e) = K's A_cum(e); registered threshold 1 %)

| endpoint [d] | FO: worst quantity, fraction of s | RC: worst quantity, fraction of s |
|---|---|---|
| 0.083328 | 0 | 0 |
| 0.124992 | A_wet 8.3e-6 | A_wet 5.6e-6 |
| 0.166656 | V_tot 1.3e-5 | A_wet 1.1e-6 |
| 0.208320 | A_wet 2.0e-5 | I 5.2e-7 |
| t_a 0.249984 | A_wet 1.8e-5 | A 2.9e-7 |
| 0.291650 | A_wet 8.6e-5 | A_wet **5.4e-3** (1.47 L) |
| 0.333316 | A_wet 1.3e-4 | A 2.5e-3 |
| t_b 0.374982 | A 1.0e-4 | A 4.0e-4 |
| 0.416646 | A_wet 8.9e-5 | V_tot 1.1e-3 |
| t_c 0.458310 | A_wet 9.1e-5 | **V_tot 1.29e-2 (5.06 L)** |
| **reading** | **"stable"** (max 1.3e-4) | **"not stable (first e 0.45831, V_tot)"** |

### 4.3 What the RC difference is (from the trace; not established)

**Where it appears.** On RC before rain-off, neither arm halves and the arms agree to ≤ 6e-6 of s (≤ 6e-7 from 0.208 d). The first difference (0.54 % at
0.2917 d) follows K's two halved rain-off chunks, 73 and 74. It shrinks to 0.04 % at t_b, then grows after K's three halved
chunks 104–106 near t_c, while the inflow rises steeply.

**The books at t_c (K10 − K):**
- network inflow +2.6 L;
- accepted exchange −2.5 L;
- network storage +5.1 L (= ΔI − ΔA);
- undelivered pending 5.17 L against 3.39 L.

The chunk ends differ in the last 0.007 d: K at 0.4514 → 0.4531 → 0.4540 → 0.4551 → 0.4583; K10 at 0.4514 → 0.4548 →
0.4566 → 0.4583.

**The likely mechanism.** Under the registered pending convention a halved chunk delivers the previous chunk's capture at
its own, shorter length. K's chunk 105 delivered 11.7 m³/d over 0.000868 d (W4b-1d-diag's "the halving's delivery rule").
So within the window the partition moves capture and exchange.

**What is not established.** The tolerance's own effect, separate from the partition. A tol_p arm with max_iter 16 on RC
would separate them: if it agrees with K10 within 1 %, the tolerance is not the cause. That arm was not registered and was
not run.

*Review 2026-10-14:* such an arm would separate the tolerance from the iteration limit. It would not separate the delivery
rule from ordinary time discretization and evolving capture (§11.2).

## 5. Tm: the correction's timing (Km against K; `W4b2c_Km_{fo,rc}.json`)

### 5.1 The integrated transfers

**"Timing immaterial at the 1 % scale" on both windows:**
- **FO:** max 1.6e-4 of s, at 0.125 d (V_tot, 5.1 mL); later endpoints ≤ 3.4e-5.
- **RC:** max 8.2e-5; later endpoints ≤ 2.6e-5.

Km's chunking is K's (FO: 106 chunks, 2 halved; RC: 108, 5 halved, the same chunks). That is why this comparison is clean
where S's is not.

### 5.2 Clause (d) natively: the mean wall fails, the capped wall does not

| window | chunk, t [d] | segments failing (d) in Km | worst step: q vs Q_cap (model units) | K at the same chunk |
|---|---|---|---|---|
| FO | 30, 0.1042 | 18 **WL** | 0.278 vs 0.059 (25 of 64 steps) | 18 replays, all pass |
| FO | 32, 0.1111 | 1 head (18) | 0.290 vs −0.040 | replay, passes |
| FO | 79, 0.3541 | 1 head (1) | 0.068 vs −0.244 | replay, passes (margin 0.0) |
| RC | 30, 0.1042 | 19 **WL** | 0.276 vs 0.182 (11 of 64) | 19 replays, all pass |
| RC | 39, 0.1354 / 43, 0.1493 | 1 head each: the drywell (20) / channel 19 | 0.646 vs −0.329 / 0.623 vs −0.684 | replays, pass |
| RC | 78, 0.3125 / 79, 0.3333 | 1 / 8 head (depletion) | 0.096 vs −0.117 / 0.091 vs −0.519 | replays, pass |
| RC | 84, 0.3854 | 3 head + 5 **WL** (rewetting) | 0.271 vs −1.831 | 11 replays, pass |
| RC | 88, 0.3993 | 1 head | 0.422 vs −1.539 | replay, passes |

- **Where Q_cap is negative,** the wall cell is wetter than the fill's head: the mean wall pushes water in while the head
  would draw it out. That is T7c (b)'s state (W4b-2w record §1.3), now seen natively at onset, depletion and rewetting.
- **The WL rows** contradict P6 ("each on a corrected head segment, never on WL"): P6 miss. When the supply approaches the
  WL capacity, the head's capacity decays within the chunk below the uniform rate.
- **Km is otherwise admissible.** No other clause fails, and there is no repeated empty-branch failure.

## 6. Predictions (`W4b2c_gates.json`)

| | prediction | outcome |
|---|---|---|
| P1 | B passes on the first reading | **hit** |
| P2 | I passes, both windows | **hit** |
| P3 | K0 passes; K–A covers all of A's chunks | **hit** |
| P4 | onset on both, first in [0.07, 0.20] d | **hit** (0.107632 d, both) |
| P5 | K: no repeated failure, no flag, every chunk admissible, M28, K6 | **hit** |
| P6 | Km fails (d) on ≥ 1 chunk per window, each on a head segment, never on WL; otherwise admissible | **miss:** WL segments fail too (chunk 30 on both windows; RC 84) |
| P7 | S stable, ≤ 0.1 % at every endpoint | **miss:** FO 0.013 %, RC 1.29 % at t_c |
| P8 | Tm immaterial at every endpoint | **hit** |
| P9 | all four transitions exercised on both | **miss:** supply end, on both windows |
| P10 | K5 immaterial, ≤ 0.1 L | **hit** (0.0 m³) |
| P11 | K ≤ 5 evaluations per chunk; K wall ≤ 30 / 45 min; K10 ≤ 2× K; total ≤ 4 h | **miss** on RC's 5.37 evaluations; walls 14.0 / 29.8 min, K10 1.19× / 0.98×, total 2.32 h hold |

## 7. Registration errors (mine)

1. **U8's schedule and U11's scope** (deviation 1 (a), (b)). Both were found before the reading.
2. **The step-wise check's threshold against an equality-by-construction replay** (addendum (f)).
   - My §2.3 said the condition holds "to the Newton tolerance", while the U gates read the monitor's 1e-9.
   - The fix changed the replay's numerics (the contact wall on the leading steps), not the check.
3. **The supply-end event** (P9).
   - I defined it as WL → empty and placed its window at [t_a, t_b).
   - The native path at rain-off is depletion: head → empty, or head → WL by σ's term 1 → empty. On FO most channels never
     empty in 3 h.
   - The one native WL → empty fell at t_b. A definition that covered the end of the wet state (any non-empty → empty) and
     a window closed at t_b would have read it.
4. **P6's "never on WL".** I reasoned from W4b-2w's windows, where the WL supply was ≤ 0.31 of the capacity. I did not
   foresee the approach to capacity before onset.
5. **K10's design** (§2.6).
   - max_iter 16 was meant to keep tolerance and chunking apart. It removed K10's halvings but not K's, so on RC the two
     arms' partitions differ after rain-off.
   - S on RC therefore mixes the tolerance with the halving's delivery. The confound I meant to avoid came back from the
     other side.
6. **P11's 5-evaluation bound** did not allow for the drywell's far-field convergence class in the dry and rewetting
   phases (RC 10.2 and 5.8 per chunk).

## 8. What it means, and the decisions (prereg §4; each Arik's call)

**FO: decision 1, "admissible, stable continuation".**
- WL + M34 carry the free-outlet window from dry soil through onset, 3 h of rain-off and rewetting.
- No repeated empty-branch failure, 3.6 evaluations per chunk, every chunk admissible, re-evaluation exact, and the
  integrated transfers stable to 1.3e-4.
- Step 6 (the resolved first-wetting comparison) can be registered on FO with WL + M34 as the construction.

**RC: decision 2, "not stable", is to be diagnosed before any physical comparison.**
- The trace points to the partition (the halving's pending delivery), not the interface tolerance (§4.3).
- **The cheap diagnostic:** one RC arm at tol_p with max_iter 16. About 30 min.
  - If it agrees with K10 within 1 % at every endpoint, the RC reading is a halving artifact.
  - *Review 2026-10-14:* "a halving artifact" is narrowed to iteration-limit / partition sensitivity. Attributing it to the
    delivery rule needs a common imposed schedule (§11.2).
  - Its candidates are then the halving's delivery rule (W4b-1d-diag's "hold_rate") or a halving-free acceptance policy.
- RC is otherwise admissible throughout, with no flags and no repeated empty-branch failure.

**For any WL run past the first-limit windows:** use M34, not the mean wall. Km shows the mean wall inadmissible at onset,
depletion and rewetting, and M34 changes the integrated transfers by ≤ 1.6e-4. The default stays "mean" (bit identity of
the earlier packages); a WL construction should pass `correction_wall="capped"`.

**Unchanged and independent:**
- the drywell's far-field convergence class (RC's halvings and cost);
- the coupler ledger residual (−17.3 / −9.6 L);
- WL's fringe-inclusive area and the unbooked fringe (W4b-2w F6).

## 9. What is not established

- **Physical accuracy:** there is no reference comparison. The onset time (0.1076 d), the depletion times and the storages
  are the model's, not validated.
- **RC's stability** under the tighter tolerance, and the cause of its 1.29 % (§4.3).
- **The timing consistency between the network and the wall within a chunk.** M34 makes the wall admissible; it does not
  make the network's depletion time and the wall's agree.
  - *Review 2026-10-14:* quantified at chunk 30 (§11.1): the soil's uptake leads the network's delivery by up to
    1.348 mL.
- **The drywell's within-segment distribution** under M34: one common c, uniform by flux density.
- **The recharge,** given the ledger residual.
- **Anything past t_c,** the complete 0.9-d event, a temporal refinement, or any V4, V8, W5 or clay quantity.

## 10. Costs and conduct

**Wall times:**
- B: 2901 s, including the whole network suite.
- Native: **8342 s (2.32 h)**, against ≈ 3.5 h predicted.
  - I: 138 + 168 s.
  - K: 838 + 1791 s.
  - K10: 997 + 1763 s.
  - Km: 848 + 1799 s.
- No stage reached its cap.

**Conduct.**
- The native stages ran sequentially under `caffeinate -s -i` on AC power, at nice 0.
- One development run of the network suite (not a registered stage) was started with zsh's `&`. That sets nice 5, and it
  was being starved. It was killed, and the formal B ran it again at nice 0.
- Fresh run directories; every JSON written once.
- Nothing pushed.

**Commits:** `38f6845` (the prereg), `3dc4ed5` (B), and this record's commit.

## 11. Codex review integration (2026-10-14)

**The review:** `validation/sanity/W4b-2w-2c-2r_critical_review__2026-10-14.md` (untracked), §1, §7 and §8. Its other
findings concern W4b-2r and are integrated in that record's §12, with the reproduction stage `w4b2r.py --stage review`
(`~/parflow-runs/w4b2r/W4b2r_review.json`).

**Its assessment of W4b-2c.**
- FO continues through the exercised transitions without flags, and it is insensitive to the tested tighter interface
  setting.
- RC does not meet the registered stability threshold.
- The mean correction's pressure violations are real. M34 removes them in the tested cases without materially changing
  the integrated transfers.
- Retain M34.

**Disposition.** Every value reproduces, and no finding is rejected. No gate, reading or prediction here changes.

### 11.1 M34 within the chunk (review §7)

Chunk 30 (t = 0.104160 d, dt 0.003472 d), channel 0. Rebuilt from `K_fo/checkpoints/c0031.npz` and the retained iterate
by `w4b2r.review_m34`: a sub-model march on this package's own coupler construction, with no host run.

| | value |
|---|---|
| chunk-start network volume; link and routed inputs | 0; 0; 0 |
| the pending delivered in the chunk = the accepted volume | 8.554004e-5 m³ |
| the network's inflow (= accepted) | 0.02463710757 m³/d |
| the capped wall's c, rebuilt / archived (`m34`) | 0.3155853891542231 / 0.3155853891542231, bit for bit |
| steps capped | 2 of 64 (both) |
| the corrected soil exchange rate on the first step | 0.02798294091 m³/d |
| the soil's maximum cumulative uptake ahead of the network's delivery | **1.348253 mL, at 117.18 s** |
| at the chunk's end | 8.7e-18 m³ |

- **The cap is built from a counterfactual head march** and then scaled to the network's chunk-integrated accepted
  volume. The network still consumes its accepted rate on its own substeps.
- **No water is created:** the chunk starts with the volume in the pending.
- **What it shows:** passing the step-wise pressure check and the whole-chunk ownership check does not establish agreement
  with the delivery history.
- **M34 is described from here as** a conservative, pressure-admissible correction under the registered tests, with a
  residual within-chunk splitting error.
  - If within-chunk physical admissibility becomes a claim, add a prefix inventory / delivery check, or synchronize the
    histories.
- **This is not evidence** that M34 causes W4b-2r's tens-of-litres mismatch, and it does not justify another broad
  solver search before the construction work.

### 11.2 RC (review §8)

- **The max_iter change is a real confound.** K10 changed the tolerance and max_iter together.
- **A tol_p, max_iter 16 arm** is a reasonable inexpensive discriminator. If it follows K10's schedule and agrees, that
  supports iteration-limit / partition sensitivity.
- **It does not isolate the pending-delivery rule** from ordinary time discretization and evolving capture.
- **For attribution:** compare both tolerances on a common imposed schedule, then alter the delivery under that same
  schedule.
- **Priority:** this is secondary to repairing FO's comparison (W4b-2r record §12.9). It remains necessary before any
  claim of RC stability.
- "RC is otherwise admissible throughout" stands.

### 11.3 The numerical claims, narrowed (review §1)

- "Construction rather than numerics" (the hand-off) is too exclusive.
- FO's interface-setting sensitivity is small (1.3e-4), but its host water-budget residual is about 16 L by rain-off.
- Neither spatial convergence nor represented chunk convergence was established here.
- The W4b-2r construction deficiencies stand alongside these unresolved numerical errors.
