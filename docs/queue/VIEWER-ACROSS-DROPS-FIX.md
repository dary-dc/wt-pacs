state: done
started: 2026-12-23 07:41 UTC
heartbeat: 2026-12-23 07:44 UTC
by: 5iro3e4G
outputs: claude/viewer-across-drops e8a4fba8e, PR 721

## Resume

2026-12-23 07:44 UTC: e8a4fba8e on claude/viewer-across-drops: page corrected (B1, m3, m1/m2 noted), line doc 12286 B; next: scratch-merge onto claude/short-drops, size step, done
2026-12-23 07:41 UTC: claimed. Next: the brief.

## Result

Done: `claude/viewer-across-drops` at `e8a4fba8e` (PR 721, draft, not merged); the page's words only, no run.
B1: §Results now lists every handshake the server logged as ended after the restore in the `removed-3s` rounds (Chrome
orders 6, 7, 13 at R+0.89–0.95 s; `error 46` in orders 13 and 16 at R+0.16–0.17 s; none in order 8), quoted from
`server.log`. §Verdict's mechanism and the owner's paragraph are corrected in place. Read further than the review's
table: each R+0.9 s close carries Chrome's own reason, `No recent network activity after ~4.0 s. Timeout:4s`, which puts
that dial's start 0.01–0.02 s after the cut's first step. So (*derived*) the dial made at the cut was held until Chrome's
own 4 s handshake timeout, not the downloader's 5 s `dialMs`, then `redialMs` 1 s, then a dial that served at R+2.0 s.
This agrees with the review's "refused/ended by the client plus `redialMs`, not `dialMs`", and adds that for these lines
"ended" means timed out. Why `error 46` happens is still not determinable; what decides it is the client's trace of each dial.
m3: corrected. Setup 2's asks were on the round's first session (its reads `fill_misses=1 tile_misses=6` match), and a second
session that read only a fill ended after the WebGL2 context was lost. m1 and m2 are noted for reruns.
The decision (b) and its thresholds are unchanged. The line doc is 12 286 bytes, and the scratch merge onto `claude/short-drops`
keeps every line doc within size. The gate was not run (this is a docs-only change). The comment budget passes.
For the owner: Chrome's 2 s wait is its own 4 s give-up on the attempt made during the cut, then our 1 s pause. A fresh
attempt when the network returns would save both. REDIAL-AFTER-DROP-FIX's option (2) is that fix.
