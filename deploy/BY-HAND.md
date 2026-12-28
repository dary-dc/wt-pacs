# By hand: the server beside a host's own nginx

For a host that already runs nginx with its own sites and holds a certificate for the name the viewer will answer to,
where nothing else may be disturbed, and whose owner does every step by hand. A machine with no nginx
yet takes [`NEW-MACHINE.md`](NEW-MACHINE.md) instead. Each step gives the command, how to see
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
* `/var/lib/wt-pacs-reports`, the visit reports users chose to send, kept by the server as one file a day,
  `visits-<UTC date>.log`, one JSON line each (the server's user only, `0700`);
* with certbot, its deploy hook `/etc/letsencrypt/renewal-hooks/deploy/wt-pacs` (step 4);
* `/etc/wt-pacs/default.before`, step 2's note of the default server.

Nothing else: no clone, no compose, no compiler, no script left on the host. Docker and nginx are the host's.

## 0. This shell

Every step runs as root in one shell (`sudo -i`) that holds these settings. A new shell runs this step again.

```sh settings
COMMIT=<commit>        # 40 hex, a commit whose images the image workflow built
NAME=<name>            # the name the host's certificate covers, and no server_name of the host's sites yet
ADDR=<addr>            # the address the transport binds, one the host's nginx also answers 443 on
LISTEN=443             # the host's own 443 sites' listen, written the same way (443, or <addr>:443)
CHAIN=<chain file>     # the host's certificate for NAME, leaf first
KEY=<key file>
SITES=<folder>         # the folder the host's nginx includes sites from (step 1 prints them)
FROM=<folder>          # where <id>.sbnd and <id>.metadata.json are now
SERIES=<id>            # the series the page opens on
CORES="--cpus 2"       # or --cpuset-cpus 2,3: §Cores
VISIT_REPORTS=1        # 0: the page offers no visit reports and the server keeps none; nothing else
SERVER_FLAGS=""        # more of the server's flags, such as --congestion bbr; empty for its defaults
```

```sh session
set -o pipefail
H2=""
v=$(nginx -v 2>&1 | sed -n 's#^nginx version: nginx/\([0-9.]*\).*#\1#p')
if nginx -V 2>&1 | grep -q -- --with-http_v2_module && [ "$(printf '1.25.1\n%s\n' "$v" | sort -V | head -n1)" = 1.25.1 ]; then H2="http2 on;"; fi
echo "nginx $v; HTTP/2 for this site: ${H2:-no}"

empty() { local out; out=$(eval "$1") || true; [ -z "$out" ] || { printf '%s\n^ should have been empty\n' "$out"; return 1; }; }

render() {
  docker run --rm --entrypoint sh -e SERIES="$SERIES" -e HTTP_LISTEN="$LISTEN ssl" \
    -e TLS_LISTEN="$H2 ssl_certificate $CHAIN; ssl_certificate_key $KEY;" -e WT_ORIGINS="https://$NAME:4433 wss://$NAME:4433" -e WEBSOCKET= \
    "ghcr.io/dary-dc/wt-pacs-web:$1" -c 'envsubst "\${SERIES} \${HTTP_LISTEN} \${TLS_LISTEN} \${WT_ORIGINS} \${WEBSOCKET}" < /etc/nginx/templates/wt-pacs.conf.template' |
    sed -e "s/server_name  _;/server_name $NAME;/" -e "s#alias /studies/#alias /srv/wt-pacs-studies/#"
}

page() {
  docker rm -f wt-pacs-page >/dev/null 2>&1; rm -rf "/srv/wt-pacs-pages/$1" &&
  docker pull -q "ghcr.io/dary-dc/wt-pacs-web:$1" &&
  docker create --name wt-pacs-page "ghcr.io/dary-dc/wt-pacs-web:$1" >/dev/null &&
  install -d "/srv/wt-pacs-pages/$1" &&
  docker cp wt-pacs-page:/srv/wt-pacs/. "/srv/wt-pacs-pages/$1/" &&
  rmdir "/srv/wt-pacs-pages/$1/wt" && ln -s /srv/wt-pacs-wt "/srv/wt-pacs-pages/$1/wt" &&
  render "$1" > "/etc/wt-pacs/site-$1.conf" &&
  docker rm wt-pacs-page >/dev/null && docker rmi "ghcr.io/dary-dc/wt-pacs-web:$1" >/dev/null
}

start() {
  docker run -d --name wt-pacs-server --restart unless-stopped --network host $CORES \
    --ulimit memlock=67108864 --ulimit nofile=65535 --security-opt seccomp=/etc/wt-pacs/seccomp-uring.json \
    -e EVERY_SERIES=1 -e SERIES="$SERIES" -e WT_URL="https://$NAME:4433/" -e VISIT_REPORTS="$VISIT_REPORTS" \
    -v /srv/wt-pacs-studies:/studies:ro -v /srv/wt-pacs-wt:/run/wt-pacs -v /etc/wt-pacs/tls:/supplied:ro -v /var/lib/wt-pacs-reports:/reports \
    --health-cmd "series-probe --addr $ADDR:4433 --cert-pem /certs/serving.pem" --health-interval 2s --health-timeout 2s --health-retries 15 \
    "ghcr.io/dary-dc/wt-pacs-server:$1" --bind "$ADDR" --websocket $SERVER_FLAGS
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
  transport=$(curl -fsS "https://$NAME/wt/$SERIES/dev-transport.json") &&
  grep -F "\"wt_url\": \"https://$NAME:4433/id/" <<< "$transport" | grep -F '"cert_sha256": ""' &&
  curl -fsS -o /dev/null -D - "https://$NAME/" | grep -i '^cross-origin-embedder-policy: require-corp' &&
  curl -fsS "https://$NAME/series/metadata" | cmp - "/srv/wt-pacs-studies/$SERIES.metadata.json" &&
  reports_url=$(sed -n 's/.*"reports_url": "\([^"]*\)".*/\1/p' <<< "$transport") &&
  if [ "$VISIT_REPORTS" = 1 ]; then
    curl -sS -o /dev/null -w '%{http_code}\n' -H "Origin: https://$NAME" --data '{"schema":4,"from":"automated","visit":"check"}' "${reports_url:-https://$NAME/visit-report}" | grep -x 204
  else
    [ -z "$reports_url" ] && echo "no reports_url"
  fi
}
```

`H2` is `http2 on;` only where the directive exists, nginx 1.25.1 or later built with the HTTP/2 module (of `http2 on;`:
"This directive appeared in version 1.25.1.", nginx.org, `ngx_http_v2_module`). Before it the page is served over
HTTP/1.1: the older `listen … http2` parameter belongs to the address and port, not to one site, so it would turn HTTP/2
on for the host's other sites on that port (*measured* on 1.24.0 and 1.31.11:
[`server-alone.md`](../docs/design/deploy-from-zero/server-alone.md) §Run by hand). `LISTEN` may carry it, as
`LISTEN="443 http2"`, only where every other site on that address and port already has `http2` in its `listen`, or
where there is no other site: then the page is served over HTTP/2 and the other sites answer as before (*measured* on
1.24.0, §What the proof ran).

