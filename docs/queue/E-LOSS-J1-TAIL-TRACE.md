state: done
started: 2026-12-24 02:02 UTC
heartbeat: 2026-12-24 02:28 UTC
by: NBwyBV9h
outputs: claude/one-downloader-trial c355f10b1, PR 771

## Resume

2026-12-24 02:25 UTC: 2026-12-24 02:25 UTC: ES check done, pushed 9aed86c99/587bfa985: stopping the left exact frame keeps E's tail -> one connection's (the jump shares the burst's cwnd); look under bbr-bound pre-registered 9aed86c99, running SERVER_ARGS='--congestion bbr-bound' ARMS=E,PRS LOSS XJ RUNS=12 OUT=<scratch>/tail-bound-1224.jsonl. Next: its rows + result on the page, design line, line doc, PR 771 body, appended rows if any, done
2026-12-24 02:20 UTC: 2026-12-24 02:20 UTC: trace rows + reading pushed (a2eb29d45, dd481e4c2): the left exact frame is still sent through the jump's loss burst under E; check ES (E + stopOnLeave) pre-registered dd481e4c2; running ARMS=ES,E,PRS LOSS XJ RUNS=12 OUT=<scratch>/tail-check-1224.jsonl in /home/user/trace-tree. Next: rows to lab/one-bundle/rows/tail-check-1224.jsonl, verdict; if ES removes the tail: the fix (E stops the left exact frame) tested+mutated, LOSS J1 rerun pre-registered
2026-12-24 02:16 UTC: 2026-12-24 02:16 UTC: protocol pushed 896618566 (page §E's LOSS J1 tail traced, tail-trace.patch); trace running in /home/user/trace-tree (fixtures made): ARMS=E,PRS CELLS=nearby:XJ FORMS=LOSS RUNS=12 OUT=<scratch>/tail-trace-1224.jsonl node lab/exact-pauses/run.mjs. Next: rows to lab/one-bundle/rows/tail-trace-1224.jsonl, read per visit, the page's result
2026-12-24 02:03 UTC: 2026-12-24 02:03 UTC: claimed; tree /home/user/trace-tree = 3c720971d + log.patch + trace.patch (2 hunks rebased by hand) + per-write path stats (cwnd, lost, congestion_events, sent on 'frame written'); building server, coders, fetching dbts_b1. Next: demo-series dbts_b1, one-bundle, then E,PRS LOSS XJ 12 visits each (ARMS=E,PRS CELLS=nearby:XJ FORMS=LOSS RUNS=12 OUT=lab/one-bundle/rows/loss-tail-1224.jsonl)
2026-12-24 02:02 UTC: claimed. Next: the brief.

## Result

Done. `claude/one-downloader-trial` `c355f10b1`, draft PR 771 updated. The page is `exact-frames-as-further-indexes.md` §E's LOSS J1 tail traced. Each protocol was pushed before its first visit: the trace at `896618566`, the ES check at `dd481e4c2`, the bound at `9aed86c99`.
Tree: `claude/pr-stop-on-leave` `3c720971d` with `log.patch` and `lab/one-bundle/tail-trace.patch`. That patch adds §J1's stamps (rebased), each ask's rank, quinn's cwnd, lost packets and congestion events at each write and each ack, arm ES, and `SERVER_ARGS`. Readings come from `tail.py`.
Measured on LOSS XJ, not counted, 12 visits per arm, interleaved; 2 void.
(1) E against PRS: every jump's frames were asked at +23 ms and ranked in order, and 48's first byte arrived at +0.12 to +0.18 s. The jump did not wait behind the exact frame. The tail visits are loss bursts: the cwnd at the jump was 0.4 to 1.2 MB on a path that holds about 0.4 MB (derived). E lost 380 to 5 424 packets over the jump, with J1 up to 2.1 s. PRS's bursts lost 692 to 1 772, with J1 1.07 to 1.26 s.
(2) ES (E with the left exact frame stopped at +48 to +81 ms) keeps the tail: 4 of 12 visits over 1.2 s, against 7 of 12 for E and 0 of 12 for PRS. So it is not E's send order or rank.
(3) With every server on `--congestion bbr-bound`, neither arm had a burst: cwnd 0.16 to 0.32 MB, at most 28 packets lost. J1 tied: E median 0.69 s, PRS 0.68 s.
Verdict: the tail is one connection's and is made by the controller. The jump shares the congestion state that the exact frame's 2 MB built under `bbr`'s overshoot. Nothing in E needs fixing, so no fix row was added. The bound is the controller's question, already in its own rows (BBR-START-UNDER-BOUND). A counted LOSS J1 of E against PRS should follow that choice.
Also seen, not traced: in 2 of 60 `bbr` visits the press's and the jump's asks reached the server 0.9 to 1.3 s late. This happened in E and in ES, and once in PRS (+0.16 s).
Fixtures: one 4-vCPU container, headless Chromium, software decode, the link relay's LOSS form, `dbts_b1`. These are this container's times between interleaved arms, never a reader's wait. No phone.
Gate: `--quick` stops at its prerequisites (no WASM client). The comment budget passes, and the line-doc size passes merged onto `claude/one-connection-trial`. That merge has an earlier one-line conflict on the transport line doc. No product code changed.
For the owner: the slow jumps of the single downloader on the lossy link are not a flaw in how it was built. Today's congestion controller sends about twice what that link can carry, so bursts of losses follow. A jump on the one shared connection then waits for those losses to be resent. With the controller's loss bound on, the bursts and the slow jumps are gone, and one downloader jumps as fast as the cancelling pause.
Your decision: E or PRS. The lossy link counts against E only under today's controller, so the bound's adoption decides that reading.
