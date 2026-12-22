# WEB-IMAGE-SLIM-REVIEW: blind review of `claude/web-image-slim` at `c8622f8a6` (PR 647)

Reviewer wrote none of the work (WEB-IMAGE-SLIM `by: KnFaFNy5`). Reviewed 2026-12-22 20:21–20:45 UTC against the brief
and the row's plan in `docs/queue-measure-2026-12-22.md` §WEB-IMAGE-SLIM, from `claude/release-v0` at `524e57ed0` (the
merge base and the release's tip at review time).

## Verdict

**No blocker. Ready to merge: `claude/web-image-slim`, `c8622f8a6`**, dropping `.github/workflows/web-base-check.yml`
at the merge (m1).

## Checks, each rerun here

1. **The digest is the index of 1.29.8-alpine-slim.** Measured, Docker Hub registry, 20:25 UTC: the tags
   `1.29.8-alpine-slim` and `1.29-alpine-slim` both answer `docker-content-digest:
   sha256:c9366b8c560169b101ca0e5422ed063b20779e6454c2326b9c9704225c9b0c08`, the pin in `deploy/Containerfile`. The
   parent's pin `sha256:5616878291a2…` is `1.29.8-alpine`'s, so it is the same nginx release.
2. **Sizes recomputed from the manifests** (`read_sizes.py`, `sizes.txt` here). Measured: compressed layer sums,
   parent / fix, amd64 25 988 195 / 5 739 706 B, arm64 25 814 363 / 6 095 864 B: the worker's numbers to the byte.
   The fix's 7 layer digests are the parent's first 7 on both platforms; the parent adds one layer. So the nginx binary
   is the same bytes (derived from the digests; the run's `nginx -V` diff agrees).
3. **The slim base carries every tool the web stage and the container use** (`slim_files.py`, `slim_files.txt`;
   measured on amd64's layers): `envsubst`, busybox `sh sed grep wget sha256sum install find`, `nginx`,
   `/etc/nginx/conf.d/default.conf` (the stage's `rm -f`). `curl` is absent; nothing in the repository runs curl, openssl
   or a `load_module` inside the web container (`git grep`). `lab/host/h3.py` uses the image's `nginx`, `sh`, `cp`,
   `chmod` only, and HTTP/3 is in the binary, not a module.
4. **The CI runs read.** Runs 51122737367 (`091b0b360`) and 51125287702 (`c8622f8a6`, the reviewed tip) of
   `web-base-check`: all jobs green. The workflow's `deploy` job is `gate.yml`'s deploy job step for step (diffed here:
   only two comments differ), with the same `RUST_VERSION` and `PLAYWRIGHT_VERSION`; its `image` job is `image.yml`'s
   prod build and lab-absence check without the push, on both platforms. Not run in CI: `image.yml`'s dev build
   (`WEB_SET=dev`). It changes only the `bundles` stage's arguments, not the web stage's base or `RUN`, so it is not a
   gap (theory, from `deploy/Containerfile`).
5. **The parent arm is the release's recipe.** Measured here: the workflow's `sed` applied to the fix's Containerfile
   gives `claude/release-v0`'s `deploy/Containerfile` byte for byte. Its `grep -qF` guard passes on the fix and fails on
   the parent's file (a mutant killed). The `nginx -V` diff guard was not mutated: no container runtime here. It fails
   its step on any difference (`diff` exits 1 under the runner's `bash -e`; theory).
6. **Start rows recomputed** from `docs/queue/WEB-IMAGE-SLIM/ci/start-*.csv`. Both files are byte-identical to the
   run's artifacts (ids 17575106291, 17572889072). Medians, parent / fix: amd64 158.5 / 153.0 ms (ranges 146–174 /
   145–177), arm64 121.5 / 129.0 ms (114–137 / 111–140). All 40 starts answered 200. The arm order equals
   `random.Random(20261222)`'s shuffle. A tie, as the worker says: runner times, behaviour and order only, never a host's.
7. **Nothing else in `deploy/` changed**: one `FROM` line in `deploy/Containerfile` and the base's name in
   `deploy/README.md` §9. Outside `deploy/`: the check workflow (m1), and `docs/lines/release.md` adds #647's row and
   removes #592's. The commit message says #592 is gathered into #623, and #623's row names it.
8. **The simpler form.** One line is the simplest change. No `apk add` was needed.

## Minor (none blocks)

* **m1.** `.github/workflows/web-base-check.yml` (171 lines) is a check on this branch's own pushes. It never fires
  after the merge and carries the parent's digest. Leave it out of the merge, as the worker's own result proposes.
* **m2.** `docs/design/lab-host.md:210` ("built `FROM` the protocol's `nginx:1.29-alpine` digest") stops being true of
  newly built `wt-pacs-web` images. It should say, in place, that the base is `alpine-slim` from PR 647, with the same nginx
  binary (point 2). The dated protocol and evidence (`docs/transport/delivery-prior-art.md` §8.1, `docs/client/evidence/report-plan.md`)
  describe runs on the old image and stay as written.

## For the owner, in plain words

The change is right. The new pin is the official small nginx image of the same release. The nginx program inside is the
same file as before. The only thing removed is a layer of add-ons the site never loads, plus curl. I checked that
nothing in the product or the lab uses curl. I recomputed the 20 MB saving per platform from the registry myself and got the
same numbers. Both CI runs are green, and they ran the same deploy checks the gate runs. Container start time is unchanged
within noise. It is ready to merge. Leave out the throwaway check workflow when you merge. A line in the lab-host design
doc should later say the image's base is now the slim one.
