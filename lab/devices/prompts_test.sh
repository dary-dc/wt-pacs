#!/usr/bin/env bash
# Claim: each phone script's Enter prompt reads the Enter it is given, though the steps before it (python3, node, adb, ffmpeg)
# read their stdin. python3 and node are stood in by a stub that reads all of its stdin, as adb shell does.
# Run: lab/devices/prompts_test.sh
set -uo pipefail
cd "$(dirname "$0")/../.."
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
mkdir -p "$tmp/bin" "$tmp/build/aom-3.15.1/bin" "$tmp/build/payload"
printf '#!/bin/sh\ncat >/dev/null\necho "$*" >>"%s/calls"\n' "$tmp" > "$tmp/bin/python3"
cp "$tmp/bin/python3" "$tmp/bin/node"
chmod +x "$tmp/bin/python3" "$tmp/bin/node"
touch "$tmp/build/aom-3.15.1/bin/aomenc" "$tmp/build/payload/libdecode.so"
chmod +x "$tmp/build/aom-3.15.1/bin/aomenc"
failed=0
for case in "lab/devices/hwclip.sh phone uscine_crc1" "lab/devices/hwclip.sh copies uscine_crc1" "lab/element/phone.sh step" \
            "lab/element/phone.sh play" "lab/element/gpu_depth.sh phone"; do
  : > "$tmp/calls"
  printf '\n' | PATH="$tmp/bin:$PATH" BUILD="$tmp/build" OUT="$tmp/out-${case//[ \/]/_}" $case > "$tmp/log" 2>&1
  code=$?
  if [[ $code == 0 ]]; then echo "PASS $case: the prompt took its Enter, $(wc -l < "$tmp/calls") steps ran"
  else echo "FAIL $case: exit $code after $(wc -l < "$tmp/calls") steps; a prompt met EOF"; failed=1; fi
done
exit $failed
