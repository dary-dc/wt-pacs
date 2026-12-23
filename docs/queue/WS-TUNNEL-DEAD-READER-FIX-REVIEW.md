state: done
started: 2026-12-23 23:32 UTC
heartbeat: 2026-12-23 23:36 UTC
by: mxjYtvSL
outputs: review of claude/ws-tunnel-dead-reader a17b37ca1 (PR 781): ready to merge; docs/queue/WS-TUNNEL-DEAD-READER-FIX-REVIEW/findings.md

## Plan

Decided: whether PR 781 (`claude/ws-tunnel-dead-reader` a17b37ca1) and its measurement (§A5, §7.T on `claude/ws-tunnel-dead-reader-run` e33aee614) hold.
1. Pre-registration: §A5's commit is an ancestor of the counted run's commit (run 51446986333) and precedes its start.
2. nginx source: fetch nginx's tags (1.24.0, 1.28.0) and quote `ngx_http_upstream_process_upgraded`'s timers verbatim; check the claim that no read timer is armed on the downstream side.
3. Rows: download the run's artifact (or the committed rows) and recompute every number in §7.T and the Result; check the arms interleaved, misses reported, fixtures named.
4. Code/config: the fix's diff against `claude/release-v0`; nothing outside the brief; the effect on the page's connections on 443 stated; simpler form looked for; a mutant (the fix removed) shown failing by the measured cell (the control arm).
5. Gate's runnable steps on the fix tip; scratch merge onto release-v0 for the line-doc size step.
Ends "ready to merge: branch, commit" or fix rows appended.

## Resume

2026-12-23 23:35 UTC: 23:55 UTC: nginx 1.24.0/1.28.0 function identical, no downstream read timer (checked); product image's nginx.conf (1.29-alpine-slim c9366b8c amd64) sets keepalive_timeout 65, README/PR say 75 (minor); next: gate on fix tip, scratch merge, findings
2026-12-23 23:33 UTC: 23:45 UTC: plan pushed; pre-registration (92f46476b before run 51446986333 on 0148c6274) checked; committed rows = artifact 17716642944 byte for byte; §7.T table recomputed, all ranges hold; next: nginx source at tags, fix diff, gate, scratch merge
2026-12-23 23:32 UTC: claimed. Next: the brief.

## Result

Done, blind. No blocker. Ready to merge: `claude/ws-tunnel-dead-reader`, a17b37ca1 (PR 781). Merge it after #779, or resolve the WIRE.md conflict with #779 as the PR says.
* §A5 was pushed before the counted run: 92f46476b at 21:53:35, run 51446986333 created at 21:53:41 on its child 0148c6274. The committed rows are the run artifact's, byte for byte (sha256 ef2a7eff…). Every §7.T cell recomputes as printed, from 72 visits.
* nginx source, read at release-1.28.0 (line 3486) and release-1.24.0: `ngx_http_upstream_process_upgraded` is the same at both tags. It arms timers on upstream write, upstream read and downstream write, and none on downstream read. The theory holds, and T1–T5 hold on the rows.
* The fix is one listener parameter: the measured keep-alive form. The control arm is the mutant and fails in six of six rounds. Nothing outside the brief changed, and nothing simpler was found. Withdrawing `send_timeout` is right.
* Gate: this container stops at the WASM prerequisite. The steps it can run pass, and so does the line-doc size check on a scratch merge onto release-v0 (`gate.log`).
* Minors, for the file's minors row (findings.md):
  * m1: the product image's nginx.conf sets `keepalive_timeout 65`, not the 75 s the PR says.
  * m2: what a live idle reader pays is unsaid: one probe every 20 s, the same as on the direct path.
  * m3: WIRE.md quotes the lab's offset (11.7–12.5 s after the drop), not "about 30 s after the last byte".
  * m4: the PR also conflicts with #779 on the line doc, which it does not name.
  * m5: no product test pins `so_keepalive`; a mutant passes the gate.
In plain words: the measurement and the fix are sound. When the web server sits in front, a reader who disappears while idle had kept their slot for up to an hour. The one setting frees it in about 30 s after their last activity, and nobody still connected is cut. The leftovers are wording and one missing test.
