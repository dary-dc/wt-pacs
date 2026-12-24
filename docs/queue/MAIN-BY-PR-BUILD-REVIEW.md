state: done
started: 2026-12-24 00:33 UTC
heartbeat: 2026-12-24 01:07 UTC
by: aYdwQS8Q
outputs: claude/release-main-by-pr-review, 367b67589 (gated) 89a5432e4; findings docs/queue/MAIN-BY-PR-BUILD-REVIEW/findings.md; ready to merge claude/main-by-pr 42aa9472b

## Plan
Decides: whether PR 784 (claude/main-by-pr 42aa9472b) is ready to merge into claude/release-v0, by §Reviews (code).
1. Brief vs build: design option (b) as written, the five names deploy.sh pulls, no rebuild, nothing outside the brief changed.
2. Claims rerun: name-main-images_test.sh at the tip; the five mutants redone, plus own ones (partial naming, release ref absent).
3. The PR body's eight required checks against the check names CI reports on claude/release-v0.
4. The merged tree's gate (owed by the build): merge onto claude/release-v0 in a scratch tree, run what this container can, and push the merge to claude/release-main-by-pr-review so CI's gate runs on it (§Merges); read that run.
5. Simpler form looked for. End "ready to merge: branch, commit" or fix rows appended.

## Resume

2026-12-24 00:57 UTC: 2026-12-24 00:57 UTC: findings.md pushed (no blocker; M1 required checks vs dynamic matrix, fix row MAIN-BY-PR-CHECKS-FIX + review appended at b33ea517c); waiting CI gate run 51474358051 gate (product). Next: put its result in findings RESULT_LINE, done
2026-12-24 00:46 UTC: 2026-12-24 00:46 UTC: local deploy tests, comment budget, line-doc size pass on the merged tree (gate --quick stops at prerequisites: no WASM build); CI gate run 51474358051 on 367b67589 in progress. Next: read it, write findings.md, done
2026-12-24 00:35 UTC: 2026-12-24 00:35 UTC: test reruns green at the merged tree; 9 mutants (5 redone + 4 own), 8 killed, 1 equivalent (rev-parse peel); 8 required-check names match CI's on release-v0 f893d7743; merge pushed to claude/release-main-by-pr-review 367b67589 for CI's gate. Next: local gate --quick --brief, read CI gate run on 367b67589, write findings
2026-12-24 00:33 UTC: claimed. Next: the brief.

## Result

Done, no blocker: PR 784 (claude/main-by-pr 42aa9472b) builds option (b) as the reviewed design and the brief write it; nothing outside the brief changed.
Rerun at the merged tree 367b67589 (claude/release-v0 f893d7743 + 42aa9472b, no conflict): name-main-images_test.sh 7/7, the deploy step's tests, comment budget and line-doc size pass; CI gate run 51474358051 green, every job.
Mutants: the build's five redone (same failing counts) and four more; 8 killed, 1 equivalent (the ^{commit} peel).
The eight required-check names in PR 784's body equal CI's check names on f893d7743.
M1 (read; theory for a matrix leg): gate-parts.sh makes gate (lab)/(native) only when their paths change; GitHub keeps a required check never reported "Pending" (quoted), so item 4 can wait forever on gate (lab) and lets gate (native) fail unlisted. Fix row MAIN-BY-PR-CHECKS-FIX and its review appended (one always() job over the legs).
m1-m3 (a partly named commit on a failed copy, deploy.sh's refusal names image.yml only, the show's sources one digest) in docs/queue/MAIN-BY-PR-BUILD-REVIEW/findings.md.
ready to merge: claude/main-by-pr, 42aa9472b.
In plain words: the job is right and every deliberate break of it was caught; before the ruleset click, the gate's required checks need one "all parts passed" job, else a check that never runs blocks the PR and one that is not listed can fail unseen.
Owner: apply the ruleset only after MAIN-BY-PR-CHECKS-FIX corrects item 4.
