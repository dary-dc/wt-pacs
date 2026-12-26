state: done
started: 2026-12-26 11:22 UTC
heartbeat: 2026-12-26 11:24 UTC
by: gWQja1sP
outputs: docs/queue/DISK-READERS-RUNNERS-THREADS-FIX-REVIEW/findings.md; reviewed claude/disk-readers-runners 34d409d0e, PR 942

## Resume

2026-12-26 11:22 UTC: claimed. Next: the brief.

## Result

No blocker. `claude/disk-readers-runners` `34d409d0e` (PR 942) closes B1 and m2 of DISK-READERS-FORCED-ON-RUNNERS-REVIEW, words only.
Every thread figure re-read per row from `rows.tsv` on both hosts (84 rows each, `docs/queue/DISK-READERS-RUNNERS-THREADS-FIX-REVIEW/threads.py`):
ring 3–4 in all 36 rows a host; at 16 sessions one-slot pool arms 3–19 (x64, 14 of 18 above 4) and 3–18 (arm64, 4 rows at 17–18),
pool·4 4–55 and 3–17; the pool A/A's per-round spread (−83 to +467 % arm64 `s16`); the *was* medians; the verdict's "fewer at 16 sessions
on both hosts"; m2's "84 cells took 32–36 s" (`timing.txt`). All hold. Diff: the evidence page and one line-doc line, nothing else.
Minors in `findings.md`: m1, x64 pool·4 at 1 session is 4–7 in the rows, written 3–7 (no claim rests on it); m2, the plain-words
paragraph and the line doc also changed (correct, past the brief's letter). Line docs within 12 288 B; comment budget ok; docs only, nothing to mutate;
CI's gate does not run on PRs into `claude/disk-readers`. Fixtures: two GitHub runners, forced misses, loopback, 164 kB frames, one core a side, 1 and 16 sessions.
Not merged.
For the owner, in plain words: the corrected write-up now matches the raw measurements — the ring never used more than 4 threads,
the thread pool sometimes jumped to 17–55 at 16 readers on both machines. One number has a lower bound off by one (3 for 4); it changes nothing.
Ready to merge: `claude/disk-readers-runners`, `34d409d0e`.
