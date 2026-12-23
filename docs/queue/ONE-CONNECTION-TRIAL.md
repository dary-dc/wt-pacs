state: done
started: 2026-12-23 13:56 UTC
heartbeat: 2026-12-23 14:55 UTC
by: GZpJHdaz
outputs: claude/one-connection-trial, fd044a96b, PR 747

## Resume

2026-12-23 14:40 UTC: cc316d5c2 counted rows 213/288; run in progress.
2026-12-23 14:31 UTC: 1ec257227 counted rows landing (110/288). Run in progress in /home/user/wt-pacs; on loss rerun with FIRST=<next round> (see the previous line).
2026-12-23 14:20 UTC: af399a59a page pushed before counting. Counted run started 14:5x UTC in /home/user/wt-pacs: rows to lab/exact-race/rows/one-connection-1223.jsonl (288 visits, ~90 min). If lost: rebuild TREE (af399a59a + log.patch, lab-levers) and TREE_ONE (af399a59a with lab/exact-race/dist/session.js as client/transport/ts/dist/session.js), rerun with FIRST=<next round>. Then summary.py and REF=PR summary.py, results on the page.
2026-12-23 14:04 UTC: 6f0614b2d port + runner pushed (ARMS=REL,PR,C). Advocates running. Next: their fixes, pilot (CLEAN+DEEP18 1 round, not counted), push page+fixes, then counted: TREE=/home/user/tree DIR=demo-series ARMS=REL,PR,C CELLS=nearby:X,nearby:XJ RUNS=10 OUT=rows.jsonl NODE_PATH=$(npm root -g) taskset -c 0-2 node lab/exact-pauses/run.mjs
2026-12-23 14:00 UTC: c9f9e648e theory page pushed on claude/one-connection-trial. Next: port lab/exact-race (6941f78f6) here, C arm in lab/exact-pauses/run.mjs; advocates; pilot; counted run. Setup: lab/av1/fetch_data.sh dbts_b1; ingest/tools.sh; scripts/demo-series.sh demo-series dbts_b1; TREE=/home/user/tree (+log.patch, --features lab-levers)
2026-12-23 13:56 UTC: claimed. Next: the brief.

## Result

Done 2026-12-23: `docs/client/evidence/one-connection-for-both-series.md` on `claude/one-connection-trial` (fd044a96b), draft PR 747 into `claude/exact-pauses-fill`. Theory, trial, two advocates' fixes pushed before counting (af399a59a).
Measured (one 4-vCPU container, link relay, dbts_b1, a stand-in; 288 visits, 73 void, LTE X not read): C (one connection, exact first) ties PR on the press (LOSS +375 [−93, +656], DEEP18 +3 [−395, +109] ms), beats REL by ~0.66 s on both, sends none of PR's 4.2 MB twice; slows J1 on every form (+0.13 to +1.35 s against PR: the exact frame stays first after the reader leaves) and the first picture +0.10-0.18 s on two cells (the relay's hop). CPU not decided (servers alone lower, with the relay higher).
Verdict by one-downloader.md §5: building one session is refuted on all three terms; two downloaders stay.
Found and fixed before the count: the ported relay flattened the server's per-frame ranks; its send window; a Playwright route alone costs the first picture ~0.9 s (the 12-06 C runs used routes; their readings were presses, not first pictures: not re-run).
Actions: none in the product (nothing to build). Voids: not caused by the new byte count alone (4 vs 2 of 6), container noise; the verdict does not rest on LTE.
Gate: not run here (wasm-pack absent, not installed); CI's gate does not run on PRs into this base; only lab/ and docs/ changed; comment budget ok.
Owner: unchanged, P with R against the release; one connection is not a better route to the same gain.
