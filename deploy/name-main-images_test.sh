#!/bin/sh
# deploy/name-main-images.sh on a scratch repository with a stub docker whose registry is a file of refs: a merge whose
# tree is a release commit's gets that commit's five images under its own name; a main with a change of its own, and a
# release commit short of one image, are refused with nothing named; among commits with the tree, the one whose images
# exist lends them.
set -eu
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
T="$(mktemp -d)"
trap 'rm -rf "$T"' EXIT
mkdir "$T/bin" "$T/repo"
cat > "$T/bin/docker" <<STUB
#!/bin/sh
echo "\$*" >> "$T/calls"
case "\$3" in
  inspect) grep -qxF "\$4" "$T/registry" ;;
  create) echo "\$5" >> "$T/registry"; echo "\$5 <- \$6" >> "$T/named" ;;
esac
STUB
chmod +x "$T/bin/docker"
failed=0
check() { if [ "$1" = "$2" ]; then echo "ok: $3"; else echo "FAIL: $3 (got '$1', want '$2')"; failed=1; fi; }
g() { git -C "$T/repo" -c user.name=t -c user.email=t@t -c commit.gpgsign=false "$@"; }
commit() { echo "$1" > "$T/repo/a"; g add a; g commit -qm "$1"; g rev-parse HEAD; }
publish() { for n in wt-pacs-server:$1 wt-pacs-server:$1-dev wt-pacs-server:$1-stats wt-pacs-web:$1 wt-pacs-web:$1-dev; do
  echo "reg/$n" >> "$T/registry"; done; }
name() {
  : > "$T/calls"; : > "$T/named"
  status=0
  (cd "$T/repo" && PATH="$T/bin:$PATH" REGISTRY=reg sh "$ROOT/deploy/name-main-images.sh" "$1" release) > "$T/out" 2>&1 || status=$?
}

g init -q -b main
commit v1 > /dev/null
g checkout -q -b release
r1=$(commit v2); publish "$r1"
g checkout -q main
g merge -q --no-ff -m release release; m1=$(g rev-parse HEAD)

: > "$T/registry"; publish "$r1"
name "$m1"
check "$status $(grep -c ' <- ' "$T/named")" "0 5" "equal trees: five names made"
check "$(sort "$T/named" | tr '\n' ';')" \
  "reg/wt-pacs-server:$m1 <- reg/wt-pacs-server:$r1;reg/wt-pacs-server:$m1-dev <- reg/wt-pacs-server:$r1-dev;reg/wt-pacs-server:$m1-stats <- reg/wt-pacs-server:$r1-stats;reg/wt-pacs-web:$m1 <- reg/wt-pacs-web:$r1;reg/wt-pacs-web:$m1-dev <- reg/wt-pacs-web:$r1-dev;" \
  "each of main's names points at the release commit's image of the same kind"

m2=$(commit "main's own")
name "$m2"
check "$status $(wc -l < "$T/named" | tr -d ' ')" "1 0" "main with a change of its own: refused, nothing named"
check "$(grep -c 'no commit of release' "$T/out")" "1" "the refusal says no release commit has main's tree"

g checkout -q release
g merge -q main; r2=$(commit v3)
g checkout -q main; g merge -q --no-ff -m release release; m3=$(g rev-parse HEAD)
: > "$T/registry"; publish "$r2"; grep -vxF "reg/wt-pacs-web:$r2-dev" "$T/registry" > "$T/kept"; mv "$T/kept" "$T/registry"
name "$m3"
check "$status $(wc -l < "$T/named" | tr -d ' ')" "1 0" "a release commit short of one image: refused, nothing named"
check "$(grep -c "lacks: reg/wt-pacs-web:$r2-dev\$" "$T/out")" "1" "the refusal names the missing image"

g checkout -q release; r3=$(g -c core.hooksPath=/dev/null commit -q --allow-empty -m empty && g rev-parse HEAD)
g checkout -q main; g merge -q --no-ff -m release release; m4=$(g rev-parse HEAD)
: > "$T/registry"; publish "$r2"
name "$m4"
check "$status $(grep -c "<- reg/wt-pacs-web:$r2\$" "$T/named") $(grep -c "$r3" "$T/named")" "0 1 0" \
  "two release commits with the tree, the newer without images: the older lends them"

exit "$failed"
