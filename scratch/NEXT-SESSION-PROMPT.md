# SUPERSEDED 2026-09-23 — execution moved to the Mac (native ParFlow). See
# technologies/infiltration-runoff-model/parflow/LOCAL-MAC.md. Kept for the job list only.

# Next-session prompt — WSL/ParFlow machine: W0 series extraction + G0 host-skin gate (2026-09-23)

Paste the block below into a Claude Code session ON THE WINDOWS/WSL MACHINE (the one with Docker +
`parflow/parflow:latest` and the `/root/parflow-runs/` run directories). The Mac session that wrote
this cannot reach that box. Plan: `technologies/infiltration-runoff-model/docs/plans/2026-09-23-represented-network-plan.md`
(rev. 3; §12 = execution log). Memory index has the working agreement (`pids-represented-network-execution`).

---

```
Resume the PIDS represented-network plan (rev. 3, 2026-09-23) on the WSL/ParFlow machine. Two jobs,
in this order, each committed separately; stop for Arik's review after each.

JOB 1 — W0: extract the reference time series from the existing ParFlow summaries.
  cd /mnt/c/Users/arikt/Documents/GitHub/PIDS && git pull
  cd technologies/infiltration-runoff-model/parflow/cases
  /root/miniforge3/envs/pids-fem/bin/python -m pytest -q          # expect 130+ green (incl. the new extractor tests)
  find /root/parflow-runs -name 'trench_*.npz' | sort > /tmp/summaries.txt; wc -l /tmp/summaries.txt
  # roots seen in the records: /root/parflow-runs/trench_v1/summaries (FO, A2, B', SS, RC may share it;
  # if the RC/FO npzs live elsewhere, pass every directory that holds trench_*.npz as another --root)
  /root/miniforge3/envs/pids-fem/bin/python extract_reference_series.py \
      --root /root/parflow-runs/trench_v1/summaries [--root <other dirs>] \
      --out ../../validation/sanity/reference_series
  cat ../../validation/sanity/reference_series/MANIFEST.md
  # Every ladder target (fo1/6/7/9, a2_*, bp*, rc_*) must be OK. MISMATCH = the npz on disk is not the
  # banked realization (e.g. a STALLED_ss5_* twin was renamed, or an ss20 rerun replaced the ss5 file) --
  # find the right file (the records name the realization) or rerun the deck with the tag's env
  # (tag -> env: see run_feature_sweep.tag_for and the RUNS docstrings in fo_report/a2_report/bprime_report).
  # MISSING = rerun (Docker idiom: parflow/USAGE.md; long runs detached, the W0 lesson).
  git add ../../validation/sanity/reference_series && git commit -m "data(represented-network) W0: archive reference series + manifest"
  # (Co-Authored-By trailer per the session's attribution rule.) Then add a W0 row to plan §12 and STOP for review.

JOB 2 — G0: the host surface-partition gate (docs/plans/2026-09-23-G0-host-skin-gate-prereg.md; do
  NOT change §2 of that doc without logging it in its §7 first).
  mkdir -p /root/parflow-runs/g0 && cp feature_trench_tiltedv.py pad_geometry.py canonical/run_g0.sh /root/parflow-runs/g0/
  nproc; docker image inspect parflow/parflow:latest --format '{{.Id}}'     # record both in the G0 record
  cd /root/parflow-runs/g0 && nohup bash run_g0.sh stage1 > stage1.out 2>&1 &    # 9 runs; detached
  # watch: tail -f stage1.out ; per-run logs g0_<cell>_<rung>_dx1.log; summaries in /root/parflow-runs/g0/summaries
  # stall (frames short / 'ran success' missing) -> rerun that one with -e PF_SUBSTEPS=20, then -e PF_PRECOND=SMG
  #   e.g. (cd /root/parflow-runs/g0 && bash -c 'source run_g0.sh; run loam_ref A3 1 -e PF_SUBSTEPS=20')  -- or copy the docker line from the log
  # STOP RULE: if any Stage-1 A3 run exceeds 1 h wall-clock per storm-day, stop before stage2 and report.
  cd <repo>/technologies/infiltration-runoff-model/parflow/cases
  /root/miniforge3/envs/pids-fem/bin/python g0_report.py --root /root/parflow-runs/g0/summaries
  # then stage2 (bash run_g0.sh stage2), then the record: validation/sanity/G0_host_skin_gate__<date>.md
  # (construction verbatim from the prereg, the g0_report table, wall-clock + cores per run, solver
  # ladder per run, the registered predictions vs outcomes, PASS/FAIL per §4, deviations), Codex
  # adversarial review, commit, plan §12 row, STOP for review.

JOB 3 — W3 ParFlow-side checks (after G0; docs/plans/2026-09-23-W3-sidecar-core-prereg.md + the record
  validation/sanity/W3_sidecar_core__2026-09-23.md §5). On a 2 x 2 column, 4-layer toy deck:
  (a) pfb: write a field with network/pids_network/sidecar/pfb.py, read it in the container with
      parflow.tools.io.read_pfb (and the reverse) -> bit-identical or the writer is fixed first;
  (b) verify each UNVERIFIED key of plan §3.7 actually does what the manual says in parflow/parflow:latest:
      BCPressure OverlandFlowPFB (per-cell transient top flux from files), Solver.EvapTransFileTransient
      (per-cell transient subsurface source), Mannings.Type = PFBFile, OverlandDiffusive, FlowBarrierZ
      with a PFB field, TimeStep.InitialStep carried across a PFBFile restart; record the exact key
      spellings and file-naming conventions that worked;
  (c) restart overhead: 1 storm-day monolithic vs 10-minute chunked restarts on the G0 A-package that
      passed, wall-clock ratio (plan §7: <= 3x);
  then write the ParFlow Host adapter (network/pids_network/sidecar/host.py interface: run_chunk,
  pond, removed, psi_kernel, storage, runoff_out) and re-run the two-cell round trip on ParFlow.

Environment reminders (from the July handoffs): run on the native WSL fs (/root/parflow-runs), not
/mnt/c; explicit -v paths; use the PowerShell tool to reach WSL (Git Bash mangles /usr paths); a
`$var` gets eaten in the PowerShell->wsl->bash chain (explicit paths, per-step commands); WSL curl
hangs (use Invoke-WebRequest); tests via /root/miniforge3/envs/pids-fem/bin/python from parflow/cases.
Commit messages end with: Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>
```

---

## Why this replaces the June prompt
The June 2026 Module-3 prompt that lived here is superseded: the in-house DOLFINx engine is not being
revived (plan §2.1, §8). Its state is in git history (`git log -- scratch/NEXT-SESSION-PROMPT.md`).
