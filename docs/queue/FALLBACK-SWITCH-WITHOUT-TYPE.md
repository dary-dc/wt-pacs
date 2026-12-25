state: done
started: 2026-12-25 20:31 UTC
heartbeat: 2026-12-25 21:08 UTC
by: AoSsmuqK
outputs: claude/fallback-switch-without-type 6ed4935fe, PR 924 (draft into claude/release-v0)

## Resume

2026-12-25 21:08 UTC: Run 2 read: return 6/6 two sessions, release 6/6 one; results + design line pushed 045312774. Next: draft PR into claude/release-v0, line doc, size check on merged tree, done.
2026-12-25 20:57 UTC: Run 1 void (harness: return after the move), rows committed; fix pushed ee9333834, run 2 started on the push. Next: read run 2, rows, results in websocket-fallback.md, line doc, PR.
2026-12-25 20:41 UTC: Gate log pushed (prerequisites stop: no WASM pkg; touched steps green, 3 links pre-existing). Waiting on run 51844848687 (macos-15, macos-26); next: rows to lab/fallback-switch-without-type/rows/, results, line doc, PR.
2026-12-25 20:39 UTC: Protocol 6ab0d7884 pushed (websocket-fallback.md §Where the browser names no network); workflow pushed: read run of fallback-switch-without-type.yml on this branch, commit rows to lab/fallback-switch-without-type/rows/, results into the section, then gate, PR into claude/release-v0.
2026-12-25 20:35 UTC: b2866e5b2 pushed: mayHaveMoved() for online/offline/check; test fails 2 checks on release, 4 mutants fail. Next: WebKit behaviour via safaridriver workflow on macOS runner, then evidence doc, gate, PR.
2026-12-25 20:32 UTC: Claimed 20:31. Reading done: chose (b), online and a page's return count as a switch; (c) ruled out (Safari's probe reaches, then stalls again). Next: code in downloader.js + test with navigator.connection absent on claude/fallback-switch-without-type.
2026-12-25 20:31 UTC: claimed. Next: the brief.

## Result

Done 2026-12-25. Chose option (b): where no `navigator.connection` exists, `online` and the page's return (`check`) count as a switch alongside `offline` (`mayHaveMoved` in `downloader.js`, +13 −7, no flag). (c) is ruled out (*derived*): on macOS 15 the probe reaches and the page would stall again. (a) is kept only for a shown-page handover that fires nothing.
Test: `downloader.test.mjs` *a switch without a type* fails 2 checks on release `f238db911`; 4 mutants each fail.
WebKit (*measured*, behaviour only): Safari 27.2 on GitHub macos-15 and macos-26, loopback, a relay's silence or Safari's own stall, a minimized window as the return. `return` gave 2 WebTransport sessions and then the WebSocket in 6/6 rounds; `return-release` gave 1 in 6/6; `quiet` gave 1 in 6/6. `navigator.connection` was undefined in all 18 rows.
Misses: run 1 is void (harness: the return came after the move). In run 2, two macos-26 rows show a stray second UDP port (42 and 73 B, no session). The worker realm was not read.
Protocol `6ab0d7884`, run `51846967823`. Evidence: `websocket-fallback.md` §Where the browser names no network. Rows: `lab/fallback-switch-without-type/rows/`.
Gate: stops at its prerequisites here (no WASM pkg, wasm-pack not installed by rule); touched steps green; 3 unresolved links are release-v0's own. CI's gate did not run.
Nothing more is done here for the shown-page handover: it needs an iPhone, and no row of this queue may run on one.
In plain words: Safari and iPhones never tell the page which network they are on. A handover from Wi-Fi to cellular therefore looked like Safari's own stall, and it moved the reader to the slower backup connection for the rest of the study. Now a network coming back online, or the reader returning to the page, counts as a possible network change: the viewer reconnects on the fast connection first. On Safari for macOS 15 this costs at most one extra 3-second pause. A handover while the reader is looking at the page, with nothing reported, still moves them. Only a real iPhone can say whether that happens.
Owner: nothing to decide; review FALLBACK-SWITCH-WITHOUT-TYPE-REVIEW next.
