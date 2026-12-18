#!/bin/zsh
# V1-V7 on the code as it stands, into $VDIR (verify/: before the C1 pond; verify2/: before the fallback; verify3/: before
# Codex's fixes; verify4/: after them). Stops at the first failure (Codex A10): every script exits non-zero on a false verdict.
set -e
setopt pipefail
cd /Users/arik/github/PIDS/technologies/infiltration-runoff-model/prototype/unit2d || exit 1
PY=../../.venv/bin/python
D=${VDIR:-~/parflow-runs/unit2d/verify2}
mkdir -p $D
pmset -g batt | head -1 | grep -q "AC Power" || { echo "on battery: stopped"; exit 1; }
$PY -m pytest -q tests/ > $D/v1_v7_tests.txt 2>&1 || { tail -3 $D/v1_v7_tests.txt; exit 1; }
tail -1 $D/v1_v7_tests.txt
$PY verify/v2_rest.py $D/v2.json | tail -1
V3DIR=$D/v3 ./verify/v3_runs.sh | tail -1
V3DIR=$D/v3 $PY verify/v3_compare.py $D/v3.json | tail -1
$PY verify/v4_sheet.py $D/v4.json | tail -1
$PY verify/v5_column.py $D/v5.json | tail -1
$PY verify/v6_saturated.py $D/v6.json | tail -1
$PY verify/diag_undershoot.py $D/diag_undershoot.json | tail -4
echo "verify done: $D"
