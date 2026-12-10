#!/usr/bin/env bash
# lab/host/egress-profile and link-profile.sh in two network namespaces: the profile shapes the product's ports alone, and
# is gone after clear, at its deadline, at the job's end and on the job's SIGTERM. Root and the kernel's netem; `--can-run`
# answers whether both are here.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
helper=$here/egress-profile
srv=wtp-test-srv
cli=wtp-test-cli
in_srv() { ip netns exec "$srv" "$@"; }
in_cli() { ip netns exec "$cli" "$@"; }

if [[ ${1:-} == --can-run ]]; then
  [[ $(id -u) == 0 ]] && ip netns add wtp-test-probe 2>/dev/null || exit 1
  ok=0
  { ip netns exec wtp-test-probe tc qdisc add dev lo root handle 1: prio bands 4 &&
    ip netns exec wtp-test-probe tc qdisc add dev lo parent 1:4 netem delay 1ms &&
    ip netns exec wtp-test-probe tc filter add dev lo parent 1: protocol ip u32 match ip sport 1 0xffff flowid 1:4; } 2>/dev/null ||
    ok=1
  ip netns del wtp-test-probe
  exit $ok
fi

# One run at a time: the namespaces and the deadline's pkill pattern below are fixed names.
lock=/run/wt-pacs-egress-profile-test.lock
if [[ ${EGRESS_PROFILE_TEST_LOCK:-} != "$lock" ]]; then
  EGRESS_PROFILE_TEST_LOCK=$lock flock -n -E 75 "$lock" bash "$0" "$@" && exit 0 || rc=$?
  ((rc != 75)) || echo "egress-profile_test.sh: another run holds $lock; not started" >&2
  exit "$rc"
fi
# The installed helper's pid file: cleanup would remove it and kill a job's deadline.
if [[ -e /run/wt-pacs-egress-profile.pid ]]; then
  echo "egress-profile_test.sh: /run/wt-pacs-egress-profile.pid exists, a profile's deadline is pending; not started" >&2
  exit 1
fi

work=
diagnose() {
  in_srv ip route show default 2>/dev/null | grep -q . && return
  echo "no default route in $srv; ip netns, then $srv's links and routes:"
  ip netns || true
  in_srv ip -br link || true
  in_srv ip route || true
}
cleanup() {
  ip netns pids "$srv" 2>/dev/null | xargs -r kill 2>/dev/null || true
  ip netns del "$srv" 2>/dev/null || true
  ip netns del "$cli" 2>/dev/null || true
  pkill -f "exec '$helper' clear" 2>/dev/null || true
  rm -f /run/wt-pacs-egress-profile.pid
  [[ -z $work ]] || rm -rf "$work"
}
cleanup
trap 'status=$?; ((status == 0)) || diagnose; cleanup' EXIT
work=$(mktemp -d)

ip netns add "$srv"
ip netns add "$cli"
ip link add wtp-s netns "$srv" type veth peer name wtp-c netns "$cli"
in_srv ip addr add 10.77.0.1/24 dev wtp-s
in_cli ip addr add 10.77.0.2/24 dev wtp-c
for ns in "$srv" "$cli"; do ip netns exec "$ns" ip link set lo up; done
in_srv ip link set wtp-s up
in_cli ip link set wtp-c up
in_srv ip route add default via 10.77.0.2 dev wtp-s

in_srv python3 -c '
import socket, struct, threading
def udp(port):
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.bind(("0.0.0.0", port))
    while True:
        data, peer = s.recvfrom(2048)
        if data == b"gso":
            s.sendmsg([b"y" * 10000], [(socket.SOL_UDP, 103, struct.pack("H", 1000))], 0, peer)
        else:
            s.sendto(data, peer)
def tcp(port):
    s = socket.socket(); s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1); s.bind(("0.0.0.0", port)); s.listen()
    while True:
        s.accept()[0].close()
for port in (4433, 5000):
    threading.Thread(target=udp, args=(port,), daemon=True).start()
for port in (443, 5000):
    threading.Thread(target=tcp, args=(port,), daemon=True).start()
threading.Event().wait()' &
sleep 1

# udp_ms <port>: the median of 9 echoes' round trips in ms, or "lost" if fewer than 5 came back.
udp_ms() {
  in_cli python3 -c '
import socket, statistics, sys, time
s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.settimeout(0.5)
rtts = []
for i in range(9):
    t = time.monotonic(); s.sendto(b"x" * 100, ("10.77.0.1", int(sys.argv[1])))
    try:
        s.recvfrom(2048); rtts.append((time.monotonic() - t) * 1000)
    except socket.timeout:
        pass
print(round(statistics.median(rtts), 1) if len(rtts) >= 5 else "lost")' "$1"
}
tcp_opens() { in_cli python3 -c 'import socket, sys; socket.create_connection(("10.77.0.1", int(sys.argv[1])), timeout=1)' "$1" 2>/dev/null; }
ours() { in_srv tc qdisc show dev wtp-s | grep -q "^qdisc prio 7a70: root"; }
fail() { echo "FAIL: $*"; exit 1; }
below() { [[ $1 != lost ]] && awk -v v="$1" -v m="$2" 'BEGIN { exit !(v < m) }'; }
at_least() { [[ $1 != lost ]] && awk -v v="$1" -v m="$2" 'BEGIN { exit !(v >= m) }'; }

