state: done
started: 2026-12-22 21:45 UTC
heartbeat: 2026-12-22 21:49 UTC
by: SAxDgdaE
outputs: claude/stall-from-oldest-ask, cbf18c58d, PR 668

## Resume

2026-12-22 21:49 UTC: m1 pushed d56f88b23: dispatch rig TS 758/758, mutant A2 757/758. Next: gate --brief log, line doc, PR 668 body, done
2026-12-22 21:45 UTC: B1 pushed 1b9e2b0a3 (13 starts per arm in the rows, not 11). Next: m1 clause in client/contract/dispatch-rig.ts, mutant A2, rig run
2026-12-22 21:45 UTC: claimed. Next: the brief.

## Result

Done on `claude/stall-from-oldest-ask` (PR 668, draft, into `claude/release-v0`), tip `cbf18c58d`; the code is unchanged.
B1 (`1b9e2b0a3`): `stall-at-a-reading-pace.md`'s owner paragraph and the verdict's `dark` line are corrected in place. They no longer give the start failures as the release's. The rows (*measured*: `dark-first.txt` 6 rounds, `dark.txt` 7) give 13 starts per arm, not the 11 the brief says. `release` hung silently in 5 of 13 (rounds 2 and 4, then 1, 3 and 4); `built` hung in 0 of 13 and failed outright in 1 of 13 ("Opening handshake failed."). The cause is not found, and the release arm's `worker.js` was made by hand and never committed. The 66 s against 155–198 s figure stays, limited to fills that completed.
m1 (`d56f88b23`): `aPauseWithNothingOwedIsNotSilence` is in `client/contract/dispatch-rig.ts` as the findings wrote it. The dispatch rig over the TS client passes 758/758. Mutant A2 (`owedSince` never cleared: `return void (owedSince = 0)` changed to `return` in `downloader.js` `watch`) gives 757/758, failing this clause with 2 dials; reverted. `comment_budget.sh` ok.
Not run: the WASM client rig and the whole gate. Its prerequisites step stops on the missing WASM client build (no wasm-pack in this container); the log is `docs/queue/STALL-FROM-OLDEST-ASK-FIX/gate.log`. The branch has no CI run.
Fixtures: the rig's fake transport in headless Chromium, TS client only, one container; the rows were recounted, not rerun.
For the owner: the page used to say the old viewer failed to start in 3 of 7 tries on the blacked-out link. That is not shown. On both runs the old copy in the test rig hung at the start in 5 of 13 tries and the new one in none, though the new one failed outright once. The change does not touch how a viewer starts, and the old copy was assembled by hand, so the cause may be the rig's. The page now says this. The finding that the new viewer finishes in about a minute against about three stays, for loads that completed. A new test checks that a reader who pauses with nothing outstanding does not get a needless reconnect.
