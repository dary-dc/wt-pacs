state: done
started: 2026-12-26 11:09 UTC
heartbeat: 2026-12-26 11:18 UTC
by: Gf7KrCDu
outputs: docs/queue/DISK-READERS-ADMISSION-FIX-REVIEW/findings.md (2528f9ab6), PR 980 not merged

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

Done: not ready to merge, two blockers, both words only (`docs/queue/DISK-READERS-ADMISSION-FIX-REVIEW/findings.md`).
Read `claude/disk-readers-admission-fix` a8cf8c2b8 (PR 980) blind against its brief and plan. The code holds: `run.sh`'s trap and the two admission arguments are the brief's (a) and (b), nothing else. Rerun in a 4-vCPU cloud container (behaviour only): `--quick` with `SESSIONS="1 64"` ran to its summary, all 64 sessions served; a refused cell exits at 6 s with nothing left; the no-trap mutant still hangs at 150 s. The run's rows are byte-identical to run 51923870451's artifacts (0fa0becdc, both green), 168 a host, none left out; the 64 and 256 figures recompute.
B1: the 1- and 16-session figures are swapped between hosts (x64 CPU a frame is 607–621 and 548–557 µs, arm64 438–443 and 388–390; the resolved ring at 1 session is x64's, not arm64's). A false "arm64 halves" sentence follows from it.
B2: the threads bullet and the verdict quote medians ("pool rises to 63–92"). In the rows the pool arms reach 122–151 (x64) and 209–270 (arm64) at 256 sessions; ring arms stay at 3–4 in every row. This is the flaw the 12-25 review found.
m1: the §Protocol admission line was written after the run. It is dated, and no prediction moved.
Fix row DISK-READERS-ADMISSION-FIX-2 and its review appended. Scratch merge onto claude/disk-readers is clean; line docs within size, comment budget ok. Gate not run (container; CI does not run on PRs into claude/disk-readers). No line doc changed: the review has no branch of its own.
In plain words: the script fix works and the test ran properly. But the write-up mixed up the Intel and ARM machines' numbers at low reader counts, and it understates how many threads the pool used. Those words need correcting before merge; the conclusion does not change.
