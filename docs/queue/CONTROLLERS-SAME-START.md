state: started
started: 2026-12-27 19:53 UTC
heartbeat: 2026-12-27 23:11 UTC
by: VhfqfXgS
outputs: claude/controllers-same-start 468ad5b3bc

## Plan

Decided: which of four arms the demo runs (`bbr`, `bbr-bound`, `cubic-restart`, each at a 240 000 B start, and `cubic-restart` at its own 12 000 B), and the two for the phone sitting. Server cost reported, not weighed.
1. One build: `claude/release-next` `edf816bd5`'s server and client (the rig tree `claude/first-flight-pause-short-queue` `751595282`, server and client identical, with `claude/relay-bytes-balance` `b934dbec1` merged locally for the relay's sent bytes). Each row carries its banner.
2. Rig: `lab/controllers-same-start/run.mjs` on `claude/controllers-same-start` (`lab/release-whole/run.mjs` with this row's eight links, five cells, queue sojourn and server CPU per visit); a 16-frame synthetic series (`fixture.py --frames 16`, 15.5 MB) so a lossy fill ends inside 90 s.
3. Protocol at `docs/queue/CONTROLLERS-SAME-START/protocol.md` pushed before the first counted visit: seed, order, 6 rounds per link, predictions, the smallest difference from earlier rows' spread, the 5-of-6 rule, the phone rule.
4. Run link by link, rows pushed as each link lands; then summary, page, table, PHONE-SITTING-C restated, grep of docs/app, docs/native, docs/client for earlier figures.
Checked by: banners per arm, void/error counts, the summary recomputed from the rows by a script committed beside them.

## Resume

2026-12-27 23:11 UTC: 23:11 run done: 960 counted visits, 25 void, 0 errors, rows and summary at 468ad5b3bc; next: page.md, PHONE-SITTING-C restated, client evidence line, line doc, PR
2026-12-27 23:10 UTC: 23:10 rows pushed at ee9ee7e519, 960 counted visits of 960; run-all.sh running (RIG=/home/user/rig SERIES=/home/user/series16, resumable); if this session dies: rebuild the rig as the Plan says, rerun run-all.sh (it skips visits on file), then summary.py rows/[!s]*.jsonl, page
2026-12-27 22:36 UTC: 22:36 rows pushed at 0410a5ebfc, 837 counted visits of 960; run-all.sh running (RIG=/home/user/rig SERIES=/home/user/series16, resumable); if this session dies: rebuild the rig as the Plan says, rerun run-all.sh (it skips visits on file), then summary.py rows/[!s]*.jsonl, page
2026-12-27 22:04 UTC: 22:04 rows pushed at f34f92bb33, 696 counted visits of 960; run-all.sh running (RIG=/home/user/rig SERIES=/home/user/series16, resumable); if this session dies: rebuild the rig as the Plan says, rerun run-all.sh (it skips visits on file), then summary.py rows/[!s]*.jsonl, page
2026-12-27 21:44 UTC: 21:44 rows pushed at b808f01a16, 532 counted visits of 960; run-all.sh running (RIG=/home/user/rig SERIES=/home/user/series16, resumable); if this session dies: rebuild the rig as the Plan says, rerun run-all.sh (it skips visits on file), then summary.py rows/[!s]*.jsonl, page
2026-12-27 21:09 UTC: 21:09 rows pushed at 45a22b02e4, 353 counted visits of 960; run-all.sh running (RIG=/home/user/rig SERIES=/home/user/series16, resumable); if this session dies: rebuild the rig as the Plan says, rerun run-all.sh (it skips visits on file), then summary.py rows/[!s]*.jsonl, page
2026-12-27 20:37 UTC: 20:37 rows pushed at c363df86fd, 251 counted visits of 960; run-all.sh running (RIG=/home/user/rig SERIES=/home/user/series16, resumable); if this session dies: rebuild the rig as the Plan says, rerun run-all.sh (it skips visits on file), then summary.py rows/[!s]*.jsonl, page
2026-12-27 20:04 UTC: protocol pushed (ledger 3fb5686a6), tool on claude/controllers-same-start 6014b8b55; counted run started 20:2x UTC: RIG=/home/user/rig (worktree of first-flight 751595282 + relay-bytes-balance b934dbec1 merged, cargo build --release, ts client) SERIES=/home/user/series16 (fixture.py --frames 16) lab/controllers-same-start/run-all.sh; resumable (a visit in rows/<link>.jsonl is not redone); next: push rows per link, summary.py, page
2026-12-27 19:53 UTC: claimed. Next: the brief.

## Result
