state: done
started: 2026-12-10 14:47 UTC
heartbeat: 2026-12-10 14:50 UTC
by: G9cbmFM1
outputs: findings in this file; claude/transfer-options cb6eee385 (line doc only, docs/lines/transport.md); reviewed 21084c85b (delivery-prior-art.md §8.2). Nothing fixed in §8.2, no fix row (no blocker), no PR, nothing merged or run.
## Resume
2026-12-10 14:50 UTC: done. Nothing to resume. Next: H3-HOST-BUILD (its needs now met), QUEUE-LEAN-FIX-3-REVIEW.
## Findings

Read blind against the sources, each re-fetched 2026-12-10 (raw MDN browser-compat-data at `528db56d5`, the W3C and WHATWG
specs, rfc-editor.org text, datatracker), and against the repository's own documents on `claude/transfer-options`.

**Blockers: none.**

**Checked and holding.** [T1] WebTransport chrome 97, firefox 114, safari 26.4, Android and iOS "mirror". [T2] Response.body
43, 65, 10.1. [T3] WebSocketStream 124, false, false. [T6] MediaSource safari_ios 13, partial, "Exposed in Mobile Safari on iPad
but not on iPhone."; ServiceWorker 40, 44, 11.1; Cache 40, 41, 11.1; RTCDataChannel 24, 22, 11; ManagedMediaSource safari 17,
safari_ios 17.1. [T4] both Cache sentences present in the editor's draft. [T5] the byteRange, preload and "may decide to not
download more content at any time" sentences present. [T7] SSE's UTF-8 sentence present. [T8] RFC 8441 abstract and RFC 9220
abstract ("equally applicable to HTTP/3"). [T9] RFC 8831 §5 bullets and §6.6's 16 KB sentence. [T10] draft-ietf-moq-transport-23,
dated 2 November 2026, "a publish/subscribe protocol that runs over QUIC and WebTransport". Internal: ×1.67-1.80 is stacks.md
§6.4's H3-frame during a fill (AD pub 1.803, lte 1.667), a lab GET path on our quinn endpoint, as the survey says; 216 dials
(transport-conclusions.md); WebKit bug 319818 and 16 MB (CLIENTS.md); F126-F128 (decode/browser.md); WIRE.md §An ask during a
fill; §5's CORS-safelisted single range and abort cost; §8's migration and 0-RTT sources; `--websocket` (server.rs, off by
default). Every "not worth an arm" reason sound: MSE, the service worker and MoQ reach the wire only through `fetch()` or
WebTransport; the data channel adds no exact-delivery property QUIC streams lack; the WebSocket is the product's fallback, a
row of its own. Nothing a browser ships today that moves bytes is missing (see n3 for what could be named).

**Minors (for the build or the next edit of §8.2; none changes an arm):**

* **m1** "on TCP 443 behind nginx through PR 510, under review" is stale: PR 510 (WS-NGINX-443) was merged into
  `claude/release-v0` on 2026-12-08 17:22 UTC (`30a70d337`), an ancestor of the survey's own tree. "Once PR 510 is deployed"
  may still hold; "under review" does not.
* **m2** The table's MSE "ships" cell names only the iPhone. MDN at `528db56d5`: MediaSource chrome 31, firefox 42, safari 8;
  safari_ios 13 partial (iPad only); ManagedMediaSource safari 17, safari_ios 17.1.
* **m3** `fetch()`'s `priority` option is shipped in all three engines (MDN at `528db56d5`,
  `api/_globals/fetch.json` `options_parameter.priority`: chrome 101, firefox 132, safari 17.2) and is the page's lever on the
  RFC 9218 urgency that §8 says Chromium writes on every HTTP/3 request. The "who orders" cell and the streamed-GET paragraph
  leave it out. With it, "With G the server could put the ask ahead of the fill. That needs a token on both requests" is too
  strong: an ask at a higher urgency than the fill can be sent ahead by a G that honours RFC 9218 with no token (**theory**;
  how Blink maps `priority` to urgency is still unread, §8). A token is needed only to change the fill's own contents (skip
  the asked frame). nginx honours none, so §8.1 is unchanged.
* **m4** "The dial takes 3.03 round trips to a ready session" is ARCHITECTURE.md's **dev dial** (self-signed, pinned leaf);
  the same table gives 3.05 for an ECDSA chain and 4.03 for an RSA-2048 chain. Scope it, or quote the range.

**Nits:** **n1** [T4] quotes "innerResponse's" with a straight apostrophe; the source has "innerResponse’s". [T5]'s "at any
time" ends the quote mid-sentence without an ellipsis (the source goes on ", e.g. after buffering five minutes …"). **n2** The
§6.6 elision drops "[RFC8260] defines an extension to support message interleaving, which SHOULD be used"; whether Chromium or
Firefox negotiate it is unread, so "without interleaving" in the table should say **unconfirmed**. **n3** Could be named in
"Left out", one clause each: XMLHttpRequest (`fetch()`'s wire), WebTransport datagrams (unreliable, so not an exact path),
HTTP/2 server push (removed from Chromium and Firefox), `<img>` loading (as the element: the browser decodes, no exact frame).
The WebSocket's dial is also one HTTP upgrade round trip more than "a TCP and TLS dial" (stacks.md §summary).

## Result
1. **No blocker**: every source T1-T10 re-fetched and matching, versions and quotes; every internal reference holding.
2. **The arm conclusion stands**: §8.1's cells already cover the four ways that differ on the wire; no arm missing.
3. **Four minors**: PR 510 merged, not under review (m1); MSE shipping cell incomplete (m2); `fetch()`'s `priority` (all three
   engines) is the page's lever on urgency, so G needs no token to put an ask first (m3, theory); 3.03 rt is the dev dial's (m4).
   Three nits (quote punctuation, an elided SHOULD, four ways that could be named as left out).
4. **Fixtures and limits**: a desk review of a desk survey: nothing run or timed; specs and compatibility data, not engine
   behaviour on a phone; MDN data at one commit. Gate not run (one line-doc edit).

**For the owner, in plain words**: the survey of every way a browser can receive our images holds up. Every quoted source
says what the survey says it says, and none of the ten ways is missing a test it needs: the HTTP/3 comparison already planned
covers the ones that behave differently on the wire. Four small corrections are owed. The WebSocket-behind-nginx change it
calls "under review" was merged two days ago. The Media Source row lists only the iPhone, though desktop browsers have had it
for years. And it misses one lever: since 2023-2024 every major browser lets a page mark a download high or low priority.
That means a future GET path on our own server could put an ask ahead of a running fill without the extra plumbing the survey
assumed, provided the server honours the priority. The fourth: the "3 round trips" dial figure is for our test certificate;
a real RSA certificate costs one round trip more. Nothing to decide; the build of the HTTP/3 test can now start.
