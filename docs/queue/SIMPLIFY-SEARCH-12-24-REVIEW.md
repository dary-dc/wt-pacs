state: done
started: 2026-12-24 04:03 UTC
heartbeat: 2026-12-24 04:08 UTC
by: Jz7fcvda
outputs: findings docs/queue/SIMPLIFY-SEARCH-12-24-REVIEW/findings.md on claude/work-ledger e3f9f7e79; PR 794 not merged; fix rows appended

## Plan
Decides: whether `docs/proposals/next-simplifications.md` (PR 794, `f065a7d01`) is right enough to act on. A page, nothing built: no merge (the row's line).
1. Every code citation in the page read at `a4172890d` (file:line exists, says what the page says).
2. Each of the five designs: is it the simplest form, does it remove what it says, would its test fail today, what it costs a reader.
3. The ranking (run-time parts first, lines, risk): recheck the order; derived numbers (cine log MB/h) recomputed.
4. The "cited to decisions" list: each pointer exists and says that.
5. The appended fix row CINE-LOG-ON-ASK: matches §3 item 2, simplest form, no flag.
6. Nothing outside the brief changed (diff is the page and release.md); line-doc size on the merged tree.
Findings to docs/queue/SIMPLIFY-SEARCH-12-24-REVIEW/findings.md; blockers append a fix row and its review.

## Resume

2026-12-24 04:07 UTC: 04:30 UTC: every citation of the page read at a4172890d; B1 (item 3 self-inconsistent: lab overlay needs nginx's exact locations it removes; check_equivalence.sh, server_start_test.sh, README omitted), m1-m7. Next: findings.md, fix rows appended, done.
2026-12-24 04:03 UTC: claimed. Next: the brief.

## Result

Blind review of `docs/proposals/next-simplifications.md` (`claude/simplify-search-1224` `f065a7d01`, draft PR 794), read against `a4172890d`; not merged (the row's line). Findings: `docs/queue/SIMPLIFY-SEARCH-12-24-REVIEW/findings.md`.
Every file:line and decision the page cites reads as it says; item 2's 6.5–10.8 MB an hour recomputed (derived, theory per entry); only the page and `release.md` changed, clean onto both targets.
B1: item 3 (one server for a pair) cannot be built as designed — it moves the `exact` service to a lab overlay but removes nginx's `/wt/<exact>/dev-transport.json` location the page needs to reach a second server (`viewer.js:368`, `wt-pacs.conf.template:94-95`), and omits `check_equivalence.sh`, `server_start_test.sh`, README §An optimal-quality series, BY-HAND, NEW-MACHINE, `compose_test.py`.
Minors m1–m7: census D1 already fixed (`8a28be141`); `boot` rides one frame, not each; item 1's unlisted readers; item 4's `refused` does not split (refused = retry, quarantined = final); item 5's test passes today; an unresolved path (`check_links.py` 4 against 3); CINE-LOG-ON-ASK's "cine intent" does not exist (the ask must ride `play`).
Items 1, 2, 5 ready to build; item 4 waits on the owner's receipt words. Appended: SIMPLIFY-SEARCH-12-24-FIX (+review), LAB-STAMPS-OUT (+review), TLS-READ-ONCE (+review). Line doc not touched: the only branch is the reviewed row's own; its fix updates it.
For the owner, in plain words: the page's facts are right and four of its five ideas can be built as written; the one-server-for-the-pair idea would break the lab's lossless pair and the deployment check, so a rewrite with two whole choices is queued, with the builds of two of the others. No new decision for you beyond the receipt's file and words, already listed.
