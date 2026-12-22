state: done
started: 2026-12-22 19:11 UTC
heartbeat: 2026-12-22 19:21 UTC
by: gkBmZbmR
outputs: claude/work-ledger c1cc9ab0a (findings); reviewed claude/replaced-decoder-group 574f52385, PR 659

## Plan
Blind review (queue-measure-2026-12-22 §Reviews) of PR 659, `claude/replaced-decoder-group` at 574f52385, against REPLACED-DECODER-GROUP's brief.
1. Diff read against the brief: one mechanism for (i) a replaced decoder and (ii) a stall's mid-group flush; at most one re-ask a failure; nothing outside the brief.
2. Claims rerun: the four new tests fail on 524e57ed0 and pass on the tip; the node suite green; the dispatch rig if the container runs it.
3. Mutants redone on the new lines (own set, not the author's list).
4. Simpler form looked for; docs lines checked against the code (CLAUDE.md comments/names/budget).
5. Gate as far as the container runs it, the rest named. Findings in docs/queue/REPLACED-DECODER-GROUP-REVIEW/findings.md; ends "ready to merge: branch, commit" or fix rows appended. Not merged.

## Resume

2026-12-22 19:18 UTC: 2026-12-22 19:18 UTC: dispatch rig (ts) 759/759 at tip, its new pins fail on base; probe: a keyframe-only loss marks the group regrouped, a later mid-group failure then fails unasked (B1, one-line fix checked). Rig looping 6 (/tmp/rv/tip6). Next: findings.md, fix rows, done.
2026-12-22 19:14 UTC: 2026-12-22 19:14 UTC: diff read; node suite green at 574f52385, 9 checks fail on 524e57ed0 with the new tests; 12 own mutants: 10 killed, M7/M8 (isReference's two side conditions) survive. Next: dispatch rig / gate as far as the container runs, docs read, findings.
2026-12-22 19:11 UTC: claimed. Next: the brief.

## Result

Done, one blocker: not ready to merge. PR 659, `claude/replaced-decoder-group` at `574f52385`, read blind against its brief; findings in `docs/queue/REPLACED-DECODER-GROUP-REVIEW/findings.md`.
Rerun (measured, this container): node suite green at the tip, 9 checks of the three new tests fail on `524e57ed0`; dispatch rig (ts, headless Chromium) 759/759 in 7 of 7 runs, its new pins fail on the base; downloader rig 52/52. 12 own mutants, 10 killed (M7, M8 on `isReference` survive: m1).
B1: `fromKeyframe` marks a group decoded-again even when called for its keyframe, re-asking nothing; a later mid-group failure (the stall case the brief targets) then fails unasked. Shown by `b1-probe.test.mjs`; a one-line fix (`if (isKey(index)) return;`) recovers it with the suite green.
m1-m5: isReference's untested side conditions; "once a group" is once a visit; design.md's rule carries history; a retracted sentence unmarked; exact counters double-count a re-decode.
Fix rows appended: REPLACED-DECODER-GROUP-FIX, REPLACED-DECODER-GROUP-FIX-REVIEW.
Fixtures and limits: node stand-in decoders; the rig's G8 AV1 set, ts client only; the -wasm rigs and the full gate not run (no transport WASM build here); no CPU throttle, no phone.
For the owner, in plain words: the change does what it says, a group of frames broken partway is decoded again once instead of staying blank, and its tests and the browser rig hold. One gap: if a decoder was lost while holding just the first frame of a group, the "once" is used up without anything being retried, so a later stall in that same group still blanks the rest. It is a one-line fix, queued with its review.
