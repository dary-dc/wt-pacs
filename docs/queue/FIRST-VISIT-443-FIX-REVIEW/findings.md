# FIRST-VISIT-443-FIX-REVIEW: findings

Blind review, 2026-12-23, of PR 727, `claude/first-visit-443` at `1061a3494` (three commits on the reviewed `b53baacb0`:
B1 `3d6f07b9f`, B2 `0f4050cba`, docs `1061a3494`), against FIRST-VISIT-443-FIX's brief, B1 and B2 of
`docs/queue/FIRST-VISIT-443-BUILD-REVIEW/findings.md` and the queue's §Reviews. This session wrote none of the work.
Verdict: **no blocker. Ready to merge: `claude/first-visit-443`, `1061a3494`** (into `claude/release-v0`, by the coordinator
at the owner's word; not merged here).

## B1 closed (read from the code, tests with stubs; not run in a browser or on a host)

* `host-setup.sh` writes `WS_URL=wss://$DOMAIN:4433/` with `WT_PORT=443`, `WS_URL=` with 4433; `compose.host.yml`'s server
  takes `"${WS_URL:-}"` (compose reads `deploy/.env` from the first file's directory, as it already did for `WT_URL`).
* With `EVERY_SERIES=1`, `scripts/series-root.sh:24` writes `ws_url` as `${WS_URL%/}/id/<hex id>`, the same `/id/<hex id>`
  path as `wt_url`; the viewer passes `transport.ws_url` as `wsUrl` (`client/viewer/viewer.js:346`, `:366`), so the `ws` client
  dials `wss://$DOMAIN:4433/id/<id>`, the server's own TCP 4433. With 4433 the file names no `ws_url`, as before.
* `deploy.sh` now dials the file's `ws_url`, else its `wt_url`, as `https://` with the upgrade headers: on 443 with no
  `ws_url` that is nginx's 443 and the check fails, which is the case B1 asked it to catch.
* README rows and `udp-443.md` corrected in place (a dated "Corrected" sentence, the old text kept).

## B2 closed (stubs)

* `nat_live` (one function for both paths): with 443, `-C || -I`; with 4433, `-D` while `-C` finds a copy, `|| break` against
  a `-D` that fails. Called after the ufw reload, so on 4433 the copies the reload leaves are deleted; on 443 the reload's own
  copy is found and nothing is inserted twice. Copies a later owner's reload adds under 443 are left and said harmless in the
  README (*derived*: `DNAT`/`REDIRECT` are terminating targets, so the first copy matches and later ones are never reached).
* The ufw stub's reload now appends `before.rules`' nat rules to the live table, and the iptables stub's `-D` takes one copy,
  as iptables does: a more faithful stub, not a looser one.

## Claims rerun (this container: Linux 6.18, dash as /bin/sh, iptables 1.8.10; no Docker, ufw, browser or QUIC)

* `deploy_test.sh`, `host-setup_test.sh`, `server_start_test.sh` pass at `1061a3494`.
* The new tests on `b53baacb0`'s code: `server_start_test` 1 FAIL (compose's `WS_URL`), `host-setup_test` 4 FAIL (`WS_URL` in
  `.env` on both ports, the ufw live copies `0 3 0 2` against `0 3 0 0`), `deploy_test` fails throughout (its stub answers the
  WebSocket only at `/id/s1`; the old check dials `/`), including the B1 case "the WebSocket dialled where the page dials".
* **Mutants, my own, 8 of 8 killed**: deploy.sh ignoring `ws_url`; deploy.sh's fallback dialing TCP 4433 with `wt_url`'s path
  (the original fault's shape); host-setup writing no `WS_URL` on 443; `WS_URL` on 4433 too; `compose.host.yml` back to `""`;
  `nat_live` dropped from the ufw path; one `-D` instead of the loop (`0 3 0 1`); an unconditional `-I` on 443 (3 cases).
* `docs/transport/evidence/udp-443/run.sh` rerun: output byte-identical to `run-2026-12-23.txt` (`run-sh-rerun.txt` here).
* Comment budget ok. Every line doc within 12 288 bytes (largest 12 282) on a scratch merge into `claude/release-v0`
  `d38be878b`, which is already the branch's base (no conflict, nothing to merge).
* `scripts/gate.sh --quick --no-browser` stops at its prerequisite (`client/transport/wasm/pkg/transport_wasm_bg.wasm`
  missing; `gate.log` here), as the build's and its review's did. No CI ran on `1061a3494` (0 check runs: the branch is not
  `claude/release-*`). shellcheck is not installed here; `sh -n` and `bash -n` pass.

## Scope

Only `deploy/` (the three scripts, their tests, `compose.host.yml`, README), `udp-443.md` and its `run.sh`, and the release line
doc changed; no server or client code. Nothing outside B1 and B2. No simpler form found: the `ws_url` the file already supports
is the smallest change that names 4433, and one function now holds both paths' live rule.

## Minors (no fix row of their own)

* m1. The deploy_test case "no ws_url: the check fails" also holds on `b53baacb0` (the old check fails too, at `/`); it is
  pinned by the second mutant above, and its partner case fails on `b53baacb0`.
* m2. `udp-443.md` says the B1 correction twice (the dated "Corrected" sentence and the first half of "Two fixes"); wording.
* m3. *Theory, unchecked:* `nat_live` on the ufw path assumes `iptables` addresses the same backend (nft or legacy) that ufw
  loads `before.rules` into; on a host where the two differ, `-C` would find nothing. Not sourced either way here.
* m4. The release line doc on the branch still says "Owed: the fixes' review"; a review pushes no branch of its own, so it is
  left for the merge.
