# By hand: the server beside a host's own nginx

For a host that already runs nginx with its own sites and holds a certificate for the name the viewer will answer to,
where nothing else may be disturbed, and whose owner does every step by hand. Each step gives the command, how to see
it worked, and how to undo it. Steps 1 to 6 change nothing another service can notice; **stop after step 6** and read
what they left before going on. The whole page, undo included, is run by `.github/workflows/by-hand.yml` on an x86-64
and an ARM64 runner beside an nginx serving another site (§What the proof ran).

## What lands on the host

* one image, `ghcr.io/dary-dc/wt-pacs-server:<commit>`, and one container of it, `wt-pacs-server`, on the host's
  network; the web image is pulled only to copy the page out of it, then removed;
* the page's files, `/srv/wt-pacs-pages/<commit>/`, served through the link `/srv/wt-pacs`;
* one nginx site, `zz-wt-pacs.conf`, in the folder the host's nginx includes, rendered from
  `/etc/wt-pacs/site-<commit>.conf` (one per commit held);
* two certificate files, copies of the host's, `/etc/wt-pacs/tls/cert.pem` and `key.pem`;
* the io_uring seccomp profile, `/etc/wt-pacs/seccomp-uring.json`;
* the folders `/srv/wt-pacs-studies` (the series, read-only to the server) and `/srv/wt-pacs-wt` (what the server
  writes for nginx: emptied at each start, so it holds nothing else);
* `/var/lib/wt-pacs-reports/visits.log`, the visit reports users chose to send, one JSON line each (nginx's worker
  user only, `0700`);
* with certbot, its deploy hook `/etc/letsencrypt/renewal-hooks/deploy/wt-pacs` (step 4);
* `/tmp/wt-pacs-default.before`, step 1's note of the default server, until step 1's undo.

Nothing else: no clone, no compose, no compiler, no script left on the host. Docker and nginx are the host's.

## 0. This shell

Every step runs as root in one shell (`sudo -i`) that holds these settings. A new shell runs this step again.

```sh settings
COMMIT=<commit>        # 40 hex, a commit whose images the image workflow built, 8d8f81d40 or later
NAME=<name>            # the name the host's certificate covers, and no server_name of the host's sites yet
ADDR=<addr>            # the address the transport binds, one the host's nginx also answers 443 on
LISTEN=443             # the host's own 443 sites' listen, written the same way (443, or <addr>:443)
CHAIN=<chain file>     # the host's certificate for NAME, leaf first
KEY=<key file>
SITES=<folder>         # the folder the host's nginx includes sites from (step 1 prints them)
FROM=<folder>          # where <id>.sbnd and <id>.metadata.json are now
SERIES=<id>            # the series the page opens on
CORES="--cpus 2"       # or --cpuset-cpus 2,3: §Cores
VISIT_REPORTS=1        # 0: the page offers no visit reports and none are kept; nothing else
```

