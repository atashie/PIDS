#!/bin/bash
# Package 1 step B: starts one named run under its cap (registration 2026-12-29 step B §4, §9, addition 1).
# stepb_launch.sh ID    ID: {loam|clay}_{s10|s0}_{ch|no}_{F1|H1|F2}
# A run projected over its cap starts only with ARIK_OK=ID, after Arik's approval. DRY=1 prints the cap and the command.
# One lock folder, $ROOT.lock, from before the existence checks to the end. A lock left by a killed launcher stays.
set -eu
ID=${1:?usage: stepb_launch.sh ID}
P=$(cd "$(dirname "$0")" && pwd)
ROOT=$HOME/parflow-runs/package1/stepB_round2      # addition 1: the round 1 folder stepB stays as it is
OUT=$ROOT/$ID
PY=$P/../../.venv/bin/python

case $ID in
    loam_s10_ch_??|loam_s10_no_??|loam_s0_ch_??|loam_s0_no_??) ;;
    clay_s10_ch_??|clay_s10_no_??|clay_s0_ch_??|clay_s0_no_??) ;;
    *) echo "unknown run $ID"; exit 1 ;;
esac
IFS=_ read -r SOIL SEC CH TYPE <<< "$ID"
case $SEC in
    s10) SLOPE=0.1; END=normal ;;
    s0)  SLOPE=0.0; END=closed ;;
esac
case $TYPE in
    F1|H1) MESH=F1; CAP=1800 ;;
    F2)    MESH=F2; CAP=3600 ;;
    *) echo "unknown run $ID"; exit 1 ;;
esac
if [ "$SOIL $SEC $TYPE" = "clay s0 F1" ]; then CAP=600; fi      # the cost stop

CMD=("$P/strip9.py" "$OUT" --soil "$SOIL" --storm long --unit-mesh "$MESH" --n-units 1 --slope "$SLOPE"
     --sheet-slope "$SLOPE" --anchor middle --surface head --surface-end "$END"
     --fill-sand 0.017 0.34 18 5.38 414.72 --kind read)
if [ "$CH" = no ]; then CMD+=(--no-features); fi
if [ "$TYPE" = H1 ]; then CMD+=(--steps-from "$ROOT/${SOIL}_${SEC}_${CH}_F1"); fi

if [ "${DRY:-0}" = 1 ]; then
    printf '%s\n' "$CAP" "$PY" "${CMD[@]}"
    exit 0
fi
pmset -g batt | head -1 | grep -q "AC Power" || { echo "on battery: not launched"; exit 1; }
LOCK=$ROOT.lock
mkdir -p "$(dirname "$ROOT")"
mkdir "$LOCK" 2>/dev/null || { echo "lock $LOCK exists: not launched"; exit 1; }
trap 'rmdir "$LOCK"' EXIT
trap 'exit 130' INT
trap 'exit 143' TERM HUP
[ ! -e "$OUT" ] && [ ! -e "$OUT.cap.json" ] && [ ! -e "$OUT.log" ] || { echo "$OUT exists: not launched"; exit 1; }
STATUS=$(git -C "$P" status --porcelain) || { echo "git status failed: not launched"; exit 1; }
[ -z "$STATUS" ] || { echo "tree not clean: not launched"; exit 1; }
if pgrep -f "capped_any.py" > /dev/null; then echo "another capped run is going: not launched"; exit 1; fi
"$PY" "$P/stepb_read.py" may "$ROOT" "$ID" || { echo "not launched"; exit 1; }
caffeinate -s -i "$PY" "$P/capped_any.py" "$CAP" "$OUT" -- "$PY" "${CMD[@]}"     # no exec: the trap removes the lock
