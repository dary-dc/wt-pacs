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

work=
cleanup() {
  ip netns pids "$srv" 2>/dev/null | xargs -r kill 2>/dev/null || true
  ip netns del "$srv" 2>/dev/null || true
  ip netns del "$cli" 2>/dev/null || true
  pkill -f "exec '$helper' clear" 2>/dev/null || true
  pkill -f "exec '$helper' route-clear" 2>/dev/null || true
  rm -f /run/wt-pacs-egress-profile.pid /run/wt-pacs-egress-route.pid
  [[ -z $work ]] || rm -rf "$work"
}
cleanup
trap cleanup EXIT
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
in_cli ip addr add 10.78.0.2/32 dev wtp-c

in_srv python3 -c '
import socket, struct, threading
SO_RCVBUFFORCE = 33
def udp(port):
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.bind(("0.0.0.0", port))
    s.setsockopt(socket.SOL_SOCKET, SO_RCVBUFFORCE, 8 << 20)
    while True:
        data, peer = s.recvfrom(2048)
        if data == b"gso":
            s.sendmsg([b"y" * 10000], [(socket.SOL_UDP, 103, struct.pack("H", 1000))], 0, peer)
        elif data.startswith(b"gso "):
            s.sendmsg([b"z" * 1200 * int(data[4:])], [(socket.SOL_UDP, 103, struct.pack("H", 1200))], 0, peer)
        else:
            s.sendto(data, peer)
def tcp(port):
    s = socket.socket(); s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1); s.bind(("0.0.0.0", port)); s.listen()
    while True:
        s.accept()[0].close()
def hold(port):
    s = socket.socket(); s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1); s.bind(("0.0.0.0", port)); s.listen()
    held = []
    while True:
        held.append(s.accept()[0])
threading.Thread(target=hold, args=(5001,), daemon=True).start()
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

# probe <n> <bytes> <gap_s>: n numbered datagrams to 4433, one every gap_s; prints "<received> <mean run of lost>
# <ms from the first reply to the last>".
probe() {
  in_cli python3 -c '
import socket, sys, threading, time
n, size, gap = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3])
s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.connect(("10.77.0.1", 4433)); s.settimeout(1)
got, at = set(), []
def read():
    try:
        while True:
            got.add(int.from_bytes(s.recv(2048)[:4], "big")); at.append(time.monotonic())
    except socket.timeout:
        pass
reader = threading.Thread(target=read); reader.start()
for i in range(n):
    s.send(i.to_bytes(4, "big") + b"x" * (size - 4))
    if gap:
        time.sleep(gap)
reader.join()
runs, run = [], 0
for i in range(n):
    if i in got:
        if run: runs.append(run)
        run = 0
    else:
        run += 1
if run: runs.append(run)
print(len(got), round(sum(runs) / len(runs), 2) if runs else 0, round((at[-1] - at[0]) * 1000) if at else 0)' "$@"
}
shows() { in_srv "$helper" show | grep -qE "$1" || fail "$2's qdisc: $(in_srv "$helper" show)"; }

echo "each profile of interest is on the product's port with its own arguments"
for case in "clean-40|netem .*limit 667 .*rate 40Mbit" "loss1-40|netem .*limit 667 .*loss 1% .*rate 40Mbit" \
  "loss3-40|netem .*limit 667 .*loss 3% .*rate 40Mbit" "burst1-40|netem .*limit 667 .*loss gemodel p 0.26% r 25.8% .*rate 40Mbit" \
  "deep-18|netem .*limit 1235 .*delay 23ms.*rate 18Mbit" "far-40|netem .*limit 1000 .*delay 100ms.*rate 40Mbit" \
  "policer-10|police .*rate 10Mbit burst 32Kb"; do
  in_srv "$helper" apply "${case%%|*}" 60
  shows "${case#*|}" "${case%%|*}"
done

echo "clean-40 returns a burst of 200 full datagrams whole, at its 40 Mbit/s (48 ms), and adds no delay"
in_srv "$helper" apply clean-40 60
read -r got _ span <<<"$(probe 200 1200 0)"
echo "  200 sent, $got back over $span ms; echo $(udp_ms 4433) ms"
((got >= 198)) || fail "clean-40 lost a burst: $got of 200"
((span >= 35)) || fail "clean-40 not capped: 200 datagrams back in $span ms"
below "$(udp_ms 4433)" 10 || fail "clean-40 delayed"

echo "policer-10 lets its 32 kB bucket through and drops the rest of the same burst"
in_srv "$helper" apply policer-10 60
read -r got _ <<<"$(probe 200 1200 0)"
echo "  200 sent, $got back"
((got >= 20 && got <= 120)) || fail "policer-10: $got of 200"

