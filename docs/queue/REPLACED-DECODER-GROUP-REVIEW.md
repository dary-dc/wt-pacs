state: started
started: 2026-12-22 19:11 UTC
heartbeat: 2026-12-22 19:18 UTC
by: gkBmZbmR
outputs: (none yet)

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
