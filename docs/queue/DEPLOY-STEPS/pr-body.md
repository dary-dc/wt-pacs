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
