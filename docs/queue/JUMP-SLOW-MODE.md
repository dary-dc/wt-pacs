state: done
started: 2026-12-22 18:42 UTC
heartbeat: 2026-12-22 19:50 UTC
by: 4A5fo37t
outputs: claude/jump-slow-mode, 9e9b5ee4e, PR 661

## Resume

2026-12-22 19:48 UTC: results and verdict pushed d139e7dcf (outcome L; cubic-restart and bbr-bound remove the slow mode, no cell worse; no product change, T1 the owner's); next: gate --quick, draft PR into claude/release-v0, ledger.py done
2026-12-22 19:24 UTC: §4 arms 88 of 160 visits, rows pushed; run continues in background (rounds to 28); next: summary.py arms, page §4.1, transport design T1 line, line doc, draft PR
2026-12-22 19:05 UTC: diagnosis written 7c32bcce2 (outcome L: the session overflows the relay's queue from 0.8 s after the dial or never; the slow jump's four asked frames finish together). §4 arms running (rounds 21-28), partial rows pushed; next: summary.py arms, page §4.1, verdict, line doc, draft PR into claude/release-v0
2026-12-22 19:04 UTC: §4 arms running in background (rounds 21-28, ~40 min from 18:57), rows to lab/far-jump/rows/arms.jsonl; voids from the relay's self-timing fall on BBR's overshooting visits: report kept and all; next: summary script lab/far-jump/summary.py, then page §3/§4 results
2026-12-22 18:57 UTC: diagnosis rows pushed 5fce5be92: outcome L (slow jumps: frame 49's last byte +780-970 ms vs +413, thousands of server datagrams overflowed at the relay from 0.7 s into the fill, fast visits none). Running §4 arms (N,N2,C=cubic-restart,B=bbr-bound, five cells, 8 rounds, rounds 21-28) to lab/far-jump/rows/arms.jsonl; if stopped, rerun with FIRST=<next round> after removing partial rounds: BASE=$PWD DIR=$PWD/demo-series ARMS=N,N2,C,B CELLS=SCROLL,SIL17,SIL30,JUMP,RETURN RUNS=8 FIRST=21 OUT=$PWD/lab/far-jump/rows/arms.jsonl NODE_PATH=$(npm root -g) taskset -c 0-2 node lab/far-jump/run.mjs
2026-12-22 18:48 UTC: page and rig pushed 103f4dd65 (claude/jump-slow-mode) before any visit; lead: every slow JUMP in the keep-ahead rows has 4000+ server datagrams overflowed at the relay; next: build (series-server, demo-series dbts_b1), stamps tree at /tmp/fj/stamps (git worktree + apply lab/far-jump/stamps.patch), run §3: BASE=$PWD STAMPS=/tmp/fj/stamps DIR=demo-series ARMS=N,D CELLS=JUMP RUNS=12 FIRST=1 DROPS=lab/far-jump/rows/drops OUT=lab/far-jump/rows/diag.jsonl NODE_PATH=$(npm root -g) taskset -c 0-2 node lab/far-jump/run.mjs
2026-12-22 18:42 UTC: claimed; building the rig (series-server, dbts_b1-q8-g8 via scripts/demo-series.sh demo-series dbts_b1, transport wasm, dev cert) on claude/jump-slow-mode from release-v0 524e57ed0; next: diagnostic page then instrumented JUMP visits
2026-12-22 18:42 UTC: claimed. Next: the brief.

## Result

Done. Page `docs/client/evidence/far-jump-two-modes.md` (pushed at `103f4dd65` before any visit); rig and rows `lab/far-jump/`; draft PR 661 into `claude/release-v0` at `9e9b5ee4e`. No product change.
Diagnosis (M, 24 visits, frame stamps and the relay's drop log): the link's. Under the server's default `bbr`, a session either never overflows the relay's 170-packet queue or overflows it from 0.8 s after the dial to its end. Only those sessions have slow jumps. In them frame 49's last byte comes 780–970 ms after the input (413 ms in the fast mode), and decode and paint add 87 and 6 ms. The four frames a jump asks finish together.
Arms (M, 160 visits, five cells, interleaved): `cubic-restart` and `bbr-bound` cut the slow jumps from 5 of 8 to 0 of 8, and no cell got slower beyond the A/A gap. `cubic-restart` never overflowed and was 0.25–0.8 s sooner on the scroll and the silences. Both pass the brief's rule. The default is not changed because it is the transport's T1, now citing the page.
Shared cause for STOP-KEEP-REACH: the slow mode is set in the session's first second, before any jump, so a stop can change it only through the fill's start.
Fixtures: one series `dbts_b1-q8-g8`, one link through the relay (20 Mbit/s, 40 ms, 100 ms queue, no random loss), one 4-vCPU container with Chromium on three cores. 10 of 160 arm visits were void by the relay's self-timing; the page gives medians with and without them.
Gate: `--quick` stops at its prerequisites (the WASM client is not built here; log in `docs/queue/JUMP-SLOW-MODE/gate.log`). The docs and lab checks were run by hand: budget ok, the base's 3 unresolved links and no new one.
In plain words: a far jump sometimes waited twice as long because the server's sending pace (BBR) floods this test link from the first second of some connections. The viewer is not at fault, and the earlier setting (`cubic-restart`) never did it here.
Owner: whether to switch the server's default back to `cubic-restart` (or `bbr-bound`). BBR's advantage is under random loss, which this link does not have (T1).
