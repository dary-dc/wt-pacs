state: done
started: 2026-12-25 14:17 UTC
heartbeat: 2026-12-25 15:01 UTC
by: E2Y2itqn
outputs: claude/release-gather-7 d6cd8154b (merge 661fb8bd0, test fix 271730d14), PR 854; BOTH-DOWN-FLAKE appended b1b571beb

## Resume

2026-12-25 14:52 UTC: Merge 661fb8bd0, test fix 271730d14 (CI 51800546157 green), line doc d6cd8154b. Next: CI on d6cd8154b, then ledger.py done with the result in the scratchpad.
2026-12-25 14:44 UTC: 271730d14 pushed; CI run 51800546157: lab, native, deploy, parts green; product running. Next: its result, then ledger.py done.
2026-12-25 14:34 UTC: 661fb8bd0 merge; CI's gate (lab) failed: 861's server tests on the removed fx.port; fixed at 271730d14, pushed. Next: CI on PR 854 at that tip, then ledger.py done.
2026-12-25 14:32 UTC: Merge 661fb8bd0 pushed; waiting on CI run 51798833656 on PR 854 (gh api commits/661fb8bd0/check-runs), then ledger.py done.
2026-12-25 14:22 UTC: Merge 661fb8bd0 pushed; local gate stops at prerequisites (no WASM toolchain; not installed, by step 6), log committed. Next: read CI run 51798833656 on PR 854 at 661fb8bd0, then ledger.py done.
2026-12-25 14:21 UTC: Merge 661fb8bd0 pushed (release 851d5130c into the gather; 7 conflicts resolved, named in the commit; 805/861/798 mutants fail). Next: scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/RELEASE-GATHER-7-ON-TIP/gate.log, then CI on PR 854 at 661fb8bd0.
2026-12-25 14:17 UTC: claimed. Next: the brief.

## Result

`claude/release-v0` `851d5130c` (#873) merged `--no-ff` into `claude/release-gather-7` at `661fb8bd0`. The six files the brief named conflicted, plus `docs/lines/client.md`. Each was resolved as the union both sides meant and is named in the merge commit. view-worker.js: 861 removed `connectExact`, 798's `onEnded` stays. downloader.test.mjs: 861's two tests kept, and the closing line joins 805's and 798's. transport design: 869's sentence with 843's scope. Line docs: both sides' entries.
Semantic conflicts (no textual conflict, but code broken):
- 798's one-break test dialled the removed `connectExact`. It now asks the exact series on the view's session (in the merge).
- 861's five server tests used the `Fixture.port`/`until_bound` that #819 removed, so CI's lab and product gates failed at `661fb8bd0`. They now use `serving()` and dial the port it returns (`271730d14`).
Mutants redone, each failing its test: 805's two, 861's three (downloader), 861's exact-file read (server, four tests), 798's ended-once guard, and `onEnded` dropped or doubled (view worker). Node tests: downloader, view, controller and view-worker all green. `cargo test --features lab-frame-cache`: 216 passed.
Local `scripts/gate.sh` stops at its prerequisites in this container (no WASM build). I did not install a toolchain for it; its log is `docs/queue/RELEASE-GATHER-7-ON-TIP/gate.log`. CI's gate: run 51800546157 at `271730d14` was green on every job. The tip `d6cd8154b` is one line doc on top (12 287 bytes). Its run 51802703472 failed `gate (product)` once, on the downloader's `both down` test, on code identical to the green run. I appended BOTH-DOWN-FLAKE and its review (`b1b571beb`). I did not re-run CI, so the tip's gate is red on that flake.
Nothing merged into the release, and no wire message changed.
In plain words: the gathered batch of reviewed fixes (PR 854) now sits on top of the release as it is today, including the one-downloader change (PR 873). Where both changed the same lines, I kept what each meant. Two places compiled or ran on one side only, and I adapted them to the other. For a reader the batch gives the gathered fixes: the lab's timings moved off frames, Apple devices counted, the report's breaks counted once per drop, a dns-prefetch hint, the scoped Safari notes and the rest the PR lists. It changes no message on the wire. One downloader test failed once in CI on timing and passed on the same code before; a row now looks into it.
Owner: PR 854's tip shows a red gate from that flake. Re-running its failed job is yours, or the review's.
