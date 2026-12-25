# Deployment inventory: empty host to page, and a second deploy

Read at `claude/deploy-from-zero` = `claude/release-v0` `d38be878b`, 2026-12-23. Read-only. Host names, addresses,
domains and the registry account are written `<host>`, `<addr>`, `<domain>`, `<registry>`.
Line counts are `wc -l` of the file (tests excluded from the tables; `*_test.*` files listed apart at the end).

## 1. Every piece

### 1a. Processes and containers (what runs on the host)

| piece | for (one line) | breaks without it | lines | evidence |
| --- | --- | --- | --- | --- |
| container `server` (image `wt-pacs-server`) | the transport: WebTransport over QUIC, plus the WebSocket fallback | no frames at all; web also never starts (depends_on healthy) | compose.yml 92 | compose.yml:5-35; compose.host.yml:5-12 |
| process `timeout $RESTART_AFTER series-server ...` (PID 1 is `timeout`) | restarts the server before a self-minted cert ages out; `RESTART_AFTER=0` with a supplied cert | a minted cert would pass the 14-day hash-pin limit | server-start.sh 36 | server-start.sh:12 `hash="" RESTART_AFTER=0`, :35 `exec timeout "$RESTART_AFTER" series-server` |
| process `series-server` (Rust) | serves frames; reads its cert once at start | everything | server/src/main.rs 181 (about 50 non-test), ServeConfig server/src/transport/server.rs:36-71 | |
| process `series-probe` (healthcheck, every 2 s) | a QUIC handshake to the server's own address on ALPN `wt-pacs-probe` | `web` would start with no health gate; `up --wait` has nothing to wait for | server/src/bin/series-probe.rs 115 | compose.yml:31-35; compose.host.yml:11-12; README.md:816-821 |
| container `exact` (same image, `profiles: [pair]`) | a second server, on 4434, for an optimal-quality series' exact series | nothing in the product deploy (never started there, see 4a) | in compose.yml | compose.yml:36-59, :40 `profiles: [pair]` |
| container `web` (image `wt-pacs-web`, nginx 1.29-alpine) | serves the page, modules, WASM, metadata, transport file; TLS on 443; visit reports | no page | compose.yml | compose.yml:60-85 |
| process `entrypoint.sh` -> `nginx -g 'daemon off;'` | envsubst of the template, TLS switch, then nginx | no config written | nginx/entrypoint.sh 36 | entrypoint.sh:35-36 |
| docker daemon + compose plugin | runs the above; `restart: unless-stopped` | everything | (host package) | host-setup.sh:10 `refused: docker and its compose plugin first` |
| certbot (host package) + its own timer | issues and renews the public certificate | the page and QUIC refuse after expiry | (host package; its timer is the package's, not the repo's) | README.md:9-10, :21 |
| `deploy/agent.py` under systemd `wt-pacs-deploy` | deploys a commit pushed to a requests branch | nothing today: not installed (4b) | agent.py 137 + lab/host/runner.py 273 + unit 15 | agent.py:14-15; wt-pacs-deploy.service:8-10 |

### 1b. Images

| image | for | breaks without | built by | evidence |
| --- | --- | --- | --- | --- |
| `<registry>/wt-pacs-server:<commit>` (manifest list amd64+arm64) | prod server, pulled by deploy.sh | deploy.sh exits 3 | image.yml:43, :48-55, manifest :65-86 | deploy.sh:5-6, :62-63 |
| `<registry>/wt-pacs-web:<commit>` | prod web | same | same | same |
| `<registry>/...:<commit>-dev`, `wt-pacs-server:<commit>-stats` | lab images (dev features, lab modules) | the lab host's `stats` runs; nothing in the product deploy | image.yml:57-61, :84-86 | image.yml:56, :63-64 |
| local tags `wt-pacs-server`, `wt-pacs-web` (and `:previous`) | what compose runs (`--no-build`); `:previous` for roll back | compose would try to build | deploy.sh:70, :74, :79 | |
| bases, pinned by digest: `rust:1.97-bookworm`, `debian:bookworm-slim`, `node:22.22.0-bookworm-slim`, `nginx:1.29-alpine` | build and runtime layers | builds | Containerfile:10, :48, :63, :76, :91 | README.md:531-533 |

