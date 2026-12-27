# APP-ROUTES-JOINED-REVIEW: findings

Blind review of `claude/app-routes-joined` at `941335e82` (PR 1064, into `claude/app-docs-gather`), 2026-12-27, by a
session that wrote none of it. The work is a page join. Nothing was run. Every cell of `docs/app/README.md` was traced to
the page it cites: pages on other branches were read with `git show origin/<branch>:<path>`, and the S23 rows were traced
to the ledger's raw rows. Line numbers are the README's at `941335e82`.

**What was checked.**

* The nine merges. Each was made `--no-ff` at the commit its review named "ready to merge": f3249bc90, 0daf67277,
  49077f100, b9daee6d2, 60ed4b3a9, 4604f057e, c5d3ea7e0, 37119c864 and e92dc2966. The remerge diffs touch only
  `docs/lines/app.md` and one README conflict, and each message names its conflicted files.
* Nothing outside the brief changed. Three pages were corrected in place: `shell-capacitor.md`,
  `engine-without-web-view.md` and `rewrite-with-chosen-quic.md`. Each correction is borne out by its own page's rows
  (Capacitor: worst |Δ| 1 at l. 219; `web-transport-ffi` 0.4.0 of 12-25 at l. 63).

## Blockers

**B1. Trials are given as the source of what a route can do.** The brief rules this out. FT's own rule is "our trials
are never a cell's source". The README nonetheless rests these viability words and feature cells on runs:

* 0: Android at l. 74–75 and the iPhone at l. 76–77.
* A: Android at l. 100 ("viable by its sources and its trials").
* B: l. 156–157.
* The C table's Android and iPhone cells for Swift and Kotlin, React Native, Flutter and all Rust (l. 172, 174, 175, 177).
* The feature table: decoders at l. 51 ("one thread on an iOS app scheme, never isolated (*measured*)" and "WebCodecs AV1
  exact in Android's WebView (*measured*)") and paint at l. 52 (the Lockdown "nothing" and PR 796's shell run).
* The links table: l. 111, 112 (iOS), 114, 115 and 116.

FT gives the documents' answer for these, and it is often a different word. FT l. 56: the app's scheme is "**not
documented** ✗ (the trial found it never isolated)". FR l. 220: AV1 in WebView "not known" by source. Only Compose's
iPhone cell rests on a document (WA O40).

**Fix.** Each viability word and each cell of the route sections takes the documents' answer from FT, or "not
documented". A trial stays in §Results, or as a pointer "(trial: §Results)", never as the cell's source.

**B2. Route 0 on Android claims our server, but it was a stand-in.** l. 74–75 read "our server's 32 MiB carried exact".
`features-by-route/probe.md` l. 16 says the 32 MiB were asked "from `wt_server.py`". l. 82 says "`serve.py` and
`wt_server.py` (aioquic 1.2.0) on the runner". Our server was carried only on the iOS 26.5 cell (FR l. 337–340). Our
server inside an Android WebView has not been run.

**B3. The shells table and the plain words contradict §Results on the paint.**

* l. 127: the plain shell is "viable on both, every check".
* l. 129 and 130: Capacitor and React Native pass "every check the plain shell's".
* But l. 250–251, `shell-capacitor.md` l. 228–229 and `shell-react-native.md` l. 283 and 329 (all corrected 12-27) say
  that on Android the paint is one level from the decode in every arm, the plain shell's included, "which the viewer's
  own check fails".
* The plain words at l. 337 ("did what the plain shell does") never say it.
* l. 333 says "The ways with no web page all work on emulators and simulators". The body says MAUI (l. 176) and our
  JavaScript on the system's engine (l. 178) are not run, Valdi is read only (gap 9), and D is read only (l. 201, gap 16).

**B4. The all-Rust Android cell contradicts itself and its sources.** l. 177 reads "viable if a flick faster than 200 ms
is not needed: tap, drag and a 200 ms flick 15 of 15, faster swipes fall short". It then adds a correction that the
200 ms swipes fall short on `claude/rust-app-drag-fix`. The sources say otherwise:

* The trial tried nothing faster than 200 ms. `claude/rust-app-flick` `rust-app.md` l. 258 lists "`input swipe` over
  200, 800 or 3 000 ms".
* With the fix, every arm passes 15 of 15 (l. 377–379). Misses are only in `undone` and `aside`, the arms without the
  fix (l. 380–381).
* `claude/rust-app-drag-fix` l. 292 says the opposite: "Eight failures … are the swipes of 200 ms".

A reader cannot tell the route's limit. The iPhone cell's "the same" covers a drag through Slint's own events only; no
flick ran there.

