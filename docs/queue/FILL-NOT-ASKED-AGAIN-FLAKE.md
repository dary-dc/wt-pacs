state: done
started: 2026-12-25 05:13 UTC
heartbeat: 2026-12-25 07:10 UTC
by: Q24uj363
outputs: claude/fill-not-asked-again-flake 0bf3991cb, draft PR 872 into claude/release-v0

## Resume

2026-12-25 07:09 UTC: fourth run 0 red of 800 (busy pause max 470 ms); line doc entry pushed; gate cannot run here (no wasm-pack for the WASM client: prerequisites step refuses); next: draft PR into claude/release-v0, PR number in docs/lines/client.md, done
2026-12-25 06:49 UTC: fix pushed (page waits for the last frame within 3 s, red on re-dial; mutants local); fourth run (fixed page, 800 pages) on this branch; next: read it, line doc, gate, draft PR into claude/release-v0
2026-12-25 06:38 UTC: waiting on run 51739665805 (third: pause position, 300 a leg); next: artifacts to raw/fill-stops-after-ask-3.jsonl, decide, PR
2026-12-25 06:28 UTC: run 2 (51734628239): 0 red of 1600, WT pause max 295 ms; third protocol pushed (pause position); next: read the third ask-during-fill-loop run, then decide and finish
2026-12-25 06:01 UTC: waiting on run 51734628239 (gate order, 800 pages a leg); gate history scan: 1 red of 63 gate runs that reached the page since 12-23; next: artifacts, pauses, decide
2026-12-25 05:48 UTC: run 1 (51732472239): 0 red of 400; pushed second protocol + gate-order loop; next: read the new ask-during-fill-loop run on this branch, then decide (pause margin)
2026-12-25 05:43 UTC: waiting on run 51732472239 (ask-during-fill-loop idle+busy); next: download its artifacts, count reds, commit rows under docs/client/evidence/raw/
2026-12-25 05:31 UTC: d6d0d951e: protocol docs/client/evidence/fill-stops-after-ask.md, loop lab/ask-during-fill-loop/run.sh, workflow ask-during-fill-loop.yml (idle+busy, 200 runs each); local 455 runs green (4 cores, 150 under yes-load); next: read the workflow's run, gh api repos/dary-dc/wt-pacs/actions/runs?branch=claude/fill-not-asked-again-flake
2026-12-25 05:14 UTC: branch claude/fill-not-asked-again-flake made at release-v0 2b7610d05; next: reproduce ask-during-fill?client=downloader in a local loop, then the 200-run CI workflow
2026-12-25 05:13 UTC: claimed. Next: the brief.

## Result

Verdict: the test's wait, not the product (provisional: the one red was not reproduced). Evidence: docs/client/evidence/fill-stops-after-ask.md on claude/fill-not-asked-again-flake.
Measured on ubuntu-24.04 runners (workflow ask-during-fill-loop.yml, this branch only), idle and with every core busy: 0 red in 2 600 pages of the old page. The downloader's longest pause after the ask reached 470 ms (WebTransport) and 427 ms (WebSocket) on a busy runner, mid-run, with no packet lost. The old page's wait was 500 ms of quiet.
A mutant downloader that pauses 700 ms on frame 63 gives the gate's red word for word ("63 of 120"), and the rest then comes on the same session. The gate's history since 12-23 shows 1 red in 63 runs that reached the page.
Fix (the wait made an event): the page waits for the fill's last frame, up to the downloader's own 3 s stall deadline, and is now also red on any re-dial or recycle. Mutants: no re-ask is red (29 of 120); the 700 ms pause is green. The fixed page passed 800 of 800 runs on runners (run 51742420381).
Fixtures: synthetic 200 x 256 KiB series, debug server, 2 MB send window, loopback, Chromium headless; behaviour only, no time is a phone's.
Gate: scripts/gate.sh cannot run in this container. Its prerequisites step refuses without the WASM client, which needs wasm-pack, and that is not installed here (log: docs/queue/FILL-NOT-ASKED-AGAIN-FLAKE/gate.log). CI did not run on the PR into claude/release-v0 (GATE-ON-RELEASE-PRS not landed). Run here: comment budget, check_links, the line-doc size check on a scratch merge, and the page over ts, downloader, ws and downloader-ws. Not run here: the wasm and downloader-wasm pages.
Outputs: claude/fill-not-asked-again-flake 0bf3991cb, draft PR 872 into claude/release-v0, not merged. FILL-NOT-ASKED-AGAIN-FLAKE-REVIEW next.
For the owner: the test checks that a series keeps loading by itself after you jump to a far image mid-load. It counted the images after half a second of silence, and a busy test machine can pause for almost that long, so it once counted too early. In 2 600 repeats the viewer never failed. The test now waits for the last image and fails only if loading stops for longer than the viewer tolerates before reconnecting.
