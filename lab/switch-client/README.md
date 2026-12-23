# switch-client

A command-line client that asks a series' frames over raw QUIC (`docs/WIRE.md` §The raw QUIC mapping; the server runs
with `--raw-quic` and does not change) and, when the network changes, either **reconnects** (a new connection from a new
socket, 0-RTT on or off) or **migrates** (the same connection moved to a new socket with quinn's
`Endpoint::rebind_abstract`), or does **nothing** (one connection on an unbound socket, the control). Both acting modes
run the same code up to that one step: one endpoint, a socket bound to the address the route to the server leaves from,
and on a change a new socket bound to the new one. It writes one row per event, for the protocol that compares the
modes (`docs/native/evidence/native-migration.md` §4–§5 on `claude/native-migration-theory`: `none` is its C0,
`reconnect` D1, `migrate --trigger os` E-os, `migrate --trigger stall` E-err); this tool makes no timed claim.

## Run

```bash
cd lab && cargo build --release -p switch-client        # ../target/release/switch-client
switch-client --url https://HOST:4433/ --cert-sha256 HEX --mode migrate|reconnect|none [--zero-rtt] \
  --trigger os|stall [--silence-ms 300] --ask pace|fill [--pace-ms 100] --frames 0-63 [--rows FILE] [--timeout-s 120] \
  [--network NETID] [--standby NETID] [--switch MS=CMD | --switch first_byte:F=CMD ...]
```

| knob | what it sets |
| --- | --- |
| `--mode` | `reconnect`, `migrate`, or `none`: an unbound socket, and on a change only the `change` row |
| `--zero-rtt` | reconnect only: the new connection's first ask in 0-RTT when the session ticket allows it |
| `--trigger os` | an rtnetlink message (links, addresses, routes, policy rules) after which the route to the server leaves from another address |
| `--trigger stall` | `--silence-ms` with a frame owed and no media byte since the oldest owed ask was written; the connection closed; a failed write on the control stream; or a failed send on the current socket |
| `--ask pace` | one `request_frame` every `--pace-ms`, each frame of `--frames` once, in order: the viewer's one-at-a-time ask |
| `--ask fill` | one `stream_frames` of `--frames` |
| `--network` | Android: the first socket bound to that `netId` by `android_setsocknetwork`; absent, to the default network's (§The phone) |
| `--standby` | Android: a network up beside the default (mobile kept up); a change moves to it while the default has no route |
| `--switch` | `sh -c CMD` once, at `MS` on the rows' clock (from the client's start, its dial included) or right after frame `F`'s first byte; repeatable |

A reconnect asks again what it is still owed: a fill from its first frame not yet whole, a pace each frame asked and not
yet whole. A refused frame is owed no more (a refused fill, its whole range). Exit 0 when every frame asked is whole or
refused, 1 at `--timeout-s`. The new source is kept only once the move or the dial succeeds, so a failed dial is retried
at the next trigger; the dial holds the event loop for up to quinn's idle timeout (30 s) on a dead path.

quinn's own socket logs and drops every send error but `WouldBlock` (quinn-udp 0.5.16 `UdpSocketState::send`: "This
function will only ever return errors of kind [`io::ErrorKind::WouldBlock`]. All other errors will be logged and
converted to `Ok`."), so the client sends through its own handle on the socket and reports each error as `send_error`.

## Rows

Tab-separated, `t_us event frame bytes note`; `t_us` is microseconds on the monotonic clock from the run's start. Rows
are written as they are handled, not in time order (a socket's `send_error` queued behind a `move` carries the earlier
stamp): sort by `t_us`.