## 1. Read only

Nothing changes: no file is written, no request reaches nginx, no service is signalled (*measured*, §What the proof ran).
Each `empty` must print nothing; the rest is for reading.

```sh install
uname -m; nproc; uptime; free -m | sed -n 2p
docker version -f 'docker {{.Server.Version}}'; docker info -f 'log driver {{.LoggingDriver}}'
nginx -V 2>&1 | head -n1; nginx -V 2>&1 | grep -o -- --with-http_ssl_module || echo "no TLS module"
nginx -V 2>&1 | grep -oE -- '--without-http_(map|rewrite|gzip|autoindex|charset)_module' || echo "map, rewrite, gzip, autoindex and charset built in"
nginx -T 2>/dev/null | grep -E '^\s*(user|include) |listen[^;]*\b443\b'
test -r /etc/nginx/mime.types && echo "mime.types readable"
command -v ufw >/dev/null && ufw status | head -n1
empty 'ss -Hlntu | grep -E ":4433\s"'
empty 'docker ps -a --format "{{.Names}}" | grep -E "^wt-pacs-"'
empty 'ls -d /srv/wt-pacs /srv/wt-pacs-* /etc/wt-pacs /var/lib/wt-pacs-reports /etc/letsencrypt/renewal-hooks/deploy/wt-pacs 2>/dev/null'
empty 'nginx -T 2>/dev/null | grep -E "server_name[^;]*[[:space:]]$NAME[[:space:];]|\\\$(revalidate|hsts)\b"'
openssl x509 -in "$CHAIN" -noout -subject -ext subjectAltName -enddate
test -r "$KEY" && echo "key readable"
ls -l "$FROM/$SERIES.sbnd" "$FROM/$SERIES.metadata.json"
```

