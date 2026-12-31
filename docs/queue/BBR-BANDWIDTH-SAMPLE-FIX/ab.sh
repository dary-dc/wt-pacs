#!/usr/bin/env bash
# LIST-LIMIT-AND-CONTROLLER's wsim.rs with bbr-modes.patch in quinn-proto 0.11.19 as published (arm u) and with
# ack-rate-per-frame.patch (arm p), two runs per arm in a seeded order, WSIM_MODES=1; rows to stdout, prefixed by arm and run.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
llc="$here/../LIST-LIMIT-AND-CONTROLLER"
dir=$(mktemp -d)
curl -sSL https://static.crates.io/crates/quinn-proto/quinn-proto-0.11.19.crate -o "$dir/q.crate"
for arm in u p; do
  mkdir -p "$dir/$arm" && tar xzf "$dir/q.crate" -C "$dir/$arm"
  crate="$dir/$arm/quinn-proto-0.11.19"
  cp "$llc/wsim.rs" "$crate/src/connection/"
  patch -s -p1 -d "$crate" < "$llc/bbr-modes.patch"
  sed -i 's/^mod timer;/mod timer;\n#[cfg(test)]\nmod wsim;/' "$crate/src/connection/mod.rs"
  [[ $arm == p ]] && patch -s -p1 -d "$crate" < "$here/quinn-proto-0.11.19-ack-rate-per-frame.patch"
  (cd "$crate" && CARGO_TARGET_DIR="$dir/target-$arm" cargo test --release --no-default-features --lib wsim_regions --no-run -q 2>/dev/null)
done
order=$(python3 -c 'import random; r=random.Random(20261231); o=["u","u","p","p"]; r.shuffle(o); print(" ".join(o))')
echo "# order $order" >&2
n=0
for arm in $order; do
  n=$((n+1))
  for t in regions late_acks two_sessions; do
    (cd "$dir/$arm/quinn-proto-0.11.19" && WSIM_MODES=1 CARGO_TARGET_DIR="$dir/target-$arm" cargo test --release --no-default-features --lib "wsim_$t" -- --nocapture 2>/dev/null) \
      | grep -E '^(slow|mid|c725|far|fast|near|modes)' | sed "s/^/$arm\t$n\t$t\t/"
  done
done
