#!/usr/bin/env bash
# host-arm.sh found | A LABEL | B LABEL | save LABEL | back LABEL | sampler start|stop, as root on the lab host: the
# sitting's server arm; `save` keeps a block's path rows before the next switch.
# docs/queue/PHONE-ROUND-SITTING-RANKED.md. Prints no host value: arms, images, banners, health.
set -euo pipefail
D=/tmp/sitting-ranked
mkdir -p "$D"
declare -A SHA=([A]=54d92c0b6b50f246204643e6e2d9d39dcf057b4d [B]=62a084283c67d94e310692a31b3b7728e62e8c3c)
set -a; . /etc/wt-pacs-lab/env; set +a
C=wt-pacs-server-1

compose() {  # compose files, comma separated, then compose's own arguments
  local files=$1; shift
  sudo -u labrun LAB_NAME="$LAB_NAME" bash -c 'cd "$1"; shift; IFS=, read -ra f <<<"$1"; shift; args=(); for x in "${f[@]}"; do args+=(-f "$x"); done; docker compose -p wt-pacs "${args[@]}" "$@"' _ "$LAB_SRC/deploy" "$files" "$@"
}
save_path() {  # the outgoing server's path rows, before its container goes
  docker cp "$C:/tmp/path.jsonl" "$D/path-$1.jsonl" 2>/dev/null && echo "path rows: $(wc -l <"$D/path-$1.jsonl") for $1" || echo "path rows: none for $1"
}
state() {
  echo "image $(docker inspect -f '{{.Image}}' "$C" | cut -c8-19) health $(docker inspect -f '{{.State.Health.Status}}' "$C")"
  echo "banner $(docker logs "$C" 2>&1 | grep -m1 '^transport=' || echo none)"
}

case ${1:-} in
  found)
    docker inspect -f '{{index .Config.Labels "com.docker.compose.project.config_files"}}' "$C" >"$D/found-files"
    docker inspect -f '{{.Image}}' "$C" >"$D/found-image"
    docker inspect -f '{{json .Config.Cmd}}' "$C" >"$D/found-cmd"
    echo "found: $(tr ',' '\n' <"$D/found-files" | xargs -n1 basename | tr '\n' ' ')"; state ;;
  A|B)
    arm=$1 label=${2:?label}
    while [[ -f $D/hold ]]; do sleep 5; done  # the sitting paused between blocks, to cool the phone
    image=ghcr.io/dary-dc/wt-pacs-server:${SHA[$arm]}-stats
    docker pull -q "$image" >/dev/null
    cat >"$D/arm-$arm.yml" <<YML
services:
  server:
    image: $image
    command: ["--bind", "\${PUBLISH_ADDR}", "--websocket", "--allow-origin", "https://$LAB_NAME", "--allow-origin", "http://127.0.0.1:8765", "--allow-origin", "http://127.0.0.1:8766", "--allow-origin", "http://127.0.0.1:8767"]
YML
    chmod 644 "$D/arm-$arm.yml"
    compose "$LAB_SRC/deploy/compose.yml,$LAB_SRC/deploy/compose.host.yml,$LAB_SRC/lab/host/compose.stats.yml,$D/arm-$arm.yml" \
      up -d --wait --no-deps --force-recreate server >/dev/null 2>&1
    echo "arm $arm (${SHA[$arm]:0:9}-stats) up for $label at $(date -u +%T)"; state ;;
  save) save_path "${2:?label}" ;;
  back)
    save_path "${2:?label}"
    compose "$(cat "$D/found-files")" up -d --wait --no-deps --force-recreate server >/dev/null 2>&1
    same_image=$([[ $(docker inspect -f '{{.Image}}' "$C") == $(cat "$D/found-image") ]] && echo yes || echo NO)
    same_cmd=$([[ $(docker inspect -f '{{json .Config.Cmd}}' "$C") == $(cat "$D/found-cmd") ]] && echo yes || echo NO)
    echo "back as found: image $same_image, command $same_cmd"; state ;;
  sampler)
    case ${2:-} in
      start)
        dev=$(ip -o route show default | awk '{ for (i = 1; i < NF; i++) if ($i == "dev") { print $(i + 1); exit } }')
        nohup bash -c "while :; do echo \"\$(date +%s%3N) \$(cat /sys/class/net/$dev/statistics/tx_bytes)\"; sleep 1; done" >>"$D/tx.log" 2>/dev/null &
        echo $! >"$D/sampler.pid"; echo "sampler on" ;;
      stop) kill "$(cat "$D/sampler.pid")" && echo "sampler off, $(wc -l <"$D/tx.log") samples" ;;
    esac ;;
  *) echo "host-arm.sh found | A LABEL | B LABEL | save LABEL | back LABEL | sampler start|stop" >&2; exit 2 ;;
esac
