#!/usr/bin/env bash
# ENDPOINT-ORIGIN-REVIEW's mutants: each applied alone, the origin tests run, the tree restored.
cd /home/user/eo/server
run() { name=$1 file=$2 from=$3 to=$4
  python3 - "$file" "$from" "$to" <<'PY' || { echo "$name: pattern not found"; return; }
import sys; f,a,b=sys.argv[1:]; s=open(f).read()
assert s.count(a)==1, s.count(a); open(f,'w').write(s.replace(a,b))
PY
  if timeout 600 cargo test --lib origin >/tmp/mut-$name.log 2>&1; then echo "$name: SURVIVED"; else echo "$name: killed ($(grep -c FAILED /tmp/mut-$name.log) FAILED lines)"; fi
  git checkout -q -- "$file"
}
run M1-no-origin-refused src/transport/origin.rs 'else { return true }' 'else { return false }'
run M2-samehost-any src/transport/origin.rs '.is_some_and(|(_, host_port)| host(host_port).eq_ignore_ascii_case(host(authority)))' '.is_some()'
run M3-quic-unchecked src/transport/server.rs 'if !sessions.origins.admit(session_request.origin()' 'if false && !sessions.origins.admit(session_request.origin()'
run M4-ws-unchecked src/transport/websocket.rs 'if !sessions.origins.admit(origin, host)' 'if false && !sessions.origins.admit(origin, host)'
run M5-list-ignored src/transport/origin.rs 'if listed.is_empty() {' 'if true {'
run M6-quic-404 src/transport/server.rs 'session_request.forbidden().await' 'session_request.not_found().await'
run M7-host-prefix src/transport/origin.rs "None => host_port.split(':').next().unwrap_or_default()," "None => host_port.get(..3).unwrap_or(host_port),"
run M8-parse-path-ok src/transport/origin.rs "host_port.contains(['/', '?', '#'])" "false"
