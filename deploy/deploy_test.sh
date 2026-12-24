#!/bin/sh
# deploy/deploy.sh on a copy of the clone's deploy/ with docker, git and curl stubbed: a malformed commit, one on no
# release branch and one CI has not built are each refused before anything changes; a good commit is pulled, the running
# images kept as :previous, started and checked; a failed check or start puts :previous and the deploy files back, starts
# and checks them, and exits non-zero naming the check; with no images before, nothing is put back; the transport file
# names deploy/.env's WT_URL, the WebSocket is checked where the page dials it, and a transport on UDP 443 refuses a page that offers HTTP/3 there too.
set -eu
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
T="$(mktemp -d)"
trap 'rm -rf "$T"' EXIT
mkdir -p "$T/clone/deploy" "$T/bin" "$T/tags"
cp "$ROOT/deploy/deploy.sh" "$T/clone/deploy/"
printf 'DOMAIN=pacs.example\nPUBLISH_ADDR=0.0.0.0\nWT_URL=https://pacs.example:4433/\nSERIES=s1\n' > "$T/clone/deploy/.env"
OLD=1111111111111111111111111111111111111111
NEW=2222222222222222222222222222222222222222
R=ghcr.io/dary-dc
cat > "$T/bin/git" <<STUB
#!/bin/sh
echo "git \$*" >> "$T/calls"
case "\$1" in
  merge-base) ! grep -qx "\$3" "$T/foreign" 2>/dev/null ;;
  rev-parse) cat "$T/head" ;;
  checkout) [ ! -e "$T/dirty" ] && echo "\$4" > "$T/head" ;;
esac
STUB
# docker tag copies what a name holds; compose up records what runs, and fails when that image is in up-fails.
cat > "$T/bin/docker" <<STUB
#!/bin/sh
echo "docker \$*" | sed 's#compose -f deploy/compose.yml -f deploy/compose.host.yml #compose #' >> "$T/calls"
key() { echo "\$1" | tr '/:' '__'; }
case "\$1" in
  pull) ! grep -qxF "\$3" "$T/unbuilt" 2>/dev/null ;;
  image) [ -e "$T/tags/wt-pacs-server" ] ;;
  tag) if [ -e "$T/tags/\$(key "\$2")" ]; then cp "$T/tags/\$(key "\$2")" "$T/tags/\$(key "\$3")"; else echo "\$2" > "$T/tags/\$(key "\$3")"; fi ;;
  compose) case " \$* " in *" up "*) ;; *) exit 0 ;; esac; cp "$T/tags/wt-pacs-server" "$T/running"; ! grep -qxF "\$(cat "$T/running")" "$T/up-fails" 2>/dev/null ;;