Containerfile stages (103 lines): `workspace` (:10-35), `build` (:37-45), `server` (:48-59), `wasm` (:63-73), `bundles` (:76-88),
`web` (:91-103). `Containerfile.prebuilt` (15) and `build-arm64.sh` (41): nothing in CI or the deploy uses either
(docs/paths-inventory.md D1, D2).

### 1c. Ports

| port | proto | owner | for | breaks without | evidence |
| --- | --- | --- | --- | --- | --- |
| 4433 | UDP | server (host network, binds `PUBLISH_ADDR`) | WebTransport over QUIC (`h3`); nginx cannot front it | no frames for anyone whose UDP passes | Containerfile:2-3; compose.host.yml:6-8; server.rs:37 default 4433 |
| 4433 | TCP | server, `--websocket` | WebSocket fallback, TLS, same cert; deploy.sh checks it at `https://<domain>:4433/` | `?client=ws` fails (networks dropping UDP) | compose.host.yml:8, :10 `WS_URL: ""`; server.rs:60-62; deploy.sh:37-39 |
| 4434 | UDP+TCP | exact (pair profile) | the exact series' server | nothing in the product deploy | compose.yml:55-57; compose.host.yml:16 |
| 443 (`TLS_PORT`) | TCP | web, published | page over TLS + HTTP/2, HSTS | no page | compose.yml:79; entrypoint.sh:19 |
| 8765 | TCP | web, published | plain HTTP page when no cert; with a cert it listens on 127.0.0.1 inside the container only (healthcheck, visit-report hop) | healthcheck and visit-report hop | compose.yml:78; entrypoint.sh:15-19; README.md:78-80 |
| 80 | TCP | certbot's standalone listener (not a container) | ACME challenge at issue/renewal | renewal fails | host-setup.sh:16-17; README.md:96 |

### 1d. Files installed on the host (outside the images)

| file | for | breaks without | written by | evidence |
| --- | --- | --- | --- | --- |
| the clone (`git clone --filter=blob:none`) | compose files, seccomp profile, scripts, `.env`; deploy.sh checks it out per commit | nothing to run | operator | README.md:18, :54-56 |
| `deploy/.env` (`DOMAIN, PUBLISH_ADDR, WT_URL, TLS_DIR, STUDIES, SERIES, EVERY_SERIES=1`) | compose variables | deploy.sh refuses (exit 2) | host-setup.sh:55-62 | deploy.sh:48 |
| `/etc/wt-pacs/tls/{cert,key}.pem` (`TLS_DIR`) | one cert for page and sessions; key 0600 owned by uid 10001 | page on plain 8765, server pins a 10-day self-signed hash; no WebSocket possible | host-setup.sh:44-46, renew.sh:19-23 | README.md:100-104 |
| `/srv/wt-pacs/studies/` (`STUDIES`) | `<id>.sbnd` + `<id>.metadata.json`, mounted ro in both containers | only the 151-byte smoke series, frames do not decode | host-setup.sh:13; operator's rsync | README.md:22, :321-323 |
| `/etc/letsencrypt/live/<domain>/` | certbot's pair | host-setup copies nothing | certbot | host-setup.sh:42-50 |
| `/etc/letsencrypt/renewal-hooks/deploy/wt-pacs` -> `deploy/renew.sh` | the renewed pair copied in, servers restarted, nginx reloaded | the old cert served until expiry | host-setup.sh:51-52 | README.md:105-125 |
| firewall: ufw rules or `/etc/iptables/rules.v4` lines (TCP 80,443,4433; UDP 4433) | host-network server is not published so the host firewall governs it | UDP/TCP 4433 closed | host-setup.sh:17-40 | README.md:89-96 |
| `deploy/seccomp-uring.json` (883, generated by seccomp-uring.sh 18) | Docker default profile + 3 io_uring syscalls | io_uring on tile misses lost; correct but slower (+106..+138 % CPU per miss, README.md:690) | compose.yml:10 | seccomp-uring.sh:2-3 |
| `deploy/wtpacs_io_uring.te` (10) | SELinux module for io_uring | nothing: not shipped, "untried" | not installed by any deploy step | README.md:876; paths-inventory D10 |
| `deploy/no-tls/.keep` (0) | empty default `TLS_DIR` so the mount exists | compose mount of `./no-tls` | repo | compose.yml:25 `${TLS_DIR:-./no-tls}` |
| docker volumes `transport`, `exact-transport`, `visit-reports` | transport file server -> web; exact's; visit log outliving web | web cannot serve `/wt/...`; reports lost on recreate | compose.yml:87-90 | |
| agent only (not installed): user `deployrun`, `/var/lib/wt-pacs-deploy/{agent,results}`, `/etc/wt-pacs-deploy/env`, `/etc/systemd/system/wt-pacs-deploy.service` | the agent | n/a | README.md:166-175 | |

