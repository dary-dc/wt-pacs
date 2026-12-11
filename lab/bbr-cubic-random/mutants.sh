#!/usr/bin/env bash
# BBR-CUBIC-RANDOM step 2: the crate's tests pass, then each mutation of the clause a test states must fail them.
set -uo pipefail
cd "$(git -C "$(dirname "$0")" rev-parse --show-toplevel)"
F=lab/cc-classify/src/lib.rs
cargo test -q -p cc-classify >/dev/null 2>&1 && echo "unmutated: pass" || { echo "unmutated: FAIL"; exit 1; }
while IFS='|' read -r name from to; do
  cp "$F" "$F.orig"
  python3 -c 'import sys; p,a,b=sys.argv[1:]; s=open(p).read(); assert s.count(a)==1, a; open(p,"w").write(s.replace(a,b))' "$F" "$from" "$to"
  if cargo test -q -p cc-classify >/dev/null 2>&1; then echo "$name: SURVIVED"; else echo "$name: killed"; fi
  mv "$F.orig" "$F"
done <<'M'
never skip|            return;|            {}
persistent may skip|!persistent && lost_bytes|lost_bytes
CE may skip|lost_bytes > 0 && self|self
a fixed 10 ms q*|(min_rtt / 8).max(Duration::from_millis(4))|{ let _ = min_rtt; Duration::from_millis(10) }
skip before any sample|!self.min_rtt.is_zero() && |
<= at the bar|self.rtt_latest < self.min_rtt|self.rtt_latest <= self.min_rtt
M
git diff --quiet -- "$F" && echo "source restored"
