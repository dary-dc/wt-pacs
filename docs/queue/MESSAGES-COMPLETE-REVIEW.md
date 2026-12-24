state: done
started: 2026-12-24 03:34 UTC
heartbeat: 2026-12-24 03:38 UTC
by: GEg4sqKQ
outputs: docs/queue/MESSAGES-COMPLETE-REVIEW/findings.md on claude/work-ledger 57d6cfb08; fix rows 10a94021f; PR 763 not merged

## Plan

Decided: whether `docs/design/protocol.md` at `claude/ideal-protocol` `e15fb2378` (PR 763) does what MESSAGES-COMPLETE's
brief asks, and says only what the code at `claude/release-v0` `8d8f81d40` and the cited evidence support.
Checked, simplest first: (1) the brief's five items each present; (2) §0's message tables against the code (server
`fod`/planner/`server.rs`, client `frame-session.ts`/`downloader.js`): every message, sender, bytes, answer, close codes;
(3) §7's "no memory today" claim read in `planner.rs`; the two measured ratios (1.24-1.29x, 1.050x; fixes 1.00x, 1.002x)
traced to their evidence files; the five ways to lose a frame judged; (4) §8's derived 1.05x/1.00x recomputed;
(5) §10's one-downloader claim against PR 771; (6) labels theory/derived/measured, fixtures named, no private names;
(7) gate's docs steps on the branch. Output: `docs/queue/MESSAGES-COMPLETE-REVIEW/findings.md` here; not merged.

## Resume

2026-12-24 03:38 UTC: findings pushed (B1: PR 774 already in 8d8f81d40, page calls it today's; M1; m1-m3); next: append MESSAGES-COMPLETE-FIX and its review, then done
2026-12-24 03:34 UTC: claimed. Next: the brief.

## Result

Done: blind review of `docs/design/protocol.md` at `claude/ideal-protocol` `e15fb2378` (PR 763) against the brief and `claude/release-v0` `8d8f81d40`; not merged. Findings: `docs/queue/MESSAGES-COMPLETE-REVIEW/findings.md`.
Read and holding: the brief's five items and the one-screen summary are on the page; every message, sender, answer and close code in §0 matches the code; every byte count recomputed (36-85 B) matches; "today's server keeps no memory" holds (`Fill::served` is a lab lever, `link.rs` `written` test-only); 1.24-1.29, 1.00 (PR 667), 1.050/1.002 (PR 774) and E's "nothing twice" (PR 771) traced to their sources with their fixtures; C withdrawn in place.
B1 (blocker): PR 774's fix is already in `8d8f81d40` (`f28f488eb`, an ancestor), yet the summary's "today" column, §7 and the owner's plain words give the opening's 1.050 × as today's and both fixes as "on its own branch"; today's opening is 1.002 (measured), and one fix (PR 667) is left to merge.
M1: the recommendation is labelled "no memory" but the summary and §9 keep a bit a frame for the report, the middle column.
m1-m3 (the native `fill`, not `next`; D vs D-1 at a jump; `cache.js` evicts nothing) for the gathering row. Aside: `check_links.py` has 3 unresolved on `claude/release-v0` itself, not this page's.
Appended: MESSAGES-COMPLETE-FIX and MESSAGES-COMPLETE-FIX-REVIEW (docs only, on `claude/ideal-protocol`). The line doc is left to the fix row (this review pushes no branch).
Fixtures and limits: a reading of code and others' pages only; nothing built, run or measured here but the link and line-doc steps.
In plain words: the page's reasoning holds and its recommendation stands: the server keeps no memory that could leave an image out. But it tells the team one of the two waste causes is still live when its fix already shipped in the release it read, and it calls its choice "no memory" while keeping a small per-image tally for the reports. Both are sentence fixes; the fix row makes them.
For the coordinator: WANT-MESSAGE-TRIAL needs only this review; whether it should wait for the fix, or run at all now C is withdrawn, is yours.
