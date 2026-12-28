# The server's image alone, beside a host's own nginx and certificate

Part of [`deploy-from-zero.md`](../deploy-from-zero.md) §8, 2026-12-23. **Written from the files, not run on a host**
(run since, as [`deploy/BY-HAND.md`](../../../deploy/BY-HAND.md): §Run by hand, which corrects steps 2, 5 and 8 in place):
every step below is *theory* read from `deploy/Containerfile`, `deploy/server-start.sh`, `deploy/compose.yml`,
`deploy/compose.host.yml` and `deploy/nginx/entrypoint.sh` at this branch's tip, except where *measured* is written. The
placeholders are `<commit>` (40 hex, a commit the image workflow built), `<name>` (the host's name the certificate
covers), `<addr>` (the address the transport binds), `<id>` (a series id).

## What the host has, and what it gets

It has nginx serving its own sites and a certificate for `<name>` (a chain file and a key file, wherever its tool keeps
them). It gets one container, `series-server`, on the host's network (R5), and the page's files for its nginx. Nothing
else of the repository: no clone, no compose.

## Steps, by hand

1. **The images.** `docker pull ghcr.io/dary-dc/wt-pacs-server:<commit>`. The tag is one manifest for x86-64 and ARM64
   (`.github/workflows/image.yml`, job `manifest`), so the host pulls its own platform; nothing differs below.
2. **The page's files**, from the web image without running it:
   `docker create --name page ghcr.io/dary-dc/wt-pacs-web:<commit>`, then
   `docker cp page:/srv/wt-pacs /srv/` and `docker cp page:/etc/nginx/templates /etc/wt-pacs/nginx`, then `docker rm page`.
