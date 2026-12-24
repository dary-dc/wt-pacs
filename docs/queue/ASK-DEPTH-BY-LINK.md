state: done
started: 2026-12-24 21:45 UTC
heartbeat: 2026-12-24 23:00 UTC
by: NyZLLnZT
outputs: claude/ask-depth-by-link c8e60fe99 PR 839; claude/ask-depth-by-link-metrics 1fcb02e50 PR 840

## Resume

2026-12-24 22:55 UTC: 22:56 UTC: 48 counted rows (6f5e5f6da) and diagnosis rows (3d6ccf36e) on claude/ask-depth-by-link-metrics. small r150 DOWN L/A4 0.742; ties elsewhere; big frames' depth 4-16 against 4 predicted. Next: results section, ARCHITECTURE.md:922, protocol-metrics §4, fix row, PRs.
2026-12-24 22:37 UTC: 22:38 UTC: small-frame rows committed fcf85e6ef on claude/ask-depth-by-link-metrics (32 rows); big r150 running. Next: summary and write-up.
2026-12-24 22:09 UTC: 22:10 UTC (earlier lines' times ran ahead of the clock): counted run in progress, 6 of 48 rows; rig a62850fe5. Next: summary, results into docs/client/evidence/ask-depth-by-link.md, ARCHITECTURE.md:922, protocol-metrics §4 on claude/ask-depth-by-link-metrics.
2026-12-24 22:05 UTC: 22:55 UTC: pre-registered 6bd7f9a6e; counted run started on the rig at a62850fe5 (wm worktree): small r150,r40 DOWN,SCROLL then big r150 DOWN,SCROLL, 4 rounds, OUT lab/want-message/rows/ask-depth.jsonl. A resume reruns the missing rounds with FIRST=.
2026-12-24 22:02 UTC: 22:45 UTC: ab59b66af (Tf = median of 8 arrival gaps; calibration showed the opening run's goodput gave depth 5, not 9). Rig on claude/ask-depth-by-link-metrics 29dd17f7f (arms A4/L, cell DOWN, SIZE/COUNT). Next: calibrate, pre-register docs/client/evidence/ask-depth-by-link.md, push, counted run.
2026-12-24 21:49 UTC: 22:10 UTC: c13168429 pushed: askDepth() in downloader.js, test theAskDepthFollowsTheLink (mutant cfg.askDepth ?? 4 fails it). Next: gate --quick; pre-register the rig run (lab/want-message from claude/messages-by-metrics, arms askDepth 4 vs by link), push it, then run.
2026-12-24 21:47 UTC: 21:58 UTC: read brief, plan in the brief; branch claude/ask-depth-by-link from claude/release-v0 (local). Next: downloader askDepth() from goodput and an alone ask's trip, test, push.
2026-12-24 21:45 UTC: claimed. Next: the brief.

## Result

`askDepth` set by the link (the ADR's D = ⌈0.95 (1 + RTT/Tf)⌉, within [4, 16]) on `claude/ask-depth-by-link` (c8e60fe99), draft PR 839 into `claude/release-v0`; the lab key still fixes it. Test `theAskDepthFollowsTheLink`, mutated (fixed 4 fails it).
Calibration (measured): `Tf` from the opening run's goodput reached depth 5, not 9 (slow start); built instead on the ADR's median of 8 arrival gaps.
Pre-registered `6bd7f9a6e`, then 48 visits on the want-message rig (`a62850fe5`), A4 against L interleaved, 4 rounds; none failed; 27 VOID (relay p99 1.0–1.6 ms), verdicts unchanged without them where any remain.
Fixtures: 50 × 50 kB and `dbts_b1`'s 50 sizes as 16×16 padded HTJ2K stand-ins, links r150 and r40 at 20 Mbit/s, headless Chromium in a 4-core container; times between arms only.
Small r150 DOWN (jump, then down the window at once): 505 against 681 ms, **0.742** (0.75 derived), depth 9. Small r40, every SCROLL: tie. Big r150: waits tie (0.993, 1.007).
Refuted: on 2.1 MB frames the depth reached 4–7 on DOWN and 16 on SCROLL where the formula gives 4 (measured, debug build: the idle ask's trip 3.5 s, arrival gaps 42–1660 ms; frames ending together on several streams make gaps short).
Fix row appended: ASK-DEPTH-BY-LINK-FIX and its review (Tf from bytes over rate, damping, or a cleaner idle trip; plus a JUMP after SCROLL on big). PR 839 should not merge before it.
`protocol-metrics.md` §4 corrected on `claude/ask-depth-by-link-metrics` (1fcb02e50), draft PR 840 into `claude/messages-by-metrics`, with the rig changes and rows.
Gate: `--quick` stops at prerequisites (no WASM build here); downloader, consumer, controller, window tests and comment budget pass; line docs within size on the merge with `claude/release-v0`.
Plain words: letting the number of images asked at once follow the connection makes a jump on small images over a long link refill a quarter faster, and changes nothing elsewhere. On large images it currently asks for far more than it should; that harmed nothing we measured, but it must be fixed before this ships, and that fix is queued.
