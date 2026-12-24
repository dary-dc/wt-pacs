state: done
started: 2026-12-23 23:55 UTC
heartbeat: 2026-12-24 01:08 UTC
by: mWbLG2hJ
outputs: claude/release-gather-4 407396ba9, draft PR 782 into claude/release-v0; claude/release-gather-4-run 4a752ded7 (the check run); fix row CHECK-WINDOWED-SERIES-FIX appended

## Resume

2026-12-24 00:49 UTC: all green at fceb14a2f; both paths checked (rows on ledger 6277384a7); PR 782 body written; line doc date 407396ba9, its CI running; next: CI green there, then ledger.py done
2026-12-24 00:35 UTC: run branch: direct path's vanished readers back in 30.2-31.0 s, 0 held, 2 rounds (hold clean check); waiting on the tunnel job and gate (product) at fceb14a2f
2026-12-24 00:26 UTC: 773 left out (48a0da6f0 reverts its merge: stacks_end_to_end.sh's grep red on its new summary); fix row CHECK-WINDOWED-SERIES-FIX appended (a2ab9fc24); waiting on CI at fceb14a2f and the run branch; then PR body, done
2026-12-24 00:17 UTC: draft PR 782 opened (body: PR body without check results yet); CI on b0faea90a and the run branch 1f0408822 running; next: read both, update PR body's Checked, line doc, done
2026-12-24 00:12 UTC: CI gate red twice: line-doc size (trimmed f220283cf), then check_links on WIRE.md's 779 citations (commits named, b0faea90a); waiting on CI and the run branch; then PR
2026-12-24 00:10 UTC: local: 774/switch mutants red 5/5, 779 test green and its mutant red; check run pushed: claude/release-gather-4-run (workflow release-gather-4-run.yml, both paths' vanished reader, 2 rounds); next: read CI on f220283cf and on the run branch, then PR
2026-12-24 00:08 UTC: line docs trimmed f220283cf (CI's gate was red only on their size); CI rerunning on push; next: 779 test + mutant (cargo), 772 receiver, PR
2026-12-24 00:05 UTC: node mutants of 774 and the switch fix all red (5 of 5); next: cargo test the server and 779's mutant, then 772's receiver, PR
2026-12-23 23:57 UTC: merges pushed ecb34a5f1; local gate stops at the missing WASM build (no wasm-pack; not installed); CI gate running on the push; next: mutants of 774/gather-3 (node), 779 (cargo), 772 receiver, then PR
2026-12-23 23:56 UTC: five merges pushed on claude/release-gather-4 ecb34a5f1 (conflicts: line docs, downloader test summary, client design row, WIRE nginx sentence); next: judge 772+774 with switch fix, gate, mutants, CI, PR
2026-12-23 23:55 UTC: claimed. Next: the brief.

## Result

Gathered over `claude/release-gather-3` `30c3a4c3f`: 772, 774, 779, 781 merged `--no-ff` at their named commits. 773 merged, then reverted (`48a0da6f0`). Its new summary line in `check.mjs` breaks the grep in `scripts/stacks_end_to_end.sh`, and the gate's product part went red. Whether that check proves the window or every frame is a choice. CHECK-WINDOWED-SERIES-FIX and its review are appended.
Conflicts were docs only: line docs, the downloader test's summary line, a design row, WIRE.md's nginx sentence. Past them: line docs trimmed to 12 288 bytes, and two citations from 779 named at their commits.
CI at the head `407396ba9` (gate product, deploy; lab green at `fceb14a2f`): gate (product), gate (lab) and deploy are green. The deploy job covers both compose images, the viewer check through the deployment, reports kept by default, and the WebSocket on 443. Gate (native) is green on the run branch, which has the same server code.
Mutants on the merged tree, each red: three for 774, two for the switch fix, one for 779. 772's and 781's were not rerun: no nginx here, and 781 names none.
A vanished reader on both paths, CI runner, 2 rounds of 16 readers, nginx 1.24.0, **measured**. Direct: back in 29.4–31.0 s. Behind nginx: idle readers back in 11.5–13.1 s and mid-fill readers in 29.8–30.5 s; without the keep-alive, 16 of 16 idle readers still held. Rows: `docs/queue/RELEASE-GATHER-4/rows/`.
772 and 774 with the switch fix, **theory**: they touch separate state, and a re-dial's new epoch drops the dead session's frames. A landed frame is not sent twice.
Without PR 770, all four still merge onto `claude/release-v0`, with docs conflicts only.
For the owner: this branch holds four reviewed fixes for the next deploy. Visit reports are kept without a hop, the first run sends no frame twice, and a vanished reader frees its place after 30 s directly or about 12 s behind nginx. The fifth, the viewer check's window, waits on its fix. Your decision is whether 770, then this PR, goes to the deploy.
