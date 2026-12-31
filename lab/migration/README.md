# A connection that moves without `rebind`

A quinn client whose socket is bound to the wildcard address (`0.0.0.0:0`) keeps its QUIC connection when its network
goes, **without calling `Endpoint::rebind`**: the kernel picks each packet's source address from the route, so once
the first network is gone the next packet leaves from the other one, on the same socket and the same port, and the
server moves the connection to it (RFC 9000 §9).

```bash
cd lab/migration && cargo build && ./run.sh            # every case 5 times, side by side, about 10 s here
./run.sh moves silent                                  # some cases;  RUNS=1 ./run.sh   once each
```

Root and iproute2; without root `run.sh` runs itself again under
`unshare --user --map-root-user --net --mount --pid --fork --mount-proc` (tried as `nobody`: it passes). Its own
workspace and lock (quinn 0.11.11, quinn-proto 0.11.19, quinn-udp 0.5.16: the versions the release's `Cargo.lock`
holds); not in the lab's workspace, not in the gate.

## What runs

Each run makes two network namespaces, a client and a server, joined by two veth links, `wifi` (10.1.0.0/24) and
`lte` (10.2.0.0/24). The server listens on 10.9.0.1, reachable over both; the client's default route over `wifi` has
metric 1, over `lte` metric 2. Two seconds after the client connects, `run.sh` deletes `wifi` (its addresses and routes
go with it, at both ends).

The client opens **one** bidirectional stream; each side writes a 4-byte number every 10 ms, 0, 1, 2 … The server, once
the client's address differs from the one of the first handshake, writes 100 more and finishes its half. The client
reads to that finish and closes the connection with code 0 when every number came in order, 1 when one skipped or
restarted. The server gives up at 10 s with code 2.

