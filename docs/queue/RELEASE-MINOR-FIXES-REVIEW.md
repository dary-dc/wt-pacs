state: started
started: 2026-12-21 14:28 UTC
heartbeat: 2026-12-21 14:30 UTC
by: euDHcyq2
outputs: (none yet)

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
