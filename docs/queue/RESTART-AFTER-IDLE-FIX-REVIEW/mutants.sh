F=server/src/transport/loss_bound.rs
m() { # name line sed-expr
  cp $F /tmp/lb.orig; sed -i "$2s/$3" $F
  if cmp -s $F /tmp/lb.orig; then echo "$1: NOT APPLIED"; else
  r=$(cargo test -q -p series-server --lib loss_bound 2>&1 | grep -E "^test result|FAILED|panicked" | head -3 | tr '\n' ' ')
  echo "$1: $r"; fi
  cp /tmp/lb.orig $F
}
cargo test -q -p series-server --lib loss_bound 2>&1 | grep "^test result"
m "M1 restart not called" 145 "self.restart(now);/();/"
m "M2 any gap a restart" 144 "> self.srtt/>= Duration::ZERO/"
m "M3 1.25 dropped" 109 " \/ PACER_GAIN//"
m "M4 no round begun" 116 "self.round_start = Some(now);/();/"
m "M5 no rate guard" 110 "paced > 0.0/true/"
m "M6 BBR window not floor" 111 "paced.max(self.inner.window() as f64)/paced/"
m "M7 growth not linear" 96 "!self.growth_linear/true/"
m "M8 lossy round keeps linear" 93 "= false/= self.growth_linear/"
m "M9 min with old cap dropped" 112 "self.inflight_hi.map_or(hi, |h| h.min(hi))/hi/"
m "M10 idle start reset each batch" 158 "self.empty_since.or(Some(now))/Some(now)/"
m "M11 headroom not undone" 111 " \/ HEADROOM) as u64/) as u64/"
m "M12 bdp floor dropped" 109 ".max(self.bdp());/;/"
