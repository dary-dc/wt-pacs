#!/usr/bin/env bash
# The restart's mutants: each breaks one behaviour of loss_bound.rs and should fail a test. Run from the repository.
set -u
F=server/src/transport/loss_bound.rs
O=$(mktemp)
m() { # name sed-expr
  cp $F "$O"; sed -i "$2" $F
  if cmp -s $F "$O"; then echo "$1: NOT APPLIED"; else
  r=$(cargo test -q -p series-server --lib loss_bound 2>&1 | grep -E "^test result|panicked" | head -2 | tr '\n' ' ')
  echo "$1: $r"; fi
  cp "$O" $F
}
cargo test -q -p series-server --lib loss_bound 2>&1 | grep "^test result"
m "restart not called" "s/self.restart(now);/();/"
m "any gap a restart" "s/now.duration_since(t) > self.srtt/true/"
m "no round begun at the restart" "/fn restart/,/^    }/s/self.round_start = Some(now);/();/"
m "no peak guard" "s/(self.clean_peak > 0).then_some(self.clean_peak)/Some(self.clean_peak)/"
m "a lossy round's in-flight a clean peak" "s/self.clean_peak = self.clean_peak.max(self.round_peak);//;s/self.growth = 1;/self.growth = 1; self.clean_peak = self.clean_peak.max(self.round_peak);/"
m "the peak not reset each round" "/fn end_round/,/^    }/s/self.round_peak = 0;//"
m "BBR's window the floor" "s/(self.clean_peak > 0).then_some(self.clean_peak)/Some(self.clean_peak.max(self.inner.window()))/"
m "the restart's cap outlives its round" "s/        self.restart_cap = None;//"
m "the restart's cap replaces a smaller loss cap" "s/loss_cap.into_iter().chain(self.restart_cap).min()?/self.restart_cap.or(loss_cap)?/"
m "the idle timed from the last empty batch" "s/self.empty_since.or(Some(now))/Some(now)/"
m "the restart's cap ignored" "s/loss_cap.into_iter().chain(self.restart_cap).min()?/loss_cap?/"
