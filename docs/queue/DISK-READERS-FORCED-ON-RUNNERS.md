state: done
started: 2026-12-25 20:31 UTC
heartbeat: 2026-12-25 22:50 UTC
by: 6LNP5N2E
outputs: claude/disk-readers-runners 9b56c6ddd, PR 942

## Resume

2026-12-25 22:42 UTC: 834a3c208: as-written run 51844029745 cancelled by me at 22:45 after it hung 2 h: both runners' s64 cell refused by the admission bound (16 a client address; loopback is one address), then run.sh exited leaving the server and sampler holding tee's pipe; its rows committed under lab/disk-readers/rows/2026-12-25-runners/as-written/. Rerun at SESSIONS='1 16' pushed; next: artifacts under .../rerun-1-16/, dated Results, fix row + review appended, draft PR into claude/disk-readers
2026-12-25 22:37 UTC: 11d8766b9 pushed; run 51844029745 both jobs still in forced misses at 22:38 (timeout 23:32); a local --quick run diagnoses the time a cell; next: artifacts under lab/disk-readers/rows/2026-12-25-runners/<runner>/, dated Results, draft PR into claude/disk-readers
2026-12-25 22:08 UTC: 11d8766b9 pushed; run 51844029745 both jobs still in forced misses at 22:08 (job timeout 180 min, at 23:32; the upload step runs always, so a cut run leaves partial rows); next: wait, then artifacts under lab/disk-readers/rows/2026-12-25-runners/<runner>/, dated Results, draft PR into claude/disk-readers
2026-12-25 21:38 UTC: 11d8766b9 pushed; run 51844029745 both jobs still in forced misses at 21:38 (past the plan's ~20 min; job timeout 180 min); next: wait, then artifacts under lab/disk-readers/rows/2026-12-25-runners/<runner>/, dated Results, draft PR into claude/disk-readers
2026-12-25 21:08 UTC: 11d8766b9 pushed; run 51844029745 both jobs in forced misses at 21:08; next: wait, then gh api .../actions/runs/51844029745/artifacts, commit under lab/disk-readers/rows/2026-12-25-runners/<runner>/, dated Results, draft PR into claude/disk-readers
2026-12-25 20:32 UTC: 11d8766b9 pushed the workflow (claude/disk-readers-runners); next: wait on its run (gh api repos/dary-dc/wt-pacs/actions/runs?branch=claude/disk-readers-runners), commit the artifacts under docs/disk-access/evidence/asked-frame-readers/, write the dated Results, draft PR into claude/disk-readers
2026-12-25 20:31 UTC: claimed. Next: the brief.

## Result

Done 12-25. `claude/disk-readers-runners` 9b56c6ddd, draft PR 942 into `claude/disk-readers`; page §Results 2026-12-25 of `docs/disk-access/evidence/asked-frame-readers.md`, rows under `lab/disk-readers/rows/2026-12-25-runners/`.
As written, no host runs 64 or 256 sessions: the server admits 16 a client address and every session is 127.0.0.1; the first s64 cell was refused on both runners (run 51844029745), and run.sh then hung 2 h 10 min (its server and sampler left holding the pipe) until cancelled. Reproduced in a container. Fix row DISK-READERS-ADMISSION-FIX and its review appended (existing admission flags passed by run.sh, a trap; then the 64/256 rerun).
1 and 16 sessions, 6 rounds, the defaults otherwise (run 51859140962; x64 Intel Xeon 6975P-C, arm64, 4 vCPU each, one core pinned a side), 84 rows a host, none left out:
- s16 SATURATED on both (server and client 0.91–0.97 of one core): no wait contrast judged at 16, none run above. Prediction 1's wait half untested.
- Ring against pool, CPU a frame: tie at 1 and 16, both hosts (x64 −1.3 to +0.2 %, res. 1.9–2.1 %; arm64 −4.2 to −0.6 %, res. 2.3–4.5 %). Within the prediction.
- Threads: ring flat 3–4; pool rises on x64 (A3 6 → 29), on arm64 only pool·4 (4.5 → 7).
Limits: forced misses, loopback, 164 kB frames, no device; x64 label gave a different CPU on each run.
Gate: not run to the end here (no WASM client build in the container); CI's gate does not run into `claude/disk-readers`. Five later push-triggered duplicate runs cancelled unread.
For the owner: the script stops at 16 readers because the server rightly refuses more from one address; fixed next. Up to 16, ring and thread pool cost the same CPU, the ring uses no more threads; nothing yet on wait under load.
