# FEATURES-APPLE-QUIC-MOVES-REVIEW: findings (2026-12-27)

Blind review of PR 1068, `claude/features-apple-quic-moves` at `5a13826999`, base `claude/app-docs-gather` at `90916d34fe`
(the base is the merge base: a fast-forward, no conflict). Text only; sources fetched 2026-12-27 15:24–15:30 UTC.

## Sources, opened and quoted

1. WWDC22 10078, <https://developer.apple.com/videos/play/wwdc2022/10078/>, transcript: "To opt in, set the multipathServiceType
   property to .handover on your URLSession configuration, or on your NWParameters." Code list: "6:29 - Enable connection
   migration on NWParameters for QUIC let parameters = NWParameters .quic(alpn: [ "myproto" ]) parameters.multipathServiceType
   = .handover". Matches [p8b] verbatim.
2. <https://developer.android.com/reference/android/net/http/HttpEngine.Builder>, `addQuicHint` (API level 34): "Adds hint
   that host supports QUIC. Note that enableHttpCache ( HTTP_CACHE_DISK ) is needed to take advantage of 0-RTT connection
   establishment between sessions." Matches [p26b] verbatim.
3. mdn/browser-compat-data `main` `api/WebTransport.json`: `safari` `{"version_added": "26.4"}`, `safari_ios` `"mirror"`,
   `webview_ios` `"mirror"`. Matches [w11]'s new words.
4. crates.io API, `web-transport-ffi`: 0.4.1 created 2026-12-27T02:30Z, 0.4.0 2026-12-25T01:51Z. Matches.

## Checks

* `git grep -i` over `docs/app` at the tip for "not for QUIC", "not said to apply to QUIC", "no move", ".handover" with
  "not documented"/"n.d.": the old claim survives only inside the two *corrected 2026-12-27* notes; every other "no move" is
  `web-transport-ffi` 0.4.0's, a WKWebView `fetch`'s or the page's, not Network.framework's. Every `.handover` line of the
  untouched pages (`decision.md`, `routes-compared.md`, `routes-without-a-link.md`, `pieces-of-work.md`,
  `how-the-app-is-stacked.md`) already gives it as documented and untried. No `docs/app` page says Apple's QUIC move is
  undocumented.
* iOS 26.4 for WKWebView: every remaining unmarked mention is the simulator's measured 26.4/26.5 or Safari's own note, not
  given as Apple's word on WKWebView.
* The diff: 10 files, all `docs/app` plus `docs/lines/app.md`; nothing outside the brief.
* `scripts/check_links.py` at the tip and at the base: the same 3 unresolved, none in `docs/app`. Line docs: `app.md` 12 284
  bytes, under 12 288. CI did not run (0 check runs on `5a13826999`); the rest of the gate not run here (text-only change).

## Verdict

No blocker. **Ready to merge: `claude/features-apple-quic-moves`, `5a13826999`** (into `claude/app-docs-gather`).

## Minors (for the gathering row; no fix row)

* m1. [w11] still gives `webview_android` `"97"` as MDN's; BCD holds `"mirror"` there too (Chrome Android's), so the same
  mirror note as iOS's would apply. It changes no conclusion: Android's WebView WebTransport is run elsewhere.
* m2. "for its HTTP requests only, not our server" beside HttpEngine's 0-RTT is a derivation (HttpEngine has no WebTransport),
  unlabelled; it could carry *derived*.
* m3. The line doc's trim drops "read; reviewed" from the iPhone-by-the-minute bullet; it leaves 4 bytes of room.
