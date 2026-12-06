state: started
started: 2026-12-06 06:41 UTC
heartbeat: 2026-12-06 07:08 UTC
by: NGDSFg5Y
outputs: claude/exact-race-run 5db00ab6b (the fix; rows to come)
## Resume

2026-12-06 07:08 UTC: the fix is pushed, `5db00ab6b` on claude/exact-race-run (one-session.ts, the relay's backend keep-alive, run.mjs --freeze and
--relay-log). Reproduced first: 1 % loss, Cpause, both loads failed (diagnosis in the coming README section). Next: rows on the clean
build, `node lab/exact-levers/run.mjs OUT dbts_b1-q8-g1 --arms Cpause --rounds 1 --after 6000 --freeze 4000 --relay-log
lab/exact-race/rows/redial-loopback-1206.log --out lab/exact-race/rows/redial-loopback-1206.jsonl`, then the same with `--link
"--rate-kbit 18000 --delay-ms 23 --queue-ms 20 --loss 1"` and no freeze (`redial-loss1-1206.*`); then README §The re-dial, the line doc.
Setup for a fresh container: EXACT-RACE-C's list.
