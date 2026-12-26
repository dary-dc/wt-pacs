state: done
started: 2026-12-26 11:11 UTC
heartbeat: 2026-12-26 11:13 UTC
by: SDY1Zxep
outputs: claude/disk-readers-runners, 34d409d0e, PR 942

## Resume

2026-12-26 11:12 UTC: 34d409d0e on claude/disk-readers-runners: threads bullet, verdict clause, m2, plain words, line doc; next: PR 942 note, done
2026-12-26 11:11 UTC: claimed. Next: the brief.

## Result

B1 and m2 of DISK-READERS-FORCED-ON-RUNNERS-REVIEW closed, words only, nothing run: `claude/disk-readers-runners` 34d409d0e (PR 942 updated).
`asked-frame-readers.md` §Results 2026-12-25: the Threads bullet is now read row by row from `rows.tsv` (both hosts, 84 rows each):
the ring arms had 3–4 threads in every row; at 16 sessions the one-slot pool arms reached 19 (x64, 14 of 18 rows above 4) and 18
(arm64, 4 of 18 rows at 17–18), and pool·4 reached 55 (x64) and 17 (arm64). The pool A/A's per-round spread is given (to −83/+467 % at
arm64 s16), so pool arms are not told apart. The verdict says "fewer at 16 sessions on both hosts". The old lines are kept as *was*, dated.
m2: "the 84 cells took 32–36 s a host in all". The plain-words paragraph gained a clause. Line doc `codecs.md`: one clause, 12 282 B.
Checked: every number recomputed from `rows.tsv` (the medians also by the review's `recompute.py`: unchanged); comment budget ok;
line-doc size ok. Fixtures: two GitHub runners, forced misses, loopback, 164 kB frames, one core a side, 1 and 16 sessions.
Gate: `scripts/gate.sh --quick --no-browser` stops at its prerequisites in this container (the WASM client's build missing:
`client/transport/wasm/pkg`), log in this row's folder; not built here. CI does not run on PRs into `claude/disk-readers`.
For the owner, in plain words: the earlier write-up said the thread pool's thread count barely moved on the ARM machine; the raw rows
show it sometimes jumped to 17–18 threads there too, while the ring never passed 4. The conclusion is the same, stated more strongly.
