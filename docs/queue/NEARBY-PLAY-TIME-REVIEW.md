state: done
started: 2026-12-24 05:29 UTC
heartbeat: 2026-12-24 05:33 UTC
by: v9BkxvLx
outputs: claude/work-ledger 34d4a4283 findings; PR 809 reviewed at 9763f5f2f, not merged

## Plan

Blind review of PR 809 (`claude/nearby-play-time` 9763f5f2f) against NEARBY-PLAY-TIME's brief and plan; this session wrote none of it. Not merged.
1. Pre-registration: the protocol at 5de9c9e34 predates every counted row; diff its section to the tip (nothing moved after data but what is disclosed).
2. Recompute: run summary.py on rows.jsonl, compare every table cell and the Result's numbers.
3. Verdict against the protocol as written: outcomes A/B/C and P1-P3, each refutation clause applied literally; the summary change at 3af24714e (mid-campaign) read against outcome C.
4. Claims vs evidence: attributions (release late steps to the G 8 queue, G 1 included), the plain-words paragraph, scope and fixtures.
5. Harness: tap.js touches nothing on the product path; run.mjs measures what the page says; comment budget.
Findings in docs/queue/NEARBY-PLAY-TIME-REVIEW/findings.md; blockers append -FIX and -FIX-REVIEW rows.

## Resume

2026-12-24 05:31 UTC: 05:50 reviewing PR 809 at 9763f5f2f: protocol unchanged since 5de9c9e34, table recomputed exact; B1 (P3 'holds' after post-hoc redefinition at 3af24714e, run 3 of the first 17), B2 (release G1 1-core 200 ms skips/162 ms step attributed to the G8 queue; downloader identical at G1). Next: budget, findings.md, fix rows.
2026-12-24 05:29 UTC: claimed. Next: the brief.

## Result

Done 2026-12-24: PR 809 (`claude/nearby-play-time` `9763f5f2f`) not ready; findings `docs/queue/NEARBY-PLAY-TIME-REVIEW/findings.md`. Not merged.
Holds: the protocol at `5de9c9e34` predates every counted row and is unchanged at the tip; `summary.py` on the 64 rows reproduces every table cell (derived); the tap changes nothing on the product's path; on four cores P1 holds (32 runs, nothing late).
B1: "P3 holds" is false as P3 was written. Run 3 (release, G 8, 100 ms, 1 core) handed 2 frames to a decoder after the reader had passed them. The exception (their group still ahead) was added at `3af24714e`, after that run was pushed.
B2: the release's late play at G 1, 1 core, 200 ms (decode at twice the play; 4 skipped ticks in 2 runs, steps up to 162 ms) is put down to the G 8 queue and PR 799. The downloader is identical at G 1, the hand-over there is 0, and the view worker's clock fired 241-276 ms apart around each skip (derived). design.md's new line ("no tick or step was late, release or fix") goes against the page's own table. 2 of 4 runs against 0 of 4 shows no difference either way.
M1: the order owed groups are asked (in the brief) is logged but never read, and no check shows the owner's state was reproduced. M2: the plain-words section states the owner's cause as fact. m1 to m3 are minors.
Appended NEARBY-PLAY-TIME-FIX and its review (work-ledger). No line doc changed: the output branch is not this row's.
Fixtures: one public series (dbts_b1), one 4-core container, software decode, loopback; one core stands in for a slow machine. No phone, no reader's wait.
In plain words for the owner: the conclusion that your play fell behind because decoding was too slow still looks likely. But the page claims more than its runs show. One of its predictions was reworded after the data came in, and one small slowdown on the release is blamed on a cause that cannot apply at that setting. The fix row corrects the text and reruns that one setting.
