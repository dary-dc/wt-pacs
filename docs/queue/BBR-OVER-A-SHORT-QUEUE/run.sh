#!/usr/bin/env bash
# The short-queue model: quinn-proto 0.11.19 as published (arm u) and with PR 1108's delivery-rate sample (arm n), each
# with wsim.rs (BBR-BANDWIDTH-SAMPLE-FIX-2's, plus wsim_short_queue) and wsim_bound.rs (the server's bbr-bound); rows to stdout.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
q="$here/.."
dir=${WSIM_DIR:-$(mktemp -d)}
[[ -f $dir/q.crate ]] || curl -sSL https://static.crates.io/crates/quinn-proto/quinn-proto-0.11.19.crate -o "$dir/q.crate"
echo "0e750cca55fe4f0439a15d0bb529da9651e79993e8e72c61a899a36d462befbe  $dir/q.crate" | sha256sum -c --status
for arm in u n; do
  rm -rf "$dir/$arm" && mkdir -p "$dir/$arm" && tar xzf "$dir/q.crate" -C "$dir/$arm"
  crate="$dir/$arm/quinn-proto-0.11.19"
  cp "$here/wsim.rs" "$here/wsim_bound.rs" "$crate/src/connection/"
  patch -s -p1 -d "$crate" < "$q/LIST-LIMIT-AND-CONTROLLER/bbr-modes.patch"
  sed -i 's/^mod timer;/mod timer;\n#[cfg(test)]\nmod wsim;\n#[cfg(test)]\nmod wsim_bound;/' "$crate/src/connection/mod.rs"
  [[ $arm == n ]] && patch -s -p1 -d "$crate" < "$q/BBR-BANDWIDTH-SAMPLE-FIX-2/delivery-rate-sample.patch"
  (cd "$crate" && CARGO_TARGET_DIR="$dir/target-$arm" cargo test --release --no-default-features --lib wsim_short_queue --no-run -q 2>&1 | grep -E '^error' -A5 || true)
done
for arm in u n u n; do
  (cd "$dir/$arm/quinn-proto-0.11.19" && WSIM_MODES=1 CARGO_TARGET_DIR="$dir/target-$arm" cargo test --release --no-default-features --lib wsim_short_queue -- --nocapture --test-threads 1 2>/dev/null) \
    | grep -E '^(r40|r150|c725|modes)' | sed "s/^/$arm\t/"
done
