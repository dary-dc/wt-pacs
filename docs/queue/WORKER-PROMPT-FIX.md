state: done
started: 2026-12-16 03:37 UTC
heartbeat: 2026-12-16 03:40 UTC
by: w1Rmp3zd
outputs: claude/worker-prompt 0cd7229bc, PR 541 (updated, not merged)

## Resume

2026-12-16 03:39 UTC: B1 fixed in host.py (wait_for beats the hold each poll), test pushed on claude/worker-prompt; next m1 text, status file, PR 541
2026-12-16 03:37 UTC: claimed. Next: the brief.

## Result

Fixed on claude/worker-prompt 0cd7229bc (PR 541 into claude/work-ledger, updated, not merged): B1 in `host.py` (bc77d3ec8), m1 in `docs/queue-2026-11-24.md` §No work lost (0cd7229bc). Nothing else changed.
B1: `wait_for` now calls `keep_held` at every poll, so a hold turning 30 min old during a wait is beaten before the wait ends; a hold lost meanwhile ends the wait refused (exit 1). The prompt's `HOST_WAIT_SECONDS=1800` stays.
Derived: the hold's worst heartbeat age is now `BEAT_SECONDS` + one poll (30 s) + a turn, about 31 min, against `STALE_SECONDS` 60 min. Cost: one ledger fetch per poll while waiting.
Measured: `test_wait_beats_the_hold_while_it_waits` (a hold pushed 40 min old during a background `wait`) fails on 3418e7b2d and passes here; mutated (`BEAT_SECONDS` 3 h) it fails; `host_test.py` all ok.
m1: the gate log goes to a ledger work tree `/tmp/wt-ledger` with the four commands that push it, checked on a throwaway origin with a concurrent push in between.
Fixtures and limits: throwaway bare origins only (host_test's Origin, one for m1); no real lab-host job; the full gate not run (no product code changed; comment budget's two findings predate this branch).
For the owner: a row waiting on the lab host could lose its turn on the host while it waited, because the wait never told the lock it was still alive. Now the wait refreshes the lock as it goes, so the one-at-a-time rule holds however long the wait.
