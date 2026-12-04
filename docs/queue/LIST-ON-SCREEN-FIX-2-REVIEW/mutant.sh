#!/bin/sh
# dash mutant.sh LISTJS: routes2.sh with check.sh keyed on ids alone (the sums dropped from both sides); cases 3 and 9 must then start.
set -eu
here=$(cd "$(dirname "$0")" && pwd); m=$(mktemp -d); trap 'rm -rf "$m"' EXIT
cp "$here/routes2.sh" "$here/writer.mjs" "$m/"
sed 's#LC_ALL=C sort "$1/index.sums" >"$t/was"#LC_ALL=C sort "$1/index.sums" | cut -d" " -f1 >"$t/was"; cut -d" " -f1 "$t/now" >"$t/n"; mv "$t/n" "$t/now"#' "$here/check.sh" >"$m/check.sh"
! cmp -s "$here/check.sh" "$m/check.sh" || { echo "mutant not applied"; exit 1; }
dash "$m/routes2.sh" "$1"
