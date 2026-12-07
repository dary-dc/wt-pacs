#!/usr/bin/env bash
# The sliding arm's planted faults: each must fail its test. bash lab/window-size/mut.sh, from the tree's root.
set -u
keep=$(mktemp)
m() {
  local f=$1 a=$2 b=$3 t=$4
  cp "$f" "$keep"
  python3 -c "import sys;p,a,b=sys.argv[1:];s=open(p).read();assert s.count(a)==1,a;open(p,'w').write(s.replace(a,b))" "$f" "$a" "$b" || { echo "not applied: $a"; return; }
  if node "$t" >/dev/null 2>&1; then echo "SURVIVED: $f: $a -> $b"; else echo "killed: $f: $a -> $b"; fi
  cp "$keep" "$f"
}
S=lab/window-size/served.mjs M=lab/window-size/meminfo.mjs
m $S '(globalThis.__decoded ?? 0) + 1' '(globalThis.__decoded ?? 0) + 0' lab/window-size/served.test.mjs
m $S '+ f.info.pixels.byteLength' '+ 1' lab/window-size/served.test.mjs
m $S 'decoded: globalThis.__decoded ?? 0, delivered' 'delivered' lab/window-size/served.test.mjs
m $S '"  take(f) {\n", "  take(f) {\n' '"  take(f) {\n", "  take(f) {\n    if (this.store.has(f.frameIndex % this.#n)) return void f.ack?.();\n' lab/window-size/served.test.mjs
m $S '${frameBytes * w}' '${frameBytes * w * 2}' lab/window-size/served.test.mjs
m $M 'read("VmRSS")' 'read("VmHWM")' lab/window-size/meminfo.test.mjs
m $M 'return m ? Number(m[1]) : null;' 'return m ? Number(m[1]) : 0;' lab/window-size/meminfo.test.mjs
m $M 'vmSwapKb: read("VmSwap")' 'vmSwapKb: read("RssAnon")' lab/window-size/meminfo.test.mjs
rm -f "$keep"
