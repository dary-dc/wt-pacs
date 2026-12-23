# DEV-IMAGE-PAINT-SETTLE-REVIEW: PR 748, `claude/dev-image-paint-settle` at `d819326fa`, against its parent `987a442d2`

Blind (the reviewer wrote none of it), 2026-12-23. Verdict: **no blocker; ready to merge: `claude/dev-image-paint-settle`, `d819326fa`.**

## The cause, read from CI (measured)

Image run 51363297170 at `987a442d2`, job `image (ubuntu-24.04, amd64)`, verbatim:
`cp: cannot stat 'lab/paint-settle/fence.js': No such file or directory` then
`ERROR: process "/bin/sh -c client/transport/ts/build.sh --product && deploy/web-files.sh /web" did not complete successfully: exit code: 1`.
The arm64 job failed too; the server tests passed.

## The build, replayed (no Docker daemon here)

The container has the Docker CLI 29.10.1 and compose v5.8.1 but no daemon (`/var/run/docker.sock` absent); the procedure forbids
starting one, so `docker compose -f deploy/compose.yml build` with image.yml's `SERVER_FEATURES="telemetry lab-levers lab-classify
lab-frame-cache" WEB_SET=dev` was **not run**. Instead `replay.py` (here) copies each `COPY` source of a Containerfile line range from
`git ls-files`, filtered by an ignore file (last match wins, a parent's match counts: a model of the builder's rule, **derived**, not
the builder itself), then the stage's `RUN` part that failed is run: `WEB_SET=dev deploy/web-files.sh`.

| tree | ignore file | bundles stage (78–92): `web-files.sh` dev | workspace stage (10–38): every COPY non-empty |
| --- | --- | --- | --- |
| parent | Containerfile.dockerignore (docker) | exit 1, CI's error verbatim | yes |
| parent | .containerignore (podman) | exit 1, CI's error verbatim | no: `lab/http3-get/Cargo.toml`, `lab/http3-get/src` empty |
| fix | Containerfile.dockerignore | exit 0, `lab/` holds the nine files | yes |
| fix | .containerignore | exit 0 | yes |

Product set at the fix: exit 0, no `lab/`. Every COPY of the whole file is non-empty at the fix under both ignore files.
Not replayed: `client/transport/ts/build.sh --product` (npm), the cargo builds, the web stage's checksum `RUN`.

## The test and its mutants (measured, in a work tree at `d819326fa`)

`deploy/web-files_test.sh` passes at parent and fix (the parent's could not see the defect). The fix's test:
* parent's `deploy/Containerfile` restored: fails, "copies no lab/paint-settle" for both files;
* parent's `.containerignore` restored: fails, "let different files through";
* `COPY lab/frame-clock` dropped: fails; `!lab/http3-get/src` dropped from the docker file only: fails; an extra `!` line in
  `.containerignore` only: fails.

## Minors (none blocks)

* **m1, a surviving mutant.** The COPY check greps the whole Containerfile, so `COPY lab/paint-settle ./lab/paint-settle` moved into
  the workspace stage (line 34) passes the test while the replayed bundles stage fails with CI's error. The test's claim says "copied by
  the Containerfile's stage that runs web-files.sh"; it checks "copied somewhere". Fix if wanted: grep only between `AS bundles` and the
  next `FROM`. No fix row: nothing a reader, the server or the network pays; the release push's image job fails loudly on it.
* **m2, an exact-text check.** `COPY lab/paint-settle/ ./lab/paint-settle/`, the same copy, fails the test. A loud false alarm, not a
  silent one.

## Nothing else

Three files changed, nine lines in, one out, all in the brief. No simpler form found: copying `lab` whole would carry the Rust lab
crates into the bundles stage. Comment budget ok. `scripts/gate.sh --quick` stopped at its prerequisites (no built WASM client:
building it installs the wasm32 target and binaryen, which the procedure rules out): `gate.log`. No CI run exists for the branch (the
image workflow runs on the release branch's push only); the next image run on `claude/release-v0` after the merge is the real build.