| event | when | note |
| --- | --- | --- |
| `dial` | a connection's dial starts | `conn=0 socket=0 src=` (the route's source) `bound=` (the socket's), or `conn=N socket=N` |
| `handshake` | it is established | `1rtt`, `0rtt_accepted`, `0rtt_rejected`, `0rtt_unavailable` (no ticket allowing early data) |
| `answered` | a socket's first datagram in: on the new path, the first packet the server answered | `socket=N` |
| `netlink` | an rtnetlink message arrived, logged under either trigger | its kind (`new_rule`, `del_rule` among them) |
| `change` | the change was seen | the trigger, the old and new source |
| `move` | migrate: the session was moved to the new socket | `socket=N` |
| `ask`, `fill` | an ask was written, stamped at the write | the connection; `fill` carries its first frame |
| `first_byte`, `last_byte` | a frame's envelope head was read, and its last byte | `last_byte` carries the envelope's bytes |
| `again` | a frame already whole arrived whole again | its bytes |
| `broken` | a media stream ended inside a frame | the bytes read of it, why |
| `send_error` | a datagram's send failed on a socket | `socket=N`, the OS's error |
| `switch`, `switch_exit` | a `--switch` command started (its frame for `first_byte:F`), and ended | the command; its exit status and output |
| `refused`, `closed`, `write_error`, `error` | as named | the reason |
| `cpu` | each second from the run's start, read apart from the run so a dial does not delay it | `us=`: the process's user+system CPU time since the last `cpu` row (`getrusage(RUSAGE_SELF)`, every thread) |
| `end` | the run ended | `twice=` bytes received twice (frames `again`, and a `broken` part once its frame is whole), `udp_rx=` UDP bytes in over every connection, `conns=` |

## The emulated switch (`emulate.sh`)

Two network namespaces joined by two veth links, a (10.1.0.0/24) and b (10.2.0.0/24); the server on 10.9.0.1 in one,
the client in the other with its default route over a. Once the first frame is whole the script deletes a's address (its
routes go with it: the protocol's Wi-Fi lost), waits until an ask is owed, and adds the default route over b.
`B_LATE=S` keeps b dark at the server's end for `S` seconds after the switch, then adds an address on b (an rtnetlink
message that leaves the route's source as it is). It needs root, iproute2 and openssl, and builds nothing: `cargo build -p series-server -p
pack-series` at the root and `cargo build -p switch-client` here first.

```bash
lab/switch-client/emulate.sh /tmp/run --mode migrate --ask pace --pace-ms 50 --frames 0-63
```

`cells.sh OUT_ROOT [CELL...]` runs the eleven cells below, each once, and checks the rows each must show (its `case`):
the end (`done`, but `timeout` for `none-os-fill`), the change and its trigger, the move or the dial, the connections, and
`udp_rx` at most 3.5% over the frames' bytes; it exits 1 naming any cell that missed.

**2026-12-21, run here** (the cloud container, root, iproute2 installed for it; debug builds; a synthetic series of 64
frames of 256 KiB of random bytes; veth links with no shaping, since the kernel has no `netem` or `tbf`; one run per
cell). Every run ended `done`, every frame whole, rows in [`rows/2026-12-21/`](rows/2026-12-21/):

| run | what the rows show |
| --- | --- |
| `migrate-os-pace`, `migrate-os-fill` | `change os src=10.1.0.2->10.2.0.2`, `move socket=1`, `answered socket=1`; one connection, `twice=0` |
| `reconnect-os-pace`, `reconnect-os-fill` | the change, `closed conn=0`, `dial conn=1 socket=1`, `handshake conn=1 1rtt`; the fill asked again on conn 1, frame 1's 93 374 bytes `broken` on conn 0 and counted in `twice` |
| `reconnect-0rtt-os-pace` | as above, the handshake `0rtt_unavailable` |
| `migrate-stall-pace`, `reconnect-stall-pace` | `change silence` about 300 ms after the switch, then as the `os` runs |

So both modes move or reconnect and the rows show it; nothing here is a time: one emulated run per cell, no shaping,
debug builds. `0rtt_unavailable` is observed, not traced: the server's code names no early-data setting (a search of
`server/src` for `early_data` finds none), so it likely issues no ticket that allows 0-RTT; until it does, `--zero-rtt`
reconnects in 1-RTT and the row says so.

**2026-12-21, rerun after the review's fixes** (same host, builds and series; the switch as above: a's address deleted,
the route added over b once an ask is owed, where the run before took a down after moving the route; one run per cell).
Rows in [`rows/2026-12-21-fix/`](rows/2026-12-21-fix/), pace cells at 50 ms, frames 0-63, unless named:

| run | what the rows show |
| --- | --- |
| the seven cells above | each `done`, every frame whole; in each pace cell an ask (frame 1) was written while no route existed and arrived after the move; `send_error socket=0 Network is unreachable (os error 101)` at the first send after the address went, in every cell that sent one |
| `migrate-stall-pace`, `reconnect-stall-pace` | the first `send_error` came before the route was back (`change send_error no route`); the next failed send, after the route was back, moved or redialled the session |
| `migrate-stall-pace-937` (E-err at the protocol's 937 ms pace, frames 0-11) | as above: two failed sends without a route, the third after it moved the session; `done` |
| `none-os-pace` (C0) | `change os`, nothing else done; the next ask left from b's address and the server answered it: one connection, `done` |
| `none-os-fill` (C0 on a fill) | **died**: after the change the client had nothing to send, the server's packets went to a's address, and the connection closed at quinn's 30 s idle timeout (`closed conn=0 timed out`); the run timed out at 120 s |
| `reconnect-os-pace-b-late-35` (`B_LATE=35`) | the first redial failed at 30 s (`error dial: handshake: timed out`); the next queued rtnetlink message redialled, which was answered once b was back; `done`, `conns=3`, `udp_rx` within 1 KB of the other pace cells |

So each mode moves, reconnects or leaves the connection and its rows show it; C0 survives a switch only when the
client sends next (a pace), which is what the protocol's I1 asks of the emulator, here measured once, unshaped. Nothing
here is a time.

**2026-12-21, rerun after the second fix** (same host, builds and series; `cells.sh`): every cell as expected, rows in
[`rows/2026-12-21-fix-2/`](rows/2026-12-21-fix-2/); `udp_rx` 2.4% over the frames' bytes in each pace and fill cell
that ended `done`, 2.7% in `migrate-stall-pace-937`. With link a shaped to 4 Mbit/s at the server (`tc tbf`) and no
switch, `--mode migrate --trigger stall` at the 937 ms pace (frames 0-5) and as a fill (frames 0-11) wrote no `change`
row while frame 0 took 637 ms and 771 ms to arrive (`shaped-4mbit-noswitch-*`); before the fix, the same pace run wrote
one per frame. One run each; nothing here is a time.

## Android (aarch64)

Built here 2026-12-21, and again 2026-12-22 with `--network` (it links `libandroid.so` for `android_setsocknetwork`), with
NDK r27c (`ring` needs its clang):

```bash
rustup target add aarch64-linux-android
NDK=/path/to/android-ndk-r27c/toolchains/llvm/prebuilt/linux-x86_64
CC_aarch64_linux_android=$NDK/bin/aarch64-linux-android24-clang AR_aarch64_linux_android=$NDK/bin/llvm-ar \
CARGO_TARGET_AARCH64_LINUX_ANDROID_LINKER=$NDK/bin/aarch64-linux-android24-clang \
  cargo build --release -p switch-client --target aarch64-linux-android     # from lab/
adb push ../target/aarch64-linux-android/release/switch-client /data/local/tmp/
adb shell /data/local/tmp/switch-client --url ... --rows /data/local/tmp/rows.tsv
```

Not run on a device. Run from `adb shell` it is the shell user, not an app: whether an app may open the rtnetlink watch
is not checked here (`--trigger stall` needs none).

## The phone (`phone.py`)

`phone.py` runs `docs/native/evidence/native-migration.md` §5.3 over adb: it reads `mobile_data_always_on` and
`wifi_on`, runs the four conditions (pace or fill, the setting 1 or 0) in blocks that hold each once, each round's
arms (C0 `--mode none`; D1 `reconnect --trigger os`; E-os `migrate --trigger os`; E-err `migrate --trigger stall`) in
a fresh order, both orders from `--seed`, one arm per Wi-Fi off/on cycle. After each change of the setting it waits until
`dumpsys connectivity` shows the cellular network present (1) or absent (0) while Wi-Fi is the default, at most 60 s, then
10 s more. Before each cycle it waits for Wi-Fi to be the default again (at most 60 s); if it is not, the cycle is a `skipped` row and
no client runs. It reads the default and cellular `netId`s: the bound arms get `--network` the default's and, while cellular is up, `--standby` its. The client sends the
Wi-Fi command itself, so the switch is on its clock: pace `--switch 8000='svc wifi disable' --switch 20000='svc wifi
enable'`; fill `--switch first_byte:M='svc wifi disable'`, `M` the middle of `--fill-frames`; after every cycle the harness turns
Wi-Fi on (`svc wifi enable`), so a client that ends early does not leave it off. A fill cycle whose rows show no frame with its first byte before the switch and its last
after is run once more; both are rows. The setting and Wi-Fi are put back as they were on every exit (an error, a hung
adb, SIGTERM, SIGHUP, ctrl-C). `phone_net.py` runs beside it (logcat's `ConnectivityService`, `ip monitor`, clock checks).

```bash
python3 lab/switch-client/phone.py --out DIR --url https://HOST:4433/ --cert-sha256 HEX --seed N \
  --pace-frames 0-35 --fill-frames 0-63 [--adb "adb -s SERIAL"] [--rounds 12] [--conditions pace-1,fill-1,pace-0] [--arms D1,E-os]
```

`--conditions` and `--arms` run a subset, each block still holding each named condition once; the start row names them.

Out: `DIR/rounds.jsonl` (the plan, each settle, each skipped cycle, each cycle: arm, condition, `netId`s, cellular present before it, flags,
exit, the switches the rows show, whether a fill straddled), `DIR/rows/NNN-ask-setting-arm.tsv` (the client's rows),
`DIR/phone-net.jsonl`. `--pace-frames` must outlast the 20 s switch at 937 ms a frame (at least 0-31 with the dial).

**How the client binds to a network** (sources fetched 2026-12-22, AOSP `main`, Linux v6.12):

* The handle: `android_setsocknetwork` takes `net_handle_t`; `libandroid` reads it back as `*netid = ((handle >>
  (CHAR_BIT * sizeof(k32BitMask))) & k32BitMask);` once `(handle & k32BitMask) != kHandleMagic` is false
  (`frameworks/base/native/android/net.c`, sha256 `82fef095bdd5`), and `Network.java` builds it as `(((long)
  getNetIdForResolv()) << HANDLE_MAGIC_SIZE) | HANDLE_MAGIC` with `HANDLE_MAGIC = 0xcafed00dL` (sha256 `3f6201ad0c05`).
* The default network's number, with no app API: bionic's `connect` asks netd first (`netdClientConnect`, `FwmarkCommand::ON_CONNECT`,
  `system/netd/client/NetdClient.cpp`, sha256 `3da33c109034`), and netd, "Called before a socket connect() happens. Set an
  appropriate NetId into the fwmark so that the socket routes consistently over that network.", sets `fwmark.netId =
  mNetworkController->getNetworkForConnect(client->getUid());` when the socket was not explicitly bound
  (`server/FwmarkServer.cpp`, sha256 `d00d799bf991`). The mark's low bits are the number: `unsigned netId : 16;`
  (`include/Fwmark.h`, sha256 `a1f53b84d4a9`). Reading a mark needs no capability: `case SO_MARK: v.val =
  READ_ONCE(sk->sk_mark);` in `sk_getsockopt` (`net/core/sock.c`, sha256 `8493cd7cc690`), where setting it checks
  `CAP_NET_RAW` or `CAP_NET_ADMIN`. So the client connects a probe, reads its mark, and binds the new socket to that
  network (*theory*: not run on a phone; a mark of 0 leaves the socket unmarked, and the `change` row shows `@netN` only
  when a number was read).
* The `dumpsys connectivity` lines read: `Active default network: N` (`ConnectivityService.java`, sha256 `2cca74235bee`) and
  `NetworkAgentInfo{network{N} ... nc{[ Transports: WIFI|CELLULAR ...` (`NetworkAgentInfo.toString`, sha256
  `de9bfa980eaf`; `NetworkCapabilities.toString`, sha256 `f4556447b751`). `main`, not the phone's build: a format that
  differs shows as cycles with no `netId`, which the rows carry.

**What it does not do.** The Wi-Fi network that comes back has a new `netId` the harness cannot know before the cycle;
the client reads it from the probe's mark (above), so a run where the mark reads 0 binds the move on Wi-Fi appears by
address only. The protocol's `adb logcat -b events` lines are not collected (no source here names the events
buffer's connectivity tags). The CLI's CPU time per second is in its rows (`cpu`), for §5.3's rule on a second above 50 %
of one core. Cellular presence is read before each cycle, up to 8 s before a pace's
switch and a fill's first frames before its switch, not at the switch itself. Checked here only against a fake adb
(`phone_test.py`) and by the aarch64 build; not run on an emulator or a phone.

**Reading the rows** (`phone_rows.py OUT_DIR...`): one line per switch of each cycle, `lost` at `svc wifi disable` and
`back` at `svc wifi enable`, timed from the client's own `switch` row; the frame each switch holds up and its wait by
`emulated_rows.py`'s rule (from the frame's first ask, or from the switch when that ask came before it;
`docs/transport/evidence/switch-designs.md` §7 change 1), its landing from the switch, the OS's first `netlink` row after
it, and at a loss the part of that frame received before it (`part_bytes`/`frame_bytes`) where a `broken` row holds it:
a reconnect writes one, a moved session does not, so its part is empty, never estimated. Each line carries the ask,
the setting and the cellular network's presence the cycle logged (`cellular`). On stderr, grouped by ask and that
presence, not by the setting (`docs/native/evidence/native-migration.md` §5.3), with the settings each group ran under:
per switch and arm the cycles, the waits counted and their medians; and D1 − E-os per round (a block's ask and setting,
each arm's last attempt), its median and how many are positive; a round whose two arms logged different presence is
`mixed`. A fill whose cycle logged `straddles` false (no frame begun before the switch, strictly, and landed after it:
§5.3) gives a line with the note `no frame in flight at the switch` and no wait; both tables leave it out and count it
as `reported`. Checked on a hand-made directory (`phone_rows_test.py`), on the fake adb's output and on 320 emulated runs put in
`phone.py`'s layout; not on a phone's rows.
