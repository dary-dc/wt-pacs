# COMPUTER-NATIVE-REASONS-REVIEW: findings

Blind review (this session wrote none of the work) of `docs/app/evidence/computer-native-reasons.md` on
`claude/computer-native-reasons` `0f00d6127`, PR 926 into `claude/app-docs-gather`, against its brief and the 21:25 addition.
Reading only; recounts at the page's base `aa62b4f8d` with `git ls-files <dir> | xargs cat | wc -l`.

## Blocker

**B1. The verdict on reason 1 is the page-kept form's only, and does not say so; the other forms are not counted beside it.**
Page l. 16, 26, 43–71, 167, 190: "the page, decoders, painter, server and WebSocket are one code in every form", "keeping the
browser on computers adds ... nothing to the code", "adds no new code". That holds only where the phone app keeps the page
whole. The phone's form is open (`docs/app/decision.md` §4: "the network only, the page kept | the decoders too | no page at
all"; iOS "undecided until an iPhone is at hand", table row 4), and decision.md itself calls the no-page form "a second
client". Counted at the base (code and tests, generated bundles and `.wasm` out):

| part | lines | page kept | decoders native | no page (native screens) |
| --- | --- | --- | --- | --- |
| the page: `client/view` 3 297, `viewer` 4 942, `paint` 1 781, `telemetry` 2 403, `decode` 3 334, downloader/cache/consumer 4 740 | 20 497 | shared | `decode` (3 334 and its WASM builds) kept for the browser only | **all 20 497 kept for the browser only** |
| a native viewer already in the repository: `client/native` (decode, paint, `paint.wgsl`, window, view; paused) | 3 480 | — | its decoder | its decoder, painter and window |
| the trials' native cores under their own screens: `lab/compose-app/core` 590, `lab/rn-app/core` 480, `lab/flutter-app/core` 597 (`App.kt`, `App.js`, `main.dart`: no web view) | 480–600 each | — | — | the phone's viewer |
| browser and web-view jobs (36 workflows, 4 666 lines) | — | shared engines | — | the browser's only |

So in the two native forms a browser on computers means a **second viewer to keep** (its decoders, painter, view, tests and
engine matrix), and reason 1 then argues *for* one app everywhere, or for a page kept on phones. The page omits `client/native`
and counts the Compose, RN and Flutter trials as "a phone shell and its native part" (l. 49), which they are not.
*Fix:* scope the answer, the table's row 1, §1's verdict and the owner's summary to the page-kept form; add the two other
columns as above; state the condition: "the browser on computers is free only if the phones keep the page; with native
screens or a native decoder and painter, a browser on computers is a second viewer of about 20 000 lines". Appended:
COMPUTER-NATIVE-REASONS-FIX and its review.

Reason 1 by the count, otherwise (page-kept form): **not refuted**. 993 = `session.ts` 124 + `session.rs` 785 + `lib.rs` 84;
1 439 with `frame-session.ts` 446; WebSocket 345 + 75 = 420; `server/src` 10 078; the trials 955–2 358 by my filter, the
page's 743–2 241 (filters differ); 36 workflows, 4 666 lines. That the browser's WebTransport is kept anyway holds by
decision.md l. 385: "The browser pieces are dead inside the app but are the way back".

## Minors (wording or sourcing; gathered by the end-of-file row, no fix row of their own)

* m1. `common` is 955 lines, not 928 (l. 46).
* m2. §4.4 "the browser's decode against it [AVX2] on x86 is predicted ×1.1–1.5": P-ARM's prediction is WASM in Node
  against the **SSSE3** arm (`docs/decode/README.md` l. 3066–3067); P-ARM has no AVX2 arm.
* m3. §4.4 "256-bit vectors are a Phase 1 proposal (S25)": S25 says "Relaxed SIMD and Flexible Vectors proposals, which, at
  the moment of writing, are in Phase 1" (a 2020 post); "Flexible Vectors", dated, not "256-bit".
* m4. §6's correction: WebKitGTK 2.52.6 also has no OPFS (*measured*, `docs/decode/engines.md` row 10), so there the cache is
  off as well as WebTransport; the correction and §4.2 should say so.
* m5. S1's licence "MIT or MIT/Apache 2.0" is not on `v2.tauri.app` (fetched 2026-12-25); it is from the GitHub repository,
  which this session could not open (GitHub outside its scope): S1b, S5's and S9's GitHub pages, S6's and S7's repositories
  unchecked here.

## Quotes opened (fetched 2026-12-25 ~22:05 UTC with `curl`, tags stripped, searched verbatim)

Found word for word: S1 "Build your app for Linux, macOS, Windows, Android and iOS"; S2 WebView2, Android WebView, WebKit
(macOS, iOS, Linux); S3 Android 24 to 37, iOS 15 to 27, Windows 10, 11, macOS Monterey (12) onward, Debian 10 to 13, Ubuntu
20.04 to 24.04; S4 macOS listed; S5 "From Partners"; S6 "use Mac Catalyst"; S7 Android, iOS, Desktop (JVM) "Stable"; S8 Ubuntu
24.04, "supports only Windows, Linux, and macOS" (WebEngine overview); S19 "The maximum size of a 32-bit memory is 65,536 pages
(4 GiB). The maximum size of a 64-bit memory is 262,144 pages (16 GiB)"; S20 "nearest power of 2", "clamped"; S21 "an origin
can store up to 60% of the total disk size", "seven days"; S22 "up to 60% of the total disk space", 80 %; S25 "Fixed-Width
128-bit"; S26 relaxed SIMD "shipped in Chrome 114"; S27 `extended`; S28 "Chrome 100"; S29 `web+`; S30 "Has no event to
handle"; S33 `low-latency`; S34 "Isolated Web App", `sendBufferSize`, `receiveBufferSize`. Not opened: GitHub pages (m5),
S23's standards positions, S31, S32.

## Verdict

Not ready: B1. Fix rows appended. Not merged (the row's rule).
