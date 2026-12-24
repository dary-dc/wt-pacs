state: blocked
started: 2026-12-24 01:58 UTC
heartbeat: 2026-12-24 02:02 UTC
by: Zhgnevof
outputs: claude/work-ledger docs/queue/WS-CSP-PORT-443-REVIEW/ (findings, rerun, gate log); PR 791 not merged

## Plan

Decides: whether PR 791 (`claude/ws-csp-port-443` 11ca8b7fa) is ready to merge into `claude/release-v0`.
Checked, blind (§Reviews), against WS-CSP-PORT-443's brief:
1. The refusal shown: reread `docs/queue/WS-CSP-PORT-443/rows.jsonl` against its Result; rerun the before/after where the container allows.
2. The diff: only compose.host.yml, entrypoint.sh, entrypoint_test.sh, one README sentence, the line doc; nothing outside the brief.
3. The tests rerun on the branch; the two mutants redone (origin line dropped, check dropped), plus one of my own.
4. The simpler form looked for (e.g. no validation, or connect-src from WS_URL only); the CSP for the default 4433 setup unchanged.
5. Gate --quick on the merged tree, each skipped step named; the line-doc size step.
Ends "ready to merge: branch, commit", or blockers with WS-CSP-PORT-443-FIX and its review appended.

## Resume

2026-12-24 02:00 UTC: Rerun reproduces (rerun.jsonl: before 0 reached/1 refused, after 8/0, x2); tests pass; mutants M1-M4 killed; web's WS_URL in compose.host.yml survives deletion (no test): B1 candidate. Next: gate --quick on merged tree, line-doc size, findings.
2026-12-24 01:58 UTC: claimed. Next: the brief.

## Result

Blocked on one blocker, with its fix row appended. PR 791 (`claude/ws-csp-port-443` 11ca8b7fa) is right in what it changes, but half of it has no test.
- Rerun, interleaved twice with the row's csp-dial.mjs (measured, docs/queue/WS-CSP-PORT-443-REVIEW/rerun.jsonl). Before: 1 CSP refusal and 0 connections to 4433. After: 0 refusals and 8 connections.
- Mutants of entrypoint.sh: 4 killed (the row's 2, plus a kept trailing / and a loosened check).
- Published mode, and host mode on 4433, are unchanged. The wss://host[:port]/ check is kept: it is the entrypoint's own form.
- B1: delete web's `WS_URL` from compose.host.yml and every test stays green. That line carries the fix to the deployment. WS-CSP-PORT-443-FIX (one check in server_start_test.sh, mutated) and its review are appended.
- m1: an IPv6 literal WS_URL is refused. m2: release.md is 3 bytes under its size.
Findings: docs/queue/WS-CSP-PORT-443-REVIEW/findings.md.
Fixtures and limits: a Node HTTPS stand-in for nginx, a bare TCP listener for the server, Playwright's headless Chromium on a cloud container. Only the CSP's verdict on the dial is claimed.
Gate on the merged tree: --quick stops at the WASM prerequisite. Run by hand and passing: comment budget, line-doc size, every deploy test.
For the owner: the fix works, and its effect was seen again here. But nothing yet catches the compose line that hands the WebSocket's address to the web container being lost. One test line closes that, and then the PR can merge.
