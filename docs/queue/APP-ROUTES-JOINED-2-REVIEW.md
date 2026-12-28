state: done
started: 2026-12-28 15:37 UTC
heartbeat: 2026-12-28 15:43 UTC
by: n3siv9FT
outputs: review of claude/app-routes-joined-2 4fc5afbd29 (PR 1094): one blocker (B1), not merged; findings docs/queue/APP-ROUTES-JOINED-2-REVIEW/findings.md; APP-ROUTES-JOINED-2-FIX appended

## Plan

Review only; no code written, not merged. Each check against `claude/app-routes-joined-2` at the reviewed tip:
1. Tips: every PR's head at its review's commit (review status files), each the second parent of a `--no-ff` merge; none moved since.
2. Absent: no commit of PR 1090 or 1071 is an ancestor of the tip.
3. The crossing: rerun the carrier's tests; mutate `ringReset` to keep the dead life's places and the held count; the new test must fail.
4. Pages: each corrected sentence (README A row, §Results, decision, routes-compared, the 1.29 and 1.05 figures) traced to its source page/run.
5. Kit: run 52317762382's head commit is 6406546b0; `git diff --stat 6406546b0 <tip>` touches only documents; sums read from the run.
6. Merge resolutions read where 1076/1078/1082 and the relay port meet; simpler form looked for.
Ends "ready to merge: branch, commit" or fix rows appended with their reviews.

## Resume

2026-12-28 15:42 UTC: 16:35 pages traced (1.29 x to run 52184899878 at its page; debug build to build.sh's assembleDebug in the S23 kit 0d1ee9877f); budget ok, links 3 unresolved as base, line doc 12 216 B. Next: gate --quick attempt at the tip, then result + fix row for the stray lib.rs.orig.
2026-12-28 15:40 UTC: 16:22 merges read: relay port tests 4/4, whole-envelope.patch fails the three; found a stray lab/loopback-relay/src/lib.rs.orig (443 lines) committed by the 1084 merge 29899bbb42. Next: pages traced (README, decision, routes-compared, iphone pages).
2026-12-28 15:39 UTC: 16:10 check 3: carrier 24/24 rerun; mutant 'reset zeroes used/next but keeps the dead held deque' fails only the crossing test (line 859), 'reset keeps all' fails it and the old reset test. Next: 1082's page-side held count vs the reset, then pages.
2026-12-28 15:38 UTC: 15:58 check 5 passes: run 52317762382 at 6406546b0 (success), tip differs only in docs, both APK sums recomputed from the artifact match. Next: the crossing test's mutant in a worktree at 4fc5afbd29.
2026-12-28 15:38 UTC: 15:50 checks 1-2 pass: 18 merges' second parents = each PR's head = its review's commit (1069 at 602b2245ec inside 1070); no commit or patch of 1090/1071 in the tip 4fc5afbd29. Next: kit run 52317762382 head and diff 6406546b0..tip, then the crossing's mutant, pages.
2026-12-28 15:37 UTC: claimed. Next: the brief.

## Result

Done 12-28, one blocker, not merged: `claude/app-routes-joined-2` at `4fc5afbd29` (PR 1094). Findings: `docs/queue/APP-ROUTES-JOINED-2-REVIEW/findings.md`.
Held: all 18 merges' second parents are the PRs' heads and their reviews' commits (1069 inside 1070), none moved; nothing of 1090 or 1071 by ancestry or patch.
The crossing's test, rerun (24/24) and mutated: a reset that keeps the dead life's held places but frees their bytes fails only the new test; the relay's three tests fail under `whole-envelope.patch`.
Pages traced: the debug build to the S23 kit's `assembleDebug` (run 51986699115), the 1.29 × to run 52184899878; no uncorrected figure left in docs/app, docs/native, docs/client.
Kit: run 52317762382 at `6406546b0`, only docs differ to the tip; both APK sums recomputed from the artifact match.
B1: merge `29899bbb42` commits `lab/loopback-relay/src/lib.rs.orig` (443 lines, the pre-port `lib.rs`, a patch backup) that no tip has. APP-ROUTES-JOINED-2-FIX (`git rm` it) and its review appended; the kit is unaffected.
m1: the transport contract did not run here or for the worker (no wasm package, nothing installed); owed on the gather's CI.
In plain words: the joined app branch is what it says, every reviewed piece exactly as reviewed, the new test really catches the bug it was written for, and the phone kit is the one built from this code. One leftover backup file slipped into a merge; once a small row deletes it, the branch is ready to merge.
