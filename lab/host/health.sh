#!/usr/bin/env bash
# deploy/README.md §The checks from outside that the host can make of itself, dialled at its own address, and the
# containers' health and memory. It cannot see a port from outside: docs/design/lab-host.md §5.
set -uo pipefail
series=$(sed -n 's/^SERIES=//p' "$LAB_SRC/deploy/.env")
get() { curl -sS -m 10 --resolve "$LAB_NAME:443:$LAB_PRIVATE_ADDR" "$@"; }
get -I "https://$LAB_NAME/" | grep -iE '^(HTTP/|cross-origin-embedder-policy|strict-transport-security|server):'
get "https://$LAB_NAME/series/index.json"; echo
get "https://$LAB_NAME/wt/$series/dev-transport.json"; echo
ids=$(docker ps -aq --filter label=com.docker.compose.project=wt-pacs)
[[ -n "$ids" ]] || { echo "no wt-pacs container"; exit 1; }
# shellcheck disable=SC2086
docker inspect -f '{{.Name}} {{.State.Status}} {{if .State.Health}}{{.State.Health.Status}}{{end}}' $ids
# shellcheck disable=SC2086
docker stats --no-stream --format '{{.Name}} {{.MemUsage}}' $ids
