#!/usr/bin/env bash
# Cell S of docs/design/us-element.md §6 from any state: the planted round first, then the counted rounds.
#   lab/element/phone.sh step       the phone over adb (lab/devices/README.md §The clip probe's setup): 6 rounds
#   lab/element/phone.sh step-dry   headless Chromium, software only: 1 round
# OUT (target/element-step-phone or -dry), ROUNDS. Needs ffmpeg with libaom-av1, and adb for the phone.
set -euo pipefail
cd "$(dirname "$0")/../.."
case ${1:-} in
  step) on=phone ;;
  step-dry) on=dry ;;
  *) sed -n '3,4s/^# *//p' "$0"; exit 2 ;;
esac
OUT=${OUT:-target/element-step-$on}
PLANT=37
[[ -f $OUT/clips/g16.mp4 ]] || python3 lab/element/clip.py "$OUT/clips"
[[ -f $OUT/planted/g16.mp4 ]] || python3 lab/element/clip.py "$OUT/planted" --plant $PLANT
echo "the planted round: frame $PLANT carries $((PLANT + 1))'s number, so every move asked $PLANT must read wrong before the cell counts"
python3 lab/element/phone_step.py run $on "$OUT/planted" "$OUT/plant" --rounds 1
python3 lab/element/phone_step.py read "$OUT/plant" --plant $PLANT
if [[ $on == dry ]]; then
  python3 lab/element/phone_step.py run dry "$OUT/clips" "$OUT/run" --rounds "${ROUNDS:-1}"
  python3 lab/element/phone_step.py read "$OUT/run" --exact
  echo "dry run green: software only, no device; the summary in $OUT/run/summary.json"
  exit
fi
read -rp "The phone as for protocol A, screen on and unlocked; Enter starts the rounds: "
python3 lab/element/phone_step.py run phone "$OUT/clips" "$OUT/run" --rounds "${ROUNDS:-6}"
python3 lab/element/phone_step.py read "$OUT/run"
echo "rows, the device log and summary.json in $OUT/run"