echo "a profile, a deadline or a command outside the helper's list is refused and changes nothing"
for args in "apply wifi 30" "apply lte-40 0" "apply lte-40 3701" "apply lte-40 1x" "apply" "reset"; do
  # shellcheck disable=SC2086
  if in_srv "$helper" $args 2>/dev/null; then fail "accepted: $args"; fi
  ours && fail "applied after: $args"
done

echo "lte-40 delays the product's port by its one-way 19 ms and leaves another port alone"
in_srv "$helper" apply lte-40 60
ours || fail "no profile after apply"
in_srv "$helper" show | grep -q "netem .*delay 19ms.*loss 0.1%.*rate 40Mbit" || fail "netem's arguments: $(in_srv "$helper" show)"
on=$(udp_ms 4433); off=$(udp_ms 5000)
echo "  4433: $on ms, 5000: $off ms"
at_least "$on" 19 || fail "4433 not delayed: $on"
below "$off" 10 || fail "5000 delayed: $off"

echo "a GSO send is split before netem: under 50 % loss, a send of 10 datagrams arrives in part, not all or none"
in_srv tc qdisc change dev wtp-s handle 7a72: netem loss 50%
parts=$(in_cli python3 -c '
import socket
s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.settimeout(0.3)
for _ in range(20):
    s.sendto(b"gso", ("10.77.0.1", 4433)); n = 0
    try:
        while True:
            s.recvfrom(2048); n += 1
    except socket.timeout:
        print(n)')
echo "  datagrams of each send: $(echo $parts)"
echo "$parts" | grep -qE "^[1-9]$" || fail "every send arrived whole or not at all"
in_srv "$helper" apply lte-40 60

echo "outage drops the product's ports, UDP 4433 and TCP 443, and leaves another port alone"
in_srv "$helper" apply outage 60
[[ $(udp_ms 4433) == lost ]] || fail "4433 answered during the outage"
tcp_opens 443 && fail "443 opened during the outage"
below "$(udp_ms 5000)" 10 || fail "UDP 5000 cut by the outage"
tcp_opens 5000 || fail "TCP 5000 cut by the outage"

echo "clear removes the profile and its deadline"
in_srv "$helper" clear
ours && fail "profile left after clear"
[[ -e /run/wt-pacs-egress-profile.pid ]] && fail "deadline left after clear"
below "$(udp_ms 4433)" 10 || fail "4433 still delayed after clear"

echo "the deadline removes the profile on its own"
in_srv "$helper" apply lte-40 2
sleep 4
ours && fail "profile left past its deadline"

echo "a second apply cancels the first's deadline"
in_srv "$helper" apply lte-40 2
in_srv "$helper" apply lte-40 60
sleep 4
ours || fail "the first apply's deadline removed the second's profile"
in_srv "$helper" clear

echo "clear leaves a root qdisc that is not the helper's"
in_srv tc qdisc add dev wtp-s root handle 1: prio
in_srv "$helper" clear
in_srv tc qdisc show dev wtp-s | grep -q "^qdisc prio 1: root" || fail "clear removed a foreign root qdisc"
in_srv tc qdisc del dev wtp-s root

echo "apply over a root fq, as on a host whose default qdisc is fq"
in_srv tc qdisc add dev wtp-s root handle 8070: fq
in_srv "$helper" apply lte-40 60
ours || fail "no profile over a root fq"
in_srv "$helper" clear
ours && fail "profile left after clear over fq"

echo "the job holds the profile for its time, then removes it, and logs both"
mkdir "$work/end"
in_srv env EGRESS_PROFILE="$helper" RESULTS="$work/end" bash "$here/link-profile.sh" lte-40 2
ours && fail "profile left after the job's end"
grep -q "^applied,[0-9]*,lte-40$" "$work/end/profile.csv" || fail "no applied row: $(cat "$work/end/profile.csv")"
grep -q "^cleared,[0-9]*,lte-40$" "$work/end/profile.csv" || fail "no cleared row"
grep -q "netem" "$work/end/qdisc.txt" || fail "no qdisc statistics"
grep -q "wtp-s" "$work/end/qdisc.txt" && fail "the statistics name the interface"

echo "the job's SIGTERM (the runner's timeout) removes the profile at once"
mkdir "$work/term"
ip netns exec "$srv" env EGRESS_PROFILE="$helper" RESULTS="$work/term" bash "$here/link-profile.sh" lte-40 600 &
job=$!
for _ in $(seq 50); do ours && break; sleep 0.1; done
ours || fail "the job applied nothing"
kill -TERM "$job"
sleep 2
ours && fail "profile left 2 s after the job's SIGTERM"
grep -q "^cleared," "$work/term/profile.csv" || fail "no cleared row after SIGTERM"
wait "$job" && fail "the job exited 0 on SIGTERM"

echo "PASS"
