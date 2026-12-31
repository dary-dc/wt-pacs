#!/usr/bin/env bash
# wsim.rs (LIST-LIMIT-AND-CONTROLLER's, plus bunched receivers in wsim_late_acks) with bbr-modes.patch in quinn-proto
# 0.11.19: as published (arm u), per-frame ack rate as at 5f37568098 (arm f), per-frame over the longer of the ack and
# send intervals (arm s, plan step 1), the draft's per-packet delivery-rate sample (arm n, plan step 2); two runs per arm in a seeded order, WSIM_MODES=1; rows to stdout, prefixed by arm and run.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
llc="$here/../LIST-LIMIT-AND-CONTROLLER"
dir=$(mktemp -d)
curl -sSL https://static.crates.io/crates/quinn-proto/quinn-proto-0.11.19.crate -o "$dir/q.crate"
echo "0e750cca55fe4f0439a15d0bb529da9651e79993e8e72c61a899a36d462befbe  $dir/q.crate" | sha256sum -c --status
for arm in u f s n; do
  mkdir -p "$dir/$arm" && tar xzf "$dir/q.crate" -C "$dir/$arm"
  crate="$dir/$arm/quinn-proto-0.11.19"
  cp "$here/wsim.rs" "$crate/src/connection/"
  patch -s -p1 -d "$crate" < "$llc/bbr-modes.patch"
  sed -i 's/^mod timer;/mod timer;\n#[cfg(test)]\nmod wsim;/' "$crate/src/connection/mod.rs"
  [[ $arm == f ]] && patch -s -p1 -d "$crate" < "$here/ack-rate-per-frame.patch"
  [[ $arm == s ]] && patch -s -p1 -d "$crate" < "$here/ack-rate-send-interval.patch"
  [[ $arm == n ]] && patch -s -p1 -d "$crate" < "$here/delivery-rate-sample.patch"
  (cd "$crate" && CARGO_TARGET_DIR="$dir/target-$arm" cargo test --release --no-default-features --lib wsim_regions --no-run -q 2>/dev/null)
done
order=$(python3 -c 'import random; r=random.Random(20261231); o=["u","u","f","f","s","s","n","n"]; r.shuffle(o); print(" ".join(o))')
echo "# order $order" >&2
n=0
for arm in $order; do
  n=$((n+1))
  for t in regions late_acks two_sessions; do
    (cd "$dir/$arm/quinn-proto-0.11.19" && WSIM_MODES=1 CARGO_TARGET_DIR="$dir/target-$arm" cargo test --release --no-default-features --lib "wsim_$t" -- --nocapture 2>/dev/null) \
      | grep -E '^(slow|mid|c725|far|fast|near|modes)' | sed "s/^/$arm\t$n\t$t\t/"
  done
done
