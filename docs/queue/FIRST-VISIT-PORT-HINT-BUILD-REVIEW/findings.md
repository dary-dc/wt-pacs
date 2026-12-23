# FIRST-VISIT-PORT-HINT-BUILD-REVIEW: findings (2026-12-23)

Blind review of `claude/first-visit-port-hint-build` at `3f37eea9a` (PR 737, draft, into `claude/release-v0`; the branch holds
`claude/release-v0`'s tip `d38be878b`, so the branch is the merged tree). Read against the brief and its plan option (1).

## Rerun (measured here, this container)

* `deploy/entrypoint_test.sh`: 14/14 ok under `sh` (dash) and bash. busybox is absent here, so not run under the image's ash.
* The other `deploy/` stub tests the gate runs (`web-files`, `server_start`, `renew`, `push-image`, `deploy`, `host-setup`): all exit 0.
* Mutants redone on `deploy/nginx/entrypoint.sh`, each killed: old hints kept on restart (2 FAIL), EXACT condition inverted (5),
  path kept in the origin (4), validation removed (2), hint placed after `<head>` not `</title>` (4), validation regex loosened (2),
  host class widened to `[^/]+` (2).
* By hand (dash and bash): an invalid `EXACT_WT_URL` with `EXACT_SERIES` set stops the container with its message (not in the tests).
* Line docs on the branch (= merged tree): every `docs/lines/*.md` at most 12 288 bytes.
* `scripts/comment_budget.sh`: ok.
* `check_equivalence.sh --local`: stops at prerequisites here (`client/transport/wasm/pkg/` not built), as the build row found; image mode needs a daemon.
* No CI run on `3f37eea9a` (gate.yml fires on `claude/release-*` only).

## Against the brief

* The hint is the measured one: `run.mjs` on `claude/first-visit-port-hint` inserts `<link rel="dns-prefetch" href="https://static.test:4433">`
  after the title; the entrypoint writes the same form (origin, port, no path) after `</title>` of `client/viewer/index.html`, which
  nginx serves at `/` and `/?series=`. `WT_URL` is the same value the server writes into `dev-transport.json` (compose.yml), so the
  origin is the one the browser dials.
* The image runs its entrypoint as root on a writable layer (no `read_only` in `deploy/`), so the rewrite can run; a restart removes the previous lines first.
* CSP: both quotes checked verbatim against the sources today: WHATWG HTML dns-prefetch step "The user agent should resolve an origin
  given partitionKey and url's origin."; CSP3 (W3C Working Draft, 8 December 2026) §4.1 "This specification provides algorithms which
  allow Fetch to make decisions about whether or not a particular request should be blocked or allowed". Derived, as labelled.
* No change to the transport, its port or `udp-443.md`. Nothing outside the brief changed beyond docs pointing at it.

## Blockers

None.

## Minors (none blocks)

* m1. `deploy/README.md` says a `WT_URL` "with no `https://` host and port stops the container"; the port is optional in the check
  (`https://h.example/` passes). Also new: a host with `_` (`https://h_x.example:4433/`) now stops a container that started before.
  Public certificates do not carry such names, so theory says no deploy is hit; the README could say "no https host".
* m2. Simpler form: `hint()` repeats `origin()`'s sed two lines above; one origin extraction would serve both the policy and the hint.
* m3. The rewrite has run only under dash and bash, never under the image's busybox ash nor in the image; the merged tree's CI
  (image job and `check_equivalence.sh`'s new assertion) owes it, and should be read before the release ships.
* m4. No test of the `EXACT_WT_URL` refusal (checked by hand above).

ready to merge: claude/first-visit-port-hint-build, 3f37eea9a
