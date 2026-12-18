#!/bin/sh
# deploy/nginx/entrypoint.sh's VISIT_REPORTS, its paths moved under a temp root, envsubst a stub that prints the receiver
# it was given and nginx one that exits: reports are kept unset, empty or 1, not at 0, and any other value is refused.
set -eu
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
T="$(mktemp -d)"
trap 'rm -rf "$T"' EXIT
mkdir -p "$T/templates" "$T/conf.d" "$T/bin"
sed -e "s#/etc/nginx/templates/#$T/templates/#g" -e "s#/etc/nginx/conf.d/#$T/conf.d/#g" "$ROOT/deploy/nginx/entrypoint.sh" > "$T/entrypoint.sh"
echo "the receiver" > "$T/templates/visit-report.conf"
: > "$T/templates/wt-pacs.conf.template"
printf '#!/bin/sh\ncat >/dev/null\nprintf "%%s" "$VISIT_REPORT"\n' > "$T/bin/envsubst"
printf '#!/bin/sh\nexit 0\n' > "$T/bin/nginx"
chmod +x "$T/bin/envsubst" "$T/bin/nginx"
failed=0
check() { if [ "$1" = "$2" ]; then echo "ok: $3"; else echo "FAIL: $3 (got '$1', want '$2')"; failed=1; fi; }
served() { rm -f "$T/conf.d/default.conf"; env -u VISIT_REPORTS PATH="$T/bin:$PATH" "$@" sh "$T/entrypoint.sh" 2>"$T/err" && cat "$T/conf.d/default.conf"; }

check "$(served)" "the receiver" "VISIT_REPORTS unset: reports are kept"
check "$(served VISIT_REPORTS=)" "the receiver" "VISIT_REPORTS empty: reports are kept"
check "$(served VISIT_REPORTS=1)" "the receiver" "VISIT_REPORTS=1: reports are kept"
check "$(served VISIT_REPORTS=0)" "" "VISIT_REPORTS=0: no receiver"
check "$(served VISIT_REPORTS=false || echo refused)" "refused" "VISIT_REPORTS=false: the container refuses to start"
check "$(cat "$T/err")" 'VISIT_REPORTS "false" is neither 0 nor 1' "and says why"
exit $failed
