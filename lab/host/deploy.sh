#!/usr/bin/env bash
# deploy.sh <commit> [stats]: the image workflow's images of <commit>, run by the clone's deploy at <commit> and its deploy/.env;
# `stats` runs the server image built with the path sampler, its rows collected by path-stats.sh.
set -euo pipefail
commit=${1:?deploy.sh <commit> [stats]}
[[ "$commit" =~ ^[0-9a-f]{40}$ ]] || { echo "deploy.sh: a commit is 40 lowercase hex"; exit 2; }
stats=""
for word in "${@:2}"; do
  case "$word" in
    stats) stats=1 ;;
    *) echo "deploy.sh: after the commit, only stats"; exit 2 ;;
  esac
done
registry=ghcr.io/dary-dc
declare -A tag=([wt-pacs-server]="$commit${stats:+-stats}" [wt-pacs-web]="$commit")
for image in wt-pacs-server wt-pacs-web; do
  docker pull -q "$registry/$image:${tag[$image]}" ||
    { echo "no $image:${tag[$image]}: .github/workflows/image.yml has not built this commit"; exit 3; }
  docker tag "$registry/$image:${tag[$image]}" "$image"
done
git -C "$LAB_SRC" checkout -q --detach "$commit"
compose=(docker compose -p wt-pacs -f "$LAB_SRC/deploy/compose.yml" -f "$LAB_SRC/deploy/compose.host.yml")
[[ -z "$stats" ]] || compose+=(-f "$LAB_SRC/lab/host/compose.stats.yml")
"${compose[@]}" up -d --wait --no-build
"${compose[@]}" ps --format '{{.Service}} {{.Image}} {{.Status}}'
for image in wt-pacs-server wt-pacs-web; do docker image inspect -f "$image {{index .RepoDigests 0}}" "$registry/$image:${tag[$image]}"; done
