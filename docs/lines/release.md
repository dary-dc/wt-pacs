# Release

Last verified 2026-11-11 23:10 UTC (branches and PRs read from `origin`); Open 8 added 2026-11-15, its reviews and PR triage 2026-11-16, AUDIT-MECHANICAL and its review 2026-11-17, DOCS-SYNC-1119 2026-11-19, DOCS-SYNC-1120 2026-11-20, UNIFIED-NAMES 2026-11-22; VALUE-STATEMENT 2026-11-23 (the value statement in `README.md` §Purpose, its one home; `docs/lines/README.md` points to it), SELINUX-BUILD-RESTORE and its review 2026-11-23, UNIFIED-SYNC-1124 2026-11-24, GATE-CI 2026-11-24, DEFAULTS-TABLE 2026-11-24 (`docs/defaults.md`: every default with what chose it; `final-state` condition 3's table), DEFAULTS-TABLE-FIX 2026-11-24 (each unmeasured default says why it stands), DEFAULTS-TABLE-FIX-2 2026-11-24 (the six `none` rows left without a why get one; the untested join the owner's list), US-END-TO-END 2026-11-24; LINES-FOLD 2026-11-24 (this file renamed from `coordination.md`, the line from *coordination* to *release*; `optimal-quality.md` folded into `codecs.md` §Optimal quality, `devices.md` into `client.md` §Devices; history in git); Open 6 built 2026-11-21, merged 2026-12-01; RELEASE-REMOVALS 2026-12-01; RELEASE-FIXES-REVIEW 2026-12-01; CACHE-BUILD-MINIMAL-REVIEW 2026-12-02; WINDOW-REFETCH-DIAGNOSIS-REVIEW 2026-12-02; SIMPLIFY-BUILD-RAW 2026-12-01; SIMPLIFY-BUILD-RAW-REVIEW 2026-12-02; SIMPLIFY-BUILD-PAUSED 2026-12-01; SIMPLIFY-BUILD-PAUSED-REVIEW 2026-12-02; DOCS-SYNC-RELEASE 2026-12-02; DOCS-SYNC-RELEASE-REVIEW 2026-12-02; DESIGN-PAGES-MAP 2026-12-02 ([`docs/design/README.md`](../design/README.md), the entry page for this release's decisions: the map, nine decisions ranked, the fixture limits, the questions left for later; the delivery, client and wire pages follow from `claude/design-pages`); DESIGN-PAGES-DELIVERY 2026-12-02; DESIGN-PAGES-CLIENT 2026-12-02; DESIGN-PAGES-WIRE 2026-12-02; DESIGN-PAGES-REVIEW 2026-12-02; DESIGN-PAGES-FIX 2026-12-02 (W1-W4, D1-D4, C1-C6 here and R1-R3 on PR 465 corrected in place, §Fix in both bodies); DOCS-GENERIC and DOCS-GENERIC-REVIEW 2026-12-03; FIXTURES-GLANCE and FIXTURES-GLANCE-REVIEW 2026-12-03 ([`docs/studies.md`](../studies.md)); DESIGN-PAGES-FIX-REVIEW 2026-12-02 (PRs 465 and 469 re-read finding by finding, no blocker, merged `--no-ff`; minors after the merge: section pointers, the timed finding's call already made, PR 468 and PR 471 merged); SIMPLIFY-BUILD-SETTINGS-REVIEW 2026-12-02; SIMPLIFY-BUILD-SETTINGS-FIX 2026-12-03; DEPLOY-STEPS 2026-12-03 (`deploy/README.md` §From an empty host to the internet: one screen of commands, the checks from outside, what goes wrong; `compose.host.yml`; one certificate for the page and the sessions; binaryen for ARM64 builders; run from nothing in a cloud container with a test authority); DEPLOY-STEPS-REVIEW 2026-12-03 (the page followed from an empty folder: every check as promised; the variables kept in `deploy/.env`, so a later shell's update or roll back keeps them; no AAAA; 8765 open beside 443); RELEASE-REVIEW 2026-12-03 (the tip `bd36b2be1` read for `main`: the 31 merges since 12-01 each reviewed by another session with no blocker; CI's full gate green with the one allowed skip, the full gate green here too; `docs/design/`'s state lines, `docs/defaults.md`'s pointers and six missing client rows, and `README.md`'s status line made true; PR 450's body rewritten; no blocker); PR-450 review 2026-12-03 ([`docs/reviews/pr-450.md`](../reviews/pr-450.md): the tip `c5b811b9b` read for the owner's merge, no blocker, five findings, six costs not measured, decoded frames on disk through a store worker proposed for after the release); RELEASE-NEXT 2026-12-03 (`claude/release-next` from `main` `cf8e0176a`: the list one row a study, the transferred frames, the visit report, the thin strip, the slice that stays lossless and the two fixtures' documents merged `--no-ff`, each reviewed with no blocker; the strip's phone check settles before it measures; on a phone with the strip on, the report button kept on screen; gate whole OK; the parts tried together on the deploy image; a draft PR into `main`, not merged); RELEASE-NEXT-FIX 2026-12-04 (`claude/release-next-fix`: on a screen 600 CSS px wide or less the folded bar wraps, the status line a row of its own above the controls, the picture ending where the bar starts; `check.mjs --phones` at 320 and 412 px, strip off and on; the desktop bar unchanged; a draft PR into `claude/release-2026-12-03`). RELEASE-NEXT-FIX-2 2026-12-04 (the same branch, PR 488: on a phone a series with an exact one keeps the *lossless* button's place while it is hidden, so the folded bar's height, and the picture's, no longer follow each picture's quality; `check.mjs --phones` measures the picture with the button shown and hidden at 320 and 390 px with the series link). RELEASE-NEXT-FIX-2-REVIEW 2026-12-04 (PR 488 read blind against `claude/release-2026-12-03` `328ddf081`: B1 and B2 hold at 320 to 430 px and a desktop, strip and series link off and on; the new check fails on each of two mutants; gate whole green on the merged tree; no blocker, merged `--no-ff`; three minors, for the phone screen's design); CLIP-RATE 2026-12-04 (`claude/clip-rate`, from `main`, not merged: the AV1 fetch writes each set's source frame rate, so the demo's clips play at 25, 30 or 32.9 a second, not 10; `docs/FIXTURES.md` §AV1 data); RELEASE-1204 2026-12-04 (`claude/release-2026-12-04` from `claude/release-2026-12-03` `1d02a7188`: seven reviewed parts merged `--no-ff`, the reviews' five small findings each its own commit, the parts tried together on an emulated phone and the deploy image, the whole gate green once in five runs that reached the browser steps (two flaky checks, rows appended), a lossless slice that does not come back after its server returns (LOSSLESS-BACK appended); draft PR 493 into `main`, not merged). CI-RELEASE-TRIGGER 2026-12-06 (`.github/workflows/gate.yml` runs on a push to `claude/release-*`; the four older bases kept, each still the base of open PRs no release carries; one push run shown on `claude/release-ci-probe`; what it adds is a run before a release's PR exists and a run of the branch's own tip, since each release's PR into `main` already ran the gate on its merge with `main`). CI-RELEASE-TRIGGER-FIX 2026-12-06 (`README.md` §Quick start's CI sentence says where the gate now runs).; draft PR 493 into `main`, not merged). FSYNC-PACK 2026-12-06 (`claude/fsync-pack`, from `claude/release-2026-12-07`, not merged: `pack-series`'s writer `fsync`s the file before its rename and the directory after, as the receiver; +82 ms median on `dbts_b1`'s 107 MB on one cloud VM; the power cut itself not testable here; `docs/disk-layout/README.md` §The writer and `docs/defaults.md` corrected in place).; draft PR 493 into `main`, not merged). DEP-AUDIT 2026-12-06 (`claude/dep-audit`, from `claude/release-2026-12-07` `972b5fe3b`, not merged: `scripts/dep_audit.py` in the gate, `cargo audit` on the four Cargo.lock files and `npm audit` on the transport client's, a known vulnerability in a shipped dependency failing it and the lab's and the build tools' reported, `lab/Cargo.lock` checked against `Cargo.lock`; CI installs `cargo-audit` 0.23.0; its first run failed on five advisories that no deployed path reaches, closed by patch bumps of quinn-udp, url and zstd in both locks; the findings in `claude/work-ledger:docs/queue/DEP-AUDIT.md`). *Corrected 2026-12-06 by DEP-AUDIT-REVIEW*: the step did not audit the three `[patch.crates-io]` crates, which have no `source` in the lock, and so missed quinn-proto 0.11.18's RUSTSEC-2026-0523 (a peer's MAX_STREAM_DATA opens streams past the limit; the server's `accept_bi` loops reach it, *derived*) and -0524 (the native client's Retry). DEP-AUDIT-FIX 2026-12-06 (the same branch, not merged): `scripts/dep_audit.py` audits each patched crate as its crates.io original, the version read from `scripts/patch_crate.sh CRATE --version`, and fails at quinn-proto 0.11.18 with both SHIPPED; quinn-proto moved to 0.11.19 with both patches unchanged but for line offsets, quinn kept at 0.11.11, the lab's locks following; the patches' own tests green; no cell timed, the diff moving none with the server's settings (*derived*, `claude/work-ledger:docs/queue/DEP-AUDIT-FIX.md`); DEP-AUDIT-FIX-REVIEW 2026-12-06: no blocker; B1 killed by reverting it (the step passes again on the 0.11.18 lock), the patches applied by `scripts/patch_crate.sh --check`, the derivation re-read against both crates.io archives, gate `--quick` green (`claude/work-ledger:docs/queue/DEP-AUDIT-FIX-REVIEW.md`).; draft PR 493 into `main`, not merged). ENDPOINT-ADMISSION 2026-12-06 (`claude/endpoint-admission` from `claude/release-2026-12-07`, not merged: a dial past 1024 sessions in all or 64 from one address, an IPv6 one by its /64, refused before its handshake on both carriers, both numbers guesses; `docs/transport/evidence/admission.md`: ten mutants killed, Chromium 158 sees "Opening handshake failed.", the open timed a tie against the parent with an A/A). ENDPOINT-ADMISSION-FIX 2026-12-06 (the same branch: past half of either bound, a dial whose address is not proved is asked to retry, so Initials from spoofed sources hold at most half the places; a failing test first, seven mutants killed; an unloaded open a tie with its A/A, a crowded one 0.2 ms more on loopback; Chromium 158 opens through the Retry; draft PR into `claude/release-2026-12-07`, not merged).; draft PR 493 into `main`, not merged). ENDPOINT-ORIGIN 2026-12-06 (`claude/endpoint-origin`, from `claude/release-2026-12-07`, not merged: both wires admit a page's `Origin` only from the host the session dialled, or from `--allow-origin`'s list, and answer anything else 403; no `Origin`, not a browser, is admitted; [`../WIRE.md`](../WIRE.md) §Which pages may dial; a draft PR into `claude/release-2026-12-07`; RELEASE-V0-GATHER carries it once reviewed). ENDPOINT-ORIGIN-FIX 2026-12-06 (the same branch: README §Demo's phone over `adb reverse`, refused 403 by the review, admitted again by `scripts/demo-pair.sh` listing the page's origins whenever `DIAL` differs from `BIND`, its test failing first; `--allow-origin` refuses a scheme's default port; the draft PR opened).; draft PR 493 into `main`, not merged); DEPLOY-PLAIN-HTTP 2026-12-06 (`claude/deploy-plain-http` from `claude/release-2026-12-07`: with a certificate, nginx serves 8765 inside its container alone and 443 sends `Strict-Transport-Security: max-age=31536000`, RFC 6797 quoted in `deploy/README.md` §Why each step; the deploy job checks both from outside; the certificate-free 8765 unchanged; draft PR into `claude/release-2026-12-07`, not merged). CERT-RENEWAL 2026-12-06 (`claude/cert-renewal` from `claude/deploy-plain-http`: `deploy/renew.sh`, certbot's deploy hook, copies a renewed pair into `TLS_DIR` whole, restarts the running servers and reloads nginx; the timed restart only for the minted certificate; a page open across a swap of two test leaves stepped exact 10 of 10, the bare server back in 108–128 ms; `deploy/README.md` §Why each step, *Renewal*; draft PR into `claude/release-2026-12-07`, not merged). CERT-RENEWAL-FIX 2026-12-06 (the same branch, PR 500: the hook resolves the README's link to find `deploy/.env`, and does nothing unless certbot's `RENEWED_DOMAINS` names `WT_URL`'s host, chosen over `certbot reconfigure` because Debian 12 ships certbot 2.1.0; a test for each, failing without its fix, four mutants killed; not merged). HEALTH-PROBE 2026-12-06 (`claude/health-probe` from `claude/cert-renewal`: compose's healthcheck is `series-probe`, a QUIC handshake to the server's own address on its own ALPN, which the server answers without a log line, trusting only the served certificate; a test stops a real server and the probe fails within its timeout; on both servers and under `compose.host.yml`; nothing restarts an unhealthy container yet, three watchers proposed in `deploy/README.md` §Health; not merged). HEALTH-PROBE-FIX 2026-12-06 (the same branch: an unspecified `--addr`, which `PUBLISH_ADDR=0.0.0.0` renders, is dialled at the loopback of its family, so a host binding every address goes healthy and `web` starts; a test failing without it and one for a specified address, six mutants, two surviving; not merged).; RELEASE-V0-GATHER 2026-12-07 (`claude/release-v0`, PR 509); DEP-SERDE-JSON 2026-12-07 (`claude/dep-serde-json` from `claude/release-v0` `1e041ffce`, not merged: serde_json 1.0.151 to 1.0.157 in `Cargo.lock` and `lab/Cargo.lock`, past RUSTSEC-2026-0649 and -0650, published 2026-12-06; the notices written again; both fixes sit in code built only with serde_json's `raw_value` feature, which no crate here enables, so no path reached them, *derived*; the audit fails on the parent and passes here; gate `--quick` green; `claude/work-ledger:docs/queue/DEP-SERDE-JSON.md`); DEP-SERDE-JSON-REVIEW 2026-12-07 (no blocker; merged `--no-ff` into `claude/release-v0` at `60dc748e1`, the whole gate OK there with cargo-audit, 792 s; m1: the WASM client does reach `serde_json` through `fod`, not exploitable for the same reason; `claude/work-ledger:docs/queue/DEP-SERDE-JSON-REVIEW.md`); WS-NGINX-443 2026-12-07 (`claude/ws-nginx-443` from `claude/release-v0` `77ee2a51e`, not merged: published, the WebSocket through nginx's `location /id/` on 443 and the server's TCP 4433 unpublished, the transport file's `ws_url` dialled by the `ws` client on every dial; `compose.host.yml` unchanged, its WebSocket on the server's own TCP 4433; the UDP port not moved; the gate's deploy job checks the arm through nginx and 4433 closed, six mutants killed; one address behind nginx open; `deploy/README.md` §The WebSocket on 443; `claude/work-ledger:docs/queue/WS-NGINX-443.md`); WS-NGINX-443-REVIEW 2026-12-08 (blind, no blocker: the WebSocket through nginx re-run from the branch, 3/3 exact with TCP 4433 closed, three mutants killed; an unset `ws_url` changes nothing and `compose.host.yml` is unchanged; m1 `WS_URL`'s default is apart from `WT_URL`, m2 the nginx resolver is Docker's, not podman's; `claude/work-ledger:docs/queue/WS-NGINX-443-REVIEW.md`); V0-RENEW-FIX 2026-12-08 (`claude/v0-renew-fix` from `claude/release-v0` `77ee2a51e`, not merged: `deploy/renew.sh` runs one command a line and moves neither file until both are ready, so a failed copy or the key's `chown` stops it with the old pair whole and a failure in certbot's log (V0-FRESH-REVIEW-DEPLOY's F1); with no server running it restarts nothing, where a bare `restart` started every stopped service (F2); a test for each in `deploy/renew_test.sh`, failing before, four mutants killed; `claude/work-ledger:docs/queue/V0-RENEW-FIX.md`); V0-README-FIX 2026-12-08 (`claude/v0-readme-fix` from `claude/release-v0` `77ee2a51e`, not merged: `README.md` renews the dev certificate before Terminal 1, which loads it once, where the static host started after it renewed the pair in its last day and served a hash the server did not present (V0-README-RUN's F1); each hand-run server of §The viewer on an Android phone lists `--allow-origin http://127.0.0.1:8765`, which the origin check refused 403 (F2); the cell's URL is on the port the static host prints (F3); both checked by a run, no phone; `claude/work-ledger:docs/queue/V0-README-FIX.md`); V0-TEST-GAPS 2026-12-08 (`claude/v0-test-gaps` from `claude/release-v0` `77ee2a51e`, tests only, not merged: an ended client leaves the admission map; `?` and `#` alone refused in `--allow-origin`; `demo-pair_test.sh` binds the static host at 127.0.0.2 and checks that origin is admitted; `pair-check.test.mjs` runs `demo-series.sh`'s own leave-out loop; each new test fails on its mutant, ten in all; `claude/work-ledger:docs/queue/V0-TEST-GAPS.md`); RELEASE-V0-GATHER-3 2026-12-08 (six reviewed branches merged `--no-ff` at the commits their reviews read: `claude/v0-renew-fix` `791f7e1db`, `claude/v0-readme-fix` `5b5ced4d6`, `claude/v0-test-gaps` `88ef3e22d`, `claude/lab-host-scrub-dashed` `b8aa922c1`, `claude/lab-host-keep-chains` `66b5fa085`, `claude/v0-front-door-leaks` `812979b3a`; conflicts only in the line docs, both entries kept; the whole gate OK at `1cc5ddd52`, 995 s, 64 steps; `claude/v0-test-gaps-client-2` left out, its review not yet run; `claude/work-ledger:docs/queue/RELEASE-V0-GATHER-3.md`); RELEASE-V0-SUMMARY 2026-12-09 (§V0: what the branch carries over `main`, what is measured, what is open and whose, the word); HOST-TOOLS-GATHER 2026-12-09 (four reviewed branches merged `--no-ff` at the commits their reviews read: `claude/host-arms` `91b0b60fe` carrying `claude/host-server-stats`, `claude/host-link-profile` `f00b96679`, `claude/host-ceiling` `be772bb41`, `claude/transport-host-results` `bd42e5e59`; one code conflict, `lab/host/deploy.sh`'s `stats` against its host, published and pair modes, combined so `stats` comes last after any mode, with a test of it; the whole gate OK at `621caeaa5`, 839 s; the image workflow green and the `-stats` tag built; the lab host deployed at `621caeaa5` with `stats`, `health.sh` green; `claude/work-ledger:docs/queue/HOST-TOOLS-GATHER.md`); API-V0-GATHER 2026-12-10 (`claude/api-v0-d3` `8e56854ea`, the typed configuration, merged `--no-ff` into `claude/release-v0`, its two reviews with no blocker; the whole gate OK on the merged tree, the decoders' rebuild from the pinned digest through a mirror as API-V0-GATHER-EARLY-REVIEW did; `claude/api-v0-candidates` left for the owner, the probes never; `claude/work-ledger:docs/queue/API-V0-GATHER.md`); IMAGES-DEV-PROD-BUILD 2026-12-11 (`claude/images-dev-prod-build` from `claude/release-v0` `7c5d22c4a`: one `Containerfile` makes a prod pair and a dev pair, `WEB_SET` choosing the page's files (dev adds the seven `lab/` modules `head.js`'s lab gate imports, at `/lab/`), `VIEWS` the view candidates (today `view`), `SERVER_FEATURES` as before; `image.yml` pushes `<commit>` and `<commit>-dev` and checks the built prod web image for lab files; `deploy.sh stats` runs the dev pair; the WASM client stays in both; prod's page files byte-equal to the parent's; `deploy/README.md` §Dev and prod images; `claude/work-ledger:docs/queue/IMAGES-DEV-PROD-BUILD.md`); IMAGES-DEV-PROD-BUILD-FIX 2026-12-11 (`claude/images-dev-prod-build-fix` from `claude/release-v0` `17fdb8629`: `scripts/check_lab_absent.sh` searches the whole prod web set, where it looked only in `client/` while the web stage now copies `/web/` whole (its review's M1); `deploy/web-files_test.sh` asserts prod has no `lab/` and dev's `lab/` is exactly the seven (m1); each fails on its mutant and passed it before; `claude/work-ledger:docs/queue/IMAGES-DEV-PROD-BUILD-FIX.md`); IDLE-WORKER-FIX 2026-12-16 (`claude/idle-worker-fix` from `claude/release-v0` `458c6c1c3`: a failed connect of the early dial ends its downloader worker, one line in `client/viewer/viewer.js`; `lab/page-open/stale-port.mjs`'s served-port case brought over from `claude/v0-test-gaps-client-2` expecting the downloader stopped, failing before the line and passing after; a page that dials only from the list still keeps its downloader after a failed connect, the view holding it (*derived* from the code, not run); `claude/work-ledger:docs/queue/IDLE-WORKER-FIX.md`); DEMO-LICENCES 2026-12-16 (`claude/demo-licences` from `claude/release-v0` `458c6c1c3`, not merged: [`docs/studies.md`](../studies.md) §The demo's series, each of the twelve sets `scripts/demo-series.sh` builds with its collection, licence and citation as `idc-index` 0.13.7 (IDC v25) and DataCite record them, all CC BY 4.0, which allows a public demo with credit; the list page links there; `claude/work-ledger:docs/queue/DEMO-LICENCES.md`); DEMO-LICENCES-FIX 2026-12-16 (`claude/demo-licences`, PR 542, not merged: the viewer page carries the credit too, a link in its bar; both pages link to [`docs/studies.md`](../studies.md) §The demo's series on `claude/release-v0`, where the demo deploys from, not on `main`, where it is absent until the release); DEMO-LICENCES-FIX-2 2026-12-16 (`claude/demo-licences` `067ba6730`, PR 542, merged `--no-ff` at `80c6114db` by DEMO-LICENCES-FIX-2-REVIEW with no blocker: `claude/release-v0`'s tip merged in, its bar and `#ask` text kept whole and the credit link added after the status; [`docs/studies.md`](../studies.md) names the series index's `license_short_name` as the licence's source; the bar check passes at seven phone sizes and 1280 x 800; `claude/work-ledger:docs/queue/DEMO-LICENCES-FIX-2.md`); DEPLOY-CMD 2026-12-16 (`claude/deploy-cmd` from `claude/release-v0` `e96de243f`, merged `--no-ff` at `1e0d613e0` by DEPLOY-CMD-REVIEW with no blocker; the brief's item 5 (`image.yml`'s `manifest` needing `server-tests-arm64`) not in it, DEPLOY-CMD-FIX: `deploy/deploy.sh <commit>` pulls CI's two images at a commit of `claude/release-v0` or `main`, keeps the running ones as `:previous`, starts them under `compose.host.yml` and runs the five browserless checks of `deploy/README.md` §The checks from outside at `DOMAIN`, putting the images and the clone's commit before back on a failed start or check; `deploy/host-setup.sh`, once a host: folders, the firewall's rules saved (ufw or iptables-persistent), certbot's pair and hook, `deploy/.env`; both shown only with docker, git, curl, ufw and iptables stubbed, every claim mutated, never on a real host; `lab/host/deploy.sh` kept apart, a rollback there would time the commit before; `claude/work-ledger:docs/queue/DEPLOY-CMD.md`); USAGE-MERGES 2026-12-16 (PR 553, `claude/gate-no-daemon` `dd33224f2`, merged `--no-ff` at `5ae88bcec`: the decoders' rebuild skipped by name when no docker daemon answers, failed under `CI=true`; push gate green on `fb4ccf318`; PR 539 merged at the tip leaves `check_links` red, so it and PRs 550 and 540 wait on LINE-DOCS-RELEASE-FIX-2 and USAGE-MERGES-2; `claude/work-ledger:docs/queue/USAGE-MERGES.md`)

## V0: what this branch carries over `main` (2026-12-09, at `4c07d34da`)

`main` (`ab2cc0fb0`, 12-04) is an ancestor; 334 commits ahead, none behind. Every piece entered `--no-ff` at the commit a session that
did not write it reviewed with no blocker open; each gather was then re-read blind. Reviews are `docs/queue/<ROW>.md` on `claude/work-ledger`.

| piece | what it does | review | gate |
| --- | --- | --- | --- |
| the 12-04 and 12-07 releases (PR 493 in PR 494, base `972b5fe3b`) | the phone's screen and list, full screen, the lossless slice that comes back after an outage, the pair's check off the first picture, frame copy, the warm list and the dialling link | RELEASE-1204-REVIEW; RELEASE-1207-REVIEW, its blocker fixed, RELEASE-1207-FIX-REVIEW | whole, at each release |
| the front door: origin check, session bound, no plain-HTTP page and HSTS, certificate renewal, health probe, dependency audit (quinn-proto 0.11.19, serde_json 1.0.157) | only the dialled host's pages connect; at most 256 sessions, 16 an address (1024 and 64 until 2026-12-16); renewal without a manual restart | each branch's -FIX-REVIEW; DEP-SERDE-JSON-REVIEW | whole, at `1e041ffce` and `60dc748e1` |
| a frame failing its check never painted; a frame lost with the connection wanted again; a decoder's group hold | what a reader sees stays exact through failures | EXACT-FAILED-BLOCKED-, OUTAGE-WITHHELD-FIX-, GROUP-HOLD-LOSS-REVIEW | whole, `1e041ffce` |
| `wt-pacs/1` only under `--raw-quic`; fsync around the pack's rename; the manifest preloaded; gate flakes; CI on `claude/release-*` | smaller default server, a pack that survives a power cut (*theory*) | their reviews | whole, `1e041ffce` |
| the lab host's runner, the net check from GitHub-hosted machines, the WebSocket behind nginx on TCP 443 | measurement from outside; the fallback on the usual port | LAB-HOST-*, NET-CHECK-BUILD-, WS-NGINX-443-REVIEW | whole, `4c45b8e42` |
| renewal that never half-finishes, README run steps, four tests, the scrub's dashed addresses, the host's firewall chains, two front-door notes | | their six reviews | whole, `4c07d34da`; CI green |
| documents: the client's made true, `transport.md`, the API page (`docs/design/api-v0.md`) | | their reviews | link check |
| the images for `linux/arm64` beside `linux/amd64` (2026-12-16) | one tag per commit pulls the host's own platform; the server's tests pass on ARM64 (`deploy/README.md` §ARM64), and the joined tag waits on them (DEPLOY-CMD-FIX, 2026-12-16) | ARM-IMAGE-REVIEW, DEPLOY-CMD-FIX-REVIEW | image run 49826930906, both platforms inspected; run 49847517838, `manifest` after both |

**Measured, and where.** *Loopback or emulated, one cloud VM*: an unloaded open is a tie with its parent, a crowded one +0.2 ms
([admission](../transport/evidence/admission.md)); the dialling link saves 0.97 round trips to frame 0
([open-dial-first](../client/evidence/open-dial-first.md)); the warm list about 3 on a first visit, at 434 KB of `/client/` a list
visit ([list-preload](../client/evidence/list-preload.md)); the fsync +82 ms median on 107 MB ([disk layout](../disk-layout/README.md)).
*Over the internet, GitHub-hosted runners to the lab host, whose ceiling is not measured yet*: the ultrasound clip exact on all three
transports, 18 of 18 openings, 3 to 4 s whole; host networking against Docker's publish a tie (2.77 s, 54 of 54 exact); the lossless
slice on UDP 4434 1.2 to 1.8 s after the press, 9 of 9, and a corrupted fingerprint refused 9 of 9 (`claude/work-ledger:docs/queue/HOST-FIRST-RUN-FIX.md`,
`HOST-T7-PUBLISH.md`, `HOST-EXACT-4434.md`; one ~50 Mbit/s host, runners in regions GitHub picks).
Not measured: T1 to T6, T8, T9, T11 of the V0 inventory (a phone, real links, the host's ceiling). Never run: Firefox, WebKit, nginx here.

**Open, and whose.** *The owner's*: the word below; who may open a study (ACCESS-OPTIONS), and with it the DNS-rebinding gap
([origin-rebinding](../transport/evidence/origin-rebinding.md)); the API page's six decisions and the three deletions; the warm list's
data on cellular (T10); closing the PRs into `main` this branch carries; one clause about the host's image in `docs/design/lab-host.md` §9.
*Rows*: TELEMETRY-ONE-STEP-REBASE running, then its review; reviewed and waiting for a gather (none queued): `claude/v0-test-gaps-client-2`,
the host checks' branches (`host-first-run-fix`, `host-t7-publish`, `host-exact-4434`), `paint-edge-row` and `snapped-quad` (two link-check
failures first); a failed dial keeps an idle downloader worker (V0-TEST-GAPS-CLIENT-2-REVIEW m2; the early dial's closed by IDLE-WORKER-FIX, 12-16, PR 546 merged at `9eaecd509` by IDLE-WORKER-FIX-REVIEW); the host rows of 12-09 to 12-11.

**Ranked streams under `bbr`, 2026-12-11 (RANKED-ADOPT, `claude/ranked-adopt`, under review).** Every frame on its own
stream, asks ranked first, `bbr` the default, the downloader's decode fix: against this branch on the relay's five forms
it costs in none of 30 readings, helps in 18, and 0 of 300 visits failed ([`../adr/stream-shape.md`](../adr/stream-shape.md) §Adopted).
Not re-measured under `bbr`: the blink `cubic-restart` was chosen for, the clean and jitter cells where `bbr` cost 2-13 %.

**Data usage presets, no element (the owner, 2026-12-15).** The release carries the four presets, nearby the default; the element
view is shelved and reverted (`claude/element-shelve`, [`codecs.md`](codecs.md) §In flight, [`../design/us-element-play.md`](../design/us-element-play.md)).
Named on demand, nearby (was window), wider (was read-ahead) and whole series since 2026-12-16, no aliases (PRESET-NAMES,
PR 547 merged at `388d2fde0` by PRESET-NAMES-REVIEW; [`client.md`](client.md)).

**Admission at a quarter and a CPU limit, 2026-12-16 (SERVER-LIMITS, `claude/server-limits`, under review).** The owner's
quarter: 256 sessions in all, 16 an address; each server container capped at `SERVER_CPUS` cores, default 2, a guess
(`deploy/README.md` §Container settings). Measured: tokio's workers follow the quota (4 cores, 2 workers under `--cpus 2`),
so no thread count needs changing. Not measured: either number under load.
*2026-12-16, SERVER-LIMITS-FIX (`claude/server-limits-fix`, PR 549, merged at `214b2ce3a` by SERVER-LIMITS-FIX-REVIEW; the push's CI green)*: the merge turned CI red on the viewer's phone check.
Cause shown: under CI's Chromium 141 a closed page's session stays counted to the 30 s idle timeout, and the check's 16 phone
pages from 127.0.0.1 fill the bound of 16; the check's own server now admits 64 an address, the product's 16 unchanged
([admission](../transport/evidence/admission.md) §2026-12-16).

**The gate without a docker daemon, 2026-12-16 (GATE-NO-DAEMON, `claude/gate-no-daemon`, under review).** A container with
docker installed and no daemon answering skips the decoders' rebuild by name, as one without docker does; under `CI=true` it
fails that step instead, so CI keeps the rebuild. Checked in a cloud container with no daemon: the full gate green with the
step skipped by name; the step alone fails under `CI=true`; each guard removed, its case turns (`docs/queue/GATE-NO-DAEMON.md`).

**The word.** "merge #509": PR 509 (draft, `claude/release-v0` into `main`) merged as a merge commit by the owner. Its body lists the first
gather only; this section holds the rest. Whether the rows above enter first is the owner's choice: none is a blocker.

## Goal

Get finished, reviewed work from the lines into `main`, keep `main` deployment-ready, and keep the branch and PR set
small enough that every open item has an owner and a next step.

## State now (2026-11-10)

* `main` is at #319 (`patch_crate.sh` with `git apply`); before it, #184 (rustls 0.23.46, rustls-webpki 0.103.16,
  tokio 1.53.3 for RustSec advisories, 2026-10-26).
* About 230 remote branches and about 190 open PRs, nearly all drafts. The full table, with a proposed action per
  branch, is `docs/inventory-2026-11-09.md` on `claude/repo-inventory` (temporary, no PR; it is removed once the
  owner has decided).
* `claude/av1-unified-mainbase` is the de-facto integration branch: 62 commits ahead of `main`, 3 behind; 65 open PRs
  target it. Its product change is small (`client/decode/av1*.js`: one-pass merge on by default, a signed 8-bit range
  fix; two `ingest/` fixes); the rest is `lab/av1` and `docs/`.
* On 2026-10-30 the drafts were folded into one branch per line: `claude/core` (#250, client and native),
  `claude/line-server` (#254), `claude/line-hygiene` (#256), `claude/line-pacs` (#258, not for merge yet),
  `claude/line-viewer` (#255, parked). Most older drafts are carried by one of these and need closing, not review.
* **The path into `main` is one branch**, `claude/core-next` (draft PR into `claude/core`), each step its own `--no-ff`
  merge with its conflicts recorded in the PR body: `gate.yml` gives PRs into `claude/core` CI (the plan's O1); then
  `core-ci-deploy` (the image copies `client/native`), `core-int8` and its fixes, the demo branches (`oq-ingest`,
  `oq-client-fixes`, `oq-depth-cut`, `demo-e2e`, `phone-setup`, `phone-pair`, with their fixes), #289, #299, #302,
  `claude/av1-unified-mainbase` (in place of #303) and `main`. The order is `claude/plan:docs/lines/plan.md`'s (the
  demo first, the fold's merges after it), which differs from §Open 2's.
* The glossary has one row each for *optimal quality*, *exact series*, *depth cut* and *pairing*; *lossy series* is
  gone as a second name, in code comments and docs too.
* **CI `deploy` fails on `claude/core`**: the root `Cargo.toml` lists `claude/core:client/native`, which
  `deploy/Containerfile` does not copy. `main` would stop being deployment-ready if `core` merged as it is. *Fixed on `claude/core-next`* by
  `core-ci-deploy` (the image copies `client/native`).
* **The gate in a fresh cloud session** (2026-11-10, `claude/gate-cloud`): the "exact … undefined" failures were the
  HTJ2K frame check run without `client/decode/wasm/built/xxh3`, which needs `build.sh`'s Docker, and the daemon is
  not started there. That check now skips by name like the AV1 one; with the README's cloud lines the full gate is
  OK on `main` and on `claude/oq-depth-cut`, skipping only nginx and the GL-display arms. `ingest/.build` is not
  checked for staleness: one built from another branch fails `lossy_test.py`.
* 89 open PR bodies carry a "Generated with/by" line and a session link, and many commits a Co-Authored-By trailer
  (listed in the inventory). New work must not add either (`CLAUDE.md` §Agents).

* **CLEAN-PRODUCT (2026-11-11)**, `claude/clean-product` into `claude/demo-fixes-2`: the gate's absence check
  `scripts/check_lab_absent.sh` (the deploy images' stages copy nothing from `lab/`, the default build compiles no
  lab source, the web image ships no check or lab module, only `head.js` names a `lab/` module), and items 11–15 of
  `docs/reviews/experiments-off.md` (on `claude/demo-clean`): the page hooks in `lab/viewer/hooks.js`, the check's
  modules out of the web image, the server's three lab flags behind `lab-levers`, `onePass` and `reuseCopyBuffer`
  retired. Not done: item 16 (below); item 11's removal waits for the owner.
  CLEAN-REVIEW (2026-11-11, after FREEZE-E2E's merge `157b7109`): no blocker; each change reverted is caught, the
  absence check fails on the old tree; F1–F5 for the owner in [`docs/reviews/clean-product.md`](../reviews/clean-product.md)
  (F1: the device kit's `asksfirst` arm needs a `lab-levers` image).

* **The two merge words** (2026-11-11): #367 (`claude/demo-fixes-2` into `claude/core`), then #250 (`claude/core`
  into `main`), merge commits, after FREEZE-E2E. `main` is an ancestor of the tip and `claude/core` is too, so neither
  word resolves anything and `main` ends with the demo commit's tree. The order, the checks before each word, what
  the two carry in full (76 branches, 63 open PRs) and what not (221, 176) with why: [`../reviews/merge-plan.md`](../reviews/merge-plan.md).
* **RELEASE-ASKS-FIRST (2026-12-02)**, `claude/release-asks-first` into `claude/eval-release`: the server sends every
  frame on its own stream, asks ranked above the fill, the one shape; `--stream-mode` and the lab's
  `--ask-stream-priority` removed. Timed against the parent on `dbts_b1` (one container, relay links): a jump during
  a fill ×0.49–0.57 on LTE, ×0.15–0.26 on LOSS, nothing worse
  ([`../adr/stream-shape.md`](../adr/stream-shape.md) §Asks first). Reviewed (PR 473, two blockers).
  **RELEASE-ASKS-FIRST-FIX (2026-12-02): not in the 2026-12-04 release.** Two loss-free deep queues timed, pre-registered
  (103 Mbit/s behind 360 ms, 18 Mbit/s behind 800 ms): the fill after a jump ×1.06–1.07 slower; with a 6 MiB send
  window (page-runs' arm) on all five links, slower again in seven cells (fill ×1.06–1.12, jump ×1.07–1.10). The shared
  stream ships; the branch waits for next week, its open question the ~0.87 MB more sent after a jump at 18/800.
  The five stale doc passages corrected on the branch.
  **RELEASE-ASKS-FIRST-FIX-REVIEW (2026-12-03): no blocker; not merged, by the rule.** Pre-registration before the
  rows, no cell re-picked, the summaries reproduce byte for byte; DEEP18's fill after a jump worse in both arms with
  intervals clear of 1. Full gate green on the branch with the tip merged. PR 473 stays a draft for a later queue.
  **RANKED-DEEP-CAUSE (2026-12-10): the cause found**, on `claude/ranked-deep-cause` from this branch: the opening
  fill's frames written into quinn before a jump are all sent, wanted or not; one stream per frame lifts the shared
  stream's credit that held the writer at 14 frames, so 16 are written and two stale frames (0.93 MB) cross, 98 % of the
  extra delivered bytes, with the losses they add in the full FIFO; nothing is sent twice. The send window held at cwnd
  (`--send-window-follows-cwnd`) removes it (9 frames ahead); `bbr` leaves it but removes its cost (no loss). One DBT
  volume, DEEP18 on the relay; [`../adr/stream-shape.md`](../adr/stream-shape.md) §Why ranked streams cost behind a deep queue.
  *Corrected 2026-12-10 (RANKED-DEEP-CAUSE-FIX): "all sent, wanted or not" holds under Cubic (P, A, AW: every byte
  written delivered) and not under `bbr`, where of the 16 frames begun only about 8 (J1) and 9 (J3) frames' bytes crossed
  (delivered / written 0.686 and 0.797, *derived*): the asked frames overtook the rest and the visit ended first. So
  `bbr` does not leave the stale frames to cost their link time; it keeps most of them out of the fill. Whether frames
  begun cross depends on how much had left quinn when the ask came (*theory*); nothing shows a stream reset would
  remove A's cost. The verdict on A against P (98 %) stands.*
  **RANKED-LEVERS (2026-12-10): ranked streams under `bbr` are the arm that follows the link**, on
  `claude/ranked-deep-cause`: seven arms on all five relay forms, cells J1, J3 and K (`?window=v0`), 525 visits. Against
  P, AB (ranks, `bbr`) costs in none of 30 readings and helps in 18 (DEEP18 fill ×0.64, jump ×0.22; LOSS fill ×0.19); `bbr`
  on the release alone barely moves DEEP18's fill (×0.98): ranks skip the server's queue, `bbr` shortens the router's,
  and they pay together. W (send window at cwnd) costs under bursty loss and on top of `bbr`. Ranked arms alone failed 7
  of 120 visits on the lossy forms ("did not decode"), cause unread. CLEAN and DEEP103 are client-bound here: all ties.
  [`../adr/stream-shape.md`](../adr/stream-shape.md) §The levers after a jump.
  **DECODE-FAIL-RANKED (2026-12-11): the ranked-only failure is a client bug**, fixed on `claude/decode-fail-ranked`
  (from `claude/frame-size-scale`): a jump's ask forgot the ended fill's frames still on the wire, and with ranked streams
  a later frame of the same group could already be in hand, so it failed. The record is now kept while a later frame of
  its group waits on it. On the relay (AB, LONG, J1 and J3) 5 of 30 visits failed before the fix, 0 of 30 after.
  *Fix, 12-11 (DECODE-FAIL-RANKED-FIX)*: the kept record is owed as an ask, so a resumed or recycled session asks it
  again; before, its group was silently never shown (the review's B1).
  [`../adr/stream-shape.md`](../adr/stream-shape.md) §Decode failures under ranked streams.
## Open (ordered)

1. The owner decides the inventory's proposed actions (merge, keep, archive, delete, close).
2. The demo path into `main` by 2026-11-13: the demo tip is `claude/demo-fixes-2` (PR 367 into `claude/core`), built
   on `claude/core-next` (PR 351), `claude/demo-fixes-0` (PR 355) and `claude/demo-fixes-1` (PR 363), each carried by
   the next. After FREEZE-E2E the owner gives two merge words, PR 367 then PR 250, as merge commits; the PRs and
   branches they carry in full are listed by MERGE-PLAN (`claude/merge-plan:docs/reviews/merge-plan.md`) and closed
   or deleted after. Nothing reaches `main` uncleaned (`docs/lines/optimal-quality.md` §Open 2 at `4c84013ed`).
   Pre-main review of `main...claude/demo-fixes-0` (2026-11-11, for MAIN-REVIEW): no blocker, 11 should-fix, the
   gate green; [`../reviews/pre-main.md`](../reviews/pre-main.md).
3. The proposed order into `main` after that: `av1-unified-mainbase` ← `line-hygiene` ← `line-server` ← `core` ←
   `line-pacs`; `line-viewer` stays parked. LINES-READY (2026-11-12, `claude/lines-ready:docs/reviews/lines-ready.md`):
   none of the four line branches merges onto the demo tip without conflicts (hygiene 29 files, server 3, pacs 6,
   viewer 6), and none is carried by it, by patch; its §7 maps each line doc to its `claude/unified-<line>` branch.
4. Where the archive index lives (33 `archive/*` tags exist, no index file on `main`; `docs/archive.md` is a candidate).
5. After word 2, re-run the merge plan's §5 ancestry against `main`, then close and delete what it shows carried,
   keeping every branch that is still the base of an open PR (the plan's §4.1).
6. Strip "Generated by" lines from the PR bodies listed in the inventory; trailers stay in history unless the owner
   approves a rewrite.
6. **The lab crates out of the root workspace** (experiments-off item 16), a structural proposal for the owner: the
   image's build stage copies the six `lab/` crates because they are workspace members, and cargo must load
   `lab/cc-classify` and `lab/server-telemetry`, sources included, to resolve `series-server` even with their features
   off (tried 2026-11-11: without them `cargo build --locked -p series-server` fails to read their manifests). The
   change: a workspace manifest of its own under `lab/` (proposed, not written) for the four crates no product feature names, its own lock file,
   the gate's `cargo test` steps for them run there; the two crates `series-server`'s lab features name stay
   members, or those features move behind a path the image does not copy. Decides: whether one lock file across
   product and lab is worth the copy. No deploy image carries a lab crate today (the absence check).
   **Built 2026-11-21** (UNIFIED-LAB-WORKSPACE, `claude/lab-workspace`, a draft PR into `claude/unified`; the owner's
   merge is the yes): `lab/Cargo.toml` holds the five crates no product feature names (`disk-access-bench`,
   `container-bench`, `window-harness`, `telemetry-bench`, `metadata-store`; seven lab members on `claude/unified`
   since this item was written, two of them `series-server`'s), with its own lock pruned from the root's (no version
   moved) and the root's patches and release profile; `cc-classify` and `server-telemetry` stay root members, so the
   image still copies those two. `lab/.cargo/config.toml` keeps the binaries in the root's `target/`.
   **Merged 2026-12-01** into `claude/eval-release` (RELEASE-REMOVALS, `0519a4afd`): `metadata-store` leaves the
   root, `noise-ingest` stays a root member and joins `lab/Cargo.toml`'s `exclude`. Open: the two locks can drift
   (PR 424's review m1); no gate step compares them.
7. **Item 11, the frame clock** (the owner's yes): `dd2c3902` on `claude/clean-product` removes its arms, page and
   driver (a protocol built and smoke-run on 2026-10-30, never run, run by no line); `24b80bcd` restores them.
   On a yes, `git revert 24b80bcd`. `dd2c3902`'s message reads as a revert by mistake; it is the removal.
   *Corrected 2026-11-19:* it was run on `claude/core-clock` on 2026-11-03, before either commit: Chromium, 280 runs, no verdict (the host
   saturates; `docs/client/evidence/frame-clock-in-a-worker.md`). The revert is proposed as `claude/remove-frame-clock`
   (UNIFIED-REMOVALS), a draft PR; it keeps the rows, the score, the busy page and the phase.
   UNIFIED-REMOVALS-REVIEW (2026-11-21, PR 411's body): no blocker; gate OK on the merge with `claude/unified`; m1 the evidence
   file's driver commit lacks the screen (`fa235641` reproduces the verdict), m2 the run predates both commits.
   **Merged 2026-12-01** into `claude/eval-release` (RELEASE-REMOVALS, `6dea48491`), m1 and m2 fixed.

8. **Stage B of the unification** (row MERGE-B, 2026-11-15): `claude/unified` holds `claude/merge-a-client` with
   `merge-a-codecs`, `merge-a-server`, `unified-pacs` and `line-hygiene` merged `--no-ff`, each message naming every
   conflicted file and its reason; `server.rs`'s written resolution is B3's message. The gate passes, `demo-check.mjs`
   passes in both views on `dbts_a1`, the web image builds. Draft PR into `main`, "do not merge: review"; owed
   MERGE-B-REVIEW by a session that merged nothing in it, then COMPLEXITY-AUDIT. Reviewed 2026-11-16 (PR 402
   §Review): one blocker, B2's `scripts/gate.sh` dropped two of `merge-a-server`'s gate checks (row 258's verdict
   rule; the lab levers' `with_fill_resumes with_an_ask_stream` tests). MERGE-B-FIX (2026-11-16, `acea7a10`)
   restored both; each fails with its code broken; the gate passes, 58 steps. Reviewed (MERGE-B-FIX-REVIEW,
   2026-11-16, PR 402 §Fix review): the blocker closed, no blocker left; owed PR-TRIAGE. The audit
   (`claude/work-ledger:docs/queue/COMPLEXITY-AUDIT-report.md`, 2026-11-16) ranked nine items; UNIFIED-CLEAN
   (2026-11-16) did its mechanical ones, each one commit: the empty gate step, the owner's name in two docs, one name
   for optimal quality in the glossary, the line index. Waiting: the two study-DB schemas (a fix, the PACS line's
   schema choice), the two group-file readers and the lab-lever field pairs (proposals), `handoff/` and `lab/`'s
   growth (the owner's yes), and turning `codecs.md`, `metadata.md` and `viewer.md` into work state as PR 384 did
   for the client's three. UNIFIED-CLEAN also found two more of line-hygiene's gate checks that B4 dropped, and put
   both back (the notices check; every `series-server` test under `lab-levers`, unfiltered). Gate OK, 58 steps.
   Reviewed (UNIFIED-CLEAN-REVIEW, 2026-11-16, PR 402 §Clean review): no blocker; one docs line to correct in
   `README.md` (§Simplify and R1). PR-TRIAGE (2026-11-16, `claude/work-ledger:docs/queue/PR-TRIAGE-report.md`): of
   269 open PRs, 241 carried (237 to close, the 4 staging PRs with M8's swap), 5 owed a later pass (docs), 4 needing
   a fix first, 12 proposals waiting on M3, M5 or M6, 7 superseded; closing is the owner's.
   AUDIT-MECHANICAL (2026-11-17, `2b0064cb`): the owner's name out of `handoff/` as well (the owner's yes), the last
   of audit item 2's three files; items 3 and 4 found done by UNIFIED-CLEAN. `handoff/`'s removal still waits; proposed 2026-11-19 as `claude/remove-handoff` (UNIFIED-REMOVALS), a draft PR; merged into `claude/eval-release` 2026-12-01 (RELEASE-REMOVALS).
   UNIFIED-REMOVALS-REVIEW (2026-11-21, PR 412's body): no blocker, no minor; nothing reads `handoff/`; gate `--quick` OK.
   AUDIT-MECHANICAL-REVIEW (2026-11-17, PR 402's body): no blocker; one minor, a product use of *lossy stream*.
   DOCS-SYNC-1119 (2026-11-19, amendment 26): LATER-PASS's merges redone (PRs 384, 392, 359, 396; 397 has `lab/`
   paths and stays a draft), then the reviewed docs-only branches `report-plan`, `transport-design` and `cache-plan`,
   each `--no-ff` with its conflicts named in its message; `gate.sh --quick` OK, its skips named in the row's status file.
   DOCS-SYNC-1120 (2026-11-20): `device-theory` (PR 414, re-review with no blocker open), `--no-ff`, no conflict;
   `transport-design`'s §6.6 not merged (a run with no review row yet), the owner's to judge.
   UNIFIED-LEVERS (2026-11-21, `claude/lab-levers-one-field`, PR 423): audit item 6's lever
   pairs in `Sessions::new` become one `lab-levers` line, `LabLevers::onto`; not the audit's one `LabLevers` field,
   which the gate refused (`check_telemetry_absent.sh`: a lever's flag in the default binary). Default build's
   served bytes unchanged; the `--advise-tile-names` path has no test, before and after. Owed: UNIFIED-BUILDS-REVIEW.
   UNIFIED-NAMES (2026-11-22, `claude/names-unified`): NAMES-1's leftovers, one commit each: `exactSource` →
   `exactClient`; `requestExactFrame` and `info.path` where four lab pages still read them (`r3_arm.test.mjs` failed on
   the base); the mark and the status line say *no digest*; the product's *lossy stream* in
   `rules-for-showing-lossy-pictures.md`. Owed: UNIFIED-SIMPLIFY-REVIEW.
   SELINUX-BUILD-RESTORE (2026-11-23, `claude/selinux-build-restore`, draft PR into unified): B2's merge
   (`dd681539d`) took the tip's form of the client and deploy files and so dropped every hunk of `5ce4f0876` (the
   decoder build unlabelled on SELinux hosts; rootless podman's run); restored, the gate OK. The same rule's other
   absent hunks (twelve commits, a line match) are listed in that PR's body, unjudged.
   Reviewed (SELINUX-BUILD-RESTORE-REVIEW, 2026-11-23, PR 433's body): no blocker; three minors.
   UNIFIED-SYNC-1124 (2026-11-24, amendment 28 rule 1): 20 PRs merged `--no-ff` onto `4a2b4277f`, tip `b7cc007f7`
   (415, 416, 428, 432, 423, 425, 426, 427, 433, 410, 407, 417, 422, 421, 429, 430, 431, 434, 435, 437; each merge
   message names its conflicts); `scripts/gate.sh` full on the merged tree, OK in 722 s. Each PR commented and closed.
   Skipped, with why: 420 (commits after its last review), 413, 418, 419 (review owed), 438 (blocker open), 439
   (review owed then), 411, 412, 424 (structural, the owner's item 1), 406, 408 (rigs), 404, 405, 409 (do not merge).
   EVAL-RELEASE (2026-11-24, `claude/eval-release` from `b059388b6`): COMPLEXITY-AUDIT re-derived on the tip, items
   1-4 and 6 landed, so no cleanup commit; items 5, 7, 8, `handoff/`, P4-P8, P10, S2 and S5 one line each in
   `docs/reviews/eval-release.md` with the page that holds them.
   EVAL-RELEASE-REVIEW (2026-11-25): no blocker; m1-m4 and two nits in `eval-release.md` §Review (`handoff/` is PR 412
   on item 1; PR 426's two minors taken for one commit). Owed: EVAL-RELEASE-PR.
   UNIFIED-SYNC-1125 (2026-11-25, amendment 28 rule 1): 11 PRs merged `--no-ff` onto `b059388b6` (413, 418, 419,
   439, 440, 442, 443, 444, 445, 447, 448), then `defaults.md`'s link to the folded `optimal-quality.md` and the deploy
   image's copy of `lab/noise-ingest` (a workspace member since 413), tip `8459a0a7b`. CI run 45596759058: gate OK in
   954 s, the job failing only on the known skip of the pair's invariants (as at `b059388b6`). Each PR commented.
   Skipped: 438 (code conflict in `client/view/controller.js`, `client/viewer/viewer.js`); the rest as 1124 left them.
   UNIFIED-SYNC-1126 (2026-11-26, amendment 28 rule 1): 441 and 446 merged `--no-ff` onto `07f700b78`, tip `da65e4530`
   (446's merge kept both entries of `docs/lines/client.md`); `scripts/gate.sh` full on the merged tree, OK in 938 s, a
   local cloud run that also skipped the native painter and window, the stacks end to end and the web host's check (no
   lavapipe, fetched fixtures or nginx). The merge comments were refused to the session; GitHub closed both as merged.
   Skipped: 438 (code conflict, as in 1125), 420 (VL-READS' commits after its last review); the rest as 1124 left them.
   GATE-CI (2026-11-24, `claude/gate-ci`, draft PR into unified): `gate.yml` runs on PRs into and pushes to
   `claude/unified` and `claude/eval-release`. Its run on unified's tip through PR 402 (run 45345879478, *measured*)
   passed `scripts/gate.sh` in 620 s with the native painter, the window and the web host's check run, and failed
   the job on one skip the workflow does not allow: `pair_contract_test.py`'s "the pair's invariants: no writer"
   (a known gap held on `ingest-optimal-quality` item 1), so final-state condition 5 is unmet while it prints.
   US-END-TO-END (2026-11-24, `claude/us-end-to-end`, draft PR into unified): the evaluation release's condition 2 as
   a gate step, `scripts/stacks_end_to_end.sh` (`docs/FIXTURES.md` §Stacks end to end): `usb_cine`, `usb_cine_rgb` and
   `dbts_a1` through the DICOM ingest, held to their pins, every frame exact in the page and the view worker; skipped by
   name until the three sets are fetched. US-END-TO-END-REVIEW (one blocker) and US-END-TO-END-FIX (2026-11-24): the
   gate workflow caches the three sets, fetching them on a miss, so CI runs the step; the served bundle's own digests,
   not the metadata beside it, are held to the pin (the same-length swap now fails); the US object's limit named.
   Owed: US-END-TO-END-FIX-REVIEW.
   UNIFIED-SYNC-1127 (2026-11-27, amendment 28 rule 1): nothing newly eligible for `claude/unified`, which stays
   `b86f69ee3` (438: code conflict in `client/view/controller.js`, `client/viewer/viewer.js`; 420: VL-READS' commits
   unreviewed; the rest as 1124 left them). `claude/unified` merged `--no-ff` into `claude/eval-release` at
   `fe3cecb76`, conflict in this file only (both entries kept); `scripts/gate.sh` full on it, OK in 713 s, skipping
   the pair's invariants, the native painter and window, the stacks end to end, the viewer's cross-codec arm and
   Firefox, and the web host's check (one 4-core cloud container: no writer, lavapipe, fetched fixtures, GL or nginx).
   EVAL-RELEASE-PR (2026-11-27): draft PR 450, `claude/eval-release` into `main`, "evaluation release candidate: the
   owner's review"; `final-state.md` §5: conditions 1, 2 (a function check) and 6 (phase 2's merges) met, 3 met only
   reworded, 4 and 5 not met, 7 not checked. CI on `be9f4eca8`: GATE OK in 882 s, the job failed on the unlisted skip
   "the pair's invariants" (also on `claude/unified`). Owed: the owner's word on PR 450, condition 5's skip.
   LAB-REMOVAL (2026-11-25, `claude/lab-removal` into `claude/eval-release`, draft): the 36 directories of
   `lab-list.md` §Re-read removed, recovered from `e0dd6d4fb` (no archive tag); the docs name that commit; gate OK.
   Its merge is the owner's yes to `unified-to-main` item 4. LAB-REMOVAL-REVIEW (2026-11-25): no blocker.
   RELEASE-REMOVALS (2026-12-01, the week's queue, Amendment 1): PRs 411, 412, 449 (no archive tag) and 424 merged
   `--no-ff` into `claude/eval-release` from `1fdb51eb7`, with 411's and 449's review minors fixed in two docs
   commits; `scripts/gate.sh` full on the merged tree, OK in 723 s (one 4-core cloud container; skipped: the pair's
   invariants, the native painter and window, the stacks end to end, the cross-codec arm and Firefox, nginx).
   RELEASE-FIX-CI (2026-12-01, `claude/release-fix-ci`, draft PR into `claude/eval-release`): that skip was
   `pair_contract_test.py` printing SKIPPED beside its own KNOWN GAP mark for the missing pair writer in `ingest.py`, a
   product gap and not a runner limit; the SKIPPED line is removed, the mark kept (it still fails the test once a
   writer lands). `ingest-optimal-quality` 1 (yes) makes the Rust ingest the pair's writer, so T3 against `ingest.py`
   may never run: whether T3 moves to the Rust writer is open.
   RELEASE-FIXES-REVIEW (2026-12-01): PRs 455, 454, 456, 457 and 452 reviewed blind (findings in each PR's body, no
   blocker) and merged `--no-ff` into `claude/eval-release` from `709c30963` in that order; `scripts/gate.sh` full on
   the merged tree, OK in 874 s (one 4-core cloud container; skipped: the native painter and window, the stacks end to
   end, the cross-codec arm and Firefox, nginx). For the owner: PR 452's one re-ask withholds every wanted frame for
   the page's life after a link drop longer than the re-dial budget (about 6-30 s, derived); whether one re-ask is
   enough stays open (`docs/client/design.md` §Open).
   CACHE-BUILD-MINIMAL-REVIEW (2026-12-02): PR 458 (the downloader's cache of coded frames) reviewed blind (findings
   in its body, no blocker, six minors) and merged `--no-ff` from `014822c5`; `scripts/gate.sh` full on the merged
   tree, every step OK but two skipped by name: nginx (none) and the decoders' docker rebuild (no docker daemon; the
   decoders untouched), the three absence checks run by hand, OK. Timed again against the parent, 24 rounds with a
   16-round A/A (`lab/cache-build/rows/review-*-1202.tsv`): no cell differs from the A/A. Owed before the
   release: the DBT volumes at CLEAN and LTE, the gain cells, Firefox, a phone.
   WINDOW-REFETCH-DIAGNOSIS-REVIEW (2026-12-02): PR 453 (a group in flight not asked again from its keyframe)
   reviewed blind (findings in its body, no blocker) and merged `--no-ff` on the tip holding PR 458; `scripts/gate.sh
   --quick` OK on the merged tree (skips by name: the ingest build, numpy, nginx, a GL display, Firefox). Seven of
   eight mutants caught; the predecessor-in-hand clause (M6) by none. A group still decoding when the want moves is
   still asked from its keyframe, on the parent too: row WINDOW-REFETCH-DECODING. Timed again, the merged tree
   against the tip, 6 ABBA rounds on the stand-in: 300 and 100 ms dwell identical; 50 ms forward 34 against 58
   frames, about 0.7 against 11.4 s waited, 0 against 4 failed (measured; rows
   `claude/work-ledger:docs/queue/WINDOW-REFETCH-DIAGNOSIS-REVIEW/cells.jsonl`).
   SIMPLIFY-BUILD-RAW (2026-12-01, `simplify-fable.md` §6.2 R3): `docs/phone-rows/raw/` (19 files, 54 005 lines,
   7.8 MB) removed from `claude/eval-release`; unchanged since `4e492c92`, which the README's Reproduce now extracts
   with `git archive` and the bare citations name.
   SIMPLIFY-BUILD-RAW-REVIEW (2026-12-02): PR 459 reviewed blind (findings in its body, no blocker, two minors fixed
   here: the `lab/phone` usage lines say `RAW_DIR`, the README's line rewrapped) and merged `--no-ff`; the README's
   Reproduce, run as written, prints output byte-identical to the parent's run over the in-tree rows.
   SIMPLIFY-BUILD-PAUSED (2026-12-01, `simplify-fable.md` §6.2 R5 only, Amendment 2: the native client and server
   stay): the carrier's experimental HTTP/3 listener removed (`quic.rs`, its test, the `quic` feature, its gate step;
   `h3`, `h3-quinn`, `fastrand` and `tokio-util` out of `Cargo.lock`); `docs/ingest/link.md` §12.4 and
   `docs/adr/pcs-transfer.md` §15 name its last commit, `014822c5e`. TCP stays the link. Draft PR into
   `claude/eval-release`; its review is SIMPLIFY-BUILD-PAUSED-REVIEW.
   SIMPLIFY-BUILD-PAUSED-REVIEW (2026-12-02): PR 460 reviewed blind (findings in its body, no blocker, two doc minors
   fixed after the merge) and merged `--no-ff`; `Cargo.lock` loses only what the `quic` feature pulled (`cargo tree
   -i` at `014822c5e`); `scripts/gate.sh` full on the merged tree OK in 976 s, the decoders' rebuild included (skips by
   name: lavapipe, Xvfb, the stacks end to end, a GL display, nginx).
   SIMPLIFY-BUILD-SETTINGS-REVIEW (2026-12-02): PR 461 (`simplify-fable.md` §6.2 C3–C5) reviewed blind, no blocker
   (findings in its body); its merge was refused (the push), so it was not merged; eleven files conflicted with PR 458 and 453, each resolved by keeping
   both sides' removals; its eight mutants re-run on the merged tree, all killed; timed against the release (20 ABBA
   rounds with an A/A arm), no slowdown; the gate's depth-cut step and `design.html` corrected.
   RELEASE-WS-SWITCH-REVIEW (2026-12-02): PR 464 (`?client=ws`, the WebSocket client chosen from the page's URL)
   reviewed blind (findings in its body, no blocker, one doc minor fixed after the merge) and merged `--no-ff` on the
   tip holding PR 463; `scripts/gate.sh --quick` OK on the merged tree, and `deploy/check_equivalence.sh --local` OK
   (nginx 1.24.0), the step the PR could not run. Six of six mutants caught. Over a real server started with
   `--websocket`, `?client=ws` loads the grey-16 series 3/3 exact in both views, cine and on demand (loopback,
   headless Chromium trusting the certificate by flag; rows `claude/work-ledger:docs/queue/RELEASE-WS-SWITCH-REVIEW/`).
   DOCS-SYNC-RELEASE (2026-12-02, the week's queue): the release's docs agree with the owner's answers of 11-30 to
   12-02 (Amendments 1 to 5), corrected in place: `docs/client/design.md` §Decided (the release's name, the neutral
   label, the scroll window, live metrics, PSNR and SSIM, one view, three deliveries, the resolution preview, fill or
   window, the WebSocket from the URL, the memory line, window v0) and §Open (where each delivery wins, the resolution
   preview's rule, what round 2 left open, the cache's residue assumed); `docs/glossary.md` (*evaluation release*,
   *bench-verified*, *delivery*, *resolution preview*, *scroll window*, the quality label's words); `docs/defaults.md`;
   `README.md`'s status line; the cache's "off" lines PR 458 leaves. Built state is said by the PR that builds it
   (458, 461, 463, 464, 466, `claude/fit-switch`). Draft PR into `claude/eval-release`; its review appended.
   DOCS-SYNC-RELEASE-REVIEW (2026-12-02): PR 467 reviewed blind (findings in its body, no blocker) and merged `--no-ff`
   on the tip holding PRs 458, 453, 459, 460, 463 and 464; every number it quotes found at its source. Fixed after the
   merge, as the queue's row asks once PR 458 is in: the "on this tree" and "(PR 458)" clauses now say the cache is
   built and on (`client/README.md`, `docs/CLIENTS.md`, `docs/client/design.html`, `docs/defaults.md`'s frame cache
   row), and the two older view rows of `docs/client/design.md` §Decided marked superseded by the one view.
   DESIGN-PAGES-DELIVERY (2026-12-02): `docs/design/delivery.md` on `claude/design-pages`, docs only: which delivery
   comes first, the phone's decode-bound fill, the *Lossless* mark and what the AV1 view may claim, one screen each,
   every number labelled and cited by permalink. The PR into `claude/eval-release` is opened by the last of the three
   design-page rows to finish.
   DESIGN-PAGES-CLIENT (2026-12-02): `docs/design/client.md` on `claude/design-pages` (the release's tip `d15ef333c`
   merged in first, for PR 458's `cache.js`), docs only: the app's one entry `View`, the view worker and round 2's
   reads, the memory window and window v0 (its predicted refusal), the cache of coded frames, one screen each. Its
   Mermaid diagrams were not rendered here; `check_links` 0 unresolved. The PR waits on DESIGN-PAGES-WIRE.
   DESIGN-PAGES-WIRE (2026-12-02): `docs/design/wire.md` on `claude/design-pages`, docs only: WebTransport as the one
   wire (QUIC against TCP from QUIC-TCP-SOURCES), asks before the bulk and the drain an ask waits behind, the link
   profiles (from `claude/link-profiles-map`, not yet in the release), the server's read path, one screen each. All
   ten Mermaid diagrams of the three pages rendered with mermaid 11.4.1 in headless Chromium (one of wire.md's fixed
   to parse); `check_links` 0 unresolved. The draft PR of the three pages into `claude/eval-release` opened.
   DESIGN-PAGES-REVIEW (2026-12-02): PRs 465 and 469 reviewed blind, not merged: 17 blockers, all wording or
   citation (a figure from the wrong client or host, a crossover stated past its source, a permalink to a file absent
   at its commit, the window and cache called unbuilt), about 70 numbers true to their sources; findings in each PR's
   body; rows DESIGN-PAGES-FIX and -FIX-REVIEW appended. Nothing measured.


**DOCS-GENERIC (2026-12-03).** The documents now describe only the project. Meetings, presenters, weekdays and a
demonstration's date are reworded, and every decision, date, number and source is kept. The before and after search,
with each remaining hit's reason: `claude/work-ledger:docs/queue/DOCS-GENERIC/` (draft PR 475, gate green).
DOCS-GENERIC-REVIEW (2026-12-03): PR 475 reviewed blind, no blocker, merged `--no-ff`; every number, date, label and
reference on a removed line counted against the added ones, only the brief's targets gone; findings in PR 475's body.
FIXTURES-GLANCE-REVIEW (2026-12-03): `docs/studies.md` checked against the files' own headers (242 files of every
set with a file link), ten viewer links opened and 298 other links answered; four plain-word errors corrected in place;
`ffdm_d`'s source corrected its collection on 2026-12-01, said in `FIXTURES.md` §AV1 data. Findings:
`claude/work-ledger:docs/queue/FIXTURES-GLANCE-REVIEW/pr-body.md`.

**The design map brought to `main` (2026-12-03).** `docs/design/README.md` read against the code and the other three
design pages at `main` `cf8e0176a`: the delivery switch's PR merged (474), the page view removed (466), the scroll fixes
(471, 478), the list of several series (476), the demo's sets (479), the cache's phone reopen, and the downloader, not
the view worker, keeping the coded bytes; state dated 2026-12-03. Docs only, a draft PR into `main`; nothing measured.

**The gate's flaky checks (2026-12-06, GATE-FLAKES, `claude/gate-flakes`, not merged).** Five checks named flaky by reviews,
each reproduced on a loaded 4-core cloud container or forced, then fixed in the check; no product file changed. The clock test
read the wall clock twice (now a clock set by hand); the browser rigs' worker check counted a worker Chromium still lists after
terminating it mid-script (now only a worker that answers counts); the finger check could take its still picture with the panel over
it after a tap held past 400 ms (forced; 0 of 40 loaded runs here); the phone check could find the panel about to hide just as it
pressed full screen (forced; 0 of 30); `check.mjs --strip`'s old failure did not recur on today's layout (0 of 120). Counts, mutants and forced runs: `claude/work-ledger:docs/queue/GATE-FLAKES.md`.

**Release V0 (2026-12-07, RELEASE-V0-GATHER, `claude/release-v0`, draft PR 509 into `main`, not merged: the owner's word).** Seventeen
reviewed branches merged `--no-ff` on `claude/release-2026-12-07` `972b5fe3b`; what each carries, the conflicts and what was left out are in
PR 509's body. The whole gate is OK at `f3c2dced2` with the dependency audit skipped. The audit, run there and in CI, fails on `serde_json`
1.0.151 (RUSTSEC-2026-0649 and -0650, published 2026-12-06): DEP-SERDE-JSON moved it to 1.0.157, and DEP-SERDE-JSON-REVIEW merged
it here (`60dc748e1`), the whole gate OK on the merged tree with the audit run. Owed: TELEMETRY-ONE-STEP-ONTO-V0, RELEASE-V0-GATHER-REVIEW.
2026-12-08, RELEASE-V0-GATHER-2: `claude/net-check` (`2f0888b20`), `claude/lab-host` (`89ec710c3`) and `claude/ws-nginx-443`
(`56d1c5016`) merged `--no-ff`, each at its last review's commit plus only that review's line note, no conflict; the whole gate
OK at `30a70d337` with the audit run (1105 s, 64 steps; skips named in `claude/work-ledger:docs/queue/RELEASE-V0-GATHER-2/`).
Owed: RELEASE-V0-GATHER-2-REVIEW.
2026-12-16, GATE-BRIEF (`docs/design/worker-usage.md` N7 on `claude/worker-usage`): `scripts/gate.sh --brief [--log PATH]`
on `claude/gate-brief`, draft PR into this branch. A passing run printed 1 701 bytes against 14 667 without it, and a
forced failure printed the same bytes plus one path line; counts and fixtures in `claude/work-ledger:docs/queue/GATE-BRIEF.md`.
Owed: GATE-BRIEF-REVIEW.

## Unification (the owner, 2026-11-09)

Every build adds code paths, tests and terms; before the owner steps back from steering, the repository is unified so
that unsupervised work starts from one clear state. For the sessions that take it on, in order:

1. Decide the inventory line by line (§Open 1), then archive or delete what it settles (`archive/<name>` tag plus one
   index line).
2. One path into `main` (§Open 2–3), each merge reviewed by a session that did not write it; nothing else merges.
3. One name per concept: reconcile `docs/glossary.md` across the merged branches (e.g. *exact series*, *optimal
   quality*, *pairing*, *lossy series*; done for these on `claude/core-next`), and rename in code where two names mean one thing.
4. One implementation per job: where two branches or two clients do the same work, keep one and record the other's
   removal; experiment flags that no line still uses leave `main`; lab code stays on its line branch.
5. Every line file in `docs/lines/` reflects the unified state; stale lines say so.

*2026-11-11 (the owner):* this is done as part of the demo, limited to the demo path, before 2026-11-13; the rest
after it (§Decisions, 2026-11-11). Understanding comes with it: the
findings-only rows of the night of 11-11 (OPT-SIMPLIFY, CLEAN-FIND, NAMES-FIND, DEFAULTS-FIND, ESSENTIALS) feed
steps 3 and 4.

## Decisions (the owner's)

* 2026-10-03: push any branch but `main`; never force-push or rewrite pushed history.
* 2026-10-07: an independent product, fully MIT; author `dary-dc <crespoydelgado@gmail.com>`, no trailers.
* 2026-10-14: a work branch takes finished work only. 2026-10-17: every merge needs the owner's explicit word per PR.
* 2026-10-18: direction, not destination: designs show what decides each choice and stay switchable; test-only code
  stays out of product functions.
* 2026-10-28: wt-pacs's choices are the owner's; the PCS's are its team's, so the two may differ by design (XXH3
  here, BLAKE3 at the PCS).
* 2026-11-04, corrected 2026-11-11: nothing reaches `main` uncleaned. An experiment still in use stays on its line's
  unified branch, which reaches `main` only once clean; one no longer in use is removed with a commit and recovered
  from history if needed again (`git log --diff-filter=D -- <path>`), not from a kept branch or tag (the 11-04 text
  said an `archive/<name>` tag and an index line). `lab/` on `main` is the measurement harness only: product code
  never imports `lab/`, no lab code sits inside product modules, nothing from `lab/` enters the deploy image or the
  default build; `scripts/check_lab_absent.sh` enforces it in the gate. `lab/` off `main` entirely is a proposal
  (row LAB-OFF-MAIN, `docs/reviews/lab-off-main.md`: options A–E, E recommended first).
* 2026-11-09: nothing reaches `main` without review; the demo is built on `claude/core`.
* 2026-11-11: wt-pacs stays self-contained: line state lives in `docs/lines/`, the private notes keep only rules such
  as forbidden topics and strings. The work queue's rows run in parallel while the usage window is free.
* 2026-11-11 (carried from `e5b20cba:docs/lines/optimal-quality.md` §Decisions): the unification is done while building
  the demo, limited to what the demo touches (one path into `main`, one name per concept, one implementation per job
  on the demo path); the rest follows after 2026-11-13. Nothing goes in that the owner cannot explain: understanding is a
  requirement of the demo, so contributors can keep steering; simplification, cleaning, names, defaults and an essentials-first explanation are investigated first,
  findings only, and the owner decides what goes in and when. The reading pass starts from the essential points and
  goes deeper only if time allows. Two separate sessions, simplification and design improvement once the stack is
  unified, proposals only. The phone run's laptop takes no installs: the minimum is found from what is present, and
  checks that need elevation are handed to the owner while the work goes on.
* 2026-11-11 afternoon (the same source): the demo runs from `main`, the approaches chosen with the team being
  the product's candidates; after the freeze the owner merges the demo tip into `claude/core`, then `claude/core`
  into `main` (PR 250), as merge commits, never squashed: history is preserved.
* 2026-11-11 evening: the demo is suspended; the product goes on, and the core design is closed with what it has.
  Before 2026-11-13, about 21:00 UTC, agents build one unified proposal branch per line
  (`claude/unified-<line>`), each reviewed by another session; the owner reviews them, asks for minimal fixes and
  schedules the merges into each line's unified branch; the merge into `main` (PR 367, then PR 250) follows later.
  Then, for about two weeks: **no merges anywhere**, except those the owner
  names; each question is one branch and one draft PR with a review row; building the proposal branches is the one
  merge agents do. The work queue (`claude/work-ledger:docs/queue-2026-11-10.md`, the owner's decisions of 21:15 and
  21:30 UTC) holds the rows and the defaults until the owner decides them.

## Pointers

`CLAUDE.md`, `README.md`, `scripts/gate.sh`; `claude/repo-inventory:docs/inventory-2026-11-09.md`; the line branches
above; `docs/merge-readiness.md`; `docs/reviews/merge-plan.md`.