3. **Folders.** `install -d /srv/wt-pacs-studies` (each series as `<id>.sbnd` and `<id>.metadata.json`; outside the
   page's root, so no `location` added there later can serve it);
   `install -d -o 10001 -m 0755 /srv/wt-pacs/wt` (the server writes the list, metadata and transport files there, and
   **empties it at each start**, so it holds nothing else); `install -d -m 0700 -o 10001 /etc/wt-pacs/tls`.
4. **The certificate, by path.** `install -o 10001 -m 0644 <chain file> /etc/wt-pacs/tls/cert.pem` and
   `install -o 10001 -m 0600 <key file> /etc/wt-pacs/tls/key.pem`. A copy, not a mount of the files where they are: the
   server runs as uid 10001 and a key kept `0600` by root is unreadable to it; and a certificate tool that keeps its
   current pair as links to dated files would leave a file mount on the old pair after a renewal (*theory*). The server
   reads the pair once at start, so a renewal is these two lines again and `docker restart wt-pacs-server`, which is what
   `deploy/renew.sh` does.
5. **The io_uring profile.** `deploy/seccomp-uring.json` at `<commit>`, to `/etc/wt-pacs/seccomp-uring.json`. Without it
   the server still serves. **Corrected 2026-12-23** (§Run by hand): its banner says `read_ring=` only when it serves one
   series; with `EVERY_SERIES` it prints `root=` and no `read_ring=` line, so the profile is checked in `docker inspect`.
6. **Run it:**

   ```sh
   docker run -d --name wt-pacs-server --restart unless-stopped --network host \
     --cpus 2 \
     --ulimit memlock=67108864 --ulimit nofile=65535 \
     --security-opt seccomp=/etc/wt-pacs/seccomp-uring.json \
     -e EVERY_SERIES=1 -e SERIES=<id> -e WT_URL=https://<name>:4433/ \
     -v /srv/wt-pacs-studies:/studies:ro -v /srv/wt-pacs/wt:/run/wt-pacs -v /etc/wt-pacs/tls:/supplied:ro \
     --health-cmd 'series-probe --addr <addr>:4433 --cert-pem /certs/serving.pem' --health-interval 2s \
     ghcr.io/dary-dc/wt-pacs-server:<commit> --bind <addr> --websocket
   ```

   `--cpus 2` is one of two ways to give it cores (below). The limits are compose's defaults; a daemon that cannot raise
   them refuses the container, and lower values are given then (`deploy/README.md` §Container settings).
7. **The firewall:** UDP and TCP 4433 to `<addr>` (the transport and its WebSocket).
8. **nginx.** Render `/etc/wt-pacs/nginx/wt-pacs.conf.template` as `deploy/nginx/entrypoint.sh` does, with
   `TLS_LISTEN` naming the host's own certificate files, `WT_ORIGINS="https://<name>:4433 wss://<name>:4433"`,
   `HTTP_LISTEN=127.0.0.1:8765`, `SERIES=<id>` and the others empty, into the folder its nginx includes. Then
   `sed -i 's/server_name  _;/server_name <name>;/'` on the rendered file: the template answers to no name, and nginx
   "tests only the request’s header field “Host” to determine which server the request should be routed to" (nginx.org,
   *How nginx processes a request*), so without it a request for `<name>` reaches one of the host's own sites. `<name>`
   must not already be a `server_name` of the host's sites (these steps do not merge two sites). `TLS_LISTEN` is
   `listen 443 ssl; http2 on; …` as the entrypoint writes it, for nginx 1.25.1 or later (of `http2 on;`: "This
   directive appeared in version 1.25.1.", nginx.org, `ngx_http_v2_module`); before it, `listen 443 ssl http2;` and no
   `http2 on;` (the `http2` parameter dates from 1.9.5, `ngx_http_core_module`, `listen`). **Corrected 2026-12-23**
   (§Run by hand): that parameter turned HTTP/2 on for the host's other site on the same port; before 1.25.1, or without
   the HTTP/2 module, it is `listen 443 ssl;` alone. The rendered file goes into the
   host's `http {}`, so its two `map`s (`$revalidate`, `$hsts`) must not reuse a name the host defines: `nginx -t` says so. Then reload. The template's
   paths: `/srv/wt-pacs` for the page and `/srv/wt-pacs/wt` for what the server writes (steps 2 and 3);
   `/studies/<id>.metadata.json` for `/series/metadata`, which the page does not ask when `EVERY_SERIES` lists the series
   (else link `/studies` to `/srv/wt-pacs-studies`). The site receives no visit report: **corrected 2026-12-24**
   (§Reports kept by the server), the server keeps them, at `https://<name>:4433/visit-report` on its own TCP 4433, in a
   host folder mounted at `/reports`, with `VISIT_REPORTS=1` given to its container.
9. **Check:** `curl -sS https://<name>/wt/<id>/dev-transport.json` names `https://<name>:4433/id/…` and an empty
   `cert_sha256`; `docker inspect -f '{{.State.Health.Status}}' wt-pacs-server` says `healthy`; a browser opens
   `https://<name>/`.

**Which version runs:** `docker inspect -f '{{.Config.Image}}' wt-pacs-server` names the commit. **Going back:** steps 2
and 6 with the commit before (`docker rm -f wt-pacs-server` first); the older image is still on the host unless pruned.
`docker cp` over `/srv/wt-pacs` leaves the newer commit's extra files there, so empty it but `wt/` first; a folder per
commit and a link, as §6 proposes, avoids that.

## Its cores: a quota or a pin

The server sizes nothing to the core count but tokio's worker threads, which tokio takes from Rust's
`available_parallelism` (`deploy/README.md` §Container settings, *A CPU limit*, sourced there).

| | `--cpus N` (a quota) | `--cpuset-cpus 2,3` (a pin) |
| --- | --- | --- |
| what the kernel does | N cores' worth of time in each period, on any of the host's cores; past it, the server waits for the next period (*theory*: CFS bandwidth control) | the server runs only on the cores named, never throttled; other processes still run there unless they are kept off (*theory*) |
| tokio's worker threads | N rounded down: 4 with no limit, 2 at `--cpus 2`, 1 at `--cpus 1.5` (*measured* 2026-12-16, a probe on tokio 1.53.3, Docker 29.9.3, one 4-core cloud container) | the cores named: `available_parallelism` read 1, 2 and 3 under an affinity of 1, 2 and 3 cores (*measured* 2026-12-23, rustc 1.97.0, `taskset`, one 4-core cloud container); Docker's `--cpuset-cpus 2,3` gave the server `Cpus_allowed_list: 2-3` and no quota, `--cpus 2` all four cores and a quota of 2 (*measured*, §Run by hand) |
| suits | a host whose cores are shared with nginx and others, or a fraction of a core | a host whose cores are known, the server's kept apart from nginx's |
| risk | a burst over N waits out the period: a frame later, not lost (*theory*) | a busy neighbour on a pinned core slows the server, and nothing caps it there |

Both can be given; the threads are then the smaller (*theory*, not run together: std's page names both as limits on Linux, "when limited by a process-wide affinity mask or cgroup quotas"). **Not measured:** either under a reader's load, or which keeps a
frame's time steadier.

## Run by hand (2026-12-23)

**Decides:** whether the nine steps above work as written. **Protocol:** [`deploy/BY-HAND.md`](../../../deploy/BY-HAND.md),
the steps rewritten so each has a command, a check that fails when wrong, and an undo, run from its own blocks by
`.github/workflows/by-hand.yml` (run 51377141928 at `f46849111`; raw rows: `claude/work-ledger`,
`docs/queue/HOST-BY-HAND-GUIDE/run-51377141928/`): install at `2e57ee97a`,
update to `d38be878b`, the way back, the update again, the old one dropped, every undo, then the host compared with a
snapshot taken before (files under `/etc/nginx`, `/srv`, `/etc/wt-pacs`; containers; images; listeners on 80, 443, 4433,
8765; `nginx -T`'s hash). Throughout, a watcher asked the host's other site, and a request with no name, every ~0.4 s.

| runner | nginx | cores | page and update cycle | other site, 175 to 203 answers | host after undo |
| --- | --- | --- | --- | --- | --- |
| x86-64 | 1.24.0, Ubuntu's, HTTP/2 module | `--cpus 2` | passed, HTTP/1.1 | one answer throughout | as found |
| ARM64 | 1.31.11, nginx.org mainline | `--cpuset-cpus 2,3` | passed, `http2 on;` | one answer throughout | as found |
| x86-64 | 1.28.0 from source, no HTTP/2 module | `--cpus 2` | passed, HTTP/1.1 | one answer throughout | as found |

All *measured*; the same at `59c23623d`. Four earlier runs failed in the workflow itself (a phase file, a watcher's
stray line, one nginx restart in setup), not in a step of the page but one: step 7's banner check, below. What the nine steps got wrong, each found by this run:

* **Step 8's `TLS_LISTEN`.** The template's `http2 on;` is refused (`unknown directive "http2"`) by 1.24.0 and by a build
  without the module. The step's fallback, `listen 443 ssl http2;`, is worse: one site with it turned the host's other
  site from HTTP/1.1 to HTTP/2 on 1.24.0 and on 1.31.11 (it is per address and port). The page uses `http2 on;` only on
  1.25.1 or later with the module, else plain `listen 443 ssl;`.
* **Step 8's rendering** named no tool; a host may have no `envsubst`. The page renders inside the web image.
* **Step 5's banner check** (above).
* **Step 2's copy over `/srv/wt-pacs`** leaves an older commit's files; the page keeps a folder per commit behind a link,
  which the update, the way back and the drop ran.

The rest ran as written: the server healthy on both platforms, the host's certificate copied to uid 10001, the transport
file naming `https://<name>:4433/id/…` with an empty `cert_sha256`, the page cross-origin isolated. A request with no name
reached the host's own default server throughout, the site's file sorting after the host's (a file sorting first is not
run; *theory*: it would become the default). **Limits:** GitHub's 4-core runners, Docker 28.0.4; the 151-byte smoke
series; loopback only, so no firewall, no other machine, no browser opened the page; a test CA's certificates; one other
site; images of two commits of `claude/release-v0`.

## Visit reports, a renewal and a browser (2026-12-23)

*Superseded* for the reports (2026-12-24): nginx's receiver measured here was removed from the web image; the server keeps
them now (§Reports kept by the server). The renewal and the browser stand.

**Decides:** whether the page as written gives a host that keeps its users' visit reports and shows a series in a real
browser at the release's commit. **Protocol:** the same workflow, with the page's `page()` rendering the image's own
receiver of visit reports (`deploy/nginx/visit-report.conf`) with its log in `/var/lib/wt-pacs-reports` (root, `0700`;
**corrected below**: a log reopen needs the folder to be nginx's worker user's) unless `REPORTS=0` (now `VISIT_REPORTS`), and certbot's deploy hook from step 4. Install at `d38be878b`, then: a new leaf for `CHAIN` and `KEY`,
the hook run for another lineage (nothing copied) and for `CHAIN`'s (the transport's TCP 4433 then served the new leaf,
by SHA-256 fingerprint); update to `f893d7743` (`claude/release-v0`); after the update and after the way back, a POST
of `{"schema":4,"from":"team",…}` and one of `"from":"automated"`; the update again, the old one dropped; then
`client/viewer/check.mjs --url` at `f893d7743` in Chromium (Playwright 1.56.1, the test CA in its NSS store, no flag)
on `https://viewer.test/?series=grey`, over WebTransport and with `&client=ws`; every undo; the host compared as before,
the reports' folder and `/etc/letsencrypt` now in the snapshot. Run 51395469936 at
`de2b231cb`; raw rows: `claude/work-ledger`, `docs/queue/BY-HAND-REPORTS/run-51395469936/`.

| runner | nginx | `REPORTS` | reports kept (update, way back) | automated kept | Chromium, WT and WS | host after undo |
| --- | --- | --- | --- | --- | --- | --- |
| x86-64 | 1.24.0, Ubuntu's | 1 | 1, 2 | none | 3/3 exact and drawn, each | as found |
| ARM64 | nginx.org mainline | 1 | 1, 2 | none | not run | as found |
| x86-64 | 1.28.0, no HTTP/2 | 1 | 1, 2 | none | 3/3 exact and drawn, each | as found |
| x86-64 | 1.24.0, Ubuntu's | 0 | 0, 0; `/visit-report` 404 | none | not run | as found |

All *measured*. The other site gave one answer throughout on each. The fourth runner first failed in the workflow's own
setup (its nginx could not bind 443 at the restart, before any step of the page) and passed on its re-run. The browser's
automated visits added no line (2 after it). **Without the transport during an update:** 4.2 s from `docker stop` to
`healthy`, on every runner and both updates. The stop took 0.05 s, and `healthy` and Docker's health check each poll
every 2 s, so this is when the check first passed, not when the server first answered, which may be sooner (*theory*). **The mutant:** the page's `VISIT_REPORT=` emptied
(`claude/host-by-hand-reports-mutant`, run 51395507554, x86-64 1.24.0) went red at step 9, `GET /visit-report` not 204.
**Limits:** GitHub's runners, loopback only, a test CA; the gate's three-frame grey series (one 16-bit `.j2c` three
times), not a clinical one; SwiftShader, not a GPU; Chromium alone; certbot itself not run, its hook run as
its documentation says it is.

## The series' metadata, a log reopen and the inner port (2026-12-23)

*Superseded* for the log reopen and the inner port (2026-12-24): with nginx's receiver gone the page has neither
(§Reports kept by the server). `/series/metadata` stands.

**Decides:** whether the page serves `/series/metadata`, keeps reports through a log reopen, and runs beside another
listener on 8765. **Found** by the review of the section above, each absent from the page: the image's site reads the
metadata from `alias /studies/…`, a folder the host does not have (404 for a viewer opened with no `?series=`); at a log
reopen nginx's workers open `visits.log` again by its path, which a root-only `0700` folder refuses them (*theory*, from
nginx.org's *Controlling nginx*, quoted in `deploy/BY-HAND.md` step 2); the inner hop was fixed at `127.0.0.1:8765`.
**Changed:** `page()` rewrites `alias /studies/` to `/srv/wt-pacs-studies/` and `check()` compares `/series/metadata`
with the series' file; the reports' folder is owned by nginx's worker user (`user` in `nginx -T`, else the built one in
`nginx -V`, else `nobody`), `0700`, and the page says it rotates nothing and what one rotation is; a setting `INNER`
(8765) goes into the site's plain listen and the report's `proxy_pass`, checked free at step 1; the setting is
`VISIT_REPORTS`, as the image names it, refused if neither 0 nor 1. **Protocol:** the section above's, plus, after the
old one is dropped: `visits.log` renamed, `nginx -s reopen`, one team's report; then the new file must hold 1 line, the
renamed 2, and the error log no `[emerg]` naming `visits.log`. On the ARM64 runner `INNER=8766` and the host's own nginx
answers on `127.0.0.1:8765`. Run 51401377975 at `f1f2f3084`; raw rows: `claude/work-ledger`,
`docs/queue/BY-HAND-REPORTS-FIX/run-51401377975/`.

| runner | nginx | `VISIT_REPORTS` | `INNER` | worker user | after the reopen: new, renamed | `/series/metadata` | Chromium, WT and WS | host after undo |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| x86-64 | 1.24.0, Ubuntu's | 1 | 8765 | `www-data` (`user`) | 1, 2; no `[emerg]` | the file's, 4 checks | 3/3 exact, each | as found |
| ARM64 | nginx.org mainline | 1 | 8766 | `nginx` (`user`) | 1, 2; no `[emerg]` | the file's, 4 checks | not run | as found |
| x86-64 | 1.28.0, no HTTP/2 | 1 | 8765 | `www-data` (built, no `user`) | 1, 2; no `[emerg]` | the file's, 4 checks | 3/3 exact, each | as found |
| x86-64 | 1.24.0, Ubuntu's | 0 | 8765 | `www-data` (`user`) | not run; `/visit-report` 404 | the file's, 4 checks | not run | as found |

All *measured*; the other site gave one answer throughout on each. Without the transport during an update: 4.1–4.3 s
from `docker stop` to `healthy` (polled every 2 s, as above). **The mutants**, each one runner on its own branch, each
the fix undone in the page alone: the `/studies/` rewrite removed (`claude/host-by-hand-fix-mutant-studies`, run
51401421576) red at step 9's first `check`, `/series/metadata` empty; the folder root's again
(`claude/host-by-hand-fix-mutant-folder`, run 51401431649, attempt 2; attempt 1 failed in the workflow's own setup, 443
in use at nginx's restart, as once before) red at the reopen's `[emerg]` check, not at its count: the new file held 0
lines, but the two counts were one `&&` list, whose first test does not stop a `set -e` script (corrected 12-23); the
master had made the file `www-data`'s in a `root 700` folder, and each of the four workers logged `[emerg] … open()
"/var/lib/wt-pacs-reports/visits.log" failed (13: Permission denied)`, so the review's *theory* is now *measured* on
x86-64 1.24.0. With the counts on two lines (`b7ce8da66`, run 51411305241, the four runners green, each `1 = 1` then
`2 = 2`), the same mutant (`claude/host-by-hand-fix-2-mutant-folder`, run 51411339463) is red at the new file's count,
`[ 0 = 1 ]`, before the `[emerg]` check; `INNER` not written into `proxy_pass`
(`claude/host-by-hand-fix-mutant-inner`, run 51401434054, ARM64 with the host's 8765) red at the first team's report,
not 204. **Limits:** as above; one rotation, by hand, not logrotate's; the reopen's failure without the fix is measured on
one runner, not a host.


## The update's io_uring profile (2026-12-23)

**Decides:** whether an update by the page runs the new commit under the new commit's seccomp profile, as the usual
deploy does with its checkout. **Found** by the review of the new machine's page: step 5 fetched the profile at
`COMMIT` and the update started `NEW` with that file. **Changed:** one line in the update, `NEW`'s profile fetched
before the old server stops; the way back unchanged; compose's health `timeout` and `retries` given to `start`.
**Protocol:** the section above's, plus, before the first update, the profile on disk marked (`defaultErrnoRet` 38; the
two commits' profiles are the same file, so this stands for a `NEW` whose profile differs) and the server recreated
under it; after the update the server must hold a profile with `io_uring_setup` and without the mark (`docker
inspect`'s `HostConfig.SecurityOpt`), after the way back the marked one. Run 51418451056 at `6cd68d1ae`, attempt 2
(attempt 1: two Ubuntu-nginx runners failed in the workflow's own setup, 443 in use at nginx's restart, as before);
raw rows `claude/work-ledger`, `docs/queue/BY-HAND-ANY-HOST-FIX/run-51418451056/`. On all four runners: the marked
profile, `NEW`'s, the marked again, each as expected; 4.2 s from `docker stop` to `healthy` at both updates; Chromium
3/3 exact over WebTransport and the WebSocket on the two browser runners; the host as found after the undo (*measured*).
The old container keeps the profile it was created with (Docker's client sends the file's contents, stored in the
container), so the way back needs none. **The mutant**, the update's new line removed
(`claude/host-by-hand-fix-mutant-profile`, run 51418477802, one Ubuntu-nginx runner): red at the first `profile new`,
the updated server holding the marked profile. **Limits:** as above; the profiles differ by the mark, not by a call the
server needs, so a `NEW` denied a call under `OLD`'s profile is *theory*.

## Reports kept by the server (2026-12-24)

**Decides:** where a by-hand host keeps visit reports, now that the web image has no receiver. **Found:** on the release
build's tip the page still rendered `deploy/nginx/visit-report.conf`, which the image no longer holds (removed by PR 795), and checked `GET
/visit-report`, which no site answers. **Changed** (the simplest form, as compose does it): the server's container gets
`VISIT_REPORTS` and `/var/lib/wt-pacs-reports` at `/reports` (uid 10001, `0700`), so `server-start.sh` passes `--reports`
and names `reports_url` in each transport file; the site loses its receiver, its inner listen and the `INNER` setting,
and the reports' folder its nginx worker user and its reopen. The step 9 check posts an automated report (204, not kept)
to the `reports_url` the transport file names, or with `VISIT_REPORTS=0` sees none named. Ruled out: a receiver kept in
nginx on by-hand hosts only (two receivers, two rules for one report). No `/id/` tunnel: the page's WebSocket and reports
go to the server's own TCP 4433, so `--websocket-behind-proxy` is not set. **Protocol:** the workflow as above, but the
images of `OLD` (`8c14ea0d5`) and `NEW` (`6280cb2bf`) are built on each runner and loaded where the page pulls them
(the registry has none for these commits); the reopen phase is gone; a team's and an automated report go to
`https://<name>:4433/visit-report`, the team's kept (1 after the update, 2 after the way back), no automated one, and 2
lines after the browser's visits. **The mutant:** the server started without `VISIT_REPORTS` must go red at step 9.
**Results** (*measured*): run 51592451849 at `d519331b2`; raw rows `claude/work-ledger`,
`docs/queue/BY-HAND-REPORTS-IN-SERVER/run-51592451849/`.

| runner | nginx | `VISIT_REPORTS` | step 9 checks | team kept (update, way back) | automated kept | Chromium, WT and WS | host after undo |
|---|---|---|---|---|---|---|---|
| x86-64 | 1.24.0, Ubuntu's | 1 | 4 of 4, report 204 | 1, 2 | none | 3/3 exact each; 2 lines after | as found |
| ARM64 | 1.31.11, nginx.org mainline | 1 | 4 of 4, report 204 | 1, 2 | none | not run | as found |
| x86-64 | 1.28.0, no HTTP/2 module | 1 | 4 of 4, report 204 | 1, 2 | none | 3/3 exact each; 2 lines after | as found |
| x86-64 | 1.24.0, Ubuntu's | 0 | 4 of 4, no `reports_url` | 0, 0; 404 | none | not run | as found |

The other site answered the same throughout on each; 4.1 to 4.2 s from `docker stop` to `healthy` at each update.
**The mutant** (`claude/by-hand-reports-mutant` `74c70d676`, run 51592554729, x86-64 1.24.0) went red at the install's
step 9: the transport file named no `reports_url`. **Limits:** as above; the images built on the runner, not pulled from
the registry, so the pull itself is not run for these commits; one day's file, so a day's rollover is not run; reports
from one address, under the server's rate (at most 3 from one process).

## An update that fails on a download (2026-12-28)

**Decides:** whether `deploy/BY-HAND.md` §Update, typed by a person into a shell without `set -e`, can meet a failed
download and be typed again with the server untouched. **Found** (a by-hand run of 12-28, first attempt): the raw host
answered 503 (`curl: (22)`) to the `seccomp-uring.json` download in three cells. **Read:** in the block the download came
after `page "$NEW"` and before `docker stop`, each line its own command. **Protocol:** one more cell, `download-fails`
(x86-64, Ubuntu's nginx 1.24.0, set up from this page, the profile on disk marked first): the update's first try at the
raw host fails as curl does on a 503, the block typed under `set +e`, then the server's container id, its start, its
image, the link and the profile on disk compared with before and no `wt-pacs-server-previous` looked for; then the whole
block typed again, whose check must pass; the rest of the cell as `this-page`. curl 8.5.0's `-f` on a 503 exits 22 and
leaves the `-o` file untouched, or makes none (*measured* against a local 503, the runners' Ubuntu 24.04 version); the
cell's stand-in is a shell function in place of curl that answers so once, so the raw host's real 503 is not what runs.

**Results** (*measured*; raw rows `docs/queue/BY-HAND-UPDATE-REPEATED/` at `claude/work-ledger` `74c716a4d`):

| block | run | the failed pass | the server after it | typed again |
|---|---|---|---|---|
| as it was (`98a243702`) | 52204511224 | went on past the failure: stopped the server, started `NEW` under the old profile; its check passed | changed | `docker cp` refused the folder's `wt` link (`cannot overwrite non-directory`), then the server was stopped and not restarted (`wt-pacs-server-previous` already in use): check failed |
| one command, downloads first (`cf9b04a63`) | 52205914949 | stopped at the download | as before | passed; `profile new`, the reports kept as `this-page` |
| mutant: the download after `docker stop` (`80fe7c252`) | 52205985195 | stopped the server | changed | failed |
| mutant: `page` without its clean start (`ae63c195e`) | 52205988907 | stopped at the download | as before | failed |

The new block's run had all eleven cells green; 4.1 to 4.3 s from `docker stop` to `healthy` at each update, and the other
site answered 200 to every probe. In the old block's run one other cell, `listen-http2-bbr`, which this change does not
touch, had one probe of the other site of 850 fail (`000`, under curl's 2 s limit) during the way back; it did not recur
in the new block's run; its cause is not read here. **Limits:** GitHub's runners, loopback, one run each; the failure is
the stand-in's, at the profile's download only (a pull failing inside `page` is not run); a failure after `docker stop`
is the way back's, not run again here.
