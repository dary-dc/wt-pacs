#!/usr/bin/env bash
# The fix's mutants redone at the tip of claude/wifi-loss-websocket-fix, in a work tree at $1; each line: name, file, old, new, test.
cd "$1" || exit 2
D="node client/transport/downloader.test.mjs"
T="bash client/transport/ts/build.sh >/dev/null 2>&1 && node client/transport/ts/test/run.mjs"
S="node client/viewer/screen.test.mjs"
mut() {
  local name=$1 file=$2 old=$3 new=$4 cmd=$5
  python3 - "$file" "$old" "$new" <<'P' || { echo "$name: PATTERN NOT FOUND"; return; }
import sys; p,o,n=sys.argv[1:]; s=open(p).read()
assert s.count(o)==1, s.count(o)
open(p,'w').write(s.replace(o,n))
P
  out=$(timeout 300 bash -c "$cmd" 2>&1); rc=$?
  echo "$name: rc=$rc $( [ $rc -ne 0 ] && echo KILLED || echo SURVIVED ) $(echo "$out" | grep -E 'FAIL|[0-9]+ failed|AssertionError' | head -1 | cut -c1-160)"
  git checkout -q -- "$file" client/transport/ts/dist 2>/dev/null
}
mut type-not-recorded client/transport/downloader.js "if (type !== linkType) networkMoved = true;" "" "$D"
mut offline-not-recorded client/transport/downloader.js "  networkMoved = true;
  watch();" "  watch();" "$D"
mut not-cleared client/transport/downloader.js "  sessionBytes = 0;
  networkMoved = false;" "  sessionBytes = 0;" "$D"
mut every-change client/transport/downloader.js "if (type !== linkType) networkMoved = true;" "networkMoved = true;" "$D"
mut lost-ignores client/transport/downloader.js "!idle && !networkMoved &&" "!idle &&" "$D"
mut markClosed-dropped client/transport/ts/ws-session.ts "      this.markClosed(closed);
" "" "$T"
mut lastError-clause client/viewer/screen.js " && !(k < errorsWhenShown.get(askedAgain(e)))" "" "$S"
mut lt-to-le client/viewer/screen.js "!(k < errorsWhenShown" "!(k <= errorsWhenShown" "$S"
mut lossless-lookahead client/viewer/screen.js "(?!lossless: )" "" "$S"
