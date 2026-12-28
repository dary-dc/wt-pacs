# A new machine: the viewer on a host that has nothing yet

For a fresh Ubuntu 24.04 machine (the release the proof ran; another release's `docker.io` differs) with a public address and a name pointing at it, and nothing else: no Docker, no nginx, no
certificate. The product's two images run as they are, the web image's own nginx in front, so no nginx is installed on
the host. A host that already runs its own nginx takes [`BY-HAND.md`](BY-HAND.md) instead; the unattended deploy from a
clone is [`README.md`](README.md) §From an empty host to the internet. Each step gives the command, why, how to see it
worked, and how to undo it. The whole page, undo included, is run by `.github/workflows/new-machine.yml` (§What the proof ran).

## What lands on the host

* Docker and certbot, Ubuntu's packages, and certbot's certificate for `NAME` with its renewal timer;
* the two images `ghcr.io/dary-dc/wt-pacs-server:<commit>` and `wt-pacs-web:<commit>`, one container of each,
  `wt-pacs-server` on the host's network and `wt-pacs-web` publishing TCP 443;
* two Docker volumes: `wt-pacs-transport` (what the server writes for the page, emptied at each server start) and
  `wt-pacs-reports` (the visit reports users chose to send, `visits.log`, one JSON line each);
* `/etc/wt-pacs/tls/` (a copy of the certificate), `/etc/wt-pacs/seccomp-uring.json`, `/srv/wt-pacs-studies/` (the series);
* certbot's deploy hook, `/etc/letsencrypt/renewal-hooks/deploy/wt-pacs`.

Nothing else: no clone, no compose, no compiler, no nginx on the host.

## 0. This shell

Outside the machine first: the name's A record points at its public address (no AAAA: the server binds `ADDR` alone),
and the provider's network rules let in TCP 80 and 443 and UDP and TCP 4433. Then every step runs as root in one bash
shell (`sudo -i`) that holds these settings; a new shell runs this step again.

```sh settings
COMMIT=<commit>        # 40 hex, a commit of claude/release-v0 or main whose images the image workflow built
NAME=<name>            # the name whose A record is this machine's public address
ADDR=<addr>            # this machine's address for NAME on its own interface (ip -4 addr)
EMAIL=<email>          # where the certificate authority sends its expiry notices
FROM=<folder>          # where <id>.sbnd and <id>.metadata.json were copied onto the machine (scp, rsync)
SERIES=<id>            # the series the page opens on
CORES="--cpus 2"       # or --cpuset-cpus 2,3: BY-HAND.md §Cores
VISIT_REPORTS=1        # 0: the page offers no visit reports and none are kept; nothing else
```

```sh session
set -o pipefail
healthy() {
  for _ in $(seq 30); do
    [ "$(docker inspect -f '{{.State.Health.Status}}' "wt-pacs-$1")" = healthy ] && { echo "$1 healthy"; return; }; sleep 2
  done
  docker logs --tail 20 "wt-pacs-$1"; return 1
}

start() {
  docker run -d --name wt-pacs-server --restart unless-stopped --network host $CORES \
    --ulimit memlock=67108864 --ulimit nofile=65535 --security-opt seccomp=/etc/wt-pacs/seccomp-uring.json \
    -e SERIES="$SERIES" -e WT_URL="https://$NAME:4433/" -e EVERY_SERIES=1 \
    -v /srv/wt-pacs-studies:/studies:ro -v wt-pacs-transport:/run/wt-pacs -v /etc/wt-pacs/tls:/supplied:ro \
    --health-cmd "series-probe --addr $ADDR:4433 --cert-pem /certs/serving.pem" --health-interval 2s \
    --health-timeout 2s --health-retries 15 "ghcr.io/dary-dc/wt-pacs-server:$1" --bind "$ADDR" --websocket && healthy server &&
  docker run -d --name wt-pacs-web --restart unless-stopped -p "$ADDR:443:443" \
    -e SERIES="$SERIES" -e WT_URL="https://$NAME:4433/" -e VISIT_REPORTS="$VISIT_REPORTS" \
    -v /srv/wt-pacs-studies:/studies:ro -v wt-pacs-transport:/srv/wt-pacs/wt:ro -v /etc/wt-pacs/tls:/tls:ro \
    -v wt-pacs-reports:/reports --health-cmd "wget -q -O /dev/null http://127.0.0.1:8765/" --health-interval 2s \
    --health-timeout 2s --health-retries 15 "ghcr.io/dary-dc/wt-pacs-web:$1" && healthy web
}

check() {
  docker inspect -f '{{.Config.Image}}' wt-pacs-server wt-pacs-web | diff - <(printf 'ghcr.io/dary-dc/wt-pacs-%s:%s\n' server "$1" web "$1") &&
  curl -fsS "https://$NAME/wt/$SERIES/dev-transport.json" | grep -F "\"wt_url\": \"https://$NAME:4433/id/" | grep -F '"cert_sha256": ""' &&
  curl -fsS -o /dev/null -D - "https://$NAME/" | grep -i '^cross-origin-embedder-policy: require-corp' &&
  curl -fsS -o /dev/null -w 'HTTP/%{http_version}\n' "https://$NAME/" | grep -x HTTP/2 &&
  curl -fsS "https://$NAME/series/metadata" | cmp - "/srv/wt-pacs-studies/$SERIES.metadata.json" &&
  curl -sS -o /dev/null -w '%{http_code}\n' "https://$NAME/visit-report" | grep -x "$([ "$VISIT_REPORTS" = 1 ] && echo 204 || echo 404)"
}
```

`start` is the two `docker run`, with what `compose.yml` and `compose.host.yml` give each service: the server on the
host's network so the transport has no userspace hop, the web container after the server is healthy, as compose's
`depends_on` waits.

## 1. Docker and certbot

```sh install
apt-get update -q && NEEDRESTART_SUSPEND=1 apt-get install -y -q docker.io certbot
```

Paste nothing after this command until the prompt is back: the install reads what is pasted after it as its own input
and drops it. `NEEDRESTART_SUSPEND=1` keeps Ubuntu's `needrestart` from stopping it to ask which services to restart.

```sh install
docker version -f 'docker {{.Server.Version}}' && certbot --version
```

Docker runs the two images; certbot asks for the certificate and renews it by its own timer. Ubuntu's packages are one
command and come with the machine's updates; Docker's own packages serve as well. **Worked if:** both print a version.
**Undo** (also removes every image, container and volume, the reports among them):

```sh undo
NEEDRESTART_SUSPEND=1 apt-get purge -y -q --autoremove docker.io containerd runc certbot && rm -rf /var/lib/docker /var/lib/containerd /etc/docker /etc/letsencrypt /var/lib/letsencrypt /var/log/letsencrypt
```

One command, so nothing is pasted after the purge. The chains Docker added to iptables stay until the next reboot (*theory*: nothing in the purge removes them).

## 2. The ports

```sh install
if ufw status | grep -q '^Status: active'; then for p in 80/tcp 443/tcp 4433/tcp 4433/udp; do ufw allow "$p"; done; fi
```

TCP 80 for the certificate's challenge, 443 for the page, UDP 4433 for the transport and TCP 4433 for its WebSocket.
Ubuntu leaves ufw off, and then this does nothing; another firewall opens the same by its own tool. **Worked if:**
`ufw status` lists the four, or says inactive. **Undo:**

```sh undo
if ufw status | grep -q '^Status: active'; then for p in 80/tcp 443/tcp 4433/tcp 4433/udp; do ufw delete allow "$p"; done; fi
```

## 3. The certificate

```sh certificate
certbot certonly --standalone -n --agree-tos -m "$EMAIL" -d "$NAME"
```

```sh install
install -d -m 0755 /etc/wt-pacs && install -d -o 10001 -m 0700 /etc/wt-pacs/tls
install -o 10001 -m 0644 "/etc/letsencrypt/live/$NAME/fullchain.pem" /etc/wt-pacs/tls/cert.pem
install -o 10001 -m 0600 "/etc/letsencrypt/live/$NAME/privkey.pem" /etc/wt-pacs/tls/key.pem
install -d /etc/letsencrypt/renewal-hooks/deploy && cat > /etc/letsencrypt/renewal-hooks/deploy/wt-pacs <<EOF
#!/bin/sh
[ "\$RENEWED_LINEAGE" = /etc/letsencrypt/live/$NAME ] || exit 0
install -o 10001 -m 0644 "\$RENEWED_LINEAGE/fullchain.pem" /etc/wt-pacs/tls/cert.pem &&
  install -o 10001 -m 0600 "\$RENEWED_LINEAGE/privkey.pem" /etc/wt-pacs/tls/key.pem &&
  docker restart wt-pacs-server && docker exec wt-pacs-web nginx -s reload
EOF
chmod 0755 /etc/letsencrypt/renewal-hooks/deploy/wt-pacs
```

certbot answers the challenge itself on TCP 80, which nothing else here takes, so its timer renews the same way with
nothing stopped. The server runs as uid 10001 and reads its pair once at start, hence a copy it owns, and the hook,
which certbot runs after each certificate it renews, copies the new pair, restarts the server and reloads the page's
nginx (certbot's documentation and `certbot --help`, quoted in [`BY-HAND.md`](BY-HAND.md) step 4). **Worked if:**
`openssl x509 -in /etc/wt-pacs/tls/cert.pem -noout -subject -enddate` names `NAME`. **Undo:**

```sh undo
rm -rf /etc/wt-pacs /etc/letsencrypt/renewal-hooks/deploy/wt-pacs
```

```sh certificate-undo
certbot delete -n --cert-name "$NAME"
```

## 4. The series

```sh install
install -d -m 0755 /srv/wt-pacs-studies && install -m 0644 "$FROM"/*.sbnd "$FROM"/*.metadata.json /srv/wt-pacs-studies/
ls /srv/wt-pacs-studies
```

Kept outside the containers so an update keeps them; the server serves every `<id>.sbnd` with its `<id>.metadata.json`,
each opened by `?series=<id>`. **Worked if:** each `.sbnd` has its `.metadata.json`. **Undo:**

```sh undo
rm -rf /srv/wt-pacs-studies
```

## 5. The images and the io_uring profile

```sh install
curl -fsSL "https://raw.githubusercontent.com/dary-dc/wt-pacs/$COMMIT/deploy/seccomp-uring.json" -o /etc/wt-pacs/seccomp-uring.json
docker pull -q "ghcr.io/dary-dc/wt-pacs-server:$COMMIT" && docker pull -q "ghcr.io/dary-dc/wt-pacs-web:$COMMIT"
```

Each tag is one manifest for x86-64 and ARM64, so the machine pulls its own platform. The profile is Docker's default
with the three `io_uring_*` calls allowed (`README.md` §Container settings). **Worked if:** both pulls print the image's
name. **Undo:**

```sh undo
docker rmi "ghcr.io/dary-dc/wt-pacs-server:$COMMIT" "ghcr.io/dary-dc/wt-pacs-web:$COMMIT"
rm -f /etc/wt-pacs/seccomp-uring.json
```

## 6. The server and the page

```sh install
start "$COMMIT"
```

**Worked if:** `server healthy` (a QUIC handshake to `ADDR:4433` trusting only the copied certificate, `README.md`
§Health), then `web healthy`. **Undo**, the reports' volume last: they are the users' visits, so
`docker cp wt-pacs-web:/reports/visits.log .` first if they are to be kept:

```sh undo
docker rm -f wt-pacs-web wt-pacs-server && docker volume rm wt-pacs-transport
docker volume rm wt-pacs-reports
```

## 7. Check

```sh install
check "$COMMIT"
```

**Worked if:** both containers run `COMMIT`, the series' transport file names `https://NAME:4433/id/…` with an empty
`cert_sha256` (the certificate is a public one the browser trusts), the page is cross-origin isolated and served over
HTTP/2, `/series/metadata` is `SERIES`', and the page offers visit reports (`GET /visit-report` 204), or with
`VISIT_REPORTS=0` does not (404). Then a browser opens `https://NAME/` and shows the series. The renewal, without
waiting for one:

```sh renewal
RENEWED_LINEAGE=/etc/letsencrypt/live/$NAME /etc/letsencrypt/renewal-hooks/deploy/wt-pacs && healthy server && check "$COMMIT"
```

and `certbot renew --dry-run` asks the authority's test service once (not run by the proof). Reading the reports:
`docker exec wt-pacs-web cat /reports/visits.log`.

## Update, and the way back

The new images are pulled beside the running ones; then both containers are replaced and the old ones kept, stopped,
until the check passes. The reports' volume and the series are the host's, so the update and the way back keep them.

```sh settings
NEW=<commit>
```

```sh update
docker pull -q "ghcr.io/dary-dc/wt-pacs-server:$NEW" && docker pull -q "ghcr.io/dary-dc/wt-pacs-web:$NEW" &&
curl -fsSL "https://raw.githubusercontent.com/dary-dc/wt-pacs/$NEW/deploy/seccomp-uring.json" -o /etc/wt-pacs/seccomp-uring.next &&
mv /etc/wt-pacs/seccomp-uring.next /etc/wt-pacs/seccomp-uring.json &&
docker stop wt-pacs-web && docker rename wt-pacs-web wt-pacs-web-previous &&
docker stop wt-pacs-server && docker rename wt-pacs-server wt-pacs-server-previous &&
start "$NEW" &&
check "$NEW"
```

The block is one command, so it stops at the first line that fails. Every download comes before the first `docker
stop`: one that fails leaves both containers and the profile as they were, and the block is typed again as it is
(*measured*, §What the proof ran). After a failure from the first `docker stop` on, the way back below is the next step,
not the block again.

From the first `docker stop` to `web healthy` the page and the transport are down: 6.6 to 8.9 s on the proof's
runners (*measured*). The new server starts under `NEW`'s io_uring profile, as the usual deploy's checkout gives it.
Docker copies a profile into the container when it is created, so the old server keeps its own and the way back needs
no profile of its own; the file is `NEW`'s until the next update (*measured*, §What the proof ran). **If the check fails**, the way back:

```sh back
docker rm -f wt-pacs-web wt-pacs-server || true
for c in server web; do docker rename "wt-pacs-$c-previous" "wt-pacs-$c" && docker start "wt-pacs-$c" && healthy "$c"; done
check "$COMMIT"
docker rmi "ghcr.io/dary-dc/wt-pacs-server:$NEW" "ghcr.io/dary-dc/wt-pacs-web:$NEW"
```

**Once it passes**, the old ones go:

```sh keep
docker rm wt-pacs-web-previous wt-pacs-server-previous
docker rmi "ghcr.io/dary-dc/wt-pacs-server:$COMMIT" "ghcr.io/dary-dc/wt-pacs-web:$COMMIT"
COMMIT=$NEW
```

`COMMIT=$NEW` holds in this shell only: write the new commit into step 0's `COMMIT` before a new shell runs it.

## Undo everything

Each step's **Undo**, from step 6 back to step 1; during an update, the way back first. The installed packages, the
folders the page writes, the listening ports and ufw are then as the machine came, which is what the proof compares;
Ubuntu's package lists, the iptables chains until a reboot (step 1) and the account certbot registered with the
authority (`certbot delete` does not close it) are not. The proof does not compare `/etc/group` (`docker.io` adds a
`docker` group) nor systemd's units and timers.

## What the usual deploy gives, on each page

The usual deploy is [`README.md`](README.md) §From an empty host to the internet: a clone, `host-setup.sh`, compose.

| the usual deploy gives | this page | [`BY-HAND.md`](BY-HAND.md) |
| --- | --- | --- |
| visit reports kept, `visit-reports` volume | kept, `wt-pacs-reports` volume | kept, `/var/lib/wt-pacs-reports` through the host's nginx |
| HTTP/2 for the page | kept: the web image's own nginx | kept where the host's nginx has `http2 on;` (1.25.1 or later), else HTTP/1.1, and said |
| renewal by certbot's hook | kept: the hook copies, restarts the server, reloads the page's nginx | kept: the hook copies and restarts the server; the host's nginx reloads its own |
| the WebSocket on the server's TCP 4433 | kept | kept |
| the WebSocket on 443 and the transport on UDP 443 (`WT_PORT=443`) | left out: it needs a NAT rule made persistent in ufw's or iptables' files, a step of its own; `README.md` §The transport on UDP 443 | left out, the same reason |
| several series, `EVERY_SERIES=1` | kept | kept |
| the health checks | kept, both containers | kept, the server; the host's nginx is the host's |
| the way back, the old images kept | kept: the old containers kept stopped until the check | kept, the same, and the old page's folder |
| the firewall opened by `host-setup.sh` (ufw, else iptables-persistent) | ufw when active; another firewall by its own tool | the host's own |
| deploys from a session (`deploy/agent.py`) | left out: this page is an owner's by hand | left out, the same reason |

## What the proof ran

`.github/workflows/new-machine.yml` removes Docker and nginx from a fresh GitHub runner, then extracts this page's
blocks by their tag (`settings` it supplies itself; `session`, `install`, `renewal`, `update`, `back`, `keep`, then every
`undo` from last to first) and runs them as root. **A test certificate stands for certbot's:** the runner has no public
name, so the `certificate` and `certificate-undo` blocks are not run; the workflow writes a test authority's certificate
where certbot keeps its own, `/etc/letsencrypt/live/<name>/`, and removes it. Between the blocks it renews that
certificate and runs the hook, sends a team's and an automated visit report after the update and after the way back, and
opens a series in Chromium over WebTransport and over the WebSocket. One cell's update first meets the raw host failing
the profile's download as curl 8.5.0 `-f` does on a 503 (exit 22, the `-o` file untouched; a shell function stands in
for curl that once), typed without `set -e` and then typed again: both containers, their start and image, and the
profile on disk are as before the failure, and the second pass's check passes. Before the first update it marks the profile on disk
(`defaultErrnoRet` 38, which no commit serves) and recreates the running server under it, then sees the updated server
hold `NEW`'s and the way back's hold the marked one. **It runs the blocks as one script**, so it cannot see what a
pasted install swallows (step 1): that was seen by hand, in a real shell. Then it compares the host with how it was found.
Results: [`docs/design/deploy-from-zero/new-machine.md`](../docs/design/deploy-from-zero/new-machine.md).
