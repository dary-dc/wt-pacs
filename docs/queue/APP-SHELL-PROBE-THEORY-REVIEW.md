state: done
started: 2026-12-21 14:43 UTC
heartbeat: 2026-12-21 14:50 UTC
by: hkyxuNJF
outputs: findings in docs/queue/APP-SHELL-PROBE-THEORY-REVIEW.md (claude/work-ledger 916efb28a); fix rows 49c4f4d10; PR 581 reviewed, not merged

## Plan

Decided by the brief: a blind review of §9 of `docs/native/evidence/app-shell-options.md` on PR 581 (`claude/app-shell-probe-theory`);
findings here, nothing merged, no fix branch unless a blocker needs one (the review fix loop appends FIX rows).
1. Re-fetch every quoted page (Android developers, androidx release notes, Apple docs, specs); mark each quote verbatim / differs / unreachable.
2. Re-read every source claim at its tag: Chromium `153.0.8010.0` (DIP, allowlist, mixed content, LNA in WebView, interceptor chunking),
   androidx.webkit at its tag, WebKit `WebKit-7625.2.8.18.3` (COOP on app scheme, SAB, mixed content ws, script messages); and the client
   claims (`view.js:162`, `configOf`, `consumer.js`) on the branch.
3. Match the checks I0-I4, W1-W3, S1, M1-M2, i1-i5 against (1)-(3): each expected result follows from a cited claim, each refutation is observable.
Simplest first: pages, then raw source via gitiles/GitHub. Blocker: a claim the source contradicts that moves a check or a design option.
Checked by: every finding names the file, tag and line, or the URL and fetch date.

## Findings

