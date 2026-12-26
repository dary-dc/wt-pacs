state: done
started: 2026-12-26 10:39 UTC
heartbeat: 2026-12-26 10:43 UTC
by: 7mUX4Lss
outputs: docs/queue/SITTING-B1-READING-REVIEW/ on claude/work-ledger, 85dd95dc4; no PR

## Plan

Blind review (§Reviews) of `docs/queue/SITTING-B1-READING/page.md` at 3ac5a8530; nothing run on a phone, no product change.
1. Rows: the page's sources are the committed rows it names; check every row file and field it cites exists and means what it says.
2. Recompute: an independent reader (not importing read.py's arithmetic beyond the driver's parsing) for the recovery medians and ranges
   (first rise, next rise, nearby and on demand), `D_os` from both lines, the page-heard and to-next-frame splits; diff against read.txt.
3. Advocates: one for the first rise (56 ms) and one for the next rise (1.55 s), each the strongest case from the code and rows; then whether the choice holds.
4. Sources: the AOSP quote for `UNREACHABLE_NET_ID = 52` checked verbatim at the cited revision; fixtures and claims kept inside them.
5. The fix row SILENT-SESSION-AT-A-MOVE: does the 1-of-24 claim stand in the rows.
Output: `docs/queue/SITTING-B1-READING-REVIEW/findings.md` and its script on the ledger; ends "no blocker" or the fix rows appended.

## Resume

2026-12-26 10:42 UTC: 2026-12-26 10:42 UTC: findings and recompute pushed (no blocker, m1-m4); next: line doc, then ledger.py done
2026-12-26 10:39 UTC: claimed. Next: the brief.

## Result

Done, blind, nothing run on a phone: `docs/queue/SITTING-B1-READING-REVIEW/findings.md`, with `recompute.py` and its output on the ledger. No blocker; nothing to merge (the reading is a ledger page); SILENT-SESSION-AT-A-MOVE may go on.
Rerun: `read.py` and `notice.py` against the driver at 0863c6284 give the committed outputs byte for byte. An independent reader (it shares only the driver's `void`) recomputes every median and range the page gives: next rise 1552 ms (863–3662) nearby, 1560 (1016–2782) on demand; `D_os` 0.018 s (0.011–0.049), 0.152 s from "to 52", 3 of 28 over 0.197 s; the AOSP quotes are verbatim at 2519a7873, the file hashes as cited.
Advocates: the first rise (56 ms) times the old path's end (its poll returned −11 ms, −61 to 26, from the loss's middle), so it is not a recovery; the next rise holds. A supporting fact the page leaves out: no `carrier` break in any of the 28 opens, so no WebSocket fallback.
Minors (wording only, no fix row): m1 the 56 ms is measured from the earliest address removal, not the middle, and `read.py` does not print it; m2 "0.59–2.50 s" should be 0.59–2.86; m3 the k split is 2/13/7/2 on the host clock, one open on the edge within error; m4 onLost is 11 ms before "to 52", not 12.
Fixtures: one phone, Chrome Beta 161, one series of 464 kB frames, Wi-Fi to LTE, one evening, 24 valid opens.
No line doc changed: no output branch.
For the owner: the reading's numbers all reproduce and its choice of the 1.5 s recovery stands; four small wording slips, none changes the conclusion.
