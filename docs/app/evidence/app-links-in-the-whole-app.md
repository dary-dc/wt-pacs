# The whole app over its recommended link: does Android's app run on shared memory and on the port?

*Protocol pushed 2026-12-27 by one session before any counted run; the results below it are added as they land.
Labels as in `CLAUDE.md`: **source**, **theory**, **derived**, **measured** (an emulator or a runner shows behaviour and
order; no time from one is a phone's, and none is quoted here).*

## The decision

[`page-kept-whole.md`](page-kept-whole.md) §1 recommends, for Android, `client/transport/ts/app-session.ts` over shared
memory with its journal where the web view offers it and the page is isolated, else over the message port; the loopback
WebSocket as the fallback. The whole app, [`page-whole-android.md`](page-whole-android.md)'s `lab/page-whole/android`,
had only ever run over the loopback WebSocket. This trial gives it that link and checks, on an emulator, that it works.

| outcome | leads to |
| --- | --- |
| every arm exact, each proved by what carried its bytes, the full memory and the rubbish cases as below | the whole app's link is §1's form, and a phone run can tell the links apart in it |
| an arm not exact, or not proved | that arm's step named, fixed before a phone run |
| the app crashes on the page's rubbish | a defect: the app trusts what Android calls "untrusted input" |

## What was built (*derived* from the code, at the commit of each run)

* **The link chosen at start** (`MainActivity.kt`): `app` (the default) gives `app-session.ts` the carrier
  (`lab/viewer-shell/android/carrier`, its Kotlin face moved beside its Rust so both shells share it); `ws` the loopback
  relay, as before; `wt` the page's own WebTransport. `port` is `app` with shared memory refused.
* **Shared memory only when three things hold**: `WEB_MESSAGE_SHARED_ARRAY_BUFFER` offered, the origin taken by
  `setCrossOriginIsolatedAllowlist`, and the page's own `crossOriginIsolated` true once loaded. Else the port. This
  closes the gap `page-kept-whole.md` §1 names in the lab shell, which looked at the flag alone. *Corrected 2026-12-27*:
  the gap is a death, not a `null` ring: with the isolation check removed the app died on a page not isolated,
  `IllegalStateException: Cannot send SharedArrayBuffer to a frame that is not cross-origin isolated` from
  `MainActivity.openRing` (*measured*, the review's mutant, run 52169332201).
* **The page's word is untrusted input.** "Any web content that holds this buffer can write arbitrary data into it at
  any time. Treat the contents as untrusted input" (`androidx.webkit.SharedArrayBuffer`, *source*). Read in the code
  for this row, three ways the page could break the app (*derived*), each closed:
  1. a give-back of a place the app is still writing was accepted (the page learns a place's start from the first
     notice), so a next envelope could be written over one being written: `Places::give_back` now takes only a place
     told whole; the app's own cut uses `take_back` (unit test `a_place_not_yet_told_whole_is_not_the_pages_to_give_back`,
     which fails with the check removed);
  2. a `read` on the port with no shared memory reached `giveBack` with ring 0, a null `Arc`: `giveBack` now refuses
     ring 0 and a negative place;
  3. a `read` whose `at` is not a number threw on the UI thread (`getInt`): both shells read it with `optInt` now.
  4. *added 2026-12-27, found by the review*: a buffer on a session's port threw on the UI thread (`getData()` on a
     message not text): `Carrier.onMessage` drops it now, and the lab shell reads a dial's `url` with `optString`.
  What the app reads from the shared words is the journal's `written`, `read` and `asleep`; a record's place is taken
  modulo the journal's slots, so rubbish there can stall the link, not reach outside it (*derived*).
