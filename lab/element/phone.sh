#!/usr/bin/env bash
# Protocol B of docs/design/us-element.md §6 from any state, each cell's mutant before its count (cell F's after: it needs the run).
#   lab/element/phone.sh step|step-dry     cell S: the planted round, then 6 rounds (dry: 1)
#   lab/element/phone.sh play|play-dry     cell P: a frame dropped first, then 10 opens a form (dry: 2)
#   lab/element/phone.sh first|first-dry   cell F: E W W E for 10 rounds (dry: 2), then 2 rounds with E delayed 100 ms
#   lab/element/phone.sh costs|costs-dry   cell M: an idle loop first, then E W W E for 3 rounds of 90 s (dry: 1 of 10 s)
#   lab/element/phone.sh dry               play-dry, first-dry and costs-dry
# OUT (target/element-<cell>-phone or -dry), ROUNDS, SECONDS_LOOP (cell M, 90), DATA (target/data). Needs ffmpeg with libaom-av1,
# node, and for P, F and M the lab's venv first on PATH (lab/av1/fetch_data.py imports numpy and pydicom); adb for the phone.
set -euo pipefail
cd "$(dirname "$0")/../.."
# Every step reads /dev/null, so adb, ffmpeg and node cannot eat the Enter a prompt waits for; prompts read fd 3.
exec 3<&0 </dev/null
cmd=${1:-}
case $cmd in
  step | play | first | costs) on=phone ;;
  step-dry | play-dry | first-dry | costs-dry) on=dry ;;
  dry) for c in play-dry first-dry costs-dry; do "$0" "$c"; done; exit ;;
  *) sed -n '3,7s/^# *//p' "$0"; exit 2 ;;
esac
cell=${cmd%-dry}
OUT=${OUT:-target/element-$cell-$on}

if [[ $cell == step ]]; then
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
  read -rp "The phone as for protocol A, screen on and unlocked; Enter starts the rounds: " <&3
  python3 lab/element/phone_step.py run phone "$OUT/clips" "$OUT/run" --rounds "${ROUNDS:-6}"
  python3 lab/element/phone_step.py read "$OUT/run"
  echo "rows, the device log and summary.json in $OUT/run"
  exit
fi

DATA=${DATA:-target/data}
python3 lab/av1/fetch_data.py lab/av1/data.json "$DATA" uscine_crc1
[[ -f $OUT/forms/forms.json ]] || node lab/element/play_forms.mjs "$DATA/uscine_crc1" "$OUT/forms"
# The dry run stands no-preference in for W's prefer-hardware, which headless Chromium has no decoder for.
stand=$([[ $on == dry ]] && echo "--hardware no-preference" || true)
expect=$([[ $on == dry ]] && echo software || echo phone)
probe() { python3 lab/element/phone_play.py run $on "$1" "$OUT/forms" "$OUT/$2" $stand "${@:3}"; }
ready() { [[ $on == dry ]] || read -rp "The phone as for protocol A: charging, unlocked, Do Not Disturb on, nothing else open; Enter starts the rounds: " <&3; }

case $cell in
  play)
    echo "a frame dropped first: E420 without one fragment, so the open must read not without dropped frames before the cell counts"
    probe P drop --rounds 1 --mutate drop
    python3 lab/element/phone_play.py read P "$OUT/drop" --expect drop
    ready
    probe P run --rounds "${ROUNDS:-$([[ $on == dry ]] && echo 2 || echo 10)}"
    python3 lab/element/phone_play.py read P "$OUT/run" --expect $expect ;;
  first)
    ready
    probe F run --rounds "${ROUNDS:-$([[ $on == dry ]] && echo 2 || echo 10)}"
    python3 lab/element/phone_play.py read F "$OUT/run" --expect $expect
    echo "E delayed 100 ms: the difference must move by the delay before the cell counts"
    probe F delay --rounds 2 --mutate delay
    python3 lab/element/phone_play.py read F "$OUT/delay" --expect delay --against "$OUT/run" ;;
  costs)
    echo "an idle loop first: the clip attached and never played must read less of the renderer's CPU than playing it"
    probe M idle --rounds 1 --seconds 10 --mutate idle
    python3 lab/element/phone_play.py read M "$OUT/idle" --expect idle
    ready
    probe M run --rounds "${ROUNDS:-$([[ $on == dry ]] && echo 1 || echo 3)}" --seconds "${SECONDS_LOOP:-$([[ $on == dry ]] && echo 10 || echo 90)}"
    python3 lab/element/phone_play.py read M "$OUT/run" --expect $expect ;;
esac
echo "rows, $([[ $on == phone ]] && echo 'the device log, ')and summary.json in $OUT/run"
