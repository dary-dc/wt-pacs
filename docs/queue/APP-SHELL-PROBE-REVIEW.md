state: started
started: 2026-12-21 14:49 UTC
heartbeat: 2026-12-21 14:50 UTC
by: E64Q73W3
outputs: (none yet)

## Plan

Decided: a blind review of `claude/app-shell-probe` (PR 584) at its done tip, read before its author's Result.
1. Read every file under `lab/devices/app-shell-probe/` and the PR's other changed files whole (the diff against `claude/release-v0`).
2. Redo the build from its README alone in this container (SDK and Gradle as the README says); run its unit tests; one mutant per test.
3. Rerun the desktop Chromium smoke the README gives.
4. Match the page's checks against APP-SHELL-PROBE-THEORY's pre-registered list (`claude/app-shell-probe-theory`, the dated section of
   `docs/native/evidence/app-shell-options.md`): each check present, measured as the theory defines it, its refuting result reachable.
5. Rules: CLAUDE.md names and comment budget, public-repo hygiene, the brief's *Rules out* (no product code, no server change).
Findings as B (blocks), M (should fix), m (minor), each with file:line and how it fails; not merged.
Ruled out: running on a phone (a later local session).

## Resume

2026-12-21 14:50 UTC: 14:58 plan pushed; code read whole at 5b1e7a76b (worktree /tmp/probe); draft findings: I3/W2/S1 not runnable, port slice copy, EchoServer EOF crash. Next: build from README (SDK to $HOME/android-sdk, gradle assembleDebug testDebugUnitTest), smoke.mjs, mutants.
2026-12-21 14:49 UTC: claimed. Next: the brief.

## Result
