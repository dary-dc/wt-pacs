#!/usr/bin/env sh
# Claim: in both sets, every module path, relative or under /client/ (and /lab/ for dev), a file of the web image names is
# a file of the image; the two transports' builds are not among them (web-files.sh), so they are the exceptions.
# Claim: dev carries prod's client/ byte for byte and adds only lab/ files, each let through both ignore files;
# an unknown set or view candidate is refused.
set -eu
cd "$(dirname "$0")/.."
web="$(mktemp -d)"
trap 'rm -rf "$web"' EXIT
fail=0
for set in product dev; do
  WEB_SET=$set deploy/web-files.sh "$web/$set" >/dev/null
  roots=client; if [ "$set" = dev ]; then roots="client|lab"; fi
  missing=$(cd "$web/$set" && find . -name '*.js' -o -name '*.html' | while read -r f; do
    grep -oE "[\"'\`](\.{1,2}|/($roots))/[A-Za-z0-9_./-]+\.(js|mjs|wasm)[\"'\`]" "$f" | tr -d "\"'\`" | sort -u | while read -r r; do
      case "$r" in /*) t="$PWD$r" ;; *) t=$(realpath -m "$(dirname "$f")/$r") ;; esac
      case "$t" in */client/transport/wasm/pkg/*|*/client/transport/ts/dist/*) continue ;; esac
      [ -e "$t" ] || echo "$f names $r"
    done
  done)
  [ -z "$missing" ] || { echo "the $set web image misses a file its pages load (deploy/web-files.sh):"; echo "$missing"; fail=1; }
done
diff -r "$web/product/client" "$web/dev/client" >/dev/null || { echo "dev's client/ differs from prod's"; fail=1; }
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
echo "every module the prod and dev web images' files name is in them; dev adds only lab/"
