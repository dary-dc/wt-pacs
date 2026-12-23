state: done
started: 2026-12-23 11:22 UTC
heartbeat: 2026-12-23 11:27 UTC
by: fiTyNPkV
outputs: claude/first-visit-port-hint-build, 3f37eea9a, PR 737

## Resume

2026-12-23 11:25 UTC: 11:45 UTC: built at 09f162730 (entrypoint renders the hint, stub tests mutated, check_equivalence strips+asserts, docs). Next: gate --brief --log in /tmp/wt-ledger, line-doc size on a scratch merge, draft PR into claude/release-v0, done.
2026-12-23 11:22 UTC: claimed. Next: the brief.

## Result

Done. `claude/first-visit-port-hint-build` 3f37eea9a, draft PR 737 into `claude/release-v0` (from its tip d38be878b), option (1) of the plan.
nginx's entrypoint writes `<link rel="dns-prefetch" href="<origin>">` after the viewer's `<title>` from `WT_URL` (and `EXACT_WT_URL` with `EXACT_SERIES`); a restart replaces the lines; a `WT_URL` with no https host and port stops the container. No change to the transport or its port.
Checks: 8 new stub cases in `deploy/entrypoint_test.sh` (default origin, a deploy's origin, page kept, both transports, restart, refusal), killed by 7 mutants; one equivalent mutant (`<title>` for `</title>`) named. `check_equivalence.sh` strips the hint before comparing with dev-server.py and asserts both hints on the image.
CSP (derived, sourced, not measured): HTML's dns-prefetch steps only "resolve an origin" (WHATWG HTML, 2026-12-21); CSP3 §4.1 (W3C WD 2026-12-08) decides on Fetch requests; no request, nothing for the policy to block.
Not run here: the full gate (stops at prerequisites: wasm-pack absent, not installed), check_equivalence.sh (no nginx, no docker daemon), the entrypoint under busybox (tests ran under dash); gate.yml does not fire on this branch. Owed to CI on the merged tree; log `docs/queue/FIRST-VISIT-PORT-HINT-BUILD/gate.log`.
Line doc `transport.md` trimmed to 12 287 bytes; #733 edits the same files (ARCHITECTURE.md's next line, transport.md), so its merge will meet small conflicts.
Fixtures: stub entrypoint under dash with the repo's index.html; no browser, no image.
Not covered: the several-series list page (`/` with index.json) carries no hint; only the viewer does, as the brief asks.
For the owner: the viewer's page now tells the browser, as it loads, to look up the picture server's address on its own port, which the measurement showed saves one network round trip on a first visit with the server left on port 4433. The deploy sets it from the address it already has, so there is nothing new to configure. It has not yet run inside the real web image; the review and CI on the merged branch check that.
