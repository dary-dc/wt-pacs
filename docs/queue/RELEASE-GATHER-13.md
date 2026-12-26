state: done
started: 2026-12-26 15:48 UTC
heartbeat: 2026-12-26 16:20 UTC
by: MWwZqghp
outputs: claude/release-gather-13, af62f4ee5, PR 999

## Resume

2026-12-26 16:02 UTC: 2026-12-26 16:02 UTC: draft PR 999 at af62f4ee5; cargo and client unit tests pass here, gate stops at prerequisites; next: read CI on af62f4ee5 (gh api commits/af62f4ee5/check-runs), then ledger.py done
2026-12-26 15:57 UTC: 2026-12-26 15:57 UTC: at af62f4ee5: budget, line docs, links ok; gate.sh stops at prerequisites (no WASM build); next: server cargo tests, client tests, scratch merge onto release-v0, draft PR
2026-12-26 15:54 UTC: 2026-12-26 15:54 UTC: minors committed at 38f7dee51; next: gate.sh --brief --log /tmp/wt-ledger/docs/queue/RELEASE-GATHER-13/gate.log, then draft PR
2026-12-26 15:54 UTC: 2026-12-26 15:54 UTC: minors in progress (uncommitted docs: 921 m2, 979 m1 m2, 992 m2, 917 m1 m2, 987 m-a m-b m2 m3, 988 m1-m5); next: network-change §7 line, commit, gate, PR
2026-12-26 15:52 UTC: 2026-12-26 15:52 UTC: all six merged at 61ce8029d (979 after the revert's revert, 992, 991, 986, 987, 917 dc9d70a05); native cargo test running; next: minors (921 m2, 988 m1-m7, the six reviews'), network-change.md §7 line, gate, draft PR
2026-12-26 15:51 UTC: 2026-12-26 15:51 UTC: 979 and 992 merged at 8b14575c1; downloader tests pass, each mutant (tries bound restored; again() never asks) fails; next: 991 89ff64769 (transport.rs conflict), 986, 987, 917
2026-12-26 15:50 UTC: 2026-12-26 15:50 UTC: revert of 9cd068210 (b432d74fc) + 979 10d57a15f merged at 4b6117f10; differs from 979's tip only by 921's recycle removal and 932/890's network-change code; next: 992 db9ba4fe2, 991, 986, 987, 917
2026-12-26 15:49 UTC: 2026-12-26 15:49 UTC: claude/release-gather-13 at e26bc7383 pushed; next: revert 9cd068210, merge 979 10d57a15f, 992, 991, 986, 987, 917 --no-ff
2026-12-26 15:48 UTC: claimed. Next: the brief.

## Result

Done. Draft PR 999 (`claude/release-gather-13` at `af62f4ee5`, into `claude/release-v0`, on PR 994's `e26bc7383`). Not merged. Merge it after 972, 975 and 994. It replaces the six single PRs below.
Merged `--no-ff`, each at the commit its last review named: 979 `10d57a15f`, 992 `db9ba4fe2`, 991 `89ff64769`, 986 `1a96ec486`, 987 `1e09c1d15`, 917 `dc9d70a05`. None was left out.
979: 994's revert was itself reverted (`b432d74fc`), then 979's tip was merged. Against 979's own branch, eight files differ, and every difference comes from 994: #921's recycle removal and #924's `mayHaveMoved`. Nothing of 979 was lost.
Conflicts: in 992's lost-decoder test, 994's `answerAll` was kept. 991's restart test and 932's quiet-session test sit side by side in `transport.rs`. In `design.md`, 930's NOT SHOWN line sits beside 992's cache rule. The rest were dated lists in the line docs. No default and no result changed.
Mutants (measured, Node, this container): restoring the `tries` bound on owed work fails 2 downloader tests (979). Making `again()` never ask fails 2 (992).
Minors: 921 m2, 979 m1 and m2, 992 m2, 917 m1 and m2, 987 m-a, m-b, m2 and m3, and 988 m1–m5 were closed in place. The rest are answered one line each in the PR body. `network-change.md` §7 has a dated line saying #921 removed two arms' code. 917's 10 s against 15 s stays the owner's call.
Checks: CI is green on `af62f4ee5` (run 51972206087: gate product, lab and native, deploy, parts, gate-passed). Here (a cloud container), `gate.sh` stops at its prerequisites because there is no WASM build. Run by hand, these pass: the cargo tests (`series-server` with and without `telemetry`, `native-client`, `carrier`, `sender`), the client unit tests except the TS suites (no `npm install` here), the probe-page lab test, the comment budget (`downloader.js` trimmed by two lines), the line-doc sizes (native and transport trimmed) and the links (3 dead links from before). No new run.
For the owner: once 994 is in, this one PR adds six reviewed changes. When the network drops, the page keeps trying to reconnect, about once a second, for as long as it still owes pictures, instead of giving up after six tries. Pictures show slightly sooner, because the cache copies each one after it is on screen. When the server restarts, an open page notices at its next request instead of 30 s later. The rest is lab tools and studies.
