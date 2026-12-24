# WS-CSP-PORT-443-REVIEW: findings

Blind (§Reviews), on `claude/ws-csp-port-443` `11ca8b7fa` (draft PR 791 into `claude/release-v0`), 2026-12-24.

## Checked

* **The refusal and the fix, rerun** (measured, `rerun.jsonl` here): the row's `csp-dial.mjs`, unchanged, run interleaved
  before (`claude/release-v0`) and after (the branch), twice, `WT_URL=https://pacs.example/`, web's `WS_URL=wss://pacs.example:4433/`.
  Before: 1 refusal (`connect-src blocked wss://pacs.example:4433/id/?ask=fill:0-2`), 0 connections reach 4433, both times. After:
  `connect-src 'self' https://pacs.example wss://pacs.example wss://pacs.example:4433`, 0 refusals, 8 connections, both times.
  Fixtures and limits as the row's: the real entrypoint and template, a Node HTTPS stand-in for nginx, a bare TCP listener for the
  server, Playwright's headless Chromium on a cloud container; whether the CSP lets the dial out, not a completed session.
* **The tests rerun** on the branch: `entrypoint_test.sh` 10 ok; every `deploy/` test and `compose_test.py` pass.
* **Mutants of `entrypoint.sh`**, each killed: the origin line dropped (1 FAIL), the check dropped (2), the trailing `/` kept in the
  origin (1, mine), the check loosened to `wss://.*` (2, mine).
* **Nothing outside the brief**: published mode's web gets no `WS_URL` (`compose.yml`), so its CSP is unchanged; host mode with
  `WT_PORT=4433` has `WS_URL` empty (`host-setup.sh`), so unchanged. The `wss://host[:port]/` check is past the brief's "nothing else",
  but it is the entrypoint's own form for `WS_UPSTREAM` and `EXACT_SERIES`, and refuses a value pasted into a header: kept.
* **The simpler form looked for**: `wss://$host:*` from `WT_URL` alone would need no compose change and no check, but lets the page
  dial every port of the host; the branch's form names the one origin. The branch's is the better design.
* **Merged tree** (`claude/release-v0` + the branch, `--no-ff`, no conflict): `gate.sh --quick` stops at the WASM client's
  prerequisite (no `client/transport/wasm/pkg`, its toolchain not installed here); run by hand instead and passing: comment budget,
  line-doc size (`release.md` 12 285 of 12 288 bytes), every `deploy/*_test.sh`, `visit_kept_test.py`, `compose_test.py`,
  `agent_test.py`. Not run: the client bundles' and type-check steps past the prerequisite, the browser steps, CI (no gate on this
  branch name).

## Blocker

* **B1. Half of the fix has no test.** Deleting `WS_URL: "${WS_URL:-}"` from `compose.host.yml`'s web service leaves every test
  green (run: `server_start_test.sh` 0 FAIL, `compose_test.py` OK, every `deploy/*_test.sh` passes). That line is what gets the
  origin to the entrypoint in the deployment; the row's after-run set `WS_URL` on the entrypoint directly, so no run or test shows
  the deployed web receiving it. Fix: one `check` in `server_start_test.sh`, beside its `compose.host.yml` server check, that the
  web service carries `WS_URL: "${WS_URL:-}"`; mutated by deleting the line.

## Minor

* **m1.** The check refuses an IPv6 literal (`wss://[2001:db8::1]:4433/`), which `origin()` takes for `WT_URL`; a certificate
  for a name is what `host-setup.sh` sets up, so only a hand-written `.env` meets it. Say it in the README's sentence, or leave it.
* **m2.** `docs/lines/release.md` is 3 bytes under its 12 288: the fix row's own line must trim as much as it adds.
