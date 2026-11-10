# W4b-2z record — K′, the joint confirmation of H32′, and K″

**Date:** 2026-11-10. **Prereg:** `docs/plans/2026-11-09-W4b-2z-joint-confirmation-prereg.md` (registered `957e87a`, amended §9 `3d272bd`,
deviations §8-1 `65b4bac` and §8-2 `1d6ae85`). **Archive:** `~/parflow-runs/w4b2z/`. **Code:** `parflow/cases/w4b2z.py`
(`72164d5`, `04537b0`, `f455126`), tests `network/tests/test_w4b2z.py` (`7372e86`, `cd0b193`). Every launch was on AC power, under
`caffeinate -s -i`. Nothing is pushed.

## 0. The reading in one paragraph

K′ (radial 1/256, host rnd(ΔK/64), 80 network substeps, ×0.001, M41′ unchanged) ran complete and accepted. Its clock is exactly stage A's
/64 chain. The **registered** E reads K′ − H32′ "incomplete", because my deck gate D used a wrong key-set rule (§8-1). Under the registered
rule K″ does not run, and the registered decision row is "incomplete". On Arik's call, a post-failure amendment (§8-2) corrected the
key-set rule. The **post hoc** E2 reads K′ − H32′ "pass" (largest 0.189 b, no item above b/3). K″ then ran, and tolK = K″ − K′ reads
"pass" (largest 0.0063 b). The post hoc decision row is "pass / pass". It is "pass after a post-failure correction of D's reader", not a
registered pass.

| part | registered (E) | post hoc (E2, EK; §8-2) |
|---|---|---|
| D on K′ | fails (265 of 268 decks, the key-set rule) | passes (268 decks) |
| V on K′ | fails (D) | holds |
| K′ − H32′ | incomplete | pass: max 0.18908 b, 0 items > b/3, 9 > b/6 |
| K″ | not run | complete; tolK pass: max 0.00626 b, 0 items > b/6 |
| K′'s tolerance status | untested | pass (×0.001 against ×0.0001 at the finest setting) |
| the clock (K′ and K″) | as predicted | as predicted |
| the decision row | incomplete | pass / pass, a complete package, no open audit |
| predictions | hits P1, P3, P6, P8; miss P2; not scoreable P4, P5, P7 | hits P1–P8 |

## 1. What ran

| stage | when | result | wall |
|---|---|---|---|
| B | 14:24 | 122 tests pass; manifest: 57 source files, 206,195 comparator files, stage A's 324 inputs unchanged, the executable equal to H32′'s | 163 s |
| K′ | 14:27 | t_b reached, accepted, no flag, rung 0 on all 80 chunks, 0 failed solves in 268 evaluations | 1,851 s |
| M_K′ | 14:58 | 80 of 80 chunks; M-I1, M-I2, the logs and the norm gate pass | 128 s |
| E | 15:16 | D fails (§8-1): V fails, K′ − H32′ "incomplete", K″ not eligible | 1 s |
| §8-1, §8-2 | — | the deviation logged; Arik's call: "Correct D, then run K″"; the fix tests first | — |
| B2 | 15:42 | 124 tests pass; the new manifest passes | 159 s |
| E2 | 15:44 | D passes, V holds, K′ − H32′ "pass" (post hoc) | 1 s |
| K″ | 15:45 | t_b reached, accepted, no flag, rung 0 on all 80 chunks, 0 failed solves in 268 evaluations | 1,846 s |
| M_K″ | 16:16 | 80 of 80 chunks; every meter gate passes | 132 s |
| EK, summary | 16:36 | tolK "pass"; the summary as §0 | 1 s each |

Each launch refused nothing. Before each launch, the call check passed against H32′'s frozen baseline (sha `966ca00b…`) and its archived
record. The manifest verified before every launch and read (206,253 files), and again in the summary.

## 2. K′ and K″ (§3.2)

| | K′ | K″ | H32′ (W4b-2k) |
|---|---|---|---|
| accepted host steps | 5,251 | 5,251 | 2,723 |
| Newton iterations (booked) | 10,617 | 11,143 | 5,784 |
| one-iteration share (metered) | 4.67 % | 0.15 % | 2.68 % |
| full residual at t_b | +0.00133 L | −0.00057 L | −0.00955 L |
| A6 at every endpoint | pass | pass | pass |
| dump retries / failed solves | 0 / 0 | 0 / 0 | 1 / 0 |
| M40 / strict M43 | 3,040 / 80 chunks | 3,040 / 80 chunks | 3,040 / 80 chunks |
| against W‴ | within budget except 42 items | within budget except 42 items | except 35 items |
| events against W‴ | every record within | every record within | every record within |

K′'s 42 exceptions are H32′'s 35 plus seven: V_F rows 0–5 and the V_F total at 0.166656 d. No exception of H32′ goes away. K′'s
residual at the endpoints lies in −0.0107 to +0.0022 L. K″'s lies in −0.00057 to −0.00050 L.

## 3. The registered E, and my error (§8-1)

