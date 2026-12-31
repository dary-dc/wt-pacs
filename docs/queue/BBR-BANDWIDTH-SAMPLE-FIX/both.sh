#!/usr/bin/env bash
# Exploratory, one run: ab.sh's patched arm with BBR-HELD-STARTUP-FIX's startup-app-limited.patch as well (arm b).
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
llc="$here/../LIST-LIMIT-AND-CONTROLLER"
dir=$(mktemp -d)
curl -sSL https://static.crates.io/crates/quinn-proto/quinn-proto-0.11.19.crate | tar xz -C "$dir"
crate="$dir/quinn-proto-0.11.19"
cp "$llc/wsim.rs" "$crate/src/connection/"
patch -s -p1 -d "$crate" < "$llc/bbr-modes.patch"
sed -i 's/^mod timer;/mod timer;\n#[cfg(test)]\nmod wsim;/' "$crate/src/connection/mod.rs"
patch -s -p1 -d "$crate" < "$here/quinn-proto-0.11.19-ack-rate-per-frame.patch"
patch -s -p1 -d "$crate" < "$here/../BBR-HELD-STARTUP-FIX/quinn-proto-0.11.19-startup-app-limited.patch"
for t in regions late_acks two_sessions; do
  (cd "$crate" && WSIM_MODES=1 cargo test --release --no-default-features --lib "wsim_$t" -- --nocapture 2>/dev/null) \
    | grep -E '^(slow|mid|c725|far|fast|near|modes)' | sed "s/^/b\t5\t$t\t/"
done
