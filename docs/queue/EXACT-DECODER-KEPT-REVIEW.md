state: done
started: 2026-12-26 21:33 UTC
heartbeat: 2026-12-26 21:42 UTC
by: x6kHGKxG
outputs: docs/queue/EXACT-DECODER-KEPT-REVIEW/findings.md at b182c9e91; reviewed claude/exact-decoder-kept 3b1d81a37 (PR 1032, no commit); EXACT-DECODER-HANG rows appended

## Resume

2026-12-26 21:39 UTC: 21:38 UTC: suite green at 3b1d81a37; 6 brief mutants each fail; found: decoder-read move untested (m1), hung exact decoder never armed (F1, pre-existing), never-up exact decoder (m2). Next: gate --quick, findings.md, fix rows.
2026-12-26 21:34 UTC: 21:45 UTC: claimed; review worktree /tmp/claude-0/rv at 3b1d81a37; suite green. Next: mutants (T3 guard, T4 respawn, held on done only, F3 drop), scope check.
2026-12-26 21:33 UTC: claimed. Next: the brief.

## Result

Done 12-26: a blind review of `claude/exact-decoder-kept` `3b1d81a37` (PR 1032) found no blocker. **ready to merge: claude/exact-decoder-kept, 3b1d81a37** (not merged, as the row says).
Rerun (measured): the four exact tests pass in `downloader.test.mjs`, and so do all 30 tracked client Node suites. Under `DEFECTS=1` only T1 and T2 fail, which are DIAL-ONE-SESSION's.
Mutants redone (measured): removing T3's guard, T4's exact block, the respawn, the failing of held frames, or F3's drop each makes a test fail. So does emptying `held` on `done` only (frame 10 is failed twice).
Scope: nothing outside the exact decoder changed, and no simpler form was found.
Gate: stops at its prerequisites (no `wasm-pack`; nothing installed). No check-run was found on the commit, so CI did not run.
Findings (`EXACT-DECODER-KEPT-REVIEW/findings.md`, probes in `probes.diff`):
F1 was there before this branch. A hung exact decoder is never replaced, because `askExact` never arms the decode deadline. A probe shows it fails (measured, stand-in).
m1: moving the decoder read after the wire wait is right but untested. A test for it is written and was seen failing on the mutant.
m2: an exact decoder that never came up strands its frames (probe fails, stand-in). How a reader would meet it is theory.
Action: EXACT-DECODER-HANG and its review were appended (one-line `arm`, one-line `d.lost` check, the three tests).
Fixtures: Node 22 with a stand-in transport and stand-in decoders. No browser, phone, network or time. Line doc not touched (a review, no branch of its own).
For the owner, in plain words: the fix for full-quality frames that fail or crash is correct and can be merged. One more case was found: a decoder that freezes without crashing can still leave a frame waiting forever. A small follow-up row has been queued for it. Nothing is asked of you.
