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

*Corrected 2026-12-25, after the blind review* (*derived* from the code at `4accf0e18`, not from the run, which hit
neither): the shell dialled `10.0.2.2` compiled in, keeping only the port of the transport file's `wt_url`, so it
reached no server off the emulator; it now dials `wt_url` as written, the workflow writing `10.0.2.2` there. A decoder
replaced (crashed, silent past `decodeMs`, or failing a delta frame) never gave back the places of the frames it held,
and since places come back in order the memory stopped at its next lap; it now gives them back, and the dispatch rig's
`aCrashedDecodersPlacesComeBack` and `aHungDecodersPlacesComeBack` (a 64-byte memory lapped four times) fail without
it. The activity's end now closes its session, and each ring's mapping is held for the process. The verdict below does
not move: the counted run replaced no decoder and ran on the emulator. Setup run 51846979990 at `84ca23c8b`
([rows](shared-memory-one-copy/setup-51846979990-84ca23c8b/android-rows.jsonl), one round, the same emulator, behaviour
only): every pass on every arm, 56 of 56 exact on each check, the shell dialling the transport file's `10.0.2.2`.

## Setup runs (before the counted run)

1. Run 51820238125 at `6806285f3`: the shell's Rust part did not build (`ring`'s C code found no compiler for
   `x86_64-linux-android`); the NDK's compiler and archiver named in the workflow.
2. Run 51821606646 at `c220669d0` ([rows](shared-memory-one-copy/setup-51821606646-c220669d0/android-rows.jsonl)), two
   defects of this branch, *measured*: on stock 133 the downloader did not start, "Uncaught ReferenceError:
   SharedArrayBuffer is not defined" (a page that is not isolated has no such name, and the code named it); on snapshot
   162 over shared memory the first check stopped at 13 of 56 frames, the memory full: a decoder's worker hands back its
   own object for the shared memory, and the link compared it with the page's by identity, so no place came back. Both
   fixed at `77b85574f`; the contract now gives back through a clone (`structuredClone`), and a mutant restoring the
   identity check fails 4 of its clauses.
3. Run 51825411708 at `77b85574f` ([rows](shared-memory-one-copy/setup-51825411708-77b85574f/android-rows.jsonl)): every
   pass on every arm, one round.

## Results, 2026-12-25 (measured, behaviour only)

Run 51828059484 at `a23144f35`, protocol at `53d75e059`, three rounds
([rows](shared-memory-one-copy/run-51828059484-a23144f35/android-rows.jsonl)); one x86_64 Android 16 emulator
(`sdk_gphone64_x86_64`, SDK 36); stock WebView `133.0.6943.137`, snapshot `162.0.8232.0`.

| pass | stock 133, shared asked (ran messages) | snapshot 162, messages | snapshot 162, shared |
| --- | --- | --- | --- |
| first frame | 3 of 3 | 3 of 3 | 3 of 3 |
| fill, painted = decoded | 3 of 3 | 3 of 3 | 3 of 3 |
| jump | 3 of 3 | 3 of 3 | 3 of 3 |
| scroll | 3 of 3 | 3 of 3 | 3 of 3 |
| second visit from the cache | 3 of 3 | 3 of 3 | 3 of 3 |
| back from the background, a frame asked | 3 of 3 | 3 of 3 | 3 of 3 |
| across a network change | 3 of 3 | 3 of 3 | 3 of 3 |

* **Exact, every visit**: each first and second check received 56 of 56, 56 exact, none inexact or unchecked, on every
  arm; no "a place given back that was not held" note in any row.
* **The flag chose the link**: on stock 133 the shell's `native.link` read `messages` in all 12 visits (the page not
  isolated, `crossOriginIsolated` false); on 162 `shared` in every shared visit, isolated.
* **Across a network change**: both asked slices painted in 9 of 9 visits, 3 on each arm; each such visit's shell noted
  three dials, so the page dialled the Rust client again through the same port after the switch.
* **Copies** (*derived*, §The copies of a frame, at `a23144f35`): on 162 over shared memory, one copy of a frame after
  our QUIC's read, the decoder's into its own memory; with the cache writing (a first visit), one more, the cache's own,
  as on every link.

## Verdict

**The viewer runs exact over Android's shared memory with one copy after our QUIC**, the memory held by the downloader's
worker and the page's main thread out of the path after load, and falls back to the messages link by the WebView's own
flag: scope, one emulator, one series of one codec, WebView 162 and 133, behaviour only. So on Android the link is as
lean as the copies go: the route's first choice where the memory is offered, the messages link where not. What keeps it
from being a product choice is not the link but its library: the class is three weeks old in an alpha
(§The library being alpha), and offered by no stable WebView here.

## Owed

* A phone: no time here is one, and the flag's answer on a phone's WebView is not read.
* The downloader's give-back has no test of its own; this run is its only check (§Limits).
* AV1 through dav1d and WebCodecs over shared memory (their copy is the same in the code, not run).

## In plain words, for the owner

Inside the Android test app, the part that talks to the server is now our own Rust QUIC code, and it writes each
picture straight into a block of memory that the viewer page can read directly. The page reads the picture where it
lies and hands it to the decoder, which makes the only copy on the way, into its own working memory, as it would for
any source. Nothing else carries the picture: the app only sends the page a short note saying where a picture is and
how much of it has arrived, and the page sends a note back when it has finished with it so the space can be reused.
If the page is slow, the app waits for space and the server is told to slow down; nothing is lost. On the emulator,
with the newest Android web view, all 56 pictures arrived intact on every visit, also after leaving the app and
coming back and after switching between Wi-Fi and mobile data. On the older web view, which does not offer shared
memory, the app saw that by itself and used the message channel instead, with the same results. Two mistakes of ours
were found and fixed on the way (one made the older web view fail to start, one made the memory fill up after 13
pictures); tests now catch both. The catch is the library: Google added this shared memory three weeks ago, only in a
test release, so it can still change or disappear; if it does, the app falls back to the message channel with no
change to the page. None of this measures speed on a phone. **Owner's choice:** whether a first product version on
Android may rely on an alpha library for its leanest link, or starts on the message channel and adds shared memory once
it is in a stable release.
