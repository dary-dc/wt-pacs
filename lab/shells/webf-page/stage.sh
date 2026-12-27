#!/usr/bin/env bash
# The app's files beside its pubspec, as the runner serves them over HTTP and Flutter bundles them as assets: client/
# as the repository has it, the probe, a stand-in transport file (no server runs) for each series the pages name, and
# a series list naming one series, whose metadata is absent.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../../.." && pwd)"
cd "$HERE"
rm -rf client wt series && cp -R "$ROOT/client" client
for dir in wt wt/dbts_a1; do
  mkdir -p "$dir"
  echo '{"wt_url": "https://127.0.0.1:4433/", "cert_sha256": "00", "client": "ts", "ws_url": "ws://127.0.0.1:4434/"}' >"$dir/dev-transport.json"
done
mkdir -p series && echo '["dbts_a1"]' >series/index.json
echo "  assets:" >>pubspec.yaml
python3 -c 'import os, sys; [print(f"    - {d}/") for d in sorted({os.path.dirname(os.path.join(r, f)) for top in sys.argv[1:] for r, _, fs in os.walk(top) for f in fs})]' client probe wt series >>pubspec.yaml
