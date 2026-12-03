#!/usr/bin/env bash
# The release round, from any state; the same command again goes on where it stopped. docs/phone-rows/round-3-release.md, round-3-mobile.md
#   lab/devices/release_round.sh phone | desktop [release_round.py's options]   build, servers, round, rows
#   lab/devices/release_round.sh mobile HOST [release_round.py's options]       the phone on its mobile network, HOST's series
#   lab/devices/release_round.sh feel [release_round.py's options]             the three views on the phone over Wi-Fi, 25 minutes at most
#   lab/devices/release_round.sh read                                           what the last round of each says
#   lab/devices/release_round.sh dry phone | desktop | mobile | feel            one pair (mobile: one block) of each cell in headless Chromium
set -euo pipefail
cd "$(dirname "$0")/../.."
ROOT=$PWD
RUNS=$ROOT/target/round-3
usage() { sed -n '3,8s/^# *//p' "$0"; exit 2; }
die() { echo "refused: $*" >&2; exit 1; }

dry=
[[ ${1:-} == dry ]] && { dry=1; shift; RUNS=$ROOT/target/round-3-dry; }
device=${1:-}
shift || true

MEASURED=(client server common lab/viewer lab/devices/{release_round.py,release-page.js,release-view.js,wipe.html})
code() { { git ls-files -s -- "${MEASURED[@]}"; git diff HEAD -- "${MEASURED[@]}"; } | sha1sum | cut -c1-10; }

with_node() {  # the host's Node, else the container's
  if command -v node >/dev/null; then "$@"; else
    podman run --rm --network host --security-opt label=disable -v "$ROOT:$ROOT" -w "$ROOT" -e HOME=/tmp docker.io/library/node:22 "$@"
  fi
}

prepare() {
  local f views=(dbts_b1-q8-g8 dbts_b1-q8-g1 dbts_b1)
  [[ $device != feel ]] || views+=(dbts_b1-q24-g16)
  for f in "${views[@]}"; do
    [[ -f demo-series/$f.sbnd && -f demo-series/$f.metadata.json ]] || die "no demo-series/$f: link demo-series to scripts/demo-series.sh's output, or run that script (feel: lab/devices/feel/series.sh)"
  done
  mkdir -p "$RUNS"
  exec 9>"$RUNS/lock"
  flock -n 9 || die "a round is already running here"
  echo "building the server (a minute or two the first time)"
  nice -n 19 cargo build --release -j2 -p series-server &>"$RUNS/build.log" || { cat "$RUNS/build.log"; die "the server did not build"; }
  local ws=client/transport/ts/dist/ws-session.js
  [[ -f $ws && $ws -nt client/transport/ts/ws-session.ts && $ws -nt client/transport/ts/frame-session.ts ]] || with_node bash client/transport/ts/build.sh --product
  if ! command -v openssl >/dev/null; then
    export OPENSSL="podman run --rm -i --network none --security-opt label=disable -v $ROOT:$ROOT docker.io/library/node:22 openssl"
  fi
  mkdir -p server/dev-cert
  server/scripts/gen_dev_cert.sh --if-needed
  pkill -f "^$ROOT/target/release/series-server" && sleep 1
  local taken
  taken=$(ss -Hltunp | grep -E ':(4433|4434|4435|4436|8765|8766|8767|8768) ' || true)
  [[ -z $taken ]] || die "the round's ports are taken; stop what holds them:"$'\n'"$taken"
}

