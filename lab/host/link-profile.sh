#!/usr/bin/env bash
# link-profile.sh <profile> <hold_s>: the profile on the product's egress for <hold_s>, then removed: docs/design/lab-host.md §10.
set -euo pipefail
profile=${1:?link-profile.sh <profile> <hold_s>}
hold=${2:?link-profile.sh <profile> <hold_s>}
[[ $hold =~ ^[0-9]{1,4}$ ]] && ((hold >= 1 && hold <= 3600)) || { echo "hold_s: 1 to 3600"; exit 2; }
helper=(sudo -n /usr/local/sbin/wt-pacs-egress-profile)
[[ -n ${EGRESS_PROFILE:-} ]] && helper=("$EGRESS_PROFILE")
log=${RESULTS:?}/profile.csv

stamp() { echo "$1,$(date -u +%s%3N),$profile" >>"$log"; }
release() {
  "${helper[@]}" show >"$RESULTS/qdisc.txt" || true
  "${helper[@]}" clear
  stamp cleared
}

echo "event,utc_ms,profile" >"$log"
trap release EXIT
trap 'exit 143' TERM INT
# The helper's own deadline outlives the runner's SIGKILL, which comes 30 s after its SIGTERM.
"${helper[@]}" apply "$profile" $((hold + 60))
stamp applied
sleep "$hold" &
wait $!
