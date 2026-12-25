# SAFARI-MIGRATION-OFFICIAL-FIX-REVIEW: findings (2026-12-25)

Reviewed: PR 843, `claude/safari-migration-official` `eb3f4f83a` (the fix, one commit over `1c6f971c0`), against
`docs/queue/SAFARI-MIGRATION-OFFICIAL-REVIEW/findings.md` and the fix row's plan. Blind: this session wrote none of the
section, its review or its fix. Every fetch below on 2026-12-25 00:10–00:30 UTC.

## Quotes refetched

| source | fetched by | result |
| --- | --- | --- |
| WWDC20 10111 transcript | curl, the page's HTML, text grepped | title and both quotes verbatim; "migrat" and "WebKit" absent. "Safari" also occurs once more, in an HTTP/2 usage figure ("If we look at the HTTP usage in Safari, we see that 79% of requests in the past month are using HTTP/2"): §6's "Safari only for HTTP/3 as an experiment" is narrower than the transcript (m3) |
| bugs.webkit.org 247943 | curl, the page's HTML, text grepped | title verbatim; reported 2022-11-15; comment 12 (2023-04-11) "The cause of this bug is outside of WebKit", the next "Actually, the bug was fixed in rdar://103927601 and shipped in macOS 13.3.1 and iOS 16.4.1.", comment 14 (2023-04-13) "by my testing it is not fixed"; comment 22 (2024-05-17) "Marking this as RESOLVED CONFIGURATION CHANGED": all as §6 has them |
| Apple forum thread 712896 | the fetch tool (curl gets the verification page) | "Aug '22"; both DTS Engineer, Apple quotes verbatim: "`WKWebView` has no way to force it to run over a specific interface." and "…APIs that rely on the default route, like `WKWebView`, start failing." (read through the tool's summarising model, as the fix said) |
| Apple forum threads 794613, 795547, 795553 | curl, then the fetch tool, once each | curl: "Security Verification" page (same bytes as for 712896); the fetch tool: HTTP 429. Unread, as §6 says |

## B1 and the minors

* **B1 closed.** The threads are in §6's table as "found by search, not read", with what the search showed; §6's
  answer ("In what could be read, no …"), the Fixtures and limits line, design.md's clause ("no vendor document read
  says it either way, searched 2026-12-24, three forum threads unread") and the plain prose ("We found none in what
  we could read", the correction marked in place) are scoped to what was read. Two sentences of the same file are not
  (m1), a wording only.
* **m1 (the review's) closed.** T8's eight studies are links again, each resolves; `docs/lines/transport.md` 12 283 of
  12 288 bytes; the other changes there are link labels and two shortened clauses, meaning unchanged.
* **m3 closed.** Bug 247943 is a row of §6, scoped to WebSocket and T6, quotes verbatim.
* **m4 closed.** WWDC20 10111 read; 2023 and 2024 named as searched, their session lists "not read in full".
* **Nothing else changed:** the fix touches the evidence file, design.md's one clause and the line doc only. PR 843 is
  a draft into `claude/release-v0` at `eb3f4f83a`, its body updated.

Scratch merge of `eb3f4f83a` onto `claude/release-v0` (`--no-ff`): comment budget ok; line docs within 12 288 bytes;
links 3 unresolved (5 339 links), the same 3 as on `claude/release-v0` alone (5 338 links). No CI runs on this branch (m2).

## New minors (none blocks; for the row that gathers minors)

**m1.** Two "none" sentences are still unscoped: §The chain's L2 ("no vendor sentence says it (§6)") and §6's
"*WebTransport in Safari.* No vendor sentence at all." Fix: "none in what was read (§6)" and "No vendor sentence in what
was read".
**m2.** A web search on 2026-12-25 (twice) shows more of thread 795547 than §6 records: its summary names a **DTS
engineer** reply, "The fundamental issue here is your Wi-Fi network" (an accessory's Wi-Fi claiming Internet it lacks, so
iOS moves the default route), adding that Multipath TCP is an app's opt-in. Search summaries, not read; if the page says so,
it is an Apple word that WKWebView does not take an app's multipath opt-in, on a no-Internet Wi-Fi, not a lost one. Fix:
§6's row adds "a 2026-12-25 search shows a DTS engineer's reply in 795547 (unread)", and the owner's line asks whose that
reply is as well as the "No.".
**m3.** WWDC20 10111's row: "Safari only for HTTP/3 as an experiment" → "Safari for HTTP/3 as an experiment and an HTTP/2
usage figure".

Verdict: no blocker. **Ready to merge: `claude/safari-migration-official`, `eb3f4f83a`.**
