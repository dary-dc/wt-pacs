state: done
started: 2026-12-27 19:56 UTC
heartbeat: 2026-12-27 20:13 UTC
by: 2wEVCx6T
outputs: claude/iphone-named-buffer-live, 160eeb6ed, PR 1074

## Resume

2026-12-27 20:07 UTC: all of B1, B2, m1-m3 pushed c82b8a756; next: gate --brief --log into /tmp/wt-ledger/docs/queue/IPHONE-NAMED-BUFFER-LIVE-FIX/gate.log, scratch merge onto claude/app-docs-gather for line-doc size, PR 1074 body, ledger done
2026-12-27 20:06 UTC: run 52163219143 done, rows at 923257ac8: scheme 1.12 ms/MiB (was 3.00), buffer loop16 1.19; stale mutant A/A as predicted; next: restate table/P7/P8/verdict/owner text and the 3.00 copies
2026-12-27 19:59 UTC: B1, m1, m3 text pushed 53046e0e6; run 52163219143 (79a59ef93) in progress; next: its artifact into docs/app/evidence/iphone-memory-doors/runs/52163219143-79a59ef93-ios27/, restate table/P7/P8/verdict/owner text and 3.00 in leanest-link, routes-compared K-c2, docs/app/README
2026-12-27 19:57 UTC: amendment 41f25f202, frame-once + stale mutant 79a59ef93 pushed; counted run 52163219143 running; next: B1/m1/m3 text while it runs, then gh api runs/52163219143 artifacts -> runs/52163219143-79a59ef93-ios27/, restate table/P7/P8/verdict/owner text and 3.00 copies
2026-12-27 19:56 UTC: claimed. Next: the brief.

## Result

B1, B2, m1–m3 closed on `claude/iphone-named-buffer-live` at `160eeb6ed` (PR 1074 updated, not merged).
B2: the doors app builds the scheme's frame once at start (per-request fill removed); `stale` mutant added. Amendment `41f25f202` (P8) pushed before counted run 52163219143 at `79a59ef93` (iOS 27.2 simulator, WebKit 8625.2.8.10.7, one `xcode-27` runner, five rounds, 1 MiB; raw rows committed).
*Measured*: the scheme costs 1.12 ms a MiB, the buffer's string through `loop16` 1.19, rounds overlapping: a tie, not 0.4×. P7 holds by a clock step; P8 refuted (the old 3.00 held about 1.9 ms of the app's fill, *derived* across two jobs). `stale` reads A before, held A, fresh A, as predicted; every behaviour row as before.
Restated, old words quoted: the table, P7, the verdict, the owner's text, `leanest-link-on-the-iphone.md`, `routes-compared.md` K-c2 (`docs/app/README.md` quotes no figure).
B1: the link's rule is a read-only mapping whose start and length are multiples of `vm_page_size`: live on 625 (*measured*), the only span `wrapMapWithZeroedEdges` shares at `WebKit-7626.1.17.10.8` (*derived*, quotes rechecked at both tags); unaligned: live on 625, a snapshot from 626 by source. In the verdict, the link, §Doors and `link-share-or-pass.md`.
m1: 8625 ↔ 7625 from the tag's `Version.xcconfig`, *derived*. m3: the table's caption says its parts are separate medians.
Gate: `--parts lab --quick --no-browser` green; the full gate stops at its prerequisites (no built WASM client in this container); CI did not run. The line doc was trimmed to 12 258 bytes on the merged tree.
For the owner: on the simulator, iOS 27's shared memory is no faster than the app's present scheme once the test app stops rebuilding each picture; what it still saves is a copy, not time. A shared region must start and end on page boundaries, or the next WebKit silently hands the page a stale copy. Nothing for you to decide; the fix's review is next.
