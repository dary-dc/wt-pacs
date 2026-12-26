state: done
started: 2026-12-26 08:46 UTC
heartbeat: 2026-12-26 09:01 UTC
by: dUML1q3B
outputs: claude/disk-readers-admission-fix a8cf8c2b8, PR 980

## Resume

2026-12-26 08:59 UTC: Results 2026-12-26 pushed (4d3a86966). Next: scratch merge onto claude/disk-readers + line-doc size step, gate --brief, draft PR into claude/disk-readers, done.
2026-12-26 08:58 UTC: Rows of run 51923870451 (both green, 168 rows a host) at 0f9edb166+; local checks done (quick 1 64 to summary; refused cell exits 7 s nothing left; no-trap mutant hangs). Next: dated Results section from rows/2026-12-26-runners summary.txt, line doc, PR into claude/disk-readers.
2026-12-26 08:47 UTC: 0fa0becdc on claude/disk-readers-admission-fix: run.sh admits 2x sessions + EXIT trap, workflow on this branch without SESSIONS (push started the runners' run). Next: local check run.sh --quick SESSIONS='1 64', the trap's mutation, then the run's rows and a dated Results section.
2026-12-26 08:46 UTC: claimed. Next: the brief.

## Result

Done. `run.sh` gives each cell's server twice its sessions as both admission bounds (`--max-sessions`, `--max-sessions-per-address`, the server's existing flags), and one EXIT trap kills a failed cell's server and sampler. The workflow is now on this branch, without its SESSIONS line.
Checked in a container (behaviour only): `--quick` with `SESSIONS="1 64"` ran to its summary, all 64 sessions served. A refused cell (admission arguments removed) exits in 7 s with nothing left. The no-trap mutant hangs past 400 s.
Run 51923870451, both runners green, 168 rows a host, none left out (`lab/disk-readers/rows/2026-12-26-runners/`).
Prediction 1 (M; forced misses, loopback, 164 kB frames, one server and one client core, GitHub ubuntu-24.04 EPYC 9V74 and ubuntu-24.04-arm):
* Wait: not judged. 16, 64 and 256 sessions are SATURATED on both hosts.
* CPU a frame: a tie at 64 on both hosts. At 256 the ring is lower on x64, resolved (−3.7 % at one slot, −4.8 % at four, resolution 3.0 %); a tie on arm64. Within the prediction.
* Threads: ring arms flat at 3–4; pool arms rise to 63–92 at 256.
No defect the reader, server or network pays for. Dated Results section at `4d3a86966`.
Gate not run: no wasm-pack in the container, so the prerequisites step stops. CI's gate doesn't trigger on PRs into claude/disk-readers, so CI did not run. comment_budget and the line-doc size step pass on the merged tree.
Draft PR 980 into claude/disk-readers; DISK-READERS-ADMISSION-FIX-REVIEW is next.
