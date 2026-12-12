#!/bin/sh
# Every container with its own network namespace keeps TCP's window through a silence; none on the host's network
# carries a net.* sysctl, which Docker refuses there. docs/transport/evidence/tcp-restart-after-idle.md
set -eu
D="$(cd "$(dirname "$0")" && pwd)"
failed=0
render() { docker compose --profile pair "$@" config --format json | python3 -c '
import json, sys
for name, s in sorted(json.load(sys.stdin)["services"].items()):
    print(name, s.get("network_mode", "own"), s.get("sysctls", {}).get("net.ipv4.tcp_slow_start_after_idle", "-"))'; }
check() {
  while read -r name net value; do
    want=0
    [ "$net" = host ] && want=-
    if [ "$value" = "$want" ]; then echo "ok: $1 $name ($net network) $value"; else echo "FAIL: $1 $name ($net network) $value, want $want"; failed=1; fi
  done
}
render -f "$D/compose.yml" | check published
render -f "$D/compose.yml" -f "$D/compose.host.yml" | check host
exit $failed
