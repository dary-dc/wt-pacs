state: done
started: 2026-12-10 23:12 UTC
heartbeat: 2026-12-10 23:14 UTC
by: sGXhxXtk
outputs: this status file; IMAGES-DEV-PROD-FIX and -FIX-REVIEW appended to docs/queue-client-2026-12-09.md; claude/images-dev-prod effa6b73c (docs/lines/release.md, one clause); no PR
## Resume
2026-12-10 23:14 UTC: done. Next: IMAGES-DEV-PROD-FIX (any session), then IMAGES-DEV-PROD-FIX-REVIEW (a session that wrote none of the three).
2026-12-10 23:12 UTC: claimed.
## Result

Blind review of `docs/queue/IMAGES-DEV-PROD.md` §Result (by ZdLKkXWf) against `claude/release-v0` `62a084283`, read only:
`deploy/Containerfile`, `deploy/Containerfile.prebuilt`, `deploy/compose.yml`, `deploy/web-files.sh`, `deploy/web-files_test.sh`,
`deploy/build-arm64.sh`, `deploy/nginx/wt-pacs.conf.template` and `entrypoint.sh`, `.github/workflows/image.yml`, `scripts/gate.sh`,
`scripts/check_lab_absent.sh`, `server/Cargo.toml` §features and every `cfg(feature = ...)` site, `lab/server-telemetry/src/{tap,path,cc_trace}.rs`,
`server/src/media/lab_frame_cache.rs`, `client/viewer/head.js`, `client/viewer/check.mjs`, `lab/net-client/exact.mjs`, `lab/viewer/*.js`,
`lab/frame-clock/*.js`, `lab/host/deploy.sh`, `docs/CLIENTS.md`, `docs/adr/telemetry-*.md`. Fixtures: none; no image built, nothing run,
nothing timed. Labels as the proposal's: **read**, **derived**.

**Confirmed (read)**: items 2 (the gate builds no image; `check_lab_absent.sh` reads the recipe and builds the default server),
3, 4's four switches (`WTPACS_TELEMETRY`, `WTPACS_PATH_TELEMETRY`, the levers' flags, `LAB_FRAME_CACHE_BYTES` default 0),
5's seven modules (the whole import closure of `/lab/viewer/levers.js`, each `../../client/...` import inside `web-files.sh`'s list;
nginx's `root /srv/wt-pacs`), 6 (dav1d is the >10-bit fallback behind `av1.js`, not a second candidate), 7's two quotes, 8, 9's tag counts.

**B1 (blocker), item 10 and the plain words: the owner already answered this question, and the proposal does not say so.**
`docs/CLIENTS.md` §Proposed: the WASM client and the dav1d tooling to `lab/` (rejected), read: "**Rejected 2026-10-16 for the WASM
client, by the owner:** \"'the Rust-compiled WASM one is loaded only by the lab harness.' this is the problem. We want two product
clients.\"" and "the wasm client along with everything it needs, including decoders and build tools, is considered another product
path. We keep them." Item 10 offers "`wasm` dev only" as an open choice and cites only the §What each is for line. The 12-10 brief's
"one candidate per seam" may be read as reversing that word, or as not meaning the transport seam; the owner must see both words
side by side to decide, and see that "dev only" also breaks compose's `CLIENT=wasm` (`deploy/compose.yml`, `server-start.sh` writes it
into the transport file), the very "one field and a restart" use. Fix: item 10 and the plain words quote the 10-16 word and say a
"dev only" answer reverses it; the default recommendation follows the standing word (prod keeps `wasm`) unless the owner reverses it.

**M1, items 1 and 9: `exact.mjs` is not the only route.** `client/viewer/check.mjs` line 104 routes `**/lab/**` from the checkout under
`--url` (read), and it is the one that carries lab parameters (`--opts`, `?check`); `exact.mjs` passes only `?series`, `?client`, `?overlay`,
none in `head.js`'s `asked` list, so its route serves nothing in its documented use (derived). Item 1's "only by" is wrong; item 9
should name `check.mjs`'s route, and say it stays while checks also run against prod hosts (Firefox under `--url` gets no route: a dev
web image would be its only way to lab modules, derived).

**m1, item 3 "one Containerfile"**: there are two recipes for the server image, `deploy/Containerfile.prebuilt` (a binary built
elsewhere, `deploy/README.md`; `server_start_test.sh` checks its stage equals the Containerfile's) and `build-arm64.sh`; and `compose.yml`'s
`x-build` args are how `image.yml` passes `SERVER_FEATURES`, so `WEB_SET` needs a line there too. Say what dev means for the prebuilt
recipe (the binary's features are the builder's) and add the compose arg.

**m2, item 5: a dev web image does not make every lab parameter work.** The CSP (`connect-src 'self' ${WT_ORIGINS}`) refuses `?post`
to a collector on another origin and `?wt`/`?metadata` outside `WT_ORIGINS` (derived from the template and `levers.js` lines 31-45);
say which parameters a dev host honours.

**n1, item 4**: telemetry has two more run-time switches, `WTPACS_CC_TRACE` and `WTPACS_LOSS_TRACE` (`cc_trace.rs` `traced` returns the
factory unchanged without them, read): off by default as claimed, the list incomplete.

**For the owner, in plain prose.** The proposal reads the build files correctly: one recipe, two variants of each image, prod
unchanged, dev with the lab's switches and page files. Its one question to you, whether the WASM client stays in prod, is one you
already answered on 10-16 ("We want two product clients"), and the proposal does not tell you so; that is the blocker, fixed by
quoting your word beside the new "one candidate per seam" so you decide knowingly. Smaller: the lab's other test driver also
serves lab files to the host, a second server recipe and the compose file need the new setting, and a dev page still cannot post
results to another site because of the page's security policy. A fix row corrects the status file in place; nothing is built.
