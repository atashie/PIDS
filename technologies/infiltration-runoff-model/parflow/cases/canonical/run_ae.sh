#!/bin/bash
cd /root/parflow-runs/reach
C="-e PF_L=20 -e PF_W=30 -e PF_DOMAIN_H=10 -e PF_NX=20 -e PF_NY=30 -e PF_NZ=16 -e PF_SLOPE_X=0.10 -e PF_SLOPE_Y=0.05 -e PF_Z_WT=3 -e PF_H_EXT=3 -e PF_SCENARIOS=clay -e PF_RUNON=256"
run() {
  docker run --rm $C "$@" -v /root/parflow-runs/reach:/data --entrypoint pfpython \
    parflow/parflow:latest /data/feature_trench_tiltedv.py 2>&1 \
    | grep -iE 'ran success|rror|Traceback|soil_storage|pond_change|total_out|WROTE' | head -6
}
echo "=== a baseline ==="
run -e PF_FEATURE=0
echo "=== b channel ==="
run -e PF_FEATURE=1 -e PF_TRENCH_W=2 -e PF_TRENCH_DEPTH=0.3
echo "=== c channel+tunnel ==="
run -e PF_FEATURE=1 -e PF_TRENCH_W=2 -e PF_TRENCH_DEPTH=0.3 -e PF_WELL_W=2
echo "=== d basal ==="
run -e PF_FEATURE=0 -e PF_BASAL_KS=0.25
echo "=== e basal+features ==="
run -e PF_FEATURE=1 -e PF_TRENCH_W=2 -e PF_TRENCH_DEPTH=0.3 -e PF_WELL_W=2 -e PF_BASAL_KS=0.25
echo "=== DONE ==="
