#!/usr/bin/env bash
# patch_crate.sh applies a patch that opens with a `diff --git` header into a directory under this work tree's target/,
# where a build's OUT_DIR lies: the source it leaves equals the one the committed patch gives outside any repository.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
mkdir -p "$ROOT/target"
T="$(mktemp -d "$ROOT/target/patch_crate_test.XXXXXX")"
REF="$(mktemp -d)"
trap 'rm -rf "$T" "$REF"' EXIT
mkdir -p "$T/root/scripts" "$T/root/patches"
cp "$ROOT/scripts/patch_crate.sh" "$T/root/scripts/"
# Each of quinn's patches opens on connection.rs.
for patch in "$ROOT"/patches/quinn-0.11.11-*.patch; do
  { echo "diff --git a/src/connection.rs b/src/connection.rs"; cat "$patch"; } > "$T/root/patches/$(basename "$patch")"
done

bash "$ROOT/scripts/patch_crate.sh" quinn "$REF" >/dev/null
bash "$T/root/scripts/patch_crate.sh" quinn "$T/out" >/dev/null
if cmp -s "$REF/quinn-0.11.11/src/connection.rs" "$T/out/quinn-0.11.11/src/connection.rs"; then
  echo "ok: a diff --git patch applies under the work tree's target/"
else
  echo "FAIL: a diff --git patch left the source under target/ unpatched"
  exit 1
fi
