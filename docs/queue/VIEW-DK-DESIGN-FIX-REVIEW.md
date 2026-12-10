state: done
started: 2026-12-10 23:39 UTC
heartbeat: 2026-12-10 23:40 UTC
by: U1WXjRis
outputs: findings here; claude/view-dk-design e09b76fa4 (docs/lines/client.md, one line); nothing built, nothing run against a host
## Resume
2026-12-10 23:40 UTC: done. Nothing to resume. Next: nothing for this design until the owner reads §14 (no fix row).
2026-12-10 23:39 UTC: claimed (docs/queue-2026-12-09.md: nothing stalled, HOST-ASK-QUEUE-L running and holding HOST-LOCK, so H2-ARM-RUN and TCP-WAYS-RUN wait; docs/queue-client-2026-12-09.md: this row first due, VIEW-DK-DESIGN-FIX done 23:29). This session wrote none of VIEW-DK-DESIGN, its review or its fix. Next: read docs/queue/VIEW-DK-DESIGN-REVIEW.md §Result and VIEW-DK-DESIGN-FIX.md, diff claude/view-dk-design against its pre-fix tip, run exact.mjs.
## Result
Read: claude/view-dk-design 33a937590..c5e46d0ae (ask-model.md §14, lab/view-dk/dk-exact.mjs and .txt, docs/lines/client.md) against docs/queue/VIEW-DK-DESIGN-REVIEW.md and the code at claude/release-v0 62a084283 (controller.js, downloader.js setWant/serveKeep, lab/viewer/hooks.js, viewer.js; unchanged at the release's tip). Fixtures: none; derivations only, the review's 5 472 synthetic inputs (n 1-250, g 1 and 8, w 1-300, four reader places). Never a session, browser, phone or link.
1. **B1 closed** (derived): §14.2 clamps K to n − D and says why (`#keepAhead` needs `budget < n`); §14.1 and §14.3's window row say it. Run here on 62a084283: exact.mjs output byte-identical to exact.txt ("with K clamped to n - D, w >= 2: mismatches 0"); dk-exact.mjs byte-identical to dk-exact.txt (clamped: only w = 1 keys differ, 11 + 102 + 102 = 215; unclamped mutant: +101 g 1, +264 g 8 = the review's 365).
2. **M1 closed**: the D = 1 branch carries the rest of windowOrder's order; setWant's keepOrder = indices.slice(decodeFirst) (downloader.js:348) so it is 63/57/42 frames where [c] left 0. Mutant (branch back to [c]): keep order 0 on all three and "window w=1 g1" 11 → 102, so the script catches it. "Nothing kept at g = 1 until goodput is timed" holds: goodput starts 0 (:96), the cap's slice is empty (:358).
3. **m1 said**: the one-frame window's 215 inputs named, with why no fixture reaches it (frame over 128 MiB); "exact" scoped to two frames or more.
4. **m2 closed**: hooks.js:67's `!fillMode && progress().have` named, a row in §14.6. **n1 closed**: `#have`'s wholes (controller.js:311) and hooks.js's end keyed on D = 1, none on K.
5. **Nothing else changed**: every ask-model.md hunk sits inside §14 (lines 1113-1310), each correction dated with the old text quoted; comment budget ok. Gate not run (docs and a lab script only).
No blocker, no minor; no fix row.

**For the owner, in plain prose.** The page that turns the viewer's three behaviours into two numbers had one real mistake: on clips that fit in memory, which is every ultrasound clip we have, its window option would have fetched frames in a different order than today. The fix adds one rule (keep nothing extra when everything already fits), and I re-ran both checking scripts against today's code myself: the proposal now matches today on every made-up case where the view can hold two or more frames. The low-data option can now fetch a little ahead, and I broke that part on purpose to confirm the script notices. Nothing for you to decide here; the page is ready for your reading.