**Worked if:** the ports 4433 (UDP for the transport, TCP for its WebSocket and the visit reports) are free, no name of these
steps exists, the site's names (its two `map`s and `server_name`) are not the host's, the certificate
names `NAME` and has time left, the free cores and memory are what `CORES` assumes, and nginx has what the site needs
(§What the site needs of nginx). Nothing to undo.

## 2. Folders

```sh install
install -d -m 0755 /etc/wt-pacs /srv/wt-pacs-studies /srv/wt-pacs-pages
install -d -o 10001 -m 0755 /srv/wt-pacs-wt
install -d -o 10001 -m 0700 /etc/wt-pacs/tls /var/lib/wt-pacs-reports
curl -skv "https://$ADDR/" -o /dev/null 2>&1 | grep -E '^< HTTP|subject:' > /etc/wt-pacs/default.before; cat /etc/wt-pacs/default.before
```

The server runs as uid 10001; the series stay outside the page's root, so no `location` added there later serves them.
The server writes the visit reports, one file a day (`deploy/README.md` §Visit reports); nothing rotates them, and a day's
file no longer written can be moved or removed at any time. The folder outlives every update and the way back.
**Worked if:** `ls -ld /etc/wt-pacs /etc/wt-pacs/tls /srv/wt-pacs-* /var/lib/wt-pacs-reports` shows them, the last owned
by 10001. The last line notes what a request for a name the host does not serve gets now (its default server), to
compare at step 8. **Undo:**

```sh undo
rm -rf /etc/wt-pacs /srv/wt-pacs-studies /srv/wt-pacs-pages /srv/wt-pacs-wt
```

The reports are the users' visits: copy `/var/lib/wt-pacs-reports/visits-*.log` off the host first if they are to be kept.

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
image's own template into `/etc/wt-pacs/site-<commit>.conf` (answering to `NAME` with the host's certificate; it receives
no visit report, the server does), and removes the web image. **Worked if:** the page's `index.html` is there, the site's
`server_name` is `NAME`, its one `listen` line is `LISTEN` with `ssl`, and `grep alias "/etc/wt-pacs/site-$COMMIT.conf"`
names `/srv/wt-pacs-studies/` and no `/studies/`. **Undo:**

```sh undo
rm -f /srv/wt-pacs; rm -rf /srv/wt-pacs-pages/* /etc/wt-pacs/site-*.conf
docker rmi "ghcr.io/dary-dc/wt-pacs-server:$COMMIT"
```

**Stop here.** Nothing so far is visible to another service: no port, no nginx file. What follows binds UDP and TCP
4433 on `ADDR` and adds a site to the host's nginx.

## 7. The server

```sh install
start "$COMMIT" && healthy
docker logs wt-pacs-server 2>&1 | grep -E '^(root|bind|transport)='
docker inspect -f '{{.HostConfig.SecurityOpt}}' wt-pacs-server
docker inspect -f 'quota={{.HostConfig.NanoCpus}} pin={{.HostConfig.CpusetCpus}}' wt-pacs-server
grep Cpus_allowed_list "/proc/$(docker inspect -f '{{.State.Pid}}' wt-pacs-server)/status"
```

**Worked if:** `healthy` (a QUIC handshake to `ADDR:4433` trusting only the copied leaf, `README.md` §Health), the
banner's `root=`, `bind=` and `transport=` lines (`transport=` names the controller, `congestion=bbr` under `SERVER_FLAGS="--congestion bbr"`) (a `VISIT_REPORTS` neither 0 nor 1 stops the container, naming it), the profile in the security options, and the cores what `CORES` asked (§Cores). **Undo:**

