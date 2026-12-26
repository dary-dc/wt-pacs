#!/bin/sh
# Names main's commit's images: the release commit with main's tree lends its images, nothing is rebuilt
# (docs/deploy/evidence/main-by-pr.md §6). Usage: name-main-images.sh <main commit> <release ref>.
set -eu
main=$(git rev-parse "$1^{commit}")
release=$2
registry=${REGISTRY:-ghcr.io/dary-dc}
names="wt-pacs-server: wt-pacs-server:-dev wt-pacs-server:-stats wt-pacs-web: wt-pacs-web:-dev"
ref() { echo "$registry/${2%%:*}:$1${2#*:}"; }

missing() {
  for name in $names; do
    docker buildx imagetools inspect "$(ref "$1" "$name")" > /dev/null 2>&1 || ref "$1" "$name"
  done
}

tree=$(git rev-parse "$main^{tree}")
for commit in $(git log --format='%H %T' "$release" | awk -v tree="$tree" '$2 == tree { print $1 }'); do
  absent=$(missing "$commit")
  if [ -z "$absent" ]; then
    for name in $names; do
      docker buildx imagetools create -t "$(ref "$main" "$name")" "$(ref "$commit" "$name")"
    done
    echo "$main named with the images of $commit"
    exit 0
  fi
  echo "$commit has $main's tree but lacks:" $absent >&2
done
echo "no commit of $release with $main's tree has its images: nothing named; merge main into the release first" >&2
exit 1
