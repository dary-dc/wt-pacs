state: done
started: 2026-12-25 07:14 UTC
heartbeat: 2026-12-25 07:55 UTC
by: KXaEV1Nx
outputs: claude/release-gather-8 97e74926f, PR 873

## Resume

2026-12-25 07:29 UTC: CI at ebfa3c68c red: 869's emulator.log held /home/runner/ (personal-path check); fixed at 97e74926f. Next: read CI's run at 97e74926f (gh api actions/runs?branch=claude/release-gather-8), then ledger.py done.
2026-12-25 07:27 UTC: Merged 861, 862, 869 on claude/release-gather-8; line docs at 1c62fd875; draft PR 873 into claude/release-v0. Red-without-change done on 2b7610d05 (all three). Next: read CI's run on PR 873, then ledger.py done.
2026-12-25 07:18 UTC: Merged 861, 862, 869 --no-ff on claude/release-gather-8 ebfa3c68c (conflicts: viewer.js 862 order with 861's exactOnView; downloader.test.mjs summary union). Next: red-without-change for 862 and 861's view tests, gate on merged tree, draft PR into claude/release-v0.
2026-12-25 07:14 UTC: claimed. Next: the brief.

## Result

Done. `claude/release-gather-8` at `97e74926f`, draft PR 873 into `claude/release-v0`; nothing merged into the release.
Merged `--no-ff` at their reviewed commits over `2b7610d05` (854 not merged): 861 `4cb014328` (`89c55b8bc`), 862 `e5fff3c49` (`1e6d1208e`), 869 `b93e4618e` (`ebfa3c68c`).
Conflicts, both textual, resolved as the union: `viewer.js` (862's order, 861's `exactOnView` call); `downloader.test.mjs` (both summary claims). No semantic conflict.
Red without its change, each PR's tests alone on `2b7610d05` (measured, this container, headless Chromium, TS client): 869's downloader test 3 FAIL; 862's `early-key-check.mjs` fails in both presets; 861's downloader, controller, view, dial-link, pair, list and `dev-server.test.py` fail (its `decoder.test.mjs` case passes there too: a guard). All pass on the merged tree.
Found and fixed: 869's raw `emulator.log` held the runner's home path, so CI's gate failed at the personal-path check (runs 51746207952, 51747441028); written as `~/` at `97e74926f`, as an earlier emulator log has it.
CI: run 51747639445 at `97e74926f` green (gate product, parts, deploy); native and lab green at `ebfa3c68c`. The local gate stops at prerequisites (no WASM client; no tool installed); its runnable steps passed (log, `units-failing.txt` here).
Line docs: client, transport, release name #873, each within 12 288 bytes.

For the owner, in plain words: three changes that had each passed review but sat in no batch are now on one branch, ready for one yes. The first puts the lossless picture on the same connection as the rest, so it arrives sooner; the second lets the reader's keys and touches work on a picture shown before the connection is ready; the third reconnects as soon as a phone's network comes back instead of waiting two seconds. Each one's own test was checked to fail without it and pass with it, and GitHub's checks are green. One small fix was needed: a machine path in a saved log. Next is the blind review (RELEASE-GATHER-8-REVIEW); merging into the release waits for your yes.
