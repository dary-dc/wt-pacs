# deploy

The product run unattended on one host: nginx serves the viewer, and the transport server runs beside it.
Development and production run the same static host shape (`server/dev-server.py` here, the web image
there), so the headers and the paths are tested in the thing that ships.

A host that already runs its own nginx and certificate, where nothing else may be disturbed, takes the server's image by
hand instead: [`BY-HAND.md`](BY-HAND.md).
A new machine with nothing on it, set up by hand with no clone and no compose, takes the two images by hand:
[`NEW-MACHINE.md`](NEW-MACHINE.md).

## From an empty host to the internet

A Linux host, x86-64 or ARM64, with a public address, a name (`DOMAIN`) pointing at it, docker with its compose plugin
(the distribution's packages or docker's own) and certbot. Outside the host, a reader's steps: the name's A record (no
AAAA: the server binds `ADDR` alone) and the provider's network rules, TCP 80 and 443 and UDP and TCP 4433 in (and UDP 443 with
`WT_PORT=443`, §The transport on UDP 443). The rest
is three commands, from the clone, as root:

```bash
DOMAIN=viewer.example.org            # its A record is this host's public address
ADDR=203.0.113.7                     # the address on this host's interface for it (`ip addr`); 0.0.0.0 for every one
FIRST=dbts_b1-q8-g8                  # a series' id: the one the page preloads
git clone --filter=blob:none https://github.com/dary-dc/wt-pacs && cd wt-pacs   # past commits' files fetched when asked

deploy/host-setup.sh "$DOMAIN" "$ADDR" "$FIRST"     # once: folders, firewall, deploy/.env, renewal hook (below)
certbot certonly --standalone -d "$DOMAIN" && deploy/host-setup.sh "$DOMAIN" "$ADDR" "$FIRST"   # the certificate, copied in
rsync -a <from>/ /srv/wt-pacs/studies/ && chmod -R a+rX /srv/wt-pacs/studies   # once, the series coded elsewhere (§Several series)

deploy/deploy.sh <commit>            # each deploy, and each roll back: a commit of claude/release-v0 or main
```

**`[WT_PORT=443] deploy/host-setup.sh <domain> <address> <first series> [tls dir] [studies dir]`**, safe to run again: refuses
without root or `docker compose`; makes `TLS_DIR` (`/etc/wt-pacs/tls`) and `STUDIES` (`/srv/wt-pacs/studies`); opens TCP
80 (the certificate's challenge), 443 and 4433 and UDP 4433 in the host's firewall, through ufw when it is active, else
in iptables live and in iptables-persistent's `/etc/iptables/rules.v4`, before the filter table's first rule, else not
at all, said; copies certbot's pair for `DOMAIN`, when there is one, as `cert.pem` and `key.pem` (the key `0600`, the
server's user's); links certbot's deploy hook to `deploy/renew.sh` (§Renewal); with `WT_PORT=443`, sends UDP 443 to the
server's 4433 (§The transport on UDP 443); and writes `deploy/.env`'s `DOMAIN`, `PUBLISH_ADDR`, `WT_PORT`, `WT_URL`, `TLS_DIR`, `STUDIES`, `SERIES` and `EVERY_SERIES=1`, keeping its other lines (§Run it's table).

**`deploy/deploy.sh <commit>`**, one line a step on stdout. It refuses (exit 2) a commit that is not 40 hex or not in
`origin/claude/release-v0` or `origin/main`, or a clone that cannot check it out; for a commit that is not an ancestor
of the clone's, it then hands over to that commit's own `deploy.sh`, once, so a newer commit is judged by its own checks
and an older one (a roll back) by the clone's newer ones; it pulls
`ghcr.io/dary-dc/wt-pacs-server` and `wt-pacs-web` at the commit, the host's platform of each (exit 3 when
`.github/workflows/image.yml` has not built it, nothing changed); keeps the running images as `:previous`; checks the
clone out at the commit; starts `compose.yml` with `compose.host.yml` (`up -d --wait --no-build`); and runs the checks of
§The checks from outside that need no browser against `DOMAIN` (the page, no plain-HTTP copy, the list, `SERIES`'
transport against `deploy/.env`'s `WT_URL`, the WebSocket; with the transport on 443, no `Alt-Svc` for `h3`). On a failed start or check it puts `:previous` and the clone's commit before back, starts and
checks them, and exits 1 naming the check that failed, and whether the images before passed theirs. Run on the host, its
checks reach the host's own public address: whether that crosses the provider's network rules depends on the provider (on
the one host tried, 2026-12-18, it did: 8765 timed out), so the browser checks, from another machine, still close a first
deploy. *Shown* by `deploy/deploy_test.sh` and `deploy/host-setup_test.sh`, with docker, git, curl, ufw and iptables
stubbed (the hand-over in a real `--filter=blob:none` clone), and by that host's first two deploys (the
second, 2026-12-18, through the hand-over, from a full clone); a roll back has not run on a real host.

A clone checked out at a commit whose `deploy.sh` has no hand-over yet (before `claude/deploy-own-script`) runs the new
commit's own once by hand, from the clone: `git fetch && bash -c "$(git show <commit>:deploy/deploy.sh)" deploy/deploy.sh <commit>`.

The clone without past commits' files (`--filter=blob:none`) holds 77 MB of git objects where a full clone holds 211 MB,
and took 15.2 s where the full took 13.2 s (three each, interleaved, from one cloud container, 2026-12-18, `main` at
`91c73b8b4`; the working tree is 263 MB in both). `deploy.sh`'s checkout and `git show` fetch what they need; a host's
network may time it otherwise.

A commit CI has not built (one on no release branch, or before the image workflow) is built on the host instead, and
rolled back by hand:

```bash
D="docker compose -f deploy/compose.yml -f deploy/compose.host.yml"
for t in server web; do docker tag wt-pacs-$t wt-pacs-$t:previous; done      # keep the running images
git fetch && git checkout <commit> && docker compose -f deploy/compose.yml build && $D up -d   # build both, start
for t in server web; do docker tag wt-pacs-$t:previous wt-pacs-$t; done && $D up -d          # roll back
$D logs -f server                    # the banner, each session; `web` for nginx
$D down                              # stop; `restart: unless-stopped` brings both back after a reboot otherwise
```

### Why each step

* **The host's network for the transport** (the owner's decision, 2026-12-01): `compose.host.yml` puts `server` on it, binding `PUBLISH_ADDR` itself, with the WebSocket on (`--websocket`), so no userspace hop sits on the
  data path ([`../docs/transport/network-mode.md`](../docs/transport/network-mode.md)). Without the override the ports
  are published as before. `web` is published either way: 443 for the page, and 8765, plain HTTP, which a phone cannot
  use (WebTransport needs a secure page) and which, published like 443, the firewall does not close (below).
* **8765 answers inside the container alone when 443 is served.** With a certificate in `TLS_DIR`, nginx listens on
  `127.0.0.1:8765` in its container, for the healthcheck, so a published 8765 reaches nothing
  and the page has no plain-HTTP copy. Without one, 8765 is the page, as on a laptop (§Run it, on one host).
* **HSTS on 443, one year, this name only.** `Strict-Transport-Security: max-age=31536000`, sent over TLS alone: "An HSTS
  Host MUST NOT include the STS header field in HTTP responses conveyed over non-secure transport" (RFC 6797 §7.2). The
  value is the RFC's own example, "the HSTS Policy is to remain in effect for one year … and the policy applies only to the
  domain of the HSTS Host issuing it" (§6.2): no `includeSubDomains`, since the domain's other names are not this host's.
  It binds every port of the name, "These steps ensure that the HSTS Policy applies to HTTP over any TCP port of an HSTS
  Host" (§8.3), so nothing on `DOMAIN` may be served over plain HTTP for that year, and a browser that saw it cannot be
  sent back to HTTP sooner. A host reached by its address is never noted: "the UA MUST NOT note this host as a Known HSTS
  Host" when the host "syntactically matches the IP-literal or IPv4address productions" (§8.1.1).
* **Open UDP 4433 and TCP 4433; 443 opens itself.** A published port goes around ufw, docker's documentation says:
  "When you publish a container's ports using Docker, traffic to and from that container gets diverted before it goes
  through the ufw firewall settings" (docs.docker.com, *Packet filtering and firewalls*, 2026-12-03). The host-network
  server is not published, so the firewall governs it. Nothing can stand in front of the transport: it is QUIC on UDP and
  nginx has no QUIC upstream (below), so the browser dials `DOMAIN:4433` itself. Docker also warns that it and ufw "use
  firewall rules in ways that make them incompatible with each other": a host can use plain iptables rules saved before
  Docker starts instead, as the lab host does (`docs/design/lab-host.md` §6). `deploy/host-setup.sh` opens both, with 443
  (harmless where it opens itself) and 80, which certbot's own listener needs, not a container's.
* **The lab host keeps `lab/host/deploy.sh`** apart from `deploy/deploy.sh`: its modes choose the compose files, the
  `-dev` tags and the path sampler per run, and a rollback there would let a measuring row time the commit before
  instead of failing; the pull-by-commit is the one shared step, three lines.
* **One certificate for the page and the sessions.** `TLS_DIR` is mounted into `web` and, at `/supplied`, into each
  server, which then pins no hash: the browser verifies the chain, as it must for a WebSocket. It must come from an
  authority the browser knows: Chromium refuses an unknown root on QUIC (`ERR_QUIC_CERT_ROOT_NOT_KNOWN`, below) where it
  accepts one on TCP. The development certificate (a 10-day self-signed one, pinned by hash, minted at each start when
  `TLS_DIR` holds none) is for a host without a name and its loopback: no WebSocket can use it.
