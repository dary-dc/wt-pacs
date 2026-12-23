# IPHONE-WAYS-COMPLETE-REVIEW: findings

Blind review (this session wrote none of the work) of §9 and the answer of `docs/app/evidence/ways-into-an-app.md` on
`claude/app-options` at `8919bf6e0` (PR 707), against IPHONE-WAYS-COMPLETE's brief in `docs/queue-measure-2026-12-22.md`.
Read 2026-12-23 16:50–17:10 UTC. Docs only; nothing was run.

## What was checked, and holds

* **Quotes from WebKit at `d34fe31ff`, re-fetched and compared verbatim** (*source*):
  `WKWebViewIOS.mm` 704–705 (`if (!webView.opaque) return WebCore::Color::transparentBlack;`) and 2180–2183
  (`if (!opaque) backgroundColor = WebCore::Color(WebCore::Color::transparentBlack);`); `JSBuffer.mm` 45–62
  (`asLatin1String()` of the odd buffer `"abc"`, `asUTF16String()` of it `"threw RangeError: Bad value"`, of `"abcd"`
  `\u6261\u6463`, the surrogate test's `@55357`); `WebURLSchemeTask.cpp` 249
  (`m_request.nsURLRequest(WebCore::HTTPBodyUpdatePolicy::UpdateHTTPBody)`); `WKURLSchemeTask.mm` 43
  (`callOnMainRunLoopAndWait`); `WKURLSchemeHandler-1.mm` 795
  (`EXPECT_STREQ(static_cast<const char*>(task.request.HTTPBody.bytes), "Hi there");`) and `Threads` 851–855;
  `WorkerThreadableLoader.cpp` 189 (`DocumentThreadableLoader::create(document, …)`) and 273–276 (`assertIsMainThread();`
  then `postTaskForModeToWorkerOrWorklet`); `WebLoaderStrategy.cpp` 335 (`webPage->urlSchemeHandlerForScheme`). Each
  says what §9 says it does. The worker's reach to the scheme (a1) is rightly labelled *derived*.
* **The counts**: 34 rows in (a) (a1–a34), 14 in (b), 5 in (c), as the answer says.
* **The finalists and the two trials** follow from the table: of the no-socket, exact ways not yet run, a13 and c1 are
  the two that change what the app is (no scheme on iOS 27; no frame in the page). No finding below changes that
  choice, so APP-TRIAL-NAMED-BUFFER and APP-TRIAL-PAINT-UNDER-PAGE stand as written.
* **Labels**: theory, derived, source, measured and *not read* are marked per cell; WebKit trunk is named as not what a
  phone ships; nothing timed is claimed.
* **The branch**: merged in a scratch tree onto `claude/app-frameworks` (`4b6b179c3`, no conflict); every line doc
  within 12 288 bytes (`docs/lines/app.md` 2 200). Docs only: no comment budget at stake.

## Blockers (fix row IPHONE-WAYS-COMPLETE-FIX appended)

**B1. The brief's per-way questions are answered for a few ways, not "for each".** The brief: "For each: what crosses
and as what type, copies, threads, a worker's reach, both directions, version, App Store rules, memory limits, away
and back; whether it opens a socket … what of our code it keeps; what is not known and the smallest thing on a
simulator that would tell." §9.1's columns carry direction, type, version, socket, kept, standing and the check.
Copies are given only for a13; threads for a1, a13, b1 (and A4); a worker's reach for a1 and a24 only; App Store rules
for a5 and b11 only; memory limits for a13 only; **away and back for none of the 53 rows** (only through §5's
earlier frames for the ways run). For a way not run these are mostly *theory* or **not known**, which is an answer;
an empty cell is not.

**B2. Ways the list lacks** (the reader for gaps missed them; each sourced here):
* **The page's own WebSocket to the server.** The brief names "`WebTransport`, WebRTC and WebSocket from the page";
  a24 is WebTransport, a28 WebRTC, a25 `fetch`; WebSocket appears only to a loopback part (a26). The server speaks
  WebSocket (`server/src/transport/websocket.rs` on the branch), so it is a way the shipped client already has. Its
  Android row (A7) likewise.
* **A Safari web extension, with the page in Safari itself, no web view in the app.** Apple: "A Safari web extension consists of three parts that operate independently in their own sandboxed
  environments", one of them "A native app extension that mediates between the macOS or iOS app and the JavaScript
  code"; "From a script running in the browser or Mac web app, use `browser.runtime.sendNativeMessage` to send a
  message to the native app extension"; "You can’t send messages from a containing iOS app to your web extension’s
  JavaScript scripts"; the page's abstract: "Communicate about events and share data between the containing app and
  JavaScript by using native messaging and app groups" (developer.apple.com/documentation/safariservices/messaging-between-the-app-and-javascript-in-a-safari-web-extension,
  read 2026-12-23 through its documentation JSON). a22 and b14 are the extension in a `WKWebView`; b12 is Safari's
  view inside the app. This one keeps the shipped viewer in Safari and gives it native code, with no socket. Its
  type, its memory limit and whether the native extension may hold a link are not read.
