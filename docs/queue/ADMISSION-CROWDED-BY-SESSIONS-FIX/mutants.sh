#!/bin/bash
# each mutant: file, python replace old->new (exactly once); run the admission tests; restore
cd /home/user/wt-pacs/server
T="admission an_established_place_is_given_back_however_its_session_ends raw_quic_sessions_count_as_established one_session_past_the_bound_is_refused_on_either_carrier dials_that_never_answer_do_not_bound_one_address one_address_is_bounded_only_once_half_of_the_bound_in_all_is_taken behind_a_proxy_each_named_reader_is_bounded_by_its_own_address a_named_reader_takes_no_place_unless_behind_a_proxy silent_dials_past_half_the_bound_are_retried_and_leave_the_rest_to_readers"
mut() {
  name=$1 file=$2 old=$3 new=$4
  python3 -I - "$file" "$old" "$new" <<'PY' || { echo "$name: not applied"; return; }
import sys; f,o,n=sys.argv[1:]; s=open(f).read(); assert s.count(o)==1, s.count(o); open(f,'w').write(s.replace(o,n))
PY
  out=$(timeout 900 cargo test --release --lib -- $T 2>&1)
  echo "$name: $(echo "$out" | grep -E 'test result|error\[' | head -1)"
  echo "$out" | grep -E "^test .*FAILED" | sed 's/^/   /'
  git checkout -q -- "$file"
}
A=src/transport/admission.rs; SV=src/transport/server.rs; W=src/transport/websocket.rs
mut M1-crowded-on-established $A 'open.in_all >= self.0.limits.max_sessions / 2 ||' 'open.established >= self.0.limits.max_sessions / 2 ||'
mut M2-admit-on-every-place $A 'let crowded = open.established >= limits.max_sessions / 2;' 'let crowded = open.in_all >= limits.max_sessions / 2;'
mut M3-no-mark-after-raw-quic $SV '        place.established();
        #[cfg(feature = "telemetry")]' '        #[cfg(feature = "telemetry")]'
mut M4-no-mark-after-connect $SV '.context("incoming session")?;
    place.established();' '.context("incoming session")?;'
mut M5-no-mark-ws-direct $W '            admitted.established();
' ''
mut M6-no-mark-ws-named $W 'Some(place) => place.established(),' 'Some(_) => {}'
mut M7-drop-keeps-established $A '        open.established -= usize::from(self.established);
' ''
mut M8-established-twice $A '        if !self.established {' '        if true {'
