# PIDS Forward-Model — Strategy Reset & Resolved-Feature Plan (2026-06-30, rev. 3 — post-Codex ×2)

> **★★ MAJOR PIVOT (Arik, 2026-07-01): ParFlow-PRIMARY — the in-house engine is retired for this endeavor.**
> After W0 + a cross-code head-to-head, the in-house model lost its justification: it cannot resolve features
> (W0a collapse), its instant-saturation abstraction is conservation-fragile (H2H: 5% wet / 3% trench), its
> operator-split baseline has no clean converged absolute (the ~24pp gap + calibrated route_substeps), and its
> speed edge is modest. ParFlow does all of it — resolves the feature (analytic Jac + tol 1e-6), grid-converges
> (0.909→0.908), and carries published pedigree. **NEW PLAN: implement PIDS features directly in ParFlow as
> resolved high-K zones; ParFlow owns the converged baseline + the feature sweeps.** The workstreams below are
> REFRAMED (W1 = ParFlow converged baseline [mostly done]; W2 = parameterized ParFlow feature decks, not the
> in-house instant-saturation productionization; W3 = credibility via ParFlow's own convergence + pedigree +
> the hand-calc bound + an OPEN question on the independent second-code cross-check; W4 = pftools sweeps;
> W5 = retire in-house feature layer + docs). Binding record `validation/sanity/H2H_delta_accuracy__2026-07-01.md`.
> **NEXT = settle the credibility-independence question, then W2 (ParFlow feature decks).**
>
> **★ W0 DE-RISK COMPLETE (2026-07-01) — PROCEED.** Both prongs answered (record
> `validation/sanity/W0_derisk__2026-06-30.md`): **W0a RED** (in-house brute-force resolved material zone
> confirmed dead — root cause = operator-split + no specific storage, not resolution/edge/Jacobian → use the
> validated instant-saturation model). **W0b PASS** (ParFlow carries the one fully-independent resolved
> reference — runs the ~5838× contrast to completion in BOTH flat and stringent convergent regimes where the
> in-house solver collapses; flat partition grid-converged 0.909→0.908) **with two documented non-fatal
> caveats: it needs the analytic Jacobian + a standard `ResidualTol=1e-6`** (both *numerical* settings, not
> tuned physical parameters — the "no fitted coefficient" posture holds; ParFlow is "mature-code + expert-but-
> standard solver settings," not turnkey). No strategy-gate escalation triggered. Owed as W1 follow-ups: a
> convergent-regime grid-convergence ladder + a flat-case re-run at 1e-6. **NEXT = W1 (converged baseline).**
>
> **For reviewers (Arik + Codex):** STRATEGY + PLAN document for review — **not** a bite-sized execution plan.
> W0 is done (above); W1–W5 proceed pending Arik's go-ahead. Approved workstreams get TDD-expanded via
> `superpowers:writing-plans`.
>
> **Rev. 2 changelog (after the first Codex adversarial review):** the earlier draft aimed to *brute-force
> resolve* the feature in-house and treated its solver "stall" as an open question. The binding record
> (`validation/sanity/feature_runoff_dt_convergence__2026-06-29.md`, PM6–PM7) shows that is **already
> falsified**: the brute-force high-permeability material zone **stalled on the operator-split solver at
> realistic 0.15 m size in clay** (time step collapsed by ~4 orders of magnitude — mindt 5.6e-8 in model time
> units vs. the baseline's 6.3e-4), and the permeability-cap mitigation is
> explicitly marked **"Dead"** (30×/100×/300×/full contrast all failed). The **−21 % trench result was the
> instant-saturation model, not the material zone** — the draft conflated them. This revision pivots
> accordingly and adopts the review's other fixes (see §13).
>
> **Rev. 3 changelog (after the second Codex pass):** the pivot held; refinements only. (1) "three independent
> lines" → **"three complementary lines"** — legs 1 (hand-calc) and 3 (in-house) share the instant-saturation
> physics, so only leg 2 (ParFlow) is *fully independent*; credibility hinges on it. (2) **W0b tightened**
> (predeclared rungs/tolerances, cell-counts across the feature, a *coupled* hillslope rung, an upfront
> grid-capability/cost check). (3) A **ParFlow failure is now a strategy gate, not a soft fallback** (§6/§11).
> (4) The effective-conductance match is fixed on an **isolated diagnostic and frozen before a blind runoff
> comparison** (§8/W3). (5) Predeclared sensitivity ranges/criteria (§7); a cheap engineering-practice sanity
> check (§8/W3); units fixed above.
>
> **Plain-language commitment:** rationale is written to be read without a numerical-methods background;
> §4 is a mini-glossary; specs gloss terms on first use.
>
> **Supersedes / reframes:** this supersedes the `2026-06-29-resolved-feature-convergent-3d-scope.md`
> (its "resolve as high-K material zone" target is the now-falsified path) and reframes
> `2026-06-30-intake-head-feature-next-steps.md` (its IntakeHead productionization becomes Workstream 2 here,
> under a credibility + ParFlow-reference architecture).

---

## 0. TL;DR

Months of failure to put PIDS features in the in-house model were **all in one sub-approach** — representing a
feature as an infinitely-thin line with a *tuned exchange coefficient* — which the numerical-methods
literature confirms is a known-hard, "poorly-identifiable" problem that mature codes spent person-decades
hardening. That approach is abandoned.

The **brute-force alternative** (put real coarse-sand soil in the feature and let the physics resolve it) is
**also not viable in the in-house engine** — verified: it stalls the solver at realistic size in clay, and
capping permeability is a dead end. So the in-house engine uses the **validated instant-saturation model**: a
high-permeability feature saturates near-instantly, its interior is held at saturated pressure, and water
disperses out by **fully-resolved Darcy flow with no fitted exchange coefficient**; it carries a storage
volume and only takes in water it captures. This is stable, conserving (0.22 % for a single feature; a labeled
~3 % residual at the dense-trench extreme), runoff-reducing, and is what produced the −21 % trench result.

Under a **credibility-first** goal, that in-house model is validated by **three complementary lines that must
agree on the runoff/infiltration partition — only one of which is *fully independent* of the in-house
physics:** (1) a hand-calculation bound, (2) a **fully-resolved reference run in ParFlow** (the code built for
high-contrast subsurface — it may resolve what our operator-split engine cannot; **this is the one fully
independent line**), and (3) the in-house model itself. Then the trusted in-house model becomes a **parametric workhorse**
for feature-design sweeps whose response curves feed a future, separate, simpler subwatershed model.

The single make-or-break unknown — *can ParFlow carry the resolved-reference role?* — is settled by a **quick
go/no-go experiment (W0) before anything else is built.**

---

## 1. Why this reset (what the review found)

**The in-house asset is real.** ~4,900 lines of production physics + ~8,700 lines of tests (~274 tests). The
coupled surface+subsurface engine (both the monolithic and the sequential/operator-split couplings) is
production-grade and already cross-benchmarked against ParFlow — at rough parity with off-the-shelf codes for
the core physics.

**Every repeated failure lives in one component:** representing a feature as a **sub-grid embedded 1-D
conduit** with a tuned line↔soil exchange coefficient. ~4 architectures, ≥2 over-claim-and-retract cycles,
tripping the "3+ distinct failures → question the design" rule.

**The literature says that failure was structural.** A sub-grid line source in a coarse cell carries a
mathematical singularity (a logarithmic blow-up) that makes the solver inherently ill-behaved; the
exchange/conductance coefficient it needs is documented as "poorly identifiable and calibration-sensitive" —
a primary uncertainty even inside mature codes (MODFLOW-CFP, HydroGeoSphere). Re-deriving that coupling solo,
inside a nonlinear unsaturated host, was the trap.

**Both original reasons for building in-house have since evaporated.** The 2026-06-04 build decision was driven
by the two highest-weighted requirements — a "reverse one-way catch-valve" device and the 1D-in-3D embedding.
The catch-valve became "insurance, not the core" within days; the embedding was retired (06-29/06-30).

**Off-the-shelf landscape (for the record):**
- **No open off-the-shelf code** natively does "discrete embedded conduit inside 3-D Richards + coupled
  overland." **HydroGeoSphere** is the only mature native option — but **commercial (~$11k/yr) and closed**,
  weakening an open-reproducibility story; automation is via input decks, not Python.
- For a **resolved-material** representation, **ParFlow** (which we already benchmark against) and **ATS/Amanzi**
  both apply — and ParFlow's Newton-Krylov/multigrid solver is built for high-contrast subsurface, so it is the
  natural candidate to run the fully-resolved feature reference.
- **MODFLOW 6** = gold-standard credibility + Python (FloPy) but is **not** Richards and has no overland sheet.
- **Engineering practice** designs drainage features with **SWMM-LID** and **DRAINMOD** (simple, conceptual),
  *not* full 3-D Richards — which is why the **future** subwatershed model is the right place to drop fidelity,
  and why full physics is reserved here for per-feature assessment/optimization.

---

## 2. Strategic decisions (locked with Arik, 2026-06-30)

1. **Primary goal = credibility / proof** (patent claims C-001 lateral conveyance, C-004 conveyance ≫
   percolation; for investors / the issued patent / regulators / scientific cross-checkability). Few cases,
   high rigor.
2. **Engine strategy = in-house model is primary; ParFlow is a one-time independent reference.** Credibility
   = cross-code (and cross-representation, and cross-method) agreement, not engine novelty. ParFlow is not in
   the per-run loop.
3. **Optimization layer = parametric sweeps now, formal optimizer later.**
4. **Feature representation (revised) = the validated instant-saturation + storage model in-house; brute-force
   resolution is relocated to ParFlow as the reference.** (The in-house brute-force material zone is verified
   non-viable — §5.)
5. **Out of scope for this endeavor:** the empirical subwatershed-scale runoff model (separate, simpler, future
   tool that this feeds); a formal optimizer; buying HydroGeoSphere (optional future regulatory-pedigree add).

---

## 3. The credibility thesis (the one sentence everything serves)

> *A PIDS feature — represented with **no fitted exchange coefficient**, and with its few modeling parameters
> frozen before outcomes are seen — measurably shifts the runoff/infiltration partition in the physically
> correct direction (C-001, C-004), and **three complementary lines of evidence agree on the magnitude** — a
> hand-calculation, the in-house model, and (the one fully independent line) a fully-resolved run in an
> independent code — within a stated tolerance, on **converged** numerics.*

Each clause kills an objection:
- **"no fitted exchange coefficient"** → kills *"you tuned a coefficient."* (Why the embedded conduit is out.)
- **"three complementary lines agree"** → kills *"it's an artifact of your code / your representation / it's
  not physical"* — with ParFlow (the one fully independent line) doing the heaviest lifting. (§8/W3.)
- **"converged"** → kills *"the number is still moving."* Today the baseline partition drifts (routed/rainfall
  0.185 → 0.352 → 0.374); a credibility headline needs it pinned (§8/W1).

**Deliverable:** a short reproducible **validation note + open figure/notebook** showing, on **two** flagship
cases (one infiltration tunnel, one lateral trench), that the hand-calc, the ParFlow-resolved reference, and
the in-house model agree on the partition shift, on converged numerics, with the mechanism (lateral
conveyance; vertical percolation) visible in the saturation fields.

---

## 4. Plain-language terms (read once)

- **State variables** — saturation (0 dry … 1 full) and pressure/suction head at each point.
- **Soil-property curves** — how easily water flows / how much it holds vs. wetness; they go infinite at
  exactly dry and exactly full. The model already caps saturation just below full and just above dry so those
  infinities are never evaluated (Arik's "hard limits on state variables" — already implemented).
- **Mesh / cells** — smaller cells where things change sharply (a wetting front, a feature edge) let the solver
  resolve the change instead of oscillating (Arik's "fine-tune the mesh spatial dimensions" — already done near
  the surface; a feature needs the same locally).
- **Brute-force resolution ("material zone")** — put the feature's actual high-permeability soil in the mesh
  and resolve it dynamically. Purest, but **verified to stall the in-house solver** at realistic size (§5).
- **Instant-saturation model** — the feature saturates near-instantly (it's very conductive), so its interior
  is treated as held at saturated pressure; water leaves it by fully-resolved Darcy flow; it carries a storage
  volume and only takes in captured surface water. The **validated in-house representation.**
- **The "stall"** — very-high-permeability fill next to near-watertight clay forces ever-tinier time steps
  until a run never finishes. Not an infinity, not just oscillation — a *speed* failure of the solver.
- **ParFlow** — a mature, open, independent watershed code with a solver built for high-contrast subsurface;
  our candidate for the fully-resolved feature reference.

---

## 5. The two representations — and why the in-house one is the instant-saturation model

This distinction is the heart of the revision (the earlier draft blurred it):

| | **Brute-force material zone** | **Instant-saturation + storage** |
|---|---|---|
| What it is | real coarse-sand soil resolved in the mesh | interior held at saturated pressure + storage bookkeeping; dispersal = resolved Darcy |
| In-house status | **stalls** at 0.15 m in clay on the operator-split solver (mindt 5.6e-8); K-cap 30–300× **"Dead"**; diagnosis = coarse-sand curve under ponding, so refinement unlikely to rescue | **validated**: stable, conserves (0.22 % single feature), correct-sign, produced the −21 % trench |
| Fitted exchange coefficient? | none | **none** (dispersal is resolved Darcy) |
| Other modeling parameters | fill curve, interface grading | pin-closeness-to-saturation, storage-fill law, storage capacity — *defensible, not fitted* (§7) |
| Physical status | most literal | a standard idealization (instantly-saturating conduit / prescribed-head drain) — arguably *more* honest than pretending to resolve a gravel trench's guts |

**Conclusion:** the in-house engine uses the **instant-saturation model**; the **brute-force material zone is
relocated to ParFlow** (built for the contrast) as the fully-resolved reference that validates the abstraction.
One residual in-house lever for brute-force (higher refinement + a graded edge) is untested and is given a
strict time-boxed last look in W0 — expected to fail, run only so we can honestly say we exhausted it.

---

## 6. Numerical foundation & what is settled vs. open

Settled (already in the engine): the two robustness pillars Arik named — **cap the state variables** (kills the
soil-curve infinities) and **refine the mesh locally** (kills oscillation) — are implemented and make the base
solver and the instant-saturation feature stable.

Open (the make-or-break): **can ParFlow resolve a 15 cm feature — given its structured grid (local x/y
refinement may be limited, possibly forcing a globally fine, costly grid) — and run the ~5800× contrast stably
to a grid-converging partition, including in the coupled hillslope?** If yes, it carries the *one fully
independent* validation line. **If no, that is a strategy gate, not a soft fallback** (§11): the credibility
thesis as written loses its independent 3-D reference, and we escalate to Arik to choose among (i) an
independent commercial code (HydroGeoSphere), (ii) reducing the claim to "engineering plausibility" anchored on
the hand-calc + in-house tractable-case resolved evidence (2-D + clean-box, which already match the
instant-saturation model), or (iii) pivoting to a simpler empirical/design model with 3-D as illustrative
support. **W0 settles this first.**

---

## 7. Parameter provenance & the "no fitted coefficient" claim (per Codex)

The claim is **"no fitted exchange coefficient,"** not "knob-free." Every input is classified in a
**provenance table** shipped with the validation note, in three buckets:
- **Design / measured** — feature geometry (depth, width, spacing, orientation), fill grain-size → permeability
  (from a pedotransfer relation), soil van-Genuchten parameters. These are *inputs*, not fudge factors.
- **Numerical regularization** — the air-entry/residual caps, the near-surface mesh package, the graded
  interface. Standard, documented, applied identically to baseline and feature.
- **Modeling settings (sensitivity-tested)** — pin closeness-to-saturation, storage-fill law, storage capacity
  (`PIN`, `FILL_POWER`, `Vcap` in the prototype). **Frozen before outcomes are seen**, with **predeclared
  variation ranges and a predeclared pass criterion** (e.g. the partition moves < X percentage points across
  each parameter's stated range — "reasonable variation" is too soft to be a gate); a one-at-a-time sensitivity
  sweep then tests it. If any materially swings the answer, that is disclosed, not hidden.

---

## 8. Workstreams

### W0 — De-risk: confirm in-house brute-force is dead, and probe ParFlow (IMMEDIATE go/no-go; ~1 day)

Two strict, time-boxed prongs:

**(a) In-house brute-force — the honest last look (~half day; expected RED).** Reproduce the known stall
(`_resolved_convergentV.py` material mode, clay, 0.15 m, coarse sand Ks≈864, convergent-V, operator-split) at
the ONE untested condition: **higher refinement (≥3–4 cells across the feature) + a graded permeability edge**
(not the falsified permeability *cap*). Predeclared expectation: it still stalls (the diagnosis is
constitutive-curve stiffness, which refinement does not cure). Purpose: so the credibility narrative can state
"we rigorously established our engine cannot resolve it" rather than assume it. **Green here would be a welcome
surprise, not the plan's dependency.**

**(b) ParFlow feasibility — the real make-or-break (~half day, may need more).** Two predeclared questions:
- **Grid capability + cost:** confirm ParFlow can actually place the resolution a 0.15 m feature needs (≥3–4
  cells across it). Its grid is structured — if local x/y refinement is limited, resolving the feature may
  force a globally fine, expensive grid; establish the cell count and runtime *before* trusting any result.
- **Resolved partition, predeclared bar:** on clay, one storm, run a grid-convergence ladder with **predeclared
  rungs** (cell counts across the feature, e.g. 2 → 4 → 8), **predeclared solver + mass-balance tolerances**,
  and **at least one rung in the actual coupled convergent-V hillslope geometry** (not only an isolated clean
  box — ParFlow may pass the easy resolved-physics problem yet fail the coupled runoff partition). **Pass** =
  no solver failure; runoff partition change **< 1 pp between the two finest rungs**; mass balance within the
  predeclared tolerance. **Fail** = any of these unmet.

**Decision rule:** **Pass** → ParFlow is the resolved reference; in-house instant-saturation is the workhorse;
proceed. **Fail** → **strategy gate to Arik** (§6/§11 options), *not* a quiet fallback to the same deliverable.

**Anti-false-green guard:** both prongs run at *realistic* 0.15 m size in the *stiffest* soil (clay) — the exact
conditions where the collapse appeared. Easy cases do not count.

### W1 — Converged baseline (~1–2 days; predeclared gate)

Pin a baseline runoff/infiltration partition that stops drifting. **Gate (predeclared):** the runoff fraction
changes **< 1 percentage point** under both timestep refinement and near-surface mesh refinement (Richardson-
style trend where possible), folding in the documented near-surface mesh package. **All feature-vs-baseline
comparisons use an identical fixed timestep schedule** (the record shows adaptive-timestep path divergence
corrupts the delta — the "material-zone trap"). No feature comparison is trustworthy until this passes.

### W2 — Productionize the instant-saturation model, parameterized (~2–4 days; TDD)

Promote `IntakeHeadFeature` from `scratch/` into `pids_forward/physics/`, design knobs exposed (depth, width,
spacing/count, orientation, fill grain-size→permeability) for W4. TDD gates:
- **Reduce-to-baseline:** no feature added ⇒ bit-identical to the current engine.
- **Conservation:** single feature |balance| < 1 % (single-feature reference is 0.22 %).
- **Correct-sign (stop condition):** a feature **reduces or is neutral** on runoff vs. baseline at matched
  settings. **Any increase halts work and re-opens investigation** — it is not "impossible by construction."
- **Retry-safety / storage bounds** and **full suite green.**
- Ship the **parameter-provenance table (§7)** and a **sensitivity sweep** over the modeling settings.

### W3 — Three-legged flagship validation (~4–7 days; the trust layer)

**Two flagship cases** (required, not optional): a **vertical infiltration tunnel** and a **lateral shallow
trench/conveyance** feature. Clay for the stress/credibility case; loam as a check if clay is too
numerically-dominated. One design storm, converged numerics from W1. For each, the partition shift must be
corroborated by all three lines — noting legs 1 and 3 share the instant-saturation physics (mutually
corroborative), while **leg 2 (ParFlow) is the one fully independent check**:
1. **Hand-calc bound** — a water-budget/sorptivity estimate of single-feature intake (record already has
   ~110 L per meter of feature in clay). No solver.
2. **ParFlow resolved reference** — the fully-resolved feature (from W0b), with its grid-convergence ladder;
   report the **asymptotic** partition.
3. **In-house instant-saturation model** — same geometry, soil, forcing, boundary treatment.

**Apples-to-apples protocol (per Codex):** fix the **effective-geometry / effective-conductance** match on an
**isolated diagnostic unit test** (same head drop, same feature geometry → compare flux), **frozen before any
hillslope runoff run**, then compare the coupled runoff **blind** — so the match cannot be tuned to the runoff
answer. Report **both** the unmatched physical-geometry result **and** the matched effective-geometry result if
they differ materially, on **both** the absolute partition **and** the feature-vs-baseline delta. **Gate:** the
lines agree within a **stated tolerance** (target: a few %); the mechanism matches visually.

**Cheap engineering-practice sanity check (per Codex):** additionally confirm the single-feature intake is in
the ballpark of a standard design-tier estimate (SWMM-LID infiltration-trench / DRAINMOD-style) — an
order-of-magnitude "does this look sane to a practitioner" guard, not a validation line.

### W4 — Parametric sweeps → response curves (~2–4 days + compute; the workhorse)

**Conditional on W3 passing + a signed validation note.** Sweep the design knobs **in the in-house model only**
(fast, scriptable), per use case → response curves (*design → partition*): soils (sand/loam/silt/clay) × storms
(small/large) × geometry, per archetype. Readouts: infiltration archetype = fraction moved to deep infiltration
vs. runoff; drainage archetype = fraction conveyed laterally vs. infiltrated locally vs. runoff. **These curves
are the hand-off to the future subwatershed model.** Every result carries its label (§13).

### W5 — Retire dead code + fix the architecture docs (~0.5–1 day; do early)

- Deprecate/remove the retired embedded-feature code (`feature.py`, `wi_exchange.py`, `sorptive_closure.py`)
  and clearly mark the brute-force material-zone path superseded, so neither is rebuilt.
- Rewrite `forward-model/README.md` §3/§4.4 and the `2026-06-04` architecture design: they still call the
  sub-grid 1D-in-3D embedded vector "the core representation" — false, and a **credibility liability**. Replace
  with the instant-saturation representation + the ParFlow-reference posture.
- Note the re-evaluation in `DECISION-model-selection.md` (both original in-house justifications collapsed;
  instant-saturation + ParFlow-resolved-reference is the current posture).

---

## 9. Sequencing & gates

```
W0 (a: confirm in-house brute-force dead   b: ParFlow feasibility)
     │
     ├─ W0b PASS ─▶ ParFlow = resolved reference; in-house instant-saturation = workhorse
     └─ W0b FAIL ─▶ escalate to Arik (resolved-reference leg missing; weaker 3-D story)
                    │
W1 (converged baseline, predeclared gate) ──┤  (can start in parallel with W0)
                                            ▼
W2 (productionize instant-saturation, parameterized, TDD + provenance/sensitivity)
                                            ▼
W3 (three-legged flagship validation ×2)  ── GATE: hand-calc + ParFlow-resolved + in-house agree ─▶ trust
                                            ▼
W4 (parametric sweeps → response curves)  ──▶ hand-off artifact for the future subwatershed model
W5 (docs/code cleanup) — early, off critical path
```

## 10. Rough effort (honest; sequential focused-work days)

W0 ~1 · W1 ~1–2 · W2 ~2–4 · W3 ~4–7 (ParFlow reference is the variable) · W4 ~2–4 + compute · W5 ~0.5–1.
**≈ 2–4 weeks of focused work to the credibility deliverable (through W3);** sweeps (W4) follow.

## 11. Risks & fallbacks

- **ParFlow can't carry the resolved reference (primary risk now).** Settled by W0b first. This is a **strategy
  gate, not a soft fallback**: it removes the *only* fully-independent validation line, so the credibility
  thesis as written is unsupported. Escalate to Arik to choose (i) HydroGeoSphere (independent commercial
  code), (ii) reduce the claim to "engineering plausibility" (hand-calc + in-house tractable-case resolved
  evidence), or (iii) pivot to a simpler empirical/design model with 3-D as illustrative support.
- **In-house abstraction disagrees with the resolved reference in 3-D convergent settings.** A real possibility
  (only simpler cases validated so far) — and a finding, not a paper-over. Surfaces at W3.
- **Conservation ~3 % at the dense-trench extreme** (single feature 0.22 %). Known wart; exact two-pass fix
  exists but is deferred (Arik's call) — accept and label at the extreme, or build the fix if a deliverable
  needs it.
- **Sweep runtime (W4).** Subset the extremes first (sand/clay × small/large), expand as runtime allows.
- **Over-claiming (the historical failure mode).** §13 labeling discipline; the credibility headline is *only*
  the converged, three-leg-agreeing flagships.

## 12. Explicitly NOT doing

- No sub-grid line embedding; no fitted exchange/conductance coefficient (the retired hardened-wheel path).
- No in-house brute-force material zone as the workhorse (verified non-viable; one time-boxed last look only).
- No formal optimizer this endeavor (sweeps only).
- No subwatershed-scale model this endeavor (separate future tool; this feeds it).
- No HydroGeoSphere purchase (optional future regulatory-pedigree add).

## 13. Validation-labeling discipline (per Codex — the anti-over-claim guard)

Every reported number carries an explicit label: **converged** vs. **matched-timestep-only**;
**same-representation** vs. **cross-representation** comparison; **single-feature** vs. **network-extreme**
(with its conservation error). No claim is promoted past its gate. "Reduces runoff" is a *result to be earned
per case*, and any runoff **increase** is a stop-and-investigate condition, never assumed away.

## 14. Open questions for review (Arik + Codex, rev. 2)

1. Is W0b (ParFlow feasibility) the right make-or-break, and is its pass/fail (stable + grid-converged
   partition) the correct bar? Is a short grid ladder enough, or does it need the full flagship geometry?
2. Is the effective-geometry/effective-conductance matching protocol (W3) sufficient to make "the resolved
   reference and the abstraction agree" genuinely apples-to-apples, or is there residual ambiguity a reviewer
   could exploit?
3. Is the instant-saturation model's "no fitted exchange coefficient + frozen modeling settings + sensitivity
   sweep" (§7) an airtight credibility posture, or is there still an attackable degree of freedom?
4. If W0b fails (ParFlow can't resolve it either), is the fallback (in-house tractable-case resolved evidence +
   hand-calc) credible enough on its own, or does that failure mode warrant a different plan?
5. Anything in the sequencing that still risks the over-claim/retract pattern?