* **WebKit's private interfaces**, not marked with what rules them out: App Store guideline 2.5.1, "Apps may only use
  public APIs and must run on the currently shipping OS." (developer.apple.com/app-store/review/guidelines/, "Last
  Updated: October 16, 2026"). The brief: nothing dropped, "only marked with what rules it out".
* **Memory shared between app and page on iOS** (Android's A3): §5.4 says "No counterpart found"; §9.1, the list
  from zero, has no row saying so at trunk.
* **Android: a `content://` URL the app's content provider answers**: "Content URL access allows WebView to load
  content from a content provider installed in the system" (developer.android.com/reference/android/webkit/WebSettings,
  `setAllowContentAccess`, read 2026-12-23). A form of A1/A6 at most, but not in §9.2.

**B3. "An advocate per finalist": one helper advocated all five in turn** (§9.5, and the row's Result says so). The
brief and `CLAUDE.md` §Measurement ("an advocate per survivor") ask for one each, so that no advocate argues for two
finalists that compete. The cells it corrected were checked by the row and hold (above); what is owed is a separate
advocate for each finalist, from a session that wrote none of §9, and their changes folded in.

## Minors (for the row that gathers them; the fix row may take them in passing)

* m1. The answer's fourth bullet says the iOS 27 buffer is one "which the page reads only as a Latin-1 string", and
  §2.2's table (line 150) "read as a Latin-1 string"; a13 now reads it losslessly by `asUTF16String()` too. Corrected
  in place, both. APP-TRIAL-NAMED-BUFFER's option (1) reads by `asLatin1String()`; a13 says `asUTF16String()` takes
  half the steps on an even length (*derived*): the trial may try both.
* m2. Row order: a31 sits after a34, b11–b12 after b14, A12 after A13.
* m3. a24's iOS cell names Safari 26.4's release note for `WKWebView`; whether the shipped `WKWebView` turns it on
  is §2.1's *theory*, as the cell says; no change asked.

## Verdict

Not ready to merge: blockers B1–B3. Fix row IPHONE-WAYS-COMPLETE-FIX and its review appended to
`docs/queue-measure-2026-12-22.md`. The two trials it named stand and need not wait for the fix.

## For the owner, in plain words

The list is careful, and what it quotes from WebKit is really there: I fetched the same files and read the same lines.
Its four no-connection ways for the iPhone hold, and the two trials it queued are the right next tries. It is not yet
the complete list you asked for. It leaves out the page's own WebSocket to our server, which the shipped viewer
already uses. It leaves out a Safari extension that lets the viewer, still in Safari, talk to our installed app
without any connection. It does not say why Apple's private interfaces are out. For most ways it does not say what
happens when the app goes away and comes back, how much memory it may use, or what the App Store says. One helper
also argued for all five finalists instead of one helper each. A fix row adds these. None of it changes which two
ways are tried next.