* <a id="renewal"></a>**Renewal: one restart of the servers, nginx reloaded** (`deploy/renew.sh`, certbot's deploy hook, or
  `deploy/renew.sh <dir>` by hand with `fullchain.pem` and `privkey.pem` in it). The server reads its certificate once, at
  start, so the hook copies the pair into `TLS_DIR` whole, restarts each running server and reloads nginx. certbot runs it
  "once for each successfully issued certificate, including on subsequent renewals", with "the shell variable
  $RENEWED_LINEAGE" pointing "to the config live subdirectory … containing the new certificates and keys"
  (eff-certbot.readthedocs.io, *User Guide*, `--deploy-hook`, 2026-12-06); an executable in
  `/etc/letsencrypt/renewal-hooks/deploy` runs as one. That folder's hooks run for every certificate the host renews ("any
  executable files found in … /etc/letsencrypt/renewal-hooks/deploy … will be run as … deploy … hooks"), so the hook does
  nothing unless "$RENEWED_DOMAINS", "a space-delimited list of renewed certificate domains", names `WT_URL`'s host: another
  site's renewal leaves wt-pacs' pair alone. Binding the hook to one certificate instead (`certbot reconfigure
  --deploy-hook`) needs "Certbot v2.3.0 and newer", and Debian 12 ships 2.1.0 (packages.debian.org, `certbot (2.1.0-4)`,
  2026-12-06). The hook resolves its link, so the README's `ln -s` finds `deploy/.env`. With the deploy down or stopped, the
  pair is copied, nothing is started, and the reload fails in certbot's log; the next `up` reads the new pair. A step that
  fails (a copy, or the key's `chown` run by hand without root) stops the hook before either file moves, the old pair whole. A reload drops no page: "Old worker processes, receiving a command
  to shut down, stop accepting new connections and continue to service current requests until all such requests are
  serviced" (nginx.org, *Beginner's Guide*, 2026-12-06). The restart drops every session, and each open page re-dials:
  the new server answered TLS 108–128 ms after the stop began, and the page's next frame arrived exact on the new
  certificate, 10 of 10 ([run](#renewal-run)). That is one re-dial inside the downloader's budget (5 tries, 1 s apart), so a
  reload inside the server, new code for an event every 60 days or so, is not built. A supplied certificate has no timed
  restart (`RESTART_AFTER` is the development certificate's): renewal is the hook's alone, so a host without one serves
  its certificate until it expires.
* **ARM64**: the four base images are pinned by multi-platform digests that carry `linux/arm64`, and the WASM client's
  build fetches binaryen for the builder's architecture, so the same `build` runs there. *Shown* 2026-12-16 (image run
  49826930906 at `6df8db262`): `.github/workflows/image.yml` builds both images on GitHub's hosted `ubuntu-24.04-arm`
  runner beside `ubuntu-24.04`, natively, not under emulation (the earlier emulated build of the web image was started and
  not run to its end); the prod web image's lab-module check passed on both; `<commit>` and
  `<commit>-dev` each name one manifest list, `linux/amd64` and `linux/arm64` (`docker buildx imagetools inspect`), so
  a host pulls its own platform under the same tag; `cargo test -p series-server` passed on the ARM64 runner, 180 of 180.
  Not shown: the images run on an ARM64 host other than the runner. A server compiled off the host:
  §A server compiled outside the image.

## Deploying from a session

A cloud session deploys a commit to a host whose address and keys it never holds: it pushes a request, and the host's
agent, `deploy/agent.py`, runs `deploy/deploy.sh` for it and pushes back the output. The lab host's pull runner
([`../docs/design/lab-host.md`](../docs/design/lab-host.md) §2 to §4) narrowed to that one action; its scrubber, answering
and crash recovery are the runner's own code.

* **Asking.** Commit `requests/<id>.json` on the branch `deploy-host/requests` of wt-pacs, holding `{"commit": "<40 hex>"}`
  and nothing else; `<id>` is `YYYYMMDD-HHMM-<[a-z0-9-]+>`, unique (a file named otherwise is skipped, unanswered). A
  pushed request is the only trigger: no merge deploys by itself.
* **What runs.** The deploy clone's `deploy/deploy.sh`, as by hand, and only after the agent's `git fetch --prune`
  shows the commit in `origin/claude/release-v0` or `origin/main` (a commit merely present in the fork network vouches for
  nothing, lab-host.md §2): it hands a newer commit over to that commit's own and deploys an older one itself
  (§From an empty host to the internet), one rule for both. `deploy.sh` then pulls only the image
  workflow's images of that commit (exit 3 otherwise). `HOME` and `PATH` pass, nothing else; 30 minutes at most
  (`timeout --kill-after=30 1800`). One request at a time (`flock` on the agent's `lock`), oldest first, each answered once.
* **Answering.** `results/<id>/` on the orphan branch `deploy-host/results`, committed as `deploy-host
  <deploy-host@invalid>`: `status.json` (`exit`, `started`, `ended`, `commit`, `timed_out`) and `out.txt` (deploy.sh's
  lines, the last 256 KiB). Refused: `{"refused": "<why>"}` alone. Scrubbed as lab-host.md §3 scrubs a lab result, from
  `deploy/.env`'s `DOMAIN` (and its parent domains, `<name>`) and `PUBLISH_ADDR` (`<addr>`) and what the machine calls
  itself (`<host>`, `<addr>`); a result still holding one, a global address, a token's prefix or a key block is withheld
  whole (`"scrubbed": false`). A crash mid-deploy is answered `{"exit": null, "crashed": true}` at the next start.
* **Trust.** Who can make the host run code: whoever can get a commit into `claude/release-v0` or `main`, both written
  through reviewed merges; narrower than the lab's "any branch". `deployrun` is in the `docker` group, which is root on
  the host (lab-host.md §4). The credential is a write deploy key born on the host, used for the results push alone,
  GitHub's host key pinned (lab-host.md §4 and §6 step 4, with `deployrun` for `labrun`).
* **The agent's own version** is the owner's: it runs from its own worktree, never from the deploy clone a request moves.

```bash
# as root, once, after §From an empty host to the internet's steps
useradd --system --create-home --home-dir /var/lib/wt-pacs-deploy --groups docker deployrun
chown -R deployrun: /path/to/wt-pacs                      # the deploy clone: deploy.sh checks it out
# the deploy key as lab-host.md §6 step 4, as deployrun; then the results clone and the agent's pinned worktree:
sudo -u deployrun git clone -q --single-branch --branch deploy-host/results git@github.com:dary-dc/wt-pacs /var/lib/wt-pacs-deploy/results
sudo -u deployrun git clone -q https://github.com/dary-dc/wt-pacs /var/lib/wt-pacs-deploy/agent
sudo -u deployrun git -C /var/lib/wt-pacs-deploy/agent checkout -q --detach <commit>   # the agent's version
install -d /etc/wt-pacs-deploy
printf 'DEPLOY_CLONE=/path/to/wt-pacs\nDEPLOY_RESULTS=/var/lib/wt-pacs-deploy/results\n' > /etc/wt-pacs-deploy/env
install -m 0644 /var/lib/wt-pacs-deploy/agent/deploy/wt-pacs-deploy.service /etc/systemd/system/
systemctl enable --now wt-pacs-deploy
# a new version: git -C /var/lib/wt-pacs-deploy/agent checkout --detach <commit>, then systemctl restart wt-pacs-deploy
```

The two branches are made once, empty, by whoever asks first (`deploy-host/results` an orphan, as `lab-host/results`).
*Shown* by `deploy/agent_test.py` against a local origin, `deploy.sh` stubbed; not yet installed or run on a real host.

## The checks from outside

From another machine, with the clone (for the page check: Node 22 and playwright's Chromium, `NODE_PATH=$(npm root -g)`).
Each is one command and the answer expected.

| check | command | expected | if not |
| --- | --- | --- | --- |
| the page | `curl -sSI https://$DOMAIN/` | `HTTP/2 200`, `cross-origin-embedder-policy: require-corp`, `strict-transport-security: max-age=31536000`, `server: nginx` | no answer: 443 or the name; a certificate error: `TLS_DIR`'s chain; no `strict-transport-security`: no certificate reached web |
| no plain-HTTP copy | `curl -sS -m 5 http://$DOMAIN:8765/` | `curl: (7)`, `(28)`, `(52)` or `(56)`: refused, dropped on the way (a provider's network rules), or closed with no answer | a page: web started without `TLS_DIR`'s two files |
| the list | `curl -sS https://$DOMAIN/series/index.json` | `["<id>", ...]`, every series | `[]` or an id missing: `STUDIES`' files (an id over 22 characters, or no `.metadata.json`) |
| a series' transport | `curl -sS https://$DOMAIN/wt/$FIRST/dev-transport.json` | `"wt_url": "https://$DOMAIN:4433/id/…"` (`https://$DOMAIN/id/…` with `WT_PORT=443`), `"cert_sha256": ""` | a hash: no certificate reached the server (`/supplied`); another host: `WT_URL` |
| the WebSocket | `curl -sS -o /dev/null -w '%{http_code}\n' --http1.1 -H 'Connection: Upgrade' -H 'Upgrade: websocket' -H 'Sec-WebSocket-Version: 13' -H 'Sec-WebSocket-Key: dGhlIHNhbXBsZSBub25jZQ==' https://$DOMAIN:4433/id/<id>` (where the page dials: the transport file's `ws_url`, else its `wt_url`) | `101` | `404` with `WT_PORT=443`: no `ws_url`, so the page dials nginx's 443 (`WS_URL` not in `deploy/.env`: host-setup.sh again); a timeout: TCP 4433 closed; a certificate error: the server's certificate |
| the WebSocket, published (§The WebSocket on 443) | the same `curl` to `https://$DOMAIN/id/`, and `curl -sS https://$DOMAIN/wt/$FIRST/dev-transport.json` | `101`; `"ws_url": "wss://$DOMAIN/id/…"` | `404`: web started without `WS_UPSTREAM`; `403`: the `Host` nginx sends is not the page's (the server logs `origin not allowed`); `502`: the server's listener is off (no `--websocket`); no `ws_url`: `WS_URL` empty |
| a series to its end over UDP, every frame exact | `node client/viewer/check.mjs --url "https://$DOMAIN/?series=$WHOLE" --decoder htj2k` | `every frame complete, exact and drawn` | `Opening handshake failed`: UDP 4433 closed, or the root unknown to Chromium (the server logs `certificate unknown`) |
| the same over the WebSocket | `… --url "https://$DOMAIN/?series=$WHOLE&client=ws" --decoder htj2k --client ws` | the same | `WebSocket dial failed (code 1006)`: TCP 4433, or a certificate the browser does not trust |

`$WHOLE` is a series whose decoded frames all fit the view's 256 MiB memory window (`client/view/controller.js`
`memoryWindow`: one byte a sample at 8 bits or in colour, else two), such as `usb_cine` (64 × 512², 8-bit, 16 MiB): the check
wants every frame, and on a larger series the page stops at its window by design (`dbts_b1`: 15 of 50 frames, 17 MB each).
`--decoder` names the series' codec: `htj2k`, or `av1` for a coded view. The check compares every frame's XXH3 with the
digest its metadata carries, so *exact* is a byte check, not a look.

## What goes wrong

* **A start that loops** (`$D ps` shows `restarting`): `$D logs server`. `SERIES` not among `STUDIES`' ids (the start
  copies its transport file, *derived* from `server-start.sh`), a key the server's user cannot read, or `MEMLOCK`/`NOFILE`
  above what the daemon allows (`error setting rlimit`, §Container settings).
* **`bind` refused**: `PUBLISH_ADDR` is not an address of this host's interfaces. A cloud host behind one-to-one NAT has
  a private address there and the public one only in DNS: bind the private one, or `0.0.0.0`.
* **The page loads, no picture**: the browser's console names the refusal; most often UDP 4433 closed on the path (a
  network that drops UDP), which `?client=ws` works around over TCP.
* **The old certificate after a renewal**: the hook did not run (`ls -l /etc/letsencrypt/renewal-hooks/deploy`), or
  ran without `deploy/.env`'s `TLS_DIR`, or the certificate does not name `WT_URL`'s host (its log line says so); run `deploy/renew.sh /etc/letsencrypt/live/$DOMAIN` by hand.
* **The page loads, no picture, and `$D logs server` shows `session refused: origin not allowed`**: the page was opened
  under another name than `WT_URL`'s host (an address for the name, or the reverse). Open it under `WT_URL`'s host;
  the rule is [`../docs/WIRE.md`](../docs/WIRE.md) §Which pages may dial.
* **A page refused while others read**, `$D logs server` showing `session refused: the admission bound is reached`:
  the server admits 256 sessions in all and, once 128 are open, 16 from one client address (`--max-sessions`,
  `--max-sessions-per-address`; [`../docs/WIRE.md`](../docs/WIRE.md) §How many sessions a server admits), a session a
  series open. Once 128 are open, the 16 is shared by everyone behind one public address (a household's or an office's NAT, a carrier's), and a tab closed abruptly (a
  killed tab, a phone off the network) keeps its place until the server sees the session idle: over WebTransport the
  QUIC idle timeout (`--max-idle-timeout-ms`, [`../docs/defaults.md`](../docs/defaults.md)); over the WebSocket through
  nginx, not measured.
* **A tab left open over two deploys** meets a 404 on code it loads late: the web container keeps this build's client and
  the last (§The client under its key); a reload opens the current one.

*Run 2026-12-03 in a cloud container* (x86-64, 4 cores, Docker 29.9.3, compose 5.7.1, cgroup v1), from nothing: both
images built (`REGISTRY=mirror.gcr.io/library`, a TLS-inspecting proxy's CA as `BUILD_CA`), the sequence above with
`DOMAIN=demo.test` resolving to the host's second address (192.0.2.2) and a certificate from a test authority trusted in
Chromium's NSS store, `MEMLOCK=8388608 NOFILE=20000` (the sandbox's limits), two series of the gate's 16-bit grey HTJ2K
frame (3 and 7 frames, 115 and 269 kB). Every check above passed from that address in playwright's Chromium (1.63): 3/3
and 7/7 exact over WebTransport and 7/7 over the WebSocket, the upgrade 101; a renewal (a new leaf, `restart server
web`) served the new serial on 443 and on 4433; tagging, `down`, re-tagging and `up -d` brought both back. **Chromium
accepted the test authority on TCP and refused it on QUIC** (the server logged `error 46 … certificate unknown`; the
page, `Opening handshake failed`): its proof verifier sets `ERR_QUIC_CERT_ROOT_NOT_KNOWN` when a chain "does not chain
to a known root and the origin connected to is not on a list of domains where unknown roots are allowed"
(`net/base/net_error_list.h`, `net/quic/crypto/proof_verifier_chromium.cc`, chromium/src `dc012de0`); the QUIC checks
passed with `--webtransport-developer-mode`, which lifts that rule for WebTransport alone. A public authority's
certificate needs no flag (*derived*, not run). Each fix was mutated: without the `/supplied` mount the WebSocket check
fails (1006); with the check's old URL join, `?series=` is lost and no result comes.
*Not run here*: a public name and a real authority's renewal; the host's firewall (no ufw in the container); the ARM64
build to its end (above, *ARM64*); rootless podman with `compose.host.yml`.

<a id="renewal-run"></a>*Renewal, run 2026-12-06 in a cloud container* (x86-64, 4 cores, no docker daemon), `lab/cert-swap/swap.sh`: the
release `series-server` with `--websocket` on a leaf of a test authority trusted in Chromium's NSS store, the page on
`server/dev-server.py`, the gate's 3-frame grey series on demand; `check.mjs --restart` read frame 1, then the second
leaf was moved into the certificate's place as the hook does, the server stopped with SIGTERM and started again, and
the page stepped. 10 of 10: the serial on TCP changed to the second leaf's, frame 2 arrived exact, the new server
answered TLS 108–128 ms after the stop began (`lab/cert-swap/rows/2026-12-06.tsv`). Its mutant, a self-signed second
leaf, failed 2 of 2 with `Opening handshake failed`. *Measured* is the bare process on loopback; a container's stop
and start add to the gap (*not run*: no daemon here). `renew_test.sh`, in the gate, runs the hook against a stub
docker (four mutants killed); `server_start_test.sh` checks the timer (one killed). *Not run*: certbot itself, nginx's
reload of a new certificate, and a reader on a real link across the restart.

## The shape

```text
                 ┌──────────── web (nginx 1.29) ────────────┐
 browser ─ HTTPS 443 / HTTP 8765 ─▶ /  /client/**  /series/metadata  /wt/dev-transport.json
    │                              │  /id/ ─▶ the server's TCP 4433 (the WebSocket, published mode)
    │                              │         ▲ /studies (ro)          ▲ volume `transport` (ro)
    │                              └─────────┼────────────────────────┼─┘
    │                                        │                        │
    └─ WebTransport, UDP 4433 ─▶ ┌── server (series-server, uid 10001) ─┐
       (WebSocket, TCP 4433,     │ start: a new certificate (10 days),   │
        compose.host.yml)        │                                      │
                                 │ the transport file written whole,    │
                                 │ then `timeout $RESTART_AFTER` server  │
                                 └─ /studies (ro) ─ /certs ─ /run/wt-pacs ┘
```

**nginx is not in the transport's path and cannot be.** The server speaks WebTransport over QUIC on UDP 4433
and nginx has no QUIC upstream, so the browser dials it directly, as in development. No data-path number can
move because of anything here. The WebSocket fallback is on in both modes (`--websocket`): published, nginx tunnels it on
443; with `compose.host.yml` the browser dials the server's own TCP 4433 (§The WebSocket on 443). A page
chooses it with `?client=ws` (an optimal-quality series' exact frames too, from the same server), and only on a certificate the browser trusts: a WebSocket cannot pin the dev
certificate's hash ([`../docs/CLIENTS.md`](../docs/CLIENTS.md) §Choosing the client). UDP 4433 offers `h3` alone: the paused native client's
`wt-pacs/1` needs `--raw-quic`, which nothing here passes ([`../docs/WIRE.md`](../docs/WIRE.md) §The raw QUIC mapping).

### The WebSocket on 443

The networks that drop UDP are the fallback's whole audience, and a firewall that passes only the usual web ports passes TCP 443
and not 4433 (*derived*, `claude/work-ledger:docs/queue/UDP-PORT-REACH.md` §Correction). So with `compose.yml` alone the server's TCP 4433 is not published: nginx's `location /id/`
(`nginx/websocket.conf`, added when `WS_UPSTREAM` is set) tunnels the upgrade to `server:4433` on the compose network, and the
transport file names the WebSocket apart from the transport, `"ws_url": "wss://$DOMAIN/id/<the id in hex>"` (`/id/` for one
series, which answers on any path), from `WS_URL`. The page's `ws` client dials `ws_url` when the file names one, else
`wt_url`'s host and port ([`../docs/WIRE.md`](../docs/WIRE.md) §The WebSocket mapping). The UDP port does not move.

* **A certificate in `TLS_DIR`**, or nothing listens on 443 (`entrypoint.sh`); `WS_URL` defaults to `wss://127.0.0.1/`.
* **`Host` forwarded**: the server admits a page whose host is the one it was dialled on; nginx would send `server:4433`.
* **Resolved at each upgrade** (Docker's resolver, 127.0.0.11): a restarted server container may come back on another address.
* **`proxy_read_timeout 1h`**: nginx closes a tunnel when "the proxied server does not transmit any data within 60 seconds"
  (nginx.org, *WebSocket proxying*); the server sends nothing while the page reads. Past an hour of reading the tunnel
  closes and the next ask re-dials ([`../docs/CLIENTS.md`](../docs/CLIENTS.md) §A closed session is noticed at once), one
  handshake. The hour is a choice, not measured.
* **Keep-alive on 443** (`so_keepalive=20s:5s:2` in `entrypoint.sh`'s listener): the server's TCP peer is nginx, which
  stays, so the server's own timers never see a reader that vanished, and nginx reads the reader with no timer. Without
  it an idle reader's tunnel and the server's place were held past 180 s, 16 of 16 in six rounds of six, up to the hour
  above; with it both close 30 s after the reader's last byte (11.7–12.5 s after the drop there), and no live idle
  session was ended. A reader that vanishes mid-fill is ended by the server's 30 s user timeout (#779) once nginx stops
  reading it, 30.4–30.6 s, with or without this; nginx's tunnel follows at its 60 s `send_timeout`; without #779 the
  place too would wait for that, *theory* (`docs/server/evidence/load-by-transport.md` §7.T at e33aee614 on
  `claude/ws-tunnel-dead-reader-run`: a CI runner, 16 readers, nginx 1.24.0, the server with #779).
  It reaches every connection on 443, the page's too: one probe and its acknowledgement after each 20 s idle until
  nginx's `keepalive_timeout` (75 s) closes them, *theory*, not measured.
* **Each reader counted by its own address.** The tunnel dials the server itself, so the server would count every
  WebSocket by nginx's one address and the per-address bound (16 once half of the places are taken, [`../docs/WIRE.md`](../docs/WIRE.md) §How many sessions
  a server admits) would be every reader's together ([`../docs/transport/evidence/admission.md`](../docs/transport/evidence/admission.md)
  §2026-12-24). So nginx sends the reader's address, `X-Real-IP $remote_addr`, and `server` starts with
  `--websocket-behind-proxy`: it takes a WebSocket's place at the upgrade request by that address, answering 400 to a
  dial naming none and 503 past the bound, which nginx passes on. The flag trusts every dial on the listener, so it is
  given only where nothing but nginx reaches TCP 4433: not to `exact` (TCP 4434 published), not under `compose.host.yml`
  (`compose_test.py`). The place is taken after TLS, so dials in TLS at once are bounded by nginx's upstream connections,
  not the server's 256. *Theory*, not measured: the bound is the nginx image's default `worker_connections 1024` per
  worker (`worker_processes auto`, one per CPU; read from the pinned `nginx:1.29-alpine-slim` image's
  `/etc/nginx/nginx.conf`), two connections a tunnel, each held at most the server's 10 s handshake deadline
  (`websocket.rs` `HANDSHAKE`). The server's banner still prints its own listener, `ws_url=wss://…:4433/`.
* **With `compose.host.yml`** nothing changes: the server, on the host's network, keeps the WebSocket on its own TCP 4433,
  `WS_UPSTREAM` is emptied and `WS_URL` is `deploy/.env`'s, empty but with `WT_PORT=443` (§The transport on UDP 443).
  web is given `WS_URL` too (a name: an IPv6 literal is refused), and `entrypoint.sh` adds its origin to the page's `connect-src`, which `WT_URL` on 443
  alone would not name (`wss://$DOMAIN:4433`), so a `?client=ws` dial is not refused there. web, published from Docker's bridge, cannot reach a server bound on the host's
  `PUBLISH_ADDR` (127.0.0.1 by default) without web on the host's network too, or a firewall rule for the bridge: neither
  is built (H2 and H3 of that §Correction). The gate's deploy job runs published mode only.

### The transport on UDP 443

Off by default; whether to turn it on is the owner's. `WT_PORT=443 deploy/host-setup.sh …` (then `deploy/deploy.sh`) moves the
browser's dial from `DOMAIN:4433` to `DOMAIN:443`, which on a first visit saves the dial one DNS lookup, about one round trip
(**measured** on a loopback rig with a stand-in resolver: [`../docs/transport/evidence/udp-443.md`](../docs/transport/evidence/udp-443.md)).
`WT_PORT=4433` puts it back. `deploy/.env` keeps the value, so a rerun without it changes nothing.

* **The server does not move.** host-setup.sh writes `WT_URL=https://$DOMAIN/` and adds one rule to the host's nat table that
  sends UDP 443 on `PUBLISH_ADDR` to its 4433 (`DNAT`; `REDIRECT` for `0.0.0.0`). The server's bind, its healthcheck, its
  WebSocket on TCP 4433 and the filter rules stay as they are: the filter sees the packet after the redirect, on 4433. A
  non-root server could not bind 443 on the host's network, and its WebSocket would take nginx's TCP 443.
* **The WebSocket is named.** The `ws` client dials `wt_url` as `wss:` when the file names no `ws_url`: on 443 that is nginx,
  which has no `/id/` on the host's network. So host-setup.sh also writes `WS_URL=wss://$DOMAIN:4433/`, the file names it
  as `ws_url`, and `deploy.sh` checks the WebSocket where the page dials it. With 4433, `WS_URL` is empty, as before.
* **Where the rule lives.** With ufw, in `/etc/ufw/before.rules`' nat table, then `ufw reload` (ufw-framework(8), *Port
  Redirections*). Each `ufw reload` loads that table again on top of the live one, so a reload while the rule is in the file
  adds a live copy: harmless, the first copy matches and the rest are never reached (*derived*: `DNAT` and `REDIRECT` end the chain). `WT_PORT=4433` takes it out of the
  file and deletes every live copy, on either path. With iptables-persistent, live and in `rules.v4`'s nat table. With
  neither, it is added by hand.
  The rule names `PUBLISH_ADDR`, so before you change the address, run host-setup with `WT_PORT=4433` at the old one.
* **One of two on UDP 443.** nginx's HTTP/3 for the page (`listen 443 quic`) wants the same port on the same address.
  `deploy.sh` refuses a transport on 443 when the page answers with an `Alt-Svc` naming `h3`. It cannot see DNS, so the page's
  HTTPS record must not name `alpn=h3` either, or a browser sends the page's own requests to the series server (*theory*).
  With both on, the transport needs a second address and name (the evidence page).
* **Only with `compose.host.yml`** (what `deploy.sh` runs). With `compose.yml` alone, keep 4433. There, Docker publishes the
  port, and this rule would take the packet before Docker's does (*derived*, not tried).
* **What a network sees.** The page loads over TCP either way. A blocked transport port gives no picture, and the console
  names the refused dial. `?client=ws` dials TCP 4433 (the file's `ws_url`), so it does not help a network that opens only the usual web ports:

| network | UDP 4433 (default) | UDP 443 |
| --- | --- | --- |
| passes UDP | picture | picture |
| default-deny, opens HTTP/3 (UDP 443) | no picture | picture |
| blocks UDP 443 alone, to force TCP (one firewall's default) | picture | no picture |
| blocks all UDP | no picture | no picture |

### The client under its key

A returning reader runs one build, the one deployed ([`../docs/client/evidence/stale-client-code.md`](../docs/client/evidence/stale-client-code.md) §2026-12-27).

* At the image's build, `nginx/client-key.sh` hashes `client/` into a 16-hex-digit key, rewrites the two pages to name
  `/client/<key>/` and writes the key to `/srv/wt-pacs/client.key`. The product's scripts name their code relative to
  themselves, so the key reaches the whole chain (`web-files_test.sh` refuses a script naming `/client/`).
* At the web container's start, `nginx/keep-client.sh` copies the client to `kept/<key>/` on the `client-builds` volume
  and keeps the two latest builds: a tab still open on the last build loads what it had not yet loaded from its own.
  A host set up by hand runs no web container: its `page` runs the same script into `/srv/wt-pacs-kept`
  ([`BY-HAND.md`](BY-HAND.md) step 6).
* nginx serves `/client/<key>/` from `kept/` with `expires max` (ten years, nginx's `max`), any other key 404. A build that
  changes any file is a new key, so a returning browser fetches the whole client once, as a first visit does; one that
  changes none asks for no code.
* `/client/` unkeyed answers as before, for `server/dev-server.py`, the lab's hosts and the checks.

## Run it, on one host

From a fresh clone or a `git archive` of one, with docker (podman: §With podman, rootless, below):

```bash
docker compose -f deploy/compose.yml build
STUDIES=/path/to/studies SERIES=ct docker compose -f deploy/compose.yml up -d
```

The decoders, the frame check's hasher and their notices (`client/decode/wasm/built/`) and the page's TS client
(`client/transport/ts/dist/session.js`) are committed, each pinned by a manifest that `scripts/gate.sh` checks and
rebuilds them against (owner's decision D2, 2026-10-21), so the deploy host builds no decoder.
`client/decode/wasm/build/build.sh` verifies them or makes new ones; it is not a deploy step.

`STUDIES` holds what the DICOM ingest writes, `$SERIES.sbnd` and `$SERIES.metadata.json`
([`../docs/FIXTURES.md`](../docs/FIXTURES.md) §From DICOM); without it, the 151-byte smoke series baked into both
images is served, whose frames are placeholders that do not decode. Open `http://127.0.0.1:8765/`. Off this host,
the page needs TLS, and its certificate serves the sessions too, so it names `WT_URL`'s host (§From an empty host):

```bash
PUBLISH_ADDR=203.0.113.7 WT_URL=https://203.0.113.7:4433/ WS_URL=wss://203.0.113.7/ TLS_DIR=/etc/wt-pacs/tls \
  STUDIES=... SERIES=... docker compose -f deploy/compose.yml up -d     # https://203.0.113.7/
```

An optimal-quality series ([`../client/README.md`](../client/README.md) §Optimal quality, exact on request) and its
exact series are served by the one server under `EVERY_SERIES=1` (§Several series below), both in `STUDIES`.

**Several series.** With `EVERY_SERIES=1` one server serves every `<id>.sbnd` of `STUDIES` that has its
`<id>.metadata.json`: `/` lists them all and the page opens one by `?series=<id>`, with a link back to the list
([`../client/README.md`](../client/README.md) §The viewer, *Several series*). `SERIES` still names the series of
`/series/metadata` and `/wt/dev-transport.json`, which a page opened at `/` with no `?series=` reads. At each start, with `EVERY_SERIES` or without,
`server-start.sh` empties the `transport` volume, so an earlier start's series are neither listed nor served; then
`scripts/series-root.sh` writes into it the server's root
(`root/id/<the id's bytes in hex>.sbnd`, links into `/studies`, an id over 22 characters skipped by name), each id's
`metadata.json` and `dev-transport.json`, and `index.json`, every file readable by the web container's user; nginx
answers `/series/<id>/metadata`, `/wt/<id>/dev-transport.json` and `/series/index.json` from there and nothing else of
it, and serves the list at `/` while `index.json` is there. An AV1 view's exact and level
series are served by the same server:

```bash
STUDIES=... SERIES=dbts_b1-q8-g8 EVERY_SERIES=1 docker compose -f deploy/compose.yml up -d   # http://127.0.0.1:8765/
```

Not run here through a container (no runtime with a daemon in the session that built it): `deploy/server_start_test.sh`
checks the start's files and the server's arguments, and `check_equivalence.sh --local` the nginx template's paths.

| variable | default | what |
| --- | --- | --- |
| `STUDIES` | `../fixtures/us_cine_smoke` | the host directory mounted read-only at `/studies` in both containers |
| `SERIES` | `us_cine_smoke` | the series served: `$STUDIES/$SERIES.sbnd` and `$SERIES.metadata.json` |
| `PUBLISH_ADDR` | `127.0.0.1` | the address 8765, 443 and UDP 4433 are published on; with `compose.host.yml`, the address the server binds |
| `WT_URL` | `https://127.0.0.1:4433/` | the address the transport file tells the browser to dial, and an origin besides the page's that web's policy lets it connect to |
| `WT_PORT` | `4433` | `443`: the browser dials UDP 443, sent to the server's 4433 by the host's firewall; read by `host-setup.sh`, which writes `WT_URL` from it (§The transport on UDP 443) |
| `WS_URL` | `wss://127.0.0.1/` | published mode: the WebSocket's base, through nginx's 443, written as each transport file's `ws_url` (§The WebSocket on 443); with `compose.host.yml`, `deploy/.env`'s: `wss://$DOMAIN:4433/` from host-setup.sh's `WT_PORT=443`, else empty |
| `EVERY_SERIES` | none | `1`: every series of `STUDIES` from one server, by `?series=<id>` (§Several series) |
| `TLS_DIR` | `./no-tls` (none) | `cert.pem` (the chain) and `key.pem`, for the page and, at `/supplied`, for the server's sessions, which then pin no hash; it must name `WT_URL`'s host. Absent, web speaks HTTP on 8765 alone and the server mints its own; present, 8765 answers inside web's container alone |
| `TLS_PORT` | `443` | the host port published for web's 443 |
| `RESTART_AFTER` | `9d` | with no `TLS_DIR`, the server exits after this and is restarted with a new certificate; a supplied certificate runs with no timer |
| `CLIENT` | `ts` | the client the page loads, `ts` or `wasm`, named in the transport file; a restart switches it ([`../docs/CLIENTS.md`](../docs/CLIENTS.md) §Choosing the client) |
| `SERVER_FEATURES`, `WEB_SET` | prod's | build arguments: §Dev and prod images |
| `REGISTRY` | `docker.io/library` | where the pinned base images are pulled from: a mirror serves the same digests |
| `MEMLOCK` | `67108864` (64 MiB) | the server's locked-memory limit, soft and hard, which its rings are charged to (§Container settings) |
| `NOFILE` | `65535` | the server's open-file limit, soft and hard; a ring holds one (two until row 250) |
| `SERVER_CPUS` | `2` | the cores the server container may use, a CPU quota; raise it per host where many readers fill at once (§Container settings, *A CPU limit*) |
| `BUILD_CA` | `/dev/null` (none) | the CA of a TLS-inspecting proxy the build must go through, a build secret |

### With podman, rootless

```bash
for t in server web; do
  podman build -f deploy/Containerfile --target "$t" --build-arg REGISTRY=docker.io/library \
    --secret id=build_ca,src="${BUILD_CA:-/dev/null}" -t "wt-pacs-$t" .
done
cd deploy && MEMLOCK=8388608 TLS_PORT=8443 STUDIES=/path/to/studies SERIES=ct podman-compose -f compose.yml up -d
```

* **The build is `podman build`.** `docker compose build` passes the `build_ca` secret, which only BuildKit (docker's
  `buildx` plugin) takes; podman's own build takes it.
* **The start is `podman-compose`, from `deploy/`.** docker's compose sends the seccomp profile's contents, which podman
  refuses (`file name too long`); podman-compose passes `./seccomp-uring.json` as written, so it runs where that file
  is. A container that fails to be created leaves it waiting for that container's health forever:
  `podman-compose --verbose` shows the error.
* **A user's limits.** `MEMLOCK` cannot pass the user's hard limit (`ulimit -Hl`; 8 MiB on Fedora, ~1 000 rings,
  §Container settings), and ports below 1024 need root, so `TLS_PORT` moves.
* **Every reader is one address.** rootlessport rewrites a UDP client's source, so the per-address bound (16, once half of the places are taken)
  becomes the server's: add `-f compose.host.yml`, or give the server `--max-sessions-per-address` equal to `--max-sessions`
  ([`../docs/transport/evidence/admission.md`](../docs/transport/evidence/admission.md) §2026-12-08; not run).

Checked 2026-11-09 on Fedora 45 (SELinux enforcing), podman 6.1.3, podman-compose 1.6.0: the decoder build matched
its manifest, `check_equivalence.sh` passed, and `client/viewer/check.mjs --url` drew three exact frames with each
client. The server reported `read_ring=refused`: §Open's io_uring row. The block then began with the decoder build,
which the deploy no longer runs (owner's decision D2); it was not re-run without that line.

## A server compiled outside the image

`docker build` runs in the daemon, so the compile cannot be pinned to chosen cores there; `docker run --cpuset-cpus`
can. A deploy host that must keep the compile off its other cores compiles in the pinned rust image of `Containerfile`
and packages the binary with `Containerfile.prebuilt`, which cannot compile and yields the `server` target's image
(`deploy/server_start_test.sh` fails if the two `server` stages part):

```bash
docker run --rm --cpuset-cpus 0 --memory 8g -v "$PWD":/src -v "$HOME/.cache/wt-pacs-cargo":/usr/local/cargo/registry -w /src \
  docker.io/library/rust:1.97-bookworm@sha256:0e2bcaef56d041a486784e54104a81aebe0da44bd03019bd70bc0401e42e4a97 \
  cargo build --release --locked -p series-server
STAGE=$(mktemp -d)
cp target/release/series-server target/release/series-probe deploy/server-start.sh scripts/series-root.sh "$STAGE"/ && cp -r fixtures/us_cine_smoke "$STAGE"/
docker build -f deploy/Containerfile.prebuilt -t wt-pacs-server "$STAGE"   # the image `compose up` runs, given no `--build`
```

A flag on `Containerfile` to skip its compile stage would not do: only BuildKit skips an unused stage, and a daemon on
the legacy builder would compile anyway, unpinned. The binary links glibc, so it must come from that bookworm image.
A dev server compiled this way is the same command with `--features "telemetry lab-levers lab-frame-cache"`.

## Dev and prod images

One `Containerfile`, two build arguments, two pairs of images. `.github/workflows/image.yml` builds both on every push
to `claude/release-v0` and pushes prod at `<commit>` and dev at `<commit>-dev`; `lab/host/deploy.sh <commit> … stats`
runs the dev pair. They are built once, for the release commit: when `main` moves, `.github/workflows/main-images.yml`
runs `deploy/name-main-images.sh`, which finds the `claude/release-v0` commit with `main`'s tree whose four images
exist and names them again under `main`'s commit, rebuilding nothing; no such commit, it fails, names what is missing,
and names nothing (merge `main` into the release first). A merge into `main` before the release commit's own image run
has ended fails so too; run the job again once it has.

| argument | prod (the default) | dev |
| --- | --- | --- |
| `SERVER_FEATURES` | empty: `uring` alone | `telemetry lab-levers lab-frame-cache`, each off at run time until its variable or flag |
| `WEB_SET` | `product`: `deploy/web-files.sh`'s page files | `dev`: the same files, plus the seven `lab/` modules `client/viewer/head.js`'s lab gate imports, served at `/lab/` |

Both images carry the one view, `client/view/` (the worker decoders), and every transport client
(`ts`, `ws`, `wasm`): the WASM client is a product path, switched to by `CLIENT=wasm` and a restart, no new image
([`../docs/CLIENTS.md`](../docs/CLIENTS.md)).

A prod page asked for a lab parameter refuses it by name, as before: `/lab/` answers 404 there. A dev page honours
`?opts`, `?busy`, `?cine`, `?check`, `?deadline`, `?mutate`, `?trace`, and `?wt`, `?hash`, `?metadata`, `?post` only within
the page's `connect-src` (its own origin and `WT_ORIGINS`). The dev server's lab code, compiled in and switched off, has
**not been timed** against prod's; a dev image's timings stand for prod's only as the older `-stats` rows did.

The registry at times refuses a push with `unknown blob` and takes the same image later: of `image.yml`'s 53 runs from
2026-12-16 02:55 to 12-22 17:19 UTC, 8 ended failed, every one at a push so (measured, from the Actions API and the runs'
logs), and the two runs tried again by hand each passed at the same commit, one on its second attempt after a refusal on
its first, one on its third after a refusal on its second. `deploy/push-image.sh` therefore pushes each
image up to four times, 10, 30 and 60 s apart, and neither platform's failure cancels the other's pushes. A refusal that
lasts still fails its job, and the manifests, which need both platforms, are not made. Not yet seen: a run with the
retry in place (theory: a refusal that passes within about 100 s no longer fails the run).

The checks: `deploy/web-files_test.sh` (both sets: every module named is carried; prod has no `lab/`; dev's `client/` equals
prod's and its `lab/` is exactly `head.js`'s seven, each let through both ignore files), `scripts/check_lab_absent.sh` (prod's
recipe, and its whole file set, not only `client/`), and in
`image.yml` a `find` inside the built prod web image for any `lab/` or `check*.js` file. The gate's `lab_lever` test
compiles the server with the dev features read from `image.yml`.

## The ten fixes, and why

A container test of a deployment of this shape found each one (the deployment test, queue row 92).

1. **SELinux.** Every bind mount is `:z` (shared, a label both containers may read), never `:Z` (private to one).
2. **Stop.** `stop` measured 0.45–0.49 s on the server and 0.51–0.54 s on web (three and two runs): under a
   second, so there is no `init: true`. PID 1 is `timeout`, which passes SIGTERM to the server, and the server
   ends on it itself (`server/src/main.rs`): it closes every session with `H3_NO_ERROR` (0x100), so a client
   learns of the stop at once rather than from a stall or its idle timeout, waits up to 250 ms for the closes
   to drain, and exits. Without the wait the process ends before the close is sent.
   *2026-10-16, row 270:* before, the server exited without a close, which a test showed (its client saw only its
   idle timeout); the times above are from then. The wait is quinn's drain, three probe timeouts, so it runs to its
   bound on a slow link. *Timed* by `lab/scripts/stop_timing.sh 10` (`MEMLOCK=8388608 NOFILE=20000`, this host's
   limits), the wall time of `docker compose stop server` with a Chromium 141 page mid-fill of a 400-frame series
   under an 18 Mbit/s shape, three arms interleaved, on a 4-core host never below 22 % idle. Today's image took
   453–706 ms (medians 509 and 515 in two runs) and a second build of it 448–682 ms (536, 517). With the wait
   bounded at 500 ms the stop took 961–1 560 ms (median 1 010, five of ten at 1 s or more), so by the row's rule the
   bound was halved; at 250 ms, 693–1 367 ms (median 734, one of ten over 1 s). ~~The stop is not shown under a
   second: the bound or `init: true` is the owner's call.~~ *Corrected 2026-10-17, row 270:* it is, and the
   1 367 ms was not the server's. Timed by phase (the script now records when the server logged the signal and when
   it exited; 30 more rounds on a build stamping each step inside the process), the server's share of every stop
   at 250 ms, signal to exit, is the bound and 3–19 ms more: 253–269 ms in 70 stops, tokio's runtime drop 0–4 ms of
   it. The rest is docker's and alike in every arm: from `compose stop` to the signal, and from the exit to
   `compose stop` returning. Its tail is the host's. In a 20-round run that met a co-tenant's load (idle 0–20 % for
   five minutes), every stop of 1 s or more fell in that window and in docker's phases: today's image's two builds up to 1 248 and
   1 364 ms, the 250 ms build up to 1 240 ms (5 of 20), its server still 253–269 ms; the earlier run was not timed by phase,
   so where its 1 367 ms went is not known. The run after it, on a 4-core host never below 44 % idle, a synthetic
   400-frame HTJ2K series (410 kB a frame, `lab/scripts/gen_htj2k_fixtures.sh g512`): today's image 449–559 ms
   (median 518), a second build 458–570 (488), the 250 ms build 713–820 (780), none at 1 s; docker's phases
   129–216 ms before the signal and 293–398 ms after the exit. So no `init: true`, and the bound stays at 250 ms;
   nothing is claimed for a saturated host. *What the page sees:* Chromium reports the close as
   `WebTransportError: Connection lost.` with no code, since wtransport 0.7 sends QUIC's `CONNECTION_CLOSE` and no
   `CLOSE_WEBTRANSPORT_SESSION` capsule, so the rule's "closed with the server's code" cannot be observed from a
   page. The page does see the session end 195–299 ms after the stop began with the close (20 of 20; a session the
   page opens beside the fill), against about 14.9 s without it (36 of 40; 4 at 217–289 ms).
3. **The certificate's lifetime.** A certificate pinned by hash (`serverCertificateHashes`) must be valid for at
   most 14 days. So `server-start.sh` makes a new one (ECDSA P-256, 10 days) at every start, and runs the server
   under `timeout $RESTART_AFTER` (9 days). The exit restarts the container, with a new certificate, before
   the browser refuses the old one. A supplied certificate pins no hash and so runs under `timeout 0`, "A duration of 0
   disables the associated timeout" (`timeout --help`, GNU coreutils): it is renewed by the hook (§Why each step, *Renewal*).
   `server_start_test.sh`, in the gate, runs its two starts against a stub server.
4. **gzip** on every compressible type the page fetches, the series' metadata included: `check_equivalence.sh`
   asserts it on a module, on the WASM, and on metadata over nginx's 1 KiB floor. Nothing is proxied, so there is
   no `gzip_proxied`.
5. **The build cache.**
   * The server's stage copies each workspace member's manifest and sources alone, with cache mounts on the
     cargo registry and `target/`. The bundles stage runs `npm ci` on the lock file before it copies `client/`.
   * The `target/` mount is the daemon's, shared by every checkout built there, and cargo judges a path crate
     fresh by mtime. So the build touches every source it copied before `cargo build`: this tree's are always
     newer than anything in the cache (row BUILDCACHE, §Open).
   * The ignore files keep out `docs/`, every `*.md`, the lab but its four crates' manifests and sources, and the
     decoders' build cache.
   * After an edit to `docs/glossary.md` and `lab/av1/README.md`, 23 of 23 steps were cached and the build took
     1 s.
6. **`restart: unless-stopped`** on both services.
7. **The start order.**
   * The start script removes the previous transport file (the volume outlives the container) and writes the
     new one whole, through a temporary file and a rename.
   * The server is healthy once it answers `series-probe`'s handshake (§Health; the file is written before the server
     starts), and web once `/` answers 200.
   * Web waits on `service_healthy`, so it never serves a transport file that names a dead certificate.
8. **Non-root.** The server runs as uid 10001 and owns `/certs` (0700) and `/run/wt-pacs`. Both are made in the
   image, as is web's mount point for the same volume. A fresh named volume takes its owner from whichever
   container mounts it first, so web's must be 10001 too. Found by running it: the first start could not write
   the file. The key is 0600.
9. **Every base image pinned by digest**: `rust:1.97-bookworm`, `debian:bookworm-slim` (the server's runtime,
   the builder's release), `node:22.22.0-bookworm-slim` and `nginx:1.29-alpine-slim` (1.29.8). `REGISTRY` names a
   mirror; a digest is the same wherever it is pulled from.
10. **The small ones.** `cargo build --locked`, `npm ci`, `server_tokens off` and `charset utf-8`. The routes
    nothing used are gone: the content-hashed asset rule, since nothing emits a hashed name, and `/harness/`,
    which the lab runs against `dev-server.py`.

**What the web image carries.** The files of `client/` the viewer loads, which `web-files.sh` lists and copies: the
page and its modules (the page check's are `lab/`'s, which no image serves), and row DECODERBUILD's decoder builds with their notices
(`client/decode/wasm/built/`, the frame check's hasher among them), checked against `build/manifest.sha256` at build
time; the TS client's WebTransport bundle (`build.sh --product`); and the WASM client, its adapter copied and its glue and `.wasm` built
in the `wasm` stage (row 277's `CLIENT` picks it): the `wasm32-unknown-unknown` target, `wasm-pack` 0.15.0 by
`cargo install --locked` as CI installs it, and `build.sh`'s binaryen `version_117` by checksum. No test, TypeScript
source or build script. Of the studies, only the smoke series. `web-files_test.sh` (in the gate) fails a module path
that a copied file names and the list leaves out, as `paint/settle.js` (#289) and `view/clock.js` were until 2026-11-10.

**Only what the page loads is reachable**: `/`, those files under `/client/`, `/series/metadata` and
`/wt/dev-transport.json`. Everything else is a 404, the studies' bundles included.

**What must be preserved exactly.** Three headers on every response, error pages included:

```
Cross-Origin-Opener-Policy: same-origin
Cross-Origin-Embedder-Policy: require-corp
Cross-Origin-Resource-Policy: same-origin
```

Cross-origin isolation is what gives the page `SharedArrayBuffer`, which only the lab's arms use; the product runs
without it, and whether the headers stay is the owner's
([`../docs/client/evidence/isolation-need.md`](../docs/client/evidence/isolation-need.md)). Pages and the metadata are revalidated
(`Cache-Control: no-cache` on `text/html` and `application/json`); the image's pages name the code under its build key,
kept for good (§The client under its key); the unkeyed code keeps heuristic caching, which only a host without the key
serves to a page ([`../docs/client/evidence/stale-client-code.md`](../docs/client/evidence/stale-client-code.md)). The
`types` block is there because nginx's `mime.types` answers `.js` as `application/javascript` and has no `.mjs`.

**A Content-Security-Policy on every response**, so the workers carry it as well as the page:

```
default-src 'self'; script-src 'self' 'unsafe-eval'; style-src 'self' 'unsafe-inline'; img-src 'self' data:;
connect-src 'self' ${WT_ORIGINS}; object-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'none'
```

`WT_ORIGINS` is `WT_URL`'s scheme, host and port, which the page dials over WebTransport, also as `wss:`, which `?client=ws` dials on the server's own port: Chromium (Playwright's 1.63 build, 2026-12-02)
refused `wss://h:p/` under `connect-src https://h:p` and allowed it with `wss://h:p` listed (measured). Through nginx, published,
the WebSocket is the page's own host and port, which `'self'` admits (the gate's deploy job, 2026-12-07).
`'unsafe-eval'` is the decoders' glue, evaluated through `new Function` (`client/decode/wasm-glue.js`), and lets
WebAssembly compile; the inline `<style>` is the page's. `dev-server.py` sends the same policy on the viewer's page
alone, connecting anywhere on loopback, where the lab's relays and collectors listen; the lab's pages, which share
the viewer's workers and run inline scripts, carry none. The page's lab parameters are not served here at all:
`client/README.md` §The viewer.

`frame-ancestors 'none'` lets no page embed this one, so another site reaches the deployment by a plain link to it,
never a frame; nothing in the deployment changes for that (the owner, 2026-12-15).

**The transport's hint.** At each start the entrypoint writes `<link rel="dns-prefetch" href="https://…">` after the viewer's
`<title>`, naming `WT_URL`'s origin, port included; a restart replaces
it, and a `WT_URL` with no `https://` host and port stops the container. A cold dial then finds the transport's
`_4433._https` lookup already asked ([`../docs/transport/design.md`](../docs/transport/design.md) §Decided). The policy above does not govern it: the hint
resolves an origin and makes no request (HTML's `dns-prefetch` steps: "The user agent should resolve an origin given
partitionKey and url's origin."), and CSP decides on requests ("This specification provides algorithms which allow Fetch to
make decisions about whether or not a particular request should be blocked or allowed", CSP Level 3, W3C Working Draft of
2026-12-08, §4.1); **derived**, not measured. The image's page thus differs from `dev-server.py`'s by those lines alone,
which `check_equivalence.sh` strips before comparing and then asserts.

## The checks

`check_equivalence.sh [STUDIES SERIES]` runs `dev-server.py` and the web image side by side, given the same studies
and the same transport files, `SERIES` served as the exact series of an optimal-quality series made from its
metadata, both by id from the one server's `--root` tree. It checks five things:

* status, the three isolation headers, content type, `Cache-Control` and body bytes are equal on every path the
  viewer loads (21, both series' metadata and transport files by id among them);
* 26 paths that must not be served are 404: the lab and its viewer parameters, the fixtures, the checkout, a study's
  bundle, the transport directory, and the files of `client/` the page does not load (the check pages, a test, a
  TypeScript and a Rust source, two build scripts, the WASM client's manifest and its package's, a README);
* the WASM client's glue and `.wasm`, built in the image and so not compared with the tree's, answer 200 with the
  isolation headers, as `text/javascript` and `application/wasm` (`--local` serves the tree's build);
* gzip on a module, the WASM and the metadata;
* the policy on the page and on the downloader's script, connecting to the one server, and the dev host's on the page
  equal to it but for `connect-src`;
* `Server` carries no version.

Each new assertion was mutated and seen to fail it: `server_tokens on`, JSON out of `gzip_types`, a `location /`
that serves and lists, and a page cached otherwise than `dev-server.py`; and for the policy (row VIEWERLOCK), nginx's
`connect-src` without the transport (both paths `MISS`) and the dev host's `script-src` allowing inline (`DIFF`).
`--local` runs a host nginx on the template instead of the image, its root the files `web-files.sh` copies;
`scripts/gate.sh` runs it where nginx is on PATH, and names it SKIPPED otherwise. Mutated: a root of all of `client/`, as the image carried before row IMAGESLIM (the nine
`client/` paths answer 200), and `viewer.js` left out of the list (its path differs and loses gzip); each fails it.

**A stale image is refused** (exit 2) before anything is compared: every file the image carries from `client/`
(what `web-files.sh` copies) and `deploy/nginx/` is hashed in the image and in the tree, and any that differs, is
missing or is extra is named. It compares content, not time: a cached rebuild keeps the image's
creation time, so a touched file would otherwise be refused after every rebuild. Mutated: a changed module, template
and decoder build, a file added and one removed (each named, exit 2); a touched file, a changed `*.md` and
`*.test.mjs` (passed, as the image leaves them out); no image (exit 2). Re-run on `web-files.sh`'s list (row
IMAGESLIM): a changed module, a file added to the list and one taken off it (each named, exit 2); a changed
`*.test.mjs` (passed).

**The transport's PEM.** The same script checks `${CERT_PEM:-server/dev-cert/cert.pem}` before it compares any
path. One self-signed certificate passes; two or more is a chain and passes; one certificate issued by something
else warns, since a browser then fetches the intermediate over AIA on every cold open
([`../docs/ARCHITECTURE.md`](../docs/ARCHITECTURE.md) §What production adds). The page's own certificate in
`TLS_DIR` should carry its chain for the same reason.

## Verified (2026-10-09)

**Runtime.** Docker 29.8.2 with compose v5.6.0, through a TLS-inspecting proxy: `BUILD_CA`, and
`REGISTRY=mirror.gcr.io/library` because Docker Hub answered 429. Rootless podman is not installed here, so its
run is unchecked.

**Images and build.** `wt-pacs-server` is 132 MB and `wt-pacs-web` 95.8 MB (33.6 and 26.7 MB of content). A cold
build, the builder's cache pruned, takes 114 s; a rebuild after a doc edit takes 1 s.

**Row IMAGESLIM (2026-10-14).** The web image carries 34 files of `client/` (1.3 MB) where it carried all 85 the
ignore file let through; `wt-pacs-web` is 94.4 MB (26.4 MB of content). Both images built, and on the gate's grey
series (`client/viewer/run_check.sh`'s, packed into `STUDIES`) `check.mjs --url` passed through them in Chromium 141:
3/3 exact, readbacks equal to the CPU reference; `check_equivalence.sh` passed against the image and with `--local`
(nginx 1.24.0).

**Row BUILDCACHE (2026-10-15), each image its own checkout's binary.** Two worktrees of one commit, the second's
banner reading `buildcache235_mode=` for `stream_mode=`, edited before the first was built; `--target server` built
from the first, then the second, on one daemon, the string read off each image's `series-server`. Before the touch,
the second image carried the first's string: cargo found it fresh in 1.1 s. With it, each carried its own (57 and
58 s). Mutated, the touch replaced by `true`: the first checkout's image then carried the second's string, from a
build of the second left in the cache. **Cost, the server image alone, interleaved, three rounds:** after a doc edit,
0.4–1.0 s with and without (every step cached, as before); after a one-line edit of `server/`, 59.5–61.2 s with
against 53.5–56.9 s without, since every path crate is rebuilt where one was: fat LTO's link dominates both. The web
stages are unchanged.

**The page check against the deployment.** `client/viewer/check.mjs --url`, on the DICOM ingest's CT bundle (76 frames,
HTJ2K): 76/76 exact, and the first, middle and last readback equal the CPU reference.

* **On loopback:** `http://127.0.0.1:8765/`, headless Chromium 141, no certificate flag.
* **Off loopback:** the host's second address, published and dialled there (`PUBLISH_ADDR=192.0.2.2`, `WT_URL`
  naming it), the page over TLS with HTTP/2 on 8443. Its certificate was issued by a test CA trusted in Chromium's
  NSS store, not by a flag.

The check now reads its result off the page as well as from the page's POST. Chrome 141's Local Network Access
refuses a page on a public address a request to `127.0.0.1`, where the check's collector listens.

**Restart.** `restart server` wrote a new certificate (hash `4ab2c24e…` became `8f39cd57…`) and transport file,
and the next page open connected and passed.

**Row WASMIMAGE (2026-10-16), the WASM client in the image.** Both images built once from the branch, dockerd and
its builds pinned to one core at the lowest priority (the build is not timed). `check_equivalence.sh` passed against
the image: 11 paths, 21 hidden, the glue and `.wasm` answered as asserted. `check.mjs --url` on the gate's grey series
passed in headless Chromium 141 with `CLIENT=ts` and with `CLIENT=wasm`, 3/3 exact, readbacks equal to the CPU
reference, each client's files preloaded; told `--client wasm` against `CLIENT=ts`, it failed by name. `compose up`
here needed `MEMLOCK=8192 NOFILE=20000`: the sandbox refuses higher limits. `--local` passed with the studies in a
world-readable directory; under a 0700 one, nginx (reading as nobody) answers `/series/metadata` 403. Each new
assertion was mutated and failed it: the adapter left out (`DIFF`), the build left out of the root, `.wasm` as
`application/octet-stream` and a `pkg/` location dropping the inherited headers (`MISS`), the crate copied whole
(four paths `OPEN`).

**Row VIEWERLOCK (2026-10-14), the policy in place.** The web image built from that tree passed
`check_equivalence.sh`, and `client/viewer/check.mjs --url` through it on the gate's three-frame grey series passed
in headless Chromium 141 and in Firefox 157.0.1 under `xvfb-run` (archive.mozilla.org's
`firefox-157.0.1.tar.xz`, SHA-256 `0d92bf39cdd174f5f361008509310bdefbce72a57ca10523a43b32d62dc699b6`; the host's llvmpipe): 3/3 exact, the three readbacks equal
to the CPU reference, Firefox's result read off its stdout. `/lab/viewer/levers.js` answered 404. The policy governs the dial: an image
whose `connect-src` left out the transport failed the same check in Chromium, "Refused to connect to
'https://127.0.0.1:…/?ask=fill:0-2' because it violates the document's Content Security Policy".

## Container settings

**The container settings theory (queue row 199, 2026-10-14), measured in a cloud container by row 208
([`../docs/adr/disk-access.md`](../docs/adr/disk-access.md) §6, *Measured in a cloud container*; the owner's rig is row
216).** The server's read path has two fast paths ([`../docs/adr/disk-access.md`](../docs/adr/disk-access.md) §1):
`RWF_NOWAIT` serves a page-cache hit inline, and io_uring serves a tile's miss. A container can take either away
without an error. The fall is correct and slower:
the pool instead of the inline read costs **132.5 against 48.4 µs a frame**, every frame. The pool instead of the ring
costs **+106 to +138 % CPU per tile miss** in the agent container, and **ties** on the workstation (the ADR's §5). A fill
never builds a ring, so io_uring matters only to tile misses. In order of cost:

| setting | what it keeps | where it is lost | security cost |
| --- | --- | --- | --- |
| series on a bind mount or named volume (ext4, XFS) | `RWF_NOWAIT`: every warm frame inline | the image's own layer (overlayfs) and tmpfs refuse it | none |
| `seccomp=./seccomp-uring.json` | io_uring on a tile miss | Docker ≥ 25, Podman, containerd ≥ 2.0 refuse it by default | the kernel's io_uring surface, below |
| `memlock` sized to the rings, one uid per server | io_uring past ~1 000 rings | a uid's ~1 000th concurrent ring, host-wide | locked memory up to the limit |
| `nofile` ≥ sessions that miss + sockets | the ring's fd (two until row 250 dropped the eventfd) | the daemon's default, whatever it is | none |
| on an SELinux-enforcing host, `io_uring { allowed }` for the container's domain | io_uring on a tile miss | container-selinux grants it to no container domain: `EACCES` even under the profile (probed on Fedora 43, disk-access.md §6 *In a container*) | `label=disable` drops the container's SELinux confinement; a module granting that one permission to `container_t` (untried) reaches every container on the host |

**Verified on this host** (Docker 29.8.2, containerd 2.3.6, runc 1.5.1, Linux 6.18, cgroup v1, ext4). A static probe
(`io_uring_setup`, `_register`, `_enter`, then rings until refused, then `preadv2(RWF_NOWAIT)`), run as uid 10001 with
each setting alone. The server's own read-path tests ran under each profile too.

* **Storage.** A bind mount and a named volume (`/var/lib/docker/volumes`, ext4 here) honour `RWF_NOWAIT`. The
  container's layer (overlayfs) and `--tmpfs` refuse it (`EOPNOTSUPP`). This Containerfile `COPY`s the smoke series
  into `/studies` in the image's layer, where the fast path is lost; compose mounts `STUDIES` over it, which keeps it.
  The page cache is the host's, per inode, so folios are the underlying filesystem's (the folio count's findings,
  disk-access.md §6, hold as on the host, and held in a cloud container's bind mount and volume). The pages are
  charged to the container's memory cgroup: a tight `mem_limit` evicts
  the series inside it.
* **seccomp.** Under Docker's default profile `io_uring_setup` fails with `EPERM`. The server's read-path tests then
  pass with 6 of 29 skipped for io_uring, and 4 more where `/tmp` is the overlay layer. One failed: its ring assert
  lacked the skip its siblings have, fixed in `f3689796`. Under `seccomp-uring.json` all three calls work and 29 of 29
  run. `seccomp=unconfined` works too, and drops the whole filter: never use it.
* **memlock.** Rings are charged to the uid's locked memory against `RLIMIT_MEMLOCK` (kernel 6.18, `io_uring/memmap.c`
  and `rsrc.c`): **1 024 bare four-entry rings at 8 MiB, 512 at 4 MiB** (8 KiB each). The ADR's ~940 is the server's
  own ring. Three findings change the ADR's advice:
  * **The counter is per uid, host-wide.** While one uid-10001 container held its 1 024 rings, a second uid-10001
    container's first ring failed (`ENOMEM`), and a uid-10002 container got 1 024. Two servers on one host share one
    budget unless their uids differ.
  * **`--cap-add IPC_LOCK` does nothing for `USER 10001`.** Docker gives a non-root user no effective capabilities,
    so the probe got 1 024 rings either way. As root with `IPC_LOCK`, rings were bounded only by `nofile` (19 996).
  * **The exemption counts only in the initial user namespace** (`ns_capable_noaudit(&init_user_ns, CAP_IPC_LOCK)`).
    Rootless Docker, rootless Podman and `userns-remap` can never escape the limit, read from the source and not run.
  * **Not measured here:** raising the limit. This host refused it outright (`--ulimit memlock=` above 8 MiB failed in
    runc, and the host's own root cannot raise its hard limit). A daemon that may raise it passes `ulimits` through.
    Rootless, the ceiling is the daemon's own hard limit.
* **Hardening that costs the read path nothing:** `no-new-privileges:true` and `cap_drop: [ALL]` with the profile
  still give io_uring, `RWF_NOWAIT` and 1 024 rings. The server needs no capability (non-root, port 4433). Untried with
  the server itself: a read-only root, since the start script writes `/certs`.

**What the runtimes do by default**, read from their sources at the named commits:

| runtime | io_uring under its default profile | errno | since |
| --- | --- | --- | --- |
| Docker | refused | `EPERM` (`defaultErrnoRet: 1`) | 25.0: moby #46762, `891241e` (2023-11-02). Allowed from moby #39415 to 24.0.9. Docker 29.8.2 vendors `moby/profiles` `seccomp/v0.2.3` |
| containerd `RuntimeDefault` (Kubernetes) | refused | `EPERM` | 2.0.0: containerd #9320, `a48ddf4a` (2023-11-02). The 1.7 line (1.7.36) still allows it |
| Podman, CRI-O (`containers/common`) | refused | `ENOSYS` (`defaultErrnoRet: 38`) | `v0.40.1`: `399bd59e` (2021-06-16) |
| Kubernetes with no `seccompProfile` | the pod is `Unconfined` unless the kubelet sets `seccompDefault: true` | — | kubelet configuration; not run here |
| any, kernel ≥ 6.6 | `kernel.io_uring_disabled=2` refuses everyone, `=1` all but `CAP_SYS_ADMIN` and `kernel.io_uring_group` | `EPERM` | host-wide; a container cannot change it (`io_uring/io_uring.c`, `io_uring_allowed`) |

**Why they refuse it, and what allowing it costs.** Both runtimes cite Google's kCTF report (2023-06): 60 % of its
kernel-exploit submissions used io_uring, and so did every one that bypassed its mitigations. Google disabled io_uring
on ChromeOS and on its production servers, and Android's seccomp filter keeps it from apps. The profile here allows
the three calls and nothing else (`seccomp-uring.sh` diffs it against the pinned default). But seccomp cannot see the
operations a ring runs: open, socket and connect run without a system call the filter could judge. So allowing
`io_uring_setup` gives code that already runs in the container the whole io_uring interface and its kernel bugs. It
narrows nothing about the server's own ring. The trade is that exposure against tile misses through the pool, which
are free on the workstation and up to +138 % CPU in the agent container. **The owner took it on 2026-10-14** (queue
row 231), on row 208's reading in a cloud container: the ring on 84 of 84 cold passes, a cold 32 kB tile 28.8 against
19.1 µs and ×0.67 the CPU, a tie at 163–503 kB ([`../docs/adr/disk-access.md`](../docs/adr/disk-access.md) §6). P0
still decides whether the ring earns its keep on the target. *Corrected 2026-10-14:* this paragraph called the profile
the owner's call and said `compose.yml` does not load it; it does since row 231.

**What `compose.yml` gives the server** (`docker run` takes the same as `--security-opt` and `--ulimit`):

```yaml
  server:
    security_opt: ["seccomp=./seccomp-uring.json"]   # relative to compose.yml
    ulimits:
      memlock: "${MEMLOCK:-67108864}"   # 64 MiB: ~7 500 rings at 8.7 KiB, for this uid
      nofile: "${NOFILE:-65535}"        # ≥ sessions that miss + sockets
```

**A CPU limit.** `cpus: "${SERVER_CPUS:-2}"` on `server` caps it at that share of the host's cores, a CFS quota
(`docker run --cpus`), kept at the owner's ask (2026-12-15). **Keep 2, raise it per host where more readers fill at
once** ([`../docs/deploy/evidence/cpu-quota.md`](../docs/deploy/evidence/cpu-quota.md), theory on measured costs, no
run under the quota): it changes nothing below 2 cores of demand; 2 cores hold about 7–10 fills at once at a 103 Mbit/s
link on the default transport, 3–5 at 218 (*derived*); past them the server runs as a 2-core machine, with at most one
pause of every session at a 100 ms period's end, under 50 ms on a 4-core host. The server sizes nothing to the core count but tokio's worker threads, and tokio takes that count
from `std::thread::available_parallelism` (tokio 1.53.3 `src/loom/std/mod.rs`, unless `TOKIO_WORKER_THREADS` is set),
which reads the quota: "Returns cgroup CPU quota in core-equivalents, rounded down" (Rust 1.97.0
`library/std/src/sys/thread/unix.rs`). *Measured 2026-12-16* (a probe built on tokio 1.53.3, Docker 29.9.3, cgroup v1,
a 4-core cloud container, interleaved): 4 workers with no limit, 2 under `--cpus 2`, 1 under `--cpus 1.5` and `--cpus 1`.
So the threads match the quota, rounded down, and no setting needs changing. Not run: the server's own image under
`compose up`, and any load against the limit; a deploy's `cpu.stat` (`nr_throttled`) is the check.

A daemon that cannot raise a limit refuses the container at start (`error setting rlimit type 8: operation not
permitted`): set `MEMLOCK` and `NOFILE` to what it allows, and the banner's `read_ring=` still says whether a ring is
built. **One uid per server:** the `memlock` counter is the uid's, host-wide, so two of these servers on one host share
64 MiB unless one is built with another uid. `no-new-privileges:true` and `cap_drop: [ALL]` cost the read path nothing
with the profile (the probe above), and are not set: untried with the server itself.

**Verified through the image** (row 231, on the host above). `compose up` from the repository's root, so the profile's
path resolves against `compose.yml`: the banner says `read_ring=available`, and the server's `/proc/<pid>/limits` hold
the limits given, under `Seccomp: 2`. Mutated, the same `up` with `security_opt: !reset []` says
`read_ring=refused (io_uring setup: Operation not permitted (os error 1))`. The server's 30 store and read-path tests
(`media::`), built on the image's Debian and run in it as uid 10001 with `/tmp` on ext4: **30 of 30 run under the
profile; under Docker's default, 7 skip** for io_uring. This host's daemon holds hard limits of 8 MiB and 20 000 and
cannot raise them, so the defaults were refused at start; it ran with `MEMLOCK=8388608 NOFILE=20000`. **Not run here:**
64 MiB and 65 535 themselves.

Kubernetes (not run here): copy the profile to each node's `/var/lib/kubelet/seccomp/`, and set
`securityContext.seccompProfile: {type: Localhost, localhostProfile: seccomp-uring.json}`. Kubernetes has no
per-pod `ulimit`, so `memlock` is the node runtime's. Podman: `--security-opt seccomp=deploy/seccomp-uring.json`;
rootless Podman 5.8.4 accepts it, and on its SELinux-enforcing host the ring then needs the row above
(`docs/adr/disk-access.md` §In a container). The rest of rootless podman: §Run it *With podman, rootless*. `seccomp-uring.json` is Docker's Apache-2.0 profile with one
entry added. `seccomp-uring.sh` writes it from the pinned, checksummed fetch, and `--check` says whether it is
current (a changed entry and a wrong checksum each failed it). Regenerate it when the pinned Docker moves.

**Which path is live.** The startup banner says `read_fast_path=preadv2` or `pooled_pread`, and `read_ring=available`
or `read_ring=refused (<why>)` from one ring built and dropped at start (15.6 µs; row 231). A tile session still tries
`io_uring_setup` once on its first miss: a ring the probe got can still be refused later, past the `memlock` budget.
The first refusal warns `io_uring refused; tile misses go to the pool (warned once)` with its errno, once per process;
every refused session's line says `ring=false`. `/proc/1/limits` inside the container is the
server's (with no `ulimits` set they are the daemon's). **Proposed, not built:**

* the `memlock` limit beside `read_ring=`, and sessions that start with the pool when the probe was refused, so none
  of them tries `io_uring_setup`. *Corrected 2026-10-16:* this also promised the per-session warning would go; row 254
  made it once per process instead.
* the same probe in `check-fastpath`, shipped in the server image, so `docker compose exec server check-fastpath
  /studies` gates a rollout: 0 with both fast paths, 1 with either lost. *Corrected 2026-12-22:* this read as if
  `check-fastpath` shipped there; it is built from `tools/check-fastpath` and run from a checkout, and the server image
  copies only `series-server` and `series-probe`. Shipping it is part of the proposal.
* compose's health check stays blind to the fast paths. A slow path is not an unhealthy one, and failing it would hold
  `web` from starting. *Corrected 2026-12-06:* it read "stays the transport file"; it is now §Health's handshake.

## Health

compose's healthcheck runs `series-probe` in the server's container every 2 s: a QUIC handshake to the server's own
address on the ALPN `wt-pacs-probe`, trusting only the certificate `server-start.sh` links at `/certs/serving.pem`
(minted or supplied, so a 90-day certificate passes too), 1.5 s to finish. An unspecified address (`PUBLISH_ADDR=0.0.0.0`) is
dialled at the loopback of its family, since no packet can be sent to it. The server answers it by completing the
handshake and closing, with no log line. Before 2026-12-06 the check was `test -s` on the transport file, which a hung
server passes.

* **What it proves**: the UDP socket takes datagrams, quinn's endpoint and the accept loop run, a spawned task runs,
  and TLS signs with the served key. `server/tests/probe.rs` stops a real server (SIGSTOP): the probe fails within its
  timeout and passes once the server resumes (*measured*, one cloud container). In the image (`compose up server`,
  Docker 29.9.3, 2026-12-06): healthy 4 s after start, with the minted certificate and with a supplied 90-day one;
  the server stopped by SIGSTOP from the host, unhealthy after 53 s and never restarted; resumed, healthy in 3 s; the
  server's log unchanged across the probes.
* **What it misses**: the frame path (store reads, `io_uring`, a session stuck mid-serve), WebTransport's HTTP/3 layer,
  the WebSocket listener, and the port as seen from outside (the published port, a firewall): §The checks from outside.
* **What it costs** (*derived*): one handshake, a few kB on loopback, and a process start every 2 s; nothing logged.
* **What restarts an unhealthy server: nothing, today.** Docker's restart policies key on the container's exit:
  "on-failure[:max-retries] Restart the container if it exits due to an error, which manifests as a non-zero exit code"
  and unless-stopped is "Similar to always , except that when the container is stopped (manually or otherwise), it isn't
  restarted even after Docker daemon restarts" (docs.docker.com, *Start containers automatically*, read 2026-12-06); no
  policy names health. Health is "initially starting. Whenever a health check passes, it becomes healthy (whatever
  state it was previously in). After a certain number of consecutive failures, it becomes unhealthy" (*Dockerfile
  reference*, HEALTHCHECK, same date): here 15 failures, each 2 s after the last one's 1.5 s timeout, 53 s measured. Unhealthy shows in `docker compose ps` and holds `web`'s
  first start, and that is all. A restart needs a watcher; the options, none built: (a) the start script runs the probe
  beside the server and kills it after N failures, so `restart: unless-stopped` brings the container back (no socket,
  a few lines of shell); (b) a host timer that restarts what `docker ps --filter health=unhealthy` lists; (c) a
  watcher container holding the Docker socket, which is root on the host. (a) is the smallest.

## Visit reports

The server keeps them; nginx only serves the page ([`../docs/adr/telemetry-in-production.md`](../docs/adr/telemetry-in-production.md)
§10). Kept unless `VISIT_REPORTS=0` is set for the `server` service (unset, empty or `1` keep them; any other value stops the
container at its start, naming it), and only on a certificate the browser trusts, one at `/supplied`: a beacon cannot pin a hash.
Where kept, `server-start.sh` passes `--reports /reports` and writes `reports_url` into each transport file, so the list offers its
*telemetry* box and the page asks each user once whether to send telemetry; each report a user chose to send (or a page opened with
`?telemetry=1` sent, a lab run's) is one line of `/reports/visits-<UTC date>.log` on the `visit-reports` volume, which outlives the
container made anew. With no `reports_url` the page offers telemetry nowhere: the list shows no box, the viewer no question, and
`?telemetry=1` typed by hand shows its panel and no box that claims to send. A line: `{"at": "<UTC second>Z", "report": "<the report as
sent, a JSON string>"}`, no address. What a report holds: the ADR's §8.

**Where the page sends it.** On the host's network (`deploy.sh`'s two files) to the server's own TCP 4433, `https://DOMAIN:4433/visit-report`;
with `WT_PORT=443` to `https://DOMAIN:4433/id/visit-report`, where the WebSocket goes, which the page's `connect-src` names from
`WS_URL` (§The WebSocket on 443). Published (`compose.yml` alone) through nginx's `/id/` tunnel on 443, which hands it on unread. A
reader whose network lets only TCP 443 out sends nothing to 4433: on the host's network their report, a failed dial's included, is not
received. **`WEB_HOST_NETWORK=1` in `deploy/.env`**, off unless set, gives them 443: `deploy.sh` adds `compose.web-host.yml`, which puts
web on the host's network too, binding 443 on `PUBLISH_ADDR` (`TLS_ADDR`) and tunnelling `/id/` to the server's `PUBLISH_ADDR:4433`,
and names the WebSocket and the report on `wss://DOMAIN/`; web then shares the host's network, its loopback included. ufw already
allows TCP 443. Not run on a host (*derived*: nginx dials an address with no resolver, Docker's `127.0.0.11` being absent off the bridge).

What the server takes (`server/src/transport/reports.rs`): a `POST` on any path of the WebSocket's listener, its body at most 16 KiB
(a report without the reader's steps is about 1 KiB, a step about 15 bytes, and the page cuts its steps to fit), with no `Origin` or
one of the page's own host (`--allow-origin` when listed), at most one each 30 s from one address after a burst of 5 (an IPv6 one by
its /64), every request counted. It keeps a body only if it parses as a JSON object of `schema` 1 to 6 whose `from`, if any, is `user`
or `team`, and answers 204 either way (413 too large, 403 another site, 429 too fast, 503 past the day's cap or a full queue).
**The worst case a day is the cap, 64 MiB a file**, past which a report is answered 503 and not kept: about 2 000 lines at the widest,
32.8 kB (measured, `lab/visit-report/rows/check-1224-in-server.txt`). A flood spends the day's cap, and the reports after it are lost
that day. Behind nginx's tunnel (`compose.yml` alone, `--websocket-behind-proxy`) a report's address is the one nginx names in
`X-Real-IP`, as the WebSocket's admission counts it, and a report naming none is answered 400. With `WEB_HOST_NETWORK=1` the server's
TCP 4433 is on the host's address, where a reader could name any address it liked, so the flag is off and every tunnelled reader's
report and WebSocket count as nginx's one address: the per-address rate and bound are host-wide there.

```bash
docker compose exec server sh -c 'cat /reports/visits-*.log' | jq -r .report | jq .   # read
docker compose exec server sh -c 'cat /reports/visits*.log' | python3 -I deploy/visit_devices.py   # readers' visits by system and engine
```

The second counts visits, not readers (a report carries no reader's id): [`../docs/app/evidence/readers-devices.md`](../docs/app/evidence/readers-devices.md) §Our own readers says what it can and cannot tell.

A day's file is closed at midnight UTC and never written again; nothing removes one. **`visits.log`**, nginx's before the change
(lines of the same shape, `at` written `+00:00`), stays where it was, never opened by the server: read it with the day files.

**Changing over a host that ran nginx's receiver:** `deploy.sh` with a commit of this change. It hands the volume's folder to the
server's user (10001) before the start, the folder alone, so `visits.log` stays nginx's and the images before still write it on a
rollback; the volume, its name and `VISIT_REPORTS` in `deploy/.env` carry over unchanged. A page loaded before it asked nginx with a
`GET /visit-report`, now answered 404, so it offers nothing and sends nothing; one open across the restart that had already offered
sends its next report to nginx, which answers 404, and that report is lost (*derived*).

## Open

| what | why it matters | what would close it |
| --- | --- | --- |
| ~~rootless podman~~ *closed 2026-11-09* | the brief's first runtime is unchecked | closed: build, `up` and the page check on a host with it, and what differs from docker: §Run it *With podman, rootless* |
| io_uring on an SELinux-enforcing host | the profile is not enough there: `EACCES` (§Container settings) | the owner's call: `label=disable` or a policy module granting `io_uring { allowed }`; neither ships. The module's source is [`wtpacs_io_uring.te`](wtpacs_io_uring.te) (row 262, untried); `lab/scripts/workstation_run.sh` tries `label=disable` on such a host and prints the root steps that load the module |
| ~~a stale server binary~~ *closed by row BUILDCACHE, 2026-10-15* | the build stage's `target` cache mount is shared by every build on the daemon; cargo trusts mtimes, so a tree whose sources are older than the cache's last build ships the old binary, silently (row 231: its `read_ring=` line was missing until the sources were touched and the build ran with `--no-cache-filter build,server`) | closed: the build touches every source it copied before `cargo build` (§5), proved in §Verified *Row BUILDCACHE* |
| the deploy agent on a real host | `deploy/agent.py` is shown against a local origin alone (§Deploying from a session) | a local session installs it on the demo host and answers one request |
| studies by name | one server serves one series (`SERIES`) | a study manifest, proposed in `docs/FIXTURES.md` §From DICOM |
| HTTP/3 for the page (the `dns-prefetch` to the transport's origin: done, §Container settings *The transport's hint*) | it takes a round trip off a cold open ([`../docs/ARCHITECTURE.md`](../docs/ARCHITECTURE.md) §What production adds) | nginx's QUIC listener |
| the image builds its own `session.js` | the committed one is pinned and the gate's rebuild reproduces it, yet the `bundles` stage still runs `npm ci` and builds it | the web stage copying the committed file, so the stage needs no npm: proposed, not done |
| ~~the decoders are built on the host~~ *closed by decision D2, 2026-10-21* | the image checks them against the manifest but does not make them | closed: they are committed, and the gate rebuilds them and compares (§Run it) |

**A measurement flag.** Page-load timing is part of the page clock. A comparison spanning a switch from one host
to the other is not comparable across it: take a before and after in one interleaved run.
