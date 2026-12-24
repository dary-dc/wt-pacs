# The deployment from zero: what it must do, what it is, what it could be

A reading, 2026-12-23, at `claude/release-v0` `d38be878b`. Nothing is built or changed. **Decides:** which
simplifications are proposed to the owner. Labels: *measured* (a run, a CI log, a registry manifest), *counted* (files and
lines read here), *sourced* (a project's own page, quoted in [`survey.md`](deploy-from-zero/survey.md)), *theory* (derived,
not run). The piece-by-piece count with its file:line evidence is [`inventory.md`](deploy-from-zero/inventory.md).

**Decided (the owner, 2026-12-23):** the static files and the transport stay **two programs**, nginx for the first. Each
has its own request pattern (static files once a visit, frames throughout); nginx is one part less to look after; the
static side can later sit in front (a balancer or another host) with several transport servers behind. So one binary for
both, A and C below, is **set aside**; it comes back if the separation costs a reader something nginx cannot give. What
is compared now is D and B with nginx (§3), what a host holds (§6), several transport servers (§7), and the server's
image alone beside a host's own nginx (§8).

## 1. The need

What a deployment must do, each item traced to who asked. Where the owner asked, the date is the owner's; "a brief" is a
coordinating session's text, "a review" a review's finding: neither is the owner's word.

**For a reader**

| # | must | who asked |
| --- | --- | --- |
| R1 | the page over HTTPS: WebTransport and cross-origin isolation need a secure context | a brief (Oct) |
| R2 | no plain-HTTP copy of the page; HSTS | a review, then a brief |
| R3 | only credited series under an attribution licence | the owner, 12-16 |
| R4 | several series from one host, listed at `/` | a brief, 12-03 |
| R5 | the transport on the host's network, no userspace hop | the owner, 12-01: "**The deploy uses the host network.**" |
| R6 | a network that drops UDP still gets the images (WebSocket) | the owner made the WebSocket selectable, 12-01 |
| R7 | a fast first visit (ECDSA certificate; HTTP/3 and the dial hint open) | design ([`ARCHITECTURE.md`](../ARCHITECTURE.md) §What production adds); which to take is the owner's |
| R8 | after an update, old modules may run; no `no-cache` on modules | the owner, 12-18 |
| R9 | a renewal drops no reader longer than the re-dial budget | a brief |
| R10 | only the product's own page may dial the server (origin check) | a review, then a brief |
| R11 | no other site embeds the page (`frame-ancestors 'none'`) | the owner, 12-15 |
| R12 | admission: 256 sessions, 16 an address; a CPU limit | the owner, 12-15 |
| R13 | telemetry by the reader's yes alone; every report kept, copied off the host | the owner, 12-18 |

**For whoever runs the host**

| # | must | who asked |
| --- | --- | --- |
| H1 | run unattended, from this tree alone | the owner, 10-03: "keep `deploy/` and make it work" |
| H2 | one command a deploy | the owner, 12-16 |
| H3 | roll back by itself on a failed start or check | a brief, under H2's yes |
| H4 | set a host up once, idempotently | a brief, under H2's yes |
| H5 | renew the certificate without hand work | a brief |
| H6 | deploy only reviewed commits, from `main` | the owner, 12-16 and 12-20 |
| H7 | the host never builds; it runs the images CI built for the commit | a design (unmerged), a brief |
| H8 | a session deploys without the host's address or keys (the deploy agent) | the owner, 12-16 |
| H9 | a commit is judged by its own checks | the deploy session, at the owner's word, 12-18 |
| H10 | ARM64 hosts as well as x86-64 | the owner, 12-16; the demo host is x86-64 (12-17) |
| H11 | io_uring allowed by a narrow seccomp profile | the owner, 10-14 |
| H12 | non-root, pinned bases, restart on crash, health check | a brief |
| H13 | a probe that catches a hung server, and something that restarts it | a brief; the restarter is not built |
| H14 | dev and prod images both kept | the owner, 12-15 |
| H15 | an operator's README, one screen first, followable by someone new | a brief, a review |

