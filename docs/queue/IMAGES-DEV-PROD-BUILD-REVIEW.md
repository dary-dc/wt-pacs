state: done
started: 2026-12-11 18:03 UTC
heartbeat: 2026-12-11 18:40 UTC
by: KhU7LcGA
outputs: claude/release-v0 17fdb8629 (claude/images-dev-prod-build 7742e8f00, PR 520, merged --no-ff onto 7c5d22c4a); this file; fix rows IMAGES-DEV-PROD-BUILD-FIX and its review appended to docs/queue-client-2026-12-09.md (M1, m1; not blocking); one line in docs/lines/coordination.md §Decisions this week

## Resume

2026-12-11 18:40 UTC: done. Nothing to resume. Next: IMAGES-DEV-PROD-BUILD-FIX (non-blocking); ELEMENT-LAYOUT-BUILD's need (this review done, no blocker open) is met.

2026-12-11 18:11 UTC: images built and compared (prod server identical, prod web differs only in the nginx template, /lab/ 404 identical; dev web adds 7 lab files); mutants run; M1 found (a prod web set carrying all seven lab modules passes the gate). Merge commit made locally (claude/release-v0 7c5d22c4a + 7742e8f00, tree equal to the branch). Running: scripts/gate.sh whole on the merged tree. Next: push the merge if green, the result here, DONE.log.

2026-12-11 18:04 UTC: diff read (16 files). Running: prod images of claude/release-v0 7c5d22c4a and of the branch 7742e8f00, and the branch dev pair, built locally (dockerd by hand, REGISTRY=mirror.gcr.io/library, BUILD_CA=/root/.ccr/ca-bundle.crt), to compare. Next: compare, mutants, then the merge and the gate on the merged tree.

Claimed. Next: read docs/queue/IMAGES-DEV-PROD-BUILD.md, the corrected proposal (docs/queue/IMAGES-DEV-PROD.md), PR 520's
branch claude/images-dev-prod-build against claude/release-v0; build the default image on both and compare; read the
setting everywhere; mutate; then merge --no-ff into claude/release-v0 with the gate green on the merged tree.

## Result

Blind review of `claude/images-dev-prod-build` `7742e8f00` (PR 520) against `claude/release-v0` `7c5d22c4a` (its parent, the release's tip
until this merge). Fixtures: the images' own series `us_cine_smoke`; no series timed. One cloud container, Docker 29.9.3 started by hand, base
images through `mirror.gcr.io/library` (the pinned digests). Labels: **measured** (run here), **read**.

1. **Prod unchanged (measured).** Both sides' prod pairs built here and exported, every file listed with mode, owner and sha256, and the image
   config: the server image **identical** (4 281 entries, config equal); the web image differs in one file, `/etc/nginx/templates/wt-pacs.conf.template`
   (the added `location /lab/`), config equal. Served from both: `/lab/viewer/levers.js`, `/lab/viewer/rows` and `/lab/` answer 404 with
   identical headers and body; `/client/viewer/index.html`, `head.js`, `view/view.js` the same bodies, headers differing only in
   `Last-Modified`/`ETag` (the build's mtimes, as any rebuild).
2. **Dev (measured).** The dev web image adds exactly the seven `lab/` modules under `/srv/wt-pacs/lab/` (levers.js 200, with the page's
   COOP/COEP/CSP headers); the dev server parses `--congestion cubic-classify`, `--force-pool-reads`, `--send-window-follows-cwnd`; prod's none.
   `image.yml`'s `find` run on both web images: prod 0 paths, dev 9 (so the CI step fails on a dev image, as claimed).
3. **The setting read everywhere the proposal names (read).** `WEB_SET`/`VIEWS`: Containerfile args, `compose.yml`'s `x-build`, `web-files.sh`,
   `check_lab_absent.sh` (product), `web-files_test.sh` (both), `image.yml` (dev); `SERVER_FEATURES`: `build-arm64.sh`, README for
   `Containerfile.prebuilt`; `deploy.sh stats` pulls `-dev` for both; the gate's `lab_lever` step reads the four features from `image.yml`.
   `lab-frame-cache` compiled in is off at budget 0 (`FrameCache::get`/`claim_fill` return before the lock: read).
4. **Mutants (measured), 10 run, 9 killed.** Killed: `deploy.sh`'s web tag left plain (runner_test), dev drops `phase.js`, unknown `VIEWS`
   accepted, unknown `WEB_SET` accepted, empty `VIEWS` accepted, a product set with three lab modules (web-files_test, through their
   missing imports); the CI `find` on the dev image. **Survived: M1** below.
5. **M1 (major, not a blocker).** A product set that copies all seven lab modules (`product) FILES+=(lab/viewer/levers.js … lab/frame-clock/phase.js)`)
   passes `web-files_test.sh` (exit 0) and `check_lab_absent.sh`'s web check (its `find client` sees 0; the set holds 7 files under `lab/`).
   Before this branch `web-files.sh` wrote only `DEST/client`, so that check was complete; now the web stage copies `/web/` whole, and the
   gate's prod absence check misses a `lab/` beside `client/`. Not a blocker: `image.yml`'s `find` fails such a prod image before it is
   pushed (item 2), and nothing in the default path changed. Fix: `find .` in `check_lab_absent.sh`; a no-`lab/` assertion for prod.
6. **m1.** `web-files_test.sh` lets dev carry any `lab/` file both ignore files admit; the proposal's item 8 said "exactly item 5's set".
   **m2.** The `-stats` tag now names a server with `lab-classify` and `lab-frame-cache` too: rows on `-stats` before and after this merge are
   from different binaries (both switches off by default; the cost not timed, as `deploy/README.md` says). **n1.** CI's four-image time not measured.
7. **Gate (measured).** `scripts/gate.sh` whole on the merged tree `17fdb8629` (its tree equal to `7742e8f00`'s): **OK in 1 139 s**, 65 steps,
   the decoders rebuilt to the committed bytes; skipped: `check_equivalence.sh --local` (no nginx; item 1's served comparison stands in), the
   nested Firefox workers (no `FIREFOX_PATH`). Merged `--no-ff` and pushed: `claude/release-v0` `7c5d22c4a..17fdb8629`.

**For the owner, in plain prose.** I rebuilt today's images and the new ones side by side and compared them file by file. What ships is
unchanged: the server image is identical, and the web image differs only in one nginx line that answers "not found" for lab files, exactly as
before. The new dev pair carries the lab's server switches and the page's seven lab modules, and nothing else. The work is now in the release
branch, with the whole gate green. One weakness found: the local gate check that guards "no lab code in the shipped page" now looks only in
the page's `client` folder, so a mistake that put lab files beside it would pass locally; the image build in CI would still catch it before
anything is published. A small fix row is queued for it. No decision is asked of you.
