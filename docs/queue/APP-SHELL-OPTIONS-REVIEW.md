state: done
started: 2026-12-20 19:19 UTC
heartbeat: 2026-12-20 19:24 UTC
by: BCzzzYdC
outputs: findings in docs/queue/APP-SHELL-OPTIONS-REVIEW.md (claude/work-ledger 4e2bff4c2); PR 575 reviewed, not merged

## Plan

Decided by the row: blind review (this session wrote none of APP-SHELL-OPTIONS), every quote re-fetched, findings here, nothing merged.
1. Read the brief, the author's plan, then `docs/native/evidence/app-shell-options.md` at af59be27a (PR 575) and its two small edits.
2. Re-fetch every quoted URL; compare each quote verbatim (whitespace and typography aside) and its date; a page that cannot be
   fetched from this container is named, not counted as wrong.
3. Check against the brief's eight items and Deliver/Rules out/Checked by: every item answered or "not found"; no option dropped
   but on a sourced hard constraint; theory/derived/source labelled; fixtures and limits; plain-prose explanation for the owner.
4. Check repo claims (consumer.js isolation, the clock's SharedArrayBuffer use, WIRE.md WebSocket mapping) against the code.
5. Check CLAUDE.md rules: names, public-repo rule, docs placement, links resolve.
Findings: blocker (wrong claim, misquote, a brief item unanswered, a rule broken), minor, or note; a blocker appends the fix loop.

## Findings

Read at `af59be27a` (PR 575, draft, into `claude/release-v0`), 2026-12-20, by a session that wrote none of it.
**Quotes:** all 45 quoted strings of S1–S22 re-fetched 2026-12-20 (curl; Apple's pages through their documentation JSON,
`didReceive(_:)` at `wkurlschemetask/didreceive(_:)-2u23r`) and found verbatim, whitespace and an external-link glyph aside;
S7's "No support" is the Android and iOS cells' icon label; every page date the file gives matches. No misquote.
**Repo claims checked:** `configOf`'s guard (`client/transport/consumer.js:243`), the clock's `wait` source on a 4-byte
`SharedArrayBuffer` and its three other sources (`raf`, `timeout`, `channel`), the lab-only shared pixels, `ws-session.ts`
dialling any `ws_url`, WIRE.md's mapping, every pointer (quic.md §2 Mobility, quic-compared §4.5/§8.5, README §4/§5,
engines.md rows): right. The product's WASM decoders are single-threaded builds (no `SharedArrayBuffer` in
`client/decode/wasm/built/`), so the file's list of what needs isolation is complete for the product.

* **B1 (blocker, a rule):** the PR adds an unresolved backticked path, `docs/transport/evidence/network-change.md`
  (line 103, on another branch): `scripts/check_links.py` goes from 3 unresolved on `claude/release-v0` to 4 on this
  branch, while the Result says "links and personal-path checks pass". Fix: name it beside its branch's commit, as
  `check_links.py`'s `HISTORICAL` accepts, and correct the Result.
* **M1:** "the page runs unchanged" understates R. The page fetches root-relative `/series/metadata` and
  `/wt/dev-transport.json` (`client/viewer/head.js:9`) and re-fetches the transport file on a re-dial
  (`client/transport/downloader.js:802`); bundled, those resolve to the app's own origin, so the shell must answer them,
  proxying metadata and serving a transport file whose `ws_url` is the loopback (and which names the `ws` client), with
  the isolation headers. Those fetches and the listing's go over the WebView's own network, unmigrated. And the relay's
  raw QUIC needs the deployed server run with `--raw-quic` (README.md, top), off today. The client code may still not
  change; the parts do.
