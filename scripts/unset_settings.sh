#!/usr/bin/env bash
# Every server flag and environment setting, and every client option read, is set by the product or the deploy, or is
# owned in scripts/settings-owners.txt by an operator page or a queue row; anything else is reachable and set by nobody.
# Reads the tree alone: a commit that passed stays green.
# docs/what-the-product-runs.md §Guard
#   scripts/unset_settings.sh    exit 1 naming each setting nobody sets
set -euo pipefail
cd "$(dirname "$0")/.."
OWNERS=scripts/settings-owners.txt

product_files() {
  git ls-files client deploy scripts server/scripts server/dev-server.py \
    | grep -v -e '\.md$' -e '^client/native/' -e '^client/contract/' -e '/test/' -e '\.test\.mjs$' -e '_test\.\(py\|sh\)$' \
      -e 'check' -e '^scripts/unset_settings' -e '^scripts/settings-owners' -e '/built/' -e '^client/.*\.mjs$' \
      -e '^scripts/\(perf_\|pgo_build\|wtcompat\|quic_peek\|stacks_end_to_end\)'
}
flags() {
  git ls-files server/src | grep '\.rs$' | xargs awk '
    /#\[arg\(/ && /long *= *"/ { match($0, /long *= *"[^"]+"/); s = substr($0, RSTART, RLENGTH); gsub(/long *= *"|"/, "", s); print s; next }
    /#\[arg\(/ && /long/ { want = 1; next }
    want && /pub [a-z_]+:/ { match($0, /pub [a-z_]+:/); s = substr($0, RSTART + 4, RLENGTH - 5); gsub(/_/, "-", s); print s; want = 0 }
    want && !/^[[:space:]]*(\/\/|#)/ { want = 0 }' | sort -u
}
options() {
  product_files | grep -E '^client/.*\.(js|mjs|ts)$' | xargs grep -ohE '\b(d|opts|o|cfg|options)\.[a-zA-Z]+ \?\?|\bcfg\.[a-zA-Z]+' \
    | sed -E 's/^[a-z]+\.//; s/ \?\?$//' | sort -u
}
envs() {  # read in the default build: a file under #[cfg(feature …)] left out
  local gated
  gated=$(git grep -h -A1 '#\[cfg(feature' -- server/src | grep -oE 'mod [a-z_]+;' | sed -E 's/mod |;//g' | paste -sd'|')
  git ls-files server/src | grep '\.rs$' | grep -vE "/(${gated:-^})\.rs$" | xargs grep -ohE 'env::var\("[A-Z_]+"\)' \
    | grep -oE '"[A-Z_]+"' | tr -d '"' | sort -u
}
owned() {
  local who
  who=$(awk -v s="$1" '$1 == s { print $2 }' "$OWNERS")
  [[ $who =~ ^[A-Z][A-Z0-9-]+$ ]] && return 0
  [[ $who == */* ]] && [[ -f ${who%%§*} ]]
}

files=$(product_files)
# A table of keys (consumer.js's PRODUCT_KEYS, LAB_KEYS) names an option and sets none.
sets() { awk '/^export const [A-Z_]+_KEYS = \{/ { skip = 1 } !skip { print } skip && /^\};/ { skip = 0 }' $files; }
bad=0
for f in $(flags); do
  # shellcheck disable=SC2086
  grep -qe "--$f\b" $files || owned "--$f" || { echo "server flag --$f: set by no product file, deploy file or owner"; bad=1; }
done
for v in $(envs); do
  # shellcheck disable=SC2086
  grep -qE "\b$v(=|:)" $files || owned "$v" || { echo "server environment $v: set by no product file, deploy file or owner"; bad=1; }
done
for o in $(options); do
  # shellcheck disable=SC2086
  sets | grep -E "\b$o *:" | grep -vE "\b$o *: *undefined|(readonly|private|public) +$o *:" | grep -vqE "\b(d|opts|o|cfg|options)\.$o \?\?" || owned "$o" \
    || { echo "client option $o: read, set by no product file or owner"; bad=1; }
done
exit $bad
