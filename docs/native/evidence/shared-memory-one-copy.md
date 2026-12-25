# Can Android's shared memory bring a frame from our QUIC to the decoder with one copy, the page's main thread out of the path?

*Protocol written 2026-12-25 by one session, before any counted run, and pushed first (its commit is cited in §Results).
Labels as in `CLAUDE.md`: **source**, **theory**, **derived** (counted from the code at a named commit), **measured**
(behaviour on an emulator only), **not found**.*

## The decision

[`viewer-without-socket.md`](viewer-without-socket.md) ran the whole viewer over Android's shared memory on WebView 162,
exact, with three copies of a frame between the app and the session's buffer: into the shared memory, `ring.slice`, and
the session's copy into its wire buffer, the decoder's own copy into its memory after them. Its native part was a relay
over a loopback WebSocket. Here the native part is our Rust QUIC client in the app, and the page reads each frame where
that client wrote it.

| outcome | leads to |
| --- | --- |
| the viewer runs exact with one copy after our QUIC (the decoder's, from the shared memory into its own memory), the memory held by the downloader's worker, the page's main thread out of the path | Android's link is as lean as one can be: the route's first choice there, the messages link its fallback where the memory is not offered |
| it does not | the step that forces a copy or the main thread, named at its source |

## The link (this branch's)

One app-level port and the shared memory reach the page's window once, at load (`MainActivity.kt` `givePort`); the
window hands both to the downloader's worker (`view/view.js` `View.dial`), which makes a channel per dial and sends its
far end to the app. After that the page's main thread sees nothing of the link.

| message | way | meaning |
| --- | --- | --- |
| `{"link":"dial","url":…}` + a port | page → app port | a session; the app dials the server's raw QUIC (`docs/WIRE.md` §The raw QUIC mapping) |
| `{"link":"at","at":A,"n":N}` | app → dial port | the envelope placed at `A` has its first `N` bytes written: its head at `N = 8`, every 64 KiB, and once whole |
| `{"link":"read","at":A}` | page → app port | the page is done with the whole envelope at `A`: its place may be written again |
| FoD text, `open`, `close` | both, dial port | as `viewer-without-socket.md` §The links |
| an `ArrayBuffer` | app → dial port | media stream bytes: every envelope on the messages link, and on this link an envelope larger than the memory |

**Places** (`lab/viewer-shell/android/carrier` `Places`, the fake's `client/contract/fake-app.ts` the same rule): an
envelope's place is taken whole and contiguous when its head is read, in write order, and given back in any order; a
place is written again only once every older place is back, so a place the page still holds is never written. **Who
gives back:** the page, every envelope it was told whole (read, dropped, or told after its session ended); the app,
every envelope never told whole (cut, or its reader stopped: `Held`'s `Drop`). **Backpressure:** with the memory full the
reader waits for a place, that QUIC stream is not read, and QUIC's flow control (the stream's 6 MiB, the connection's
15 MiB, Chromium's defaults) stops the server; nothing is dropped. Frames hold places only on their way to a decoder; one
kept past it (the cache's keep part, a split frame's parked rest, a frame for a page without decoders) is copied out at
once and its place given back (`downloader.js` `owned`).

**Fallback.** The shell asks `WebViewFeature.isFeatureSupported(WEB_MESSAGE_SHARED_ARRAY_BUFFER)`: offered, the shared
memory; not, the messages link, through the same Rust part (`Native.dial` with ring 0). The page needs no flag: with no
memory in the app's gift it reads the port's bytes. Tested by the contract (`transport-app-port`, `transport-app-shared`)
and by the stock WebView's arm below, where the flag is false.

**Arrival: a notice on the port, not `Atomics.waitAsync`** (*source*, not built). V8 keeps an `Atomics.wait`'s waiters in
its own list in the page's process: "This library emulates them on all platforms using mutexes and condition variables
for consistency" (`src/execution/futex-emulation.h`, v8 `main` at `f9ea745002cc`, read 2026-12-25). The app writes from
another process, which cannot reach that list, so a page waiting with `Atomics.waitAsync` would be woken only by its own
timeout: polling, a timer per wake. The text notice is the simpler and the only prompt one.

## The copies of a frame (*derived*, from the code at the commit cited in §Results)

| step | where | bytes copied |
| --- | --- | --- |
| QUIC's read into the place | `carrier/src/lib.rs` `uni.read(&mut place[have..])` | the frame's body: QUIC's own read into its caller's buffer, which every QUIC client makes (*theory*: quinn's receive buffer to the caller's slice) |
| the envelope's head | `place[..FRAME_HEAD_LEN].copy_from_slice(&head)` | 8 bytes |
| the notice | Rust → JNI string → `WebMessageCompat` → the WebView's IPC (*theory*) | ~30 bytes of text, no frame bytes |
| the frame in the page | `app-session.ts` `shared!.subarray(…)` | none: a view of the shared memory |
| to the decoder's worker | `downloader.js` `dispatch`, no transfer for shared memory | none: a `SharedArrayBuffer` view is shared on `postMessage` (HTML structured clone, *source*) |
| into the decoder | `decode/htj2k.js` `dec.getEncodedBuffer(bytes.length).set(bytes)` | the frame: **the one copy after our QUIC** |
| back to the app | `decoder.js` `done` with `at`, `downloader.js` → `{"link":"read"}` | none |

Copies that remain on other paths, as on every link: the cache's copy of a frame it has not yet stored
(`copies.set(index, rec.bytes.slice())`), the layered series' join of prefix and rest, and `owned` above.

## The library being alpha (*source*: the androidx.webkit release notes, read 2026-12-25)

The app's half is `androidx.webkit:webkit:1.19.0-alpha04` (December 16, 2026). The class came in alpha03 (December 02,
2026): "Adds SharedArrayBuffer which supplies a ByteBuffer for the shared memory, this can be used in WebMessageCompat
for WebViewCompat#postWebMessage and JavaScriptReplyProxy#postMessage. (I54a6c, b/552897761)". alpha04 changed only
"experimental WebViewCompat#addHeaderInterceptor and Profile#addHeaderInterceptor". The page's isolation it needs came in
1.18.0 (October 21, 2026, stable): "Profile#setCrossOriginIsolatedAllowlist and getCrossOriginIsolatedAllowlist to allow
the use of SharedArrayBuffer". So the shared memory is three weeks old, in no stable release, and needs a WebView that
offers the feature (162 here, not 133). An alpha's API may change or go before its stable release (*theory*, the
library's convention). **If it goes:** the shell's flag reads false and the messages link runs, the page unchanged; what is
lost is the copy count of this page, not the viewer.

## The run (pre-registered)

`.github/workflows/link-ring-lean.yml` on this branch: the shell's APK with the Rust part built for x86_64 Android;
`viewer-without-socket.md`'s fixture (`dbts_a1`, 56 frames of 1142 × 1785, 12-bit HTJ2K with digests), visits and passes
(first, again and return checks, the change visit, 3 rounds), unchanged. Arms: **stock** WebView 133, `link=shared` asked
(the flag false: the messages link expected); **snapshot** WebView 162, `messages` and `shared` interleaved round by round
in an order seeded per round (`random.Random(20261225 + round)`). A commit marked `[setup]` runs one round and is a setup
run, not counted.

**Predictions (theory).** Snapshot 162, shared: every pass holds, the shell's `native.link` reads `shared`, every frame
exact, no `a place given back that was not held` note. Stock 133: `native.link` reads `messages`, every pass holds as
on the messages link. Snapshot 162, messages: as `viewer-without-socket.md`'s messages rows. **Refuted by:** a frame not
exact on the shared link (a place written while held, or a length misread), a stall with the memory full (a place never
given back), or the stock arm closing instead of falling back.

## Limits, stated before the runs

Behaviour and copies only: no time from an emulator or a CI runner is a phone's, and none is quoted. One x86_64 Android
16 emulator, one series, one codec (HTJ2K: its decoder's copy is the one counted; dav1d and WebCodecs copy the same way,
`av1-dav1d.js` `HEAPU8.set`, `EncodedVideoChunk`, not run here). The page's files still come from the shell's loopback
server (`viewer-without-socket.md` §The page and the fixture). The server is on the runner's loopback through the
emulator's network (`10.0.2.2`), not a real network. The downloader's give-back is exercised by the run, not by a unit
test of its own (the contract drives the session, not the downloader).
