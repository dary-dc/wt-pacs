# DROPPED-PORT-REVIEW findings (2026-12-18)

Blind merging review of `claude/deploy-dropped-port` `bd8e1ebbf` (one commit), PR 569 (opened by this review), into
`claude/release-v0`: merged `--no-ff` at `262f2969b` onto the tip `0570f4a1b` (it moved from `b6b19c4e4` during the
review: PR 568, overlap `docs/lines/release.md` only; the merge redone on the new tip). No blocker.

## The three questions of the brief

1. **Can 28 hide a served plain-HTTP page?** *Derived* (code read, not run on a host): no page this deploy can serve.
   `deploy/nginx/entrypoint.sh` serves plain HTTP on the container's 8765 to the world only when `/tls` holds no
   certificate; with one it listens on `127.0.0.1:8765` inside the container, so the published port is refused, closed or
   reset (7, 52, 56). Without a certificate 443 is not served, and `checks()` runs "the page" (HTTPS 443) first and
   returns before 8765 is fetched. So the one case where a plain copy exists already fails the deploy. Curl 28 within
   `-m 5` against a listening server needs a page slower than 5 s, which again is only the no-TLS case. Limit: from the
   host itself the check sees only what reaches the host's own public address (the README says so); the browser checks
   from another machine still close a first deploy.
2. **Does the test fail with 28 taken out and with any code accepted?** *Measured* (`deploy/deploy_test.sh`, stubs for
   docker, git, curl): green on the branch (28 ok, 0 FAIL); `^(7|52|56)$` fails it (the 28 case); `^([0-9]+)$` fails it
   (two cases: a served page at 8765 deployed, not rolled back). See m1 for the mutant that survives.
3. **Does the README's run-the-commit's-own-script work from a clone at an older commit?** *Measured*: a clone of this
   repository checked out at `e0d0bd5c4` (the commit that added `deploy/deploy.sh`, whose check is `7|52|56`), a
   `deploy/.env` with DOMAIN and SERIES, docker stubbed to fail. The README's two lines, verbatim with `<commit>` set:
   for `claude/release-v0`'s `b6b19c4e4` the requested script found the clone's root and `.env`, fetched, passed the
   branch check and reached the image pull (exit 3, no image of that commit, as the stub says); for `bd8e1ebbf` (on no
   release branch yet) it refused, exit 2. The untracked `deploy/.requested-deploy.sh` stays through `git checkout
   --detach` and `rm` removes it; the clone was clean after. Limit: past the pull is `deploy_test.sh`'s, not this run's.

## Other reads

* The docs' 64 to 16 (`deploy/README.md`, twice) and 1024/64 to 256/16 (`docs/transport/design.md`) match
  `server/src/transport/admission.rs` (`MAX_SESSIONS` 256, `MAX_SESSIONS_PER_ADDRESS` 16) and `docs/WIRE.md`.
* Merge: the two known conflicts only. `docs/transport/design.md` keeps the release's text (it already carries 256/16 and
  the old numbers' date). `docs/lines/release.md`: the release's first hunk (it records the correction this branch's
  hunk drops), the release's "Fixes" bullet (with PR 568), and the branch's demo-deploy bullet in place of the release's stale one
  ("the host is being created"); the branch's own bullet shortened to keep the file under the line docs' 12 288 bytes.

## Minor (none blocks)

* **m1.** No test refuses a nonzero code outside the four: the mutant `^[1-9][0-9]*$` (any failure is no copy) passes the
  whole test. A case with, say, 6 (no name) or 35 (a TLS error on a plain port) expecting "no plain-HTTP copy" failed
  would close it.
* **m2.** By hand, the README's lines run the requested commit's `deploy.sh` before that script's own branch check, so
  any commit on any `origin` branch the clone fetched runs; the agent checks the branch first (§Deploying from a
  session). The person typing chooses the commit, so this is a note for the README, not a defect.
* **m3.** With 28 taken, a host whose provider drops 8765 cannot tell this check apart from a host where nothing listens;
  the check now catches only a reachable plain copy, which on this design also fails "the page". The check is close to
  redundant there; kept as the brief's scope.

## Gate

Local `scripts/gate.sh --brief` stops at its prerequisites (no WASM build, which a worker may not fetch): `gate.log`.
Run locally on the merged tree instead: `deploy/deploy_test.sh` (28 ok), `scripts/comment_budget.sh`, the line docs'
12 288 bytes. CI on `262f2969b` is read before done.
