#!/bin/bash
# Each review's downloader mutants, applied alone on the joined tree, the suite run, restored.
cd "$(git rev-parse --show-toplevel)"
F=client/transport/downloader.js
mut() {
  name=$1; shift
  python3 -I - "$F" "$@" <<'PY' || { echo "$name: not applied"; return; }
import sys; f=sys.argv[1]; s=open(f).read()
for o,n in zip(sys.argv[2::2], sys.argv[3::2]):
    assert s.count(o)==1, (o, s.count(o)); s=s.replace(o,n)
open(f,'w').write(s)
PY
  out=$(timeout 300 node client/transport/downloader.test.mjs 2>&1)
  echo "$name: exit $? | $(echo "$out" | grep -iE 'FAIL|not ok|TypeError|failed' | head -3 | cut -c1-200 | tr '\n' ' ')"
  git checkout -q -- "$F"
}
# 1037 (EXACT-DECODER-HANG-REVIEW)
mut 1037-no-arm '  if (++d.outstanding === 1) arm(d);
  exact.held.add(index);' '  d.outstanding += 1;
  exact.held.add(index);'
mut 1037-no-lost-check "  if (d.lost) return void fail(index, \`exact decoder \${d.id} never came up\`);
" ''
mut 1037-decoder-read-early '  let bytes = cache?.has(index) ? await cache.read(index) : null;' '  const d0 = exact.decoder;
  let bytes = cache?.has(index) ? await cache.read(index) : null;' '  const d = exact.decoder;
  await d.up;' '  const d = d0;
  await d.up;'
# 1034 (DIAL-ONE-SESSION-REVIEW)
mut 1034-no-guard-atop-connect '  if (session && !session.stats().closed) return;
  const mine' '  const mine'
mut 1034-no-epoch-check '  if (ep !== epoch) return void next.close();
  adopt(next);' '  adopt(next);'
mut 1034-no-endEpoch '  endEpoch(OVERTAKEN);
  epochOver = new' '  epochOver = new'
mut 1034-overtaken-not-rejoined '=== OVERTAKEN) return await connect();' '=== OVERTAKEN) return;'
# 1051 (OVERTAKEN-FALLBACK-NO-EFFECTS-REVIEW): the line dropped; the line after the flip
mut 1051-line-dropped '    if (ep !== epoch) return next;
' ''
mut 1051-after-flip '    if (ep !== epoch) return next;
    overWebSocket = !overWebSocket;' '    overWebSocket = !overWebSocket;
    if (ep !== epoch) return next;'
# 1043 (CHANGE-DURING-RESUME-DIAL-REVIEW): the overtake call dropped
mut 1043-overtake-dropped '  if (moved && resuming && !session) overtake();
' ''
