#!/usr/bin/env bash
# The gate's parts a change needs: product always, lab and native when a path they build or test from changed.
#   scripts/gate-parts.sh BASE [HEAD]   prints a JSON list; all three when BASE is not a commit here (a new branch)
set -euo pipefail
base=${1:-}
head=${2:-HEAD}
lab='^(lab|server|client|common|deploy|patched|patches|fixtures|scripts)/|^ingest/requirements\.txt$|^Cargo\.(toml|lock)$|^\.github/workflows/(gate|image)\.yml$'
native='^(client/native|client/paint|client/contract|common|server|fixtures|lab/cc-classify|lab/fixtures/window_grey16|patched|patches)/|^lab/scripts/gen_frame_pnm\.py$|^lab/av1/requirements\.txt$|^ingest/tools\.sh$|^scripts/gate\.sh$|^Cargo\.(toml|lock)$|^\.github/workflows/gate\.yml$'
if [[ -z $base ]] || ! changed=$(git diff --name-only "$base...$head" 2>/dev/null); then
  echo '["product","lab","native"]'
  exit 0
fi
parts='"product"'
grep -qE "$lab" <<<"$changed" && parts+=',"lab"'
grep -qE "$native" <<<"$changed" && parts+=',"native"'
echo "[$parts]"
