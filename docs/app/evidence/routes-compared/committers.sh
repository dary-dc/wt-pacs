#!/bin/bash
# usage: committers.sh owner/repo
mkdir -p "${CLONES:-/tmp/clones}"; cd "${CLONES:-/tmp/clones}"; n=${1//\//_}
[ -d $n.git ] || timeout 1500 git clone -q --bare --filter=tree:0 --shallow-since=2025-12-24 https://github.com/$1.git $n.git 2>/dev/null
c=$(git -C $n.git log --since=2025-12-24 --format='%ae' 2>/dev/null | wc -l)
a=$(git -C $n.git log --since=2025-12-24 --format='%an|%ae' 2>/dev/null | grep -vi 'bot\b\|\[bot\]\|noreply@github.com|$' | cut -d'|' -f1 | sort -u | wc -l)
last=$(git -C $n.git log -1 --format=%cs 2>/dev/null)
echo "$1 commits=$c authors=$a last=$last"
