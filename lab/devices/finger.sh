#!/usr/bin/env bash
# The finger check, from any state: real touches on the phone's viewer, then the owner's hand, each gesture recorded. lab/devices/README.md §The finger check
#   lab/devices/finger.sh phone [--no-hand]    the phone over Wi-Fi, its page and DevTools over adb
#   lab/devices/finger.sh dry                  the first half in headless Chromium at 412 CSS px, touch on
set -euo pipefail
cd "$(dirname "$0")/../.."
ROOT=$PWD
usage() { sed -n '3,4s/^# *//p' "$0"; exit 2; }
die() { echo "refused: $*" >&2; exit 1; }
device=${1:-}
[[ $device == phone || $device == dry ]] || usage
shift
OUT=$ROOT/target/finger-$device

mkdir -p "$OUT"
exec 9>"$OUT/lock"
flock -n 9 || die "a finger check is already running here"
echo "building the server (a minute or two the first time)"
nice -n 19 cargo build --release -j2 -p series-server &>"$OUT/build.log" || { cat "$OUT/build.log"; die "the server did not build"; }
if ! command -v openssl >/dev/null; then
  export OPENSSL="podman run --rm -i --network none --security-opt label=disable -v $ROOT:$ROOT docker.io/library/node:22 openssl"
fi
mkdir -p server/dev-cert
server/scripts/gen_dev_cert.sh --if-needed
taken=$(! command -v ss >/dev/null || ss -Hltunp | grep -E ':(4433|8765|9222) ' || true)
[[ -z $taken ]] || die "the check's ports are taken; stop what holds them:"$'\n'"$taken"

dial=127.0.0.1
case $device in
  dry)
    export ADB=$ROOT/lab/devices/fake_adb.sh CHROME=${CHROME:-$ROOT/lab/devices/headless_chrome.sh} PROFILE=$OUT/profile
    export CHROME_FLAGS="--window-size=412,915 --ignore-certificate-errors-spki-list=$(cd lab/devices && python3 -c 'import release_round as r; print(r.spki_hash(open("../../server/dev-cert/cert.pem").read()))')"
    rm -rf "${PROFILE:?}" && mkdir -p "$PROFILE"
    ;;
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

2. The phone: on the same Wi-Fi, unlocked, charging, Chrome closed. Keep your fingers off it until the terminal asks for your hand.
TEXT
    read -rp "3. Enter starts: "
    ;;
esac
python3 -u lab/devices/finger.py "$device" "$OUT" --series "${SERIES:-demo-series}" --dial "$dial" "$@"
