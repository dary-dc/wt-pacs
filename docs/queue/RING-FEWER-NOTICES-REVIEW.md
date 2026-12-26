state: done
started: 2026-12-26 01:27 UTC
heartbeat: 2026-12-26 01:35 UTC
by: khNKZUdX
outputs: docs/queue/RING-FEWER-NOTICES-REVIEW/findings.md (work-ledger 4d22d2e26); reviewed claude/ring-fewer-notices ee48c6c97, PR 940; not merged

## Plan

Blind review (§Reviews of queue-measure-2026-12-22.md) of RING-FEWER-NOTICES at `ee48c6c97` (PR 940), the row's own
commits `ed95de972..ee48c6c97` and the merge `ed95de972`'s resolution. Measurement: protocol `f3acf9fd5` pushed before
counted run 51858124745 (commit times against the run's start); rows match the page; every quoted figure recomputed from
`rows.jsonl`/`wakes.jsonl`; claims inside one emulator on one runner; any arm below its best. Code: contract, Rust and
wakes.py tests rerun here where the container can; the lost-wake mutant and two more redone; nothing outside the brief;
a simpler form looked for. Commits after `ee48c6c97` (CARRIER-ASK-WAIT's) are not this row's and are not reviewed.
Ends with blockers as fix rows and their reviews appended, or "no blocker"; not merged (the row's line).

## Resume

2026-12-26 01:34 UTC: Findings pushed (docs/queue/RING-FEWER-NOTICES-REVIEW/findings.md): B1 lost wake on a stopped reader, shown by lost-wake-probe.patch; m1-m5. Next: append RING-FEWER-NOTICES-FIX and its review to queue-measure-2026-12-22.md, then done blocked-free (review done, fix rows).
2026-12-26 01:29 UTC: Protocol f3acf9fd5 pushed 22:10, before counted run 51858124745 (22:33); every table figure recomputed from wakes.jsonl, holds. Reading code: candidate B1 (a wake lost when a reader is aborted between the swap and its send; a dial's close read before its records when the wake rides another dial's port). Next: rerun cargo test (carrier), wakes_test.py, contract; mutants.
2026-12-26 01:27 UTC: claimed. Next: the brief.

## Result

Done, one blocker; not merged. Blind review of `claude/ring-fewer-notices` at `ee48c6c97` (PR 940): `docs/queue/RING-FEWER-NOTICES-REVIEW/findings.md`.
Holds: protocol `f3acf9fd5` (22:10 UTC) pushed before the counted run 51858124745 (22:33), rule and predictions unchanged after; every figure of both result tables recomputed from `wakes.jsonl`, the asks and posted texts checked against `visits.tar.gz` (0 of 50 differ); the verdict (second outcome, provisional) follows the rule (66.6 ms against the bound 25.9).
Rerun here: contract journal 74/74, shared 72/72, port 75/75 (WASM check bypassed in scratch, as the row did); carrier 14/14; wakes_test, read_test, type-check, comment budget green. Mutants redone: the no-second-look reader hangs its clause; swap made load fails two Rust tests. CI's gate did not run (PR not into the release).
B1: a reader stopped (session end aborts readers) while its wake's send waits leaves `asleep` 0 with no wake: the page is never woken again, the journal fills, every later session hangs. Shown by a Rust probe (`lost-wake-probe.patch`, passes on `ee48c6c97`). Same root, derived: the wake rides the writing dial's port, so across two live dials a close can be read before its records.
Appended RING-FEWER-NOTICES-FIX (simplest: the page reads the journal at each dial's open and close) and its review. m1–m5 (wording, labels, one rounding, the saturation sentence) for the fix row. No line doc changed: the output branch is not this row's.
In plain words: the new "wake only when asleep" scheme measured as the page says, and the numbers hold. But there is a narrow moment, when a connection is being closed, where the app can mark the page as woken and then be stopped before the wake message leaves; after that the page sleeps for good and the viewer stalls on every later connection. The fix is small (the page checks the shared notes whenever a connection opens or closes) and is queued with its review.
