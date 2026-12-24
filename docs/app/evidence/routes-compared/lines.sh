#!/bin/bash
# usage: lines.sh <rev>, run in the repository; tests, checks, rigs and built files are not in any list
r=${1:?rev}
part() {
  local name=$1; shift; local t=0 f n
  for f in "$@"; do n=$(git show "$r:$f" | wc -l); t=$((t + n)); echo "  $n $f"; done
  echo "$name $t"
}
part transport-ts client/transport/ts/{frame-session,session,wire,ws-session}.ts
part rust-session client/transport/wasm/src/{lib,session}.rs
part planner client/view/{controller,store}.js
part downloader client/transport/downloader.js
part consumer client/transport/consumer.js
part cache client/transport/cache.js
part decoders-glue $(git ls-tree --name-only "$r" client/decode/ | grep '\.js$')
part painter client/paint/{paint-worker,painter,voi}.js
part view-worker client/view/{view-worker,presets}.js
part view-and-clock client/view/{view,clock}.js
part screens client/viewer/{dial-link,fullscreen,head,list,pair,screen,slider,strip,touch,viewer}.js client/viewer/{index,list}.html
part telemetry $(git ls-tree --name-only "$r" client/telemetry/ | grep '\.ts$') client/viewer/telemetry.js
t=0
for f in $(git ls-tree --name-only "$r" client/native/src/ | grep '\.rs$'); do
  n=$(git show "$r:$f" | awk '/^#\[cfg\(test\)\]/{exit} {c++} END{print c+0}'); t=$((t + n)); echo "  $n $f"
done
echo "native-without-tests $t"
