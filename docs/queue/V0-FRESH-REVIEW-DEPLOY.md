# V0-FRESH-REVIEW-DEPLOY

state: done
finished: 2026-12-07 23:19 UTC
by: promo-V0-FRESH-REVIEW-DEPLOY
started: 2026-12-07 23:13 UTC
read: `origin/claude/release-v0` `77ee2a51e` over `origin/main` `ab2cc0fb0` (the merge base), `deploy/`, `scripts/` and the
front door's configuration (nginx template and entrypoint, compose files, the health probe's wiring, the renewal hook)

Read-only; nothing in product code changed. Verified by a scratch run of the file at the release tip where a run was possible
(no container started: no daemon used); otherwise by a trace with the inputs named.

## Findings

### F1 (minor; the consequence is the transport down) `deploy/renew.sh:18-19`: a failed copy step is ignored, the hook exits 0 and restarts the servers onto a mismatched pair

`set -e` does not stop a script on a failure inside an `&&` list except its last command. Lines 18 and 19 are
`install … && mv …` and `install … && chown … && mv …`, so a failing `install` (source unreadable, disk full) or `chown`
(not root, as when `deploy/renew.sh <dir>` is run by hand as README §What goes wrong suggests) skips the `mv` and the
script carries on: it restarts every running server and reloads nginx, and exits 0, so certbot logs a success.

Scenario, run here at the tip (a copy of `renew.sh`, a stub `docker` that logs its calls, a stub `chown` that fails as an
unprivileged one does, `TLS_DIR` holding OLD-CHAIN/OLD-KEY, the source NEW-CHAIN/NEW-KEY):

```
chown: changing ownership: Operation not permitted
exit=0
TLS_DIR: cert=NEW-CHAIN key=OLD-KEY      (and a stray .key.pem left beside them)
docker compose … ps --services
docker compose … restart
docker compose … exec -T web nginx -s reload
```

On a real host the restarted servers load a new chain with the old key: rustls refuses the pair, the server exits, and
`restart: unless-stopped` loops it, so every session is down; nginx's reload fails on the same pair and keeps the old one,
so the page still loads and every dial fails. Nothing in the hook's exit status says so. Not reproduced with containers
(the mismatch's effect on rustls and nginx is *derived*). `deploy/renew_test.sh` has no case with a failing step, so it
passes on this. The direction a fix takes is the coordinator's (each step on its own line, or both pairs checked before
either `mv`).

### F2 (minor) `deploy/renew.sh:21`: with no server running, the hook restarts every service, a stopped deploy included

`$D ps --services` lists running services only; when it prints none, `grep -vx web` prints nothing (its exit 1 is
lost in the substitution) and the line becomes `docker compose … restart` with no service, which Compose documents as
"Restarts all stopped and running services" (docs.docker.com, `docker compose restart`). So a deploy stopped with
`$D stop` (containers kept) is started again by the next renewal, against the operator's stop, web included. README
§Why each step, *Renewal* says "With the deploy down, the pair is copied and the reload fails in certbot's log": true
after `$D down` (no container to restart), not after `$D stop`. The stub run in F1 shows the bare `restart` call; the
stopped-containers behaviour is Compose's documented one, not run here.

### F3 (nit, fail-open) `scripts/pair-check.mjs:47`: run from a checkout whose path holds a space or a symlink, the check prints nothing and exits 0

The entry guard compares `import.meta.url` with `` `file://${process.argv[1]}` ``. Node gives `import.meta.url` as a
file URL, percent-encoded (a space is `%20`) and taken from the main module's real path (symlinks resolved unless
`--preserve-symlinks-main`); `scripts/demo-series.sh:11` passes `$ROOT` from `pwd`, the logical path. In
`/home/u/my work/wt-pacs`, or a checkout reached through a link, the guard is false, nothing is checked, the exit is 0,
and `demo-series.sh:89`'s `until` loop ends at once with no pair refused: the demo set keeps a pair the page will refuse.
`scripts/pair-check.test.mjs:93` passes the URL's own `pathname`, the real path, so it cannot see this. *Derived* from
Node's documented behaviour (no `node` on this machine to run it). The same guard sits in six `lab/` scripts, outside
this row's area.

