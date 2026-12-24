# SAFARI-MIGRATION-OFFICIAL-REVIEW: findings (2026-12-24)

Reviewed: PR 843, `claude/safari-migration-official` `1c6f971c0` (3 commits over `claude/release-v0`), against the brief and the
row's plan. Blind: this session wrote none of it. Every fetch below on 2026-12-24 23:20–23:50 UTC.

## Quotes refetched (all verbatim, all found)

| source | fetched | result |
| --- | --- | --- |
| WWDC21 10094 transcript | developer.apple.com/videos/play/wwdc2021/10094/ | the connection-migration sentence found verbatim; "Safari" occurs only in the site menu ("Safari & Web"), "WebKit" not at all: §6's "neither in the transcript" holds |
| WWDC22 10078 transcript | …/wwdc2022/10078/ | all four quotes found verbatim; Safari once in the transcript (the HTTP/3 speed line) besides the menu |
| WWDC25 250 transcript | …/wwdc2025/250/ | both quotes verbatim; "migrat" absent; Safari only in the menu |
| tech talk 111378 | …/tech-talks/111378/ | the quote verbatim; no date on the page but the copyright line; no opt-in word near it |
| `NWParameters.MultipathServiceType` | the page's JSON (`/tutorials/data/documentation/network/nwparameters/multipathservicetype-swift.enum.json`) | `disabled` "Disable multipath." and `handover` "Enable multipath, but only use other interfaces when the primary interface is lost." verbatim; no "QUIC", "default" or "browser" on it |
| Safari 26.4 release notes | the notes' JSON | "Added support for WebTransport.  (165721145)" (two spaces, as quoted) and "… improved `WebTransport` stream handling. (165474756)" verbatim |
| Safari 26.5, 26.6, 27, 27.1–27.4 beta notes | the notes' JSON | no `WebTransport`, `HTTP/3`, `migrat`, `multipath`, `handover`; 27's one "quic" is "quickly"; 27.4 beta released 2026-12-15 as §6 says; eight pages 26.4–27.4 holds |
| webkit.org/blog/17862 | the post | WebTransport section, no migration; the post's one "migrat" is WebRTC audio captures ("dynamically migrates existing audio captures"), unrelated |
| bugs.webkit.org 300124 | the bug | title verbatim, reported 2025-10-03, RESOLVED |
| WebKit `NetworkTransportSessionCocoa.mm` (`main`, raw) | the file | no `multipath` anywhere; `nw_connection_group_state_waiting` returns with "// We will get another callback with another state change." (line 331), `failed` ends the session: the question's two readings hold |

## Findings

**B1. A lead to an Apple answer, outside the forum tag searched, is not in §6, and the verdict is worded wider than its
search.** A web search on 2026-12-24 returns three Apple Developer Forums threads (794613, 795547, 795553) on WKWebView
against `NSURLSession` with the multipath entitlement: developers report that `NSURLSession` with
`NSURLSessionMultipathServiceTypeInteractive` falls back to cellular on a Wi-Fi with no Internet while WKWebView does not, and one
thread carries a bare "No." to whether any WKWebView setting enables the switch; the search result does not show who wrote it.
If an Apple engineer wrote it, it is the nearest thing to a vendor sentence the row sought (WebKit's engine, though WKWebView
and not Safari, and a no-Internet Wi-Fi, not a lost one). §6 searched only the forum's QUIC tag; these threads are outside it.
They answer this container with a verification page (and HTTP 429 to the fetch tool): not read here. design.md's new clause
("no vendor document says it either way, searched 2026-12-24") and the plain-prose "There is none" claim more than was read.
Fix: SAFARI-MIGRATION-OFFICIAL-FIX.

**m1.** The line doc's T8 studies became bare backticked names in a folder link: 6 fewer links checked (5 338 → 5 332 on
the scratch merge) and not clickable; the file is at 12 213 of 12 288 bytes. A size cut that costs the reader the links.
**m2.** No CI runs on this branch: `gate.yml` triggers on pushes to `claude/release-*` and PRs into `main` and a few others, not
`claude/safari-migration-official` nor a PR into `claude/release-v0`. "CI's run to be read by the review" has none to read.
The docs steps ran here on a scratch merge onto `claude/release-v0` (`aee61be90`): comment budget ok; line docs within
12 288 bytes; links 3 unresolved, the same 3 as on `claude/release-v0` itself (missing files, not "personal paths"). The diff
touches three docs files only, so no other gate step can change.
**m3.** WebKit bug 247943 (WebSocket's `onclose` not fired when Wi-Fi or cellular is turned off) carries Apple-side comments
(2023-04-11: "The cause of this bug is outside of WebKit", then "fixed in rdar://103927601 and shipped in macOS 13.3.1 and iOS
16.4.1", disputed by the reporter on 16.4.1): the vendor's word on a lost network for WebSocket, which bears on the fallback (T6),
not on migration. Worth a line in §6's table.
**m4.** The brief asks for WWDC transcripts since 2020; §6's table names 2021, 2022 and 2025 and a tech talk, not which 2020,
2023 or 2024 sessions were read or that none was relevant.

Verdict: the quotes are right and the reading stands; one blocker (B1), so not ready to merge.
