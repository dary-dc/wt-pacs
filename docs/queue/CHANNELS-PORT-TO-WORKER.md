state: started
started: 2026-12-25 06:11 UTC
heartbeat: 2026-12-25 06:11 UTC
by: guANViUM
outputs: (none yet)

## Plan

Decided by the brief: a run in the existing shells (`lab/viewer-shell/android`, `lab/viewer-shell/ios`), no new shell.
* Android, one new visit `channels` in the shell: three arms in a seeded order, 20 rounds: `port-worker` (the
  `createWebMessageChannel` port transferred by the page to our worker), `port-main` (the port kept on the main thread,
  each message passed on with its buffer transferred), `listener` (the control: `addWebMessageListener`, main thread, passed on).
* iOS, the same visit: `scheme-worker` (our worker's fetch of a scheme-handler response kept open, frames pushed into it)
  against `eval-main` (`evaluateJavaScript`, base64, passed on): WebKit offers no message port to a worker.
* Each block: 10 messages, 70 ms apart, of 11 B (a gesture) or 1 210 937 B (the mean coded `dbts_a1` frame); the main
  thread idle, or held 50 ms at a time. Bytes checked in the worker, order by sequence, latency = worker's arrival minus
  native send, the clocks joined by 30 pings over the direct path (Cristian, offset error <= half the least round trip).
* The evidence page `docs/app/evidence/port-to-worker.md` with decision, outcomes and predictions pushed before the run;
  one new workflow on this branch only; raw rows committed; `read.py` (tested, mutated) gives p50/p95 per cell.
* Refuted cases: a port not transferable after the shell posts it, binary not offered: recorded as the result.
* Emulator and simulator order the arms only; no phone figure.

## Resume

2026-12-25 06:11 UTC: claimed. Next: the brief.

## Result
