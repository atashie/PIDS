#!/bin/zsh
# Robustness sweep with the C1 pond (smoke; not read for any gate).
cd /Users/arik/github/PIDS/technologies/infiltration-runoff-model/prototype/unit2d || exit 1
PY=../../.venv/bin/python
D=${SWEEPDIR:-~/parflow-runs/unit2d/smoke/sweep}
mkdir -p $D
for soil in loam clay; do
  for m in F0 F1 F2 G0 G1; do
    pmset -g batt | head -1 | grep -q "AC Power" || { echo "on battery: stopped"; exit 1; }
    $PY capped.py 1800 $D/${soil}_fed_$m --soil $soil --fed --mesh $m | tail -1
    $PY capped.py 1800 $D/${soil}_unfed_$m --soil $soil --mesh $m | tail -1
  done
  for m in F0 F1 F2; do $PY capped.py 1800 $D/${soil}_unit0_$m --soil $soil --construction unit0 --mesh $m | tail -1; done
  for m in F1 F2; do $PY capped.py 1800 $D/${soil}_two_$m --soil $soil --fed --storm two --mesh $m | tail -1; done
done
$PY capped.py 1800 $D/clay_fed_F3 --soil clay --fed --mesh F3 | tail -1
echo "sweep done"
