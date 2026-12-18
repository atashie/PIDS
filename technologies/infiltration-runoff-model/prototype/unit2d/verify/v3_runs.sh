#!/bin/zsh
# V3 (registration 5df0baf §2.4): the ParFlow-like mode on the record's levels, long storm; 30 min cap each; mains power.
cd /Users/arik/github/PIDS/technologies/infiltration-runoff-model/prototype/unit2d || exit 1
PY=../../.venv/bin/python
D=${V3DIR:-~/parflow-runs/unit2d/verify/v3}
mkdir -p $D
run() {
  pmset -g batt | head -1 | grep -q "AC Power" || { echo "$(date +%T) on battery: stopped before $1"; exit 1; }
  echo "$(date +%T) launch $1"
  $PY capped.py 1800 $D/$1 --kind verify --mode parflow --soil "${@:2}" || { echo "$(date +%T) runner error: stopped"; exit 1; }
}
for l in 1x1 2x2 4x4; do
  run loam_unit_fed_PF$l loam --fed --mesh PF$l
  run loam_unit_unfed_PF$l loam --mesh PF$l
done
run loam_unit_fed_PF4x1 loam --fed --mesh PF4x1
run loam_unit0_PF1x1 loam --construction unit0 --mesh PF1x1
run loam_unit0_PF1x4 loam --construction unit0 --mesh PF1x4
run clay_unit_unfed_PF1x1 clay --mesh PF1x1
run clay_unit_unfed_PF2x2 clay --mesh PF2x2
echo "$(date +%T) V3 runs done"