esac
STUB
# Each answer as README §The checks from outside expects; the URL named in broken answers wrongly while NEW runs.
cat > "$T/bin/curl" <<STUB
#!/bin/sh
for a; do url=\$a; done
echo "curl \$url" >> "$T/calls"
echo "curl: (7) Failed to connect to 203.0.113.9" >&2
if grep -qxF "\$url" "$T/broken" 2>/dev/null && grep -qxF "$R/wt-pacs-server:$NEW" "$T/running"; then echo wrong; exit 0; fi
case "\$url" in
  https://pacs.example/) printf 'HTTP/2 200\r\ncross-origin-embedder-policy: require-corp\r\nstrict-transport-security: max-age=31536000\r\n'
    [ ! -e "$T/h3" ] || printf 'alt-svc: h3=":443"; ma=86400\r\n' ;;
  http://pacs.example:8765/) exit "\$(cat "$T/plain" 2>/dev/null || echo 7)" ;;
  */index.json) echo '["s0","s1"]' ;;
  */dev-transport.json) hash=; grep -qxF "$R/wt-pacs-server:$NEW" "$T/running" && [ -e "$T/pinned" ] && hash=ab12
    ws=; [ ! -e "$T/ws" ] || ws=', "ws_url": "'\$(cat "$T/ws")'/id/s1"'
    echo '{"wt_url": "'\$(cat "$T/wt" 2>/dev/null || echo https://pacs.example:4433)'/id/s1"'\$ws', "cert_sha256": "'\$hash'", "client": "ts"}' ;;
  https://pacs.example:4433/id/s1) printf 101 ;;
  https://pacs.example/id/s1) printf 404 ;;
esac
STUB
chmod +x "$T/bin/git" "$T/bin/docker" "$T/bin/curl"
failed=0
check() { if [ "$1" = "$2" ]; then echo "ok: $3"; else echo "FAIL: $3 (got '$1', want '$2')"; failed=1; fi; }
fresh() { rm -rf "$T/calls" "$T/tags" "$T/running" "$T/broken" "$T/up-fails" "$T/unbuilt" "$T/foreign" "$T/dirty" "$T/pinned" "$T/plain" "$T/wt" "$T/ws" "$T/h3"
  mkdir "$T/tags" && echo "$OLD" > "$T/head" && touch "$T/calls"; }
running() { echo "wt-pacs-$1:$OLD" > "$T/tags/wt-pacs-$1"; }
deploy() { if PATH="$T/bin:$PATH" bash "$T/clone/deploy/deploy.sh" "$@" < /dev/null > "$T/out" 2>&1; then echo 0; else echo $?; fi; }
changed() { grep -cE '^docker (tag|compose)' "$T/calls" || true; }

fresh && running server && running web
check "$(deploy main) $(grep -c . "$T/calls" || true)" "2 0" "a malformed commit refused before any call"
echo "$NEW" > "$T/foreign"
check "$(deploy "$NEW") $(grep -c 'docker pull' "$T/calls" || true) $(tail -n 1 "$T/out")" \
  "2 0 refused: $NEW is in neither origin/claude/release-v0 nor origin/main" "a commit on no release branch refused before any pull"
fresh && running server && running web && echo "$R/wt-pacs-web:$NEW" > "$T/unbuilt"
check "$(deploy "$NEW") $(changed) $(grep -c 'git checkout' "$T/calls" || true)" "3 0 0" \
  "a commit CI has not built: nothing tagged, checked out or started"
fresh && running server && running web && touch "$T/dirty"
check "$(deploy "$NEW") $(changed) $(cat "$T/head")" "2 0 $OLD" "a clone that cannot check out the commit: nothing tagged or started"

fresh && running server && running web
check "$(deploy "$NEW")" 0 "a good commit deployed"
check "$(cat "$T/tags/wt-pacs-server") $(cat "$T/tags/wt-pacs-web") $(cat "$T/head")" "$R/wt-pacs-server:$NEW $R/wt-pacs-web:$NEW $NEW" \
  "its images run under the names compose starts, its deploy files checked out"
check "$(cat "$T/tags/wt-pacs-server_previous") $(cat "$T/tags/wt-pacs-web_previous")" "wt-pacs-server:$OLD wt-pacs-web:$OLD" \
  "the images before kept as :previous"
check "$(grep 'compose' "$T/calls")" "docker compose run -q --rm --no-deps --user 0 --entrypoint chown server 10001 /reports
docker compose up -d --wait --no-build" "the reports' folder handed to the server, then started on the host's network, waiting for health, never built"
check "$(grep -c '^curl' "$T/calls")" 5 "the five checks run"
check "$(grep -c 203.0.113 "$T/out" || true)" 0 "no address beyond deploy/.env's printed"

while IFS='|' read -r code how; do
  fresh && running server && running web && echo "$code" > "$T/plain"
  check "$(deploy "$NEW") $(cat "$T/head")" "0 $NEW" "8765 $how (curl $code): no plain-HTTP copy, deployed"
done <<EOF
7|refused
28|dropped by the provider's network rules
52|closed with no answer
56|reset
EOF
while IFS='|' read -r url name; do
  fresh && running server && running web && echo "$url" > "$T/broken"
  check "$(deploy "$NEW") $(cat "$T/tags/wt-pacs-server") $(cat "$T/tags/wt-pacs-web") $(cat "$T/head") $(grep -c 'compose up' "$T/calls")" \
    "1 wt-pacs-server:$OLD wt-pacs-web:$OLD $OLD 2" "a failed check at $url: the images and deploy files before put back and started"
  check "$(tail -n 1 "$T/out")" "failed: $name; the images before are running and checked" "the rollback checked, $name named"
done <<EOF
https://pacs.example/|the page
http://pacs.example:8765/|no plain-HTTP copy
https://pacs.example/series/index.json|the list
https://pacs.example/wt/s1/dev-transport.json|a series' transport
https://pacs.example:4433/id/s1|the WebSocket
EOF
fresh && running server && running web && touch "$T/pinned"
check "$(deploy "$NEW") $(sed -n 's/^failed: //p' "$T/out" | head -n 1)" "1 a series' transport" \
  "a server pinning its own certificate's hash (none reached /supplied) fails the transport's check"
fresh && running server && running web && echo "$R/wt-pacs-server:$NEW" > "$T/up-fails"
check "$(deploy "$NEW") $(cat "$T/tags/wt-pacs-server") $(head -n 1 "$T/broken" 2>/dev/null || echo -) $(grep -c '^curl' "$T/calls")" \
  "1 wt-pacs-server:$OLD - 5" "a start that fails health: put back and only the rollback checked"
fresh && running server && running web && echo "$R/wt-pacs-server:$NEW" > "$T/up-fails" && echo "wt-pacs-server:$OLD" >> "$T/up-fails"
check "$(deploy "$NEW") $(tail -n 1 "$T/out")" \
  "1 failed: start (docker compose up --wait); the images before are back, and failed too: start (docker compose up --wait)" \
  "the images before failing too is said, not hidden"
fresh && echo https://pacs.example/ > "$T/broken"
check "$(deploy "$NEW") $(tail -n 1 "$T/out") $(ls "$T/tags" | grep -c previous || true)" \
  "1 failed: the page; no images before this deploy to put back 0" "a first deploy that fails: nothing to put back, said"
echo WEB_HOST_NETWORK=1 >> "$T/clone/deploy/.env"
fresh && running server && running web
check "$(deploy "$NEW") $(grep -c '^docker compose -f deploy/compose.web-host.yml \(run\|up\) ' "$T/calls")" "0 2" \
  "WEB_HOST_NETWORK=1: web on the host's network too, compose.web-host.yml named in both calls"
sed -i '/^WEB_HOST_NETWORK=/d' "$T/clone/deploy/.env"
cp "$T/clone/deploy/.env" "$T/env-4433" && sed -i 's#^WT_URL=.*#WT_URL=https://pacs.example/#' "$T/clone/deploy/.env"
fresh && running server && running web && echo https://pacs.example > "$T/wt" && echo wss://pacs.example:4433 > "$T/ws"
check "$(deploy "$NEW") $(grep -c '^curl https://pacs.example:4433/id/s1$' "$T/calls")" "0 1" \
  "WT_URL on 443, the transport file naming it and the WebSocket on 4433: deployed, the WebSocket dialled where the page dials"
fresh && running server && running web && echo https://pacs.example > "$T/wt"
check "$(deploy "$NEW") $(sed -n 's/^failed: //p' "$T/out" | head -n 1)" "1 the WebSocket" \
  "WT_URL on 443 and no ws_url: the page's WebSocket dials nginx's 443, which has no /id/ on the host's network, so the check fails"
fresh && running server && running web
check "$(deploy "$NEW") $(sed -n 's/^failed: //p' "$T/out" | head -n 1)" "1 a series' transport" \
  "WT_URL on 443 and a transport file still naming 4433: the transport's check fails"
fresh && running server && running web && echo https://pacs.example > "$T/wt" && touch "$T/h3"
check "$(deploy "$NEW") $(sed -n 's/^failed: //p' "$T/out" | head -n 1)" "1 UDP 443 for one of two" \
  "WT_URL on 443 and a page offering HTTP/3 on 443: refused, both want UDP 443"
cp "$T/env-4433" "$T/clone/deploy/.env"
fresh && running server && running web && touch "$T/h3"
check "$(deploy "$NEW")" 0 "the transport on 4433 and a page offering HTTP/3: deployed"
# The hand-over, in a clone made as README's of a real origin: old and new on claude/release-v0, foreign on a branch of neither.
G="git -c user.name=t -c user.email=t@t"
mkdir "$T/origin" "$T/real-bin" && cp "$T/bin/docker" "$T/bin/curl" "$T/real-bin/"
$G -C "$T/origin" init -q -b main && mkdir "$T/origin/deploy"
version() { sed "s/^set -euo pipefail\$/&\necho \"deploy.sh of $1\"/" "$ROOT/deploy/deploy.sh" > "$T/origin/deploy/deploy.sh"
  $G -C "$T/origin" add -A && $G -C "$T/origin" commit -qm "$1" && git -C "$T/origin" rev-parse HEAD; }
OLDC=$(version old) && $G -C "$T/origin" checkout -q -b claude/release-v0 && NEWC=$(version new)
$G -C "$T/origin" checkout -q -b other "$OLDC" && FOREIGN=$(version foreign) && $G -C "$T/origin" checkout -q main
git -C "$T/origin" config uploadpack.allowFilter true
git clone -q --filter=blob:none "file://$T/origin" "$T/real" && cp "$T/clone/deploy/.env" "$T/real/deploy/"
check "$(git -C "$T/real" rev-list --objects --missing=print "origin/claude/release-v0" | grep -c '^?')" 1 \
  "the clone is README's, without the files of commits it has not checked out: new's deploy.sh fetched when asked"
real() { fresh && running server && running web && git -C "$T/real" checkout -q --detach "$1"
  [ -z "${3:-}" ] || echo "$R/wt-pacs-server:$3" > "$T/up-fails"
  if PATH="$T/real-bin:$PATH" timeout 20 bash "$T/real/deploy/deploy.sh" "$2" < /dev/null > "$T/out" 2>&1; then echo 0; else echo $?; fi; }
ran() { grep -E '^(deploy.sh of|handed over)' "$T/out" | sed 's/ at [0-9a-f]*$//' | tr '\n' '|'; }
head_is() { [ "$(git -C "$T/real" rev-parse HEAD)" = "$1" ] && echo "$2"; }
check "$(real "$OLDC" "$NEWC") $(ran) $(head_is "$NEWC" new)" "0 deploy.sh of old|handed over to deploy.sh|deploy.sh of new| new" \
  "a newer commit: handed over once, after the branch check, to its own deploy.sh, which deploys it"
check "$(real "$NEWC" "$OLDC") $(ran) $(head_is "$OLDC" old)" "0 deploy.sh of new| old" \
  "an older commit: deployed by the clone's newer deploy.sh, no hand-over"
check "$(real "$OLDC" "$FOREIGN") $(ran) $(head_is "$OLDC" old) $(grep -c 'docker pull' "$T/calls" || true)" "2 deploy.sh of old| old 0" \
  "a commit on no release branch: refused by the clone's deploy.sh, its own never run"
check "$(real "$OLDC" "$NEWC" "$NEWC") $(cat "$T/tags/wt-pacs-server") $(head_is "$OLDC" old)" "1 wt-pacs-server:$OLD old" \
  "a handed-over deploy that fails: the images and the clone's commit before put back"
[ "$failed" = 0 ] && echo "all tests passed"
exit "$failed"
