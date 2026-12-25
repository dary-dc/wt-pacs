state: started
started: 2026-12-25 18:52 UTC
heartbeat: 2026-12-25 18:52 UTC
by: dR6LXPzf
outputs: (none yet)

## Plan

From `claude/release-gather-9` `1e306505f` (PR 892 not merged; reviewed ready by SETTINGS-OWNERS-ENDED-REVIEW) on `claude/release-gather-10`.
1. Merge `--no-ff`, each at its reviewed commit: 894 `1fd30a51b` (touches controller/view, before 895), 895 `32f265844`, 887 `334b563c9`; conflicts as the union, named.
2. `scripts/settings-owners.txt`: drop the rows of settings 894/895 remove; the settings guard green.
3. 887's m1: the notice is not shown in the app's own web view; the simplest test (the page learns it runs in the app the way the app already says so), mutated.
4. PR 839 absent, `--hold-sessions` present; line docs within size; `scripts/gate.sh --brief`; draft PR into `claude/release-v0`; CI's gate read by run number.
5. PR body opens with what a reader sees change. Result with the plain-prose explanation.

## Resume

2026-12-25 18:52 UTC: claimed. Next: the brief.

## Result
