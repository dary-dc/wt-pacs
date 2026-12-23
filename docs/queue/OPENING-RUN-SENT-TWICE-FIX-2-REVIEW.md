state: started
started: 2026-12-23 20:24 UTC
heartbeat: 2026-12-23 20:24 UTC
by: mKRg25us
outputs: (none yet)

## Plan

Decides: whether `claude/opening-run-sent-twice` at `a67b04bda` (PR 774) is ready to merge into `claude/release-v0`.
1. Diff the branch against its base: only the downloader's trigger, its tests, the page, `lab/next-run/`, the design and
   line docs change.
2. FIX tree: rebuild it as the README says; its `downloader.js` against the trial's `2f051f131` equals the fix's hunk
   (plus `log.patch` as REL has it); REL's tree the same less the hunk.
3. Pre-registration: the correction's commit before the first counted rerun row's time.
4. Rows recomputed independently from the rerun's jsonl: frames written twice, bytes per byte needed, refill end, paired
   difference with a bootstrap.
5. Mutants: M1-M5 against the branch's tests, M2 and M4 now killed by the new tests.
6. Scratch merge onto `claude/release-v0`: client tests, comment budget, line-doc size. Ends "ready to merge" or fix rows.

## Resume

2026-12-23 20:24 UTC: claimed. Next: the brief.

## Result
