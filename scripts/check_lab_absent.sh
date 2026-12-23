#!/usr/bin/env bash
# The product carries no lab code: nothing of lab/ in the deploy images or the default build, and
# no check module in the web image. head.js's lab gate is the one path to lab/. docs/lines/release.md §Decisions
# Prints every breach, then fails if there was one.
set -euo pipefail
cd "$(dirname "$0")/.."
breaches=0
breach() { echo "FAIL: $*"; breaches=$((breaches + 1)); }

# The shipped stages only: the build stage copies the workspace's lab members, which cargo must load to resolve.
copies=$(awk '/^FROM / { stage = $NF } stage ~ /^(server|web)$/ && /^COPY +([^ ]+ +)*lab\// { print FILENAME ":" FNR ": " $0 }' \
  deploy/Containerfile deploy/Containerfile.prebuilt)
[[ -z "$copies" ]] || breach "a deploy image copies lab/:"$'\n'"$copies"

members=$(sed -n '/^default-members/,/]/p' Cargo.toml | grep -oE '"lab/[^"]*"' || true)
[[ -z "$members" ]] || breach "the default workspace builds a lab crate: $members"

cargo build --release -q -p series-server
target_dir="${CARGO_TARGET_DIR:-$(cargo metadata --format-version 1 --no-deps | python3 -c 'import json,sys; print(json.load(sys.stdin)["target_directory"])')}"
sources=$(tr ' ' '\n' <"$target_dir/release/series-server.d" | grep / | xargs realpath -m | grep -E "^$PWD/lab/" || true)
[[ -z "$sources" ]] || breach "the default series-server compiles lab sources: $(echo $sources)"
stall=$(strings "$target_dir/release/series-server" | grep -c "the session stalled after its byte budget" || true)
[[ "$stall" -eq 0 ]] || breach "the default series-server carries the lab-levers byte stall"

web="$(mktemp -d)"
trap 'rm -rf "$web"' EXIT
WEB_SET=product deploy/web-files.sh "$web" >/dev/null
shipped=$(cd "$web" && find . -type f \( -name 'check*.js' -o -name painter.js -o -path '*/lab/*' \) | sort)
[[ -z "$shipped" ]] || breach "the web image ships check or lab modules: $(echo $shipped)"
named=$(cd "$web" && grep -rlE "[\"'\`]([./]*)/?lab/[A-Za-z0-9_./-]+\.m?js[\"'\`]" . | grep -vx ./client/viewer/head.js | sort || true)
[[ -z "$named" ]] || breach "a web image module other than head.js names a lab/ module: $(echo $named)"

[[ $breaches -eq 0 ]] || { echo "$breaches breach(es) of the lab rule" >&2; exit 1; }
echo "OK: no lab crate, source, lever or module in the images or the default build; lab/ only through head.js's gate"
