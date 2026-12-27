#!/bin/bash
# The fix's three new tests against each mutant (one exact replacement each), then restored.
cd /home/user/wt-pacs/server
T="a_place_marked_established_twice_is_counted_once an_established_place_is_given_back_however_its_session_ends raw_quic_sessions_count_as_established"
mut() {
  name=$1 file=$2 old=$3 new=$4
  python3 -I - "$file" "$old" "$new" <<'PY' || { echo "$name: not applied"; return; }
import sys; f,o,n=sys.argv[1:]; s=open(f).read(); assert s.count(o)==1, s.count(o); open(f,'w').write(s.replace(o,n))
PY
  out=$(timeout 900 cargo test --release --lib -- $T 2>&1)
  echo "$name: $(echo "$out" | grep -E 'test result|error\[' | head -1)"
  echo "$out" | grep -E "^test .*(FAILED|ok)$" | sed 's/^/   /'
  git checkout -q -- "$file"
}
A=src/transport/admission.rs; SV=src/transport/server.rs
mut M3-no-mark-after-raw-handshake $SV '        place.established();
        #[cfg(feature = "telemetry")]' '        #[cfg(feature = "telemetry")]'
mut M7-drop-keeps-established $A '        open.established -= usize::from(self.established);' ''
mut M8-once-only-guard-removed $A '        if !self.established {' '        if true {'
mut M9-mark-after-origin-check $SV '    place.established();
    if !sessions.origins.admit(' '    if !sessions.origins.admit('