```sh session
set -o pipefail
H2=""
v=$(nginx -v 2>&1 | sed -n 's#^nginx version: nginx/\([0-9.]*\).*#\1#p')
if nginx -V 2>&1 | grep -q -- --with-http_v2_module && [ "$(printf '1.25.1\n%s\n' "$v" | sort -V | head -n1)" = 1.25.1 ]; then H2="http2 on;"; fi
echo "nginx $v; HTTP/2 for this site: ${H2:-no}"

empty() { local out; out=$(eval "$1") || true; [ -z "$out" ] || { printf '%s\n^ should have been empty\n' "$out"; return 1; }; }

page() {
  case "$VISIT_REPORTS" in 0|1) ;; *) echo "VISIT_REPORTS \"$VISIT_REPORTS\" is neither 0 nor 1" >&2; return 1 ;; esac &&
  docker pull -q "ghcr.io/dary-dc/wt-pacs-web:$1" &&
  docker create --name wt-pacs-page "ghcr.io/dary-dc/wt-pacs-web:$1" >/dev/null &&
  install -d "/srv/wt-pacs-pages/$1" &&
  docker cp wt-pacs-page:/srv/wt-pacs/. "/srv/wt-pacs-pages/$1/" &&
  rmdir "/srv/wt-pacs-pages/$1/wt" && ln -s /srv/wt-pacs-wt "/srv/wt-pacs-pages/$1/wt" &&
  docker run --rm --entrypoint sh -e SERIES="$SERIES" -e EXACT_SERIES= -e HTTP_LISTEN="127.0.0.1:8765" \
    -e TLS_LISTEN="listen $LISTEN ssl; $H2 ssl_certificate $CHAIN; ssl_certificate_key $KEY;" \
    -e WT_ORIGINS="https://$NAME:4433 wss://$NAME:4433" -e VISIT_REPORTS="$VISIT_REPORTS" -e WEBSOCKET= \
    "ghcr.io/dary-dc/wt-pacs-web:$1" -c 'VISIT_REPORT=$([ "$VISIT_REPORTS" = 1 ] && sed "s#/reports/#/var/lib/wt-pacs-reports/#" \
      /etc/nginx/templates/visit-report.conf) envsubst "\${SERIES} \${EXACT_SERIES} \${HTTP_LISTEN} \${TLS_LISTEN} \${WT_ORIGINS} \${VISIT_REPORT} \${WEBSOCKET}" < /etc/nginx/templates/wt-pacs.conf.template' |
    sed -e "s/server_name  _;/server_name $NAME;/" -e "s#alias /studies/#alias /srv/wt-pacs-studies/#" > "/etc/wt-pacs/site-$1.conf" &&
  docker rm wt-pacs-page >/dev/null && docker rmi "ghcr.io/dary-dc/wt-pacs-web:$1" >/dev/null
}

start() {
  docker run -d --name wt-pacs-server --restart unless-stopped --network host $CORES \
    --ulimit memlock=67108864 --ulimit nofile=65535 --security-opt seccomp=/etc/wt-pacs/seccomp-uring.json \
    -e EVERY_SERIES=1 -e SERIES="$SERIES" -e WT_URL="https://$NAME:4433/" \
    -v /srv/wt-pacs-studies:/studies:ro -v /srv/wt-pacs-wt:/run/wt-pacs -v /etc/wt-pacs/tls:/supplied:ro \
    --health-cmd "series-probe --addr $ADDR:4433 --cert-pem /certs/serving.pem" --health-interval 2s --health-timeout 2s --health-retries 15 \
    "ghcr.io/dary-dc/wt-pacs-server:$1" --bind "$ADDR" --websocket
}

healthy() {
  for _ in $(seq 30); do
    [ "$(docker inspect -f '{{.State.Health.Status}}' wt-pacs-server)" = healthy ] && { echo healthy; return; }; sleep 2
  done
  docker logs --tail 20 wt-pacs-server; return 1
}

site() { install -m 0644 "/etc/wt-pacs/site-$1.conf" "$SITES/zz-wt-pacs.conf" && nginx -t && nginx -s reload && sleep 2; }

link() { ln -sfn "/srv/wt-pacs-pages/$1" /srv/wt-pacs.next && mv -T /srv/wt-pacs.next /srv/wt-pacs; }

check() {
  docker inspect -f '{{.State.Running}} {{.Config.Image}}' wt-pacs-server | grep -Fx "true ghcr.io/dary-dc/wt-pacs-server:$1" &&
  [ "$(readlink /srv/wt-pacs)" = "/srv/wt-pacs-pages/$1" ] &&
  curl -fsS "https://$NAME/wt/$SERIES/dev-transport.json" | grep -F "\"wt_url\": \"https://$NAME:4433/id/" | grep -F '"cert_sha256": ""' &&
  curl -fsS -o /dev/null -D - "https://$NAME/" | grep -i '^cross-origin-embedder-policy: require-corp' &&
  curl -fsS "https://$NAME/series/metadata" | cmp - "/srv/wt-pacs-studies/$SERIES.metadata.json" &&
  curl -sS -o /dev/null -w '%{http_code}\n' "https://$NAME/visit-report" | grep -x "$([ "$VISIT_REPORTS" = 1 ] && echo 204 || echo 404)"
}
```

`H2` is `http2 on;` only where the directive exists, nginx 1.25.1 or later built with the HTTP/2 module (of `http2 on;`:
"This directive appeared in version 1.25.1.", nginx.org, `ngx_http_v2_module`). Before it the page is served over
HTTP/1.1: the older `listen … http2` parameter belongs to the address and port, not to one site, so it would turn HTTP/2
on for the host's other sites on that port (*measured* on 1.24.0 and 1.31.11:
[`server-alone.md`](../docs/design/deploy-from-zero/server-alone.md) §Run by hand).

