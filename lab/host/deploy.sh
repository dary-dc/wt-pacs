#!/usr/bin/env bash
# deploy.sh <commit> [host|published|pair <series> <exact series>] [stats]: the image workflow's images of <commit>, run by the
# clone's deploy at <commit> and its deploy/.env; `published` leaves out compose.host.yml, the transport's ports published
# from Docker's bridge; `pair` adds the exact server on 4434 for an optimal-quality series (deploy/README.md §Run it);
# `stats` runs the dev images (the server with the path sampler, the page with its lab modules), the rows collected by path-stats.sh.
set -euo pipefail
usage="deploy.sh <commit> [host|published|pair <series> <exact series>] [stats]"
commit=${1:?$usage}
[[ "$commit" =~ ^[0-9a-f]{40}$ ]] || { echo "deploy.sh: a commit is 40 lowercase hex"; exit 2; }
words=("${@:2}")
stats=""
if [[ ${#words[@]} -gt 0 && "${words[-1]}" == stats ]]; then stats=1; unset 'words[-1]'; fi
mode=${words[0]:-host}
[[ "$mode" =~ ^(host|published|pair)$ ]] || { echo "deploy.sh: a mode is host, published or pair, then only stats"; exit 2; }
if [[ "$mode" == pair ]]; then
  export SERIES=${words[1]:?$usage} EXACT_SERIES=${words[2]:?$usage}
  export EXACT_WT_URL="https://$LAB_NAME:4434/"
fi
[[ ${#words[@]} -le $([[ "$mode" == pair ]] && echo 3 || echo 1) ]] || { echo "deploy.sh: a mode is host, published or pair, then only stats"; exit 2; }
registry=ghcr.io/dary-dc
declare -A tag=([wt-pacs-server]="$commit${stats:+-dev}" [wt-pacs-web]="$commit${stats:+-dev}")
for image in wt-pacs-server wt-pacs-web; do
  docker pull -q "$registry/$image:${tag[$image]}" ||
    { echo "no $image:${tag[$image]}: .github/workflows/image.yml has not built this commit"; exit 3; }
  docker tag "$registry/$image:${tag[$image]}" "$image"
done
git -C "$LAB_SRC" checkout -q --detach "$commit"
# Off on the lab host: the question after the first picture would change what is timed and drawn.
export VISIT_REPORTS=0
compose=(docker compose -p wt-pacs -f "$LAB_SRC/deploy/compose.yml")
if [[ "$mode" == published ]]; then
  export WS_URL="wss://$LAB_NAME/"  # published, the WebSocket goes through nginx's 443: deploy/README.md §The WebSocket on 443
else
  compose+=(-f "$LAB_SRC/deploy/compose.host.yml")
fi
[[ -z "$stats" ]] || compose+=(-f "$LAB_SRC/lab/host/compose.stats.yml")
if [[ "$mode" == pair ]]; then
  compose+=(--profile pair)
else
  "${compose[@]}" --profile pair rm -sf exact  # an earlier pair's exact server does not outlive it
fi
"${compose[@]}" up -d --wait --no-build
"${compose[@]}" ps --format '{{.Service}} {{.Image}} {{.Status}}'
for image in wt-pacs-server wt-pacs-web; do docker image inspect -f "$image {{index .RepoDigests 0}}" "$registry/$image:${tag[$image]}"; done
