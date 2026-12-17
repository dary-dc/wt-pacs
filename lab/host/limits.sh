#!/usr/bin/env bash
# Reads, changes nothing: each wt-pacs container's CPU quota and memory limit, and each server's running command line,
# which names any admission flag that overrides the build's defaults (server/src/transport/admission.rs).
set -uo pipefail
ids=$(docker ps -q --filter label=com.docker.compose.project=wt-pacs)
[[ -n "$ids" ]] || { echo "no wt-pacs container"; exit 1; }
# shellcheck disable=SC2086
docker inspect -f '{{.Name}} nano_cpus={{.HostConfig.NanoCpus}} cpu_quota={{.HostConfig.CpuQuota}} memory={{.HostConfig.Memory}}' $ids
for id in $ids; do
  name=$(docker inspect -f '{{.Name}}' "$id")
  docker top "$id" -o pid,args | sed -n "s|^\(.*series-server.*\)|$name \1|p"
done
