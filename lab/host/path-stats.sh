#!/usr/bin/env bash
# path-stats.sh: the running server's path rows since the last collection (deploy.sh `stats`), into $RESULTS/server.jsonl.
# The file is renamed before it is read, so a row written meanwhile starts the next one; the renamed copy stays in the container.
set -euo pipefail
stamp=$(date -u +%Y%m%dT%H%M%SZ)
id=$(docker ps -q --filter label=com.docker.compose.project=wt-pacs --filter label=com.docker.compose.service=server)
[[ -n "$id" ]] || { echo "server: not running"; exit 0; }
docker exec "$id" sh -c "[ ! -f /tmp/path.jsonl ] || mv /tmp/path.jsonl /tmp/path-$stamp.jsonl; cat /tmp/path-$stamp.jsonl 2>/dev/null || true" \
  > "$RESULTS/server.jsonl"
echo "server: $(wc -l < "$RESULTS/server.jsonl") rows, $(grep -c '"closed":true' "$RESULTS/server.jsonl" || true) sessions closed"
