# Arm C: ATS capability check from documentation (2026-12-14)

**For:** `docs/plans/2026-12-14-architecture-comparison-registration.md` §4, arm C.
**Method:** a search subagent of the reviewer session read the ATS documentation, the GitHub repositories and two papers.
Nothing was installed or run. **The reviewer has not opened the sources itself**; every line below is the subagent's reading
and carries the URL it gave. Items it could not confirm are marked so.

Documentation base: `https://amanzi.github.io/ats/stable/input_spec` (written D below).

## 1. What the goal needs, and what ATS documents

| Need | Finding | Source |
|---|---|---|
| Richards and overland flow in one implicit solve | Yes. Diffusion-wave overland flow is assembled into the subsurface operator; pressure and flux are continuous at the surface. An operator-split variant also exists | D/process_kernels/mpcs/multiple_domain.html; Coon et al. 2020, Adv. Water Resour. 144:103701 |
| Variable horizontal resolution | Yes in principle. Cells are arbitrary polyhedra read from Exodus II; a 2-D polygon mesh is extruded with variable layer thickness by `meshing_ats` | D/mesh.html; `tools/meshing/meshing_ats/meshing_ats.py` in `github.com/amanzi/ats` |
| Refinement to 0.05 m beside a trench | **Unconfirmed.** The mesh tools default to watershed tolerances (1 unit minimum node spacing). No published example at this scale was found | Watershed Workflow documentation, mesh page |
| Variable time step | Backward Euler; the step is changed by the nonlinear iteration count. An error-based controller is "under development" | D/math/time_integrators.html |
| Wetting of a dry surface | A dedicated globalization option ("damp and cap the water spurt"); the solver recommended for hard problems is NKA with backtracking | D/process_kernels/mpcs/globalization.html; D/math/nonlinear_solvers.html |
| A feature with its own storage and exchange (trench, drywell) | **No.** There is no pipe, channel or well component. Tile drains are a Hooghoudt sink routed to a ditch, without storage. Culvert, pump and gate sources exist in the source tree, undocumented | D/process_kernels/physical/flow.html; Rathore et al. 2024, WRR, doi 10.1029/2023WR035993; `src/pks/flow/constitutive_relations/sources` |
| Adding such a feature without C++ | **Unconfirmed, probably no.** A pressure-dependent sink can plausibly be built from XML evaluators; a new stored unknown with its own balance needs C++ and a rebuild | `https://amanzi.github.io/ats/dev/input_spec/state/generic.html` |
| Conductivity contrast of 4 to 6 orders | **Unconfirmed either way.** No guidance and no reported limit | |
| Depression storage, dual permeability | Not documented; the dual-media page is a stub | D/process_kernels/mpcs/multiple_domain.html |
| Cost at plot scale | **No published figure.** The only timing found: a 10,000-cell demonstration takes about 20 minutes on a laptop with a debug build | `https://amanzi.github.io/ats/dev/ats_demos/04_integrated_hydro/integrated_hydro.html` |

Practical: BSD 3-clause licence. Latest release 1.6.0 (2025-07-25). A Docker image with an arm64 tag exists (`metsi/ats`, about 1.75 GB);
a source build is described as 10 to 20 minutes on a fast workstation, with no mention of Apple Silicon.

## 2. Reading

1. ATS already does what arm B sets out to prototype for the soil and the surface: one implicit system on a mesh that can be fine
   near a feature and coarse elsewhere. It therefore fits the variable-grid part of the goal better than ParFlow does.
2. It has no represented feature. In ATS a trench is either **meshed** (cells of the trench's width, fill as a material) or
   **written in C++** as a new component. The represented-network idea does not carry over without development.
3. Nothing found says whether it is robust or affordable for centimetre cells, sharp fronts into dry clay and storm forcing.
   Its users work at watershed scale. This can only be settled by a run.

## 3. What a run would test

One case is enough for a first look: **C3 (loam trench) with the trench meshed**, on the 3 m x 4 m box, refined beside the trench.
It gives the registration's four measures for a resolved-feature route in a monolithic host: completes or not, error against
the reference, wall time, behaviour under a halved step limit. The Docker image makes the install cheap; the mesh is the work.
Estimate, unmeasured: 2 to 4 days. Whether to do it is Arik's decision (registration §4).
