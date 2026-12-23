state: done
started: 2026-12-23 09:31 UTC
heartbeat: 2026-12-23 09:47 UTC
by: wHKwTefK
outputs: claude/safari-paint-hold 33a0ae081, PR 731

## Resume

2026-12-23 09:47 UTC: 33a0ae081 pushed: §13 refuted (restored context holds again, 4 of 4), pages corrected. Next: scratch-merge size check, PR 731 body, ledger done
2026-12-23 09:36 UTC: ac9ab64a1 pushed (M2 in §8, m1 in §9). Waiting on run 51299294269 (8cb166661); next: gh run artifacts to rows/restore-1/<image>/, beat_summary+held_summary, §13 result, §9/§11/§12/design.md per result, line doc, PR 731 body
2026-12-23 09:35 UTC: 8cb166661 pushed: §13 pre-registered (arm after-restore vs 500ms), M1 test, m2 probe, m3 reset removed; next: wait for safari-paint-hold run on 8cb166661, commit rows to rows/restore-1/, read §13, then M2/m1 text fixes in §8, §9, §12, design.md
2026-12-23 09:31 UTC: claimed. Next: the brief.

## Result

Done: `claude/safari-paint-hold` `33a0ae081`, draft PR 731 updated (into `claude/safari-stepping-stall`, not merged).
B1 measured, not scoped: §13 pre-registered at `8cb166661` before run 51299294269 (both macOS images, `after-restore` interleaved with `500ms`, 2 rounds each, seed 1224, beat.js; rows `lab/redial-after-drop/rows/restore-1/`). **Refuted**: after the restore's repaint, the next step paints and Safari's view worker is silent 15.03–15.53 s, 4 of 4; six of seven steps unpainted, the last frame 12.6–15.3 s late. §9, §11's rule, §12 and `design.md` corrected in place.
M1: `view-worker.test.mjs` case with a stub painter (restore repaints the current frame, `same: false`); both mutants caught. M2: §8 and `design.md` say the loss follows 0–0.52 s after the worker runs; the hand-off labelled derived. m1: `beat_summary.py` counts draws from the last beat before the loss; 8 of 8 in `one`, 16 of 16 Safari rounds, 0 of 8 before the handler; `beats.txt` regenerated. m2: odd-width restore probe, alignment mutant caught. m3: `prepare()`'s redundant `cached` reset removed (`check.mjs` passes); `lastPainted = null` kept, now guarded by M1's test.
Fixtures: GitHub macOS runners (virtual GPUs), Safari 27.2, 80 copies of one 16-bit grey frame on loopback; behaviour only, no time quoted as a reader's. Gate not run here (WASM prerequisite missing); line docs within size on the merge into the base.
For the owner: on the test Macs, Safari freezes our viewer about 15 seconds after it draws a picture. The recovery we added does bring the picture back, but the freeze comes again at the next picture, every time we tried, so a reader stepping through frames there would wait about 15 seconds every picture or two. The recovery alone is not a fix; the image hand-off (the proposal that stopped the freezes on a test page) is the only fix found.
Owner decision: SAFARI-BITMAP-HANDOFF is held on the premise that the restore bounds the runners' wait, which §13 refutes; release it (design first, structural) or keep it held for your Mac or iPhone check.
