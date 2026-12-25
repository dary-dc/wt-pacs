#!/usr/bin/env bash
# deploy.sh <commit>: the image workflow's images of <commit> started with deploy/.env, checked at DOMAIN, and the images
# before put back on any failure: deploy/README.md §From an empty host to the internet.
set -euo pipefail
registry=ghcr.io/dary-dc
images=(wt-pacs-server wt-pacs-web)
compose=(docker compose -f deploy/compose.yml -f deploy/compose.host.yml)

env_value() { sed -n "s/^$1=//p" deploy/.env | tail -n 1; }
refuse() { echo "refused: $1"; exit "$2"; }

on_branch() {
  git merge-base --is-ancestor "$1" origin/claude/release-v0 2>/dev/null ||
    git merge-base --is-ancestor "$1" origin/main 2>/dev/null
}

start() {
  # The server keeps the visit reports; web's visits.log stays as it was, still nginx's: README §Visit reports.
  "${compose[@]}" run -q --rm --no-deps --user 0 --entrypoint chown server 10001 /reports >/dev/null 2>&1 ||
    { failed="start (the reports' folder to the server)"; return 1; }
  "${compose[@]}" up -d --wait --no-build >/dev/null 2>&1 || { failed="start (docker compose up --wait)"; return 1; }
  echo "started"
}

fetch() { curl -sS -m 10 "$@" 2>/dev/null; }

# The checks of README §The checks from outside that need no browser; each sets `failed` to its name.
checks() {
  local head list transport ws plain=0
  head=$(fetch -I "https://$domain/") || true
  grep -qi '^HTTP/2 200' <<<"$head" && grep -qi '^cross-origin-embedder-policy: require-corp' <<<"$head" &&
    grep -qi '^strict-transport-security: max-age=31536000' <<<"$head" || { failed="the page"; return 1; }
  # The transport on UDP 443 and the page's HTTP/3 cannot share it: README §The transport on UDP 443.
  [[ ! ${wt_url%/} =~ ^https://[^:/]+(:443)?$ ]] || ! grep -qi '^alt-svc:.*h3' <<<"$head" || { failed="UDP 443 for one of two"; return 1; }
  fetch -m 5 -o /dev/null "http://$domain:8765/" || plain=$?
  [[ $plain =~ ^(7|28|52|56)$ ]] || { failed="no plain-HTTP copy"; return 1; }
  list=$(fetch "https://$domain/series/index.json") || true
  grep -qF "\"$series\"" <<<"$list" || { failed="the list"; return 1; }
  transport=$(fetch "https://$domain/wt/$series/dev-transport.json") || true
  grep -qF "\"wt_url\": \"${wt_url%/}/" <<<"$transport" && grep -qF '"cert_sha256": ""' <<<"$transport" ||
    { failed="a series' transport"; return 1; }
  # Where the page's `ws` client dials: the file's ws_url, else its wt_url (docs/WIRE.md §The WebSocket mapping).
  ws=$(sed -n 's/.*"ws_url": "\([^"]*\)".*/\1/p' <<<"$transport")
  [[ -n $ws ]] || ws=$(sed -n 's/.*"wt_url": "\([^"]*\)".*/\1/p' <<<"$transport")
  ws=$(fetch -o /dev/null -w '%{http_code}' --http1.1 -H 'Connection: Upgrade' -H 'Upgrade: websocket' \
    -H 'Sec-WebSocket-Version: 13' -H 'Sec-WebSocket-Key: dGhlIHNhbXBsZSBub25jZQ==' "https://${ws#*://}") || true
  [[ $ws == 101 ]] || { failed="the WebSocket"; return 1; }
  echo "checked at $domain: the page, no plain-HTTP copy, the list, a series' transport, the WebSocket"
}

# In a function, read whole before the checkout below replaces this file.
main() {
  local commit=${1:-} before previous="" image own
  [[ $commit =~ ^[0-9a-f]{40}$ ]] || refuse "a commit is 40 lowercase hex: deploy/deploy.sh <commit>" 2
  cd "$(dirname "$(readlink -f "$0")")/.."
  [[ -f deploy/.env ]] || refuse "no deploy/.env (deploy/host-setup.sh writes it)" 2
  domain=$(env_value DOMAIN)
  [[ -n $domain ]] || domain=$(env_value WT_URL | sed -n 's#^[a-z]*://\([^:/]*\).*#\1#p')
  series=$(env_value SERIES)
  wt_url=$(env_value WT_URL)
  [[ -n $wt_url ]] || wt_url="https://$domain:4433/"
  [[ -n $domain && -n $series ]] || refuse "deploy/.env names no DOMAIN (nor WT_URL) or no SERIES" 2
  [[ $(env_value WEB_HOST_NETWORK) != 1 ]] || compose+=(-f deploy/compose.web-host.yml)
  git fetch -q origin claude/release-v0 main
  on_branch "$commit" || refuse "$commit is in neither origin/claude/release-v0 nor origin/main" 2
  # A newer commit is judged by its own checks, an older one by these: README §From an empty host to the internet.
  if [[ ${DEPLOY_SCRIPT_OF:-} != "$commit" ]] && ! git merge-base --is-ancestor "$commit" HEAD 2>/dev/null; then
    own=$(git show "$commit:deploy/deploy.sh") || refuse "$commit has no deploy/deploy.sh" 2
    echo "handed over to deploy.sh at $commit"
    DEPLOY_SCRIPT_OF=$commit exec bash -c "$own" deploy/deploy.sh "$commit"
  fi
  for image in "${images[@]}"; do
    docker pull -q "$registry/$image:$commit" >/dev/null 2>&1 ||
      refuse "no $image:$commit: .github/workflows/image.yml has not built it" 3
  done
  echo "pulled ${images[*]} at $commit"
  before=$(git rev-parse HEAD)
  git checkout -q --detach "$commit" || refuse "the clone could not check out $commit (local changes?)" 2
  echo "deploy files at $commit, from $before"
  if docker image inspect "${images[@]}" >/dev/null 2>&1; then
    for image in "${images[@]}"; do docker tag "$image" "$image:previous"; done
    previous=1
    echo "the images before kept as :previous"
  fi
  for image in "${images[@]}"; do docker tag "$registry/$image:$commit" "$image"; done
  if start && checks; then echo "deployed $commit"; exit 0; fi
  local first=$failed
  echo "failed: $first"
  [[ -n $previous ]] || { echo "failed: $first; no images before this deploy to put back"; exit 1; }
  for image in "${images[@]}"; do docker tag "$image:previous" "$image"; done
  git checkout -q --detach "$before"
  echo "rolled back to the images before, deploy files at $before"
  if start && checks; then
    echo "failed: $first; the images before are running and checked"
  else
    echo "failed: $first; the images before are back, and failed too: $failed"
  fi
  exit 1
}

main "$@"
