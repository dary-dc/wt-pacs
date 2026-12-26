state: started
started: 2026-12-26 11:09 UTC
heartbeat: 2026-12-26 11:11 UTC
by: Gf7KrCDu
outputs: (none yet)

## Plan

Blind (§Reviews of `docs/queue-measure-2026-12-22.md`), against DISK-READERS-ADMISSION-FIX's brief and plan, on
`claude/disk-readers-admission-fix` a8cf8c2b8 (PR 980) against `claude/disk-readers-runners` 9b56c6ddd.
1. Code: `run.sh`'s two changes are the brief's (a) and (b) and nothing else; the simplest form; rerun in a container
   `run.sh --quick` with `SESSIONS="1 64"` to its summary, the failed cell (wrong `--series`) exits with no process
   left, the trap-removed mutant hangs (bounded by `timeout`).
2. Measurement: the run's rows are run 51923870451's (artifact or log), 168 rows a host, the workflow at the
   defaults; the protocol unchanged but the one admission line; the dated section's numbers recomputed from
   `rows.tsv` (SATURATED, CPU a frame ties and the x64 256 deltas with their resolution, thread ranges).
3. Nothing outside the brief changed (diff stat); line-doc size step and comment budget on the scratch merge
   onto `claude/disk-readers`; gate as the container allows, named if not.
Ends "ready to merge: branch, commit" or fix rows appended with their reviews. Not merged.

## Resume

2026-12-26 11:11 UTC: Rows = run 51923870451's artifacts (0fa0becdc, both green); found: s1/s16 numbers swapped between hosts in the 12-26 section, threads medians vs rows max 122-270 at s256. Next: build, rerun run.sh --quick SESSIONS='1 64', refused cell + trap mutant; findings.md in docs/queue/DISK-READERS-ADMISSION-FIX-REVIEW/.
2026-12-26 11:09 UTC: claimed. Next: the brief.

## Result
