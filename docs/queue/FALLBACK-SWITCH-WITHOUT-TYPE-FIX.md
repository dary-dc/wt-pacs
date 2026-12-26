state: done
started: 2026-12-26 09:16 UTC
heartbeat: 2026-12-26 09:52 UTC
by: NbiGWDfN
outputs: claude/fallback-switch-without-type, f8dee678c, PR 924

## Resume

2026-12-26 09:52 UTC: f8dee678c pushed; result drafted; waiting on CI gate (product) for f8dee678c, then ledger.py done
2026-12-26 09:35 UTC: f8dee678c pushed (fix 8709f5cd2, line 67886b643, release 2c2fc1849 merged in); rows in docs/queue/FALLBACK-SWITCH-WITHOUT-TYPE-FIX/; next: PR 924 comment, done
2026-12-26 09:23 UTC: 8709f5cd2: 22 leaking tests end their decodes (answerAll); next: 10 runs, mutants, line doc, PR 924 comment, done
2026-12-26 09:16 UTC: claimed. Next: the brief.

## Result

Done. `claude/fallback-switch-without-type` `8709f5cd2` (the fix, test file only), `67886b643` (line doc), `f8dee678c` (release-v0 `2c2fc1849` merged in: PR 924 conflicted on the suite's closing line since PR 912; both kept). PR 924, draft.
Fix, plan option (1): 22 tests whose worlds left decodes owed now end them with one helper, `answerAll(made)` (every frame a live stand-in decoder holds is finished); three tests' own never-answering stand-ins became `keepingDecoders()`; `downloader.js` unchanged. Measured, a 4-core cloud container, Node 22.24.0, behaviour only:
* The release's suite (`2c2fc1849`, and `f238db911`) with an 11 s wait before its exit: 19 failed, 33 decode deadlines fired. The branch, and the branch merged onto the release: 0 failed, 0 fired.
* The branch's suite 10 runs in a row: 10 green, 0 FAIL, 12.7-12.8 s each (this host only).
* Each repaired test mutated (its `answerAll` removed) under the 11 s wait: 22 of 22 fire their deadlines (1-3 each); 4 of them also fail the suite's guard (1, 2, 5, 11 checks: the 19). The other 18 fire a deadline the guard does not count (a decoder replaced, nothing failed to the page).
* Fixture limits: the deadline is the default 10 s; the wait harness and rows are `docs/queue/FALLBACK-SWITCH-WITHOUT-TYPE-FIX/` on `claude/work-ledger`. The three converted tests were not separately mutated against `downloader.js`; their claims count the same dispatches.
* Gate: `scripts/gate.sh --quick` stops at its prerequisites here (no WASM pkg); comment budget ok; line doc 12 287 bytes on the merged tree. CI on `f8dee678c`: gate (product), gate (lab), parts, deploy all success.
Minor for the minors' row (m5): the suite's guard counts only a frame lost twice; a deadline that only replaces a decoder passes it unseen (the 18 above).
Plain words: the downloader's tests left fake decoders waiting on frames nobody would ever answer; their 10-second timers kept ticking after each test, and the suite passed only by exiting before they rang. Each test now answers its own decoders before it ends, so the suite's result no longer depends on how fast the machine is.
