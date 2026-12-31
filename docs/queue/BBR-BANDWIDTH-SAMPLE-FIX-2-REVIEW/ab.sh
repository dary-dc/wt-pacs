#!/usr/bin/env bash
# The review's rerun: BBR-BANDWIDTH-SAMPLE-FIX-2's wsim.rs and bbr-modes.patch, the draft's sample as pushed (arm n,
# whose rows must equal FIX-2's arm n) and three probe arms on it from arms.py (d, g, e); two runs per arm in a seeded
# order, WSIM_MODES=1; rows to stdout, prefixed by arm and run.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
fix2="$here/../BBR-BANDWIDTH-SAMPLE-FIX-2"
llc="$here/../LIST-LIMIT-AND-CONTROLLER"
dir=$(mktemp -d)
curl -sSL https://static.crates.io/crates/quinn-proto/quinn-proto-0.11.19.crate -o "$dir/q.crate"
echo "0e750cca55fe4f0439a15d0bb529da9651e79993e8e72c61a899a36d462befbe  $dir/q.crate" | sha256sum -c --status
for arm in n d g e; do
  mkdir -p "$dir/$arm" && tar xzf "$dir/q.crate" -C "$dir/$arm"
  crate="$dir/$arm/quinn-proto-0.11.19"
  cp "$fix2/wsim.rs" "$crate/src/connection/"
  patch -s -p1 -d "$crate" < "$llc/bbr-modes.patch"
  sed -i 's/^mod timer;/mod timer;\n#[cfg(test)]\nmod wsim;/' "$crate/src/connection/mod.rs"
  patch -s -p1 -d "$crate" < "$fix2/delivery-rate-sample.patch"
  [[ $arm == n ]] || python3 -I "$here/arms.py" "$arm" "$crate"
  (cd "$crate" && CARGO_TARGET_DIR="$dir/target-$arm" cargo test --release --no-default-features --lib wsim_regions --no-run -q 2>/dev/null)
done
order=$(python3 -c 'import random; r=random.Random(20261231); o=["n","n","d","d","g","g","e","e"]; r.shuffle(o); print(" ".join(o))')
echo "# order $order" >&2
n=0
for arm in $order; do
  n=$((n+1))
  for t in regions late_acks two_sessions; do
    (cd "$dir/$arm/quinn-proto-0.11.19" && WSIM_MODES=1 CARGO_TARGET_DIR="$dir/target-$arm" cargo test --release --no-default-features --lib "wsim_$t" -- --nocapture 2>/dev/null) \
      | grep -E '^(slow|mid|c725|far|fast|near|modes)' | sed "s/^/$arm\t$n\t$t\t/"
  done
done
