state: done
started: 2026-12-27 21:08 UTC
heartbeat: 2026-12-27 21:13 UTC
by: ha5F75Xb
outputs: claude/work-ledger 1640f66921 docs/queue/CLIENT-UNDER-ITS-KEY-REVIEW/; reviewed PR 1075 at e585a3bea5

## Resume

2026-12-27 21:09 UTC: claimed; worktree at origin/claude/client-under-its-key e585a3bea5; nginx 1.24 unpacked (not installed) in scratch. Next: NGINX_ROOT=<scratch>/ngx node deploy/nginx/client-key.test.mjs, then --unkeyed and the other mutants.
2026-12-27 21:08 UTC: claimed. Next: the brief.

## Result

Done, no blocker: ready to merge: claude/client-under-its-key, e585a3bea5 (PR 1075, draft, into claude/release-v0; not merged).
Rerun here (`client-key.test.mjs` as committed; nginx 1.24 from Ubuntu's package unpacked, not installed; headless Chromium, one profile, loopback):
* Keyed: after build 2 the returning visit runs page 2, module 2, worker 2; a third visit asks for no code; a tab open over deploy 2 loads build 1's strip and dav1d (200, ran 1); over deploy 3 it loads build 2's; build 1's key 404.
* `--unkeyed` (today's headers) shows the mix: page 2 over module 1 and worker 1, twice; the open tab runs build 2's strip.
* Mutants redone, each failing: `expires max` dropped, one build kept, a fixed key. An absolute `/client/` import in `viewer.js` passes the browser test but `web-files_test.sh` refuses it (minor m1).
* CI on e585a3bea5 green (gate, parts, deploy); the deploy job on the image serves the keyed code with the same headers and bytes, `max-age=315360000`, another key 404.
* Measurement: protocol pushed before the harness and the rows; medians and every quoted ratio recomputed from the 84 rows; n = 4 cells use the upper middle (m2, ≤ 2 ms).
Limits: the image's nginx 1.29 not run here; `ws-session.js` not built here (a stand-in file at its path for the runs); HTTP/2 not run, as the row says.
Findings and raw runs: `docs/queue/CLIENT-UNDER-ITS-KEY-REVIEW/findings.md`. Minors m1, m2 for the gathering row; no fix row.
For the owner: the change does what it says. A returning reader runs exactly the deployed build, an unchanged client is not downloaded again, and a tab open over one deploy keeps working. I broke it four ways and three broke the test. The fourth, a script naming its code by absolute path, is caught by another check.
