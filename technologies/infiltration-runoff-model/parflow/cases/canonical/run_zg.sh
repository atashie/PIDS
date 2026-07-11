#!/bin/bash
cd /root/parflow-runs/reach
for zg in 1.0 1.2 1.4; do
  echo "=== ZGROWTH=$zg rain-only clay 150mm storm ==="
  docker run --rm -e PF_L=20 -e PF_W=30 -e PF_DOMAIN_H=10 -e PF_NX=20 -e PF_NY=30 -e PF_NZ=16 \
    -e PF_SLOPE_X=0.10 -e PF_SLOPE_Y=0.05 -e PF_Z_WT=3 -e PF_H_EXT=3 -e PF_FEATURE=0 \
    -e PF_SCENARIOS=clay -e PF_ZGROWTH=$zg \
    -v /root/parflow-runs/reach:/data --entrypoint pfpython \
    parflow/parflow:latest /data/feature_trench_tiltedv.py 2>&1 \
    | grep -iE 'peak ponding|soil_storage|total_out' | head -3
done
echo "=== DONE ==="
