state: started
started: 2026-12-22 18:42 UTC
heartbeat: 2026-12-22 19:48 UTC
by: 4A5fo37t
outputs: claude/jump-slow-mode d139e7dcf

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
