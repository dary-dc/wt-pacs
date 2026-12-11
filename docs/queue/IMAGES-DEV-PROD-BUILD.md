state: done
started: 2026-12-11 17:21 UTC
heartbeat: 2026-12-11 18:01 UTC
by: cANbxEmf
outputs: claude/images-dev-prod-build f00ab8fa0 (the build), d8fc77421 (docs), 7742e8f00 (frame_cache.rs into the build stage); draft PR 520 into claude/release-v0; docs/queue/IMAGES-DEV-PROD-BUILD/checks.txt
## Resume
2026-12-11 18:01 UTC: done. Nothing to resume. Next: IMAGES-DEV-PROD-BUILD-REVIEW (a session other than cANbxEmf).
2026-12-11 17:35 UTC: both pairs built locally; prod server byte-identical to the parent's, prod web differs only in the nginx template; /lab/ 404 on prod (response identical to the parent's), 200 on dev; image.yml's find killed on the dev web image. Found: lab-frame-cache could not build in the image (7742e8f00 fixes). Running: scripts/gate.sh (whole) on 7742e8f00, log in the session scratchpad. Next: the gate result, the draft PR into claude/release-v0, the result here.
2026-12-11 17:29 UTC: pushed f00ab8fa0, d8fc77421; web-files_test.sh 7 of 7 mutants killed, runner_test.py green and its deploy.sh mutant killed. Running: the parent's images built locally (dockerd started by hand, REGISTRY=mirror.gcr.io/library, BUILD_CA=/root/.ccr/ca-bundle.crt; Docker Hub answered 429). Next: build this branch's prod and dev pairs, compare prod against the parent (files and config), run the image.yml find, the gate, then the draft PR into claude/release-v0.
2026-12-11 17:23 UTC: building the parent's images (claude/release-v0 7c5d22c4a) locally as the baseline; writing the change on claude/images-dev-prod-build (WEB_SET, VIEWS in web-files.sh and the Containerfile, image.yml's -dev pair, deploy.sh stats pulls -dev). Nothing pushed on the branch yet.
Claimed. Next: read docs/queue/IMAGES-DEV-PROD.md (as corrected) and its review, then build on claude/images-dev-prod-build.
## Result

Built at `claude/images-dev-prod-build` `7742e8f00`, from `claude/release-v0` `7c5d22c4a`, draft PR 520. Fixtures: `us_cine_smoke` (the images' own), no
series timed. Images built on one cloud container's Docker, base images through `mirror.gcr.io/library` (Docker Hub answered 429), so the
digests were the pinned ones. Labels: **measured** (run here), **read**, **not measured**.

1. **What it is (read)**: one `Containerfile`; `WEB_SET=product|dev` and `VIEWS` (view candidates, today `view`) read by `deploy/web-files.sh`;
   `SERVER_FEATURES` as before; `image.yml` pushes prod `<commit>` (after a `find` for lab or check files in the built web image) and dev
   `<commit>-dev` (`telemetry lab-levers lab-classify lab-frame-cache`, `WEB_SET=dev`; server also `-stats`); `deploy.sh stats` pulls both
   `-dev`; `build-arm64.sh` takes `SERVER_FEATURES`. The WASM client stays in both (the owner's word). Nothing of `Containerfile.prebuilt` changes.
2. **Prod unchanged (measured)**: the server image byte-identical to the parent's (files, modes, owners, config); the web image's page files the
   same, the only difference the nginx template's `location /lab/`, whose 404 equals the parent's response bar `Date`;
   `check_equivalence.sh` against the built image: 19 paths equivalent, 27 hidden.
3. **Dev (measured)**: `/lab/` serves the seven modules (200), nothing else of `lab/`; the server adds `cubic-classify` to the `-stats` flags.
4. **Found by the build (measured)**: `lab-frame-cache` includes `lab/disk-access-bench/src/frame_cache.rs` by path, which the image never
   copied, so the proposal's dev server could not build; `7742e8f00` copies it into the build stage (not shipped; the absence check holds).
   Also `.containerignore` lacked `lab/noise-ingest` against its twin, so a podman build could not copy it; made equal.
5. **Tests and mutants (measured)**: `web-files_test.sh` now covers both sets (every module named carried; dev's `client/` equal to prod's,
   only `lab/` added, each let through both ignore files; unknown set or view refused): 7 of 7 mutants killed; `runner_test.py`'s `-dev`
   assertions kill a plain web tag; the `image.yml` find fails on the dev web image.
6. **Gate (measured)**: whole on `7742e8f00`, OK through step 61; step 62 (decoders' rebuild) failed on Docker Hub's 429, re-run by hand from
   the same digest through the mirror: committed bytes; the three absence checks OK; `--local` equivalence skipped (no nginx), run on the image.
7. **Not measured**: the dev server's switched-off lab code's cost on the serve path; CI's time for four images. A deploy of a commit whose
   `image.yml` predates this has no `-dev` tag: `deploy.sh stats` stops with exit 3.

**For the owner, in plain prose.** The recipe now makes two matching pairs of images: prod, exactly what ships today (checked byte for byte
against the previous build), and dev, which also carries the lab's server switches and the page's lab modules, so the lab host no longer
has to smuggle those modules into the browser. A setting lists which view implementations an image carries; there is one today, so it
changes nothing yet, and it is where the element view will be added. The WASM client stays in prod, as you said. Building the images found
one real gap: a lab server feature that could never have been built inside an image; it is fixed here. No decision is asked of you.
