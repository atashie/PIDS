# ParFlow on this Mac — native install and local runbook (2026-09-23)

Decision (Arik, 2026-09-23): run the represented-network plan from the Mac only; no more WSL/Docker
round trips. ParFlow v3.15.0 (the release the Docker image ran) is built natively on Apple Silicon.

## Install (done 2026-09-23; reproducible)

```
brew install cmake open-mpi hypre            # gcc 16 (gfortran), Open MPI 5.0.11, HYPRE 3.2.0, OpenBLAS
git clone https://github.com/parflow/parflow.git ~/parflow/src && cd ~/parflow/src && git checkout v3.15.0
cmake -S ~/parflow/src -B ~/parflow/build -DCMAKE_INSTALL_PREFIX=$HOME/parflow/install \
      -DCMAKE_BUILD_TYPE=Release -DPARFLOW_AMPS_LAYER=mpi1 -DHYPRE_ROOT=$(brew --prefix hypre) \
      -DPARFLOW_ENABLE_PYTHON=OFF -DPARFLOW_ENABLE_TIMING=ON \
      -DCMAKE_C_COMPILER=/opt/homebrew/bin/mpicc -DCMAKE_CXX_COMPILER=/opt/homebrew/bin/mpicxx \
      -DCMAKE_Fortran_COMPILER=/opt/homebrew/bin/mpifort
cmake --build ~/parflow/build -j10 && cmake --install ~/parflow/build
# Python side: the project venv (technologies/infiltration-runoff-model/.venv, uv, Python 3.12)
uv pip install --python .venv/bin/python pftools      # the `parflow` module (Run, read_pfb, ...)
```

`~/parflow/install/bin/parflow -v` → `Version : v3.15.0`. Every deck runs as plain Python with
`PARFLOW_DIR=$HOME/parflow/install` set (pftools' `Run.run()` calls `$PARFLOW_DIR/bin/parflow`).

**Verification (2026-09-23):** the B2 column deck (`cases/column_1d.py`, USAGE.md) reproduces the
container's numbers to the digit — IC saturation 0.5631, cumulative infiltration 0.100000 m, full
mass-balance error 2.06e-9 (container 2.1e-9), θ-balance residual 2.89e-6 (container 2.9e-6) — in 1.4 s.

## Run idiom

- Run directories live under `~/parflow-runs/<case>/` (outside the repo, gitignored territory); the
  deck and `pad_geometry.py` are copied there by the drivers; summaries land in `<case>/summaries/`.
- `cd parflow/cases && PARFLOW_DIR=$HOME/parflow/install ../../.venv/bin/python <driver>`.
- Drivers (all resumable, all log wall-clock): `run_reference_set.py` (W0: the 46 reference summaries →
  `--extract` writes `validation/sanity/reference_series/`), `run_g0_local.py` (G0 stages), and the
  cases' own `*_report.py` evaluators with `--root ~/parflow-runs/<case>/summaries`.
- Parallelism: each ParFlow run is serial (P=Q=R=1); run 2–3 decks concurrently on the 10 cores and
  keep `OMP_NUM_THREADS=1`. Runs at the 0.25 m G0 rung (400 k cells) should go one at a time.
- Solver lever policy for reruns: `PF_SUBSTEPS=20` throughout the reference set (the registered
  answer-invariant lever; avoids the ss5 stall pockets), `_pcSMG` where the record needed SMG.

## What replaced the WSL handoff
`scratch/NEXT-SESSION-PROMPT.md` (WSL jobs 1–3) is superseded by this runbook; the plan's §12 log and
the pre-registrations point here. The container idiom in `USAGE.md`/`INSTALL.md` stays as history.
