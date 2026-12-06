state: started
started: 2026-12-06 07:38 UTC
heartbeat: 2026-12-06 07:40 UTC
by: fTo4RtfW
outputs: findings in this file (reading claude/exact-race-run at 3aa0d7bcc)
## Resume

Code read (one-session.ts, main.rs keep-alive, run.mjs --freeze, frame-session.ts lastByteAt, downloader.js watch/pause).
Running now: the fixture build in /home/user/er (worktree at 3aa0d7bcc): ingest/tools.sh, lab/av1/fetch_data.sh dbts_b1,
scripts/demo-series.sh /home/user/er-out dbts_b1, cargo build --release -p series-server, lab/exact-race/build.sh.
Next: the three mutants, each alone on a scratch copy, then lab/exact-race/build.sh and
node lab/exact-levers/run.mjs /home/user/er-out dbts_b1-q8-g1 --arms Cpause --rounds 1 --freeze 4000 (loopback), and with
--link "--rate-kbit 18000 --delay-ms 23 --queue-ms 20 --loss 1" for the loss load (flags as rows/redial-loss1-1206.jsonl say).
