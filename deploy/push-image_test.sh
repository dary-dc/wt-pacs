#!/bin/sh
# deploy/push-image.sh with a stub docker that refuses the first N pushes and a stub sleep: a refusal that passes is
# pushed through after its pauses, one that lasts ends the step red after four tries, and a first success pauses never.
set -eu
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
T="$(mktemp -d)"
trap 'rm -rf "$T"' EXIT
mkdir "$T/bin"
cat > "$T/bin/docker" <<STUB
#!/bin/sh
echo "\$*" >> "$T/calls"
[ "\$1" = push ] || exit 0
n=\$(grep -c '^push' "$T/calls")
[ "\$n" -gt "\$(cat "$T/refusals")" ] || { echo "unknown blob" >&2; exit 1; }
STUB
printf '#!/bin/sh\necho "sleep $*" >> %s/calls\n' "$T" > "$T/bin/sleep"
chmod +x "$T/bin/docker" "$T/bin/sleep"
failed=0
check() { if [ "$1" = "$2" ]; then echo "ok: $3"; else echo "FAIL: $3 (got '$1', want '$2')"; failed=1; fi; }
push() { : > "$T/calls"; echo "$1" > "$T/refusals"; PATH="$T/bin:$PATH" sh "$ROOT/deploy/push-image.sh" img reg/img:tag > /dev/null 2>&1; }

status=0; push 0 || status=$?
check "$status $(tr '\n' ';' < "$T/calls")" "0 tag img reg/img:tag;push -q reg/img:tag;" "a first success: tagged, pushed once, no pause"

status=0; push 2 || status=$?
check "$status $(tr '\n' ';' < "$T/calls")" \
  "0 tag img reg/img:tag;push -q reg/img:tag;sleep 10;push -q reg/img:tag;sleep 30;push -q reg/img:tag;" \
  "two refusals then a success: pushed after 10 s and 30 s pauses, and the step passes"

status=0; push 9 || status=$?
check "$status $(grep -c '^push' "$T/calls")" "1 4" "a refusal that lasts: four pushes, and the step fails"

exit "$failed"
