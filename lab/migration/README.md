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

**Packet numbers** are left out: quinn gives them only through its `qlog` feature, and the handshake count and the
stream's numbers already separate a move from a reconnect.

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
