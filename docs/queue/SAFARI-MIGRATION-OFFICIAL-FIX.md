state: done
started: 2026-12-24 23:57 UTC
heartbeat: 2026-12-25 00:01 UTC
by: vDE5akTp
outputs: claude/safari-migration-official, eb3f4f83a, PR 843

## Resume

2026-12-25 00:00 UTC: 2026-12-25 00:00 UTC: §6 fixed and pushed (eb3f4f83a): threads 794613/795547/795553 429 to the fetch tool, unread, scoped; 712896 read (DTS 2022); WWDC20 10111, 2023/24 search, bug 247943 added; line doc links back at 12283 B. Next: scratch merge onto release-v0, budget, size, links; PR 843 body; result.
2026-12-24 23:57 UTC: claimed. Next: the brief.

## Result

Done: PR 843 (`claude/safari-migration-official` `eb3f4f83a`, draft into `claude/release-v0`) fixed by the review's B1, m1, m3, m4; §6 corrected in place.
B1: forum threads 794613, 795547, 795553 tried once by the fetch tool 2026-12-24: HTTP 429, unread; in §6's table as "found by search, not read", with what the search showed (a bare "No." in 795547, author not shown). §6's answer, design.md's clause and the plain prose scoped to "none in what could be read"; "There is none" marked corrected.
Read and added (source, verbatim): thread 712896 (Aug 2022, Apple DTS): "`WKWebView` has no way to force it to run over a specific interface." and "APIs that rely on the default route, like `WKWebView`, start failing": WebKit's engine follows the default route; nothing on migration.
m4: WWDC20 10111 read (multipath an app's opt-in; Safari only for experimental HTTP/3; no "migration"); a web search found no 2023 or 2024 session on QUIC, HTTP/3 or migration (session lists not read in full).
m3: bug 247943 a row of §6 (WebSocket, T6), quoted. m1: the T8 study links back; line doc 12 283 of 12 288 bytes by shorter link labels. m2: nothing (no CI on this branch).
Checked: scratch merge onto `claude/release-v0`: comment budget ok, line docs within size, links 3 unresolved (the base's own). Limits: a search, not a run; three threads unread; the fetch tool reads through a summarising model, so the review refetches the new quotes.
For the owner, in plain words: we still found no official sentence on whether Safari keeps a connection across a network change, and now say "none in what we could read" rather than "none". Three Apple forum threads about an app's web view not switching networks block automated readers; one has a bare "No.". An Apple engineer's 2022 answer we could read says only that the web view follows the phone's main network and cannot be pinned to one.
Owner decision: optionally open Apple forum thread 795547 in a browser and say whether its "No." carries an Apple badge.
