state: done
started: 2026-12-22 16:23 UTC
heartbeat: 2026-12-22 16:30 UTC
by: TCPmNVYs
outputs: docs/queue/WASTE-DECODE-REVIEW/findings.md; rows FILL-STOPS-SHORT(-REVIEW) appended; ready to merge claude/waste-decode c1991bcc0

## Plan

Decided: whether WASTE-DECODE's page and counts hold, blind (§Reviews, measurement): ready, or fix rows.
1. Page before rows: the theory commit 181b3ea3e precedes the first rows commit (git log on claude/waste-decode and the ledger).
2. Rows are what the page says: fixtures, arms, rounds, seed, counters read from rows.jsonl / rows-indexed.jsonl.
3. Recompute the page's table from the raw rows independently (own script, not summary.py), compare every cell.
4. Claim inside fixtures: SwiftShader/headless/loopback, two DBT volumes; no time quoted as a phone's.
5. Each waste ratio > 1.2 checked against the code (client/paint/paint-worker.js, client/decode pool) at release-v0's tip; the fix rows' evidence lines checked against the page.
6. Counter check (mutation row) read; rerun the harness only if the container can (else named).
Output: docs/queue/WASTE-DECODE-REVIEW/findings.md on the ledger; ends "ready to merge: branch, commit" or fix rows.

## Resume

2026-12-22 16:28 UTC: 16:50 rows recomputed independently (all cells match), page before rows checked, code read; found: dbts_b1's harness waits read a stale progress and its fill read short at the counters (4 of 6). Next: findings.md, append FILL-STOPS-SHORT + review rows, done.
2026-12-22 16:23 UTC: claimed. Next: the brief.

## Result

Done, no blocker: ready to merge `claude/waste-decode`, `c1991bcc0` (not merged by this row). Findings: `docs/queue/WASTE-DECODE-REVIEW/findings.md`.
Checked: the page's theory (15:35) before the first counted row (15:52); every table cell recomputed from the raw rows by the reviewer's own script, all equal; one xxh3 copy and one coded copy a decode confirmed by call counts (250 and 1 041 sets a decode); the counter check's doubling; the table and textures rebuilt each switch and the idle decoders read in the code at `822bfd511`. PAINT-REUSE-FIX and IDLE-DECODERS-FIX may start.
F1 (new, read from the rows, not reproduced): on `dbts_b1` the fill ends 4 (5) frames short of its 15-frame window after the scroll back in 4 of 6 runs, nothing decoded for its last 4.3–4.7 s though the frames are cached. Row FILL-STOPS-SHORT and its review appended.
M1: the harness's waits read the last progress event, stale after a jump, so `dbts_b1`'s counts were read before its fill ended (one round got no fill at all); its decodes are lower bounds. The page corrected in place (dated); a note added to IDLE-DECODERS-FIX's brief; the waits are FILL-STOPS-SHORT's first step.
m1–m4: predictions not marked hit or miss; the decodes ratio is ÷N, not ÷ its stated floor; copies by `slice` go uncounted; coded bytes in the rows are transferred-buffer lengths.
Fixtures and limits: WASTE-DECODE's (dbts_a1, dbts_b1 exact HTJ2K, dbts_a1's AV1 views; headless Chromium, SwiftShader, loopback, one 4-core container); nothing re-run here. No line doc changed: this row owns no branch.
In plain words: the decode count is right and its two wastes are real. The larger study was measured a little early, and that exposed what looks like the viewer stopping a few slices short after the reader scrolls back; a new row checks it on the real viewer and fixes it if so.