**Asked by nobody, present anyway** (*counted*): the `pair` profile's second server; Kubernetes notes; a server compiled
outside the image (`Containerfile.prebuilt`, `build-arm64.sh`); an untried SELinux module; rootless podman notes the
scripts do not support. **Asked by nobody, absent:** an update that keeps sessions (every deploy recreates the
containers), a backup of the series or the host's settings.

## 2. Today, counted

```
 reader ──TCP 443──▶ web: nginx (TLS, HTTP/2, static page, headers, gzip, visit reports) ─┐ shared volume:
        ──UDP 4433─▶ server: series-server (WebTransport)                                  │ transport file
        ──TCP 4433─▶ server: the WebSocket fallback                                        ┘
 host: docker + compose, certbot + its timer (TCP 80), a renewal hook, firewall rules, a git clone, .env
 CI:   one workflow builds prod + dev images, amd64 + arm64, and pushes them by commit
```

| kind | count today (*counted*) | of which the product deploy uses |
| --- | --- | --- |
| containers | 3 (`server`, `web`, `exact`) | 2 (`exact` only under the `pair` profile, which `deploy.sh` never passes) |
| images pushed per commit | prod server, prod web, their `-dev`, `server -stats`; each for amd64 and arm64 | 2 |
| processes on the host | dockerd, `timeout` → `series-server`, the probe every 2 s, nginx (master + workers), certbot's timer | all |
| ports open | TCP 80, 443, 4433; UDP 4433 | all (80 for the certificate only) |
| files on the host outside the images | the clone, `.env`, the certificate pair, the studies, the renewal hook, firewall rules, 3 volumes | all; the agent's 4 files are not installed |
| scripts and config in the deploy path | 18 files, **858 lines** (tests aside; the 17 summed in `inventory.md` §1e and `seccomp-uring.sh`'s 18), plus an 885-line README; the 883-line seccomp profile is generated by that script, so it is not counted as upkeep | — |
| secrets | the TLS key, certbot's account, CI's registry token, an optional build CA | — |
| manual steps, first deploy | 12 steps (`inventory.md` §2, rows 0–11), 11 by hand: host, DNS, provider rules, install docker/certbot/git, clone, `host-setup.sh`, certbot, `host-setup.sh` again, copy the studies, `deploy.sh <commit>`, browser checks; CI's build is the one automatic step | — |
| manual steps, second deploy | the merge, then `deploy/deploy.sh <commit>` on the host (and a workflow re-run when a push fails) | — |

**Time and bytes.** CI's image workflow, 20 green runs 12-16 to 12-23: **290–401 s, mean 337 s** (*measured*, Actions API);
the dev images add 45–90 s per platform. `deploy.sh` on a host: *not measured*. Pull, from the registry's manifests of
`d38be878b` (*measured* once, compressed): a first deploy **about 63 MB** (server 36.3, web 26.6, amd64); a second deploy
**about 7.7 MB** of new layers, and the same seven layers differ against two older commits, so CI's builds give new
digests every run (*measured* once, not timed). The clone: 77 MB of objects in 15.2 s (README, one cloud container).

**What breaks without each piece**, in short (the full table: [`inventory.md`](deploy-from-zero/inventory.md) §1):
nginx is the only thing that serves the page, the modules, the metadata and the transport file, and it terminates TLS
for them; the server serves nothing over HTTP (no `Content-Type` anywhere in `server/src`). The server reads its
certificate once at start, so a renewal restarts it (`renew.sh`). The `timeout` wrapper exists for a self-minted
certificate only. The shared volume exists because `deploy/server-start.sh:25-32`, in the server's container, writes the transport file
that nginx serves; the server itself writes nothing there.

## 3. Options, from zero

What decides between them (*theory* where not marked):

* **The first visit.** Measured on the product's viewer, fixtures below: today the page costs 4.0 round trips, config 8.0,
  the dial about 7.05. An HTTP/3 page with an HTTPS DNS record (`alpn=h3`) saves **−0.99** on the page and **−1.01** on the
  config, every paired round; the first picture's gain is not established (5 of 7 at 160 ms). The transport on UDP 443
  under the page's name saves **−1.01** on the dial, because a dial to 4433 asks the resolver one more name,
  `_4433._https.<name>` (RFC 9460 §2.3, §9.1); a `dns-prefetch` hint ties it (**−0.98**, 7 of 7)
  (the transport's evidence pages first-visit-round-trips and udp-443, open in PRs 704, 733 and 727, not on this branch; fixtures: one 4-core container,
  a stand-in resolver adding one round trip a query, headless Chromium, cold profile, 7 interleaved rounds, a fair link of
  20 Mbit; no real resolver, network, phone or other browser).
* **The port conflict.** nginx's HTTP/3 and the transport cannot share UDP 443 on one address: the kernel spreads
  datagrams by hash, not by connection (*derived* from socket(7) `SO_REUSEPORT`, udp-443, provisional). So with two
  processes the page's HTTP/3 and the transport on 443 exclude each other; udp-443 gives 443 to the page.
* **nginx cannot carry WebTransport.** Its HTTP/3 module is "experimental, caveat emptor applies"; its proxy speaks
  HTTP 1.0, 1.1 and 2 to a backend; on WebTransport its team wrote "We currently do not have near term plan to support it
  but plans change" (*sourced*, survey §5, a forum reply, not its docs). Whatever the option, UDP reaches the Rust server
  directly.
* **What comparable servers ship** (*sourced*, survey §1–§3, §6–§7): Caddy, MediaMTX and the Media-over-QUIC relay each
  ship **one binary**, with a systemd unit as the documented production path and a container image beside it. The relay,
  the nearest to this server, does no ACME: "Get a publicly trusted certificate from an external client or certificate
  manager", and "Certificate files are watched and reloaded for new connections". Caddy does ACME in-process (HTTP and
  TLS-ALPN challenges on by default) but serves no WebTransport. OHIF ships static files for any web server, today's
  pattern; Dicoogle one `java -jar` with its web page inside.

