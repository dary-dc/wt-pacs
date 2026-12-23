state: started
started: 2026-12-23 06:24 UTC
heartbeat: 2026-12-23 06:26 UTC
by: DLWWwxLV
outputs: (none yet)

## Plan

Blind review (§Reviews, docs/queue-measure-2026-12-22.md) of `claude/viewer-in-app-shell` at 1451d22d2 (PR 716), base release-v0 2e57ee97a.
Decided: verdict only, nothing merged. Checks, simplest first:
1. Protocol pushed before the first counted run: b2b0bf444's date and its parent order against the counted runs' commits (3426e7a67, e2e6652ac); later in-place edits to the protocol read against the run they follow.
2. Rows are what the page says: every claim in §Results recomputed from the committed jsonl (verdict.py rerun, and an independent count).
3. Claims inside the fixtures (one demo series, simulator/emulator, behaviour only); no time quoted as a phone's.
4. Any arm below its best: the Android loopback-server workaround, iOS 18.6 cache, the emulator's paint off by 1.
5. Code: nothing in the product changed but the guard named (consumer.js, hooks.js); relay change and its test, mutants redone; workflow per §Rules (contents: read, pinned, own branch only); simpler forms.
Ends with "ready to merge: branch, commit" or fix rows (+ reviews) appended to the queue file. Findings: docs/queue/VIEWER-IN-APP-SHELL-REVIEW/findings.md.

## Resume

2026-12-23 06:26 UTC: 2026-12-23 06:26 UTC: protocol order and table checked; B1 (iOS 18.6 r3 again fill stalled 51/56, unreported) in findings.md. Next: code (relay test + mutants, product diff, workflow), Android paint Δ1 cause, then verdict + fix rows.
2026-12-23 06:24 UTC: claimed. Next: the brief.

## Result