## 1. Read only

Nothing changes. Each `empty` must print nothing; the rest is for reading.

```sh install
uname -m; docker version -f 'docker {{.Server.Version}}'; nproc; free -m | sed -n 2p
nginx -V 2>&1 | head -n1; nginx -V 2>&1 | grep -o -- --with-http_v2_module || echo "no HTTP/2 module"
nginx -T 2>/dev/null | grep -E '^\s*include |listen[^;]*\b443\b'
empty 'ss -Hlntu | grep -E ":4433\s"'
empty 'docker ps -a --format "{{.Names}}" | grep -E "^wt-pacs-"'
empty 'ls -d /srv/wt-pacs /srv/wt-pacs-* /etc/wt-pacs /var/lib/wt-pacs-reports /etc/letsencrypt/renewal-hooks/deploy/wt-pacs 2>/dev/null'
empty 'nginx -T 2>/dev/null | grep -E "server_name[^;]*[[:space:]]$NAME[[:space:];]|\\\$(revalidate|visit_kept|visit_foreign|hsts)\b|zone=visit_report_|log_format +visit_report|upstream +visit_report_body\b"'
openssl x509 -in "$CHAIN" -noout -subject -ext subjectAltName -enddate
test -r "$KEY"
ls -l "$FROM/$SERIES.sbnd" "$FROM/$SERIES.metadata.json"
curl -skv "https://$ADDR/" -o /dev/null 2>&1 | grep -E '^< HTTP|subject:' > /tmp/wt-pacs-default.before; cat /tmp/wt-pacs-default.before
```

**Worked if:** the port 4433 (UDP for the transport, TCP for its WebSocket) is free, no name of these steps
exists, the site's names (`map`s, `log_format`, `limit_req_zone`s, `upstream`, `server_name`) are not the host's, the certificate
names `NAME` and has time left, and the free cores and memory are what `CORES` assumes. The last line notes what a
request for a name the host does not serve gets now (its default server), to compare at step 8. **Undo:**

```sh undo
rm -f /tmp/wt-pacs-default.before
```

## 2. Folders

```sh install
install -d -m 0755 /etc/wt-pacs /srv/wt-pacs-studies /srv/wt-pacs-pages
install -d -o 10001 -m 0755 /srv/wt-pacs-wt
install -d -o 10001 -m 0700 /etc/wt-pacs/tls
WORKER=$(nginx -T 2>/dev/null | awk '$1 == "user" && !u { sub(";", "", $2); u = $2 } END { print u }')
: "${WORKER:=$(nginx -V 2>&1 | grep -o -- '--user=[^ ]*' | cut -d= -f2)}"
id "${WORKER:=nobody}"
install -d -o "$WORKER" -m 0700 /var/lib/wt-pacs-reports
```

The server runs as uid 10001; the series stay outside the page's root, so no `location` added there later serves them.
The reports' folder is nginx's worker user's alone (`user` in `nginx -T`, else the one nginx was built with, else
`nobody`): at a log reopen, nginx.org's *Controlling nginx*: "The master process will then re-open all currently open log
files and assign them an unprivileged user under which the worker processes are running, as an owner. [...] Worker
processes also open new files and close old files right away." A folder only root can enter leaves the workers writing to
the renamed file. The page rotates nothing; a new log is `mv /var/lib/wt-pacs-reports/visits.log
/var/lib/wt-pacs-reports/visits.log.1 && nginx -s reopen`, and the host's own rotation of nginx's logs sends nginx the same
signal. The folder outlives every update and the way back. **Worked if:** `ls -ld /etc/wt-pacs /etc/wt-pacs/tls
/srv/wt-pacs-* /var/lib/wt-pacs-reports` shows them, the last owned by `WORKER`. **Undo:**

```sh undo
rm -rf /etc/wt-pacs /srv/wt-pacs-studies /srv/wt-pacs-pages /srv/wt-pacs-wt
```

The reports are the users' visits: copy `/var/lib/wt-pacs-reports/visits.log*` off the host first if they are to be kept.

```sh undo
rm -rf /var/lib/wt-pacs-reports
```

## 3. The series

```sh install
install -m 0644 "$FROM"/*.sbnd "$FROM"/*.metadata.json /srv/wt-pacs-studies/
ls /srv/wt-pacs-studies
```

