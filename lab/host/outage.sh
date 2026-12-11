#!/usr/bin/env bash
# outage.sh lengths=<s>:<s>... [lead_ms=] [wait_s=] [rest_s=] [settle_s=]: each outage cut during a fill, on the host's clock. outage.py
set -euo pipefail
exec python3 "$(dirname "$0")/outage.py" "$@"
