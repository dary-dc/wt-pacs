#!/usr/bin/env bash
# Runs wsim.rs inside quinn-proto 0.11.19 from crates.io; prints the rows to stdout.
set -euo pipefail
dir=$(mktemp -d)
curl -sSL https://static.crates.io/crates/quinn-proto/quinn-proto-0.11.19.crate | tar xz -C "$dir"
crate="$dir/quinn-proto-0.11.19"
cp "$(dirname "$0")/wsim.rs" "$crate/src/connection/"
sed -i 's/^mod timer;/mod timer;\n#[cfg(test)]\nmod wsim;/' "$crate/src/connection/mod.rs"
cd "$crate"
for t in regions late_acks two_sessions; do
  cargo test --release --no-default-features --lib "wsim_$t" -- --nocapture 2>/dev/null | grep -E '^(slow|mid|c725|far|fast|near)'
done