**Worked if:** each `<id>.sbnd` has its `<id>.metadata.json`; the server serves every such pair. **Undo:**

```sh undo
find /srv/wt-pacs-studies -mindepth 1 -delete
```

## 4. The certificate, copied

```sh install
install -o 10001 -m 0644 "$CHAIN" /etc/wt-pacs/tls/cert.pem
install -o 10001 -m 0600 "$KEY" /etc/wt-pacs/tls/key.pem
cmp "$CHAIN" /etc/wt-pacs/tls/cert.pem
cmp "$KEY" /etc/wt-pacs/tls/key.pem
ls -l /etc/wt-pacs/tls
```

A copy, not a mount of the files where they are: a key kept `0600` by root is unreadable to uid 10001, and a tool that
keeps its current pair as links to dated files would leave a file mount on the old pair after a renewal (*theory*). The
server reads the pair once at start, so a renewal is these two `install` lines again and `docker restart wt-pacs-server`.
**Worked if:** `cmp` prints nothing. **Undo:**

```sh undo
rm -f /etc/wt-pacs/tls/cert.pem /etc/wt-pacs/tls/key.pem
```

**A host that renews with certbot** does that itself, from a deploy hook, which certbot runs after each certificate it
renews with `$RENEWED_LINEAGE` naming that certificate's folder; the hook acts only when it is `CHAIN`'s folder:

```sh certbot
cat > /etc/letsencrypt/renewal-hooks/deploy/wt-pacs <<EOF
#!/bin/sh
[ "\$RENEWED_LINEAGE" = "$(dirname "$CHAIN")" ] || exit 0
install -o 10001 -m 0644 "$CHAIN" /etc/wt-pacs/tls/cert.pem && install -o 10001 -m 0600 "$KEY" /etc/wt-pacs/tls/key.pem && docker restart wt-pacs-server
EOF
chmod 0755 /etc/letsencrypt/renewal-hooks/deploy/wt-pacs
```

Of the folder, certbot's documentation: "any executable files found in ``/etc/letsencrypt/renewal-hooks/pre``,
``/etc/letsencrypt/renewal-hooks/deploy``, and ``/etc/letsencrypt/renewal-hooks/post`` will be run as pre, deploy, and post
hooks respectively"; of the variable, `certbot --help`: "the shell variable $RENEWED_LINEAGE will point to the config live
subdirectory (for example, "/etc/letsencrypt/live/example.com") containing the new certificates and keys". The host's
own nginx reloads the renewed `CHAIN` for this site as it does for its others. **Worked if:**
`RENEWED_LINEAGE="$(dirname "$CHAIN")" /etc/letsencrypt/renewal-hooks/deploy/wt-pacs && healthy`. **Undo:**

```sh undo
rm -f /etc/letsencrypt/renewal-hooks/deploy/wt-pacs
```

## 5. The io_uring profile

```sh install
curl -fsSL "https://raw.githubusercontent.com/dary-dc/wt-pacs/$COMMIT/deploy/seccomp-uring.json" -o /etc/wt-pacs/seccomp-uring.json
grep -c io_uring_setup /etc/wt-pacs/seccomp-uring.json
```

Docker's default profile with the three `io_uring_*` calls allowed. Without it the server still serves, reading by
plain calls (`README.md` §Container settings); serving every series, its banner names no series and so no `read_ring=`.
**Worked if:** the count is not 0. **Undo:**

```sh undo
rm -f /etc/wt-pacs/seccomp-uring.json
```

## 6. The images and the page

```sh install
docker pull -q "ghcr.io/dary-dc/wt-pacs-server:$COMMIT"
page "$COMMIT" && link "$COMMIT"
ls /srv/wt-pacs/client/viewer/index.html
readlink /srv/wt-pacs/wt
grep -n "server_name\|listen" "/etc/wt-pacs/site-$COMMIT.conf"
```

