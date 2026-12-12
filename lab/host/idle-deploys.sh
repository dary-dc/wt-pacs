#!/usr/bin/env bash
# idle-deploys.sh block_s=<s> blocks=<n> [profile=<name>] <series>...: arm S served while the published deploy's TCP
# restart after idle is switched 0/1 on the host's clock. idle_deploys.py
set -euo pipefail
exec python3 "$(dirname "$0")/idle_deploys.py" "$@"
