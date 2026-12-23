state: started
started: 2026-12-23 23:32 UTC
heartbeat: 2026-12-23 23:32 UTC
by: mxjYtvSL
outputs: (none yet)

## Plan

Decided: whether PR 781 (`claude/ws-tunnel-dead-reader` a17b37ca1) and its measurement (§A5, §7.T on `claude/ws-tunnel-dead-reader-run` e33aee614) hold.
1. Pre-registration: §A5's commit is an ancestor of the counted run's commit (run 51446986333) and precedes its start.
2. nginx source: fetch nginx's tags (1.24.0, 1.28.0) and quote `ngx_http_upstream_process_upgraded`'s timers verbatim; check the claim that no read timer is armed on the downstream side.
3. Rows: download the run's artifact (or the committed rows) and recompute every number in §7.T and the Result; check the arms interleaved, misses reported, fixtures named.
4. Code/config: the fix's diff against `claude/release-v0`; nothing outside the brief; the effect on the page's connections on 443 stated; simpler form looked for; a mutant (the fix removed) shown failing by the measured cell (the control arm).
5. Gate's runnable steps on the fix tip; scratch merge onto release-v0 for the line-doc size step.
Ends "ready to merge: branch, commit" or fix rows appended.

## Resume

2026-12-23 23:32 UTC: claimed. Next: the brief.

## Result