| case | client | asserted by the server (`Case::expected` in `src/main.rs`) |
| --- | --- | --- |
| `moves` | wildcard address, both sides sending | 1 handshake, a new client address, the client's numbers in order and some after the move, closed with 0 (the client read the server's in order through the 100 after the move) |
| `stays` (control) | bound to its `wifi` address | 1 handshake, no new address, timed out |
| `reconnects` (control) | bound to `wifi`; once that connection times out, dials again from the wildcard | 2 handshakes, the second from a new address, each connection's numbers from 0, closed with 0 |
| `silent-keep-alive` | wildcard, writes only its 0; keep-alive 1.5 s; the server quiet from 1 s to 3 s | 1 handshake, a new address no sooner than 1.4 s after the server's last number before it, closed with 0 |
| `silent` | the same, no keep-alive (quinn's default) | 1 handshake, no new address, timed out |

In every case, too, each connection keeps its port: its client's port at the end is its port at the handshake
(`same_port`), so a move made by a new socket, as `Endpoint::rebind` makes it, fails `moves`.

Three facts read together are the proof of a move: one handshake, a new client address, and one stream whose numbers
neither skip nor restart both ways. A new address alone could be a reconnect; a finished transfer could be a quiet
one. The server counts every connection it accepts until 2 s pass with none, so a second connection is not missed.

**Timeouts.** The idle timeout is 3 s on both ends (quinn's default is 30 s) so a control ends in seconds; the
keep-alive is 1.5 s, under it and late enough that the first one leaves after the cut. The server's quiet second
before the cut lets every packet be acknowledged, so the client owes nothing when `wifi` goes: without it, whether
the client still owes an ACK at the cut decides whether it sends at once (below, *the pause removed*).
`silent-keep-alive` asserts the move was the keep-alive's (`quiet_until_the_keep_alive`): it came no sooner than the
keep-alive less 100 ms (1.4 s) after the server's last number before it. The keep-alive leaves 1.5 s after the last
packet the client received: 1.4 s sits about 100 ms under its moves (at 2.50–2.53 s, the last number at about 1.0 s) and far above an owed ACK's,
which leaves within about 0.1 s of the cut, while the server is still sending (*measured*, below).
The threshold counts from what the server did, not from the quiet second's constant: emptied, that constant would move
a threshold built on it, and an ACK's move would pass.

**Packet numbers** are left out: the handshake count and the stream's numbers already separate a move from a
reconnect. The non-default `qlog` feature writes them for one run (§*The second table*). *Corrected 2026-12-31:* this
said quinn gives them only through `qlog`; its `trace` log has them too, `recv{space=Data pn=…}`, beside `migration
initiated` (*source*, quinn-proto 0.11.19, `connection/mod.rs:2335`, `:3064`). `qlog` stays the one a program reads: its
format is structured, the log's wording is not.

## Why it moves (*source*, quinn-proto 0.11.19 and quinn-udp 0.5.16)

* The client gives no source address to the kernel. `Connection::local_ip` is "only populated for the server case"
  (`connection/mod.rs:142–144`); a client connection is made with `local_ip: None` (`endpoint.rs:382–385`), and every
  transmit carries `src_ip: self.local_ip` (`connection/mod.rs:881`, `:1015`, `:1073`). quinn-udp sets the source on a
  send only from `transmit.src_ip` (`unix.rs:640`), so with none the kernel's route chooses it, per packet.
* The server moves on such a packet: `if remote != self.path.remote && !is_probing_packet && number ==
  self.spaces[SpaceId::Data].rx_packet` (`connection/mod.rs:3043–3045`), that is, a packet from a new address that
  carries more than probing frames and is the newest yet. A client drops a packet from a new address
  (`:1131`); only a server's side may see its peer move.
* The keep-alive timer restarts on every authenticated packet received (`self.reset_keep_alive(now)`,
  `connection/mod.rs:1938`; `:1995–2000`), not on a send. A silent client that receives nothing sends its PING one
  interval after the last packet it received, and that PING is what the server sees from the new address.
* A socket bound to the `wifi` address cannot do this: once the address is gone its sends fail, and quinn drops a
  failed send and goes on, so the connection times out.

## Results (*measured*, 2026-12-30)

Fixture: one cloud container (Linux 6.18, 4 cores), veth with no loss and no delay, IPv4 only, all 25 runs at once.
Raw output: [`rows/2026-12-30.txt`](rows/2026-12-30.txt), the run after `same_port` and `quiet_until_the_keep_alive`
were asserted; four more suites the same hour (100 runs) passed too, their `silent-keep-alive` moves at 2.50–2.53 s.

| case | runs | what the server saw |
| --- | --- | --- |
| `moves` | 5 of 5 pass | the same port on the new address (e.g. `10.1.0.2:38628 -> 10.2.0.2:38628`), 2.02–2.08 s after the handshake; 101–102 of the client's numbers after it |
| `stays` | 5 of 5 pass | no new address; timed out |
| `reconnects` | 5 of 5 pass | the first connection timed out; a second from `10.2.0.2`, a new port, its numbers from 0 |
| `silent-keep-alive` | 5 of 5 pass | the move 2.50–2.52 s after the handshake: the last packet received at about 1.0 s plus the 1.5 s keep-alive |
| `silent` | 5 of 5 pass | no new address; timed out |

Each case's cause removed (*measured*, the same fixture, 2 or 3 runs each; the last two rows 5 and 20, in the rows file):

| change | result |
| --- | --- |
| `wifi` never deleted | `moves` and `silent-keep-alive` fail: no new address, the server gives up at 10 s |
| the server's quiet second removed | `silent` moved in 1 of 3 runs (at 2.07 s: an ACK it still owed left over `lte`), timed out in 2 |
| the server skips one number after the move | `moves` fails: the client closes with 1 |
| the client skips its number 250 | `moves` fails: the client's numbers out of order |
| `Endpoint::rebind` to a new wildcard socket 2.5 s in | `stays` fails: it moves, from a **new port** (`10.1.0.2:55991 -> 10.2.0.2:35318`) |
| the same rebind | `moves` fails 5 of 5: a new port, `same_port` false (`stays` fails 5 of 5 as above) |
| the server's quiet second removed | `silent-keep-alive` fails 20 of 20, `quiet_until_the_keep_alive` false: 9 moved at 2.04–2.09 s, by an owed ACK; 11 by the keep-alive at 3.51–3.56 s, the server sending into the lost link until then |

The two controls are the mutants of `moves` (the address bound; the reconnect), and `silent` is `silent-keep-alive`
with the keep-alive removed.

**What an emulated switch shows:** behaviour, on the real kernel, real sockets and quinn as the release locks it: which
packet leaves from which address, whether the server moves, whether a stream goes on. **What it does not:** times
(no radio, no loss, no delay, one machine), how Android routes when Wi-Fi goes (its own routing rules and per-network
sockets), a move between an IPv4-only and an IPv6-only network (a wildcard IPv4 socket cannot reach an IPv6 server),
and a NAT between client and server.

## The second table: what decides whether it goes on, and how soon

What each case asks and why: [`docs/transport/evidence/migration-by-the-system.md`](../../docs/transport/evidence/migration-by-the-system.md).
The same program and script; each case changes only what `run.sh` does at the cut (2 s after the client connects) and,
after a gap, what it brings back. `run.sh` writes the cut's and the return's times (`cut`, `restored`) beside each run,
and the server prints its move or its end against them (read at its 10 ms send tick).

```bash
./run.sh gap-short gap-long gap-reader route-moves same-address tcp
RUNS=10 ROUNDS=4 ROUND=0 ./run.sh receives-10 receives-50 receives-100 receives-full   # then ROUND=1, 2, 3
```

| case | client | at the cut, then | asserted by the server |
| --- | --- | --- | --- |
| `gap-short` | as `moves` | `lte` down, `wifi` deleted; 1 s later `lte` up and its route back | a new address, the client's numbers in order and some after the move, closed with 0; the longest wait between numbers, either way, 500 ms or more |
| `gap-long` | as `moves` | the same, `lte` back after 4 s (the idle limit is 3 s) | no new address, timed out |
| `gap-reader` | wildcard, writes only its 0, keep-alive 1.5 s; the server never pauses | as `gap-short`, `lte` back after 2 s | a new address, closed with 0, the longest wait 500 ms or more |
| `route-moves` | as `moves` | the default route over `wifi` deleted, `wifi` up | a new address, in order, closed with 0, no wait between numbers of 100 ms or more, either way |
| `same-address` | as `moves` | `lte` down, `wifi` down; 1 s later `wifi` up and its route back | no new address, in order, closed with 0 (the server finishes at 6 s), the longest wait 500 ms or more |
| `tcp` | a TCP connection, both sides a number each 10 ms (`src/tcp.rs`) | `wifi` deleted | one connection accepted, nothing read from the client after the cut (100 ms allowed for numbers already on their way) |
| `moves-ipv6` | `moves` over IPv6 (`[::]:0` to `[fd00:9::1]`) | `wifi` deleted | as `moves` |
| `receives-10`, `-50`, `-100`, `-full` | wildcard, writes only its 0, no keep-alive; the server writes a number each 10, 50, 100 ms, or as fast as it can | `wifi` deleted, at moments spread over the spacing | nothing: it prints `moved` or `stayed`, counted |

For `tcp`, `run.sh` also prints what the server's `lte` link received after the cut (`ip -s link`), the client socket's
`backoff` (`ss -tin`) and the namespaces' counters `IpOutNoRoutes`, `TcpActiveOpens`, `TcpRetransSegs`,
`TcpPassiveOpens` (`nstat`).

### Results (*measured*, 2026-12-31)

Fixture: as the first table's (one cloud container, Linux 6.18, 4 cores, veth, no loss, no delay, debug build), with
30 runs at once for the table below and 40 for each receive round. Raw output: [`rows/2026-12-31.txt`](rows/2026-12-31.txt)
(with the first table's 25 runs again, 25 of 25 pass), [`rows/2026-12-31-receives.txt`](rows/2026-12-31-receives.txt),
[`rows/2026-12-31-mutants.txt`](rows/2026-12-31-mutants.txt), [`rows/2026-12-31-qlog.txt`](rows/2026-12-31-qlog.txt),
[`rows/2026-12-31-gap-reader-qlog.txt`](rows/2026-12-31-gap-reader-qlog.txt), and a review's `tcp` with `wifi`'s address kept,
[`rows/2026-12-31-tcp-address-kept.txt`](rows/2026-12-31-tcp-address-kept.txt) (its `lte` received 5 packets, `TcpRetransSegs` 2–3).

| case | runs | what the server saw |
| --- | --- | --- |
| `gap-short` | 5 of 5 pass | moved 6–12 ms after `lte` came back (1.06–1.08 s after the cut): the client's next number |
| `gap-long` | 5 of 5 pass | timed out 3.00–3.03 s after the cut, 1.02–1.06 s before `lte` came back |
| `gap-reader` | 5 of 5 pass | moved 22–382 ms after `lte` came back: the keep-alive's PING left into the gap, and its probes, doubling, reached the first after the return |
| `route-moves` | 5 of 5 pass | moved 6–14 ms after the route went; the longest wait 13–17 ms |
| `same-address` | 5 of 5 pass | the same address throughout; the longest wait 1.02–1.03 s; every number in order |
| `tcp` | 5 of 5 pass | one connection; nothing read after the cut; the server's `lte` received 0 packets; the client's `IpOutNoRoutes` 698–711 (its new writes refused; *corrected 2026-12-31*: not its retransmissions, which are refused before IP and counted nowhere, page §4), `TcpRetransSegs` 0, `backoff` 5 |
| `moves-ipv6` | **not run** | this container's kernel has no IPv6 (`/proc/sys/net/ipv6` absent; `ip addr add fd00:9::1/128` answers `RTNETLINK answers: Operation not supported`) |

| receive case | moved, of 40 | predicted |
| --- | --- | --- |
| `receives-10` | 26 | 20 |
| `receives-50` | 26 | 20 |
| `receives-100` | 13 | 10 |
| `receives-full` | 40 | about 40 |

Every move came 6–152 ms after the cut's start; every `stayed` timed out. One mutant per new case, 3 runs each, every
run fails: `lte` never back (`gap-short`), a 1 s gap (`gap-long`), no keep-alive (`gap-reader`), `lte` away 0.6 s as
the route goes (`route-moves`, the longest wait 0.6 s), `lte` left up (`same-address`: it moves to `lte`, and in one run
back to `wifi` when `wifi` returns), `wifi` never cut (`tcp`: the server reads to the end).

**Packet numbers** (`cargo build --features qlog`, `BIN=<that build> RUNS=1 ./run.sh moves reconnects`; the files are
`server.qlog`, `client.qlog` and `server-numbers.txt` beside each run, the raw ones in `rows/2026-12-31-qlog/`, runs
listed by `python3 qlog_runs.py FILE`): in `moves` the server received one connection's 1-RTT packets 0..326 with no
restart across the move (at about 2.11 s on the qlog clock, the client's stream numbers 205–207), only 14, 106 and 230
missing, which the client never sent (quinn skips a number now and then against optimistic ACKs,
`connection/spaces.rs:833–848`); in `reconnects` a second connection's numbers start again at 0, and so do its stream
numbers.

## The third table: the first packets on the new network lost

What each case asks and why: [`docs/transport/evidence/migration-by-the-system.md`](../../docs/transport/evidence/migration-by-the-system.md) §8.
The same program and script, with the idle limit at 30 s, the product's (the 3 s above is shorter than quinn's 3.07 s
path validation timer, which would hide everything). `run.sh` cuts `wifi` 2.5 s after the client connects, half a
second from a slow writer's ticks; just before, it loads an `nft` table into the server's namespace that drops what the
server sends over `lte` and counts it, and counts what it receives there; 2 s later it writes the counters to `held`
beside the run and removes the table. The server writes a number each 10 ms and finishes at 15 s; at each tick it
notes a change of its client's address, to a new one (`moved`) or back to the first (`back`, quinn's validation timer
ended unanswered), and prints them with quinn's `PATH_CHALLENGE` frames sent and `PATH_RESPONSE` frames received.

```bash
./run.sh lost-writes lost-padded lost-keep-alive lost-owed-ack writes-slowly    # about 35 s
```

| case | client | asserted by the server |
| --- | --- | --- |
| `lost-writes` | writes one number a second | a new address, given up at least once, the client's numbers in order and some after the move, closed with 0 |
| `lost-padded` | writes 250 numbers (1,000 bytes) a second | the same, never given up |
| `lost-keep-alive` | writes only its 0, keep-alive 1.5 s | a new address, given up at least once, closed with 0 |
| `lost-owed-ack` | writes only its 0, no keep-alive | if it moved: given up, timed out; if not, `stayed`, not counted |
| `writes-slowly` (control) | as `lost-writes`; the `nft` rule counts and lets through | a new address, never given up, closed with 0 |

### Results (*measured*, 2026-12-31)

Fixture: as the first table's (one cloud container, Linux 6.18, veth, no delay, debug build), 25 runs at once, then two
rounds of 5 `lost-owed-ack` at once. Raw output: [`rows/2026-12-31-first-packets-lost.txt`](rows/2026-12-31-first-packets-lost.txt),
[`rows/2026-12-31-first-packets-lost-mutants.txt`](rows/2026-12-31-first-packets-lost-mutants.txt).

| case | runs | what the server saw | dropped in the 2 s (IP bytes) |
| --- | --- | --- | --- |
| `lost-writes` | 5 of 5 pass | moved, back 3.07–3.09 s later, moved again at the next write 0.36–0.93 s after; longest wait 3.45–4.47 s | 2 packets, 2,582 bytes; received 641–780 |
| `lost-padded` | 5 of 5 pass | one move, never back; longest wait 2.34–2.47 s | 6–7 packets, 7,494–8,722 bytes; received 2,589–2,841 |
| `lost-keep-alive` | 5 of 5 pass | moved, back 3.07 s later, moved again 0.93–1.34 s after; longest wait 4.03–5.63 s | 2 packets, 2,582 bytes; received 320–521 |
| `lost-owed-ack` | 6 of 15 moved first; 6 of 6 pass | back 3.07–3.08 s after the move, no `PATH_RESPONSE`, timed out 30.03–30.04 s after the cut | 2 packets, 2,582 bytes; received 65 |
| `writes-slowly` | 5 of 5 pass | one move, never back; longest wait 29–477 ms | none: 164–210 packets let through |

One mutant per case, 3 runs each, every run fails: nothing dropped (`lost-writes`), one number a write
(`lost-padded`), no keep-alive (`lost-keep-alive`), a 1.5 s keep-alive (`lost-owed-ack`), the 2 s dropped
(`writes-slowly`). Each a temporary edit to its own case only, so the five ran side by side.

## For the owner, in plain words

`run.sh` prints one line per run:

```
Moves             pass | connection 1: 10.1.0.2:38628 -> 10.2.0.2:38628 at 2.02 s, client's 0..304 (101 after the move), closed by peer: 0
```

* `Moves pass`: the case, and whether everything the server checked matched what the case must show.
* `connection 1`: one handshake. A reconnect prints a `connection 2`.
* `10.1.0.2:38628 -> 10.2.0.2:38628`: the client's address at the handshake and at the end. The address changed and the
  port did not: the same socket, its packets now leaving over the other link. Without the arrow's two sides differing,
  nothing moved.
* `at 2.02 s`: when the server first saw the new address, counted from the handshake (the link went at about 2 s).
* `client's 0..304 (101 after the move)`: the server read the client's numbers 0 to 303, in order, 101 of them after
  the move.
* `closed by peer: 0`: the client closed with 0, "I read all of the server's numbers in order, to their end". `timed out` means the connection died
  for silence.

A failing run adds two lines, `expected` and `saw`, the facts the case asks for and those it got.

The smallest version you could type yourself: one namespace pair by hand, then the program.

```bash
ip netns add c; ip netns add s
ip link add wifi netns c type veth peer name wifi netns s
ip link add lte netns c type veth peer name lte netns s
ip -n s addr add 10.9.0.1/32 dev lo; ip -n s addr add 10.1.0.1/24 dev wifi; ip -n s addr add 10.2.0.1/24 dev lte
ip -n c addr add 10.1.0.2/24 dev wifi; ip -n c addr add 10.2.0.2/24 dev lte
for n in c s; do for d in lo wifi lte; do ip -n $n link set $d up; done; done
ip -n c route add default via 10.1.0.1 metric 1; ip -n c route add default via 10.2.0.1 metric 2
ip netns exec s target/debug/migration server moves &     # from one directory: the server writes cert.der there
ip netns exec c target/debug/migration client moves &
sleep 2; ip -n c link del wifi; wait
```

In code, the whole of it is the client's one line `Endpoint::client("0.0.0.0:0")` and not binding to an interface's
address; for a silent client, `keep_alive_interval` under the idle timeout.
