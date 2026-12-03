Row DEPLOY-STEPS of `docs/queue-2026-11-30.md`: one sequence from an empty Linux host to several series served over the internet, in `deploy/README.md`, run from nothing in containers. Docs and `deploy/`, plus two small fixes the sequence tripped over outside `deploy/` (named below).

## What changed

* `deploy/README.md` opens with **§From an empty host to the internet**: one screen of commands, variables only (`DOMAIN`, `ADDR`, `TLS`, `STUDIES`, `FIRST`), from the clone to start, logs, stop, update and roll back; then *Why each step* (the host's network, the ports and why nothing can stand in front of the transport, the certificate and its renewal, ARM64); **§The checks from outside** (six commands, each with the answer expected and what a failure means); **§What goes wrong**; and the run. The diagram moved to §The shape; the rest of the file is as it was, with `TLS_DIR`'s row and the off-host example corrected.
* `deploy/compose.host.yml` (new): `server` and `exact` on the host's network (the owner's decision, 2026-12-01), binding `PUBLISH_ADDR`, the exact server on 4434, the WebSocket on. `compose.yml` alone still publishes, as before.
* `deploy/compose.yml`: `TLS_DIR` also mounted at `/supplied` in `server` and `exact`, so the page's certificate serves the sessions and no hash is pinned (`server-start.sh` already supported it; nothing mounted it). **Behaviour change**: a `TLS_DIR` certificate must now name `WT_URL`'s host.
* `deploy/server_start_test.sh`: checks both mounts and the override's exact port (each mutated and seen to fail).
* `client/transport/wasm/build.sh` (outside `deploy/`): binaryen for the builder's architecture. It fetched the x86-64 build alone, so the web image could not build on an ARM64 host. The aarch64 checksum is the one GitHub served on 2026-12-03 (trust on first use).
* `client/viewer/check.mjs` (outside `deploy/`): adds its parameters to the URL's own query (it appended a second `?`, so `?series=<id>` was lost and a host with several series opened its list), and knows `--client ws`.
* `docs/transport/network-mode.md`: the override is built (correction in place); `docs/lines/release.md`.

## Result

Run 2026-12-03 in a cloud container (x86-64, 4 cores, Docker 29.9.3, compose 5.7.1, cgroup v1, dockerd started by hand), from nothing: both images built, then the sequence with `DOMAIN=demo.test` → the host's second address, a test authority trusted in Chromium's NSS store, `MEMLOCK=8388608 NOFILE=20000` (the sandbox's limits). Fixtures: two series of the gate's 16-bit grey HTJ2K frame, 3 and 7 frames. They test the path, not speed, and say nothing about DBT or clips.

* page `HTTP/2 200` with the isolation headers; list `["grey3", "grey7"]`; transport file with `cert_sha256: ""`; WebSocket upgrade `101` (measured).
* `check.mjs --url`: 3/3 and 7/7 exact over WebTransport, 7/7 over `?client=ws` (measured).
* Renewal: a new leaf, `restart server web`: the new serial on 443 and on 4433 (measured). Tag, `down`, re-tag, `up -d`: both healthy again.
* **Chromium refused the test authority on QUIC and accepted it on TCP.** Its proof verifier returns `ERR_QUIC_CERT_ROOT_NOT_KNOWN` for a chain that "does not chain to a known root and the origin connected to is not on a list of domains where unknown roots are allowed" (`net/base/net_error_list.h`, chromium/src `dc012de0`). The QUIC checks passed with `--webtransport-developer-mode`. A public authority's certificate needs no flag (derived, not run).
* Mutants: without the `/supplied` mount, the WebSocket check fails (1006); with the old URL join, no result.
* ARM64: the four base digests are multi-platform indexes with `linux/arm64` (measured with `imagetools inspect`). See the status file for the emulated build.
* Not run: a public name and a real renewal; a host firewall; the `pair` profile on the host's network; rootless podman with the override.

Gate: `scripts/gate.sh` **OK** on the branch's tree. It skipped what this container lacks: nginx (`--local`), numpy, pydicom, the ingest build, the fetched stacks, Mesa, and the decoders' rebuild (docker was hidden for that run because the rebuild pulls from docker.io, which this sandbox cannot reach; the committed builds were checked against their manifests). `client/view/clock.test.mjs` flaked twice (a 10 ms wait for a 7 ms-late tick) while the emulated ARM64 build loaded all four cores. With those processes paused it passed, and alone it passed 6/6. `deploy/check_equivalence.sh` against the built web image: equivalent on 19 paths, 27 hidden.

## For the owner, in plain words

Your box now has one page of commands to follow, top to bottom: build, put the certificate and the series in two folders, open UDP and TCP 4433, start. The transport runs on the host's own network as you decided, so nothing sits between the phone and the server. One certificate, the one your browser already trusts for the page, now also serves the video sessions. That is what lets the WebSocket fallback work, and it means the certificate must carry the same name the transport URL uses. Two things tripped the run and are fixed: the web image could not build on an ARM machine, and the page check could not open one series of several. One finding matters for testing: Chrome will not open a WebTransport session to a certificate from a home-made authority, even one it trusts for the page, unless you start it with `--webtransport-developer-mode`. A real certificate (for example Let's Encrypt) does not have this problem.

