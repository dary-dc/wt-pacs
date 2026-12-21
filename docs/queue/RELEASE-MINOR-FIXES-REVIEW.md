state: blocked
started: 2026-12-21 14:28 UTC
heartbeat: 2026-12-21 14:31 UTC
by: euDHcyq2
outputs: findings docs/queue/RELEASE-MINOR-FIXES-REVIEW/findings.md; PR 580 not merged; fix rows appended

## Plan

Decided: a blind merging review of PR 580 (`claude/release-minor-fixes`) into `claude/release-v0`, by the file's §How these rows land.
1. Diff against `claude/release-v0`'s merge base: every change maps to one item of RELEASE-MINOR-FIXES's brief (m1, m3, m4; RBC m1-m3; transport.md); anything else is a finding.
2. Each new test re-mutated here (break the code, watch it fail) where the container can run it; each doc pointer resolved.
3. Comment budget and `scripts/gate.sh` (as far as the container runs; skipped steps named) on the merged tree; CI on the PR read.
4. No blocker: merge `--no-ff` into `claude/release-v0`, push, read that push's CI green; PR commented and closed. A blocker: append the FIX rows (fix loop), not merged.
Checked by: findings in `docs/queue/RELEASE-MINOR-FIXES-REVIEW/findings.md`.

## Resume

2026-12-21 14:30 UTC: 2026-12-21 14:50 UTC: diff read, node tests and 4 mutants run on 22729b828; CI gate red (docs/lines/release.md 12 498 bytes > 12 288): blocker B1. Next: findings.md, append RELEASE-MINOR-FIXES-FIX and -FIX-REVIEW, done blocked
2026-12-21 14:28 UTC: claimed. Next: the brief.

## Result

Blocked by B1, sent to the fix loop: PR 580 (`claude/release-minor-fixes` `22729b828`) not merged.
B1: the PR's three lines take `docs/lines/release.md` to 12 498 bytes, over the gate's 12 288; CI's `gate` on `22729b828` fails there (run 50818725061) and stops, so the PR's new browser checks never ran in CI. `gate` on `claude/release-v0` `0318beb2d` is green.
m1: the runs the row's result reports (lab check ok, 10 failures without the pose, 32 804 bytes, the mutants) have no raw rows committed.
Otherwise the PR does what its brief asks and nothing else: the node tests pass and each of three mutants re-run here fails them; the doc pointers resolve; comment budget ok.
Appended: RELEASE-MINOR-FIXES-FIX (trim the line doc, read CI green past the telemetry step) and RELEASE-MINOR-FIXES-FIX-REVIEW (merging). Findings: `docs/queue/RELEASE-MINOR-FIXES-REVIEW/findings.md`.
Not run here: the browser checks (need built servers and nginx); `scripts/gate.sh` stops at the WASM prerequisite in this container. No line doc changed: the output branch is not this row's.
Fixtures: node unit tests only; the PR's are the grey 16-bit series in 3 and 24 frames, headless Chromium, loopback, nothing timed.
For the owner: the fixes themselves look right; one line-doc file grew past the size limit the checks enforce, so the automatic checks went red before testing the rest. A small fix row trims it, and its review merges.
