# DEPLOY-TWO-PROGRAMS-REVIEW: findings

Blind review, 2026-12-23, of `claude/deploy-from-zero` at `14ca74815` (PR 740, draft, into `claude/release-v0`) against
its parent `c2f1663b8`: `docs/design/deploy-from-zero.md` (§Decided, §A/§B/§D notes, §3's table, §6–§8, §Open),
`docs/design/deploy-from-zero/server-alone.md` (new), `docs/lines/release.md` (one entry). Documents only; nothing
outside the brief changed. Read against the brief (queue-measure-2026-12-22, DEPLOY-TWO-PROGRAMS) and the files of
`deploy/`, `client/viewer/`, `scripts/series-root.sh` and `server/src/transport/server.rs` at `14ca74815`.

**Verdict: two fixes first (B1, M1), then ready to merge.** Fix rows DEPLOY-TWO-PROGRAMS-FIX and its review appended.

## Rerun here

* *Counted:* the six files `deploy.sh` and compose read, `compose.yml compose.host.yml seccomp-uring.json deploy.sh
  renew.sh host-setup.sh`: `wc -c` total 27 669 bytes (the page: 27.7 kB). 3 680 tracked files at `14ca74815` (3 679
  before `server-alone.md`). The 77 MB of objects not recounted (this clone holds every branch).
* *Counted:* `head.js:9-10`, `viewer.js:363`, `list.js:90-106` (`dialPort`: one port, and only when `u.hostname ===
  hostname`), `dial-link.js:41`, `ws-session.ts:27`, `server.rs:67` (`--allow-origin`), the template's CSP
  (`connect-src 'self' ${WT_ORIGINS}`, from `WT_URL` and the exact server's), `checkDial` at `dial-link.js:47`, the
  0.97 round trip at `open-dial-first.md:150`: each says what the page says.
* *Measured (behaviour, this cloud container, 4 cores, rustc 1.97.0):* `available_parallelism` under `taskset -c` 0, 0-1,
  0-2, 0-3 read 1, 2, 3, 4, as the page's table says. Docker's `--cpuset-cpus` not run here either.
* *Gate, on a scratch merge onto `claude/release-v0` (`7d8fa46cb`, not pushed):* every line doc under 12 288 bytes;
  `check_links.py` 3 unresolved, the same three on `claude/release-v0` alone (none in a file this PR touches). No CI
  check run exists on `14ca74815` (GitHub's check-runs list is empty).

## Blocker

**B1. `server-alone.md` step 8 leaves `server_name _;`, so on a host whose nginx already serves its own sites the
page is not reached.** The template hard-codes `server_name  _;` (`deploy/nginx/wt-pacs.conf.template:39`) and step 8
renders it as `entrypoint.sh` does, which substitutes only its seven variables. nginx (*sourced*, nginx.org, "How nginx
processes a request"): "nginx tests only the request's header field “Host” to determine which server the request should
be routed to. If its value does not match any server name, or the request does not contain this header field at all,
then nginx will route the request to the default server for this port." So a request for `<name>` goes to the host's
own site for that name or to its default server on 443, and the TLS handshake picks that server's certificate too
(*theory*); step 9's `curl` reads the wrong site. In the container this never shows, since its nginx has one server.
Fix: step 8 sets `server_name <name>;` (a `sed` after the render), and says that `<name>` must not already be a
`server_name` of the host's own sites (else this site's locations go into that one, which the steps do not cover).

## Major

**M1. Step 8's `TLS_LISTEN` carries `http2 on;`, which a host's nginx before 1.25.1 refuses.** `entrypoint.sh:19`
writes `listen 443 ssl; http2 on; …`. nginx.org's `ngx_http_v2_module` page, of `http2 on | off;`: "This directive
appeared in version 1.25.1." The step says only "with `TLS_LISTEN` naming the host's own certificate files", and §3's
own table says the host package's nginx version is not known. Fix: name the floor, and for an older nginx
`listen 443 ssl http2;` instead.

## Minors (none blocks; the fix row takes them, wording only)

* **m1** §6's proposal: say where `.env` lives once releases are folders (outside `releases/<commit>/`, linked in), that
  `deploy.sh`'s clone steps (`deploy.sh:13-14`, `53-67`, `80`) and its `deploy/`-relative paths are rewritten, and that
  certbot's hook links to `current/renew.sh`, not into a clone.
* **m2** §6's H6 by `main...<commit>`: today's `deploy.sh:13-14` also admits a commit on `claude/release-v0`, where
  the image workflow runs on every push; the proposal admits `main` only. That matches §1's H6 ("from `main`"), but
  the page should say it drops what today admits.
* **m3** `server-alone.md`: step 3 puts the series under the page's root (`/srv/wt-pacs/studies`), unserved by the
  template's locations today but one `location` away from public; a folder outside it is safer. Going back by
  re-running step 2's `docker cp` over the same folder leaves the newer commit's extra files in place; a folder per
  commit and a link, as §6 proposes, avoids it.
* **m4** `server-alone.md`, the cores: "Both can be given; the threads are then the smaller" carries no label (it is
  std's documented behaviour, *sourced*, or *theory*).
* **m5** Step 8's list of the template's paths omits `/studies/<SERIES>.metadata.json` (`/series/metadata`, unused
  when `EVERY_SERIES` lists the series at `/`) and that `/reports` must exist, writable by the host nginx's user.
* **m6** Rendered into the host's `http {}`, the template's `map`s (`$revalidate`, `$visit_kept`, `$visit_foreign`,
  `$hsts`), `log_format visit_report` and two `limit_req_zone`s can collide with names the host already defines;
  `nginx -t` would say so. One line in step 8.

## For the owner, plainly

The record of your decision and the comparison are right, and every count and code line the page cites checks out. One
thing in the "server image beside your own nginx" steps would not work on a real host: the website part answers to no
name, so a host that already has its own sites would send visitors to one of those instead. A second: the setup line
assumes a recent nginx. Both are one-line fixes to the steps; a fix row is queued, then its review, then it can merge.
