# switch-client

A command-line client that asks a series' frames over raw QUIC (`docs/WIRE.md` §The raw QUIC mapping; the server runs
with `--raw-quic` and does not change) and, when the network changes, either **reconnects** (a new connection from a new
socket, 0-RTT on or off) or **migrates** (the same connection moved to a new socket with quinn's
`Endpoint::rebind_abstract`). Both modes run the same code up to that one step: one endpoint, a socket bound to the
address the route to the server leaves from, and on a change a new socket bound to the new one. It writes one row per
event, for the protocol that compares the two modes (pre-registered elsewhere; this tool makes no timed claim).

## Run

```bash
cd lab && cargo build --release -p switch-client        # ../target/release/switch-client
switch-client --url https://HOST:4433/ --cert-sha256 HEX --mode migrate|reconnect [--zero-rtt] \
  --trigger os|stall [--silence-ms 300] --ask pace|fill [--pace-ms 100] --frames 0-63 [--rows FILE] [--timeout-s 120]
```

| knob | what it sets |
| --- | --- |
| `--mode` | `reconnect` or `migrate` |
| `--zero-rtt` | reconnect only: the new connection's first ask in 0-RTT when the session ticket allows it |
| `--trigger os` | an rtnetlink message (links, addresses, routes) after which the route to the server leaves from another address |
| `--trigger stall` | no media byte for `--silence-ms` while a frame is owed, the connection closed, or a write failed |
| `--ask pace` | one `request_frame` every `--pace-ms`, each frame of `--frames` once, in order: the viewer's one-at-a-time ask |
| `--ask fill` | one `stream_frames` of `--frames` |

A reconnect asks again what it is still owed: a fill from its first frame not yet whole, a pace each frame asked and not
yet whole. Exit 0 when every frame asked is whole, 1 at `--timeout-s`.

## Rows

Tab-separated, `t_us event frame bytes note`; `t_us` is microseconds on the monotonic clock from the run's start. Rows
are written as they are handled, not in time order: sort by `t_us`.

| event | when | note |
| --- | --- | --- |
| `dial` | a connection's dial starts | `conn=N src=` or `socket=N` |
| `handshake` | it is established | `1rtt`, `0rtt_accepted`, `0rtt_rejected`, `0rtt_unavailable` (no ticket allowing early data) |
| `answered` | a socket's first datagram in: on the new path, the first packet the server answered | `socket=N` |
| `netlink` | an rtnetlink message arrived, logged under either trigger | its kind |
| `change` | the change was seen | the trigger, the old and new source |
| `move` | migrate: the session was moved to the new socket | `socket=N` |
| `ask`, `fill` | an ask was written | the connection |
| `first_byte`, `last_byte` | a frame's envelope head was read, and its last byte | `last_byte` carries the envelope's bytes |
| `again` | a frame already whole arrived whole again | its bytes |
| `broken` | a media stream ended inside a frame | the bytes read of it, why |
| `refused`, `closed`, `write_error`, `error` | as named | the reason |
| `end` | the run ended | `twice=` bytes received twice (frames `again`, and a `broken` part once its frame is whole), `udp_rx=` UDP bytes in over every connection, `conns=` |

## The emulated switch (`emulate.sh`)

Two network namespaces joined by two veth links, a (10.1.0.0/24) and b (10.2.0.0/24); the server on 10.9.0.1 in one,
the client in the other with its default route over a. Once the first frame is whole the script moves the default route
to b and takes a down. It needs root, iproute2 and openssl, and builds nothing: `cargo build -p series-server -p
pack-series` at the root and `cargo build -p switch-client` here first.

```bash
lab/switch-client/emulate.sh /tmp/run --mode migrate --ask pace --pace-ms 50 --frames 0-63
```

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

## Android (aarch64)

Built here 2026-12-21 with NDK r27c (`ring` needs its clang):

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
