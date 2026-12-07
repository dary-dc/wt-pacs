state: started
started: 2026-12-07 14:16 UTC
heartbeat: 2026-12-07 14:23 UTC
by: AQfrgmck
outputs: claude/release-v0 36af54695 (17 merges pushed; gate, image, mutants, PR next)
## Resume
Claimed 2026-12-07 14:16 UTC. Plan: read §Decisions this week in docs/lines/coordination.md and every candidate branch's review status file; list each branch in or out with the reason; merge --no-ff into claude/release-v0, one at a time, pushing after each; then the whole gate, the deploy image, the named mutants; the draft PR into main, Release V0.
2026-12-07 14:18 UTC: weighed (§Branches weighed in the result, when written). IN, merge order, each --no-ff into claude/release-v0 from 972b5fe3b, one push each:
exact-failed-blocked 6f5be29f4, native-off 3919e7d04, deploy-plain-http 982ee4ebc, cert-renewal a985c55f9, health-probe 8506b0795,
endpoint-origin f865dfd5f, endpoint-admission 6e888d1be, dep-audit f37e3fb42, gate-flakes ffd7ba314, fsync-pack e35bfcfb0,
ci-release-trigger 8c5770f03, manifest-preload 8494f57e6, outage-withheld e9bf6edbe, group-hold-loss 59d73c70d,
telemetry-one-step 9e3e25166, client-docs-true 65df42c5b, transport-line 8f1f8af9c, api-v0 a35f4beec.
Next after the merges: scripts/gate.sh whole on the tip, the deploy image, the reviews' mutants, the PR, §Decisions this week.
2026-12-07 14:20 UTC: 17 of 18 merged and pushed (claude/release-v0 36af54695); telemetry-one-step left out (12-04 base, conflicts in controller.js, viewer.js, web-files.sh, client/README.md against the 12-07 release; a rebase row owed). Conflicts resolved in the merge commits, each message says how (health-probe, endpoint-origin, endpoint-admission, outage-withheld, client-docs-true; line docs unioned). One doc made true after: ARCHITECTURE.md's exact:false paragraph. Next: scripts/gate.sh whole on the tip (setup as RELEASE-1207-FIX-REVIEW: wasm-pack, WASM client, playwright link, dockerd), then the deploy image, then mutants.
2026-12-07 14:23 UTC: the whole gate running on claude/release-v0 36af54695 (PYTHON=.venv/bin/python; wasm-pack 0.15.0 installed, the WASM client built, the decoder vendor fetched, dockerd started; Playwright 1.63.0 with /opt/pw-browsers chromium-1243). If this session ends: re-run it the same way from a fresh worktree of claude/release-v0. Then the deploy image, then the mutants: controller.js (outage-withheld parent and R1, exact-failed-blocked's gate removed), server.rs ALPN (the probe's ALPN under --raw-quic only; native offered always), health-probe-fix's fix_mutants.py, group-hold-loss's parent line.
