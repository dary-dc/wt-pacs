state: done
started: 2026-12-27 21:26 UTC
heartbeat: 2026-12-27 22:01 UTC
by: 9PZy8XgB
outputs: claude/app-death-on-the-port, fd7c441c6, PR 1079

## Resume

2026-12-27 22:00 UTC: results pushed (172a5f412 + README): no death in 40 visits; next: gate --brief, scratch merge onto claude/route-a-app-shared-memory for the line-doc size step, draft PR into claude/route-a-app-shared-memory, ledger done
2026-12-27 21:49 UTC: run 52174132949: stock step done (no death file, snapshot step running); next: when completed, download artifact into docs/app/evidence/app-death-on-the-port/run-52174132949/
2026-12-27 21:39 UTC: run 52174132949 in progress on 54e7c4454; next: when completed, gh api .../actions/runs/52174132949/artifacts, unzip into docs/app/evidence/app-death-on-the-port/run-52174132949/, read death-*.txt
2026-12-27 21:28 UTC: protocol b176d9cc5 and workflow 54e7c4454 pushed on claude/app-death-on-the-port; next: wait for the app-death-on-the-port run on that push, download its artifact into docs/app/evidence/app-death-on-the-port/run-<id>/, read death-*.txt
2026-12-27 21:26 UTC: claimed. Next: the brief.

## Result

No death in 40 visits (run 52174132949, protocol b176d9cc5 pushed before it): the stock WebView 133's port visit as run 2 ran it, 20 times, then the Chromium snapshot 162's port, 10 fills and 10 on-demand in a seeded order; every visit alive, exact and proved by what carried its bytes; no FATAL EXCEPTION and no self-sent signal in the main log.
The cause stays not known; nothing in the app changed (the brief's outcome for no recurrence). What changed: links.sh keeps every log buffer's lines for any visit whose process did not live to its end, so a later death in any run brings its own stack.
Scope: one API 36 emulator image on one runner, one 56-frame series, behaviour only, no phone. 40 visits rule out a death in most visits, not a once-in-54 one (about 47 % chance of none, derived).
Page docs/app/evidence/app-death-on-the-port.md; app-links-in-the-whole-app.md, docs/app/README.md's A row and docs/lines/app.md corrected in place.
Gate: stops at its prerequisites here (no wasm-pack, not installed); by hand comment budget, line-doc size on the merged tree and gate-parts ok; check_links (3) and check_personal_paths fail on files this PR does not touch. CI's gate does not run on a PR into this base.
In plain words: the app's one crash did not come back in 40 tries of the same download, and the test now keeps the evidence if it ever does; it may still be rare rather than gone.