# 32 kB is 26 datagrams of 1 242 B on the wire: a bundle policer passes a send of 32 whole or not at all.
echo "policer-10 judges each datagram on arrival: with the bucket full, sends of 3, 7 and 24 arrive whole, one of 32 in part"
in_srv "$helper" apply policer-10 60
sends=$(in_cli python3 -c '
import socket
s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.settimeout(0.3)
for _ in range(5):
    for n in (3, 7, 24, 32):
        s.sendto(b"gso %d" % n, ("10.77.0.1", 4433)); got = 0
        try:
            while True:
                s.recvfrom(2048); got += 1
        except socket.timeout:
            print(f"{n}:{got}")')
# matchall's rule hits count its decisions; the police's own packets count a bundle's datagrams.
hits=$(in_srv "$helper" show | grep -oE "rule hit [0-9]+" | awk '{ print $3; exit }')
echo "  sent:arrived $(echo $sends); police decisions: $hits for $((5 * 66)) datagrams"
[[ $hits == $((5 * 66)) ]] || fail "the police judged $hits times, not once a datagram"
for send in $sends; do
  n=${send%%:*} got=${send#*:}
  if ((n < 32)); then ((got == n)) || fail "policer-10 cut a send of $n that fits its bucket: $got"
  else ((got >= 20 && got < 32)) || fail "policer-10 passed a send of 32 whole or not at all: $got"; fi
done

echo "far-40 adds its 100 ms one way, deep-18 its 23 ms"
in_srv "$helper" apply far-40 60
at_least "$(udp_ms 4433)" 100 || fail "far-40 not delayed"
in_srv "$helper" apply deep-18 60
on=$(udp_ms 4433)
at_least "$on" 23 && below "$on" 100 || fail "deep-18's delay: $on"

echo "far-40 and deep-18 hold a burst of 900 whole: their limit counts the delay line too"
for name in far-40 deep-18; do
  in_srv "$helper" apply "$name" 60
  read -r got _ <<<"$(probe 900 1200 0)"
  echo "  $name: 900 sent, $got back"
  ((got >= 890)) || fail "$name dropped a burst its queue should hold: $got of 900"
done

echo "loss1-40 and loss3-40 lose about 1 and 3 % at random; burst1-40 about 1 % in runs of about 4"
in_srv "$helper" apply loss1-40 60
read -r got run1 _ <<<"$(probe 5000 100 0.0002)"
echo "  loss1-40: $((5000 - got)) of 5000 lost, mean run $run1"
((5000 - got >= 15 && 5000 - got <= 90)) || fail "loss1-40 lost $((5000 - got)) of 5000"
below "$run1" 1.5 || fail "loss1-40's losses come in runs: $run1"
in_srv "$helper" apply loss3-40 60
read -r got _ <<<"$(probe 5000 100 0.0002)"
echo "  loss3-40: $((5000 - got)) of 5000 lost"
((5000 - got >= 100 && 5000 - got <= 220)) || fail "loss3-40 lost $((5000 - got)) of 5000"
in_srv "$helper" apply burst1-40 60
read -r got run _ <<<"$(probe 10000 100 0.0002)"
echo "  burst1-40: $((10000 - got)) of 10000 lost, mean run $run"
((10000 - got >= 30 && 10000 - got <= 200)) || fail "burst1-40 lost $((10000 - got)) of 10000"
at_least "$run" 2 || fail "burst1-40's losses are not in runs: $run"
in_srv "$helper" clear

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

# controller <client address>: the controller of the server's accepted socket on 5001 for a connection from that address.
controller() {
  in_cli python3 -c '
import socket, sys, time
s = socket.socket(); s.bind((sys.argv[1], 0)); s.connect(("10.77.0.1", 5001)); s.send(b"x"); time.sleep(1.5)' "$1" &
  sleep 0.7
  in_srv ss -Htin state established "( sport = :5001 and dst $1 )" | grep -oE "\b(cubic|bbr|reno)\b" | head -1
  wait
}

echo "route-bbr refuses what is not one unicast peer on the default route, and changes nothing"
for args in "10.77.0.2 60" "10.77.0.3 60" "127.0.0.1 60" "224.0.0.1 60" "0.0.0.0 60" "10.78.0.02 60" "10.78.0.2/24 60" "10.78.0.2 0" \
  "10.78.0.2 3701" "::1 60" "10.78.0.2"; do
  # shellcheck disable=SC2086
  if in_srv "$helper" route-bbr $args 2>/dev/null; then fail "route-bbr accepted: $args"; fi
  [[ -z $(in_srv ip route show proto 122) ]] || fail "a route left after: route-bbr $args"
done

echo "route-bbr puts one peer's accepted connections under BBR, leaves another peer on the default, and route-clear ends it"
default=$(in_srv sysctl -n net.ipv4.tcp_congestion_control)
[[ $(controller 10.78.0.2) == "$default" ]] || fail "before the route: not the default $default"
in_srv "$helper" route-bbr 10.78.0.2 60
in_srv "$helper" route-bbr 10.78.0.2 60 || fail "a second route-bbr refused"
in_srv ip route show proto 122 | grep -q "^10.78.0.2 via 10.77.0.2 dev wtp-s .*congctl lock bbr" || fail "route: $(in_srv ip route show proto 122)"
got=$(controller 10.78.0.2); echo "  10.78.0.2: $got"
[[ $got == bbr ]] || fail "the routed peer's connection is $got"
got=$(controller 10.77.0.2); echo "  10.77.0.2: $got"
[[ $got == "$default" ]] || fail "another peer's connection is $got"
[[ $(in_srv sysctl -n net.ipv4.tcp_congestion_control) == "$default" ]] || fail "the default controller changed"
in_srv "$helper" route-clear
[[ -z $(in_srv ip route show proto 122) ]] || fail "route left after route-clear"
[[ -e /run/wt-pacs-egress-route.pid ]] && fail "route deadline left after route-clear"
[[ $(controller 10.78.0.2) == "$default" ]] || fail "after route-clear: not the default"

echo "the route's deadline removes it on its own, and clear (the profile's) leaves it"
in_srv "$helper" route-bbr 10.78.0.2 2
in_srv "$helper" clear
[[ -n $(in_srv ip route show proto 122) ]] || fail "clear removed the route"
sleep 4
[[ -z $(in_srv ip route show proto 122) ]] || fail "route left past its deadline"

echo "PASS"