**B5. A count of lines is left as a cost.** The brief's own check rules this out, and so does the page's l. 60 ("never
how many lines"). Two cells keep one:

* l. 46: "tens of lines (*theory*)".
* l. 47: "tens of lines a system (*theory*)".

Both are copied from `decision.md`'s size-in-code column.

## Minors

Each is to be closed in the fix where it touches a changed cell; otherwise it waits for the gathering row.

* **m1.** l. 47: "handles no path event (*read*, *WA* O65, O66)". WA labels this **not found** (l. 540) and *source*
  (l. 415).
* **m2.** l. 49: "Android cuts … after 5 s (*source*, AOSP)". The quote is on `claude/page-whole-android`
  `page-whole-android.md` l. 230–244, unlinked. It reads 5 to 20 s and labels the conclusion *theory*.
* **m3.** l. 51: "never isolated" is FR §7 (l. 351), not FR §4. "OpenJPH has no SIMD on Arm" names no page
  (`resources-by-route.md` l. 133).
* **m4.** l. 52: "iOS 17 or later (*source*)" is *derived* at `page-paint-on-iphone.md` l. 26. The shell run is in §3 and
  §5, not §2.
* **m5.** "16–200-byte message" at l. 53 and l. 143 sits on no page cited.
  * `under-page-whole.md` (fix-2) gives 16 B up to 3 820 B for 20 `display` messages, and "about 20 to 200 bytes" (l. 205).
  * `routes-by-channel.md` l. 32 gives ~11 B a step.
  * K-h (RC l. 62) holds no size.
* **m6.** l. 94–96: "the message port one more …, shared memory two fewer" is against the page's own WebTransport, on
  Android only, and a tie above 64 KiB (`link-share-or-pass.md` l. 59–60). It is not against the loopback.
* **m7.** l. 97–99: the iPhone refuters leave out a kill and a freeze (`iphone-cell.md` l. 37–38). Painted ≠ decoded is
  a fix, not a refuter (l. 40).
* **m8.** l. 104: "Every link tried waits on the page's main thread". l. 115 says the WebRTC channel passes it
  (`iphone-memory-doors.md` l. 180, 265–267).
* **m9.** l. 114: "WebView 162". WA l. 403 says 159 and 162, not 133.
* **m10.** l. 128, 131–133: "nothing of the plain shell's links".
  * No source says this. WT l. 161 says only "the same".
  * `shell-react-native.md` §2 shows a plugin's web view can close the scheme link.
  * MAUI's "Android does not support custom schemes" (CCP l. 246) is a take-away, filed under needs.
  * The read-across at l. 135 ("no shell gives a link the plain shell lacks") sits against l. 128's Tauri commands "as a
    link".
* **m11.** l. 133: "hosting arbitrary HTML/JS/CSS content in a web view" is WT l. 160, not CCP §3.
* **m12.** l. 130: "React Native is on no step of it" is *theory* at its source, and unlabelled here.
* **m13.** l. 127: the cookie and `127.0.0.1` are `shell-capacitor.md` §5, not PW §A.
* **m14.** l. 172: "8.3 MB against 37.9" mixes the Swift bundle with the Compose executable (`swift-app.md` l. 140–141).
* **m15.** l. 181–183: "the rest only pack the page" leaves out WT's class of a bundled engine (Cefrium, GeckoView, WPE).
* **m16.** l. 189–193: D's reach over `wt-pacs/1` is *read* at RQ l. 27, not *source*. l. 199–200 leaves out RQ §3's
  "a wrong certificate accepted". l. 208 leaves out PW §D's wire, check, decoders and paint.
* **m17.** Results l. 236: at Wi-Fi lost the page's verdict is "not decided (8), +0.09 / +0.08"
  (`reconnect-after-a-loss.md` l. 294–295), not "faster".
* **m18.** Results l. 247: the source has iOS 18.6 and 26.2 only, and +18.1 to +27.6 ms p50 (`port-to-worker.md` l. 104,
  115, 122–127). No +35 is in the source.
* **m19.** Results l. 242: the relay serves `ws` alone. The other arms' client is in the app's process
  (`ring-fewer-notices.md` l. 79–80).
* **m20.** Results l. 246: 12 of 12 kept, two of them frozen (`page-kept-whole.md` l. 453–467).
* **m21.** Results l. 240: 21.4/21.7 and 47.0/48.7 ms are in `link-total-cost.md` l. 249–251, not in
  `asked-frame-steps.md`.
* **m22.** S23 rows at l. 243, 245, 253 and 254.
  * l. 253: 3.49 and 57.5 ms are only in the ledger's `a2-app-shell-probe/links-read.txt`. Every page quotes 3.52 and
    59.0 (12-22).
  * "30 of 30" (l. 243) and "5 of 5 over WebTransport" (l. 245) are on no page.
  * l. 254 has no page.
* **m23.** l. 235: "B and C: our core inside the app" has no page. The "review's one blocker" is not in
  `page-whole-iphone.md`.
* **m24.** l. 237: the cited page still says "under a tenth of a second" (`native-change-on-apple.md` l. 169).
* **m25.** l. 250: "2 runs". `shell-react-native.md` lists five runs (l. 271–277).
* **m26.** l. 311 and 338: Tauri, one of the seven shells, is in neither "held" nor "re-test".
* **m27.** `decision.md` l. 96, 97, 130 and 266 still give lines as a size (e.g. "Compose ~1 200 lines written"). It is
  outside the README, but the README links it for the decision.
* **m28.** The merge messages name the conflicted files but not their resolutions.

Verified as written (abridged): l. 46–48 apart from B5, l. 50, l. 54, l. 67–73, l. 81–93, l. 112–113, l. 116, and the
shells table's adds and needs for Tauri, Capacitor, React Native, Flutter, Compose and MAUI. Also l. 141–153, l. 161–167,
l. 173, l. 176, l. 178–179, l. 189–198 apart from m16, and l. 207 and 209–212. Also §Ruled out l. 216–225 and Results
l. 238, 239, 241, 244, 248, 249, 251, 252 and 256. Every PR in §What is not in yet is open as described (873 merged).
