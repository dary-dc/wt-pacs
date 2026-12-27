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
  closes the gap `page-kept-whole.md` §1 names in the lab shell, which looked at the flag alone.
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
`CA:FALSE` with `serverAuth` as `lab/viewer-shell/serve.sh` makes it; the page's give-backs held in its window did not
hold, as the port is the downloader worker's (`client/view/view.js`, `dial`), so step 3 holds the first wake instead;
the rubbish began before the first dial, so the page failed on its own journal before the app read a word of it, and
step 4 now begins at the first frame. Steps, predictions and proofs otherwise as above.

**Amended 2026-12-27, after the counted run 52160371908** (at `8f852c18e`): its `wt` arm opened its QUIC handshakes
(`h3`) and was refused, `the downloader failed to start: Opening handshake failed.`, the same refusal as
`client-cost-emulated.md`'s pilot 51503944924: the server admits a page from its own host only, and the app's page is
on `127.0.0.1:47200`. `links.sh` now starts the server with `--allow-origin http://127.0.0.1:47200`, as
`lab/viewer-shell/serve.sh` does for its fallback form. The run is kept and counted; the next, at that fix, is its
second round, run as written.

**Not run here.** A phone; a 16 KB device or image (the dialog itself is not seen: the libraries' and the APK's
alignment are read instead); the iPhone's scheme; any time.
