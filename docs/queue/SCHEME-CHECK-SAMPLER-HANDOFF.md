state: done
started: 2026-12-28 07:20 UTC
heartbeat: 2026-12-28 07:28 UTC
by: tZ8W5WFu
outputs: claude/scheme-check-sampler-handoff, 1285a596e9, PR 1093

## Resume

2026-12-28 07:23 UTC: e725fc2802 on claude/scheme-check-sampler-handoff: the hand-offs read (no code change); next: gate, draft PR into claude/scheme-check-sampler-write, done
2026-12-28 07:20 UTC: claimed. Next: the brief.

## Result

Done, no code change. The two slow hand-offs (157 and 123 ms of 351, run 52242810659 at `8c7103b40`) read against every clock of that run, no run: `docs/app/evidence/scheme-check-stops-short.md` §The sampler's hand-off, `lab/viewer-shell/ios/handoff_windows.py`, on `claude/scheme-check-sampler-handoff` 1285a596e9, draft PR 1093 into `claude/scheme-check-sampler-write`.
* By the brief's rule: the reference stalled over 100 % of each, so no code change (*measured*). Its limit, named on the page: it stalls over all of every 140 ms window of the run, so it alone separates nothing.
* 123 ms: every clock late over all of it, the separate probe process too (next wake 659 ms past due): the runner held the process (*measured*).
* 157 ms: the thread ticker and the probe at their base share not run (68, 82 %; base 80, 79 %), the task ticker on another worker on time: one worker thread not run during a step of microseconds (*derived*). Serializing on the writer thread would move microseconds and keep the gap (*theory*).
* The review's m1: the writer thread's 9 writes of 100 ms or more each sat under the same held runner; off the workers, they delay only the line's landing in the log; nothing to do.
Fixtures: one `xcode-27` runner, iOS 27.2 simulator, one run, 3 visits; behaviour only, no iPhone's time. Gate `--quick --parts lab` green (the product part needs the WASM build this container lacks; no product file changed); CI did not run.
For the owner: the measuring code's last two slow moments on the server's workers were the test machine pausing our process, not our code, so there is nothing left to fix in the sampler.
