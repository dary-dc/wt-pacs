#!/bin/bash
# The visit report's receiver, deploy/nginx/visit-report.conf in the rendered template, checked on one nginx binary:
# kept, not kept, refused, limited, after a reload and after a rotation. docs/adr/telemetry-in-production.md §4.
#   lab/visit-report/receiver.sh NGINX [unread]   # unread: the mutant whose body is never read, which must fail
set -u
NGINX=$1 MUTANT=${2:-}
ROOT=$(cd "$(dirname "$0")/../.." && pwd)
T=$(mktemp -d) PORT=${PORT:-18765}
trap '"$NGINX" -p "$T" -c "$T/nginx.conf" -s stop 2>/dev/null; sleep 0.3; rm -rf "$T"' EXIT
mkdir -p "$T/reports" "$T/srv" "$T/logs"
fail=0
check() { if [ "$1" = "$2" ]; then echo "ok: $3"; else echo "FAIL: $3: got '$1', want '$2'"; fail=1; fi; }

receiver=$(cat "$ROOT/deploy/nginx/visit-report.conf")
[ "$MUTANT" = unread ] && receiver=$(sed 's#proxy_pass http://visit_report_body;#return 204;#' <<<"$receiver")
VISIT_REPORT=$receiver python3 -I -c 'import os, re, sys; print(re.sub(r"\$\{([A-Z_]+)\}",
  lambda m: {"VISIT_REPORT": os.environ["VISIT_REPORT"], "HTTP_LISTEN": sys.argv[1], "SERIES": "grey"}.get(m[1], ""), sys.stdin.read()))' $PORT \
  < "$ROOT/deploy/nginx/wt-pacs.conf.template" | sed -e "s#/srv/wt-pacs#$T/srv#g" -e "s#/reports/#$T/reports/#g" \
  -e "s#include *.*/etc/nginx/mime.types;#include $(dirname "$NGINX")/../conf/mime.types;#" > "$T/site.conf"
cat > "$T/nginx.conf" <<EOF
user root; worker_processes 1; pid $T/nginx.pid; error_log $T/error.log;
events {}
http { access_log $T/access.log; client_body_temp_path $T/body; proxy_temp_path $T/proxy; include $T/site.conf; }
EOF
start() { "$NGINX" -p "$T" -c "$T/nginx.conf" -e "$T/error.log" 2>>"$T/stderr" && sleep 0.3; }
stop() { "$NGINX" -p "$T" -c "$T/nginx.conf" -s stop; sleep 0.5; }
signal() { "$NGINX" -p "$T" -c "$T/nginx.conf" -s "$1" 2>>"$T/stderr"; sleep 0.5; }
# post FROM BODY [ORIGIN]: the answer's status
post() { curl -sS -o /dev/null -w '%{http_code}' --interface "$1" -H "Content-Type: text/plain" ${3:+-H "Origin: $3"} \
  --data-binary @- "http://127.0.0.1:$PORT/visit-report" <<<"$2"; }
lines() { cat "$T/reports/${1:-visits.log}" 2>/dev/null | wc -l | tr -d ' '; }
report() { printf '{"schema":4,"from":"%s","visit":"%s"}' "$1" "$2"; }
padded() { local head='{"schema":4,"from":"user","visit":"' tail='"}'; printf '%s%s%s' "$head" "$(head -c $(($1 - ${#head} - ${#tail} - 1)) /dev/zero | tr '\0' v)" "$tail"; }

echo "$("$NGINX" -v 2>&1) ${MUTANT:+(mutant: $MUTANT)}"
start || { echo "FAIL: nginx did not start"; cat "$T/stderr"; exit 1; }
check "$(curl -sS -o /dev/null -w '%{http_code}' "http://127.0.0.1:$PORT/visit-report") $(lines)" "204 0" "a GET says reports are kept, keeps nothing"
check "$(post 127.0.0.1 "$(report user a)") $(lines)" "204 1" "a user's report kept"
check "$(tail -1 "$T/reports/visits.log" | grep -c '"report":"{\\"schema\\":4,\\"from\\":\\"user\\",\\"visit\\":\\"a\\"}')" 1 "its body is the line's report"
check "$(post 127.0.0.1 "$(report automated b)") $(lines)" "204 1" "an automated report answered, not kept"
check "$(post 127.0.0.1 "$(report user c)" https://other.example) $(lines)" "403 1" "another site's POST refused, not kept"
check "$(post 127.0.0.1 "$(padded 16384)") $(lines)" "204 2" "a body of 16 KiB kept"
check "$(post 127.0.0.1 "$(padded 16385)") $(lines)" "413 2" "a body over 16 KiB refused, not kept"
check "$(grep -c visit-report "$T/access.log")" 0 "no report request reaches the address-keeping log"
signal reload
check "$(post 127.0.0.2 "$(report team d)") $(lines)" "204 3" "after a reload, a team's report kept"
mv "$T/reports/visits.log" "$T/reports/visits.log.1"; signal reopen
check "$(post 127.0.0.3 "$(report user e)") $(lines) $(lines visits.log.1)" "204 1 3" "after a rotation, kept in the new file"
stop; rm -f "$T/reports/"*
start
each=$(for i in 1 2 3 4 5 6 7; do post 127.0.0.4 "$(report user "r$i")"; echo; done | tr '\n' ' ')
check "$each" "204 204 204 204 204 204 429 " "one address: 6 at once, the 7th limited"
all=0; for a in 5 6 7 8 9 10; do for i in 1 2 3 4 5 6; do [ "$(post "127.0.0.$a" "$(report user "a$a$i")")" = 204 ] && all=$((all + 1)); done; done
check "$((all + 6))" 31 "the host: 31 at once from any addresses"
check "$(lines)" 31 "each one admitted kept"
check "$(grep -c '\[emerg\]\|\[alert\]' "$T/error.log")" 0 "no emerg or alert in nginx's error log"
exit $fail