The tag is one manifest for x86-64 and ARM64, so the host pulls its own platform. `page` copies the web image's
`/srv/wt-pacs` to `/srv/wt-pacs-pages/<commit>`, points its `wt` at `/srv/wt-pacs-wt`, renders the nginx site from the
image's own template into `/etc/wt-pacs/site-<commit>.conf` (answering to `NAME`, the host's certificate, and with
`VISIT_REPORTS=1` the image's own receiver of visit reports logging to `/var/lib/wt-pacs-reports`, `README.md` §Visit reports),
and removes the web image. **Worked if:** the page's `index.html` is there, the site's `server_name` is `NAME`, its
one `listen` line is `LISTEN ssl`, `grep alias "/etc/wt-pacs/site-$COMMIT.conf"` names
`/srv/wt-pacs-studies/` and no `/studies/`, and with `VISIT_REPORTS=1` `grep -E 'access_log|proxy_pass'` on it names
`/var/lib/wt-pacs-reports/visits.log` and `visit_report_body`, an upstream never connected to: nginx reads the report's
body for it and answers 204 from the log's location, with no port and no hop. **Undo:**

```sh undo
rm -f /srv/wt-pacs; rm -rf /srv/wt-pacs-pages/* /etc/wt-pacs/site-*.conf
docker rmi "ghcr.io/dary-dc/wt-pacs-server:$COMMIT"
```

**Stop here.** Nothing so far is visible to another service: no port, no nginx file. What follows binds UDP and TCP
4433 on `ADDR` and adds a site to the host's nginx.

## 7. The server

```sh install
start "$COMMIT" && healthy
docker logs wt-pacs-server 2>&1 | grep -E '^(root|bind)='
docker inspect -f '{{.HostConfig.SecurityOpt}}' wt-pacs-server
docker inspect -f 'quota={{.HostConfig.NanoCpus}} pin={{.HostConfig.CpusetCpus}}' wt-pacs-server
grep Cpus_allowed_list "/proc/$(docker inspect -f '{{.State.Pid}}' wt-pacs-server)/status"
```

**Worked if:** `healthy` (a QUIC handshake to `ADDR:4433` trusting only the copied leaf, `README.md` §Health), the
banner's `root=` and `bind=` lines, the profile in the security options, and the cores what `CORES` asked (§Cores). **Undo:**

```sh undo
docker rm -f wt-pacs-server
```

