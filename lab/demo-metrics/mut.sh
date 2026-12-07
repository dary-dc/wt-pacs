#!/bin/bash
# lab/demo-metrics/mut.sh — each telemetry-counter mutant applied alone (DEMO-METRICS-FIX); its test must fail. Prints KILLED or SURVIVED.
cd "$(git rev-parse --show-toplevel)"
tmp=$(mktemp)
mutate() { # name file old new test
  cp "$2" "$tmp"
  python3 -c "import sys;p,o,n=sys.argv[1:];s=open(p).read();assert s.count(o)==1,('count',s.count(o));open(p,'w').write(s.replace(o,n))" "$2" "$3" "$4" || { echo "NOAPPLY $1"; return; }
  if timeout 300 node "$5" >/dev/null 2>&1; then echo "SURVIVED $1"; else echo "KILLED $1"; fi
  cp "$tmp" "$2"
}
D=client/transport/downloader.js; DT=client/transport/downloader.test.mjs
mutate "wire time from the ask alone" $D 'Math.max(rec.stamps.ask, since)' 'rec.stamps.ask' $DT
mutate "metrics without the link" $D 'link: (await session?.link?.()) ?? null, arrivals' 'link: null, arrivals' $DT
mutate "metrics without arrivals" $D 'arrivals: { ...arrivals } });' 'arrivals: { bytes: 0, frames: 0 } });' $DT
C=client/transport/consumer.js; CT=client/transport/consumer.test.mjs
mutate "consumer: cached not attached" $C 'shift()?.({ ...m, cached: { ...this.#cached } });' 'shift()?.(m);' $CT
mutate "consumer: ended answers nothing waiting" $C 'for (const answer of this.#telemetry.splice(0)) answer(this.#ended());' '' $CT
V=client/view/controller.js; VT=client/view/controller.test.mjs
mutate "controller: arrivals dropped" $V "paintMs: mean(this.#times.paint), link, arrivals," "paintMs: mean(this.#times.paint), link," $VT
S=client/viewer/screen.js; ST=client/viewer/screen.test.mjs
mutate "screen: kept ahead not in the cached" $S 'cached ${m.cached.ahead + m.cached.decoded}' 'cached ${m.cached.decoded}' $ST
mutate "controller: behind counted ahead" $V 'decodedBehind: inARow(-step)' 'decodedBehind: inARow(step)' $VT
mutate "screen: no x8" $S '(8 * (bytes(m) - bytes(before)))' '((bytes(m) - bytes(before)))' $ST
mutate "screen: ended poll's null arrivals read as 0" $S 'const bytes = (p) => p?.arrivals?.bytes;' 'const bytes = (p) => p?.arrivals?.bytes ?? 0;' $ST
