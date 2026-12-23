#!/bin/sh
# deploy/nginx/entrypoint.sh's VISIT_REPORTS, its paths moved under a temp root, envsubst a stub that prints the receiver
# it was given and nginx one that exits: reports are kept unset, empty or 1, not at 0, and any other value is refused;
# the viewer's page names each transport's origin in a dns-prefetch after its title, once however often it starts.
set -eu
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
T="$(mktemp -d)"
trap 'rm -rf "$T"' EXIT
mkdir -p "$T/templates" "$T/conf.d" "$T/bin" "$T/srv/client/viewer" "$T/studies"
sed -e "s#/etc/nginx/templates/#$T/templates/#g" -e "s#/etc/nginx/conf.d/#$T/conf.d/#g" -e "s#/srv/wt-pacs/#$T/srv/#g" -e "s#/studies/#$T/studies/#g" \
  "$ROOT/deploy/nginx/entrypoint.sh" > "$T/entrypoint.sh"
echo '{"exactSeries": "us_cine_smoke"}' > "$T/studies/us_cine_smoke-oq.metadata.json"
echo "the receiver" > "$T/templates/visit-report.conf"
: > "$T/templates/wt-pacs.conf.template"
printf '#!/bin/sh\ncat >/dev/null\nprintf "%%s" "$VISIT_REPORT"\n' > "$T/bin/envsubst"
printf '#!/bin/sh\nexit 0\n' > "$T/bin/nginx"
chmod +x "$T/bin/envsubst" "$T/bin/nginx"
failed=0
check() { if [ "$1" = "$2" ]; then echo "ok: $3"; else echo "FAIL: $3 (got '$1', want '$2')"; failed=1; fi; }
served() { cp "$ROOT/client/viewer/index.html" "$T/srv/client/viewer/index.html"; rm -f "$T/conf.d/default.conf"; env -u VISIT_REPORTS PATH="$T/bin:$PATH" "$@" sh "$T/entrypoint.sh" 2>"$T/err" && cat "$T/conf.d/default.conf"; }

check "$(served)" "the receiver" "VISIT_REPORTS unset: reports are kept"
check "$(served VISIT_REPORTS=)" "the receiver" "VISIT_REPORTS empty: reports are kept"
check "$(served VISIT_REPORTS=1)" "the receiver" "VISIT_REPORTS=1: reports are kept"
check "$(served VISIT_REPORTS=0)" "" "VISIT_REPORTS=0: no receiver"
check "$(served VISIT_REPORTS=false || echo refused)" "refused" "VISIT_REPORTS=false: the container refuses to start"
check "$(cat "$T/err")" 'VISIT_REPORTS "false" is neither 0 nor 1' "and says why"

PAGE="$T/srv/client/viewer/index.html"
hints() { grep -A2 '</title>' "$PAGE" | tail -n +2 | grep -F dns-prefetch; }
served >/dev/null
check "$(hints)" '<link rel="dns-prefetch" href="https://127.0.0.1:4433">' "WT_URL unset: the default transport's origin after the title"
served WT_URL=https://pacs.example.org:4433/ >/dev/null
check "$(hints)" '<link rel="dns-prefetch" href="https://pacs.example.org:4433">' "WT_URL: its origin, port kept, path dropped"
check "$(grep -c '<link rel="preload"' "$PAGE")" "$(grep -c '<link rel="preload"' "$ROOT/client/viewer/index.html")" "the rest of the page kept"
served SERIES=us_cine_smoke-oq EXACT_SERIES=us_cine_smoke WT_URL=https://a.example:4433/ EXACT_WT_URL=https://a.example:4434/ >/dev/null
check "$(hints | tr '\n' ' ')" '<link rel="dns-prefetch" href="https://a.example:4433"> <link rel="dns-prefetch" href="https://a.example:4434"> ' "EXACT_SERIES: both transports"
env PATH="$T/bin:$PATH" WT_URL=https://b.example:4433/ sh "$T/entrypoint.sh" 2>"$T/err"
env PATH="$T/bin:$PATH" WT_URL=https://b.example:4433/ sh "$T/entrypoint.sh" 2>"$T/err"
check "$(grep -c dns-prefetch "$PAGE")" 1 "a restart: one hint, not one per start"
check "$(hints)" '<link rel="dns-prefetch" href="https://b.example:4433">' "and the restart's origin"
check "$(served 'WT_URL=https://a.example"><script>/' || echo refused)" "refused" "a WT_URL whose origin is not a host and port: refused"
check "$(cat "$T/err")" 'WT_URL "https://a.example"><script>/" has no https origin' "and says why"
exit $failed
