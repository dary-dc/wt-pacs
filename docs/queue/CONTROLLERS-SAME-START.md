state: done
started: 2026-12-27 19:53 UTC
heartbeat: 2026-12-27 23:15 UTC
by: VhfqfXgS
outputs: claude/controllers-same-start b030766a5b, draft PR 1081; docs/queue/CONTROLLERS-SAME-START/page.md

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

Done. Measured, protocol pushed first (ledger `3fb5686a6`). One build (`claude/release-next` `edf816bd5`'s server and client), four arms each proved by its banner: `bbr`, `bbr-bound`, `cubic-restart` at `--initial-window-bytes 240000`, `cubic-restart` at its own 12 000. Rows, summary and tool on `claude/controllers-same-start` `b030766a5b`, draft PR 1081 into `claude/release-v0`; page `docs/queue/CONTROLLERS-SAME-START/page.md` (the link-by-cell table).
Links: 30 Mbit/s behind 100 and 725 ms, the recorded windows W3 and W4 behind about 725 ms, a jittered Wi-Fi-like 35 Mbit/s link, and 0.1, 0.5 and 1 % loss. Cells: opening, fill, jump, steady and fast scroll, a step after 12 s. 960 counted visits, 6 rounds each, interleaved; 25 void (12 on W4), 0 errors, every frame exact.
Verdict by the rule as written: `bbr-bound` lost 8 reads of 64, `bbr` 11, `cubic-restart` 24 (240 000) and 28 (12 000). The phone gets `bbr-bound` and `bbr`. `docs/queue/PHONE-SITTING-C.md` is restated in place for them: mobile data then Wi-Fi, 6 pairs each, about 60 min, about 2.2 GB.
Cubic behind 725 ms: jump 2.7 s against 0.8 s. At 1 % loss: fill 24.9 s against 4.4 s. The 12 000 B start adds 0.18 s to the opening on the ordinary link and 0.9 s at 1 %. `bbr` lost to `bbr-bound` at 0.5 %: it sent 1.27 bytes per byte needed against 1.03. `bbr-bound`'s own losses are 40–260 ms. The server's cost (bytes, queue p50/p99, processor time) is on the page, reported and not weighed.
Predictions: four held. Two were refuted: the opening tie of the 240 000 B arms on the ordinary link (Cubic +83 ms), and `bbr` sending more bytes than Cubic at 30 Mbit/s.
BBRv3 (quinn PR 2481): still a draft, last commits 11-15, its maintainer willing to merge at -06 (12-09).
Old choices: `docs/client/evidence/congestion-controller.md` §3, a clause in `docs/client/design.md` and T1 in `docs/lines/transport.md` (12 273 B) now carry this row's figures. `docs/app` and `docs/native` hold no controller choice resting on these arms.
No fix row: Cubic's deep-queue cost is CUBIC-QUEUE-CAP's subject, the 12 000 B start is FIRST-FLIGHT's proposal, and `bbr`'s flood under loss is what `bbr-bound` removes.
Fixtures and limits: one 4-core cloud container, a userspace relay at or under 35 Mbit/s, headless Chromium, one 16-frame synthetic series (15.5 MB), recorded rates replayed. No phone. Times compare the arms only.
Gate `--quick` stopped at its prerequisites here (no WASM client build; nothing installed). Comment budget and line-doc size were checked by hand. CI not read.
In plain words: of four ways for the server to pace its sending, BBR with a back-off for heavy loss (`bbr-bound`) loses least on eight simulated links, and plain BBR comes next. Cubic keeps a deep buffer full, so a jump behind one waits about three times as long, and under random loss it loads 1.5 to 6 times slower. These are a cloud machine's times. The phone sitting compares the two best.
Owner decision: run the demo on `--congestion bbr-bound --initial-window-bytes 240000` now, or after the phone sitting.
