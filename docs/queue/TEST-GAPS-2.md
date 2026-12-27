state: done
started: 2026-12-27 00:28 UTC
heartbeat: 2026-12-27 01:43 UTC
by: BEpFhoBg
outputs: claude/test-gaps-2 41966600f, draft PR 1046; page docs/queue/TEST-GAPS-2/page.md

## Resume

2026-12-27 01:34 UTC: 7 tests pushed on claude/test-gaps-2, each failing on its mutant; stage 2 redone at f85ee6319 (runner fault: old mtimes left stale cargo builds); next: 20x under load, page results, line doc, PR
2026-12-27 01:21 UTC: tests pushed on claude/test-gaps-2 for I03 I07 S07 S19 C07 C11; next: C22 check, 20x load runs, page results, line doc, PR
2026-12-27 01:18 UTC: stage 1 done (11 survivors of 52), stage 2 server done; tests for I03 I07 S07 S19 pushed; next C07 C11 tests, then the 20x load runs, page results
2026-12-27 01:05 UTC: stage 1 at 42/52 in /tmp/wt-ledger rows.tsv; resumable: python3 docs/queue/TEST-GAPS-2/mutate.py /tmp/wt-tg2
2026-12-27 00:55 UTC: stage 1 at 27/52 in /tmp/wt-ledger rows.tsv; resumable: python3 docs/queue/TEST-GAPS-2/mutate.py /tmp/wt-tg2
2026-12-27 00:45 UTC: stage 1 running in /tmp/wt-ledger (rows.tsv, resumable: python3 docs/queue/TEST-GAPS-2/mutate.py /tmp/wt-tg2)
2026-12-27 00:33 UTC: page and 52 mutants pushed (ledger c9000bb3e); stage 1 running: python3 docs/queue/TEST-GAPS-2/mutate.py /tmp/wt-tg2 from /tmp/wt-ledger (resumes from rows.tsv)
2026-12-27 00:29 UTC: 00:35 branch claude/test-gaps-2 pushed at f85ee6319 (release-gather-13); drafting ~52 mutants; next: page.md + mutate.py on ledger docs/queue/TEST-GAPS-2/, pushed before the first counted run
2026-12-27 00:28 UTC: claimed. Next: the brief.

## Result

Done 12-27: 52 mutants on the lines added since 12-22 (client, server, ingest, common); 41 killed by their suites, 1 more (S06) by native-client; 10 survive what runs here. Page: docs/queue/TEST-GAPS-2/page.md; rows pushed before the first counted run (ledger c9000bb3e).
Seven tests on claude/test-gaps-2 41966600f8, draft PR 1046 into claude/release-v0, tests only; each fails on its mutant and passes 20/20 under four busy cores.
Worst gaps, now tested: an addition carrying a frame attribute the series lacks is merged (I07, shown Stored); a frame of a new height uploaded into the old texture (C07); an exact ask with no session failed as refused, so lossless is withheld for the visit (C11).
Smaller, tested: the first exact entry ends the fill (S07); two exam groups pass the package check, caught later by the DB read-back (I03); kept reports never count toward the day's cap (S19); telemetry sorts as text (C24).
Untested: the viewer's pagehide close and pageshow reload (C14, C15), reached by no gate step (theory, by reading); a refused pair's label (C22), held by the browser failure-check (theory). A browser test of the first two is owed: the review appends it if it agrees.
Runner fault found and rerun: files put back with their old time left stale cargo builds; the first stage 2 rows are kept apart.
Fixtures: 4-core container; no browser contract or viewer checks (no WASM build), no GPU, phone or lab host.
Gate: --quick stops at its WASM prerequisite; node, TS, telemetry, series-server (211), pacs-receiver (55), comment budget green; line doc within size on the merged tree; CI did not run.
For the owner: we broke the new code 52 times; the tests caught 42. Of the rest, three a reader could feel (a mis-coded addition merged, a cut picture, lossless given up after an outage) now have tests. Two phone-relevant lines (page restore, page leave) need a browser test. No decision asked.
