#!/usr/bin/env bash
# deploy.sh <commit> [published]: the image workflow's images of <commit>, run by the clone's deploy at <commit> and its
# deploy/.env; `published` leaves out compose.host.yml, the transport's ports published from Docker's bridge.
set -euo pipefail
commit=${1:?deploy.sh <commit> [published]}
mode=${2:-host}
[[ "$mode" =~ ^(host|published)$ ]] || { echo "deploy.sh: a mode is host or published"; exit 2; }
[[ "$commit" =~ ^[0-9a-f]{40}$ ]] || { echo "deploy.sh: a commit is 40 lowercase hex"; exit 2; }
registry=ghcr.io/dary-dc
for image in wt-pacs-server wt-pacs-web; do
  docker pull -q "$registry/$image:$commit" ||
    { echo "no $image:$commit: .github/workflows/image.yml has not built this commit"; exit 3; }
  docker tag "$registry/$image:$commit" "$image"
done
git -C "$LAB_SRC" checkout -q --detach "$commit"
compose=(docker compose -p wt-pacs -f "$LAB_SRC/deploy/compose.yml")
if [[ "$mode" == host ]]; then
  compose+=(-f "$LAB_SRC/deploy/compose.host.yml")
else
  export WS_URL="wss://$LAB_NAME/"  # published, the WebSocket goes through nginx's 443: deploy/README.md §The WebSocket on 443
fi
"${compose[@]}" up -d --wait --no-build
"${compose[@]}" ps --format '{{.Service}} {{.Image}} {{.Status}}'
for image in wt-pacs-server wt-pacs-web; do docker image inspect -f "$image {{index .RepoDigests 0}}" "$registry/$image:$commit"; done
