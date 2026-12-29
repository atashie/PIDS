#!/bin/bash
# Package 1 step A: starts one named run under its cap (registration 2026-12-29 step A §5, §7).
# stepa_launch.sh ID    ID: K1 K2 K2h K3a K3ah K3b K3bh K3c K3ch K4 K5 K5m HA2 HA2a HA2b HA1 HA4 HA3
# HA3 also needs a projection of 3,600 s at most, or ARIK_OK_HA3=1 after Arik's approval.
set -eu
ID=${1:?usage: stepa_launch.sh ID}
pmset -g batt | head -1 | grep -q "AC Power" || { echo "on battery: not launched"; exit 1; }
P=$(cd "$(dirname "$0")" && pwd)
ROOT=$HOME/parflow-runs/package1/stepA_round2
OUT=$ROOT/$ID
PY=$P/../../.venv/bin/python
[ ! -e "$OUT" ] && [ ! -e "$OUT.cap.json" ] && [ ! -e "$OUT.log" ] || { echo "$OUT exists: not launched"; exit 1; }
STATUS=$(git -C "$P" status --porcelain) || { echo "git status failed: not launched"; exit 1; }
[ -z "$STATUS" ] || { echo "tree not clean: not launched"; exit 1; }
if pgrep -f "capped_any.py" > /dev/null; then echo "another capped run is going: not launched"; exit 1; fi

strip() {   # soil, then further strip9.py arguments
    local soil=$1
    shift
    CMD=("$P/strip9.py" "$OUT" --soil "$soil" --storm long --unit-mesh F1 --n-units 9 --slope 0.1 --sheet-slope 0.1
         --kind read --surface head "$@")
}
case $ID in
    K1|K2|K2h|K3a|K3ah|K3b|K3bh|K3c|K3ch|K4|K5) CAP=600; CMD=("$P/stepa_checks.py" "$ID" "$OUT") ;;
    K5m)  CAP=600; CMD=("$P/stepa_checks.py" K5m "$OUT" --ref "$ROOT/K5") ;;
    HA2)  CAP=1800; strip loam --anchor last_nine --no-features ;;
    HA2a) CAP=1800; strip loam --anchor last_nine --no-features --g0 1e-3 ;;
    HA2b) CAP=1800; strip loam --anchor last_nine --no-features --g0 1e-5 ;;
    HA1)  CAP=1800; strip loam --anchor last_nine ;;
    HA4)  CAP=3600; strip clay --anchor last_nine --no-features ;;
    HA3)  CAP=7200; strip clay --anchor today
          if [ "${ARIK_OK_HA3:-0}" != 1 ]; then
              "$PY" "$P/stepa_read.py" project "$ROOT" || { echo "HA3 goes to Arik first: not launched"; exit 1; }
          fi ;;
    *) echo "unknown run $ID"; exit 1 ;;
esac
exec caffeinate -s -i "$PY" "$P/capped_any.py" "$CAP" "$OUT" -- "$PY" "${CMD[@]}"
