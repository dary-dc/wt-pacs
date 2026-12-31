#!/usr/bin/env bash
# LIST-LIMIT-AND-CONTROLLER's wsim.rs in quinn-proto 0.11.19 as published (arm u) and with
# startup-app-limited.patch (arm p), two runs per arm in a seeded order; rows to stdout, each prefixed by arm and run.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
wsim="$here/../LIST-LIMIT-AND-CONTROLLER/wsim.rs"
dir=$(mktemp -d)
curl -sSL https://static.crates.io/crates/quinn-proto/quinn-proto-0.11.19.crate -o "$dir/q.crate"
for arm in u p; do
  mkdir -p "$dir/$arm" && tar xzf "$dir/q.crate" -C "$dir/$arm"
  crate="$dir/$arm/quinn-proto-0.11.19"
  cp "$wsim" "$crate/src/connection/"
  sed -i 's/^mod timer;/mod timer;\n#[cfg(test)]\nmod wsim;/' "$crate/src/connection/mod.rs"
  [[ $arm == p ]] && patch -s -d "$crate" -p1 < "$here/quinn-proto-0.11.19-startup-app-limited.patch"
  (cd "$crate" && CARGO_TARGET_DIR="$dir/target-$arm" cargo test --release --no-default-features --lib wsim_regions --no-run -q 2>/dev/null)
done
order=$(python3 -c 'import random; r=random.Random(20261231); o=["u","u","p","p"]; r.shuffle(o); print(" ".join(o))')
echo "# order $order" >&2
n=0
for arm in $order; do
  n=$((n+1))
  for t in regions late_acks two_sessions; do
    (cd "$dir/$arm/quinn-proto-0.11.19" && CARGO_TARGET_DIR="$dir/target-$arm" cargo test --release --no-default-features --lib "wsim_$t" -- --nocapture 2>/dev/null) \
      | grep -E '^(slow|mid|c725|far|fast|near)' | sed "s/^/$arm\t$n\t$t\t/"
  done
done