### F4 (nit) `deploy/compose.host.yml:9,15`: an IPv6 `PUBLISH_ADDR` makes the probe's `--addr` unparseable, so `web` never starts

The probe's `--addr` is a Rust `SocketAddr`, which takes IPv6 only in brackets; `${PUBLISH_ADDR}:4433` with
`PUBLISH_ADDR=2001:db8::7` gives `2001:db8::7:4433`, which clap refuses (exit 2) on every check, so `server` never goes
healthy and `web`'s `depends_on: service_healthy` never starts it. The server itself binds that address (`--bind` takes
an `IpAddr`, unbracketed), and on `main` the old file-exists healthcheck passed. Kept a nit: README §From an empty host
says "no AAAA (the server binds ADDR alone)", and the published ports of `web` in `compose.yml` would need brackets
too, so an IPv6 deploy is not a documented path. A trace from the types; not run.

## Read and found sound

* `series-probe` on a real authority's chain: `Certificate::load_pemfile` (wtransport 0.7.2, `src/tls.rs:43`) takes the
  first PEM certificate, the leaf of a leaf-first `fullchain.pem`, so the probe trusts what the server serves; its
  verifier accepts that exact leaf and nothing else; a probe connection is refused or retried by the admission bounds
  like any dial (`server.rs:328` sits after `incoming.accept()`), and closes at once, so probes do not accumulate.
* `server-start.sh`: the `serving.pem` link is remade at each start for the minted and the supplied certificate;
  `RESTART_AFTER=0` disables `timeout` for a supplied one; the transport file is written before the server starts, so
  dropping the old file-exists healthcheck loses no ordering for `web`.
* nginx: `HTTP_LISTEN=127.0.0.1:8765` with a certificate still serves the healthcheck's `wget` and the visit report's
  `proxy_pass http://127.0.0.1:8765/visit-report-kept`; HSTS is sent on 443 only (an empty `add_header` value sends
  nothing); no `location` sets its own `add_header`, so the server-level headers, HSTS included, reach every answer;
  `visit-report-kept` stays `allow 127.0.0.1; deny all`.
* `renew.sh`'s host filter (`RENEWED_DOMAINS` padded with spaces, matched as a word), the link resolution, `TLS_DIR`
  refused when absent, and `compose ps --services`/`restart <names>` with the `pair` profile's `exact` (Compose enables a
  service named on the command line; *not run*, no daemon used).
* `scripts/dep_audit.py`: fails closed when `cargo audit`, `cargo tree` or `npm audit` give no report (offline included);
  the patched crates audited at `patch_crate.sh --version`; `patch_crate.sh --version` exits before any temp dir.
* `demo-pair.sh`'s origin list when `DIAL` differs from `BIND`; `demo-series.sh`'s refusal loop removes at least one
  pair per pass, so it ends; the CI job's TLS step (HSTS on 443, 8765 closed outside).

## Not read

* `deploy/README.md` and `deploy/THIRD_PARTY_NOTICES` as prose (the notices are generated and checked by the gate;
  README claims read only where a finding touched them).
* No container was started: F1's and F2's effects on a live deploy are derived from rustls', nginx's and Compose's
  documented behaviour.

Fixtures and limits: a scratch copy of `renew.sh` with stub `docker` and `chown`; no daemon, no browser, no `node`;
nothing timed.

## Heartbeat

- 23:13 UTC claimed.
- 23:16 UTC F1, F2 written; reading on: compose/host healthcheck wiring, `scripts/pair-check.mjs`, `scripts/demo-*.sh`, `scripts/dep_audit.py`, `.github/workflows/gate.yml`.
- 23:19 UTC F3, F4 and the sound list written; done: two minors (the renewal hook), two nits, no blocker.