awake=()
keep_awake() {
  gnome-session-inhibit --inhibit suspend:idle true 2>/dev/null && awake+=(gnome-session-inhibit --inhibit suspend:idle --reason "device round")
  systemd-inhibit --what=sleep:idle true 2>/dev/null && awake+=(systemd-inhibit --what=sleep:idle --who=wt-pacs --why="device round")
  ((${#awake[@]})) || echo "this laptop may suspend by itself: turn Automatic Suspend off for the round"
}

adb_ready() {
  if [[ -n $dry ]]; then export ADB=$ROOT/lab/devices/fake_adb.sh; fi
  ADB=${ADB:-$(command -v adb || echo "$HOME/opt/platform-tools/adb")}
  export ADB
  [[ -x $ADB ]] || die "no adb at $ADB: set ADB to its path"
  [[ $("$ADB" get-state 2>/dev/null) == device ]] || die "adb sees no phone: plug it in, unlock it, allow USB debugging, run this again"
}

phone_ready() {
  adb_ready
  local route
  if [[ -n $dry ]]; then route="dev lo src 127.0.0.1"; else route=$(ip -4 route get 192.0.2.1); fi
  interface=$(grep -oP 'dev \K\S+' <<<"$route")
  address=$(grep -oP 'src \K\S+' <<<"$route")
  cat <<TEXT

The phone dials this laptop over Wi-Fi, so its firewall must let UDP and TCP 4433-4436 in. Run this once in another terminal (it lapses by itself in 4 hours):

  sudo sh -c 'z=\$(firewall-cmd --get-zone-of-interface=$interface) || z=\$(firewall-cmd --get-default-zone); firewall-cmd --zone="\$z" --add-port=4433-4436/udp --add-port=4433-4436/tcp --timeout=4h'

The phone: on the same network by Wi-Fi, USB tethering and VPN off, power saving off, charging, unlocked. Its Chrome is closed and reopened many times; leave it alone until the end.
TEXT
  [[ -n $dry ]] || read -rp "Enter starts the round: "
}

mobile_ready() {  # HOST
  [[ -n ${1:-} && $1 != -* ]] || usage
  adb_ready
  local ws=client/transport/ts/dist/ws-session.js
  [[ -f $ws && $ws -nt client/transport/ts/ws-session.ts && $ws -nt client/transport/ts/frame-session.ts ]] || with_node bash client/transport/ts/build.sh --product
  mkdir -p "$RUNS"
  exec 9>"$RUNS/lock"
  flock -n 9 || die "a round is already running here"
  [[ -z $(ss -Hltn 'sport = :8765') ]] || die "port 8765 is taken: the round serves its page there; stop what holds it"
  [[ -n $dry ]] || curl -fsS -o /dev/null --max-time 20 "https://$1/series/index.json" || die "https://$1/ does not answer from here: the host, its name or its certificate (deploy/README.md §The checks from outside)"
  cat <<TEXT

The phone reaches $1 over its mobile network; its page comes from this laptop over USB.
The phone: Wi-Fi off, mobile data on, USB tethering and VPN off, power saving off, charging, unlocked, still. Its Chrome is closed
and reopened many times; leave it alone until the end. The data the round will spend is printed below, before the first open.
TEXT
  [[ -n $dry ]] || read -rp "Enter starts the round: "
}

stand_in() {  # the dry run's host: the series under one server, its sessions through the relay, its page's files on plain HTTP
  local host=$RUNS/host hash
  [[ -x target/release/series-server ]] || cargo build --release -q -p series-server
  server/scripts/gen_dev_cert.sh --if-needed
  hash=$(python3 -c 'import json; print(json.load(open("client/dev-transport.json"))["cert_sha256"])')
  scripts/series-root.sh demo-series "$host" https://127.0.0.1:5433 "$hash" >/dev/null
  target/release/series-server --port 4433 --websocket --root "$host/root" --cert-pem server/dev-cert/cert.pem --key-pem server/dev-cert/key.pem &>"$RUNS/stand-in.log" &
  stand_ins+=($!)
  # A mobile network's middle, roughly (link-profiles.md §1, LTE): 25 ms each way, 30 Mbit/s down, 10 up.
  python3 lab/scripts/link_impair.py --udp 5433:4433 --tcp 5433:4433 --delay-ms 25 --rate-kbit 30000 --rate-up-kbit 10000 &>"$RUNS/relay.log" &
  stand_ins+=($!)
  python3 server/dev-server.py --port 8780 --series-dir "$host" &>"$RUNS/stand-in-page.log" &
  stand_ins+=($!)
  CHROME_FLAGS="--ignore-certificate-errors-spki-list=$(cd lab/devices && python3 -c 'import release_round as r; print(r.spki_hash(open("../../server/dev-cert/cert.pem").read()))')"
  export CHROME_FLAGS
  sleep 2
}
stand_ins=()
trap '((${#stand_ins[@]})) && kill "${stand_ins[@]}" 2>/dev/null' EXIT

run() {  # OUT's name holds the code measured, so rows of two builds never mix
  local out commit options=(--series demo-series)
  out=$RUNS/$device-$(code)
  commit=$(git rev-parse --short=10 HEAD)
  git diff --quiet HEAD -- "${MEASURED[@]}" || commit+=+
  options+=(--code "$commit")
  [[ $device == phone || $device == feel ]] && options+=(--dial "$address")
  if [[ $device == mobile ]]; then
    options=(--dial "$host" --code "$commit")
    [[ -z $dry ]] || options+=(--source http://127.0.0.1:8780 --view dbts_b1-q8-g8 --gb 1)
  fi
  [[ -z $dry ]] || options+=(--pairs "$(case $device in mobile | feel) echo 3 ;; *) echo 1 ;; esac)")
  mkdir -p "$out"
  echo "rows: $out/rows.jsonl"
  "${awake[@]}" python3 -u lab/devices/release_round.py "$device" "$out" "${options[@]}" "$@" 9>&- 2>&1 | tee -ia "$out/round.log"
}

rows_read() {
  local d rows kept
  for d in phone desktop mobile feel; do
    kept=docs/phone-rows/raw/round-3-$(case $d in mobile) echo mobile ;; feel) echo feel ;; *) echo release ;; esac)
    [[ -z $dry ]] || kept=$RUNS/kept
    mkdir -p "$kept"
    rows=$(ls -t "$RUNS/$d"-*/rows.jsonl 2>/dev/null | head -1) || true
    [[ -n $rows ]] || { echo "no $d round yet"; continue; }
    cp "$rows" "$kept/$d.jsonl"
    python3 lab/devices/release_read.py "$kept/$d.jsonl" | tee "$kept/$d-read.txt"
  done
  echo
  echo "Stripped rows and their read are in docs/phone-rows/raw/round-3-*/ (a dry run: $RUNS/kept); git add keeps them."
}

if [[ -n $dry ]]; then
  export PROFILE=$RUNS/profile-$device CHROME=${CHROME:-$ROOT/lab/devices/headless_chrome.sh}
  mkdir -p "$PROFILE"
fi
case $device in
  phone | feel) prepare; phone_ready; keep_awake; run "$@" ;;
  mobile)
    if [[ -n $dry ]]; then host=127.0.0.1; stand_in; else host=${1:-}; shift || true; fi
    mobile_ready "$host"; keep_awake; run "$@" ;;
  desktop) prepare; keep_awake; run "$@" ;;
  read) rows_read ;;
  *) usage ;;
esac
