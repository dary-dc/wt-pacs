state: done
started: 2026-12-27 16:59 UTC
heartbeat: 2026-12-27 17:04 UTC
by: Cm3N9GeA
outputs: claude/work-ledger: docs/queue/ROUTE-A-PHONE-COST-REVIEW/findings.md; fix rows at 865c56c0d3; no PR

## Plan

Text and recomputation only; nothing run on a phone or the lab host. (1) Recompute every median, range and paired ratio of
`PHONE-ROUTE-A-COST-2026-12-27.md` and the evidence page's results from `rows.jsonl` and `visits.tar.gz`, by a script of this
row's, not the sitting's `summary.py`. (2) Order: `1458f17e7` committed and pushed before the first counted visit (15:32 UTC), and
the decision table and bounds unchanged from `f5e9c9d84` (`git diff`). (3) Each visit's arm proved by the server's log in the
visit files. (4) The dialog: route A's visits after Compose against its others, by round. (5) The sampled peak: the reading times
against each visit's fill, whether a 2.2 s sampling can carry a 1.5 / 2.5 bound. Findings in `docs/queue/ROUTE-A-PHONE-COST-REVIEW/findings.md`;
ends "ready to merge: branch, commit" or fix rows appended with their reviews.

## Resume

2026-12-27 17:03 UTC: 17:25 UTC: findings pushed (B1, m1, m2). Next: append ROUTE-A-PHONE-COST-FIX and its review to the queue file, JOINED's needs, then done.
2026-12-27 16:59 UTC: claimed. Next: the brief.

## Result

Blind review of `claude/page-whole-phone-results` at `67de9fc777` and the S23 record (`PHONE-ROUTE-A-COST-2026-12-27.md` at `d10fc6d1da`); findings in `docs/queue/ROUTE-A-PHONE-COST-REVIEW/findings.md`.
Holds: protocol `1458f17e7d` on GitHub 15:12 UTC, first counted visit 15:32; bounds and decision table unchanged from `f5e9c9d84`; every median, range and ratio recomputed by this row's own scripts; each arm proved by `server.out` (28 sessions, one per visit, `wt-pacs/1` for (a)/(d), `h3` for (b)/(c), no WebSocket), the relay's log and listener; 28 of 28 exact; the dialog changed nothing visible (route A after Compose against its other rounds: peak 756 against 749 MiB, processor 7.85 against 7.75 s).
B1 (on the record's words, not the decision): the peak is a post-fill transient about 100–127 MiB high, read once; (b)'s round 1 missed it (peak − after 22 MiB), so the 121 MiB and the "(a) − (b) under 20 MB" reading are the sampler's. Fix row ROUTE-A-PHONE-COST-FIX and its review appended; ROUTE-A-PHONE-COST-JOINED now waits on them.
The brief's question: the 2.2 s sampled peak carries both bounds by a derived margin ((a) would need 474–576 MiB unread over Chrome, 633–684 MiB over Compose); it does not carry (a) − (b) at peak or the 0.9 edge. Fixtures: one S23, one series, close Wi-Fi, cold visits.
ready to merge: no — B1 first. The branch itself has no blocker. No line doc changed: this row has no output branch of its own.

In plain words, for the owner: the phone run is sound and route A passes its cost tests on this phone with a wide margin. One sentence in the record over-reads the memory gap between our network code and the web view's own; the memory reader is too slow to see a gap that small, so that sentence is being corrected before the joined page uses it.
