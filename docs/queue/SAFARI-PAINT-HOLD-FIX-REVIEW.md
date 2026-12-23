state: done
started: 2026-12-23 09:22 UTC
heartbeat: 2026-12-23 09:28 UTC
by: LuJzvCfa
outputs: docs/queue/SAFARI-PAINT-HOLD-FIX-REVIEW/findings.md on claude/work-ledger; reviewed claude/safari-paint-hold 211db4c56, PR 731; not merged

## Plan
Blind review of `claude/safari-paint-hold` 211db4c56 (PR 731) against SAFARI-PAINT-HOLD-FIX's brief and §Reviews; not merged.
1. Page before runs: each pre-registration commit (6ba0d23ad, 3b839fea0, fb4fb5493) older than its run's start (job records).
2. Rows say what the page says: recompute §8 beats, §9 preserve, §10 hand-off counts from rows/ with the branch's summary scripts and by hand.
3. Claims inside fixtures: CI macOS runners, Safari 27.2, behaviour only; no reader time quoted; stand-in labelled.
4. Code: restore handler in paint-worker.js / view-worker.js read; check.mjs restore probe rerun here (Chromium), mutants redone.
5. Nothing outside the brief: diff stat against the stepping-stall tip; product change limited to restore.
6. Simpler form looked for; is any arm below its best (preserve arm, hand-off arm).
Findings to docs/queue/SAFARI-PAINT-HOLD-FIX-REVIEW/findings.md; blockers append fix row + review; else "ready to merge" wording per row: not merged.

## Resume

2026-12-23 09:28 UTC: c0fedafa7: findings pushed (B1 restored-context claim past its rows; M1, M2; m1-m4); next: append SAFARI-PAINT-HOLD-FIX-2 and its review to queue-measure-2026-12-22.md, then done
2026-12-23 09:22 UTC: claimed. Next: the brief.

## Result

Done: blind review of `claude/safari-paint-hold` 211db4c56 (PR 731); not ready to merge, not merged. Findings: `docs/queue/SAFARI-PAINT-HOLD-FIX-REVIEW/findings.md`.
Holds: each of the three runs was triggered by its own pre-registration push (no other run of the workflow); every committed row is byte-identical to its CI artifact; §8, §10 and nearly all of §9 recompute from the rows; the four restore mutants are caught (check.mjs run here, headless Chromium); nothing outside the brief changed.
B1 (blocker): "the restored context does not hold again" (§9, design.md, §12 for the owner) is past its rows: in all 16 Safari rounds the restored context carried exactly one paint (draws 4 → 6), and the hold follows a first or second paint.
M1: the view worker's repaint on restore has no gate test (removing it passes every local test). M2: design.md and §8 say the worker is held until the context is lost; in 24 rounds the worker runs first and the loss follows 0–0.63 s later.
m1–m4: §9's `one` count (5 of 8 written, 8 of 8 in the rows), an alignment mutant the probe misses, a redundant reset, the error label kept after recovery (the owner's choice).
Fixtures: CI macos-15 and macos-26 VMs (virtual GPUs), Safari 27.2, Chrome 159; behaviour only. Gate not run: the WASM client prerequisite needs tools this container lacks; CI runs no gate on this branch. Line doc not touched: the branch is the fix row's.
Appended: SAFARI-PAINT-HOLD-FIX-2 (runs a restored context stepped again, then corrects the page) and its review.
In plain words: the recovery is real, but the claim that it never stalls again rests on one picture shown after it, so it is measured next before the owner's "the recovery is enough" can be trusted.