* **M2:** §6's "page code loaded from the server updates on the next load" omits App Review 2.5.2, which
  [`../README.md`](../README.md) §5 already reads ("nor may they download, install, or execute code which introduces or
  changes features or functionality of the app", re-fetched 2026-12-20); 4.7 allows "HTML5 and JavaScript mini apps"
  as an exception. A review judgement, not a hard constraint, but the iOS update path turns on it.
* **M3:** Capacitor's "ruled out by: desktop: not covered (S8)" and "platforms: iOS, Android, web (S8)": S8 says "iOS,
  Android, and more"; neither "desktop" nor "web" is on the page. Absence is not a sourced hard constraint (the brief's
  Rules out); write it "desktop: not found", which also softens the recommendation's "the only shell that covers phones
  and computers".
* **m1:** S18 (2025-06-09) carries "Update (2025-09-29): The Local Network Access permission prompt is launching in
  Chrome 142", not reported; "not yet gated" for WebSockets is 18 months old and is one of the two deciding unknowns:
  say so, or find the current state.
* **m2:** `setCrossOriginIsolatedAllowlist` is `@RequiresFeature(WebViewFeature.CROSS_ORIGIN_ISOLATED_ALLOWLIST)` (S11):
  it depends on the device's WebView provider, not only on the app's library; the probe should report
  `isFeatureSupported`.
* **m3:** the recommendation's quinn has no OS watching (`Endpoint::rebind`, the app's call) and "no iOS CI" (quic.md §2
  Mobility); §4 and §8 should say the relay supplies the signal and that iOS is untested for quinn.
* **n1 (the ledger, not the work):** APP-SHELL-OPTIONS's Resume lines carry a second, later time than their stamp
  ("19:17 UTC: 2026-12-20 20:25 UTC").

Verdict: no wrong source and no wrong repo claim; one blocker (B1, one line), three minor that change the work parts and
the iOS update path, not the recommendation. APP-SHELL-OPTIONS-FIX and its review appended. Not merged (the row says so).

## Resume

2026-12-20 19:21 UTC: 19:21 UTC: all 45 quotes in S1-S22 re-fetched (curl, Apple via its JSON) and found verbatim, dates match; S18 carries a 2025-09-29 update not cited. Next: repo claims, links, brief coverage; findings to the status file.
2026-12-20 19:19 UTC: claimed. Next: the brief.

## Result

Done 2026-12-20: blind review of APP-SHELL-OPTIONS at `af59be27a` (PR 575, draft into `claude/release-v0`); not merged, as the row says. Findings in §Findings above.
Quotes: all 45 quoted strings of S1–S22 re-fetched 2026-12-20 and found verbatim; every page date matches. No misquote.
Repo claims (isolation guard, the clock's four sources, `ws_url`, WIRE.md's mapping, every pointer): right; the product's WASM decoders are single-threaded, so the list of what needs isolation is complete.
B1 (blocker, one line): the PR adds an unresolved backticked path (`check_links.py` 3 → 4 unresolved) while its Result says the link check passes.
M1: a bundled page's root-relative metadata and transport-file fetches must be answered by the app's origin, and the relay's raw QUIC needs the server's `--raw-quic`: the work part R grows; the client's code may still not change.
M2: App Review 2.5.2 (no downloaded code changing features) bears on page code loaded from the server; omitted beside 4.2.
M3: Capacitor's "desktop: not covered (S8)" is not what S8 says; absence is not a sourced hard constraint.
m1: S18's "not yet gated" for WebSockets is 18 months old, its 2025-09-29 update unreported. m2: the Android allowlist needs a WebView feature check. m3: quinn has no OS watching and no iOS CI.
Fixtures and limits: documents only, nothing built or run; quotes checked by string match after whitespace and quote-mark normalisation; repo read at `af59be27a`.
APP-SHELL-OPTIONS-FIX and APP-SHELL-OPTIONS-FIX-REVIEW appended to the queue file.
In plain words: the study's sources are real and quoted exactly, and its recommendation (Tauri with a local relay) survives; it under-counts the relay's work (it must also serve the page's own requests and needs a server flag on), skips one Apple rule on updating page code, and adds one broken path; a short fix row closes all of it.
Owner: nothing new; the study's own two decisions stand.
