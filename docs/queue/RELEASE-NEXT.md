state: done
started: 2026-12-03 22:06 UTC
heartbeat: 2026-12-03 23:00 UTC
by: RMbMCdA1
outputs: claude/release-next a53cbb433 (from main cf8e0176a); draft PR 485 into main, not merged; probes and rows in docs/queue/RELEASE-NEXT/ (together.mjs, together-*.txt, memory-c2176f34b.jsonl, gate-c2176f34b.txt, css-try.mjs, phone-*.png, pr-body.md)
## Result
1. Eight --no-ff merges in the brief's order, each reviewed with no blocker; conflicts settled as in the Resume. Pushed after the client merges (bba181ce2).
2. Strip check M1 repaired (c2176f34b): it waits for the line above the bar before measuring. Check only.
3. **Gate whole OK in 443 s on c2176f34b**; `--quick` OK in 318 s on db1802116; 4 skips by name (no lavapipe/Xvfb, stacks end to end, cross-codec/Firefox).
4. Together, on the deploy image (EVERY_SERIES=1), dbts_b1 and usb_cine, desktop and an emulated Pixel 7 (together.mjs): list -> study opens, strip and metrics off; a slice asked lossless, 40 slices away and back slow and fast, painted 3 more times, every time lossless (the worker's own paint events); the saved report counts 1 press; a report sent on going back to the list and kept by nginx; reports off: GET /visit-report 404 and no ask.
5. **Found and fixed (db1802116)**: on a phone with the strip on, the folded bar pushed the report button off screen (637 of 412 px). Now the status line, then the counts, give up room; 404 of 412; desktop unchanged to the pixel. Layout only, not timed.
6. Memory, *measured* (memory-churn.mjs, 90 s cine, 2 rounds): dbts_b1 G 1 peak 772/766 MiB, G 8 1117/1117 MiB.
7. Left: LOSSLESS-STAYS-REVIEW M1, M2; a console 404 per visit on a host without reports (the page's probe); lab/phone/runner.test.mjs 10/11 on main too.
9. CI on PR 485 at a53cbb433: gate and deploy green (23:13 UTC); mergeable, no conflict.
8. **Owed**: one line on drafts 481, 483, 484 pointing to 485: this session's permission layer refused the comments, not retried.
Fixtures and limits: dbts_b1 (50 x 2560x3328, 10-bit) and usb_cine (64 x 512x512) at Q 8; one 4-core container, loopback, headless Chromium on SwiftShader; phone emulated only; no real link. Docker Hub answered 429: the image built with REGISTRY=mirror.gcr.io/library (same digests); started with MEMLOCK=8388608 NOFILE=20000 (the sandbox's limits, deploy/README.md).

**For the owner.** Everything reviewed since PR 450 now sits on one branch with one draft PR (485), so you can check it together and merge it with one word. I tried the parts against each other on the real deploy image with a real breast DBT and an ultrasound clip. A slice you make lossless stays lossless however you scroll, and the press is counted in the visit report. One clash turned up: on a phone with the live strip on, the strip's counts pushed the report button off the screen; one layout rule fixes it. Memory during a 90-second cine on the largest series peaks under 1.2 GB. Before the memory fix it climbed to 8-10 GB in groups of 8. Still yours to judge: lossless frames are fetched one at a time (M1), and a lost connection can show the red "check failed" label (M2). Owner decision: merge #485 into main, after RELEASE-NEXT-REVIEW.
## Resume
Done. Owed by someone with permission: the pointer comment on drafts 481, 483, 484 (Result, item 8).
**claude/release-next pushed with the client merges in it** (bba181ce2, 2026-12-03 22:08 UTC): FINGER-SCROLL may start from it.
The eight --no-ff merges in the brief's order. Conflicts and how they were settled: docs/lines/client.md and docs/lines/release.md, both
entries kept; client/viewer/index.html, the strip's CSS and canvas with the visit report's ask and button, the hidden rule covering both,
`#counts` placed before `#status` in the bar; deploy/web-files.sh, both strip.js and visit-report.js; client/viewer/viewer.js, the
Lossless press counted for the report and always `view.exact()` (Amendment 13: no way back to the view).
Done also: the strip check M1 (WINDOW-STRIP-FIX-REVIEW) repaired: settles on the line above the bar (c2176f34b).
Running: `PYTHON=.venv/bin/python scripts/gate.sh` whole on c2176f34b (the container needed README §Prerequisites and `git fetch --unshallow`:
check_links reads history). Fetched dbts_b1 and usb_cine (lab/av1/fetch_data.sh); their demo series made (scripts/demo-series.sh, 153 s: dbts_b1, -level, -q8-g1, -q8-g8; usb_cine, -level, -q8-g8).
A first gate run failed clock.test.mjs (a tick 7 ms late) while the encode ran beside it; alone, 3 of 3 pass; the gate is run again on a quiet host.
**Gate whole: GATE OK in 443 s on c2176f34b** (RELEASE-NEXT/gate-c2176f34b.txt; 4 skips by name). Docker Hub answered 429 to this host: the
deploy image builds with REGISTRY=mirror.gcr.io/library (the same digests, Containerfile's own mirror rule).
Memory, *measured* (lab/viewer/memory-churn.mjs on c2176f34b, 2 rounds, 90 s cine, renderer PSS; RELEASE-NEXT/memory-c2176f34b.jsonl): dbts_b1-q8-g1
peak 772 and 766 MiB, fill 1.6 and 1.4 s; dbts_b1-q8-g8 peak 1117 and 1117 MiB. Building the deploy image now. Next: the deploy image (EVERY_SERIES=1, VISIT_REPORTS=1 then unset) and `RELEASE-NEXT/together.mjs` against it;
memory-churn.mjs one cine arm on dbts_b1; then the draft PR into main; lines 481, 483, 484.
