#!/usr/bin/env bash
# Claim: scripts/demo-series.sh --plan names every series its sets make, as the demo's queue row lists them: by default
# the twelve sets; each set's exact and level series; the AV1 view at Q 8, at G 1 and 8 for DBT and G 8 for the rest,
# "-cut" where the ingest cuts the depth; a view the ingest refuses, and an id over 22 characters, refused by name.
set -euo pipefail
cd "$(dirname "$0")/.."
PYTHON="${PYTHON:-python3}"
T="$(mktemp -d)"
trap 'rm -rf "$T"' EXIT

fake() {  # SET CHANNELS BITS
  mkdir -p "$T/data/$1"
  printf '{"frameCount": 1, "width": 4, "height": 4, "channels": %d, "bitsStored": %d, "signed": false, "min": 0, "max": 9}\n' \
    "$2" "$3" >"$T/data/$1/metadata.json"
  echo 0 >"$T/data/$1/000.sha256"
}
for set in dbts_b1 dbts_c1 dbts_a1 dbts_a2 dbts_b_max; do fake "$set" 1 12; done
for set in usb_cine uscine_crc1 uscine_crc2 uscine_crc3 ustrus_1 usb_cine_long; do fake "$set" 1 8; done
fake usb_cine_rgb 3 8
fake a_set_named_over_22_chr 1 8

plan() { DATA="$T/data" PYTHON="$PYTHON" scripts/demo-series.sh --plan "$@"; }
fails=0
expect() { [[ "$2" == "$3" ]] || { printf 'FAIL: %s\n--- got\n%s\n--- expected\n%s\n' "$1" "$2" "$3"; fails=$((fails + 1)); }; }

expect "the default sets" "$(plan | awk '$2 == "exact" {print $1}' | sort | tr '\n' ' ')" \
  "dbts_a1 dbts_a2 dbts_b1 dbts_b_max dbts_c1 usb_cine usb_cine_long usb_cine_rgb uscine_crc1 uscine_crc2 uscine_crc3 ustrus_1 "
expect "a DBT set, cut" "$(plan dbts_b1)" "dbts_b1 exact
dbts_b1-level level
dbts_b1-q8-g1-cut view 8 1
dbts_b1-q8-g8-cut view 8 8"
expect "an ultrasound clip" "$(plan uscine_crc1)" "uscine_crc1 exact
uscine_crc1-level level
uscine_crc1-q8-g8 view 8 8"
expect "a colour clip's view refused by name" "$(plan usb_cine_rgb)" "usb_cine_rgb exact
usb_cine_rgb-level level
usb_cine_rgb-q8-g8 refused: optimal quality is grey only"
expect "an id over 22 characters refused by name" "$(plan a_set_named_over_22_chr | head -1)" \
  "a_set_named_over_22_chr refused: an id is at most 22 characters (scripts/series-root.sh)"
expect "only the sets named" "$(plan ustrus_1 usb_cine_long | awk '{print $1}' | tr '\n' ' ')" \
  "ustrus_1 ustrus_1-level ustrus_1-q8-g8 usb_cine_long usb_cine_long-level usb_cine_long-q8-g8 "
[[ $fails -eq 0 ]] || exit 1
echo "ok: the plan names the row's sets, their exact, level and Q 8 views, and refuses by name"
