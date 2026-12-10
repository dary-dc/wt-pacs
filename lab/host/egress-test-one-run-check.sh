#!/usr/bin/env bash
# Temporary (EGRESS-TEST-ONE-RUN): the test's one-run lock, its pid-file refusal and its no-route printout, as root.
# $1: the directory holding egress-profile_test.sh. Prints one "ok:" or "FAIL:" line a check; exits 1 on any FAIL.
set -u
t=$1/egress-profile_test.sh
pidfile=/run/wt-pacs-egress-profile.pid
rc=0
ok() { echo "ok: $*"; }
bad() { echo "FAIL: $*"; rc=1; }
wait_for() { for _ in $(seq 300); do eval "$1" && return 0; sleep 0.1; done; return 1; }
profile_on() { ip netns exec wtp-test-srv tc qdisc show dev wtp-s 2>/dev/null | grep -q "^qdisc prio 7a70: root"; }

bash "$t" >/tmp/a.log 2>&1 && ok "alone: PASS" || bad "alone: $(tail -n 3 /tmp/a.log | tr '\n' ' ')"

bash "$t" >/tmp/a.log 2>&1 &
a=$!
wait_for "ip netns list | grep -q wtp-test-srv" || bad "two at once: the first run made no namespace"
bash "$t" >/tmp/b.log 2>&1 && bstat=0 || bstat=$?
wait "$a" && astat=0 || astat=$?
if ((bstat != 0)) && grep -q "another run holds" /tmp/b.log && ((astat == 0)); then
  ok "two at once: the second refused by name ($(cat /tmp/b.log)), the first PASS"
else
  bad "two at once: first exit $astat ($(tail -n 1 /tmp/a.log)), second exit $bstat ($(tail -n 2 /tmp/b.log | tr '\n' ' '))"
fi

setsid sleep 300 </dev/null >/dev/null 2>&1 &
job=$!
echo "$job" >"$pidfile"
bash "$t" >/tmp/c.log 2>&1 && cstat=0 || cstat=$?
if ((cstat != 0)) && grep -q "deadline is pending" /tmp/c.log && [[ -e $pidfile ]] && kill -0 "$job" 2>/dev/null; then
  ok "a pending deadline's pid file: refused ($(cat /tmp/c.log)), the file and its process kept"
else
  bad "a pending deadline's pid file: exit $cstat, file $([[ -e $pidfile ]] && echo kept || echo removed), process $(kill -0 "$job" 2>/dev/null && echo alive || echo gone): $(tail -n 2 /tmp/c.log | tr '\n' ' ')"
fi
kill "$job" 2>/dev/null; rm -f "$pidfile"

bash "$t" >/tmp/d.log 2>&1 &
d=$!
wait_for profile_on || bad "no route: the run applied no profile"
ip netns del wtp-test-cli
wait "$d" && dstat=0 || dstat=$?
if ((dstat != 0)) && grep -q "failed; ip netns, then wtp-test-srv" /tmp/d.log; then
  ok "no route: printed ($(grep -A8 'failed; ip netns' /tmp/d.log | tr '\n' ' '))"
else
  bad "no route: exit $dstat, no printout: $(tail -n 4 /tmp/d.log | tr '\n' ' ')"
fi
bash "$t" >/tmp/e.log 2>&1 && ok "a run right after a failed one with a deadline pending: PASS" ||
  bad "a run right after a failed one: $(tail -n 2 /tmp/e.log | tr '\n' ' ')"

bash "$t" >/tmp/f.log 2>&1 &
f=$!
wait_for profile_on || bad "killed run: the run applied no profile"
inner=$(pgrep -P "$(pgrep -P "$f")")
kill -9 "$inner"
wait "$f"
bash "$t" >/tmp/g.log 2>&1
if grep -q "deadline is pending" /tmp/g.log; then
  ok "a run after one killed outright: refused for the pending deadline, not the lock ($(cat /tmp/g.log))"
else
  bad "a run after one killed outright: $(tail -n 2 /tmp/g.log | tr '\n' ' ')"
fi
ip netns pids wtp-test-srv 2>/dev/null | xargs -r kill
ip netns del wtp-test-srv 2>/dev/null; ip netns del wtp-test-cli 2>/dev/null
pkill -f "egress-profile' clear"; rm -f "$pidfile"; sleep 1
exit $rc
