#!/usr/bin/env bash
# Runs a command in the wt-demo-series image (the laptop has no node, cmake, meson, nasm or ffmpeg): the round's folder at the
# same path, the host's network (adb's server on 5037, the collectors' ports), adb copied from platform-tools.
# CPUS caps the job's CPU (default 2). Usage: in.sh DIR 'commands'
R=$HOME/phone-round-2026-12
dir=$1; shift
exec nice -n 19 ionice -c 3 podman run --rm -i $([ -t 0 ] && echo -t) --userns=keep-id --network host --cpus="${CPUS:-2}" \
  -v "$R:$R:z" -w "$dir" -e HOME="$R/home" -e CARGO_HOME="$R/home/cargo" -e ANDROID_SERIAL \
  -e PATH="$R/bin:/usr/local/cargo/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin" \
  localhost/wt-demo-series bash -c ". $R/env; $*"
