state: done
started: 2026-12-27 04:24 UTC
heartbeat: 2026-12-27 05:36 UTC
by: C6U6scFN
outputs: claude/first-flight-pause-short-queue 751595282, PR 1054; ledger 268f1434c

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

Done. Fix: `link_impair.py` refuses `--queue-pkts` beside `--queue-ms`/`--queue-bytes` (50 packets when none is given); `run.mjs` passes one and each row records the queue that ran (`4a6a732ce`, `62de23b00`). `link_impair_check.sh`'s new refusal check passes on the fix and fails on the old relay (refused 0). Its three other FAILs (Gilbert-Elliott, a trace queue, two pairs) show the same values on the old relay: they came before this change, are in the lab check only, and cost no reader. Grep of `lab/`: no other caller passes both.
**Measured** (protocol `0091547fc` runs 2 and 3 as written, same seeds; rows `first-flight-q10-pkts.jsonl` `f57ec04a7`, `first-flight-q32-pkts.jsonl` `b6a80f592`; 120 visits, 0 void): the queues ran as named (median overflow ~100 / ~630 / ~1 850 at 10 / 32 / 1.29 MB). Behind 32 packets `iw240k` loses nothing against `iw12k`: first picture −198 ms (0 of 5 worse), fill −105, jump +9 (3 of 5, under the bar). Behind 10, **no `cubic-restart` arm fills in 60 s**, the default included: 28–60 of 64 frames, ~4 of 103 Mbit/s, 0.45 % overflow (*derived*: Mathis's bound ≈ 4.6 Mbit/s). `iw240k` still beats `iw12k` on every read there (first picture −1 223 ms); `iw38k` loses inside the stall. `bbr` fills behind 10 in 5.8 s but overflows ~2 packets for each one delivered (m1 named).
Verdict, by the protocol's rule: `iw240k` loses in no cell, so 240 000 is proposed. Corrected in place, dated: the row's page (correction retracted, P3/P4, verdict, new section), the parent page's queue line, the protocol's §Tool, `run.mjs`, `README.md`. Appended: SHORT-QUEUE-FILL-CAUSE and its review.
Fixtures and limits: one 4-core cloud container, a userspace relay on loopback, one flow, one synthetic series of 64 × 0.97 MB, headless Chromium; no phone. Times compared only between interleaved arms. Gate `--quick` stopped at prerequisites: there is no WASM client build here and no tool is installed (log on the ledger). CI did not run.
In plain words: the test tool had silently ignored the "small buffer" setting, so the earlier "10 and 32 packets" results were really from a big buffer. With the setting working, a 240 000-byte start still never loses and shows the first picture 0.2 s sooner (32 packets) to 1.2 s sooner (10 packets). It also showed something new: behind a 10-packet buffer our server, at any start size, delivers only about half the series in a minute. A new row looks for why.
Owner decision: make 240 000 B the initial window under `cubic-restart`?
