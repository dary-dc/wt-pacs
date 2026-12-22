state: done
started: 2026-12-22 17:24 UTC
heartbeat: 2026-12-22 18:04 UTC
by: HEcirUmL
outputs: claude/fill-stops-short 819aec0d5, PR 652 (draft, into claude/release-v0); page docs/queue/FILL-STOPS-SHORT/page.md

## Resume

2026-12-22 17:58 UTC: rows pushed d5e87304b: fix 6/6 full at 5 s, parent 5/6 short. Next: page results, evidence §11.16 dated section, line doc, gate, draft PR.
2026-12-22 17:46 UTC: counted: 6/6 rounds of today's code short (9-11 of 15) at 30 s (rows 3c77dbb6b). Fix 50eb37444 (downloader serveKept owed() skips frames awaiting their ack; test S1b fails on parent, mutant killed). Interleaved parent/fix 6+6 running (seed 20261225, /tmp/claude-0/ab.sh) into lab/waste-decode/rows-fill-fix.jsonl. Next: results on page, evidence doc, gate, draft PR into claude/release-v0.
2026-12-22 17:41 UTC: page pushed 8d22d7e72/80a6024a0 (ledger); counted 6 rounds of today's code running into lab/waste-decode/rows-fill.jsonl (seed 20261224). Cause found in dry runs: downloader.js serveKept's owed() counts a frame decoded and awaiting its ack, its take spent on those, no wake after; test S1b fails on today's code. Next: fix owed(), mutate, interleaved run seed 20261225.
2026-12-22 17:27 UTC: harness waits fixed on claude/fill-stops-short 757054b7c (pushed); page drafted in ledger tree, not yet pushed (dry run first); setup (builds, dbts_b1 fetch) running. Next: dry run, push page, then SEED=20261224 ROUNDS=6 lab/waste-decode/run.sh lab/waste-decode/rows-fill.jsonl b1=/tmp/claude-0/series/dbts_b1.sbnd
2026-12-22 17:24 UTC: claimed; branch claude/fill-stops-short (release-v0 + claude/waste-decode merged, for its harness), local only so far; building server, clients, ingest, fetching dbts_b1. Next: fix count.mjs waits, push page, 6 rounds dbts_b1.
2026-12-22 17:24 UTC: claimed. Next: the brief.

## Result

Done. The fill stopped short, and is fixed. Page `docs/queue/FILL-STOPS-SHORT/page.md`: protocol 8d22d7e72, pushed before the first counted row; results 716c6be1a.
Harness: `count.mjs` now waits on and reads the view worker's own window (`telemetry`, `strip`) asked at the time. It reads the window 5 s and 30 s after the scroll back.
Today's code on `dbts_b1`, 6 rounds: the window held 9–11 of 15 at both reads in every round. The prediction is refuted.
Cause: `downloader.js` `serveKept` counted frames decoded and awaiting the page's ack as owed. Its 6-frame read bound went to those frames, and the kept rest was never read. Once the decoders were idle nothing woke it, because an ack only deletes its record. It was not the store's `same` short-cut and not its eviction.
Fix 50eb37444: `owed` gains `&& !held(i)`. Test S1b fails on the parent and passes on the fix. A second mutant fails another test. All client node suites pass, and `perf_counts` is unchanged.
Interleaved, 6 rounds each (seed 20261225): the parent was short (11 of 15) in 5 of 6 rounds. The fix held 15 of 15 at 5 s in 6 of 6.
Miss: a first interleaved attempt was voided by a driver typo (its fix arm ran the parent's code) and rerun.
Fixtures and limits: `dbts_b1` exact HTJ2K, headless Chromium, SwiftShader, software decode, loopback, one 4-core container, one session shape. These are behaviour counts, not times; a phone's race frequency was not measured.
Gate: `--quick` stops at prerequisites (no WASM client build here), and the suites were run by hand. The evidence is in `docs/client/evidence/cache-plan.md` §11.16 (dated correction). The client line doc is updated and back within its size limit.
Outputs: `claude/fill-stops-short` 819aec0d5, draft PR 652 into `claude/release-v0`, not merged. It includes `claude/waste-decode`, merged in for the harness. FILL-STOPS-SHORT-REVIEW is next.
In plain words: after a jump to the end of a large study and a scroll back, the viewer often stopped loading four or five slices short of what it should hold around the reader. It stayed that way until the reader moved again. The downloader counted slices already decoded as still owed, gave their turns away, and then had nothing to wake it. A one-line change fixes it, and every run since fills completely within five seconds.
