# CRAFTED-PORT-RACE-REVIEW: findings (2026-12-23, blind)

Reviewed: PR 696, `claude/crafted-port-race` `d278782da` against its merge base `2e57ee97a` with `claude/release-v0`.

## Checks (measured, one cloud container, x86_64, Node 22.24.0)

* **Nothing else changed.** The diff is `client/viewer/crafted.mjs`, `one-port.mjs`, `one-port.test.mjs`, one `run` line in
  `scripts/gate.sh`, and `docs/lines/client.md` (PR 696's row and three shortened wordings, no fact dropped; 12 288 bytes).
* **The test fails first.** The pre-fix shape written behind the same signature (UDP bound first on `first`, TCP on its
  number, no retry) fails `one-port.test.mjs` with `EADDRINUSE`; the tip passes.
* **Mutants redone**, each against the tip's `one-port.mjs`:
  no retry after TCP's `EADDRINUSE` — fails (`EADDRINUSE`); no retry after UDP's — fails (`EADDRINUSE`); retry on the same
  number — fails (`after 8 tries`); UDP on its own number — fails (assertion, ports differ); TCP not closed when UDP is
  refused — the test hangs (killed at 20 s, see m1); the success path's `off("error")` dropped — passes (m2, harmless).
* **The transport file's one number.** `crafted.mjs` writes `honest.address().port` into `/wt/dev-transport.json` and the
  CSP origin; `honest` is the pair's UDP socket and `honestTcp` its TCP server on the same number (asserted by the test).
  The `honestTcp` reference inside the connection callback is read only after the destructuring has run.
* **Simpler form.** The brief's simplest option (TCP on port 0, UDP on its number, bounded retry) is what was built; no
  simpler one found that still makes the collision impossible.
* **Merged tree.** `d278782da` merged `--no-ff` onto `claude/release-v0` `d38be878b` (scratch tree `ae49e3761`): clean;
  every line doc within 12 288 bytes (`d38be878b` already trims `release.md`, the red of CI run 51221769151).
  `one-port.test.mjs` ok there. `crafted.mjs` there: 1 failing, `?client=ws` (the `ws-session.js` bundle is absent in
  this container: "the downloader failed to start"); the same single failure on the base `2e57ee97a`, so not this change.
  The local gate stops at its prerequisites (no WASM client build here): `gate.log`.
* **CI.** Run 51221769151 (`claude/release-crafted-port-race`, `d278782da`): gate red only on `docs/lines/release.md`
  12 676 bytes, base's. Run 51222972477 (`claude/release-crafted-port-race-ci`, the tip plus a `release.md` trim only):
  `GATE OK in 1140 s`, `one-port: ok`, `crafted links: 10 refused … ?client=ws over a WebSocket`; deploy green.

## Minors (none blocks)

* **m1.** A pair left listening on a refused UDP bind hangs `one-port.test.mjs` instead of failing it, and `gate.sh`'s
  `run` has no timeout, so the gate would hang rather than go red. A `setTimeout(...).unref()` exit in the test would turn
  it into a failure.
* **m2.** Dropping `s.off("error", fail)` after a successful bind changes nothing the test sees; a later `error` would be
  swallowed by a settled promise. Not worth a test.

## Verdict

No blocker. ready to merge: `claude/crafted-port-race`, `d278782da` (into `claude/release-v0`).
Scope: one x86_64 container and GitHub's Linux runner; the race is made on purpose on 127.0.0.1 only.
