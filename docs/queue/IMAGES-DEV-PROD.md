state: done
started: 2026-12-10 22:51 UTC
heartbeat: 2026-12-10 22:53 UTC
by: ZdLKkXWf
outputs: this status file (the proposal); claude/images-dev-prod a34069e36 (docs/lines/release.md, one line); nothing built, nothing run, no PR
## Resume
2026-12-10 22:53 UTC: done. Nothing to resume. Next: IMAGES-DEV-PROD-REVIEW (a session other than ZdLKkXWf).
2026-12-10 22:51 UTC: read deploy/Containerfile, compose.yml, image.yml, gate.sh's image steps, check_lab_absent.sh, head.js, web-files.sh, the nginx template, lab/host/deploy.sh on claude/release-v0 62a084283. Next: write §Result (the proposal) here.
Claimed. Next: read deploy/Containerfile, deploy/nginx, scripts/gate.sh image steps and the image workflow on claude/release-v0; write the proposal on claude/images-dev-prod from claude/release-v0.
## Result

A proposal, nothing built, nothing run against a host. Read at `claude/release-v0` `62a084283`: `deploy/Containerfile`,
`deploy/compose.yml`, `deploy/nginx/wt-pacs.conf.template`, `deploy/web-files.sh`, `.github/workflows/image.yml`,
`scripts/gate.sh` (its image and absence steps), `scripts/check_lab_absent.sh`, `server/Cargo.toml` §features,
`client/viewer/head.js`, `client/transport/ts/build.sh`, `lab/host/deploy.sh`, `lab/net-client/exact.mjs`. Fixtures: none;
no image built, so no size or build time below is measured. Labels: **read** (in the code at that commit), **derived**, **theory**.

1. **Today (read)**: one Containerfile, two shipped targets (`server`, `web`); `image.yml` pushes `wt-pacs-server` and `wt-pacs-web`
   at `<sha>` and the server again at `<sha>-stats` with `SERVER_FEATURES="telemetry lab-levers"`. There is no lab web image: the
   lab's page modules reach the host's page only by `lab/net-client/exact.mjs` serving `**/lab/**` from the runner's checkout.
   *Corrected 2026-12-11 by IMAGES-DEV-PROD-FIX (IMAGES-DEV-PROD-REVIEW M1, read at `62a084283`):* "only by `exact.mjs`" is wrong. `client/viewer/check.mjs` line 104 routes
   `**/lab/**` from the checkout too, under `--url`, and it is the route that carries lab parameters (`--opts`, `?check`).
   `exact.mjs` passes only `?series`, `?client` and `?overlay`, none of them in `head.js`'s `asked` list, so its route
   serves nothing in its documented use (derived).
