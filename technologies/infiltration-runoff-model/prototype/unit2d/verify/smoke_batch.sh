#!/bin/zsh
# Smoke runs for cost and robustness (registration 5df0baf §8: ~/parflow-runs/unit2d/smoke/, not read for any gate).
cd /Users/arik/github/PIDS/technologies/infiltration-runoff-model/prototype/unit2d || exit 1
PY=../../.venv/bin/python
D=~/parflow-runs/unit2d/smoke
run() {
  pmset -g batt | head -1 | grep -q "AC Power" || { echo "$(date +%T) on battery: stopped before $1"; exit 1; }
  echo "$(date +%T) launch $1"
  $PY capped.py 1800 $D/$1 "${@:2}" || { echo "$(date +%T) runner error: stopped"; exit 1; }
}
run s7_loam_fed_G0 --soil loam --fed --mesh G0
run s7_loam_unit0_F0 --soil loam --construction unit0 --mesh F0
run s7_clay_unit0_F0 --soil clay --construction unit0 --mesh F0
run s7_clay_unfed_F1 --soil clay --mesh F1
run s7_loam_two_F1 --soil loam --fed --storm two --mesh F1
run s7_clay_two_F1 --soil clay --fed --storm two --mesh F1
run s7_loam_fed_G2 --soil loam --fed --mesh G2
run s7_loam_fed_F3 --soil loam --fed --mesh F3
run s7_clay_fed_F3 --soil clay --fed --mesh F3
echo "$(date +%T) smoke batch done"
