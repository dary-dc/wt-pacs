state: done
started: 2026-12-22 17:25 UTC
heartbeat: 2026-12-22 18:59 UTC
by: 1ScFKrJC
outputs: claude/sent-bytes-fix, 1ccc0726a, PR 658

## Resume

2026-12-22 18:57 UTC: Results in §9 (pushed). Next: design.md bbr item, line doc, draft PR into claude/release-v0, queue rows FILL-WRITTEN-ONCE(+REVIEW) from /tmp/wt-ledger, done.
2026-12-22 18:44 UTC: Counted run 51128907800 visits still running. Next: rows -> fix-rows/counted, summary, §9.
2026-12-22 18:25 UTC: Counted run 51128907800 visits still running (~18:35). Fix rows FILL-WRITTEN-ONCE(+REVIEW) drafted in /tmp/wt-ledger, pushed at the end. Next: rows -> fix-rows/counted, summary, §9.
2026-12-22 18:05 UTC: Counted run 51128907800 at 7a3822edc: visits running. Then: artifacts -> lab/sent-bytes/fix-rows/counted/, summary.py OUT, aa_rule --confirm --bar 0.05, analyse.py; §9; design.md; line doc; PR; append fix rows FILL-WRITTEN-ONCE(+REVIEW) for the jump's re-written frames (cause: ended run forgotten when the ask lands, ranked streams since 12-11).
2026-12-22 17:54 UTC: Pilot done (rows fix-rows/pilot, matches theory: WT-delivered B 1.24 c150, 1.04 q400/c40; jump unshown 0.24-0.29 unchanged with the stop in). Page amended ea82b86d3; counted run 51128907800 at 7a3822edc running (10 jobs x 100 visits). Next: on end, artifacts -> lab/sent-bytes/fix-rows/counted/, summary.py, aa_rule --confirm, analyse.py, §9; meanwhile look into the jump re-ask duplicates (client refill head).
2026-12-22 17:44 UTC: Waiting on pilot run 51123895812 (setup/visits). Page 86b7c4009 pushed. Next: pilot rows -> lab/sent-bytes/fix-rows/pilot/, fix-timeouts.json, amend §6, counted.
2026-12-22 17:33 UTC: Page pushed 86b7c4009 (theory, protocol; pacer-at-BBR-rate not built: rate 3x link). Pilot run 51123895812 running. Next: on its end, gh run artifacts -> lab/sent-bytes/fix-rows/pilot/, fix-timeouts.json, amend page §6, set fix-plan counted with page commit, push.
2026-12-22 17:31 UTC: Pilot run 51123895812 (sent-bytes-fix.yml, e3a24094d, 5 forms, arms WT,WT',WT-bound,WT-delivered,WS) running. Writing the page docs/transport/evidence/the-window-from-the-delivered-rate.md (theory + protocol); then commit pilot rows + fix-timeouts.json, push the page, set fix-plan.json mode counted with page commit.
2026-12-22 17:31 UTC: c1: bbr-delivered (server/src/transport/delivered_window.rs, 3 tests, 3 mutants killed), arm WT-delivered. Next: page docs/transport/evidence/the-window-from-the-delivered-rate.md (pacer reason, theory 40/150 shallow/deep/random loss, protocol), new workflow sent-bytes-fix.yml + lab/sent-bytes/fix-plan.json, smoke, push page, counted run.
2026-12-22 17:26 UTC: Branch claude/sent-bytes-fix = claude/sent-bytes ff95d10b7 + claude/jump-wait d5f18195a merged (825b93463). Next: read transport-conclusions' pacer-patch reason, quinn's pacer and bbr in server/, write theory section in docs/transport/evidence/sent-bytes.md.
2026-12-22 17:25 UTC: claimed. Next: the brief.

## Result

Done 2026-12-22: `claude/sent-bytes-fix` 1ccc0726a, draft PR 658 into `claude/sent-bytes` (carries `claude/jump-wait` d5f18195a, #632).
Pacer reason: holds, more sharply: quinn's BBR computes 59.5 Mbit/s (3 x the link) at c150, so a pacer at its rate brakes nothing; not built. Cause: the bandwidth estimate (per-ack-pair samples, max over 10 rounds).
Change: `--congestion bbr-delivered` (server/src/transport/delivered_window.rs): BBR's window held to 2 x the BDP a round delivered; opt-in, no default changed; 3 tests, 3 mutants killed; server tests 187+ pass.
Page `docs/transport/evidence/the-window-from-the-delivered-rate.md`: theory/protocol 86b7c4009, pilot timeouts amended ea82b86d3, counted run 51128907800 cites it; 1 000 visits, 0 VOID, 0 TIMEOUT, every frame exact; rows lab/sent-bytes/fix-rows/counted/.
Measured: bytes 0.59-0.61 of bbr's at 150 ms (ratio 1.23-1.25, theory 1.20), 1.04 at c40 and c150-q400 with 0 overflowing visits (bbr 3-12 of 20, to 2.6x); CPU 0.48 at c150; F tie on all five forms; nothing worse on any metric. bbr-bound: 0.53-0.55 of the bytes, fill on a jump 2-5 % slower on two forms.
Verdict: none of D/T/N by the letter: five cells not conclusive (B and G at c40 and q400, J at c150 and kernel), none worse. P1-P3, P5-P7, P9 held; P4 in part; P8 refuted.
Jump: frames written twice 1.24-1.29 on every QUIC arm, unchanged by #632's stop (those frames stay in the want). Cause read: the downloader forgets an ended run when the ask lands, an invariant of the shared stream broken by ranked streams. Fix row FILL-WRITTEN-ONCE and its review appended (wire change, proposed first).
Fixtures: GitHub ubuntu-24.04 runners, headless Chrome, dbts_b1 HTJ2K, 20 Mbit/s, 40/150 ms, tail drop 100/400 ms or kernel tbf, 1 % random loss on r1-150; busiest core per visit <= 0.47. Not a phone. gate.sh not run (no WASM package here); by hand as the PR says.
For the owner, plainly: a one-file change measures link speed over a whole round trip instead of from bunched acknowledgements; on the runners it cut bytes sent by ~40 % and server CPU by half at 150 ms, removed the occasional doubling at 40 ms, and slowed nothing. Recommended as the default; by the letter of your rule five comparisons were "not conclusive" (none worse), so it is your call, as is whether bbr-bound then still earns its place.
