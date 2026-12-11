#!/usr/bin/env bash
# h2.sh warm_s=<s> <profile>=<slot_s>... <series>...: arm H beside S and W, the controller blocks on the host's clock. h2.py
set -euo pipefail
exec python3 "$(dirname "$0")/h2.py" "$@"
