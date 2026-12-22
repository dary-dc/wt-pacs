state: done
started: 2026-12-22 14:55 UTC
heartbeat: 2026-12-22 15:02 UTC
by: b9fw9Koe
outputs: docs/queue/NATIVE-HARNESS-CLOSE-FIX-REVIEW/findings.md; ready to merge claude/native-switch-harness 8cf66ed85 (PR 615)

## Plan
Decides: whether `claude/native-switch-harness` `8cf66ed85` (PR 615) closes NATIVE-HARNESS-CLOSE-FIX's brief: run.rs's close-before-dial fixed, a test that fails first, the client built in CI with its checksum. Blind: written by 4ZQrZsWy, reviewed by b9fw9Koe.
1. Diff `33756f7cc..8cf66ed85`: only the fix, its test, the workflow, line doc; nothing else changed; compare with `3cf8ed38b` on `claude/native-switch-emulated` (the simpler form looked for).
2. Rerun: the test at `4d12ed89b` (test only) fails; at `8cf66ed85` `cargo test -p switch-client` passes, the new test repeated.
3. Mutants redone: close-before-dial restored; old closed at once; kept frames asked again; `still_assigned` constant. Each must fail the test.
4. CI: the workflow's rules (push to own branch, contents: read, pinned actions, no secret); both runs' logs give the sha256 quoted.
5. Findings in `docs/queue/NATIVE-HARNESS-CLOSE-FIX-REVIEW/findings.md`; end "ready to merge: branch, commit" or fix rows. Not merged.

## Resume

2026-12-22 15:01 UTC: test at 4d12ed89b fails 3/3 (run.rs:560); mutants M1 close-before-dial, M2 old closed at once, M3 kept asked again, M4 fill keeps nothing, M5 close regardless of paid, M6 make-before-break skipped: all killed; closed-only form 6/6 pass here. Next: still_assigned mutants, CI runs, findings
2026-12-22 14:58 UTC: diff 33756f7cc..8cf66ed85 read (a faithful port of 3cf8ed38b plus a close row); at 8cf66ed85 cargo test -p switch-client 25 passed, the new test 10/10. Next: 4d12ed89b fails, mutants M1-M4 + still_assigned, CI runs, findings (worktree /tmp/wt-rev)
2026-12-22 14:55 UTC: claimed. Next: the brief.

## Result

Done: blind review of `claude/native-switch-harness` `33756f7cc..8cf66ed85` (PR 615). No blocker. Ready to merge: `claude/native-switch-harness`, `8cf66ed85` (not merged here).
* Scope: the fix is `claude/native-switch-emulated` `3cf8ed38b` line for line, adapted to `Path`, plus a `close` row; nothing outside the brief.
* Test first: at `4d12ed89b` the new test fails 3/3 (run.rs:560). At `8cf66ed85`: `cargo test -p switch-client` 25 passed, the new test 10/10 (this container, x86_64 loopback, no phone, no emulator).
* Mutants redone, all killed: close-before-dial, old closed at once, kept frames asked again, fill keeps nothing, close regardless of paid, make-before-break skipped; `still_assigned` constant true/false.
* CI: the workflow keeps this file's rules (own branch, contents: read, pinned, no secret); runs 51086276713 and 51086969229 give the same sha256 `e96136e5…a9a5e1`, as claimed.
* Minor m1 to m4 (an inherited double ask on a second change, the `close` row's meaning after a peer close, the 3-in-6 flake not reproduced, the libandroid claim not in the CI log): `docs/queue/NATIVE-HARNESS-CLOSE-FIX-REVIEW/findings.md`. Line doc not touched: a review pushes no output branch.
For the owner: the fix works as described. When Wi-Fi appears beside mobile data, the phone test tool now opens the new connection first and lets the old one finish what it started. The test failed before the fix, passes after it, and catches six deliberate breakages. Nothing has run on a phone or emulator yet.
