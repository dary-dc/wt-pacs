# usage: extract1.sh TAG DIR -> rootfs of the single-platform wt-pacs-server:TAG in DIR, anonymous
set -eu
img=wt-pacs-server; tag=$1; dir=$2; R=https://ghcr.io/v2/dary-dc/$img
tok=$(curl -fsS "https://ghcr.io/token?scope=repository:dary-dc/$img:pull" | python3 -I -c 'import json,sys;print(json.load(sys.stdin)["token"])')
A="Authorization: Bearer $tok"
man=$(curl -fsS -H "$A" -H 'Accept: application/vnd.oci.image.manifest.v1+json, application/vnd.docker.distribution.manifest.v2+json' "$R/manifests/$tag")
mkdir -p "$dir"
for l in $(echo "$man" | python3 -I -c 'import json,sys;[print(x["digest"]) for x in json.load(sys.stdin)["layers"]]'); do
  curl -fsSL -H "$A" "$R/blobs/$l" | tar -xz -C "$dir" --no-same-owner
done
echo "pulled $tag, $(echo "$man" | grep -c '"digest"') digests"
