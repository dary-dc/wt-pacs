#!/usr/bin/env bash
# arms.sh slot_s=<s> blocks=<n> [stats] <arm>...: server arms switched on the host's clock, the switch log in $RESULTS. arms.py
set -euo pipefail
exec python3 "$(dirname "$0")/arms.py" "$@"