The firewall, if the host has one, lets UDP and TCP 4433 reach `ADDR`. Its tool is the host's; with ufw it is
`ufw allow 4433` and undone by `ufw delete allow 4433` (not run by the proof: a runner's firewall is off).

## 8. The nginx site

```sh install
site "$COMMIT"
nginx -T 2>/dev/null | grep -E '^# configuration file .*zz-wt-pacs.conf'
curl -skv "https://$ADDR/" -o /dev/null 2>&1 | grep -E '^< HTTP|subject:' | diff /tmp/wt-pacs-default.before -
```

The file's name sorts it after the host's own sites, so a request for a name no site has still reaches the host's
default server, which the `diff` shows unchanged. `nginx -t` refusing it leaves the running nginx as it was: undo now,
before anything else reloads nginx. With this site, nginx warns `duplicate extension "js"` at every `nginx -t` and
reload (*measured* on 1.24.0, 1.28.0 and 1.31.11, the proof's runs); it is a warning only, and the proof's checks pass
beside it. **Undo:**

```sh undo
rm -f "$SITES/zz-wt-pacs.conf"
nginx -t
nginx -s reload
```

## 9. Check

```sh install
check "$COMMIT"
```

**Worked if:** the server runs `COMMIT`, the page link names it, the series' transport file names
`https://NAME:4433/id/…` with an empty `cert_sha256` (the certificate is the host's, trusted by the browser), the
page is cross-origin isolated, `/series/metadata` is `SERIES`' (the viewer opened with no `?series=` reads it),
and it offers visit reports (`GET /visit-report` 204), or with `VISIT_REPORTS=0` does not (404).
Then a browser opens `https://NAME/` and shows the series.
**Which version runs:** `docker inspect -f '{{.Config.Image}}' wt-pacs-server`.

## Update, and the way back

The new commit is fetched beside the running one; then one container is replaced and the old one is kept, stopped,
until the check passes. The visit reports' log is the host's, so the update and the way back keep it.

```sh settings
NEW=<commit>
```

```sh update
docker pull -q "ghcr.io/dary-dc/wt-pacs-server:$NEW" && page "$NEW"
curl -fsSL "https://raw.githubusercontent.com/dary-dc/wt-pacs/$NEW/deploy/seccomp-uring.json" -o /etc/wt-pacs/seccomp-uring.json
docker stop wt-pacs-server && docker rename wt-pacs-server wt-pacs-server-previous
start "$NEW" && healthy && link "$NEW"
cmp -s "/etc/wt-pacs/site-$NEW.conf" "$SITES/zz-wt-pacs.conf" || site "$NEW"
check "$NEW"
```

Only the `docker stop` to `healthy` is seen from outside: a few seconds without the transport (4.2 s to `healthy` on the
proof's runners, *measured*), the page unchanged until the link flips. A `NEW` or a way back before 8d8f81d40 keeps no report: its receiver hops to
`127.0.0.1:8765`, which this page no longer listens on (*measured*, §What the proof ran). The new server starts under `NEW`'s io_uring profile, as the usual deploy's
checkout gives it. Docker copies a profile into the container when it is created, so the old container keeps its own
and the way back needs no profile of its own; the file is `NEW`'s until the next update (*measured*, §What the proof ran). **If the check fails**, the way back:

```sh back
docker rm -f wt-pacs-server && docker rename wt-pacs-server-previous wt-pacs-server && docker start wt-pacs-server && healthy
link "$COMMIT"
cmp -s "/etc/wt-pacs/site-$COMMIT.conf" "$SITES/zz-wt-pacs.conf" || site "$COMMIT"
check "$COMMIT"
rm -rf "/srv/wt-pacs-pages/$NEW" "/etc/wt-pacs/site-$NEW.conf"; docker rmi "ghcr.io/dary-dc/wt-pacs-server:$NEW"
```

**Once it passes**, the old one goes:

```sh keep
docker rm wt-pacs-server-previous
docker rmi "ghcr.io/dary-dc/wt-pacs-server:$COMMIT"
rm -rf "/srv/wt-pacs-pages/$COMMIT" "/etc/wt-pacs/site-$COMMIT.conf"
COMMIT=$NEW
```

`COMMIT=$NEW` holds in this shell only: write the new commit into step 0's `COMMIT` before a new shell runs it.

## Undo everything

Each step's **Undo**, from step 9 back to step 1; during an update, the way back first (not run by the proof).
The host is then as step 1 found it, but for what Docker caches of the web image's layers, which `docker rmi` removed with it.

## Cores

`CORES` is read **when the container starts**, on this host: the image was built on another machine and pins nothing.

* `--cpus N` is a quota: N cores' worth of time in each period, on any of the host's cores; it pins nothing. Past it,
  the server waits for the next period (*theory*, CFS bandwidth control). tokio's worker threads are N rounded down.
* `--cpuset-cpus 2,3` is a pin: the server runs only on the cores named, never throttled, and tokio starts one thread a
  core named; other processes still run there unless they are kept off (*theory*).

What each was measured to do: [`docs/design/deploy-from-zero/server-alone.md`](../docs/design/deploy-from-zero/server-alone.md) §Its cores.

## A host whose nginx another program manages

Its files are changed through that program (a control panel, a configuration manager): step 8 becomes that program's
way of adding a site with the rendered `/etc/wt-pacs/site-<commit>.conf` as its content, and its undo that program's
way of removing it. Everything else is as above: the reports need no port and no hop, and where that program's nginx
has no HTTP/2 module, `H2` stays empty and the page is served over HTTP/1.1.

## What the proof ran

`.github/workflows/by-hand.yml` extracts this page's blocks by their tag (`settings` it supplies itself; `session`,
`install`, `certbot`, `update`, `back`, `keep`, then every `undo` from last to first) and runs them as root on a fresh
runner whose nginx already serves another site, checking that site answers the same before, during and after, and that
the host is left as it was found. Before the first update it marks the profile on disk (`defaultErrnoRet` 38, which
no commit serves) and recreates the running server under it, then sees the updated server hold `NEW`'s and the way
back's hold the marked one. Between them it renews the certificate and runs the hook as certbot would, sends a
team's and an automated visit report after the update and after the way back, renames the log and reopens it as above
and sends one more, and opens a series in Chromium over WebTransport and over the WebSocket; on one runner the host's own
nginx answers on `127.0.0.1:8765`, where an older image's receiver hopped, and a report must never reach it. Its results: [`docs/design/deploy-from-zero/server-alone.md`](../docs/design/deploy-from-zero/server-alone.md) §Run by hand.