Read 2026-12-21 against PR 581 at `e511e36e9` (§9 at `be5a82927`), by a session that wrote none of it. Pages re-fetched with `curl`
2026-12-21 (Apple's as documentation JSON); source re-read as raw files at the tags §9 names: Chromium `152.0.7977.0`,
`153.0.8010.0`, `158.0.8127.0`, `159.0.8154.0` (googlesource), WebKit `WebKit-7625.2.8.18.3` (GitHub raw); the client at `5e7b8c6dd`.

**Quotes.** S10, S11, S15, S25-S35: every quote verbatim (Apple's with their inline references rendered as names; S15 and S28
differ only by inline markup's spacing). S27's two stable dates exact. The WebKit tag's commit `4d967f4ca` and its date: not
re-checked (GitHub's API refused the unauthenticated call).
**Source.** Every `C:` and `W:` line §9 cites says what §9 says at its tag, except as B1, m1 and m3 qualify. The client's lines hold
(`view.js:162`, `viewer.js:138`, `clock.js:74-79`, `frame-buffer.js:6`, `consumer.js:243`, `ws-session.ts:27-29`).

**B1 (blocker): WKWebView, an app-scheme page reads isolated but is not derived to get `SharedArrayBuffer`; the trace points the
other way.** In WebKit the two are separate. `crossOriginIsolated` is the document's COOP value alone (`Document.cpp:8578-8583`,
read by `LocalDOMWindow.cpp:2033-2037`). The constructor exists only in a process launched `CrossOriginMode::Isolated`, which §9 cites.
§9 leaves "the step from `SameOriginPlusCOEP` to that group switch" untraced. At the tag: the only `NewIsolatedGroup` decision is in
the network process (`NetworkProcess/NetworkResourceLoader.cpp:915-921`), sent to the UI process (`UIProcess/Network/NetworkProcessProxy.cpp:621`),
where `WebPageProxy.cpp:10399-10401` makes the isolated process. A scheme-handler load never reaches the network process
(`WebProcess/Network/WebLoaderStrategy.cpp:337-342`: "will be handled by a UIProcess URL scheme handler"). Neither
`WebURLSchemeTask.cpp` nor `WebURLSchemeHandler.cpp` handles COOP, and the web process's own COOP handling only switches the group
in-process (`DocumentLoader.cpp:2125-2128`). **Derived, in the files read:** a page on the app's scheme with COOP+COEP reads
`crossOriginIsolated` true and has no `SharedArrayBuffer`. §9.1 ("can be isolated"), §9.3's settled list and the owner's paragraph
("the web view turns it on by itself") say otherwise. Check i1 tests `crossOriginIsolated` only, so it cannot refute the claim.
*Fix:* say the above in §9.1 and §9.3; i1 records `typeof SharedArrayBuffer` and `Atomics.wait` in a worker as well, and the
probe decides; add an i1b, the same page over https from the network with both headers (expected: `SharedArrayBuffer` present, the
network-process path); reword the owner's paragraph. Note for the client: the guard reads `crossOriginIsolated` only, so it passes
in a WKWebView without `SharedArrayBuffer`, and the product runs (its cine on `timeout`).

**M1. The cost of dropping isolation leaves out the threaded WASM decoders.** `client/decode/wasm/dav1d/README.md:38-43`: the
`simd-mt` variant "in a browser it needs cross-origin isolation". `docs/decode/README.md` §Threads: "*Since built:* a patched pool
of code-block helpers". The shipped builds are single-threaded (`wasm/build/inside.sh:38`), so "the product loses nothing measured"
holds today. *Fix:* name both, and that a threaded decoder needs isolation again.

**m1. I0: at 153 the feature is behind a flag.** `CROSS_ORIGIN_ISOLATED_ALLOW_LIST` sits in
`sWebViewSupportedFeaturesWithCachedFlagConditions`, which is reported only while the cached flag `WEBVIEW_CROSS_ORIGIN_ALLOWLIST_API`
is on (`SupportLibWebViewChromiumFactory.java:172-177, 777-781`). `kWebViewCrossOriginAllowlistApi` is `FEATURE_ENABLED_BY_DEFAULT`
(`android_webview/common/aw_features.cc:100`), so it can be switched off remotely. *Fix:* §9.1 says "behind a flag on by default";
I0's R reads "false on ≥ 153 with the flag at its default". At 159 the SAB message feature is in the plain list (`:166`), which holds as written.
**m2. I1's "theory" step is in source.** `RenderFrameHostImpl::GetWebExposedIsolationLevel` (`render_frame_host_impl.cc:3568-3580`
at 153): "On Android WebView where SiteInstance switching is not possible, DIP information is stored in the PolicyContainer". A
`kConcrete` override gives `kIsolated`; logical does not. *Fix:* I1 and I3 become derived.
**m3. I4's reason is the wrong path.** The cited TODO (`navigation_request.cc:12051`) concerns the DIP key only. COOP+COEP has its own
path (`ComputeWebExposedIsolationInfo`, `navigation_request.cc:12127-12149`, read through the process's level at
`render_frame_host_impl.cc:3546`). That it gives false in WebView rests on the comment in m2 (no SiteInstance switching): **theory**.
*Fix:* I4 stays, and its reason is relabelled.
**m4. M1's setup needs `WEB_MESSAGE_ARRAY_BUFFER`** (S33: `postMessage(byte[])` carries "@ RequiresFeature (name =
WebViewFeature.WEB_MESSAGE_ARRAY_BUFFER"). The rows record two features. *Fix:* record this one too.
**n1.** S1: the loader sends the response head before the first read only when the MIME type is set
(`android_stream_reader_url_loader.cc:356-359`). The probe's streamed response sets it.
**n2.** WebKit's mixed-content check has a loopback quirk for one third-party site's pages (`page/Quirks.cpp:785-792`). It has no
effect here; §9.2's "only" holds.

**The probe's checks against the theory.** Each Android check's E follows from §9.1-§9.3 (with m1, m3 and m4 applied), and each R is
observable on the phone. The iOS checks fall short only at i1 (B1).

## Resume

2026-12-21 14:48 UTC: 15:35 UTC: quotes re-fetched (all verbatim), Chromium and WebKit source re-read at the tags; B1 found (WKWebView SAB on an app-scheme page: the isolated-process swap is only triggered from the network process). Next: findings in the status file, FIX rows appended, done.
2026-12-21 14:43 UTC: claimed. Next: the brief.

## Result

Done 2026-12-21: blind review of PR 581's §9 (`e511e36e9`); findings in §Findings; nothing merged or pushed to PR 581.
Limits: documents and engine source only, nothing run. Pages re-fetched 2026-12-21; source at Chromium 152/153/158/159 tags, WebKit `WebKit-7625.2.8.18.3` and the client at `5e7b8c6dd`. "Derived" holds at those tags only; the WebKit tag's date was not re-checked.
Quotes: all verbatim. Source lines: all as cited, except where B1, m1 and m3 qualify them.
B1 (blocker): in WKWebView, a page on the app's own scheme reads `crossOriginIsolated` true from its headers alone. The process that carries `SharedArrayBuffer` is started only from the network process, which a scheme-handler load never reaches (derived, files read). Check i1 cannot refute this as written.
M1: threaded WASM decoders (dav1d simd-mt, the code-block helpers) need isolation too; the shipped builds are single-threaded.
m1-m4, n1-n2: the allowlist feature sits behind a flag that is on by default; I1's step is in source; I4's reason is relabelled theory; M1 needs `WEB_MESSAGE_ARRAY_BUFFER`.
Appended APP-SHELL-PROBE-THEORY-FIX and its review; MIGRATING-CLIENT-DESIGN now waits on the fix review. The fix row writes the line-doc entry on PR 581's branch.
In plain words: the Android reading holds, with small corrections. On iPhone, an app-served page will probably look isolated without getting the shared memory. The viewer does not need that memory today, so the product still runs. The iPhone check must test the memory itself, not the flag.
Owner's decision: none.
