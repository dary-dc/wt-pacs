cd "$(git rev-parse --show-toplevel)"
P=client/viewer/viewer.js; tmp=$(mktemp)
mutate() { # name old new
  cp $P "$tmp"
  python3 -c "import sys;p,o,n=sys.argv[1:];s=open(p).read();assert s.count(o)==1,('count',s.count(o));open(p,'w').write(s.replace(o,n))" $P "$2" "$3" || { echo "NOAPPLY $1"; return; }
  out=$(NODE_PATH=$(npm root -g) timeout 600 node lab/visit-report/check.mjs 2>&1)
  if [ $? -eq 0 ]; then echo "SURVIVED $1"; else echo "KILLED $1: $(grep FAIL <<<"$out" | head -2 | tr '\n' ' ')"; fi
  cp "$tmp" $P
}
mutate "the fill's send goes with telemetry off" '  if (!visit.filled || !visit.sending || visit.fillSent) return;' '  if (!visit.filled || visit.fillSent) return;'
mutate "the fill's send not tried at the fill (only at the turning on)" '    visit.filled ||= p.fillMs !== null;
    sendFilled();' '    visit.filled ||= p.fillMs !== null;'
mutate "the fill's send waits for nothing (sent before the fill ends)" '  if (!visit.filled || !visit.sending || visit.fillSent) return;' '  if (!visit.sending || visit.fillSent) return;'