### 1e. Scripts and config in the deploy path

| file | lines | for | breaks without | evidence |
| --- | --- | --- | --- | --- |
| deploy/host-setup.sh | 63 | once: folders, firewall, cert copy, renewal hook, `.env` | operator does each by hand | host-setup.sh:2-3 |
| deploy/deploy.sh | 90 | pull images by commit, keep `:previous`, checkout, `up --wait --no-build`, 5 curl checks, roll back | manual compose + checks | deploy.sh:1-3 |
| deploy/renew.sh | 27 | certbot deploy hook | cert expires in service | renew.sh:1-2 |
| deploy/server-start.sh (in server image) | 36 | mint or use cert, write transport file, exec server | server does not start | Containerfile:54, :59 |
| scripts/series-root.sh (in server image) | 30 | `EVERY_SERIES`: server root + per-series metadata/transport files + index.json | list page and `?series=` | server-start.sh:24 |
| deploy/web-files.sh (build time) | 34 | the page files copied into the web image | web image empty | Containerfile:85-88 |
| deploy/push-image.sh (CI) | 10 | push with retries 10/30/60 s | `unknown blob` fails the run (8 of 53 runs) | README.md:452-458 |
| deploy/compose.yml | 92 | both services, volumes, limits, healthchecks | | |
| deploy/compose.host.yml | 21 | server(s) on the host network; empties `WS_URL`, `WS_UPSTREAM` | (production uses it; README.md:73-75) | deploy.sh:7 |
| deploy/Containerfile | 103 | both images | | |
| deploy/Containerfile.dockerignore / .containerignore | 31 / 31 | keep docs, lab (but listed exceptions), fixtures out of the context | larger context, cache busts | |
| deploy/nginx/wt-pacs.conf.template | 113 | nginx site | | |
| deploy/nginx/entrypoint.sh | 36 | envsubst, TLS switch, visit-report and WebSocket blocks | | |
| deploy/nginx/visit-report.conf | 20 | the visit-report receiver | reports not kept; telemetry offered nowhere | entrypoint.sh:22-26 |
| deploy/nginx/websocket.conf | 14 | `/id/` WebSocket tunnel to `WS_UPSTREAM` | nothing in the product deploy: host mode sets `WS_UPSTREAM: ""` (compose.host.yml:20-21) | used by the gate (gate.yml:194-202) and lab `published` |
| .github/workflows/image.yml | 102 | builds + pushes prod and dev, amd64 + arm64, manifest lists, arm64 server tests | deploy.sh has nothing to pull | |
| client/decode/wasm/fetch_xxh3.sh (CI step before build) | 18 | fetches the frame check's XXH3 wasm by checksum | build input missing | image.yml:42 |
| deploy/seccomp-uring.sh | 18 | regenerates/checks the profile | not run at deploy | |
| deploy/check_equivalence.sh | 184 | gate: nginx image vs dev-server.py | gate only | gate.yml:153 |
| deploy/server_notices.py | 101 | gate: THIRD_PARTY_NOTICES current | gate only | gate.sh:107-108 |
| deploy/README.md | 885 | the procedure, reasons, evidence | | |
| deploy/agent.py + wt-pacs-deploy.service | 137 + 15 | session-triggered deploys | not in use (4b) | |
| lab/host/deploy.sh | 44 | the lab host's own deploy, with modes host/published/pair/stats | lab only | README.md:97-99 |

Tests (not counted above): deploy_test.sh 143, host-setup_test.sh 79, agent_test.py 204, server_start_test.sh 78,
renew_test.sh 61, push-image_test.sh 33, web-files_test.sh 40, entrypoint_test.sh 25, visit_kept_test.py 39.

Sum of the product deploy path (host-setup 63, deploy 90, renew 27, server-start 36, series-root 30, web-files 34,
push-image 10, compose 92+21, Containerfile 103, ignore 31, nginx 113+36+20+14, image.yml 102, fetch_xxh3 18) = 840 lines
in 17 files; with seccomp-uring.sh 18, 858 lines in 18 files. seccomp-uring.json 883 is generated by that script, and
README 885.

