state: done
started: 2026-12-27 05:15 UTC
heartbeat: 2026-12-27 05:17 UTC
by: uLRyT9ts
outputs: claude/work-ledger 73b58618d (findings); reviewed claude/shell-react-native 60ed4b3a9, PR 1006

## Plan

Decided: a blind review of `claude/shell-react-native` from the trial review's tip to FIX-2's `60ed4b3a9` (PR 1006), docs only.
(1) The diff: only §Trial, `docs/app/README.md`, the line doc and the iOS rows changed; nothing else.
(2) Each corrected sentence against the rows: rerun `docs/queue/REACT-NATIVE-SHELL-TRIAL-REVIEW/recount.py` on the branch's rows;
Android 96 of 96 `worst` 1 in both arms, iOS 0; the verdict reasoning against `client/viewer/check.mjs` 557 and the protocol.
(3) The iOS re-run: run 52020024786's jobs read by `gh api`, its committed rows recounted (12 visits, 56 of 56 exact, `worst` 0).
(4) The line doc within its size on a scratch merge onto `claude/app-docs-gather`; PR 1006's body.
Blocker: a sentence the rows refute, or a change outside the brief. Ends "ready to merge: branch, commit" or fix rows.

## Resume

2026-12-27 05:15 UTC: claimed. Next: the brief.

## Result

Done, no blocker: ready to merge: claude/shell-react-native, 60ed4b3a9 (PR 1006, into claude/app-docs-gather).
Findings: docs/queue/REACT-NATIVE-SHELL-TRIAL-FIX-2-REVIEW/findings.md. Only the brief's files changed.
Each corrected sentence checked against the committed rows by the trial review's recount.py (*measured*): Android 96 of 96
read-backs `worst` 1 in both arms over three runs, which client/viewer/check.mjs 557 fails; iOS 0 in every one; the
verdict follows the protocol's "fails in both: the plain shell's defect". Corrected in place, old text kept beside the fix.
iOS re-run: run 52020024786 attempt 2 green at 15e792c82; its artifact byte-equal to the committed rows; 56 of 56 exact,
32 read-backs `worst` 0. Line doc 12 287 bytes on a clean scratch merge onto claude/app-docs-gather. Docs only: gate not
run, CI starts no run on docs. Minors, no fix row: m1 the tip run's Android rows (also 32 of 32 `worst` 1) not committed;
m2 "in places" in the plain words is unmeasured (rows carry only the worst); m3 PR 1006's body omits the iOS re-run.
Fixtures: API 36 emulator (SwiftShader) and iOS 18.6 simulator on GitHub's runners, demo set dbts_a1, behaviour only.
In plain words: the correction says what the recorded results show. On the Android emulator the picture was one shade
off the decoded one in every check, in the plain app and in React Native alike, and the page now calls that a failure
that is not React Native's. The iPhone run that had failed to start really did pass when run again. Nothing blocks the merge.
