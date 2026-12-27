state: done
started: 2026-12-27 21:05 UTC
heartbeat: 2026-12-27 22:11 UTC
by: MfkoLcVt
outputs: claude/route-a-process-gone, ed2e2f31e, PR 1077

## Resume

2026-12-27 22:08 UTC: Run 52175369409 (a9602d9f7) counted: iOS fill kills at 28, 30, 17 of 56 sent; all re-sent after; rounds 2-3 no slice stored before death so none asked back (recovered timed out, page painted 18/56 life 1). Rows committed. Next: page table/prose/verdict/Result, docs/app/README.md l.253, docs/lines/app.md, check_links, size step, PR 1077 body, done.
2026-12-27 21:59 UTC: Waiting on iOS run 52175369409 (a9602d9f7). Next: download gone-ios, gone_read.py, commit rows, correct the page, docs/app/README.md l.253, docs/lines/app.md.
2026-12-27 21:38 UTC: Run 52171554385 (b71338bdd): every iOS kill still after all 56 (kill 9-47 s after the first frame); rows kept in 52171554385/. a9602d9f7 [ios]: no simctl call or grep -q pipe between frame and kill, match time logged. Next: read run on a9602d9f7; if still late, the page says iOS in-fill unshown.
2026-12-27 21:17 UTC: a7e9afa35 m3 m4 text; iOS run 52171554385 on b71338bdd in progress. Next: when completed, download gone-ios artifact, commit rows, run gone_read.py, correct the iOS fill cells, round-1 prose (m5 too), verdict, the 27 of 27 in the page and docs/app/README.md l.253, docs/lines/app.md.
2026-12-27 21:06 UTC: 57e8cb63f amendment pushed before the run; b71338bdd [ios] driver kills WebContent on the relay's first frame, reader counts frames at the kill. Next: read the route-a-process-gone iOS run on b71338bdd (gh api repos/dary-dc/wt-pacs/actions/runs?head_sha=b71338bdd...), commit rows under docs/app/evidence/route-a-process-gone/<run>/, correct the iOS fill cells, round-1 prose, verdict, Result's 27 of 27, docs/lines/app.md; m3 m4 m5 text.
2026-12-27 21:05 UTC: claimed. Next: the brief.

## Result

Done 12-27: B1 and m1-m5 closed on `claude/route-a-process-gone` `ed2e2f31e`, PR 1077 (into `claude/app-docs-gather`) updated, not merged.
B1: `ios/gone.sh` kills `WebContent` on the relay's first "to the page: frame" of the page life; §3's iOS fill cell amended before the rerun at `57e8cb63f`, old words quoted. Run 52171554385 (`b71338bdd`) not counted: kills still after all 56 (a `simctl` call sat between the frame and the kill), rows kept. Run 52175369409 (`a9602d9f7`, iOS 26.2 simulator, `recover=on` 3 rounds and the mutant) counted (*measured*, `gone_read.py` over the relay log): 28, 30, 17 of 56 sent at the kill; the dead life's 31, 33, 18 all sent again after; mutant killed at 20, blank. Back: 3 of 3 a new page; 1 of 3 asked the stored slice back, in 2 (deaths 1.4 and 2.9 s after the first frame) none was stored yet and the page opened as a first visit (*derived*, `Shell.swift` `gone()`). Rest, memory, app as before, 3 of 3.
Corrected in place: the page's table, round-1 prose (old words quoted), verdict and plain words; `docs/app/README.md`'s row; ROUTE-A-PROCESS-GONE's Result. `docs/lines/app.md` carried no figure of this arm (unchanged; at its 12 288-byte limit).
m1 cells changed after the protocol named and quoted; m2 the Android mutant's crash lines committed (`52166268888/mutant-crash.txt`), the reader says its app id is unread; m3 the count named as rings opened, a held ring *read*; m4 the carrier's path in full; m5 the page's own redial seen twice, cause unread.
Checked: `check_links.py` on the merged tree, 3 unresolved, the same 3 as the base; comment budget ok; line docs within size. Local gate `--quick --no-browser` stops at its prerequisites (WASM client unbuilt, log on the ledger); CI's gate not run (PR not into `claude/release-v0`).
No new action for the re-sent iOS frames: a page dead seconds into its first fill has written none to the cache, which writes only checked frames (*derived*, `docs/client/design.md` §Rules); the same cost as Android's, already named.
Fixture limits: simulator only, every death forced; no jetsam limit; 56-frame `dbts_a1`.
For the owner: on iPhone the page is now crashed while pictures are still arriving, as the reviewer asked. The app still comes back each time; if it dies in the first seconds, before it has remembered a picture, it opens the study from the start, and the pictures it had received are downloaded again.