* **16 KB pages.** Both Rust libraries linked with `-z max-page-size=16384`; NDK 27 links 4 KB by default (shown here:
  the carrier's `LOAD` alignment `0x1000` without the flag, `0x4000` with it, this container, NDK 27.1.12297006).

## Protocol

One run of `.github/workflows/app-links-whole-app.yml` on GitHub's `ubuntu-24.04` runner, the API 36 x86_64
emulator (`google_apis`), the demo's series `dbts_a1`, the server on the runner at `10.0.2.2:4433`. Visits by
`lab/page-whole/android/links.sh`; each row's proof by `lab/page-whole/android/carried.py`.

**Fixtures.** The image's own WebView first, then the Chromium snapshot 1779747's WebView made the provider (the one
`ring-fewer-notices.md` ran); the APK and the server's certificate the same for both.

**Visits.** `fill` is the page's check (`?check=1`: every frame exact by its digest, drawn); `on-demand` is the check's
on-demand steps, the frames asked one at a time as a scroll asks them.

1. **The fallback's conditions.** Stock WebView, `app`: the port expected (the flag false). Snapshot, `app` with the
   allowlist left unset (`drop=allowlist`), and with the page served without its isolation headers (`drop=isolation`):
   the port expected each time. The allowlist left unset also leaves the page not isolated; the two cannot be told apart
   on a web view that offers both.
2. **The arms.** Snapshot: `journal`, `port`, `ws`, `wt`, each a `fill` and an `on-demand`, in an order seeded before the
   run (`20261227`).
3. **The memory full.** Snapshot, `journal`, the ring made 2 MiB (a lab lever), the carrier's first `wake` held 20 s
   (a lab lever, `Carrier.holdFirstWakeMs`), so the page's reader sleeps and reads nothing: the app's `take` waits (its
   count rises), its written bytes stop, the server's UDP bytes a second fall, then once woken the page reads every
   frame and the fill ends exact by digest: nothing was written over a place the page had not read.
4. **Rubbish.** Snapshot, `journal` and `port`: from its first frame received, for 10 s the page writes random words over both shared memories (the
   journal's header among them) and posts eleven kinds of malformed message and a stray buffer on the app's port. The app
   must not crash: the same process at start and end, no line for it in the crash buffer. The fill is not expected exact.
5. **Mutants of the proofs.** One `on-demand` each run under another arm's label: `port` written as `journal`, `journal`
   as `port`, `wt` as `ws`, `ws` as `wt`. Each proof must fail.
6. **16 KB.** `llvm-readelf -lW` on both libraries in the APK: every `LOAD` `0x4000`; `zipalign -c -P 16 -v 4` on the
   APK; the carrier linked again without the flag as its mutant (`0x1000`).

**The proof of what carried the bytes** (`carried.py`), never the label: the ALPN each client offered in the capture of
the server's UDP port (`h3` is the page's WebTransport, `wt-pacs/1` the carrier's or the relay's raw QUIC); the relay's
log (a `session … opened` line is the loopback's); the ring's own counts (bytes told whole, waits); the byte arrays the
carrier posted. `journal`: `wt-pacs/1`, bytes written in the ring. `port`: `wt-pacs/1`, no ring, byte arrays posted.
`ws`: `wt-pacs/1`, a relay session, nothing from the carrier. `wt`: `h3` alone, no relay session, no carrier array.

**Predictions** (*theory*). All exact but the rubbish visits; each proved; each mutant not proved; the hold's waits above
0 and the server's bytes a second near 0 while held (QUIC's flow control: the carrier stops reading the stream once it
cannot take a place). **Refuted by** any arm not exact, a proof that passes under a wrong label, a crash, or a hold whose
server keeps sending at its open rate.

**Amended 2026-12-27, after the setup runs 52154909344 and 52157771189** (neither counted: the first lost its capture,
the second's capture could not write its file, so no row has its wire proof). What they showed, as setup: every arm
but `wt` ran; `wt` failed its opening handshake, its certificate made with `CA:TRUE` by `openssl req`'s default, now
`CA:FALSE` with `serverAuth` as `lab/viewer-shell/serve.sh` makes it (*corrected after run 52160371908*: read as the
cause; it was not, the server's origin check was, below); the page's give-backs held in its window did not
hold, as the port is the downloader worker's (`client/view/view.js`, `dial`), so step 3 holds the first wake instead;
the rubbish began before the first dial, so the page failed on its own journal before the app read a word of it, and
step 4 now begins at the first frame. Steps, predictions and proofs otherwise as above.

**Amended 2026-12-27, after the counted run 52160371908** (at `8f852c18e`): its `wt` arm opened its QUIC handshakes
(`h3`) and was refused, `the downloader failed to start: Opening handshake failed.`, the same refusal as
`client-cost-emulated.md`'s pilot 51503944924: the server admits a page from its own host only, and the app's page is
on `127.0.0.1:47200`. `links.sh` now starts the server with `--allow-origin http://127.0.0.1:47200`, as
`lab/viewer-shell/serve.sh` does for its fallback form. The run is kept and counted; the next, at that fix, is its
second round, run as written.

**Amended 2026-12-27, after the review's rerun 52169332201** (at `e4d0d3038`, branch
`claude/route-a-app-shared-memory-review`), pushed before the run it amends. Step 4's malformed messages went to a port
the page had already handed to its downloader worker (`client/view/view.js`, `dial`, transfers `viewerApp`'s `port`),
so none reached the app: no `port:` note in any of the eight rubbish visits. Step 4 now posts the eleven messages and
the buffer once, as `viewerApp` resolves, before the page's worker takes the port; the words over the shared memories
as before. **Step 7, a buffer on a session's port** (`probe-session`, `journal` and `port`): the same messages, then a
dial of the page's own with a port and, 0.5 s later, a 16-byte `ArrayBuffer` on that port. The review measured the app
dead on it in both arms (`IllegalStateException: Wrong data accessor type detected` from `Carrier.onMessage`): at this
amendment `Carrier.onMessage` drops a message that is not text before reading it (`WebMessageCompat.getData()`
does `checkType(TYPE_STRING)`, androidx.webkit 1.19.0-alpha04, *source*), and the lab shell reads a dial's `url` with
`optString`. `carried.py` prints each row's `port:` notes, and the `journal` proof now also requires no array posted.
**Predictions** (*theory*): the 14 rows and 4 mutants as before; each rubbish and probe visit 12 `port:` notes and the
app alive; `port` rubbish 56 of 56 exact. **Refuted by** a death in a rubbish or probe visit, or fewer than 12 notes.

**Not run here.** A phone; a 16 KB device or image (the dialog itself is not seen: the libraries' and the APK's
alignment are read instead); the iPhone's scheme; any time.

## Results (*measured*, three counted runs, 2026-12-27)

Runs 52160371908 (`8f852c18e`), 52162944319 (`11f280fe8`) and 52166133101 (`63455a870`), the protocol as amended above;
GitHub's `ubuntu-24.04` runner, the API 36 x86_64 emulator (`google_apis`, build `BE2A.250530.026.F3`), stock WebView
133.0.6943.137, the Chromium snapshot's WebView 162.0.8232.0; series `dbts_a1`, 56 frames, 67 815 143 bytes. Rows:
[`app-links-in-the-whole-app/`](app-links-in-the-whole-app/), one folder a run; `carried.py` reads them.

| visit | run 1 | run 2 | run 3 | what carried it, each run |
| --- | --- | --- | --- | --- |
| stock WebView, `app`: the flag false | 56 of 56 exact | **the app died** (below) | 56 of 56 exact | the port: `wt-pacs/1`, no ring, 56 arrays posted |
| `journal`, fill / on demand | 56 of 56 / 3 of 3 | the same | the same | `wt-pacs/1`, 67 812 891 / 3 566 631 bytes told whole in the ring, no array |
| `port`, fill / on demand | 56 of 56 / 3 of 3 | the same | the same | `wt-pacs/1`, no ring, 56 / 3 arrays |
| `ws`, fill / on demand | 56 of 56 / 3 of 3 | the same | the same | `wt-pacs/1`, a relay session opened, nothing from the carrier |
| `wt`, fill / on demand | refused by the server's origin check | 56 of 56 / 3 of 3 | 56 of 56 / 3 of 3 | `h3` alone, no relay session, no array |
| `app`, allowlist unset | 3 of 3, the port | the same | the same | flag true, allowlisted false, isolated false |
| `app`, page not isolated | 3 of 3, the port | the same | the same | flag true, allowlisted true, isolated false |
| the memory full | 56 of 56 exact | the same | the same | the ring's `take` waited 104 to 107 times |
| rubbish, `journal` | the page failed, the app alive | the same | the same | 10 to 20 MB told whole before the page stopped |
| rubbish, `port` | 56 of 56 exact, the app alive | the same | the same | no malformed message reached the app (*corrected*, below) |
| the four mutants | none proved | none proved | none proved | each proof names the arm that ran, not the label |

* **Each arm carried what it says**, every run: `carried.py` proved 14 of 14 rows in runs 1 and 3 (the `wt` arm of run
  1 proved by its `h3` handshakes, though refused: the path tried, no frame carried), 13 of 14 in run 2 (the death), and **0 of 4 mutants** in each.
* **The fallback's three conditions**: stock WebView's flag false gave the port; the allowlist left unset and the page
  served without its isolation headers each gave the port, both with the page not isolated, so they show one case, not
  two (step 1); all three true gave shared memory, in every run.
* **The memory full** (2 MiB ring, the first wake held 20 s), run 3: the ring's bytes told whole stayed between 1 and 4
  MiB from second 3 to 23 while its `take` waited (12, 24, 36, 49 waits), and the server's UDP bytes a second were **0**
  in seconds 5 to 8, 11 to 19 and 22, and 0 or absent in 2 and 27, between bursts; once woken the page read every frame and all 56 were exact by
  digest. The bursts are the page's own re-dials: four `wt-pacs/1` handshakes in the visit, each new session's first
  flow-control window sent and then stopped. The visit's bytes as sent for each byte needed: 1.76 (runs 1 to 3; the
  fills 1.02 to 1.18), UDP payload counted from the capture (*measured*, a runner's network, not a phone's). *Why*
  (*derived* from the code, not stamped in the rows): the page's stall watch (`client/transport/downloader.js`
  `watch`, 3 s doubled at each re-dial) hears no byte while frames are owed and takes the link for dead; it closes the
  session, dials again and asks the owed frames anew, and the server sends the new session up to its connection's
  receive window (15 MiB, `client/native/src/transport.rs` `Windows`) before flow control stops it; each closed
  session's window, sent and never read, is lost with it (3 × 15 MiB ≈ 0.7 of the series). Here the silence is the
  lab lever's. *Corrected 2026-12-27*: the product's page makes the same silence itself when its decode holds the
  oldest place 3 s or more (twelve dials a visit with each decode 5 s late, none at 1 s), and the app now tells the page
  when its writer waits on it, so the watch no longer counts that silence:
  [`redial-while-the-page-holds-the-memory.md`](redial-while-the-page-holds-the-memory.md).
* **Rubbish**: in all six visits the app's process was the same at start and end and the crash buffer held no line for
  it. *Corrected 2026-12-27*: this line and the table said every malformed message on the port was noted and dropped;
  none reached the app (no `port:` note in any of the six), as they were posted on a port the page had already handed
  to its downloader worker: the rerun below posts them before. With shared memory the page's own reader stopped on its own journal (`RangeError: Start offset … is outside the
  bounds of the buffer`, `app-session.js`) once it read the rubbish, and the decoder refused frames written over
  (`ojph error … Error decoding a codeblock`): expected, the page broke itself. Over the port, nothing reached the
  frames: 56 of 56 exact.
* **16 KB pages**: in all three runs both libraries in the APK `LOAD` at `0x4000`, `zipalign -c -P 16` verified, and
  the carrier linked without the flag at `0x1000`.
* **The death, run 2** (stock WebView, `app`, the port, a fill): 14 s into the visit the app's own thread 5569 sent its
  process `SIGKILL`, as Android's handler of an uncaught exception does; no `FATAL` line reached the main log, and the
  crash buffer, where it goes, was cleared by the next visit before it was saved
  ([`run-52162944319/logcat-app-pid-5390.txt`](app-links-in-the-whole-app/run-52162944319/logcat-app-pid-5390.txt)).
  The same visit ran exact in runs 1 and 3; run 3 kept every visit's crash buffer and held none. **The cause is not
  known**: rerun 40 times with every death's logs kept (20 of them this visit), it did not recur
  ([`app-death-on-the-port.md`](app-death-on-the-port.md), run 52174132949).

## Rerun 2026-12-27: the rubbish that reaches the port, and a buffer on a session's port (*measured*)

Run 52176005281 at `ce68539be`, the protocol as amended after the review's rerun; the same fixtures (stock WebView
133.0.6943.137, the snapshot's 162.0.8232.0, API 36 `BE2A.250530.026.F3`, `dbts_a1`). Rows:
[`run-52176005281/`](app-links-in-the-whole-app/run-52176005281/). Behaviour only.

* **The arms and mutants as before**: 14 of 14 proved, every fill 56 of 56 and on demand 3 of 3 exact, mutants 0 of 4;
  the held visit 56 of 56 exact, 111 waits, server bytes 0 or absent in seconds 5 to 8, 11 to 19 and 22, four
  `wt-pacs/1` handshakes, 1.756 bytes sent for each byte needed (71 581 101 told whole in the ring for 67 815 143).
* **Rubbish, now reaching the app**: in each arm 12 `port:` notes (`not a JSON object` ×4, the stray buffer one of
  them; `unknown`; five give-backs refused; two dials with no port), the app alive, no crash line. Over the port the
  fill 56 of 56 exact; with shared memory the page broke itself on its journal, as before.
* **A buffer on a session's port** (`probe-session`): the app alive in both arms, 12 notes, the fill 56 of 56 exact.
  Without the carrier's text check the same visit killed the app in both arms (`IllegalStateException: Wrong data
  accessor type detected` at `Carrier.onMessage`, the review's run 52169332201 at `e4d0d3038`).
* **16 KB pages** as before (`0x4000`, `zipalign` verified, the mutant `0x1000`).

## Verdict, with its scope

On one API 36 emulator and two web views, the whole app runs over `page-kept-whole.md` §1's recommended form: shared
memory with its journal when the web view offers it, the origin is allowlisted and the page is isolated, the port
otherwise, each exact for a whole fill and a scroll's asks, each proved by what carried the bytes; the loopback
WebSocket and the page's own WebTransport run beside them as arms chosen at start. A full memory makes the app wait and
the server stop sending, and nothing is lost; the page's rubbish on the app's port and on a session's port is noted and
dropped and does not crash the app (the rerun; before the carrier's text check a buffer on a session's port killed
it). One death in 54 visits of the app is unexplained, and did not recur in 40 more
([`app-death-on-the-port.md`](app-death-on-the-port.md)). **Behaviour only**: no time here is a phone's, and nothing ran on a phone or a 16 KB device.

## Fixtures and limits

* One emulator image on a runner; stock WebView 133 (no shared memory) and the Chromium snapshot's 162; no phone.
* One series of 56 frames; a fill and three on-demand asks; three runs and the rerun, one visit of each kind a run.
* The full memory is made by a lab lever (the ring 2 MiB, the first wake held), not by a reader slow by itself; a
  reader slow by itself makes it too (*corrected 2026-12-27*, `redial-while-the-page-holds-the-memory.md`).
* The proof's bytes are the capture's UDP payloads of the server's port on the runner, QUIC's overhead included.
* The 16 KB check reads the libraries and the APK; Android's dialog on a 16 KB image is not seen.

## In plain words, for the owner

The Android app that keeps our page whole now talks to its native part the way the design recommends: through memory
the page and the app share, or, where the phone's web view cannot share memory or the page is not sealed off as it
must be, through messages. On an emulator every way delivered every picture exactly, and each was shown to be the way
used by what actually carried the bytes, not by its name. When the page stops reading, the app waits and the server
stops sending, and no picture is spoiled, though the page meanwhile dials the server again and some pictures are sent
twice; a page writing garbage into the shared memory breaks only itself, and garbage sent to the app's message ports
is now dropped: before this fix one stray piece of binary data on a session's port closed the app. The app's
native code is now built for phones with 16 KB memory pages, so the warning Android shows for old code will not
appear. Once, in 54 visits, the app closed itself for a reason the run did not keep; 40 more visits, with the evidence
kept, did not bring it back. Nothing here was timed or run on a phone.
