state: started
started: 2026-12-02 07:26 UTC
heartbeat: 2026-12-02 07:31 UTC
by: j2nngHjf
outputs: (pending) claude/window-v0-build from claude/eval-release
## Resume
Branch claude/window-v0-build from claude/eval-release 1d341e10f (PR 458 in; PR 453 not yet merged, its review running).
Plan, behind ?window=v0 (named keepAhead in code): controller windowOrder (whole series ranked, decode count);
store.want(order, decodeFirst); consumer/downloader want carries decodeFirst; downloader keeps frames past the decode
part, one group a run once G (a run's bytes over its first to last frame) is measured, up to G x 10 s, written to the
cache on arrival (rule 4), quiet() counting the decode part only; cache.js room(), drop(i), writes-waiting peak (R1, R2).
Next: tests first (controller.test.mjs, downloader.test.mjs), then code, mutate each, gate.
