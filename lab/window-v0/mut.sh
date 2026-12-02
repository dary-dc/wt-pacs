#!/usr/bin/env bash
# lab/window-v0/mut.sh — each keep-ahead mutant applied alone; its test must fail. Prints KILLED or SURVIVED per mutant.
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
mutate "store: wanted is the whole order" $S 'this.#wanted = new Set(order.slice(0, decodeFirst));' 'this.#wanted = new Set(order);' $CT
mutate "store: decode count of the order, not its misses" $S 'const decoded = misses.filter((i) => this.#wanted.has(i)).length;' 'const decoded = decodeFirst;' $CT
mutate "controller: keep-ahead off" $C 'this.#keepAhead = keepAhead && fillMode && budget < this.#n;' 'this.#keepAhead = false;' $CT
mutate "downloader: kept frames decoded" $D 'if (rec.priority !== "keep") return false;' 'if (rec.priority !== "keep" || true) return (rec.priority = rec.priority === "keep" ? "fill" : rec.priority), false;' $DT
mutate "downloader: every keep frame kept" $D '  if (order.has(index)) rec.priority = "fill";' '' $DT
mutate "downloader: no wait for the run on the wire" $D 'if (keepStopped || !keepOrder.length || wanted.size ||' 'if (keepStopped || !keepOrder.length ||' $DT
mutate "downloader: no G·T bound" $D 'keepOrder.slice(0, Math.floor((goodput * KEEP_MS) / frameBytes))' 'keepOrder' $DT
mutate "downloader: quiet waits for the keep part" $D 'const isQuiet = () => [...wanted].every((i) => records.get(i)?.priority === "keep") &&' 'const isQuiet = () => wanted.size === 0 &&' $DT
mutate "downloader: a failed kept decode final at once" $D 'if (!cfg.keepAhead || !rec?.stamps.cacheRead || !isKey(index) || refetched.has(index)) return false;' 'return false;' $DT
mutate "downloader: a failed kept decode asked forever" $D '  refetched.add(index);' '' $DT
mutate "downloader: a refused keep frame fails as any" $D '  if (records.get(index)?.priority === "keep") return void unkeep(index);' '' $DT
mutate "downloader: a refused keep frame asked again" $D $'  wanted.delete(index);\n  unkept.add(index);' '  wanted.delete(index);' $DT
mutate "downloader: the keep part asks a frame again" $D $'  toCache(index, bytes, true);\n  unkept.add(index);' '  toCache(index, bytes, true);' $DT
mutate "downloader: the keep part goes on when the cache did not keep" $D '  keepStopped ||= !cache.has(index);' '' $DT
mutate "downloader: a failed kept decode past its keyframe asked again" $D ' || !isKey(index)' '' $DT
mutate "downloader: a run issued twice at its end" $D 'if (frame.frameIndex === to && runs === issued) issueFill();' 'if (frame.frameIndex === to) issueFill();' $DT
mutate "downloader: a refused run issued twice" $D '      if (runs === issued) issueFill();' '      issueFill();' $DT
mutate "downloader: want's decode count ignored" $D 'order = new Set(wholeGroups(indices.slice(0, decodeFirst)));' 'order = new Set(wholeGroups(indices));' $DT
mutate "cache: a write on disk lands after its drop" $K '      if (current()) listed.add(i);' '      listed.add(i);' $KT
mutate "cache: a write on disk left after its drop" $K '      else await dir.removeEntry(String(i)).catch(() => {});' '' $KT
mutate "cache: a dropped write kept in memory" $K '      if (!onDisk && current()) remember(i, bytes);' '      if (!onDisk) remember(i, bytes);' $KT
mutate "cache: a dropped write leaves the waiting count twice" $K $'      if (current()) {\n        pending.delete(i);' $'      {\n        pending.delete(i);' $KT
mutate "cache: room unbounded" $K 'const room = () => (onDisk ? Infinity : MEMORY_BYTES - inMemory);' 'const room = () => Infinity;' $KT
mutate "cache: drop leaves the file" $K '    if (listed.delete(i)) await dir.removeEntry(String(i)).catch(() => {});' '    listed.delete(i);' $KT
mutate "cache: no waiting count" $K '    waiting += bytes.length;' '' $KT