## Review (DEPLOY-STEPS-REVIEW, 2026-12-03)

A session that wrote none of it followed the page literally from an empty folder: a fresh clone at `71bae83db`, `build`, then
every line of §From an empty host as written, then §The checks from outside, a renewal, an update and a roll back.

**Verdict: no blocker open.** One blocker found and fixed in place (`8d151ca60`), three minors fixed with it.

* **B1, fixed.** The page exported its variables in the shell, but the update and roll-back lines run `$D up -d`, which in
  any later shell (the next login) recreates both containers with the defaults: the server bound to 127.0.0.1, the smoke
  series, no certificate (measured: `config` and `up -d --dry-run` with an empty environment: `--bind 127.0.0.1`,
  `SERIES: us_cine_smoke`, both containers *Recreate*). Now the variables go into `deploy/.env`, which compose reads from
  the compose file's folder for every command; `.gitignore` keeps it out of the repository. Measured after the fix, from an
  empty environment: update (`build`, `up -d`) and roll back keep `bind=192.0.2.2`, the list, 7/7 exact over UDP and 3/3
  over the WebSocket.
* **M1, fixed.** `DOMAIN`'s "A/AAAA record": the server binds `ADDR` alone (`compose.host.yml`'s `--bind`) and 443 is
  published on that one address, so an AAAA record would send IPv6 browsers to nothing (*derived*; no IPv6 here).
* **M2, fixed.** 8765 "may stay closed": it is published like 443, so the firewall does not close it (the page's own quote
  of docker's documentation); it answered `200` on `http://192.0.2.2:8765/` (measured). It serves the same public page over
  plain HTTP; said, not changed.
* **M3, fixed.** `PUBLISH_ADDR`'s row now says it is the servers' bind address under `compose.host.yml`.
* **Minors left, outside this diff:** no `Strict-Transport-Security` or `X-Content-Type-Options` header; the page assumes the
  certificate exists (the owner's, by the brief); `ufw allow` does nothing until ufw is enabled, and enabling it without
  allowing SSH first locks one out; `--profile pair` on the host network also needs 4434 opened; §Open's "studies by name:
  one server serves one series" predates `EVERY_SERIES`.

**Followed as written (measured).** Page `HTTP/2 200` with COEP, `server: nginx`; list `["grey3", "grey7"]`; transport
`"wt_url": "https://demo.test:4433/id/6772657933", "cert_sha256": ""`; WebSocket `101`; `check.mjs --url`: 3/3 and 7/7
exact over UDP, 7/7 over `?client=ws`. Renewal (a new leaf, `restart server web`): the new serial on 443 and 4433.
**The QUIC refusal reproduced**: with a test authority, Chromium refused the QUIC handshake even with
`--ignore-certificate-errors-spki-list` (server: `error 46 … certificate unknown`; page: `Opening handshake failed`), and
passed with `--webtransport-developer-mode`. The WebSocket needed no such flag.

**Security of what it exposes (measured).** 21 paths probed on 443, plain and encoded traversal, `/tls/`, `/supplied/`,
`/studies/`, `.sbnd`, directories: only the page, its modules, the metadata, the transport files and the list answer
(the rest 404, an encoded `..` 400). The web image's `/srv/wt-pacs` holds the runtime modules alone (no tests, maps or
scripts). Headers: COOP, COEP, CORP, a CSP whose `connect-src` is the page and `https:`/`wss:` of `DOMAIN:4433`,
`frame-ancestors 'none'`, no server version. Listening: TCP 443, 8765, 4433; UDP 4433. The key is `0600`, owned by the
server's user; nginx's master reads it as root. Mutants: removing either new line of `server_start_test.sh`'s checks fails it.

**Fixtures and limits.** Two series of `client/contract/frames/grey-16.j2c` repeated (3 and 7 frames, 115 196 and 268 648 B,
digests from `grey-16.xxh3`): the path, not speed; no DBT, no clip. One x86-64 cloud container (4 cores, docker 29.9.3
started by hand, cgroup v1), `REGISTRY=mirror.gcr.io/library`, the proxy's CA as `BUILD_CA`, `MEMLOCK=8388608
NOFILE=20000` (the sandbox's limits), `demo.test` → 192.0.2.2 in `/etc/hosts`, the test authority given to Chromium by
SPKI flag, not installed. Not run: a public name and authority, ufw, IPv6, ARM64, rootless podman, `--profile pair`.

**Gate on the merged tree** (`dee246400`: `8d151ca60` into `claude/eval-release` `759e4a11a`, `--no-ff`): `scripts/gate.sh
--quick` **GATE OK in 590 s** (skips by name: the ingest build, numpy/pydicom, Mesa, nginx for `--local`, the fetched
stacks); the three absence checks OK; `deploy/check_equivalence.sh` against the web image built from the fresh clone:
equivalent on 19 paths, 27 hidden. The decoders' rebuild was not run (docker.io's pulls; this PR touches no decoder).
`client/view/clock.test.mjs` failed once in the first run (a 10.1 ms wait for a tick 7 ms late, as DEPLOY-STEPS saw), then
passed 6/6 alone and in the second, full run. The aarch64 binaryen tarball GitHub serves today has the pinned checksum
(still trust on first use). Merged by DEPLOY-STEPS-REVIEW under §Standing rules, before RELEASE-REVIEW's claim.
