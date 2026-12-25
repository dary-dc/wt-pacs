#!/usr/bin/env bash
# Claim: scripts/av1-webcodecs-check.mjs passes a view whose first group and next keyframe decode on WebCodecs at the
# metadata's size, and fails one with a frame cut short, a size the frames do not have, or a 12-bit stored form, which is
# lossless AV1 and decodes on no route (headless Chromium).
set -euo pipefail
cd "$(dirname "$0")/.."
T="$(mktemp -d)"
trap 'rm -rf "$T"' EXIT
FIXTURE=client/contract/av1/payloads/depth-cut
check() { NODE_PATH="${NODE_PATH:-$(npm root -g)}" node scripts/av1-webcodecs-check.mjs "$1" >"$T/out" 2>&1; }
fails=0
check "$FIXTURE" || { cat "$T/out"; echo "FAIL: the fixture refused"; fails=$((fails + 1)); }

cp -r "$FIXTURE" "$T/short"
head -c 40 "$FIXTURE/002.av1" >"$T/short/002.av1"
! check "$T/short" || { echo "FAIL: a frame cut short passed"; fails=$((fails + 1)); }

cp -r "$FIXTURE" "$T/size"
sed -i 's/"width": *64/"width": 65/' "$T/size/metadata.json"
grep -q '"width": *65' "$T/size/metadata.json" || { echo "FAIL: the fixture's width is not 64"; exit 1; }
! check "$T/size" || { echo "FAIL: a size the frames do not have passed"; fails=$((fails + 1)); }
mkdir "$T/stored"
cp client/contract/av1/payloads/plain/g12.av1 "$T/stored/000.av1"
echo '{"width": 64, "height": 48}' >"$T/stored/metadata.json"
! check "$T/stored" || { echo "FAIL: a 12-bit stored form passed"; fails=$((fails + 1)); }
[[ $fails -eq 0 ]] || exit 1
echo "ok: the check passes the fixture's group and fails a short frame, a wrong size and a 12-bit stored form"
