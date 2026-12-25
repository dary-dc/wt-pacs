#!/usr/bin/env bash
# Check 3: Chromium's QUIC and HTTP/2 receive windows re-read at the browser's own tag. docs/transport/evidence/fast-link.md §4
#
#   lab/fast-link/windows.sh VERSION     e.g. 158.0.8127.88
set -euo pipefail
TAG="${1:?usage: windows.sh VERSION}"
for f in net/quic/quic_context.cc net/http/http_network_session.cc; do
  echo "== $f at $TAG"
  curl -fsS "https://chromium.googlesource.com/chromium/src/+/refs/tags/$TAG/$f?format=TEXT" | base64 -d |
    grep -E 'k(Quic|Spdy)(Session|Stream)MaxRecvWindowSize *=|SetInitialStreamFlowControlWindowToSend|SetInitialSessionFlowControlWindowToSend'
done
