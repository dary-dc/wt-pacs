#!/usr/bin/env bash
# cell.sh CELL ORDER: a cell's four blocks, ORDER its arms (BAAB, ABBA): each the host's server switched (a fresh container),
# the block run, its path rows kept, the phone's mobile bytes so far printed, the rows pushed. HOST and LAB from the environment.
set -uo pipefail
cell=${1:?J, D, T or s} order=${2:?BAAB or ABBA}
ledger=/home/dardev/Desktop/projects/wt-pacs
tools=$ledger/docs/phone-rows/raw/2026-12-11/sitting-ranked/tools
bytes=/home/dardev/phone-round-2026-12/rows/ranked/phone-bytes.log
start=$(head -1 "$bytes" | cut -d' ' -f2)
for k in 1 2 3 4; do
  arm=${order:k-1:1} label=$cell$k-$arm
  ssh -o BatchMode=yes "${LAB:?LAB, the host SSH address}" "sudo /tmp/sitting-ranked/host-arm.sh $arm $label" | sed -E 's/[0-9]+(\.[0-9]+){3}/<ip>/g'
  if [[ $cell == s ]]; then "$tools/block.sh" survival "$label" "$arm"; else "$tools/block.sh" mobile "$label" "$arm" "$cell"; fi
  ssh -o BatchMode=yes "$LAB" "sudo /tmp/sitting-ranked/host-arm.sh save $label >/dev/null; sudo cat /tmp/sitting-ranked/path-$label.jsonl" \
    >"$ledger/docs/phone-rows/raw/2026-12-11/sitting-ranked/$label/path.jsonl"
  now=$(tail -1 "$bytes" | cut -d' ' -f2)
  echo "$(date -u +%T) DATA after $label: $(( (now - start) / 1000000 )) MB on the phone mobile counter since this cell began"
  (cd "$ledger" && git add "docs/phone-rows/raw/2026-12-11/sitting-ranked/$label" && git commit -qm "PHONE-ROUND-SITTING-RANKED: block $label" &&
    git pull --rebase -q && git push -q origin claude/work-ledger && echo "$(date -u +%T) pushed $label") || echo "$(date -u +%T) PUSH FAILED $label"
done
echo "$(date -u +%T) CELL $cell DONE"
