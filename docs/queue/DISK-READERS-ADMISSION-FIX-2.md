state: done
started: 2026-12-26 11:25 UTC
heartbeat: 2026-12-26 11:28 UTC
by: 1ohUf5cv
outputs: claude/disk-readers-admission-fix, b3e2e8ab0, PR 980

## Resume

2026-12-26 11:27 UTC: b3e2e8ab0 on claude/disk-readers-admission-fix: merged runners 34d409d0e (5d8deb159), B1 and B2 corrected; next: scratch merge onto claude/disk-readers, line-doc size step, gate, line doc date, done
2026-12-26 11:25 UTC: claimed. Next: the brief.

## Result

Done: `claude/disk-readers-admission-fix` b3e2e8ab0 (PR 980 updated; words only, nothing run). First merged `claude/disk-readers-runners` 34d409d0e at 5d8deb159 (one conflict in the 12-25 owner's paragraph, both sides' words kept).
B1 closed: every s1 and s16 figure of §Results 2026-12-26 now on its own host from rows.tsv and summary.txt — server CPU a frame x64 607–621 / 548–557 µs, arm64 438–443 / 388–390; the s1 ring resolved lower on x64 (−1.6 %, −2.1 %, resolution 1.0 %), arm64 ties (−0.7 %, −0.4 %, 0.8 %); "falls by half" replaced by both hosts' fall 16→64 (x64 −31 %, arm64 −39 %; pool·1 medians).
B2 closed: the Threads bullet gives per-row ranges (threads.py): ring 3–4 in every row, both hosts; pool one-slot / four-slot maxima at 16: 18–19 / 62–66, at 64: 66 / 80–258, at 256: 122–233 / 151–270; the pool's own A/A per round spreads to +350..+500 % at 16. The verdict's thread clause and the owner's paragraph restated from them.
Old wording kept as *was*, dated 2026-12-26. ADR and line-doc one lines carry no changed number: untouched.
Checked: numbers recomputed with the review's threads.py and DISK-READERS-FORCED-ON-RUNNERS-REVIEW/recompute.py on both hosts' rows.tsv (168 rows each, none left out). Scratch merge onto claude/disk-readers clean: line docs within 12 288 B (codecs.md at 12 288 exactly), check_links 3 unresolved as before (docs/cloud-queue.md).
Gate: scripts/gate.sh --quick stops at its prerequisites in this container (no built WASM client); CI did not run. Gate log under docs/queue/DISK-READERS-ADMISSION-FIX-2/.
For the owner, in plain words: the page had swapped the Intel and ARM machines' numbers for 1 and 16 readers, and described the thread pool by averages that hid its bursts. Both are fixed from the raw rows; the conclusion is unchanged and, on threads, stronger: the ring never used more than 4 threads, the pool reached up to 270.
