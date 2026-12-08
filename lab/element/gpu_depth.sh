#!/usr/bin/env bash
# docs/design/us-element.md §2 item 3 from any state: the planted run first, then the counted rounds.
#   lab/element/gpu_depth.sh phone   the phone over adb (lab/devices/README.md §The clip probe's setup): 2 rounds
#   lab/element/gpu_depth.sh dry     headless Chromium, software decode, SwiftShader's WebGPU: 1 round
# OUT (target/gpu-depth-phone or -dry), ROUNDS. Needs ffmpeg with libaom-av1, and adb for the phone.
set -euo pipefail
cd "$(dirname "$0")/../.."
# Every step reads /dev/null, so adb, ffmpeg and node cannot eat the Enter a prompt waits for; prompts read fd 3.
exec 3<&0 </dev/null
case ${1:-} in
  phone | dry) on=$1 ;;
  *) sed -n '3,4s/^# *//p' "$0"; exit 2 ;;
esac
OUT=${OUT:-target/gpu-depth-$on}
[[ -f $OUT/clips/r10_420.ivf ]] || python3 lab/element/drawn_clips.py "$OUT/clips" 128
echo "the planted run: level 512 read as 511 on every read, so the planes control must fail before the rounds count"
python3 lab/element/phone_gpu_depth.py run "$on" "$OUT/clips" "$OUT/plant" --rounds 1 --mutate
python3 lab/element/phone_gpu_depth.py read "$OUT/plant" --planted
[[ $on == phone ]] && read -rp "The phone as for protocol A, screen on and unlocked; Enter starts the rounds: " <&3
python3 lab/element/phone_gpu_depth.py run "$on" "$OUT/clips" "$OUT/run" --rounds "${ROUNDS:-$([[ $on == phone ]] && echo 2 || echo 1)}"
python3 lab/element/phone_gpu_depth.py read "$OUT/run"
echo "rows, the device log and summary.json in $OUT/run"
