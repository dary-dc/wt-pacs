state: done
started: 2026-12-25 14:35 UTC
heartbeat: 2026-12-25 15:08 UTC
by: RLAsPMGX
outputs: claude/list-bounded 754de0bfb, PR 891

## Resume

2026-12-25 14:58 UTC: a44994911: list-without-a-hold.md and protocol-metrics.md corrected; list-with-a-bound.md (theory, advocates, protocol) pushed; walk fix a2372eeb8. Verifying visits at the fix running (scratchpad dbg/rtt.jsonl) -> rows/walk-fixed.jsonl, fill FIXED_RESULT in §2. Then gate, line-doc size check on merge into messages-by-metrics, draft PR.
2026-12-25 14:53 UTC: 6abf83126: defect 4 fix reworked (a frame acknowledged whole since the want is not rewritten; a stopped one is), test mutated; snapshot version verified 0 frames twice on r40+r150 BURST; verifying the delivered version now (scratchpad dbg/delivered.jsonl). Next: write docs/design/evidence/list-with-a-bound.md, correct list-without-a-hold.md.
2026-12-25 14:47 UTC: 82fbe9fca: defect 4 explained (server walk read 'open' when it reached a frame; a frame open at the want closed before its turn and was written again; the page never named it after landing) and fixed in planner.rs with a test, mutated. Verifying visit (I, BURST, r40+r150) running in background. Next: correct list-without-a-hold.md, write docs/design/evidence/list-with-a-bound.md (theory, advocates, protocol).
2026-12-25 14:45 UTC: 8f619539e pushed (merges). Advocates for A+839 and L returned (in session; to be written into docs/design/evidence/list-with-a-bound.md). Debug visit I r40 BURST running with uncommitted downloader instrumentation (restore from scratchpad downloader.orig.js before any commit). Next: defect 4 cause, fix+test, then the theory page + protocol.
2026-12-25 14:38 UTC: claude/list-bounded 8f619539e: list-unheld-trial + pace-in-fours-controller + ask-depth-by-link merged (conflicts resolved: run.mjs gets A-bound, downloader keeps sent and askDepth). Next: plan step (1) correct list-without-a-hold.md verdict.
2026-12-25 14:35 UTC: claimed. Next: the brief.

## Result

Done: draft PR 891 into `claude/messages-by-metrics`, `claude/list-bounded` 754de0bfb (theory and protocol pushed at a44994911, before any counted run).
The six points, each checked against the rows: 1, 2, 5, 6 kept; 3 kept (messages are T by §1, though §6 listed them; §7.3: no send rule saves one on one-frame steps); 4 refuted as stated: the frames twice were the server's walk, not the page.
Corrected in place: `list-without-a-hold.md` (verdict rescoped: against A as shipped the unheld list ties r150 JUMP and both SCROLLs, halves r40 JUMP, mixed RETURN, loses BURST; its loss the unbounded begun bytes A shares at depth 4) and `protocol-metrics.md`.
Defect 4: a debug visit (r40 BURST) showed frame 18 written again 1.5 s after it landed with no want naming it after landing; the walk tested "open" when it reached a frame. Fixed (lab-levers): a delivered frame stays served for its want and for a round trip after, a stopped one does not; test fails on both mutants; 0 twice in 8 visits (r40, r150, BURST, RETURN). Not mutated: the link's reading of `stopped()`. Left: a frame dropped and renamed within a round trip is owed (§6's re-send rule, not built).
Theory (`list-with-a-bound.md`): the bound is unsent bytes U = written − `udp_tx.bytes` under cwnd, a begun frame finishes, no tuned number, not the send window. L should win JUMP and BURST on 2.15 MB frames (r150 about 0.45 and 0.5 × A, r40 about 0.8), tie RETURN, SCROLL and small frames once 839 is timed; 839 is A on large frames (floor 4). The list says nothing 839 does not except through its bound, so the trial adds arm B (the bound under today's messages).
Protocol: A, A + 839, L, B (JUMP, BURST, SMALL only), `bbr-bound`, a `bbr` leg, cells JUMP, RETURN, SCROLL, BURST, SMALL (600 × 50 kB, gestures while arriving), G8 (built by the trial or named not run), 10 rounds + 6 if the 95 % interval straddles, deciding metrics only.
Fixtures and limits: one 4-core cloud container, headless Chromium, `dbts_b1` sizes as padded 16×16 HTJ2K, userspace relay 20 Mbit/s, r40/r150, 170-packet queue; debug and check visits n = 1–2 a cell, arm I only; no time here is a phone's.
Gate stops at prerequisites (no WASM build); comment budget, client and server tests, merged-tree line-doc size green; CI did not run.
For the owner: the list lost its first race mostly for reasons that were not the list's. It was measured against today's messages tuned by hand, which we don't ship; against the shipped ones it tied or won except on quick bursts. Where it lost, the server had begun many images ahead, and a begun image always finishes, so the jumped-to image waited behind them; today's messages do the same at four images. The double-sent images were our test server's bug, now fixed. Theory says a bound on what the server has begun (no more than a round trip's worth unsent, plus the image in progress) should roughly halve jumps and bursts on large images and tie elsewhere. The next trial races that, and also the same bound under today's messages, to tell whether the list or the bound wins.
