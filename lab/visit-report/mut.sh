#!/bin/bash
# lab/visit-report/mut.sh — each mutant of the telemetry's delivery clock and address applied alone (TELEMETRY-ONE-STEP); its test must fail.
cd "$(git rev-parse --show-toplevel)"
tmp=$(mktemp)
mutate() { # name file old new test
  cp "$2" "$tmp"
  python3 -c "import sys;p,o,n=sys.argv[1:];s=open(p).read();assert s.count(o)==1,('count',s.count(o));open(p,'w').write(s.replace(o,n))" "$2" "$3" "$4" || { echo "NOAPPLY $1"; return; }
  if timeout 300 node "$5" >/dev/null 2>&1; then echo "SURVIVED $1"; else echo "KILLED $1"; fi
  cp "$tmp" "$2"
}
V=client/view/controller.js; VT=client/view/controller.test.mjs
mutate "every slice viewable never stamped" $V 'this.#viewable.size === this.#n)' 'this.#viewable.size > this.#n)' $VT
mutate "an exact frame on request not counted exact" $V '          this.#delivered(i, true);' '' $VT
mutate "a level picture counted exact" $V 'this.#delivered(i, info.exact === true);' 'this.#delivered(i, info.exact !== false);' $VT
mutate "a level picture's decode timed as an exact frame's" $V 'route === "htj2k-level" ? "level"' 'route === "htj2k" ? "level"' $VT
mutate "an exact frame on request not timed" $V '        this.#timeDecode(info);' '' $VT
T=client/viewer/telemetry.js; TT=client/viewer/telemetry.test.mjs
mutate "any value of the address turns it on" $T 'q.get("telemetry") === "1"' 'q.has("telemetry")' $TT
mutate "every slice viewable read from the exact one" $T 'allViewableMs: ms(t?.allViewableMs)' 'allViewableMs: ms(t?.allExactMs)' $TT
mutate "the fill's frames dropped" $T ', fillFrames: page.fillFrames }' ' }' $TT
mutate "who turned it on dropped" $T 'sent, by: page.by, openMs' 'sent, openMs' $TT
S=client/viewer/screen.js; ST=client/viewer/screen.test.mjs
mutate "the panel shows a kind never decoded" $S '.filter(([, x]) => x !== null)' '.filter(() => true)' $ST
mutate "the address not carried by the list's links" $S '["strip", "telemetry", "overlay"]' '["strip", "metrics", "overlay"]' $ST
