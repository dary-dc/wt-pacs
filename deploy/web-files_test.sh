#!/usr/bin/env sh
# Claim: in both sets, every module path, relative or under /client/ (and /lab/ for dev), a file of the web image names is
# a file of the image; the two transports' builds are not among them (web-files.sh), so they are the exceptions.
# Claim: prod carries no lab/ and no client/view-element/ (its pages refuse `?play=element` by name); dev, carrying the element
# view as image.yml builds it, carries prod's client/ byte for byte bar client/view-element/ and adds exactly head.js's seven
# lab/ modules, each let through both ignore files;
# an unknown set or view candidate is refused.
set -eu
cd "$(dirname "$0")/.."
web="$(mktemp -d)"
trap 'rm -rf "$web"' EXIT
fail=0
for set in product dev; do
  views=view; roots=client; if [ "$set" = dev ]; then views="view view-element"; roots="client|lab"; fi
  WEB_SET=$set VIEWS=$views deploy/web-files.sh "$web/$set" >/dev/null
  missing=$(cd "$web/$set" && find . -name '*.js' -o -name '*.html' | while read -r f; do
    grep -oE "[\"'\`](\.{1,2}|/($roots))/[A-Za-z0-9_./-]+\.(js|mjs|wasm)[\"'\`]" "$f" | tr -d "\"'\`" | sort -u | while read -r r; do
      case "$r" in /*) t="$PWD$r" ;; *) t=$(realpath -m "$(dirname "$f")/$r") ;; esac
      case "$t" in */client/transport/wasm/pkg/*|*/client/transport/ts/dist/*) continue ;; esac
      case "$set $t" in "product "*/client/view-element/*) continue ;; esac
      [ -e "$t" ] || echo "$f names $r"
    done
  done)
  [ -z "$missing" ] || { echo "the $set web image misses a file its pages load (deploy/web-files.sh):"; echo "$missing"; fail=1; }
done
[ ! -e "$web/product/lab" ] || { echo "prod carries lab/: $(cd "$web/product" && find lab -type f)"; fail=1; }
dev_lab=$(cd "$web/dev" && find lab -type f | LC_ALL=C sort | tr '\n' ' ')
want="lab/frame-clock/busy.js lab/frame-clock/phase.js lab/viewer/check-page.js lab/viewer/check-view.js lab/viewer/hooks.js lab/viewer/levers.js lab/viewer/trace.js "
[ "$dev_lab" = "$want" ] || { echo "dev's lab/ is not head.js's seven: $dev_lab"; fail=1; }
diff -r -x view-element "$web/product/client" "$web/dev/client" >/dev/null || { echo "dev's client/ differs from prod's"; fail=1; }
[ ! -e "$web/product/client/view-element" ] || { echo "prod carries the element view"; fail=1; }
[ -f "$web/dev/client/view-element/element.js" ] || { echo "dev lacks the element view"; fail=1; }
extra=$(cd "$web/dev" && find . -mindepth 1 -maxdepth 1 ! -name client ! -name lab)
[ -z "$extra" ] || { echo "dev carries more than client/ and lab/: $extra"; fail=1; }
for f in $(cd "$web/dev" && find lab -type f); do
  for ignore in .containerignore deploy/Containerfile.dockerignore; do
    grep -qxF "!$f" "$ignore" || { echo "$ignore does not let $f into the build"; fail=1; }
  done
done
for bad in "WEB_SET=lab" "VIEWS=element" "VIEWS="; do
  if env "$bad" deploy/web-files.sh "$web/bad" >/dev/null 2>&1; then echo "web-files.sh took $bad"; fail=1; fi
done
[ "$fail" -eq 0 ] || exit 1
echo "every module the prod and dev web images' files name is in them; prod carries no lab/ and no element view, dev exactly the seven and the element view"