D required each deck to have the first deck's key set. That is wrong. Chunk 0 starts from a constant pressure
(`Geom.domain.ICPressure.Value`). Later chunks start from a PFB file (`FileName`, `RefPatch`), and a chunk with a source adds the
`Solver.EvapTrans` keys. H32′'s decks have the same pattern. U2's synthetic decks had one key set, so the tests did not find the error. A
deck that failed the key-set step was not checked further. The registered E therefore read D "fails" on 265 decks, without testing them.
The registered readings and scores stay as written: P2's D and V clauses are readable misses under the registered reader.

## 4. The post hoc E2 (§8-2)

- **D:** every K′ deck has the key set of H32′'s booked deck at the same chunk. Cap, seed, MinStep and the rung tolerance pass on all 268
  decks. The first decks differ exactly in `TimeStep.InitialStep` and `TimeStep.MaxStep`.
- **V** holds on K′. H32′'s V is W4b-2k's review value, True.
- **K′ − H32′** reads "pass", "confirmed at C′ (finite joint check)", post hoc. The largest |d| is 0.18908 b (depth row 0 at
  0.29165 d). No item is above b/3, and 9 are above b/6.

| endpoint (d) | 0.0833 | 0.1250 | 0.1667 | 0.2083 | 0.2500 | 0.2917 | 0.3333 | 0.3750 |
|---|---|---|---|---|---|---|---|---|
| largest \|d\|/b | 0.004 | 0.021 | 0.125 | 0.113 | 0.042 | 0.189 | 0.115 | 0.096 |

- The 8 settlement rows (K′ − H32′): −0.118 to −0.121 b.
- At host′'s 37 items (0.29165 d), K′ − H32′ is at most 0.189 b. Host′ (H32′ − H16′) was 0.559 b there. These are two different
  refinements (host′ moved the host cap alone; K′ moves three controls together), so this is not a convergence rate.
- The event comparisons at b/3 (descriptive, the resolution check on): 42 pairs within, 15 unresolved by localization, 23 not both
  observed.

## 5. K″ and tolK (§3.6, §9-7)

- K″'s D passes on 268 decks: its first deck differs from K′'s only in `Solver.Nonlinear.ResidualTol`, and every deck has the rung
  tolerance at ×0.0001. V holds on both members.
- **tolK = K″ − K′** reads "pass". The largest |d| is 0.00626 b (depth row 18 at 0.166656 d). No item is above b/6. The settlement rows lie
  in −0.0059 to −0.0063 b.
- K″'s booked clock equals K′'s at every chunk (0 chunks differ: the same seeds, names and step counts). The tolerance changed no step.
- K″ − H32″ (descriptive): largest 0.189 b, 0 items above b/3.

## 6. The clock (§3.3, §9-3, §9-4)

Stage A's chain was rebuilt and equals A's stored compact chain and summary. Stage A's 324 inputs are unchanged.

- **(a) the chain:** "agrees" at all 80 chunks.
- **(b) the per-chunk arithmetic:** "holds" at all 80 chunks.
- **(c)** 0 failed solves in the 80 booked and the 188 discarded evaluations; no dump retry; no rung above 0.
- **(d)** accepted.

The reading is "as predicted", for K′ and for K″.

| chunk | carry | seed | cap | first | last full | terminal (clipped) | steps | restores |
|---|---|---|---|---|---|---|---|---|
| 73 | 1.6e-05 | 1.6e-05 | 6.4e-05 | 2.08e-05 | 6.4e-05 | 3.790e-05 (yes) | 66 | 2 |
| 74 | 3.790e-05 | 3.8e-05 | 3.26e-04 | 4.94e-05 | 3.26e-04 | 9.443e-05 (yes) | 69 | 3 |

## 7. The rain-off follow-through (§3.5, §9-6; reported, gating nothing)

| L | K′ | H32′ | H16′ | J2′ |
|---|---|---|---|---|
| chunk 73: sump pond at start | 9.8915 | 9.8918 | 9.8919 | 9.8919 |
| chunk 73: sump pond at end | 0.44936 | 0.43690 | 0.32888 | 0.32888 |
| chunk 74: dry-out cells | 19 | 19 | 19 | 19 |
| chunk 74: deviation field (capture) | −0.44936 | −0.43690 | −0.32888 | −0.32888 |
| chunk 74: trench volume at end | 38.9965 | 39.0504 | 39.0509 | 38.9973 |
| chunk 75: requested source | 8.7766 | 8.7885 | 8.7740 | 8.7604 |
| chunk 75: trench volume at end | 30.6693 | 30.6988 | 30.6058 | 30.5658 |

- **Capture and delivery.** In K′, chunk 75's pending delivery (0.44936 L) equals chunk 74's capture. The sum is 0.0 L, as in H32′.
- **The chunk-73 pond.** K′ − H32′ is +0.01246 L. W4b-2y's frozen R0 /32 → /64 change was +0.01245 L. The start ponds differ by only
  0.00024 L, so the frozen replay's fixed start was nearly K′'s. This is an observation, not a check of the frozen method.
