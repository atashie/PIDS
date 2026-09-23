#!/bin/bash
# G0 host-skin gate (docs/plans/2026-09-23-G0-host-skin-gate-prereg.md) -- registered run order.
# Usage (WSL, after: mkdir -p /root/parflow-runs/g0 && cp <repo>/parflow/cases/feature_trench_tiltedv.py
#        <repo>/parflow/cases/pad_geometry.py /root/parflow-runs/g0/):
#   bash run_g0.sh stage1        # DX = 1 m: 3 cells x A1/A2/A3 (9 runs)
#   bash run_g0.sh stage2        # DX = 0.25 m: clay_ref + loam_ref x A2/A3, sand_int x A3 (5 runs)
#   bash run_g0.sh B             # package B (50 mm top), only if stage 1 fails the A criterion
# Solver ladder per run (registered): PF_SUBSTEPS=5 -> 20 -> PF_PRECOND=SMG (answer-invariant levers).
# Wall-clock per run is recorded by 'time'; keep the console log (g0_<tag>.log) -- it is evidence.
cd /root/parflow-runs/g0 || exit 1
PROFILE_A1="0.018,0.027,0.0405,0.06075,0.091125,0.1366875,0.145885416667,0.145885416667,0.145885416667,0.145885416667,0.145885416667,0.145885416667,0.145885416667,0.145885416667,0.145885416667,0.145885416667,0.145885416667,0.145885416667,0.145885416667,0.145885416667,0.145885416667,0.145885416667,0.145885416667,0.145885416667"
PROFILE_A2="0.006,0.009,0.0135,0.02025,0.030375,0.0455625,0.06834375,0.102515625,0.1537734375,0.1700453125,0.1700453125,0.1700453125,0.1700453125,0.1700453125,0.1700453125,0.1700453125,0.1700453125,0.1700453125,0.1700453125,0.1700453125,0.1700453125,0.1700453125,0.1700453125,0.1700453125"
PROFILE_A3="0.002,0.003,0.0045,0.00675,0.010125,0.0151875,0.02278125,0.034171875,0.0512578125,0.07688671875,0.115330078125,0.172995117188,0.207084554036,0.207084554036,0.207084554036,0.207084554036,0.207084554036,0.207084554036,0.207084554036,0.207084554036,0.207084554036,0.207084554036,0.207084554036,0.207084554036"
PROFILE_B="0.05,0.075,0.1125,0.131547619048,0.131547619048,0.131547619048,0.131547619048,0.131547619048,0.131547619048,0.131547619048,0.131547619048,0.131547619048,0.131547619048,0.131547619048,0.131547619048,0.131547619048,0.131547619048,0.131547619048,0.131547619048,0.131547619048,0.131547619048,0.131547619048,0.131547619048,0.131547619048"
COMMON="-e PF_FEATURE=0 -e PF_IC_PSI=-150 -e PF_DOMAIN_H=3 -e PF_NZ=24 -e PF_L=26 -e PF_W=40 -e PF_SLOPE_X=0.05 -e PF_SLOPE_Y=0.02"
run() {   # run <cell> <rung> <dx> [extra docker -e args]
  local cell=$1 rung=$2 dx=$3; shift 3
  case $cell in
    clay_ref) S="-e PF_SCENARIOS=clay -e PF_STORM_DUR=0.6 -e PF_RAIN_RATE=0.5";;
    loam_ref) S="-e PF_SCENARIOS=loam -e PF_STORM_DUR=0.6 -e PF_RAIN_RATE=0.5";;
    sand_int) S="-e PF_SCENARIOS=sand -e PF_STORM_DUR=0.15 -e PF_RAIN_RATE=1.0";;
  esac
  case $dx in
    1)    G="-e PF_NX=26 -e PF_NY=40";;
    0.25) G="-e PF_NX=104 -e PF_NY=160";;
  esac
  local prof; prof=$(eval echo "\$PROFILE_$rung")
  echo "=== $cell $rung DX=$dx $* ===  $(date -Is)"
  ( time docker run --rm $COMMON $S $G -e PF_DZ_LABEL=$rung -e PF_DZ_PROFILE=$prof "$@" \
      -v /root/parflow-runs/g0:/data --entrypoint pfpython parflow/parflow:latest /data/feature_trench_tiltedv.py ) \
      2>&1 | tee -a g0_${cell}_${rung}_dx${dx}.log | grep -iE 'ran success|rror|Traceback|frames|total_out|WROTE|^real' | head -8
}
case "$1" in
  stage1)
    for cell in clay_ref loam_ref sand_int; do for rung in A1 A2 A3; do run $cell $rung 1; done; done;;
  stage2)
    for cell in clay_ref loam_ref; do for rung in A2 A3; do run $cell $rung 0.25; done; done
    run sand_int A3 0.25;;
  B)
    for cell in clay_ref loam_ref sand_int; do run $cell B 1; done;;
  *) echo "usage: run_g0.sh stage1|stage2|B  (append e.g. -e PF_SUBSTEPS=20 or -e PF_PRECOND=SMG for ladder reruns)";;
esac
echo "=== DONE $(date -Is) ==="
