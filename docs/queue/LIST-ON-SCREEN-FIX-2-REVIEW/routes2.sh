#!/bin/sh
# dash routes2.sh LISTJS: LIST-ON-SCREEN-FIX-REVIEW/routes.sh's four cases against the check as §4.1 now writes it (check.sh),
# with real rsync -a in place of cp -a, and the routes added here (5 to 9). The writer is writer.mjs over real rowsOf.
# Each series is a study of four (the exact series, its level series, two AV1 views) in the shape of LIST-ON-SCREEN-REVIEW/realrows.mjs.
set -eu
here=$(cd "$(dirname "$0")" && pwd); L=$1; t=$(mktemp -d); trap 'rm -rf "$t"' EXIT; S=$t/studies; mkdir -p "$S" "$t/src" "$t/old"
study() { # study DIR ID FRAMES: the four series' files of one study
  b="\"frameCount\":$3,\"width\":2048,\"height\":1664,\"bitsStored\":12,\"signed\":false,\"modality\":\"MG\",\"sourceFingerprint\":\"00112233445566$3\""
  echo "{$b,\"codec\":\"htj2k\"}" >"$1/$2.metadata.json"
  echo "{$b,\"codec\":\"htj2k\",\"resolutionPreview\":{\"levels\":2}}" >"$1/$2-level.metadata.json"
  for g in 1 8; do echo "{$b,\"codec\":\"av1\",\"exactSeries\":\"$2\",\"lossy\":{\"q\":8,\"g\":$g,\"depth\":10}}" >"$1/$2-q8-g$g.metadata.json"; done
  for m in "$1/$2"*.metadata.json; do echo x >"${m%.metadata.json}.sbnd"; done
}
write() { node "$here/writer.mjs" "$L" "$S" "${1:-read}"; }
check() { dash "$here/check.sh" "$S" || true; }
study "$S" a 40; study "$S" b 50
echo "0 no sums: $(check)"
write; echo "1 fresh: $(check)"
study "$t/src" c 60; touch -d '2026-11-20' "$t"/src/*; rsync -a "$t/src/" "$S/"
echo "2 c coded earlier, rsync -a in with its times: $(check)"
write; study "$t/old" a 41; touch -d '2026-11-20' "$t"/old/*; rsync -a "$t/old/a.metadata.json" "$S/"
echo "3 a replaced by an earlier-coded copy, rsync -a: $(check)"
write; echo "4 the writer run again: $(check)"
echo "5 a fresh checkout's arbitrary times, contents unchanged: $(touch -d '2030-01-01' "$S"/a*.json; touch -d '2020-01-01' "$S/index.sums"; check)"
mkdir "$t/from"; rsync -a "$S/" "$t/from/"; rm "$t"/from/b*; rsync -a --delete "$t/from/" "$S/"
echo "6 rsync -a --delete from a source without b's study: $(check)"
write; echo "   the writer run again: $(check)"
echo "7 the host running; the ingest writes study d into the served folder, no writer: nothing re-read until the next start"
study "$S" d 70
echo "   the next start (RESTART_AFTER's timeout, restart: unless-stopped, or a reboot): $(check)"
write listed; echo "8 a writer that sums only the series it listed (rows and links): $(check)"
write zlib; echo "9 a node writer that takes zlib.crc32 for cksum: $(check)"
write; echo "   the writer with cksum's CRC: $(check)"
