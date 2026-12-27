state: started
started: 2026-12-27 05:15 UTC
heartbeat: 2026-12-27 05:15 UTC
by: uLRyT9ts
outputs: (none yet)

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