### 1f. Secrets and credentials

| secret | for | where | evidence |
| --- | --- | --- | --- |
| TLS private key `key.pem` | page (443) and sessions (UDP/TCP 4433) | `TLS_DIR`, 0600, uid 10001 | host-setup.sh:45-46 |
| certbot account (Let's Encrypt) | issuance/renewal | certbot's own | README.md:21 |
| `GITHUB_TOKEN` with `packages: write` | push to the registry | image.yml:28-30, :50-52, :73-76 | |
| registry pull credential | none needed: the packages pull anonymously (an anonymous token fetched both manifests, 2026-12-23) | | measured here |
| `BUILD_CA` (optional) | a TLS-inspecting proxy's CA at build | build secret, `/dev/null` by default | compose.yml:91-92; Containerfile:40-43 |
| SSH/console access to the host | running deploy.sh | operator's | README.md:12 "as root" |
| agent's write deploy key (not installed) | push results | `deployrun`'s | README.md:160-161 |

### 1g. Manual operator steps (outside the scripts)

DNS A record (no AAAA); the provider's network rules (TCP 80, 443, 4433; UDP 4433); install docker+compose, certbot, git;
clone; run host-setup.sh; run certbot; run host-setup.sh again; rsync the studies in; run deploy.sh per deploy; the browser
checks from another machine (Node 22 + Playwright) to close a first deploy; reading and emptying `visits.log` by hand
(README.md:863-869, "Nothing removes a line"); restarting an unhealthy server by hand (README.md:832-842, "nothing, today").
Evidence: README.md:9-25, :44-47, :184-196.

## 2. Ordered steps

### First deploy (empty host to page)

| # | step | manual? | evidence |
| --- | --- | --- | --- |
| 0 | a Linux host (x86-64 or ARM64) with a public address | manual | README.md:9 |
| 1 | DNS A record for `<domain>`; no AAAA | manual, off-host | README.md:10-11 |
| 2 | provider's network rules: TCP 80, 443, 4433 and UDP 4433 in | manual, off-host | README.md:11 |
| 3 | install docker + compose plugin, certbot, git | manual | README.md:9-10 |
| 4 | `git clone --filter=blob:none ...` (77 MB of objects, 15.2 s, one cloud container) | manual | README.md:18, :54-56 |
| 5 | `deploy/host-setup.sh <domain> <addr> <first series>`: folders, firewall, renewal hook, `.env` | manual run, scripted | README.md:20 |
| 6 | `certbot certonly --standalone -d <domain>` (needs TCP 80) | manual | README.md:21 |
| 7 | `deploy/host-setup.sh ...` again: copies the pair into `TLS_DIR` | manual run, scripted | README.md:21 |
| 8 | `rsync` the series (coded elsewhere by the ingest) into `/srv/wt-pacs/studies`, `chmod -R a+rX` | manual | README.md:22 |
| 9 | (precondition) CI's image.yml has built `<commit>`: only on push to `claude/release-v0` | automatic, about 5.6 min | image.yml:6-9 |
| 10 | `deploy/deploy.sh <commit>` | manual run | README.md:24 |
| 10a | refuse non-40-hex / commit not on release-v0 or main; `git fetch` | scripted | deploy.sh:46-54 |
| 10b | hand over to the commit's own deploy.sh if newer | scripted | deploy.sh:56-60 |
| 10c | `docker pull` both images at `<commit>` (exit 3 if not built) | scripted | deploy.sh:61-65 |
| 10d | checkout the clone at `<commit>`; tag `:previous` (none on a first deploy); tag the pulled images local | scripted | deploy.sh:66-74 |
| 10e | `docker compose -f compose.yml -f compose.host.yml up -d --wait --no-build`: server starts, mints or uses cert, writes transport file, probe healthy, then web | scripted | deploy.sh:17-20 |
| 10f | 5 checks: page (HTTP/2 200, COEP, HSTS), no plain-HTTP copy on 8765, `/series/index.json`, a series' transport file, WebSocket 101 on :4433 | scripted | deploy.sh:25-41 |
| 11 | the browser checks from another machine (`check.mjs` over UDP and over WS) | manual | README.md:44-47 "still close a first deploy", :195-196 |

Count: 11 numbered steps, 9 of them manual (0-8 except the scripted parts inside 5 and 7, plus 10 and 11); 1 automatic in CI.

### Second deploy (a new version)

| # | step | manual? | evidence |
| --- | --- | --- | --- |
| 1 | the change merged into `claude/release-v0` (owner's review; `main` only fast-forwarded to an imaged commit) | manual | docs/lines/release.md:80-82 |
| 2 | image.yml builds and pushes, amd64 + arm64, then manifest lists | automatic, ~5.6 min | image.yml |
| 2a | if a push fails (`unknown blob`), re-run the workflow | manual | README.md:452-458 |
| 3 | on the host, `deploy/deploy.sh <commit>` (10a-10f above; `:previous` kept; on failure the previous images and checkout are put back and checked) | manual run | deploy.sh:66-86 |
| 4 | optional: browser checks | manual | |
| 5 | new series: rsync again (and `SERIES` in `.env` if the preloaded one changes) | manual, only when studies change | README.md:22 |

Count: one manual command on the host per deploy (plus the merge). Renewal needs no step (certbot timer + hook).
The agent would replace step 3 with a pushed request file, but is not installed (4b).

## 3. Time and bytes

### CI image build/push (image.yml), measured from the Actions API, 2026-12-23

* Wall time, 20 most recent green first-attempt runs on `claude/release-v0` (2026-12-16 to 12-23): **290-401 s, mean 337 s**
  (about 5.6 min). Runs: 51222214239 362 s, 51208511738 319 s, 50850980886 321 s, 50832976785 384 s, 50519704869 343 s,
  50361689470 290 s, ...
* Per step, 6 runs x 2 platforms (prod build / prod push / dev build / dev push), seconds:
  prod build 132-227, prod push 15-70, dev build 35-55, dev push 9-33. `manifest` job 12-31 s; `server-tests-arm64`
  68-92 s, in parallel. The dev images (lab) add about 45-90 s per platform job.
* Failures: README.md:452-453, "of `image.yml`'s 53 runs from 2026-12-16 02:55 to 12-22 17:19 UTC, 8 ended failed, every
  one at a push". The API list shows 3 consecutive failures 12-22 15:23-17:19, then 2 greens on 12-23 (with the retry).
* The gate's `deploy` job (a test, not a deploy): 326-390 s in 7 recent green runs.

### On the host

* deploy.sh's run time: **not measured** (no doc or log states it).
* Clone: 77 MB of git objects, 15.2 s (README.md:54-56, one cloud container, 2026-12-18).
* Cold local build: 114 s; a rebuild after a doc edit 1 s (README.md:630-631, 2026-10-09).

### Image sizes

* Docs: "`wt-pacs-server` is 132 MB and `wt-pacs-web` 95.8 MB (33.6 and 26.7 MB of content)" (README.md:630, 2026-10-09);
  web 94.4 MB after the web image was slimmed (README.md:633-634, 2026-10-14). Uncompressed, local.
* Registry, compressed (what a pull transfers), measured here from the manifests of `d38be878b`:
  server 36.3 MB amd64 / 35.9 MB arm64 (8 layers); web 26.6 MB / 26.4 MB (15 layers). **First pull about 63 MB.**
* Second deploy, layers new against the previous commit's image (`2e57ee97a`, and the same against `aa8e4958e`), amd64:
  server 7.1 MB in 7 layers, web 0.57 MB in 7 layers: **about 7.7 MB pulled**. The same 7 layers differ against both
  older commits, so CI's cache-less builds appear to produce new layer digests every run. Measured once; not timed.

## 4. Specific answers

### (a) The `exact` server profile

What it is: a second `series-server` service, `exact`, under compose profile `pair`, serving "SERIES' exact series, when
SERIES is an optimal-quality series" on 4434 (compose.yml:36-40; README.md:331-339). Web's side: `EXACT_SERIES`,
`EXACT_WT_URL`, the `exact-transport` volume (compose.yml:67-68, :74), the template's exact locations
(wt-pacs.conf.template:88-96), entrypoint validation (entrypoint.sh:8-14). Client: `client/viewer/pair.js:15`
`const id = meta.exactSeries;`.

Used in the product deploy path: **no.** deploy.sh:7 `compose=(docker compose -f deploy/compose.yml -f deploy/compose.host.yml)`
has no `--profile pair`, and host-setup.sh writes no `EXACT_SERIES` (host-setup.sh:55-58). host-setup writes
`EVERY_SERIES=1`, and README.md:350-351 says "An AV1 view's exact and level series are served by the same server, so
neither `--profile pair` nor `EXACT_SERIES` is needed". Users: lab/host/deploy.sh:38 `compose+=(--profile pair)`, lab/page-open,
check_equivalence.sh:98, :108. docs/paths-inventory.md D8: "`pair`: lab". Yet the web container always mounts
`exact-transport` (compose.yml:74) and the template always carries the exact locations (matching nothing when empty).

### (b) The deploy agent

agent.py polls `origin/deploy-host/requests` every 60 s and runs `deploy/deploy.sh` for each request, pushing results to
`deploy-host/results` (agent.py:17-18, :51-63, :128-133); it imports the lab runner: agent.py:14-15
`sys.path.insert(0, ... / "lab" / "host")` / `from runner import ...`. Started by systemd only (service:10
`ExecStart=/usr/bin/python3 /var/lib/wt-pacs-deploy/agent/deploy/agent.py`).

In use: **no.**
* Nothing in `.github/workflows/` or any script names it (grep: only README and agent_test.py).
* Neither `deploy-host/requests` nor `deploy-host/results` exists among the repo's 899 branches (gh api, 2026-12-23).
* README.md:180 "not yet installed or run on a real host"; README.md:878 (Open) "the deploy agent on a real host";
  docs/lines/release.md:89-90 "the deploy agent is not installed".

### (c) COOP / COEP / CORP

nginx: wt-pacs.conf.template:45-49, "The page needs SharedArrayBuffer and a 5 us performance.now(); losing these degrades
the client silently rather than failing, so `always`." deploy.sh:28 checks COEP. dev-server.py:126-128 sends the same.

What needs them in the client:
* A hard gate: client/transport/consumer.js:245-246 `if (!globalThis.crossOriginIsolated && opts.decode !== false) { throw
  new Error("the cine's clock waits on a SharedArrayBuffer: serve the page cross-origin isolated");` (docs/CLIENTS.md:449).
  So without the headers the product page fails to connect (the template's comment "degrades silently" and README.md:558-559
  "degrades the client silently rather than failing, since the downloader refuses to start" disagree with each other on
  wording; the code throws).
* Actual SharedArrayBuffer uses: client/view/clock.js:73-79, the `wait` tick source (`Atomics.wait`); but the product's
  cine uses `source = "timeout"` (client/view/view.js:162, view-worker.js:103 "the product's on this worker's timer, a
  lab's on another"). client/decode/frame-buffer.js:1-6 shares frames only under the lab key `pixels: "shared"`
  (consumer.js:41 in `LAB_KEYS`).
* WASM decoder threads: none. No `pthread` in client/decode/wasm/build/ (grep empty); docs/decode/README.md:2841 "libjxl
  single-threaded ... (threads possible: the page is already cross-origin isolated)".
* Telemetry records `crossOriginIsolated` (client/telemetry/tap.ts:57-60); performance.now() resolution is the other
  stated reason (template :45).
So on the default product path the requirement is the guard at consumer.js:245 (and the fine timer); the SAB code paths
that use it are lab-selected. Not verified beyond reading.

### (d) Lab parts inside the images or compose

* Containerfile:27-32 copies `lab/cc-classify`, `lab/noise-ingest` and `lab/disk-access-bench/src/frame_cache.rs` into
  the `workspace`/`build` stages (workspace members cargo must resolve; Cargo.toml:18, :20). Prod's binary compiles none:
  `lab-classify`, `lab-frame-cache` are off by default (server/Cargo.toml:20-28), `lab_frame_cache` is
  `#[cfg(feature = "lab-frame-cache")]` (server/src/media/mod.rs:3-4), and scripts/check_lab_absent.sh:15-21 checks the
  `.d` file. Not in the final `server` stage.
* Containerfile:83-84 copies `lab/viewer` and `lab/frame-clock` into the `bundles` stage; web-files.sh:28 copies seven lab
  modules into `/web` only for `WEB_SET=dev`. image.yml:45-47 checks the prod web image has no `lab/` or `check*.js`.
* The ignore files let these through: Containerfile.dockerignore:9-21.
* nginx `location /lab/` (template:79) is served only by the dev image (404 in prod).
* CI builds and pushes the dev (lab) images on every run: image.yml:57-61, and `-stats` at :86.
* Host side, not an image: agent.py imports `lab/host/runner.py` (agent.py:14-15); `lab/host/compose.stats.yml` is used
  by lab/host/deploy.sh:36 only.
* Policy: docs/lines/release.md:33-34 "nothing from `lab/` enters the deploy image or the default build".

## 5. nginx vs the Rust server

### What nginx does (and the Rust server does not)

| function | evidence |
| --- | --- |
| static files: the page, modules, decoders, WASM client, from `/srv/wt-pacs` | template:40, :77 |
| routing: `/` to index.html or list.html (`?series`, or `index.json` present); 404 for everything else | template:72-76, :112 |
| metadata and transport files by alias (`/series/metadata`, `/wt/dev-transport.json`, `/series/<id>/metadata`, `/wt/<id>/...`, `/series/index.json`) from `/studies` and the shared `transport` volume | template:80-109 |
| TLS termination for the page on 443, HTTP/2 | entrypoint.sh:19 `listen 443 ssl; http2 on;` |
| HSTS on 443 only | template:28-31, :51 |
| COOP/COEP/CORP and a CSP on every response | template:47-53 |
| `Cache-Control: no-cache` on HTML and JSON (ETag/Last-Modified revalidation); modules keep heuristic caching | template:6-10, :50; README.md:560 |
| gzip (level 6, >= 1 KiB, JS/JSON/WASM/CSS/SVG) | template:63-68 |
| MIME fix: `.js`/`.mjs` as `text/javascript` | template:56-59 |
| visit-report receiver: size cap, rate limits, origin check, log to a volume | visit-report.conf:1-20; template:13-34 |
| WebSocket tunnel `/id/` to the server (published mode only; off in the production host mode) | websocket.conf; compose.host.yml:20-21 |
| `server_tokens off`, `charset utf-8`, `autoindex off` | template:41-43 |
| config templating at start (envsubst), `EXACT_SERIES` validation | entrypoint.sh |

Not done by nginx: no HTTP-to-HTTPS redirect (8765 is closed off-container when TLS is on: entrypoint.sh:17-18); no
HTTP/3 and no `Alt-Svc` (README.md:880 lists "HTTP/3 for the page" as Open, "nginx's QUIC listener"); `gzip_proxied`
unused (template:62).

### What the Rust server serves itself

* WebTransport over HTTP/3 on UDP `--port` (default 4433, server.rs:37), ALPN `h3` (`wt-pacs/1` only under `--raw-quic`,
  server.rs:63-65; README.md:279-280).
* The same envelopes over a WebSocket on TCP `--port`, TLS, with `--websocket` (server.rs:60-62; websocket.rs:1-3).
* Health: answers `series-probe`'s handshake on ALPN `wt-pacs-probe` (README.md:816-819).
* It does **not** serve the page, modules, metadata or transport file over HTTP: no static-file or HTTP response code
  in server/src (grep for `text/html`, `Content-Type`, `index.html`: none). The series' metadata and transport file are
  files nginx serves (written by server-start.sh:31-34 and series-root.sh into the shared volume). In development the
  page comes from `server/dev-server.py` (199 lines), not the Rust server (README.md:3-5).

Settings: CLI only, through clap (`ServeConfig`, server.rs:36-71): `--port` (4433), `--series` | `--root`, `--cert-pem`,
`--key-pem` (defaults under server/dev-cert), `--bind`, tuning and admission groups, `--websocket` (`--opening-ask` removed 2026-12-25),
`--raw-quic`, `--allow-origin`. Environment: `RUST_LOG` through `EnvFilter` (main.rs:15), `WTPACS_READ_PATH`
(server.rs:185); no `env =` on any flag. The container's environment (`SERIES`, `WT_URL`, `WS_URL`, `RESTART_AFTER`,
`CLIENT`, `EVERY_SERIES`) is read by server-start.sh:6, which turns it into flags and the transport file. The certificate
is read once at start (README.md:106), so renewal restarts the server (renew.sh:25-26).

## Points worth flagging

* compose.yml:1-2 says "the WebSocket through nginx on 443", but the production pair (compose.host.yml) empties
  `WS_UPSTREAM`, so websocket.conf is unused in production and the WebSocket goes straight to TCP 4433 (deploy.sh:37-39).
* The `exact` service, the `exact-transport` volume and the template's exact locations are carried by every deploy and used
  only by the lab.
* The visit log grows without bound (worst case about 283 MB a day, README.md:858-860); nothing rotates it.
* Nothing restarts an unhealthy server (README.md:832).
