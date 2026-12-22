state: started
started: 2026-12-22 01:42 UTC
heartbeat: 2026-12-22 01:45 UTC
by: sGr2EmxM
outputs: (none yet)

## Plan

Decides: whether RELAY-HOP-COST's result (the relay ties on four cells) stands and PR 611 is ready to merge, or which fix rows it needs.
Checks, simplest first, each by §Reviews:
1. Protocol pushed before the first counted row: compare the commit of the pre-registered page (fc9ea8a30) with the commits that add rows, and the page's text then against the rule applied.
2. Rows are what the page says: cells, rounds, interleaving and seed, arms, metrics, in rows.jsonl and the link logs.
3. Recompute: run summarize.py and an independent recomputation (my own script from the jsonl) of medians, ratios and 95 % intervals; compare with the page.
4. Claims inside fixtures: 200 Mbit 1 % VOID, phone CPU, first-frame, CPU per MB.
5. Arms at their best: the relay (copy path, buffers, flush) and the product arm (same downloader, same server); look for a handicap either way.
6. Code: nothing outside lab/ and docs changed; the simpler form; comment budget; gate where runnable.
Ends: "ready to merge: branch, commit" or fix rows appended to the queue file.

## Resume

2026-12-22 01:45 UTC: 02:05 UTC: protocol-first, rows, recompute all checked (agree); B1 found (first frame: wt arm lacks the product's opening ask); CI gate red at 269a3f1e5, reading why; next: findings.md, fix rows
2026-12-22 01:42 UTC: claimed. Next: the brief.

## Result
