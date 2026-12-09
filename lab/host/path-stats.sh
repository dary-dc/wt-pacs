#!/usr/bin/env bash
# path-stats.sh: each running server's path rows since the last collection (deploy.sh `stats`), into $RESULTS/<service>.jsonl.
# The file is renamed before it is read, so a row written meanwhile starts the next one; the renamed copy stays in the container.
set -euo pipefail
stamp=$(date -u +%Y%m%dT%H%M%SZ)
for service in server exact; do
  id=$(docker ps -q --filter label=com.docker.compose.project=wt-pacs --filter "label=com.docker.compose.service=$service")
  [[ -n "$id" ]] || { echo "$service: not running"; continue; }
  docker exec "$id" sh -c "[ ! -f /tmp/path.jsonl ] || mv /tmp/path.jsonl /tmp/path-$stamp.jsonl; cat /tmp/path-$stamp.jsonl 2>/dev/null || true" \
    > "$RESULTS/$service.jsonl"
  echo "$service: $(wc -l < "$RESULTS/$service.jsonl") rows, $(grep -c '"closed":true' "$RESULTS/$service.jsonl" || true) sessions closed"
done