```sh undo
docker rm -f wt-pacs-server
```

The server logs to Docker's default driver, which step 1 printed: `json-file` keeps everything unless the host's
`/etc/docker/daemon.json` sets `log-opts`. About 3.7 kB after a start and two visits, so under 1 MB a day at 1 000
visits (*derived* from the proof's logs); `docker logs wt-pacs-server` reads it.

The firewall, if the host has one, lets UDP and TCP 4433 reach `ADDR`. Its tool is the host's; with ufw it is
`ufw allow 4433` and undone by `ufw delete allow 4433` (not run by the proof: a runner's firewall is off).

## 8. The nginx site

```sh install
site "$COMMIT"
nginx -T 2>/dev/null | grep -E '^# configuration file .*zz-wt-pacs.conf'
curl -skv "https://$ADDR/" -o /dev/null 2>&1 | grep -E '^< HTTP|subject:' | diff /etc/wt-pacs/default.before -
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
and the transport file names a `reports_url` that answers a report 204 (the server's, `https://NAME:4433/visit-report`;
the report sent is marked automated, so it is not kept), or with `VISIT_REPORTS=0` names none. A commit whose
nginx site kept the reports (before the server did, §A host set up when nginx kept the reports) names none either: its
`https://NAME/visit-report` answers instead.
Then a browser opens `https://NAME/` and shows the series.
**Which version runs:** `docker inspect -f '{{.Config.Image}}' wt-pacs-server`.

## Update, and the way back

The new commit is fetched beside the running one; then one container is replaced and the old one is kept, stopped,
until the check passes. The visit reports' folder is the host's, so the update and the way back keep it.

```sh settings
NEW=<commit>
```

```sh update
docker pull -q "ghcr.io/dary-dc/wt-pacs-server:$NEW" && page "$NEW" &&
docker stop wt-pacs-server && docker rename wt-pacs-server wt-pacs-server-previous &&
curl -fsSL "https://raw.githubusercontent.com/dary-dc/wt-pacs/$NEW/deploy/seccomp-uring.json" -o /etc/wt-pacs/seccomp-uring.next &&
mv /etc/wt-pacs/seccomp-uring.next /etc/wt-pacs/seccomp-uring.json &&
start "$NEW" && healthy && link "$NEW" &&
{ cmp -s "/etc/wt-pacs/site-$NEW.conf" "$SITES/zz-wt-pacs.conf" || site "$NEW"; } &&
check "$NEW"
```

The block is one command, so it stops at the first line that fails. Every download comes before `docker stop`: one that
fails leaves the server, the page and the profile as they were, and the block is typed again as it is, since `page`
starts its commit's folder from nothing (*measured*, §What the proof ran). After a failure from `docker stop` on, the
way back below is the next step, not the block again; before it, the way back is not run: there is no
`wt-pacs-server-previous` to go back to.

Only the `docker stop` to `healthy` is seen from outside: a few seconds without the transport (4.2 s to `healthy` on the
proof's runners, *measured*), the page unchanged until the link flips. The new server starts under `NEW`'s io_uring profile, as the usual deploy's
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

### A host set up when nginx kept the reports

A host set up from this page before the server kept the visit reports (its step 0 had `INNER`, or its `COMMIT` was
`f893d7743` or `8d8f81d40`) has the reports' folder owned by nginx's worker user, where the server cannot write: there
the server answers each report 204 and keeps none (*measured*, §What the proof ran). Once, before its first update:

```sh earlier
chown 10001 /var/lib/wt-pacs-reports
rm -f /tmp/wt-pacs-default.before
```

nginx's `visits.log` stays in the folder with every report it kept. nginx no longer writes it once the new site is
served, and writes it again after a way back, since its master opens the log as root. Copy it off and remove it
once the way back is not wanted. The `rm` is the earlier page's note of step 1, no longer needed.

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

## What the site needs of nginx

The rendered site uses the modules `ssl` (`--with-http_ssl_module` in `nginx -V`), `map`, `rewrite` (its `if` and
`rewrite`), `gzip`, `autoindex` and `charset`, which nginx builds in unless `nginx -V` names them
`--without-http_<name>_module`, and the core's `listen`, `server_name`, `root`, `alias`, `try_files`, `location`,
`types`, `default_type`, `add_header`, `server_tokens` and `include /etc/nginx/mime.types`; `http2 on;` only where `H2` is
set. Step 1 prints what of this the host's nginx lacks.

## A host whose nginx another program manages

There no file under nginx's folder is edited and no signal is sent to nginx but by that program (a control panel, a
configuration manager). Render the site first, on any machine with Docker: step 0's settings, `render` from step 0's
second block, and `H2` set by hand, `H2="http2 on;"` only where the host's `nginx -V` is 1.25.1 or later and names
`--with-http_v2_module`:

```sh handover
docker pull -q "ghcr.io/dary-dc/wt-pacs-web:$COMMIT" && render "$COMMIT" > "site-$COMMIT.conf"
docker rmi "ghcr.io/dary-dc/wt-pacs-web:$COMMIT" >/dev/null
grep -nE '^\s*(listen|server_name|ssl_certificate|ssl_certificate_key|http2|include) ' "site-$COMMIT.conf"
```

Hand `site-<commit>.conf` to whoever runs the program, with §What the site needs of nginx to compare with the host's
`nginx -V`, before anything changes on the host. Then, on the host, in step 0's shell, replace `site` so the page waits
for the program instead of writing and reloading:

```sh
site() { echo "now have the program serve /etc/wt-pacs/site-$1.conf as this site, then press Enter"; read -r _; }
```

Step 8 and every update or way back then wait at `site`; step 6 renders the same file on the host (`cmp` it with the one
handed over), and step 8's undo is the program's way of removing the site. Every other step writes only under
`/etc/wt-pacs`, `/srv`, `/var/lib/wt-pacs-reports` and certbot's hook folder.

## What the proof ran

`.github/workflows/by-hand.yml` extracts this page's blocks by their tag (`settings` it supplies itself) and runs them
as root on fresh runners whose nginx already serves another site, checking that site answers the same before, during
and after, and that the host is left as it was found. Each cell first runs step 1 between two snapshots of every file
under `/etc`, `/srv`, `/opt`, `/var/lib`, `/root`, `/tmp` and `/usr/local` (but the runner's own services'), of
Docker, the sockets and nginx's processes, and finds them equal. Most cells then set the host up at `8d8f81d40` from
the page as it was then (nginx keeping the reports), one at `f893d7743` from its own, and two at a later commit from
this page; each renews the certificate and runs the hook as certbot would, runs §A host set up when nginx kept the
reports where it applies, `update`, `back`, `update` again, `keep`, then every `undo` from last to first, and counts
the reports kept by nginx and by the server after each. The two from this page first mark the profile on disk
(`defaultErrnoRet` 38) and see the updated server hold `NEW`'s and the way back's the marked one.
The cells: x86-64 with the distribution's nginx 1.24.0, ARM64 with nginx.org's, nginx 1.28.0 (x86-64) and 1.28.2
(ARM64) built without the HTTP/2 module, `VISIT_REPORTS=0`, `LISTEN="443 http2"` beside a site already so with
`SERVER_FLAGS="--congestion bbr"`, the server pinned to one core that a loop half fills, and an nginx whose files only
a stand-in for another program may change (the site rendered beforehand by `handover` without root or nginx, the page's
`site` given to that program and any signal to nginx refused); and one, set up from this page, whose update first
meets the raw host failing the profile's download as curl 8.5.0 `-f` does on a 503 (exit 22, the `-o` file untouched;
a shell function stands in for curl that once), typed without `set -e` and then typed again: the server's container,
its start, its image, the link and the profile on disk are as before the failure, and the second pass's check passes.
`SERVER_FLAGS` is empty, the server's default `bbr`, in every cell but `LISTEN="443 http2"`'s; `--congestion bbr-bound`
was run in every cell once, by a copy of this proof at `8f4e57e66` (run 52201535650: all ten green, three only on a
second attempt after the raw host answered 503). Series open in Chromium over WebTransport and the
WebSocket. Its results: [`docs/design/deploy-from-zero/server-alone.md`](../docs/design/deploy-from-zero/server-alone.md) §Run by hand.
