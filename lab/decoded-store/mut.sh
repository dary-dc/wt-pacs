#!/usr/bin/env bash
# Each mutant breaks one claim of arm.test.mjs; every one must fail it.   TREE=<the tip's checkout> lab/decoded-store/mut.sh
set -uo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
MUTANTS=(
  "arm.js|if (!written.has(k) \&\& writing !== k) stats.letGoUnwritten += 1;|if (!written.has(k)) stats.letGoUnwritten += 1;|a frame being written counted unwritten"
  "arm.js|return misses.filter((i) => !written.has(i));|return misses;|held misses sent to the downloader too"
  "arm.js|ok: digest(new Uint8Array(pixels)) === head.digest|ok: true|the digest not checked"
  "arm.js|while (reading.size < readers \&\& queue.length)|while (queue.length)|readers not bounded"
  "arm.js|sort((a, b) => rank(b) - rank(a))|sort((a, b) => rank(a) - rank(b))|the nearest frame written first"
  "arm.js|if (/^\\\\d+\$/.test(name)) out.add(Number(name));|void name;|a reopened store lists nothing"
  "patch.mjs|if (s.split(a).length !== 2)|if (false)|a moved text not caught"
)
killed=0
for m in "${MUTANTS[@]}"; do
  IFS='|' read -r file from to what <<<"$m"
  dir="$(mktemp -d)"
  cp "$HERE"/{arm.js,patch.mjs,arm.test.mjs} "$dir"
  sed -i "s|$from|$to|" "$dir/$file"
  if cmp -s "$HERE/$file" "$dir/$file"; then echo "NOT APPLIED: $what"; continue; fi
  if node --test "$dir/arm.test.mjs" >/dev/null 2>&1; then echo "SURVIVED: $what"; else echo "killed: $what"; killed=$((killed + 1)); fi
done
echo "$killed of ${#MUTANTS[@]} killed"
