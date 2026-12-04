#!/usr/bin/env bash
# The ingest's conformance sets and their second reader, each at its pinned commit, never committed:
# docs/FIXTURES.md §Conformance sets.
#
#   OUT=... lab/ingest-conformance/fetch.sh     default OUT lab/ingest-conformance/data
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
OUT="${OUT:-$HERE/data}"
mkdir -p "$OUT"

# git's commit hash pins every byte of the tree it names.
pinned() {
  local url=$1 commit=$2 dir=$3
  if [[ ! -d "$dir/.git" ]]; then
    git init -q "$dir"
    git -C "$dir" fetch -q --depth 1 "$url" "$commit"
    git -C "$dir" -c advice.detachedHead=false checkout -q FETCH_HEAD
  fi
  local got
  got="$(git -C "$dir" rev-parse HEAD)"
  [[ "$got" == "$commit" ]] || { echo "$url is $got, pinned $commit" >&2; exit 1; }
  git -C "$dir" diff --quiet HEAD || { echo "$dir differs from $commit" >&2; exit 1; }
}

pinned https://github.com/neurolabusc/dcm_qa_philips.git 1a851fb2e9cf9cc2432fb0264e724da29c4bcf51 "$OUT/dcm_qa_philips"
pinned https://github.com/neurolabusc/dcm_qa_enh.git 5b42d0a96c05a4b2dabd37b200a88d158e1bc215 "$OUT/dcm_qa_enh"
pinned https://github.com/rordenlab/dcm2niix.git f6d7a0018d9d268ed1d084faafdedfadcbbb830b "$OUT/dcm2niix-src"

if [[ ! -x "$OUT/dcm2niix-src/b/bin/dcm2niix" ]]; then
  cmake -S "$OUT/dcm2niix-src" -B "$OUT/dcm2niix-src/b" -DCMAKE_BUILD_TYPE=Release >/dev/null
  cmake --build "$OUT/dcm2niix-src/b" -j"$(nproc)" >/dev/null
fi
# The tag v1.0.20250506 names itself v1.0.20250505; -v exits 1 however it went.
version="$("$OUT/dcm2niix-src/b/bin/dcm2niix" -v 2>&1 || true)"
grep -qx 'v1.0.20250505' <<<"$version" || { echo "dcm2niix: $version" >&2; exit 1; }
