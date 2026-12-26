#!/usr/bin/env bash
# Each mutant rewrites queue_threshold's body, runs the module's tests under lab-levers, restores the file.
set -u
f=server/src/transport/bounded_classify.rs
orig='(min_rtt / 8).clamp(Duration::from_millis(4), Duration::from_millis(16))'
grep -qF "$orig" "$f" || { echo "original line not found"; exit 2; }
while IFS='|' read -r name body; do
  cp "$f" /tmp/bc.orig
  python3 -I -c 'import sys;p,o,n=sys.argv[1:];s=open(p).read();assert s.count(o)==1;open(p,"w").write(s.replace(o,n))' "$f" "$orig" "$body"
  out=$(cd server && cargo test -q --features lab-levers bounded_classify 2>&1)
  failed=$(grep -oE '^    transport::bounded_classify::tests::[a-z0-9_]+' <<<"$out" | sed 's/.*:://' | sort -u | tr '\n' ' ')
  if [ -n "$failed" ]; then echo "$name | caught | $failed"; elif grep -q "error\[" <<<"$out"; then echo "$name | build error"; else echo "$name | SURVIVES"; fi
  cp /tmp/bc.orig "$f"
done <<'M'
ceiling removed (cf33ad156's form)|(min_rtt / 8).max(Duration::from_millis(4))
ceiling 17 ms|(min_rtt / 8).clamp(Duration::from_millis(4), Duration::from_millis(17))
ceiling 15 ms|(min_rtt / 8).clamp(Duration::from_millis(4), Duration::from_millis(15))
floor 5 ms|(min_rtt / 8).clamp(Duration::from_millis(5), Duration::from_millis(16))
floor 3 ms|(min_rtt / 8).clamp(Duration::from_millis(3), Duration::from_millis(16))
no floor|(min_rtt / 8).min(Duration::from_millis(16))
divisor 7|(min_rtt / 7).clamp(Duration::from_millis(4), Duration::from_millis(16))
divisor 9|(min_rtt / 9).clamp(Duration::from_millis(4), Duration::from_millis(16))
M
git diff --quiet -- "$f" && echo "restored"
