#!/usr/bin/env bash
# The phone tour, from any state: the phone's Chrome walks the viewer by itself while its screen recorder films it. lab/devices/README.md §The tour
#   lab/devices/tour.sh phone [--parts 1,2,…]     the phone over Wi-Fi, its page over adb
#   lab/devices/tour.sh desktop [--parts …]       this host's Chrome, to rehearse
#   lab/devices/tour.sh dry [--parts …]           headless Chromium at a phone's width; screenshots in target/tour-dry/shots
set -euo pipefail
cd "$(dirname "$0")/../.."
ROOT=$PWD
usage() { sed -n '3,5s/^# *//p' "$0"; exit 2; }
die() { echo "refused: $*" >&2; exit 1; }
device=${1:-}
[[ $device == phone || $device == desktop || $device == dry ]] || usage
shift
OUT=$ROOT/target/tour-$device

mkdir -p "$OUT"
exec 9>"$OUT/lock"
flock -n 9 || die "a tour is already running here"
echo "building the server (a minute or two the first time)"
nice -n 19 cargo build --release -j2 -p series-server &>"$OUT/build.log" || { cat "$OUT/build.log"; die "the server did not build"; }
if ! command -v openssl >/dev/null; then
  export OPENSSL="podman run --rm -i --network none --security-opt label=disable -v $ROOT:$ROOT docker.io/library/node:22 openssl"
fi
mkdir -p server/dev-cert
server/scripts/gen_dev_cert.sh --if-needed
taken=$(! command -v ss >/dev/null || ss -Hltunp | grep -E ':(4433|8765) ' || true)
[[ -z $taken ]] || die "the tour's ports are taken; stop what holds them:"$'\n'"$taken"

dial=127.0.0.1
case $device in
  dry)
    export ADB=$ROOT/lab/devices/fake_adb.sh CHROME=${CHROME:-$ROOT/lab/devices/headless_chrome.sh} PROFILE=$OUT/profile
    export CHROME_FLAGS="--window-size=412,915 --screen-info={412x915} --ignore-certificate-errors-spki-list=$(cd lab/devices && python3 -c 'import release_round as r; print(r.spki_hash(open("../../server/dev-cert/cert.pem").read()))')"
    rm -rf "${PROFILE:?}" && mkdir -p "$PROFILE"
    ;;
  desktop) export CHROME_FLAGS="--remote-debugging-port=9222 ${CHROME_FLAGS:-}" ;;
  phone)
    ADB=${ADB:-$(command -v adb || echo "$HOME/opt/platform-tools/adb")}
    export ADB
    [[ -x $ADB ]] || die "no adb at $ADB: set ADB to its path"
    [[ $("$ADB" get-state 2>/dev/null) == device ]] || die "adb sees no phone: plug it in, unlock it, allow USB debugging, run this again"
    route=$(ip -4 route get 192.0.2.1)
    interface=$(grep -oP 'dev \K\S+' <<<"$route")
    dial=$(grep -oP 'src \K\S+' <<<"$route")
    cat <<TEXT

1. The phone dials this laptop over Wi-Fi, so its firewall must let UDP and TCP 4433 in. In another terminal, once (it lapses in 4 hours):

  sudo sh -c 'z=\$(firewall-cmd --get-zone-of-interface=$interface) || z=\$(firewall-cmd --get-default-zone); firewall-cmd --zone="\$z" --add-port=4433/udp --add-port=4433/tcp --timeout=4h'

2. The phone: on the same Wi-Fi, USB tethering and VPN off, power saving off, charging, unlocked, Do Not Disturb on.
3. Start the phone's screen recorder (Quick Settings, Screen record) and wait for its countdown to end.
TEXT
    read -rp "4. Enter starts the tour in ten seconds; then leave the phone alone until the last card: "
    ;;
esac
python3 -u lab/devices/tour.py "$device" "$OUT" --series demo-series --dial "$dial" "$@"
