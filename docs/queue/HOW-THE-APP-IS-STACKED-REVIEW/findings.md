# HOW-THE-APP-IS-STACKED-REVIEW: findings

Blind review, 2026-12-26, of `docs/app/how-the-app-is-stacked.md` on `claude/how-the-app-is-stacked` at `5b6a61451`
(PR 1016, into `claude/app-docs-gather` at `863b412e6`), with its glossary, README and line-doc changes. This session
wrote none of the work. Read, not run.

**Fixtures and their limits.** Documents only. The page's sources re-opened 2026-12-26 UTC: Android's and Microsoft's,
Flutter's, Dart's, React Native's and UniFFI's pages as HTML stripped to text by a script; Apple's four pages through
their documentation JSON (the HTML pages render by script). [pow] read at `0daf67277`; [wt] at `ef3b0ed79` and at its
fix `37119c864`; [srn]'s fix status from its review rows (fix at `4882f9218`, reviewed ready to merge). README §A read at
the branch's tip. Nothing timed or measured.

## Held

* Every quoted source holds word for word: A1 (WKWebView "platform-native view ..."), A2 (Swift "imports any function
  declared in a C header ..."), A3 ("Manipulations to your app’s user interface must occur on the main thread"), A4 (both
  quotes), G1 ("isn't directly controlled by the application itself"; see m2), G2 (all four), G3 (all five), G5, G6 (both),
  F1 (all four), D1 (both), R1, M1 (both), M2, U1 (both).
* The brief's list is all there: what an app is, what a toolkit is with each named toolkit drawn and who draws the button,
  a web view and what the app can and cannot reach, the bindings, the cross-process ways, the three classes, the six
  routes each with a frame and a finger, ten questions with their answers; official sources linked; no route argued.
* The 18:17 rule: no claim a review refuted is repeated. [srn]'s B1 (the proxy on iOS's default data store, the library
  unchanged) is stated as corrected; [wt]'s B2 (no line count), M1 (Hermes' WebAssembly preview without SIMD) and M2
  (Android's `JavaScriptEngine` in the WebView's process; Node.js on phones a packer) are as the fix reads them.
* Routes A, B, C, D against [pow]: the relay over raw QUIC, the loopback WebSocket kept, the wire in three places; B's
  messenger, the JSON messages, Android's 100 ms poll, no frame byte crossing, five reconnect rules learnt; C's indices
  over UniFFI and the planner kept in React Native; D's handover and every piece twice. §6's copies (4–6, 4–5; a port one
  more at or below 64 KiB; shared memory two fewer) and its ports' rows match README §A's table.
* Checks on a scratch merge onto `claude/app-docs-gather` (`863b412e6`): no conflict; `check_links.py` 4 unresolved, the
  base's 4; `comment_budget.sh` ok; `docs/lines/app.md` 12 283 bytes (limit 12 288); the personal-path step red on a lab
  log of the base, none from this change. `scripts/gate.sh` not run in full (documents only); CI did not run.

## Blockers

**B1. Three names collide with names the project already has (`CLAUDE.md` §Names: one concept, one name).**
(a) The glossary gains **renderer** for the web view's process, but "the renderer" already means the WebGL painter's
renderer: the status line's entry in the glossary lists it ("the codec, the renderer, the fill's time"), and the client
sends it as a message (`client/view/view-worker.js` l. 67, `emit("renderer", { renderer: painter.start(...) })`; [pow]
§0 draws it as a view-worker → page message). A reader of §3 and of the status line meets one word for two things.
(b) §7 defines **relay** "([`../glossary.md`], local link)", but the glossary has no *relay*: its name for our Rust that
holds the QUIC connection in an app shell is **QUIC part** (glossary l. 105); the pointer sends the reader to a row that
does not define the word. (c) §7 defines **shell** anew ("the app's own code around a web view"), where the glossary has
**app shell** ("an installed app that shows the browser client's page in the system web view"), a different scope.
*Fix:* a name for the web view's process that no project term uses (WebKit's own, **web content process**, which §3
already quotes, or "the web view's process"), in the page and the glossary row; *relay* either added to the glossary as
the QUIC part's role in route A or replaced by "QUIC part"; *shell* said as the glossary's *app shell*, or the glossary
row widened, one definition.