- **The trench volume at the end of chunk 74.** K′ − H32′ is −0.0539 L, and J2′ − H16′ is −0.0536 L. Thus the difference there is the size
  of the radial and network refinement at /16 (descriptive).
- **ψ_far** at chunk 75's start: the largest |K′ − H32′| is 0.00038 m (segment 18, band 0).
- **The dense trench volume** from 0.249984 to 0.291650 d, 121 matched samples, no time mismatch: (K′ − H32′)/b ends at −0.133 (the total)
  and −0.139 (row 8). Inside chunk 74 it reaches −0.287 (the total) and −0.360 (row 8) at about 0.2650 d. Row 8's value is above b/3
  between endpoints. The registered screen reads only the endpoints, so this changes no reading. It is reported because the screen
  cannot see it.
- **The later response,** K′ − H32′ in b: V_F total −0.133, −0.083, −0.056 and depth mean −0.165, −0.110, −0.074 at 0.29165, 0.333 and
  0.375 d.

## 8. The descriptive comparisons (§3.8)

| comparison | changed controls | largest \|d\|/b | items > b/3 | items > b/6 |
|---|---|---|---|---|
| K′ − J2′ | host cap /16 → /64 | 0.621 (depth row 8, 0.29165 d) | 59 | 158 |
| K′ − H16′ | all three, host cap by two halvings | 0.384 (depth row 8, 0.29165 d) | 9 | 127 |
| K′ − H32″ | the joint refinement and the tolerance | 0.189 | 0 | 9 |
| K″ − H32″ | the joint refinement at ×0.0001 | 0.189 | 0 | 9 |

## 9. The predictions (§3.10, §9-8)

| | claim | registered | post hoc | evidence |
|---|---|---|---|---|
| P1 | B passes on its first reading | hit | hit | B: 122 tests, manifest pass |
| P2 | K′ complete | **miss** (D, V) | hit | my D reader (§8-1); E2: D and V pass |
| P3 | the clock as predicted; 5,251 steps; seeds 16 and 38 | hit | hit | §6 |
| P4 | within b/3 at the seven other endpoints | not scoreable | hit | E2: max 0.125 b there |
| P5 | \|R\| ≤ 0.05 L, A6 at every endpoint | not scoreable | hit | +0.00133 L |
| P6 | Newton 8,000–12,500; one-iteration share ≤ 10 % | hit | hit | 10,617; 4.67 % |
| P7 | K″ complete; tolK pass, ≤ 0.05 b | not scoreable | hit | 0.00626 b |
| P8 | every event record within | hit | hit | 80 read, all within, no censoring change, the 15 named within |

The predictions overlap (P2 and P5 both touch the acceptance), so their hits are not independent confirmations. P6's two clauses are not
independent (§9-8).

## 10. The package reading and the decision (§3.9, §5, §9-9)

- **K′ against W‴:** within budget except 42 items; every event record within.
- **The clock:** as predicted, for K′ and K″.
- **K′ − H32′:** registered "incomplete (D)"; post hoc (§8-2) "confirmed at C′ (finite joint check)".
- **K′'s tolerance status:** registered "untested"; post hoc "pass (×0.001 against ×0.0001 at the finest setting)".
- **The decision row:** registered "incomplete"; post hoc "pass / pass", a complete package. The qualifiers: both clocks as predicted;
  M40 and M43 pass on both runs; the events are within.

On the post hoc row, H32′ stays the provisional candidate. One finite joint check on K_fo's schedule supports it, and ×0.001 is screened at
the finest setting. That status rests on a reader corrected after it had failed.

The row does **not** show:
- that each component has converged;
- that the three refinements do not cancel;
- that b/3 is an error bound;
- that the result holds on another schedule.

The dense row-8 excursion inside chunk 74 (§7) is outside what the endpoint screen reads.

**Next (Arik's call):** the row's next step is the coupling-interval package at C′'s physical controls, with all of W4b-2h §9-9's
requirements. The usual step first is a Codex review of this landed package. The prohibition stays: no /128 run with M41′ unchanged, and
no carry floor, without a separately registered rule decision. The 37 host′ exceedances stay historical.

## 11. My errors in this package

1. **The deck gate's key-set rule (§8-1).** I compared every deck with the first deck's key set. The registered E read "incomplete"
   because of it, and the registered P2 is a miss. The tests had one key set, so they could not find the error.
2. **Three test-fixture errors in the first build** (`72164d5`), corrected after the first run of the code: U1 called a stub instead of
   the guard; the integration test compared a seed as a float, not in base units; U10's fake returned its values in the wrong order.
   Two more in the §8-2 build (`f455126`): an integer `**` keyword, and U11 expected an unread P2 where §9-8 gives a readable miss.
3. **The source closure** first included the venv's packages (`04537b0`). A read-only dry run of B found it, before B ran.
4. **F1's launch revision** (corrected in §9-1 before the build): I had shortened W4b-2m's F1 to "launched at `ad47951`".