2. **The gate builds no image (read)**: it checks the recipe, not the images (`check_lab_absent.sh` reads the `server`/`web`
   stages' `COPY` lines and `web-files.sh`'s list; `web-files_test.sh`; `check_equivalence.sh --local`; seccomp; notices;
   the lab tag's features read back from `image.yml` for `cargo test -- lab_lever`). Docker is used only for the decoders' rebuild.
3. **Proposed**: one Containerfile, two build arguments, two tags per image: `<sha>` (prod) and `<sha>-dev` (dev, replacing `-stats`).
   *Corrected 2026-12-11 by IMAGES-DEV-PROD-FIX (IMAGES-DEV-PROD-REVIEW m1, read):* the server image has two more recipes: `deploy/Containerfile.prebuilt` (a binary built elsewhere,
   `deploy/README.md`; `server_start_test.sh` checks its stage equals the Containerfile's) and `deploy/build-arm64.sh`.
   For them "dev" means the builder's binary: its features are whatever `cargo build` was given, and a dev arm64 build
   adds `--features "telemetry lab-levers lab-classify lab-frame-cache"` to `build-arm64.sh`'s `cargo build`. And
   `deploy/compose.yml`'s `x-build` args are how `image.yml` passes `SERVER_FEATURES`: `WEB_SET` needs a line there too
   (`WEB_SET: "${WEB_SET:-product}"`).
4. `SERVER_FEATURES` kept: prod empty (the default `uring`); dev `telemetry lab-levers lab-classify lab-frame-cache`. Each of the
   four is off at run time until its variable or flag (read: `WTPACS_TELEMETRY`, `WTPACS_PATH_TELEMETRY`, the levers' own flags (`server/README.md`),
   `--congestion cubic-classify`, `LAB_FRAME_CACHE_BYTES` default 0). *Corrected 2026-12-11 by IMAGES-DEV-PROD-FIX (IMAGES-DEV-PROD-REVIEW n1, read):* telemetry has two more run-time switches, `WTPACS_CC_TRACE` and `WTPACS_LOSS_TRACE`
   (`lab/server-telemetry/src/cc_trace.rs`: `traced` returns the factory unchanged without them); off by default, as claimed. Whether compiled-in-but-off code costs the serve path
   anything is **not measured**; until it is, a dev image's timings stand for prod only as today's `-stats` rows do.
5. `WEB_SET=product|dev` (new), read by `web-files.sh`: dev adds the modules `head.js`'s lab gate imports (`lab/viewer/levers.js`,
   `hooks.js`, `trace.js`, `check-page.js`, `check-view.js`, `lab/frame-clock/busy.js`, `phase.js`) under `/srv/wt-pacs/lab/`;
   the nginx template gains one `location /lab/ { try_files $uri =404; }`, which on prod finds no file and answers 404 as
   `location /` does today (derived). The harness (`/harness`, the Tap) stays the dev host's: no row asks for it on a host.
   *Corrected 2026-12-11 by IMAGES-DEV-PROD-FIX (IMAGES-DEV-PROD-REVIEW m2, derived from the nginx template's CSP and `lab/viewer/levers.js`):* a dev web image does not make every
   lab parameter work on a host. The page's policy is `connect-src 'self' ${WT_ORIGINS}`, so `?post` to a collector on
   another origin, `?metadata` on another origin, and `?wt` outside `WT_ORIGINS` are refused by the browser. A dev host
   honours `?opts`, `?busy`, `?cine`, `?check`, `?deadline`, `?mutate`, `?trace`, `?wt`/`?hash` within `WT_ORIGINS`, and
   `?post` (with `?settle`, `?after`, `?origin`) only to its own origin.
6. **One candidate per seam, read against the tree**: the only seam with several candidates in `claude/release-v0` is the client's
   transport (`ts`, `ws`, `wasm`; `head.js`'s map). `ws` is a product path (the WebSocket on 443). `wasm` is, by
   `docs/CLIENTS.md` §What each is for, "the second client a deployment switches to with one field and a restart, no new image":
   prod keeping one candidate there **contradicts that line**. The ultrasound element path is not in the release (US-PATHS-SEAM);
   no argument is proposed for it until it is.
7. **Telemetry, as `docs/` decides (read)**: the server's Tap and path sampler are lab-only (`adr/telemetry-server-pipeline.md`,
   "A default build contains no telemetry code"): dev only. The visit report is product (`adr/telemetry-in-production.md` §8),
   off until `VISIT_REPORTS`: both images, unchanged.
8. **The gate**: still builds no image; `check_lab_absent.sh` and `web-files_test.sh` run for both `WEB_SET`s (prod: no `lab/`
   file; dev: exactly item 5's set, every import inside it); the `lab_lever` test reads the dev features from `image.yml` as today,
   plus one `cargo check` with all four. **New in `image.yml`**: after the prod build, a `find` inside the built `wt-pacs-web`
   for any `lab/` or `check*.js` path, so the absence is checked on the image, not only on its recipe (today it is not).
9. **What changes in today's images**: prod server and web, nothing; dev server, today's `-stats` plus `lab-classify` and
   `lab-frame-cache`; dev web, new; `lab/host/deploy.sh`'s `stats` pulls `-dev` for both images, so `exact.mjs`'s route can go;
   `image.yml` builds four images instead of three (build time not measured).
   *Corrected 2026-12-11 by IMAGES-DEV-PROD-FIX (IMAGES-DEV-PROD-REVIEW M1):* `exact.mjs`'s route can go, but `check.mjs`'s stays while checks also run against prod hosts, which serve
   no `lab/`; Firefox under `--url` gets no route (`chromium()` alone sets it), so a dev web image would be its only way
   to the lab modules (derived).
10. **Owner decision**: keep the WASM client in prod as the switch-to fallback `docs/CLIENTS.md` states (prod `CLIENTS` = ts ws
    wasm, the rust and wasm-pack stage kept), or prod ts and ws only, `wasm` dev only (that line of `CLIENTS.md` corrected in
    place; `?client=wasm` on prod then fails to load its module, which `head.js` reports as a failed start, not a refusal by name).
    *Corrected 2026-12-11 by IMAGES-DEV-PROD-FIX (IMAGES-DEV-PROD-REVIEW B1):* this question was answered by the owner on 2026-10-16, and the item did not say so. `docs/CLIENTS.md`, read
    at `62a084283`: "**Rejected 2026-10-16 for the WASM client, by the owner:** \"'the Rust-compiled WASM one is loaded
    only by the lab harness.' this is the problem. We want two product clients.\"" and "**The tooling's half rejected the
    same day:** \"the wasm client along with everything it needs, including decoders and build tools, is considered
    another product path. We keep them.\"" The 2026-12-10 row asks prod to carry "one candidate per seam". Either that
    reverses the 10-16 word for the transport seam, or it was not meant for it; only the owner can say which. A "`wasm` dev
    only" answer **reverses** the 10-16 word, and it also breaks compose's `CLIENT=wasm` (`deploy/compose.yml` passes
    `CLIENT` to the server, `server-start.sh` writes it into `/run/wt-pacs/.dev-transport.json`): the very "one field and a
    restart, no new image" use. **Recommended: prod keeps `wasm`** (`CLIENTS` = ts ws wasm, the rust and wasm-pack stage
    kept), as the standing word says, unless the owner reverses it.

**For the owner, in plain prose.** Today there is one recipe that makes the two pieces you deploy, the server and the web
page, and a third variant of the server with the lab's measuring switches compiled in. The proposal keeps that one recipe
and adds a second variant of the web page, so both pieces come as a pair: "prod", exactly what ships now, and "dev", which
also carries the lab's switches and the page's lab parameters, so the lab host no longer has to smuggle those files into the
browser. Two settings choose: the server's feature list (as today) and which set of page files is copied. Nothing in the
shipped images changes. One thing needs your word: "one candidate per seam" for prod would drop the WASM client, which the
docs keep today as the emergency second client you can switch to without a new image. Keep it in prod, or keep it for dev
only. The other open point is a measurement, not a decision: whether the dev server's compiled-in but switched-off lab code
slows it at all, which matters only if dev images are used to time things for prod.

*Corrected 2026-12-11 by IMAGES-DEV-PROD-FIX (IMAGES-DEV-PROD-REVIEW, in plain prose):* the WASM question is not new. On 2026-10-16 you said "We want two product clients" and that
the WASM client and everything it needs "is considered another product path. We keep them." The newer wish for "one
candidate per seam" in prod would undo that word for the client's transport, and would also break the switch it exists
for: setting `CLIENT=wasm` and restarting, with no new image. So the recommendation is that prod keeps the WASM client,
unless you now want to reverse the October decision. Smaller corrections: the lab's check driver, not only the exact-path
driver, serves lab files to a host's page; the prebuilt and arm64 server recipes and the compose file need the new setting
too; telemetry has two more trace switches, also off by default; and a dev page still cannot send results or open sessions
to other sites, because the page's security policy forbids it.
