#!/usr/bin/env bash
# The client's namespace behind a veth pair, the fixture, and what the run stands on, printed as `env` lines.
# docs/transport/evidence/rootless-publish.md §Fixtures.
set -euo pipefail
studies=$1 series=$2 frames=$3 bytes=$4
sudo ip netns add client
sudo ip link add vh type veth peer name vc
sudo ip link set vc netns client
sudo ip addr add 10.9.0.1/24 dev vh
sudo ip link set vh up
sudo ip netns exec client ip addr add 10.9.0.2/24 dev vc
sudo ip netns exec client ip link set vc up
sudo ip netns exec client ip link set lo up
OUT_ROOT=$studies NAME=$series BYTES=$bytes FRAMES=$frames "$(dirname "$0")/../scripts/gen_live_cell_fixture.sh" >&2
mv "$studies/$series/$series.sbnd" "$studies/"
echo "env kernel $(uname -r)"
echo "env podman $(podman --version)"
echo "env pasta $(pasta --version 2>&1 | head -1)"
echo "env cpus $(nproc) $(grep -m1 'model name' /proc/cpuinfo | cut -d: -f2)"
