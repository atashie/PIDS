# Canonical ParFlow cases — reproduce, then embed PIDS features

**Why this exists.** Every PIDS-on-ParFlow result so far has been on our own synthetic
tilted-V constructions. This directory runs **ParFlow's own published, community-validated
cases** unmodified on our image (the credibility-independence step from the 2026-07-01
strategy reset), and then embeds PIDS features into them. The point: "not our toy geometry."

## Cases

| Deck | What it is | Grid | Forcing |
|---|---|---|---|
| `overland_tiltedV_KWE.py` | Kollet–Maxwell 2006 tilted-V overland benchmark | 5×5×1 (thin skin) | heavy rain → recession |
| `LW_var_dz.py` | **Little Washita** watershed, pure-ParFlow | 45×32×6 var-dz, 1 km | constant 100 mm/y recharge |

Both fetched from `github.com/parflow/parflow` `test/python/`. The Little Washita slope inputs
(`input/lw.1km.slope_*.10x.pfb`, from the repo's `test/input/`) are committed here because the
install image does not carry the source tree.

## Modifications from pristine (IO/harness ONLY — physics is verbatim)

- **tilted-V:** `runcheck = 0` — disables the built-in bit-exact comparison against
  `../correct_output` (cross-version fragile; we reproduce via the physical hydrograph instead).
- **LW_var_dz:** (1) slope files copied from local `input/` instead of `$PF_SRC/test/input`
  (absent in the install image); (2) the bit-exact comparison harness and the trailing
  `rm(output_dir)` are disabled so outputs persist for analysis. The subsurface is a seeded
  TurnBands random field that will not reproduce bit-for-bit across ParFlow versions anyway.

## Run pattern (Docker-in-WSL, literal paths)

```bash
# stage deck + inputs into a WSL run dir, mount it as /data, run with pfpython
docker run --rm -v /root/parflow-runs/canonical/<case>:/data \
  --entrypoint pfpython parflow/parflow:latest /data/<deck>.py
```

Analysis (also via `--entrypoint pfpython`, reads the `test_output/` pfb):
`tv_hydro.py` (tilted-V storage/outflow hydrograph), `lwvdz_check.py` (LW drainage-state check).

## Status

- **Stage 1a — tilted-V reproduction: DONE** (6/6 solver configs solve; textbook rise→peak→recession
  hydrograph; V-shaped ponding). See `validation/sanity/canonical_reproductions__2026-07-09.md`.
- **Stage 1b — LW var_dz reproduction: DONE** (real LW topography; recharge builds storage + ponds
  the stream network; physical saturation field).
- **Stage 1c — LW CLM flagship:** pending.
- **Stage 2 — embed PIDS features + rerun:** pending (design fork: PIDS features are sub-grid at
  LW's 1 km resolution — representation vs local refinement to be decided).
