#!/usr/bin/env bash
# lab/window-v0/mut.sh — each window mutant applied alone; its test must fail. Prints KILLED or SURVIVED per mutant.
set -uo pipefail
cd "$(dirname "$0")/../.."
mutate() {
  local name=$1 file=$2 old=$3 new=$4 test=$5
  cp "$file" "$file.orig"
  OLD="$old" NEW="$new" python3 -c 'import os,sys; p=sys.argv[1]; s=open(p).read(); o=os.environ["OLD"]; assert s.count(o)==1, o; open(p,"w").write(s.replace(o, os.environ["NEW"]))' "$file" || { mv "$file.orig" "$file"; echo "BAD $name"; return; }
  if node "$test" >/dev/null 2>&1; then echo "SURVIVED $name"; else echo "KILLED $name"; fi
  mv "$file.orig" "$file"
}
C=client/view/controller.js; S=client/view/store.js; D=client/transport/downloader.js; K=client/transport/cache.js
CT=client/view/controller.test.mjs; DT=client/transport/downloader.test.mjs; KT=client/transport/cache.test.mjs
mutate "order: no side term" $C 'const rank = toward ? (j) => side(j) * n + distance(j)' 'const rank = toward ? (j) => distance(j)' $CT
mutate "order: no floor of two groups" $C 'g > 1 ? Math.max(2, Math.floor(w / g)) : w' 'g > 1 ? Math.floor(w / g) : w' $CT
mutate "downloader: a run issued twice at its end" $D 'if (frame.frameIndex === to && runs === issued) issueFill();' 'if (frame.frameIndex === to) issueFill();' $DT
mutate "downloader: a refused run issued twice" $D '      if (runs === issued) issueFill();' '      issueFill();' $DT
mutate "cache: a write on disk lands after its drop" $K '      if (current()) listed.add(i);' '      listed.add(i);' $KT
mutate "cache: a write on disk left after its drop" $K '      else await dir.removeEntry(String(i)).catch(() => {});' '' $KT
mutate "cache: a dropped write kept in memory" $K '      if (!onDisk && current()) remember(i, bytes);' '      if (!onDisk) remember(i, bytes);' $KT
mutate "cache: a dropped write leaves the waiting count twice" $K $'      if (current()) {\n        pending.delete(i);' $'      {\n        pending.delete(i);' $KT
mutate "cache: drop leaves the file" $K '    if (listed.delete(i)) await dir.removeEntry(String(i)).catch(() => {});' '    listed.delete(i);' $KT
mutate "cache: no waiting count" $K '    waiting += bytes.length;' '' $KT
