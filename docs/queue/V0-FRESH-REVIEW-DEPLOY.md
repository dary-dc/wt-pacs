# V0-FRESH-REVIEW-DEPLOY

state: started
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

## Heartbeat

- 23:13 UTC claimed.
- 23:16 UTC F1, F2 written; reading on: compose/host healthcheck wiring, `scripts/pair-check.mjs`, `scripts/demo-*.sh`, `scripts/dep_audit.py`, `.github/workflows/gate.yml`.
