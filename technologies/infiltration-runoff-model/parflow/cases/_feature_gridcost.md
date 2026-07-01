# W0b Task B0 — ParFlow grid-cost reconnaissance (2026-06-30)

Cheap feasibility pre-check for the make-or-break W0b probe: can ParFlow resolve a 0.15 m high-permeability
feature? ParFlow's grid is **strictly uniform** (verified: B5 `coupled_hillslope_3d.py` sets a single
`ComputationalGrid.DX/DY/DZ`; no `dzScale`/`VariableDz`; no local horizontal refinement). So resolving a
0.15 m feature forces a **globally fine grid**: `DX = DY = 0.15 / cells_across` over the ENTIRE domain.

**Feature modeled:** vertical infiltration tunnel, 0.15 m × 0.15 m footprint, ~1.4 m deep (a shaft → must be
resolved in BOTH x and y). Rungs: cells-across ∈ {2, 4, 8} → DX=DY = {0.075, 0.0375, 0.01875} m.

## Cell counts (NZ≈16 vertical layers)

**Isolated single-feature box — 2.0 × 2.0 × 1.5 m (B2 ladder):**

| across | DX=DY (m) | NX | NY | NZ | total cells | ≤5×10⁵? |
|---|---|---|---|---|---|---|
| 2 | 0.075   | 27  | 27  | 16 | ~11,700 | ✓ |
| 4 | 0.0375  | 54  | 54  | 16 | ~46,700 | ✓ |
| 8 | 0.01875 | 107 | 107 | 16 | ~183,000 | ✓ |

**Coupled convergent-V — 4.0 × 5.0 × 1.5 m (B3 rung):**

| across | DX=DY (m) | NX | NY | NZ | total cells | ≤5×10⁵? |
|---|---|---|---|---|---|---|
| 2 | 0.075   | 54  | 67  | 16 | ~58,000  | ✓ |
| 4 | 0.0375  | 107 | 134 | 16 | ~229,000 | ✓ |
| 8 | 0.01875 | 214 | 267 | 16 | ~914,000 | ✗ (over budget) |

## Verdict — gate (i) GRID COST

**Cell count: PASS.** The full isolated ladder (2/4/8 across ≈ 12k/47k/183k) and a modest coupled
convergent-V at ≤4 cells across (~229k) all fit under the 5×10⁵-cell ceiling. The coupled 8-across rung
(~914k) exceeds it, so the coupled convergence check caps at 4 cells across (still ≥3 → meets the "≥3 cells
across" requirement).

**Runtime: OPEN — the real risk.** Cell count is necessary, not sufficient. A ~2×10⁵-cell **transient**
coupled Richards+overland run in single-node Docker could be minutes to hours; the ≤~30 min/run half of the
cost gate can only be judged from an actual run. **B1's coarsest run is the first runtime data point; B2's
ladder records wall-clock per rung.** If the coarsest coupled run already blows past ~30 min, that trips the
cost gate → strategy gate to Arik.

**Run path: LIVE.** `parflow/parflow:latest` present (image `ac194a197952`, 3.44 GB); Docker daemon UP in WSL2.

## Cross-model note (flag for W3, not blocking)

The ParFlow B5 deck sets `SpecificStorage = 1.0e-6`, i.e. it models compressibility; the in-house engine
**deliberately ignores Ss** (unconfined, no storage term — project assumption). The Ss term adds a
time-derivative that regularizes the near-saturated response, so ParFlow may **stably resolve the ~5800×
high-K contrast that the in-house solver cannot** — which is exactly the resolved-reference role W0b is
probing. It also means the W3 apples-to-apples comparison must acknowledge this constitutive difference
(either set Ss→small in ParFlow, or document it).

**Next:** proceed to B1 (adapt the B5 deck with a coarse-sand feature zone; run the coarsest rung — first real
runtime + stability data).
