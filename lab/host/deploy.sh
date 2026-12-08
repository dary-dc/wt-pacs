#!/usr/bin/env bash
# deploy.sh <commit> [host|published|pair <series> <exact series>]: the image workflow's images of <commit>, run by the
# clone's deploy at <commit> and its deploy/.env; `published` leaves out compose.host.yml, the transport's ports published
# from Docker's bridge; `pair` adds the exact server on 4434 for an optimal-quality series (deploy/README.md §Run it).
set -euo pipefail
commit=${1:?deploy.sh <commit> [host|published|pair <series> <exact series>]}
mode=${2:-host}
[[ "$mode" =~ ^(host|published|pair)$ ]] || { echo "deploy.sh: a mode is host, published or pair"; exit 2; }
if [[ "$mode" == pair ]]; then
  export SERIES=${3:?deploy.sh <commit> pair <series> <exact series>} EXACT_SERIES=${4:?deploy.sh <commit> pair <series> <exact series>}
  export EXACT_WT_URL="https://$LAB_NAME:4434/"
fi
[[ "$commit" =~ ^[0-9a-f]{40}$ ]] || { echo "deploy.sh: a commit is 40 lowercase hex"; exit 2; }
registry=ghcr.io/dary-dc
for image in wt-pacs-server wt-pacs-web; do
  docker pull -q "$registry/$image:$commit" ||
    { echo "no $image:$commit: .github/workflows/image.yml has not built this commit"; exit 3; }
  docker tag "$registry/$image:$commit" "$image"
done
git -C "$LAB_SRC" checkout -q --detach "$commit"
compose=(docker compose -p wt-pacs -f "$LAB_SRC/deploy/compose.yml")
if [[ "$mode" == published ]]; then
  export WS_URL="wss://$LAB_NAME/"  # published, the WebSocket goes through nginx's 443: deploy/README.md §The WebSocket on 443
else
  compose+=(-f "$LAB_SRC/deploy/compose.host.yml")
fi
if [[ "$mode" == pair ]]; then
  compose+=(--profile pair)
else
  "${compose[@]}" --profile pair rm -sf exact  # an earlier pair's exact server does not outlive it
fi
"${compose[@]}" up -d --wait --no-build
"${compose[@]}" ps --format '{{.Service}} {{.Image}} {{.Status}}'
for image in wt-pacs-server wt-pacs-web; do docker image inspect -f "$image {{index .RepoDigests 0}}" "$registry/$image:$commit"; done
