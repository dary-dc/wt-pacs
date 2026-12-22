state: done
started: 2026-12-22 18:49 UTC
heartbeat: 2026-12-22 20:08 UTC
by: pxBqi9eC
outputs: claude/return-seen-wait 7183d705a, PR 663

## Resume

2026-12-22 19:55 UTC: counted run: 112 of 135 visits at 20:08, rows pushed; next as before
2026-12-22 19:46 UTC: counted run: 80 of 135 visits at 19:58, rows pushed; next as before
2026-12-22 19:36 UTC: counted run under way (rounds 1-8, 47 visits of 135 incl smoke at 19:48), raw rows pushed as they land; when RUN-END in /tmp/rsw/fix.log: python3 lab/return-seen-wait/summary.py lab/return-seen-wait/rows/fix.jsonl, §6 verdict, line doc, draft PR into claude/release-v0
2026-12-22 19:22 UTC: fix 278ec340b (test+3 mutants), §5 pre-registered c68934fb1; running smoke round 0 then rounds 1-8, N,N2,F x 5 cells: bash /tmp/rsw/fix-run.sh (worktrees /tmp/rsw/base 524e57ed0, /tmp/rsw/fix 278ec340b, symlinked pkg/cert/target/dev-transport); rows lab/return-seen-wait/rows/fix.jsonl; next: summary, verdict §6, line doc, PR
2026-12-22 19:16 UTC: diagnosis rows pushed: H1 refuted (frame 0 dispatched within 55 ms), H2 found: on N the old run's group 4 (31-35) lands and decodes on the third decoder beside groups 0 and 1, decode of 0-3 x2; next: fix in downloader.js pump (a fill frame outside the decode part waits while the decode part decodes), test + mutant, then pre-registered N,N2,F 5 cells 8 rounds
2026-12-22 19:11 UTC: smoke round 0 pushed (N 463, D 488, DW 421 ms: the 4 serial decodes of 0..3 are most of it); running diagnosis rounds 1-6 (ARMS=N,D,DW CELLS=RETURN RUNS=6 FIRST=1 OUT=lab/return-seen-wait/rows/diag.jsonl, DIR=$PWD/demo-series, STAMPS=/tmp/rsw/stamps)
2026-12-22 18:52 UTC: page + rig pushed 0f3f0baf4 before any visit; next: build done? then stamps tree /tmp/rsw/stamps and diagnosis per lab/return-seen-wait/README.md (ARMS=N,D,DW CELLS=RETURN RUNS=6)
2026-12-22 18:50 UTC: claude/return-seen-wait at release-v0 524e57ed0; building rig (transport wasm, dev cert, series-server, demo-series dbts_b1); next: diagnosis rig lab/return-seen-wait (RETURN cell + per-frame stamps as JUMP-SLOW-MODE's lab/far-jump/stamps.patch), page pushed before any counted visit
2026-12-22 18:49 UTC: claimed. Next: the brief.

## Result

Done. Branch claude/return-seen-wait 7183d705a, draft PR 663 into claude/release-v0, page docs/client/evidence/return-seen-wait.md.
Diagnosis (measured, 18 stamped visits, page pushed first at 0f3f0baf4): the return's wait is four serial decodes of frames 0-3; under nearby the old run's frames (31-35), landing outside the want, decode on the third decoder beside them and double each decode on three cores (D 4 of 6 visits over 600 ms, DW 0). Not the link, cache, decoder hand-off or paint.
Change 278ec340b (downloader.js waitsForWant): a left fill frame waits while the decode part decodes; asks never wait; test fails on parent and 3 mutants.
Run (pre-registered c68934fb1, N/N2/F x 5 cells x 8 rounds, 119 of 120 kept): RETURN 554 -> 476 ms (noise 44), slow mode 2/8 -> 0/8; JUMP, SIL17 ties; SIL30 +338 (noise 148), a bimodal cell's mode count 4/8 vs 2/8 (p 0.61); SCROLL +38 (noise 35). Not proposed by the rule.
Fixtures and limits: dbts_b1-q8-g8 only; one 20 Mbit/s 40 ms relay link; one 4-core cloud container, browsers on 3 cores, software AV1, headless Chromium; no phone. N here 462-554 ms, not the keep-ahead page's 888 (another container).
Gate: --quick stops at check_links on three misses already on release-v0 (docs/av1/queue.md:180, docs/cloud-queue.md:9, :230); the client steps run by hand pass (docs/queue/RETURN-SEEN-WAIT/).
For the owner, plainly: going back to a frame you already saw is slow under the default because the viewer is still decoding frames you scrolled away from, competing for the same processor. A small change makes those wait their turn; it removed the slow returns, but one other test case (a 3 s network silence) looked worse by its median, most likely chance in a two-speed case, so by the rule it is not proposed yet.
Owner decision: whether to run a pre-registered confirmation of SIL30 and RETURN that counts slow-mode visits (16 rounds, by a session that ran neither), before the review RETURN-SEEN-WAIT-REVIEW's word decides PR 663.
