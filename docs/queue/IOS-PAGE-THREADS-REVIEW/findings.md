# IOS-PAGE-THREADS-REVIEW: findings (2026-12-24)

Blind review of `claude/ios-page-threads` `73dbc3542` (draft PR 841 into `claude/release-v0`):
`docs/native/evidence/ios-shell.md` §Why the app's page shares no memory, the `docs/native/design.md` Open line, the line doc.
The reviewer wrote none of it. Fixtures: WebKit source only, read from WebKit's public repository at the tags the page names
(raw files); WebKit's bug tracker (bugs 313972, 314080); nothing run, no simulator.

## Re-read (each holds as quoted)

* 7623 `Source/WebCore/page/LocalDOMWindow.cpp:2001-2005` returns `ScriptExecutionContext::crossOriginMode() == CrossOriginMode::Isolated`;
  7625 `:2033-2036` returns `document && document->crossOriginIsolated()`; 7625 `Document.cpp:8578-8583` reads the main
  document's COOP `SameOriginPlusCOEP`. Verbatim.
* 7625 `SerializedScriptValue.cpp:1326` (shared buffer) and `:1413` (shared `WebAssembly.Memory`) gate on
  `isCrossOriginIsolatedContext(...) || JSC::Options::useSharedArrayBuffer()`. Verbatim.
* 7625 `loader/CrossOriginOpenerPolicy.cpp:245`: COOP is parsed only for a potentially trustworthy response URL;
  `SecurityOrigin.cpp:90-104` counts a scheme-handler scheme and loopback hosts as potentially trustworthy. Verbatim.
* 7625 `HTTPHeaderNames.in:55-59`: COEP, COOP (and report-only), CORP; no isolation-policy header (W5 holds).
* 7625 `MixedContentChecker.cpp`: `isMixedContent` is `!SecurityOrigin::isSecure(url)` from an https page, and
  `isSecure` (`SecurityOrigin.cpp:237-246`) does not count loopback or a handler's scheme; the exception needs an
  upgradable (image, audio, video) request or a site quirk. So `fetch` of `http://127.0.0.1` or of the app's scheme from
  the https page is blocked (derived), as W3's row and i4 (measured) say.
* Bug 313972 "Fix SharedArrayBuffer cloning and agent cluster IDs", RESOLVED, names `312800@main`. Bug 314080 opened
  2026-05-05, NEW, one comment: a radar attached 2026-05-12; the two quoted sentences are in its description.
* Not re-verified: commit `78c6c2fe52ea`'s date and the bisect (github.com for WebKit is not open to this session); the
  getter's change between the 7623 and 7625 tags is re-read, which is what the verdict uses.
* The line docs stay within 12 288 bytes on a scratch merge onto `claude/release-v0` (`native.md` 12 200);
  `check_links.py` reports the same 3 unresolved links before and after the merge (none in this change).

## B1 (blocker): W3 is ruled out without a hard constraint

W3's row ends "ruled out as it stands (derived)" because no binary native-to-page carrier was found. A text carrier
exists in public API: `evaluateJavaScript`/`callAsyncJavaScript` arguments and a `WKScriptMessageHandlerWithReply`
reply carry a `String` (7625 `Source/WebKit/Shared/JavaScriptEvaluationResult.h:64-73`: the value types are empty,
bool, double, `String`, `Seconds`, arrays, maps, handles, serialized nodes; no binary type, so binary is indeed absent).
Frames as base64 or byte-per-char strings across that bridge cost copies and, for base64, 4/3 of the bytes on the IPC
hop (theory, not measured): a cost, not an impossibility. W3's other limit ("no page without the network") is W4's too,
and W4 stands. CLAUDE.md §Measurement: eliminate only on a sourced hard constraint. The "ways standing" paragraph and
the run's outcome table therefore miss the https page's fallback when W4 fails.

**Fix (IOS-PAGE-THREADS-FIX):** W3's row says "stands on theory with a text carrier, dominated by W4 while W4 holds; its
cost not measured", the standing-ways paragraph and the plain-words paragraph follow, and the run's outcome reads
"W4 refuted → W3 with a text carrier is the https page's remaining way". No new arm (the run's brief allows three).

## Minor (no fix row; for the gathering row)

* m1. §What it is worth quotes "two threads take 17–30 % off one frame from 1914×2572 up, every round" without the
  source's "at 4×" (`docs/decode/README.md` §Code-blocks on threads: full-field 3328×4096 is ×0.94, 6/10, at 1×) and
  without naming it the HTJ2K lab pool; dav1d is said unmeasured, correctly.
* m2. W4's "a publicly trusted certificate for loopback ... not allowed by the issuers' rules, not read": labelled
  theory, as it should be; reading the CA/Browser Forum's Baseline Requirements would settle it in one quote.

Verdict: one blocker (B1); the cause ("why") and W1, W2, W4, W5, W7 hold against the source. Not merged (the brief).