### A. One binary: page, series and transport (TCP 443 and UDP 443)

**Set aside by the owner, 2026-12-23** (§Decided). Its goal: the fewest pieces, and both first-visit gains with no hint.
What brings it back: a reader cost the two programs cannot remove, such as the page and the transport needing one
connection. The reading below is kept as written.

*How:* `series-server` also answers HTTPS: HTTP/1.1 and HTTP/2 on TCP 443 (rustls, already a dependency) for the page,
the modules, the metadata and the transport file, and HTTP/3 on UDP 443 for the same files and for WebTransport, from one
QUIC endpoint. The WebSocket moves to TCP 443 under a path. The page's files are a folder beside the binary or embedded
in it. Headers (HSTS, COOP/COEP/CORP, CSP, `no-cache` on HTML and JSON), the visit-report receiver and its limits, and
precompressed files replace nginx's. The certificate: certbot's files watched and reloaded (the relay's way), or ACME
in-process by TLS-ALPN-01 on 443 (`rustls-acme`: "TLS-ALPN-01 OR HTTP-01", *sourced* §8).

*Pieces left:* one process, one port number (TCP and UDP 443), one certificate, no shared volume, no transport file to
hand over, no TCP 80 if ACME is in-process. *Loses:* nginx's separation (an HTTP parsing bug shares the process that reads
the series); what nginx does today becomes product code to write and test: the headers (HSTS, COOP/COEP/CORP, the CSP),
MIME types, the `/` rewrite to the viewer or the list, gzip or precompressed files, `no-cache` revalidation for HTML and
JSON, and the visit receiver's foreign-Origin 403, 16 KiB body cap, two rate limits and automated-visit filter
(`deploy/nginx/wt-pacs.conf.template`, `visit-report.conf`, *counted*). Not needed: `Range` (the client sends none,
*counted* in `client/`). The TLS listener on TCP exists already ("Binds TCP on the QUIC endpoint's port number",
`server/src/transport/websocket.rs:73`), so the WebSocket on 443 costs nothing more. The gate's `check_equivalence.sh`
compares nginx's image against `dev-server.py`; under A it would be pointed at the new server instead. *First visit
(theory):* the HTTP/3 page and the transport on 443 under one name stop excluding each other, so the page's −1 and the
dial's −1 come together, with no hint and no second port; whether Chromium pools the WebTransport session onto the page's
connection is not known here. The WebSocket on TCP 443 reaches networks that open only 443 (their share: no source).
*Updates:* a restart drops every session, as today. *Renewal:* today's restart. A reload with no restart is open to every
option, not A alone: the server owns its `quinn::Endpoint` (`server/src/transport/server.rs:277-297`) and quinn 0.11 has
`Endpoint::set_server_config` (*theory*; nothing built). *Several hosts:* each needs its certificate; ACME in-process
needs each host reachable on 443 under its name.

