#!/bin/sh
# Tags a built image as <ref> and pushes it, again after a pause when the registry refuses: deploy/README.md §Dev and prod images.
set -eu
docker tag "$1" "$2"
for pause in 10 30 60; do
  docker push -q "$2" && exit 0
  echo "push of $2 refused; again in ${pause}s"
  sleep "$pause"
done
docker push -q "$2"
