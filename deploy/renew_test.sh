#!/bin/sh
# deploy/renew.sh on a copy of the clone's deploy/ and a stub docker that logs its calls: the pair lands whole with the
# server's modes, every running service but web is restarted, web reloads, and a missing TLS_DIR stops it first.
set -eu
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
T="$(mktemp -d)"
trap 'rm -rf "$T"' EXIT
mkdir -p "$T/clone/deploy" "$T/tls" "$T/live" "$T/bin"
cp "$ROOT/deploy/renew.sh" "$T/clone/deploy/"
printf 'PUBLISH_ADDR=0.0.0.0\nTLS_DIR=%s\n' "$T/tls" > "$T/clone/deploy/.env"
echo NEW-CHAIN > "$T/live/fullchain.pem" && echo NEW-KEY > "$T/live/privkey.pem"
echo OLD > "$T/tls/cert.pem" && echo OLD > "$T/tls/key.pem"
cat > "$T/bin/docker" <<STUB
#!/bin/sh
echo "\$*" | sed 's/^compose -f deploy\/compose.yml -f deploy\/compose.host.yml //' >> "$T/calls"
case "\$*" in *"ps --services"*) printf 'server\nweb\nexact\n' ;; esac
STUB
printf '#!/bin/sh\necho "chown $*" >> %s/calls\n' "$T" > "$T/bin/chown"
chmod +x "$T/bin/docker" "$T/bin/chown"
failed=0
check() { if [ "$1" = "$2" ]; then echo "ok: $3"; else echo "FAIL: $3 (got '$1', want '$2')"; failed=1; fi; }

RENEWED_LINEAGE="$T/live" PATH="$T/bin:$PATH" sh "$T/clone/deploy/renew.sh"
check "$(cat "$T/tls/cert.pem") $(cat "$T/tls/key.pem")" "NEW-CHAIN NEW-KEY" "RENEWED_LINEAGE's pair replaces TLS_DIR's"
check "$(stat -c %a "$T/tls/cert.pem") $(stat -c %a "$T/tls/key.pem")" "644 600" "the chain readable by all, the key by its owner alone"
check "$(ls -A "$T/tls")" "$(printf 'cert.pem\nkey.pem')" "no temporary file left"
check "$(cat "$T/calls")" "$(printf 'chown 10001 %s/tls/.key.pem\nps --services\nrestart server exact\nexec -T web nginx -s reload' "$T")" \
  "the key given to the server's user, then every running server restarted and web reloaded"

rm "$T/calls" && echo OTHER > "$T/live/privkey.pem"
PATH="$T/bin:$PATH" sh "$T/clone/deploy/renew.sh" "$T/live"
check "$(cat "$T/tls/key.pem")" "OTHER" "a directory named by hand is taken as RENEWED_LINEAGE is"

rm "$T/calls" && printf 'PUBLISH_ADDR=0.0.0.0\n' > "$T/clone/deploy/.env"
if PATH="$T/bin:$PATH" sh "$T/clone/deploy/renew.sh" "$T/live" 2>/dev/null; then got=ran; else got=refused; fi
check "$got $(cat "$T/calls" 2>/dev/null || echo none)" "refused none" "no TLS_DIR in deploy/.env: nothing copied, nothing restarted"
[ "$failed" = 0 ] && echo "all tests passed"
exit "$failed"
