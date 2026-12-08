#!/usr/bin/env bash
# Sitting 2's phone cells as their scripts' own lines (lab/devices/hwclip.sh copies, lab/element/phone.sh play|first|costs,
# lab/element/gpu_depth.sh phone at fb73ee025), without the scripts' `read -rp` prompts: `adb shell` in the steps before a prompt
# reads stdin and eats the Enter (sitting 1, cell 4). Run in the wt-demo-series image through in.sh, stdin /dev/null.
#   sitting2.sh prep            the laptop's part: clips fetched, forms made (no phone)
#   sitting2.sh 5|P|F|M|GPU     one cell, its planted fault first; exits non-zero where its script would
#   CLIP=uscine_crc2 sitting2.sh prep|5   cell 5 on another clip (default uscine_crc1), into $ROWS/hwclip-copies-$CLIP
set -euo pipefail
R=${R:-$HOME/phone-round-2026-12}; . "$R/env"; cd "$R/wt-us-element"; export PATH=$R/main/lab/av1/.venv/bin:$PATH
CLIP=${CLIP:-uscine_crc1}; C5=$ROWS/hwclip-copies-$CLIP; P_=$ROWS/element-play; F_=$ROWS/element-first; M_=$ROWS/element-costs; G_=$ROWS/gpu-depth
cell() { python3 lab/devices/hwclip.py run phone "$C5/$1" "$C5/forms" "$DATA" "$CLIP" --rounds "$2" --query "cell=copies&$3" && python3 lab/devices/hwclip.py copies "$C5/$1" --expect "$4"; }
probe() { python3 lab/element/phone_play.py run phone "$1" "$2/forms" "$2/$3" "${@:4}"; }
case ${1:-} in
  prep)
    python3 lab/av1/fetch_data.py lab/av1/data.json "$DATA" "$CLIP"
    python3 lab/devices/hwclip.py forms "$BUILD" "$DATA" "$C5/forms" "$CLIP"
    for o in "$P_" "$F_" "$M_"; do [[ -f $o/forms/forms.json ]] || node lab/element/play_forms.mjs "$DATA/uscine_crc1" "$o/forms"; done
    [[ -f $G_/clips/r10_420.ivf ]] || python3 lab/element/drawn_clips.py "$G_/clips" 128
    echo "prep done" ;;
  5)
    echo "?mutate=draw first: nothing uploaded, so every L frame of both draws must read not exact before the cell counts"
    cell copies-mutate 1 "mutate=draw&seconds=2" draw
    echo "MUTANT PASS"; cell copies "${ROUNDS:-3}" "seconds=${SECONDS_CINE:-90}" phone ;;
  P)
    echo "a frame dropped first: E420 without one fragment, so the open must read not without dropped frames before the cell counts"
    probe P "$P_" drop --rounds 1 --mutate drop
    python3 lab/element/phone_play.py read P "$P_/drop" --expect drop
    echo "MUTANT PASS"; probe P "$P_" run --rounds "${ROUNDS:-10}"
    python3 lab/element/phone_play.py read P "$P_/run" --expect phone ;;
  F)
    probe F "$F_" run --rounds "${ROUNDS:-10}"
    python3 lab/element/phone_play.py read F "$F_/run" --expect phone
    echo "E delayed 100 ms: the difference must move by the delay before the cell counts"
    probe F "$F_" delay --rounds 2 --mutate delay
    python3 lab/element/phone_play.py read F "$F_/delay" --expect delay --against "$F_/run" ;;
  M)
    echo "an idle loop first: the clip attached and never played must read less of the renderer's CPU than playing it"
    probe M "$M_" idle --rounds 1 --seconds 10 --mutate idle
    python3 lab/element/phone_play.py read M "$M_/idle" --expect idle
    echo "MUTANT PASS"; probe M "$M_" run --rounds "${ROUNDS:-3}" --seconds "${SECONDS_LOOP:-90}"
    python3 lab/element/phone_play.py read M "$M_/run" --expect phone ;;
  GPU)
    echo "the planted run: level 512 read as 511 on every read, so the planes control must fail before the rounds count"
    python3 lab/element/phone_gpu_depth.py run phone "$G_/clips" "$G_/plant" --rounds 1 --mutate
    python3 lab/element/phone_gpu_depth.py read "$G_/plant" --planted
    echo "MUTANT PASS"; python3 lab/element/phone_gpu_depth.py run phone "$G_/clips" "$G_/run" --rounds "${ROUNDS:-2}"
    python3 lab/element/phone_gpu_depth.py read "$G_/run" ;;
  *) sed -n '5,6s/^# *//p' "$0"; exit 2 ;;
esac
echo "CELL $1 DONE"