**B2. Class (a)'s drawing places the engine and our whole page in the app's own process, which its sources do not say
and one contradicts.** §4's drawing (a) is one box, "app process: the toolkit's own web engine, the whole page,
unchanged"; the page's whole point (§3) is which process holds what. [wt] at its fix `37119c864` §3.2 reads Cefrium as
"renderers as Android services" (Chromium's renderer processes) and GeckoView as "one runtime per process"; neither says
the page runs in the app's process. A reader would conclude that in (a) the app's code shares memory with the page and
can call it directly, the one thing §3 says a web view forbids. *Fix:* draw (a) with the engine's page in a process the
engine starts (Cefrium, by its renderers as services) or as *not read* where the engine's page does not say; say what the
app reaches in (a) (the engine's own API, as with a web view, unless a source says otherwise); Q6's answer unchanged.

## Majors

**M1. The page cites the two pages before their fixes, and cites findings on the work ledger instead.** It reads [wt]
at `ef3b0ed79` and [srn] at `0a71b65ed` and says "both reviews' fixes still to land on those branches"; both fixes have
landed and been reviewed ready to merge (`37119c864`, `4882f9218`). So: (a) §4 (a) still says Cefrium's "Chromium version
and WebTransport on it not read", where [wt] now reads Chromium 158 (CEF branch 8127), Android 10 up, pre-1.0, WebTransport
by hashes not documented by it; (b) §4 (b) and Q7 name what Hermes runs as "the planner and the report's counting",
where [wt]'s fix names more by file (wire framing, pure decode and paint helpers, telemetry's rows, three screen helpers);
(c) seven citations read "the review of [wt], B1/B2/M1/M2" or "the review of [srn], B1": findings on the work ledger,
which `docs/` should not lean on (`CLAUDE.md` §Docs, ledger words stay in the ledger), and "M1" there collides with the
page's own source label M1 (Microsoft). *Fix:* cite [wt] at `37119c864` and [srn] at `4882f9218` (or the tips that merge),
state what they now read, drop the ledger citations and the "still to land" clause.

**M2. Sentences that need mobile knowledge the page does not give** (the brief: each is a finding). Grouped by section:
§1 "scene" (A4's quote), "cached process" (G1), "Android and iOS also call it the UI thread" (see m3); §2 "Impeller",
"XAML", "handlers", "Turbo Native Module" (§5); §3 "activity layout" (G2's quote), "BrowserEngineKit", the proxy door
(what a proxy is to a web view, and why it is a door); §4 GeckoView, WPE, Servo, Cefrium, NativeScript, Lynx, Valdi,
Capacitor, Cordova, Ionic, Tauri, Expo's DOM components, Blazor Hybrid (a clause each, or "named in [wt] §3" once), and
why "compiled at run time" matters (a just-in-time compiler needs memory that is written then run, which iOS grants only
to the web content process; *theory* unless sourced); §5 "bytecode", "managed code", "unmanaged" (G3's, M2's quotes);
§6 and Q2: **why** every link on the iPhone waits on the page's main thread when the downloader is a worker (README §A
says it is so; the page gives the reader no mechanism, nor that it is measured on simulators); §7 B "transparent over
the picture", "native surface", "wgpu"; C "a Rust toolkit"; D "Network.framework", "Metal", "Vulkan or GL", "handover".
*Fix:* a clause at first use for each, nothing more; the §9 word table gains those the page keeps.

## Minors

* **m1.** §7 B labels a claim *measured* (behaviour, [pow] §B) but the legend lists only source, read, derived and theory,
  and the head says nothing was measured for this page. Add *measured* (by a cited trial) to the legend.
* **m2.** G1's "at any time to reclaim memory" is from the page's broadcast-receiver example, not its cached-process
  passage; the latter says "cached processes can be killed by the system at any time". Quote that.
* **m3.** "Android and iOS also call it the **UI thread**": the iOS half is unsourced; A3 says "main thread".
* **m4.** Route 0's drawing has one "decoder worker (WASM)"; [pow] §0 has decoders as workers nested in the downloader,
  HTJ2K in WebAssembly, AV1 by WebCodecs else dav1d, their pixels sent to the store by a port of their own.
* **m5.** §8's A row ("one (the page); the wire three") and §7 A's costs leave out what [pow]'s standing cost counts for
  A: a survival rule in JS and the relay, the system's network or memory news in Kotlin and Swift.
* **m6.** D's drawing stops the finger at "→ ..."; the brief asks each route's finger to the network.
* **m7.** "its review's review's findings" (§4's opening); source labels skip G4.

## Verdict

**Not ready to merge.** Two blockers (B1 names, B2 class (a)'s process) and two majors (M1 stale citations, M2 terms),
each a text change on the page and its glossary rows. Fix row HOW-THE-APP-IS-STACKED-FIX and its review appended to
`docs/queue-measure-2026-12-22.md`.
