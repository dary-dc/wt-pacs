#!/usr/bin/env bash
# The review's own search for every place one lab host, or one architecture, is assumed: git grep on a tree, no checkout.
# search.sh <rev> [ledger-rev]   e.g. search.sh origin/claude/release-v0 origin/claude/work-ledger
set -uo pipefail
rev=${1:?search.sh <rev> [ledger-rev]}; ledger=${2:-origin/claude/work-ledger}
section() { printf '\n## %s\n' "$1"; }
section "branch, environment and secret names (code and workflows)"
git grep -nE "lab-host/(jobs|results)|LAB_HOST_URL|environment: lab-host|claude/net-check\b|group: net-check|RESULTS_BRANCH|JOBS =" "$rev" -- .github lab deploy scripts
section "per-host values read from the host's env file"
git grep -nE "LAB_(NAME|SRC|RESULTS|PRIVATE_ADDR|PUBLIC_ADDR|PROVIDER|BRANCHES)" "$rev" -- lab deploy | grep -v _test
section "architecture: build, images, seccomp, server"
git grep -nE "runs-on|uname -m|aarch64|x86_64|amd64|arm64|platform" "$rev" -- .github deploy/Containerfile deploy/build-arm64.sh client/transport/wasm/build.sh deploy/README.md
git grep -nE "target_arch|core::arch|asm!" "$rev" -- server lab '*.rs' || echo "(no architecture-specific Rust)"
section "docs that speak of one host"
git grep -nE "the lab host|the host's (50|one|two)|one host|HOST-LOCK" "$rev" -- docs/design/net-client-actions.md deploy/README.md .github docs/glossary.md CLAUDE.md
section "queue rules and the scheduler (work ledger)"
git grep -nE "HOST-LOCK|one at a time|the host" "$ledger" -- docs/queue-2026-12-09.md docs/queue/due.py | cut -c1-240 | head -40
