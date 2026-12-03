state: done
started: 2026-12-03 04:26 UTC
heartbeat: 2026-12-03 05:03 UTC
by: BF8nV3bH
outputs: claude/deploy-steps at 71bae83db (from claude/eval-release 759e4a11a); no PR opened: this session was refused it (the GitHub MCP is retired, `gh api` POST pulls denied); its body is docs/queue/DEPLOY-STEPS/pr-body.md, a draft into claude/eval-release
## Resume
Done. Left for whoever can: open the draft PR claude/deploy-steps -> claude/eval-release with docs/queue/DEPLOY-STEPS/pr-body.md
as its body; then DEPLOY-STEPS-REVIEW is due.
## Result
* `deploy/README.md` §From an empty host to the internet: one screen of commands (variables DOMAIN, ADDR, TLS, STUDIES,
  FIRST; build, certificate, series, firewall, start, logs, stop, update, roll back), §Why each step, §The checks from
  outside (six commands with expected answers), §What goes wrong, the run.
* Fixes, each with its test or mutant: `compose.host.yml` (host network, `--bind`, exact on 4434, `--websocket`);
  `compose.yml` mounts TLS_DIR at /supplied for both servers (behaviour change: the cert must name WT_URL's host);
  `server_start_test.sh` checks both; `client/transport/wasm/build.sh` binaryen per architecture (ARM64 could not build the
  web image); `client/viewer/check.mjs` keeps a URL's own query and knows `--client ws`.
* Run here, measured: x86-64 cloud container, docker 29.9.3, test authority, demo.test -> 192.0.2.2; fixtures two grey
  16-bit HTJ2K series of 3 and 7 frames (path only, no speed, no DBT or clips). All six outside checks pass; renewal by
  `restart server web` serves the new serial on 443 and 4433; rollback by image tags works.
* Found: Chromium refuses a test authority on QUIC (ERR_QUIC_CERT_ROOT_NOT_KNOWN, chromium/src dc012de0) and accepts it
  on TCP; `--webtransport-developer-mode` lifts it. A public authority's certificate needs nothing (derived).
* Not run: a public name and real renewal, a host firewall, the pair profile on the host network, rootless podman, the
  ARM64 build to its end. Gate OK (skips named in the PR body; the docker.io rebuild skipped; clock test flaky under load).
* For the owner: the box has one page to follow top to bottom. The transport is on the host's network as you decided.
  The page's certificate now also serves the sessions, which is what makes the WebSocket fallback work, so it must carry
  the transport URL's name. Chrome will not open WebTransport to a home-made authority without a flag; a real one is fine.
