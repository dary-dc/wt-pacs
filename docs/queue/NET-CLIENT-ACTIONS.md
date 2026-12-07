state: started
started: 2026-12-07 16:16 UTC
heartbeat: 2026-12-07 16:19 UTC
by: 814rmZG3
outputs: its own page docs/design/net-client-actions.md on claude/net-client-actions (from claude/release-v0), to be pushed; folded into docs/design/lab-host.md by whoever lands second
## Resume
Claimed 2026-12-07 16:16 UTC. LAB-HOST-DESIGN is running (claude/lab-host not yet pushed), so this row writes its own page, as its output allows.
Plan: open and quote GitHub's docs on hosted runners (network, IP ranges, regions, UDP), Actions billing and concurrency for public
repositories, Chromium headless WebTransport; read client/viewer/check.mjs and the page-open timing on claude/release-v0; write
the page with one workflow design and what it can never claim. Nothing built or run.

2026-12-07 16:19 UTC: sources opened (GitHub hosted-runner reference, limits, billing, multi-cloud changelog 2026-10-28): none states whether UDP/QUIC leaves a runner, so the brief's one-off probe was pushed: claude/net-client-actions 52425c7f8, .github/workflows/net-probe.yml (push to that branch only), lab/net-client/. Next: read its three jobs with gh api repos/dary-dc/wt-pacs/actions/runs?branch=claude/net-client-actions, then write docs/design/net-client-actions.md.