**Can the transport's library serve the page over HTTP/3? No, as it stands** (*read*, `wtransport` 0.7.2 from crates.io,
the version and checksum `scripts/patch_crate.sh` builds; re-read 2026-12-23):
* `wtransport-proto-0.7.2/src/session.rs:225-231`: a request whose `:method` is not `CONNECT` fails with
  `HeadersParseError::MethodNotConnect`.
* `wtransport-0.7.2/src/driver/mod.rs:608-614`: `Err(HeadersParseError::MethodNotConnect) => { stream
  .stop(ErrorCode::RequestRejected.to_code()) .expect("Stream not already stopped"); return Ok(()); }`. A `GET` is reset
  inside the driver with H3_REQUEST_REJECTED; the application never sees it.
* `wtransport-0.7.2/src/endpoint.rs:621-633`: accepting a connection waits for a session, so a connection that carries
  only `GET`s never reaches the application.
* Both the page and WebTransport use ALPN `h3` (`wtransport-proto` `WEBTRANSPORT_ALPN = b"h3"`), and the driver takes
  the connection's control streams (`driver/mod.rs:330-358`), so a second HTTP/3 stack cannot sit beside it on one
  connection.

*Theory:* an HTTPS record or `Alt-Svc` that advertised h3 at this endpoint unchanged would have every page request
refused. Three routes for the page:

| route | cost (*theory*) | first-visit gains kept (each *measured* apart) |
| --- | --- | --- |
| 1. a second patch to `wtransport`, which is already patched (`Cargo.toml:56`): at `driver/mod.rs:610` hand a non-CONNECT request stream to the application, and let a connection be accepted with no session | about 60–100 lines of patch, plus the server's route table and responses (the crate's `Headers::generate_frame` already encodes headers); a spike decides | page −0.99, config −1.01, dial −1.01 |
| 2. replace `wtransport` with `h3` and `h3-webtransport` | the costliest: the server's session code moves to another API and the 140-line settings patch is ported; their maturity is not read here | the same three |
| 3. the page on TCP 443 only (HTTP/2; no h3 advertised), the transport on UDP 443 | no patch | dial −1.01 only; loses the page's −0.99 and the config's −1.01, so a first visit is worse than D's |

*Pros:* the fewest pieces of any option; with route 1 or 2, the only one that takes both measured first-visit gains
without a hint. *Cons:* the most product code; route 1 is a patch the repository keeps on its own.

### B. The binary under systemd, no container

*B with A* is set aside with A; *B with today's nginx*, the two programs as plain services, is one of the two compared.

