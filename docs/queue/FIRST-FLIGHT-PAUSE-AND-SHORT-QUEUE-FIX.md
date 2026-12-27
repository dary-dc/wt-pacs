state: started
started: 2026-12-27 04:24 UTC
heartbeat: 2026-12-27 05:35 UTC
by: C6U6scFN
outputs: claude/first-flight-pause-short-queue a7e386e4d, PR 1054

## Resume

2026-12-27 05:35 UTC: all pushed (a7e386e4d); gate --quick running to docs/queue/FIRST-FLIGHT-PAUSE-AND-SHORT-QUEUE-FIX/gate.log; then line-doc size on a scratch merge into claude/first-picture-under-cubic-restart, PR 1054 body note, done
2026-12-27 05:30 UTC: rows q10 f57ec04a7, q32 b6a80f592 pushed; pages corrected and SHORT-QUEUE-FILL-CAUSE appended at 268f1434c; next: line doc, gate, PR 1054 update, done
2026-12-27 05:18 UTC: q10 rows complete and pushed: no cubic-restart arm fills in 60 s behind 10 packets (30-40 of 64 frames), bbr fills in 5.8 s; q32 running (/tmp/rnw/q32.log, resumable); next: corrections, a cause row appended
2026-12-27 05:07 UTC: q10 at 47/60 (first runner hit its time limit; resumed from the file, same seed and order); then q32 in the same job (/tmp/rnw/q32.log); then page corrections
2026-12-27 04:58 UTC: q10 at 36/60 rows (/tmp/rnw/run.sh 10, resumable); then /tmp/rnw/run.sh 32; then page corrections
2026-12-27 04:48 UTC: q10 rows landing (partial pushed); /tmp/rnw/run.sh 10 still running, resumes from rows/first-flight-q10-pkts.jsonl; then /tmp/rnw/run.sh 32; then page corrections
2026-12-27 04:35 UTC: pushed 4a6a732ce, 62de23b00 (relay refuses the pair; check refuses on the fix, starts on the old relay: refused=0). Running q10 to rows/first-flight-q10-pkts.jsonl (/tmp/rnw/run.sh 10; resumes from the file), then q32 the same; fixture at /tmp/rnw/series matches 61 858 122 B. Next: push rows, corrections in place, verdict
2026-12-27 04:29 UTC: step 1 pushed 4a6a732ce (relay refuses the pair, run.mjs passes one, check); mutant run of link_impair_check.sh pending; builds at /tmp/rnw (next=edf816bd5, target-next, ojph); next: fixture seed 7, then runs q10, q32 by protocol 0091547fc to rows/first-flight-q{10,32}-pkts.jsonl
2026-12-27 04:24 UTC: claimed. Next: the brief.

## Result
