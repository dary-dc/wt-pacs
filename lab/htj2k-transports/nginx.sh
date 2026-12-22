#!/usr/bin/env bash
# The nginx deploy/Containerfile's web image ships, run from its own files without a container: the image's
# linux/amd64 layers pulled by the pinned digest from Docker Hub's Google mirror (anonymous, not rate-limited like
# Docker Hub), each blob checked against its digest, unpacked into ROOTFS.
#
#   nginx.sh fetch                            unpack once, print nginx -V
#   PORT=… CERT=… KEY=… SERIES=… RUN=… nginx.sh run    render nginx.conf into RUN, serve SERIES in the foreground
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOTFS="${ROOTFS:-$HERE/.nginx}"
DIGEST=sha256:5616878291a2eed594aee8db4dade5878cf7edcb475e59193904b198d9b830de
REGISTRY="${REGISTRY:-https://mirror.gcr.io/v2/library/nginx}"

nginx() {
  "$ROOTFS/lib/ld-musl-x86_64.so.1" --library-path "$ROOTFS/lib:$ROOTFS/usr/lib" "$ROOTFS/usr/sbin/nginx" "$@"
}

blob() {
  local digest=$1 out=$2
  curl -fsSL -o "$out" "$REGISTRY/blobs/$digest"
  echo "${digest#sha256:}  $out" | sha256sum -c --quiet
}

fetch() {
  [[ -x "$ROOTFS/usr/sbin/nginx" ]] && return
  local tmp accept=application/vnd.oci.image.index.v1+json,application/vnd.oci.image.manifest.v1+json
  tmp=$(mktemp -d)
  curl -fsSL -H "Accept: $accept" -o "$tmp/index" "$REGISTRY/manifests/$DIGEST"
  echo "${DIGEST#sha256:}  $tmp/index" | sha256sum -c --quiet
  local manifest
  manifest=$(jq -r '.manifests[] | select(.platform.os == "linux" and .platform.architecture == "amd64") | .digest' "$tmp/index")
  curl -fsSL -H "Accept: $accept" -o "$tmp/manifest" "$REGISTRY/manifests/$manifest"
  echo "${manifest#sha256:}  $tmp/manifest" | sha256sum -c --quiet
  rm -rf "$ROOTFS.partial" && mkdir -p "$ROOTFS.partial"
  for layer in $(jq -r '.layers[].digest' "$tmp/manifest"); do
    blob "$layer" "$tmp/layer"
    tar -xzf "$tmp/layer" -C "$ROOTFS.partial" --no-same-owner --no-same-permissions --warning=none --exclude='dev/*'
    # An OCI whiteout `.wh.NAME` deletes NAME from the layers below it.
    find "$ROOTFS.partial" -name '.wh.*' -print0 | while IFS= read -r -d '' wh; do
      rm -rf "$(dirname "$wh")/$(basename "$wh" | sed 's/^\.wh\.//')" "$wh"
    done
  done
  rm -rf "$tmp" "$ROOTFS" && mv "$ROOTFS.partial" "$ROOTFS"
}

run() {
  : "${PORT:?}" "${CERT:?}" "${KEY:?}" "${SERIES:?}" "${RUN:?}"
  mkdir -p "$RUN"
  sed -e "s|@PORT@|$PORT|g" -e "s|@CERT@|$CERT|g" -e "s|@KEY@|$KEY|g" -e "s|@SERIES@|$SERIES|g" -e "s|@RUN@|$RUN|g" \
    "$HERE/nginx.conf" >"$RUN/nginx.conf"
  # Workers keep the caller's uid: as root, even a namespace's, nginx drops to `user` and initgroups() is refused there.
  if [[ $(id -u) == 0 ]]; then
    exec unshare --user --map-user=1000 --map-group=1000 "$0" run
  fi
  nginx -t -q -e stderr -p "$RUN" -c "$RUN/nginx.conf"
  exec "$ROOTFS/lib/ld-musl-x86_64.so.1" --library-path "$ROOTFS/lib:$ROOTFS/usr/lib" "$ROOTFS/usr/sbin/nginx" \
    -e stderr -p "$RUN" -c "$RUN/nginx.conf"
}

case "${1:-}" in
  fetch) fetch; nginx -V ;;
  run) run ;;
  *) sed -n '2,6p' "$0" >&2 && exit 2 ;;
esac