*How:* CI publishes the binary (amd64, arm64) and the page's files by commit; `deploy.sh <commit>` fetches them into
`releases/<commit>/`, points `current` at it, restarts the unit, runs the same checks, and points back on failure. The
unit gives what the containers give today: `DynamicUser=` or a fixed user, `AmbientCapabilities=CAP_NET_BIND_SERVICE` to
bind 443 without root, `SystemCallFilter=`, `CPUQuota=` for R12's limit, `LimitMEMLOCK=` and `LimitNOFILE=`,
`Restart=on-failure` (*sourced*, survey §9; MediaMTX's documented unit uses `DynamicUser=yes`). Two variants: with A
(one binary, one unit), and with today's nginx (two units, below).

*B with A, pieces left:* the binary, its files, one unit, certbot or ACME, the firewall. Docker, compose, the registry
pull, `:previous` tags, `seccomp-uring.sh` and its generated profile go. *Loses:* the image's pinned userland, unless the
binary is built static: one advocate for this option built the server for `x86_64-unknown-linux-musl` with no code change,
a 6.3 MB static binary that served the smoke series (its report, one build in one x86-64 container, not rerun here; the
frame path, io_uring at run time and arm64 not run). Rootless podman (unsupported today anyway). *The hang (H13):*
compose cannot restart a hung container (`deploy/README.md` says so); systemd can, through `WatchdogSec=` with
`sd_notify`, or a timer running `series-probe || systemctl restart` (*theory*), so B is where H13's restarter is native.
*Updates and rollback:* a symlink swap, as quick as an image tag swap (*theory*). *Several hosts:* the same fetch by
commit. *First visit:* unchanged by itself; A's routes decide it. *Pros:* the fewest moving parts on a host; no
container runtime to install. *Cons:* H7's "images CI built" becomes "files CI built"; the dev and prod images (H14)
still exist for the lab, so CI keeps building them.

*B with today's nginx (two units).* The host's nginx serves the page with D's HTTP/3 and the HTTPS record; the server's
unit serves the transport on 4433 with the `dns-prefetch` hint; the transport file sits in a directory under `/run`
instead of a shared volume. No product code, and not waiting on A's routes. *Pieces left:* two units, nginx's site
files, the binary and the page's files by commit, certbot, the firewall. Docker, compose (113 lines), `push-image.sh`,
`seccomp-uring.sh` and its profile, and the shared volume go. *Loses:* nginx pinned by digest in an image; its HTTP/3
then depends on the host's nginx package having the module and a version that serves it (*theory*). *First visit:*
D's, page −1 and dial −1 (each *measured* apart, not together). *Hang, rollback, renewal:* as B with A, renewal a
restart. *Pros:* D's gains without a container runtime; H13's restarter native. *Cons:* `deploy.sh` and
`host-setup.sh` rewritten for units; the nginx site leaves the image the gate checks with `check_equivalence.sh`.

### C. One container (nginx and the server in one image)

*How:* both processes in one image; no supervisor is needed: an entrypoint starts both and exits with `wait -n`, and
`restart: unless-stopped` restarts the container (*theory*, a script of about 10 lines). *Pieces left:* one service,
two processes, the same ports. It drops the `web` service, the `transport` volume and its mounts, `depends_on`, one
image stage and one image name per variant: about 40 lines (*counted* in `deploy/compose.yml` and `Containerfile`).
**Set aside** (here, and by the owner's decision, 2026-12-23). Its goal: fewer containers. Its reason: what it costs is not a supervisor but a server and nginx under
one CPU cap and one seccomp profile, mixed privilege in one container, and nginx restarted on every server restart;
against that, about 40 lines. What brings it back: a host that can run only one container.

### D. Today's two containers, fewer pieces

*How:* keep nginx and the server; remove what the product deploy does not use (§4); add HTTP/3 to nginx for the page
(the image's nginx 1.29.8 is built `--with-http_v3_module`, *measured* with `nginx -V`) with the HTTPS DNS record, and
keep the transport on 4433 with the `dns-prefetch` hint (PR 737) — the design the first-visit page names as
likely, **not yet measured together**. *Pieces left:* 2 containers, 2 images, ports TCP 80/443/4433 and UDP 443/4433.
*Loses:* no feature it has today. *Adds:* a UDP 443 parser nginx calls experimental; a provider rule for UDP 443
(today's step 2 opens UDP 4433 only); an HTTPS DNS record; and an HTTP/3 check, which nothing does today: the checks
look for `HTTP/2 200` (`deploy/deploy.sh:28`), and a broken QUIC listener goes unseen because browsers fall back to
TCP. The page's QUIC passes through Docker's published-port path: its cost is *not measured*. *First visit:* page −1
and dial −1 (each *measured*, not together). *Renewal, updates, several hosts:* as today. *Pros:* smallest change;
each piece already reviewed. *Cons:* the most pieces of any option kept; the WebSocket stays on TCP 4433.

### Side by side (*theory*, from §2's count)

| | processes on the host | open ports | deploy-path lines (*theory*) | first-deploy steps (*theory*) | first visit vs today |
| --- | --- | --- | --- | --- | --- |
| today | dockerd, nginx, server, probe, certbot | TCP 80, 443, 4433; UDP 4433 | 858 (*counted*) | 12, 11 by hand (*counted*) | — |
| A in containers | dockerd, server, probe, certbot | TCP 80, 443; UDP 443 | about 470, plus the server's new HTTP code | 12; 10 with ACME in-process | route 1 or 2: page −1, dial −1; route 3: dial −1 |
| A + B | server, (certbot) | TCP 443; UDP 443 (+80 with certbot) | about 200, plus the same | 12; 10 with ACME in-process | as A |
| B with nginx | nginx, server, certbot | TCP 80, 443, 4433; UDP 443, 4433 | about 550–650 | 12 | page −1, dial −1 with the hint |
| D | dockerd, nginx, server, probe, certbot | TCP 80, 443, 4433; UDP 443, 4433 | about 795–810, plus a few lines of HTTP/3 | 12, with two more items in steps 1–2 and an HTTP/3 check owed | page −1, dial −1 with the hint |

The line counts are estimates of what each would remove from §2's 858 (nginx's 183 lines, the compose files' 113, the
Containerfile's 103, the image workflow's parts; for D, §4's 50–64 lines that fall inside the 858), not a design written
out. Of today's 12 steps, 8 do not depend on the option: the host, DNS, the provider's rules, the clone, copying the
series, CI's build, `deploy.sh`, the browser checks. The others (installing, `host-setup.sh` twice, certbot) change
little. Renewal is a restart in every row today; a reload with no restart is open to each (A's paragraph).

**The two that keep two programs, side by side** (*theory* unless marked; A, A + B and C set aside, §Decided):

| | D: two containers, trimmed | B with nginx: two plain services |
| --- | --- | --- |
| what runs | dockerd; nginx and the server in their images | the host's nginx package; `series-server` under a unit |
| what CI ships | the two images it builds today | a binary per platform and the page's files, which no workflow publishes today |
| what a host holds | §6: 6 files and `.env` once the clone goes | §6: the binary, the page's files, 2 units, a site file |
| nginx's version | pinned by digest; HTTP/3 module present (*measured*, `nginx -V`) | the host package's; its HTTP/3 module not known |
| the gate's equivalence check | holds (it checks the web image) | the site file leaves the image it checks |
| io_uring's narrowing | the seccomp profile (H11) | `SystemCallFilter=`, written anew |
| a hung server (H13) | nothing restarts it (compose cannot) | `WatchdogSec=` or a timer: native |
| a host with its own nginx (§8) | the server's image alone, as is | the binary alone, once CI publishes it |
| first visit | page −1, dial −1 with the hint (each *measured* apart, not together) | the same |
| change from today | §4's removals, §6's files, HTTP/3 on nginx | `deploy.sh` and `host-setup.sh` rewritten, CI publishes files |

**Recommended to propose, provisional:** §4's removals and §6's six files now; then **D**, the smaller step, with every
reviewed piece kept. B with nginx removes Docker and gives H13 its restarter, but needs CI to publish files it does not
publish yet and moves nginx's version out of the repository's hands; it is proposed if Docker is the piece the owner wants
gone. A host that already runs nginx takes §8 under either. *Serves the value statement:* a reader's first picture sooner
and fewer ways for a host to break.

## 4. Pieces to remove whatever the option

Each with its proof of non-use (*counted*, file:line in [`inventory.md`](deploy-from-zero/inventory.md) §4). The brief
asks these be put to the owner, not assumed.

| piece | proof of non-use | ask |
| --- | --- | --- |
| the `exact` service, its volume, nginx's exact locations, the entrypoint's check | `deploy.sh:7` passes no `--profile pair`; `host-setup.sh` writes `EVERY_SERIES=1`; only `lab/host/deploy.sh:38` uses it; `docs/paths-inventory.md` D8 "`pair`: lab" | move to the lab's compose file? |
| the deploy agent (`agent.py`, its unit, 137 + 15 lines, 204 of tests) | no workflow or script names it; neither request nor result branch exists; "not installed" (`docs/lines/release.md`); it imports `lab/host/runner.py` | the owner said yes to it (12-16): keep, or drop until a second host? |
| nginx's WebSocket tunnel (`websocket.conf`) | production empties `WS_UPSTREAM` (`compose.host.yml:20-21`); the gate and the lab's published mode use it | keep for the gate, or move it there? |
| `Containerfile.prebuilt`, `build-arm64.sh` | nothing in CI or the deploy uses them (`docs/paths-inventory.md` D1, D2) | to `lab/host/`? |
| `wtpacs_io_uring.te` | no step installs it; "untried" | the owner's SELinux call is open |
| the cross-origin isolation headers | **in use**: `client/transport/consumer.js:245-246` throws "serve the page cross-origin isolated" without them. The code that needs SharedArrayBuffer is lab-only (the `wait` clock; the product uses `"timeout"`, `view.js:162`; `pixels: "shared"` is a lab key); no decoder uses threads | remove the guard and the headers, or keep them for the timer's resolution and later threads? Either way the nginx comment and README's "degrades silently" are wrong: the page fails |
| lab parts in the images | the server build copies three `lab/` sources so cargo resolves the workspace; the prod binary compiles none (`scripts/check_lab_absent.sh`); the prod web image is checked to hold no `lab/` (`image.yml:45-47`) | nothing to remove from the prod images; the dev and stats images are the owner's (12-15) |
| the `timeout` wrapper and `RESTART_AFTER` | needed only for a self-minted certificate (`server-start.sh:12`) | keep for a host without a name |

## 5. `deploy/README.md`: what an operator needs

80 426 bytes, 15 sections at `## ` and 3 at `### ` (*counted*, `grep -c '^## '`, `grep -c '^### '`). About
**19 kB** (range 15–22) is an operator's: the three commands, what
`host-setup.sh` and `deploy.sh` do, the checks-from-outside table, the failure bullets, the variables, what to do on a
limit, a health failure and the visit log. About 45 kB is rationale and measurement that `CLAUDE.md` §Docs puts in a
deploy home under docs/ (design and evidence); about 11 kB is lab or developer material (the prebuilt server, the
equivalence check, most of the dev images); about 5 kB is out of date or repeats `docs/adr/disk-access.md` §6,
`docs/defaults.md`, `docs/adr/telemetry-in-production.md` §8 and `docs/transport/network-mode.md`. The file also names the
work ledger's branches 7 times (`grep -o 'claude/[a-z0-9-]*'`), one name shaped as a row's, and the queue 4 times;
`CLAUDE.md` §Names forbids them in a checked-in document. A README
rewritten so: about 14 kB if the variables live only in `docs/defaults.md`.

## 6. A host holds only what it runs

**Today** (*counted*): `deploy.sh` needs a clone of the whole repository (3 679 tracked files; 77 MB of objects) for four
things: the commit's ancestry on the reviewed branches (`git fetch`, `merge-base`: H6), the compose files of that commit
(`git checkout --detach`), a newer commit's own `deploy.sh` (`git show`), and going back (`git checkout` of the commit
before). Of the clone, a host reads **6 files, 27.7 kB**: `compose.yml`, `compose.host.yml` and `seccomp-uring.json`
(compose), `deploy.sh`, `renew.sh` (certbot's hook links into the clone) and `host-setup.sh` (once); plus the `.env`
`host-setup.sh` writes, the certificate pair, the series and three volumes. Both images also carry the smoke series
(`COPY fixtures/us_cine_smoke /studies`), the default when none is mounted.

**Proposed for D** (*theory*, nothing built):

* **What:** the 6 files, under a folder of the server's image (one `COPY` line), so they are built, tagged and pulled
  with the commit they belong to.
* **How they arrive:** `docker pull` of the server's image, then `docker create` and `docker cp` of that folder into
  `releases/<commit>/` on the host; `current` links to it. `host-setup.sh`, the first time, arrives the same way.
  `.env` stays outside `releases/`, linked into each; certbot's hook links to `current/renew.sh`; `deploy.sh`'s clone
  steps (`deploy.sh:13-14`, `53-67`, `80`) and its `deploy/`-relative paths are rewritten for it.
* **How a version is known:** the image tag and the folder's name are the commit; `readlink current` says which runs.
* **How one goes back:** `current` pointed at the folder before and its images tagged back, as `:previous` is today; the
  older images stay on the host until pruned, so it pulls nothing.
* **H6 without a clone:** the image workflow runs on a push to the release branch and on `workflow_dispatch` from any
  ref, so an image's tag alone does not prove review. One HTTPS request to the repository's public compare API
  (`main...<commit>` reported *behind* or *identical*) answers what `merge-base` answers today, for `main` only: today's
  `deploy.sh:13-14` also admits a commit on `claude/release-v0`, which this drops, as §1's H6 ("from `main`") asks.
* **A newer commit's own checks (H9):** its `deploy.sh` is the one in its folder.

**For B with nginx:** the binary, `series-probe`, `series-root.sh`, the start script, the page's files, 2 units and a
site file, arriving as a file per commit and platform that CI would have to publish (none does today).

## 7. The static side in front, several transport servers behind

```
 reader ──TCP 443──▶ static side: nginx (page, list, metadata, one transport file per series)
        ──UDP/TCP p1─▶ transport server 1 (its series)          frames never pass the static side
        ──UDP/TCP p2─▶ transport server 2 (its series)
```

"Behind" means **named, not proxied**: nginx carries no WebTransport (§3), and a UDP balancer spreading by address would
cut a session when a reader's address changes, which QUIC survives by connection IDs the server picks (*theory*).
Each series' transport file names its server.

**What already allows it** (*counted*): each series has its own transport file, `/wt/<id>/dev-transport.json`, read per
series by the page (`head.js:9-10`, `viewer.js:363`), written by `series-root.sh` from a `WT_URL`; the WebSocket follows
`wt_url` when no `ws_url` is given (`ws-session.ts:27`); `--allow-origin` admits a page on another host
(`server.rs:67`); `--port` and `--bind` place a server.

**What the page must be told, and what changes then** (*counted*; nothing changed here, since no host runs several
servers):

* **The CSP's `connect-src`** lists one transport origin, from `WT_URL` (and the exact server's): every server's origin.
* **The list's dialling links** take one port, from the top-level transport file, for every row, and only when that
  server is on the page's host (`list.js:90-106`); a link dials `https://<the page's host>:<port>` (`dial-link.js:41`).
  A series on another port would get a link to the wrong server, refused by `checkDial`; one on another host gets no
  dialling link, losing the early dial's 0.97 round trip to frame 0's last byte (*measured*,
  [`open-dial-first.md`](../client/evidence/open-dial-first.md), its fixtures). The port and host would come per row.
* **Where the static files come from:** today the server's container writes them into a volume nginx reads
  (`server-start.sh`, `series-root.sh`). With servers elsewhere, `series-root.sh` runs on the static side once per
  server, with that server's `WT_URL`; it needs the metadata files, not the series. Its runs write one list each, so
  they must be merged into one `index.json`.

**What a server must not assume:** that the page is on its host (`--allow-origin`); that it writes what the static side
serves; that it is alone on a host (its port, and the `memlock` budget, which is the uid's across servers,
`deploy/README.md` §Container settings); a certificate pinned by hash (a public one for its own name); a series it does not
hold. A restart drops only its own series' sessions.

## 8. A host with nginx and a certificate of its own

The server's image alone, on x86-64 or ARM64 (one tag for both), its cores a quota or a pin, the certificate's files given
by path, every step by hand: [`server-alone.md`](deploy-from-zero/server-alone.md), run on GitHub's x86-64 and ARM64
runners beside an nginx serving another site, as [`deploy/BY-HAND.md`](../../deploy/BY-HAND.md) (2026-12-23: three of
the nine steps corrected, `http2` among them; the other site unchanged; the host left as found; with the users' visit
reports kept in a folder only nginx's workers can open, a certbot hook for renewals, and a series drawn in Chromium over both transports). What it shows of the design: the page's files reach a host's own nginx only out of the web image
(`docker cp`), and the nginx site comes from the image's template rendered by hand; both are what §6's published files
would make direct. A machine with nothing on it takes both images as they are, two `docker run` and no nginx on the host,
from one page: [`new-machine.md`](deploy-from-zero/new-machine.md), as [`deploy/NEW-MACHINE.md`](../../deploy/NEW-MACHINE.md)
(2026-12-23: run on x86-64 and ARM64, a test certificate for certbot's; the machine left as found).

## Open

* D or B with nginx (§3's table): whether Docker is the piece the owner wants gone.
* A quota or a pin for the server's cores under a reader's load (§8): not measured.
* `deploy/BY-HAND.md` on a real host, its firewall and a browser from another machine: the runners' loopback run leaves them out.
* The HTTP/3 page and the dial hint measured together (decides D's gain); the first picture on a link that drops nothing.
* `deploy.sh`'s own time on a host: not measured.
* The share of networks that open only 443, or block UDP 443 alone: no source.
