#!/bin/bash
# Exits when HOST-LOCK.md on origin/claude/work-ledger says freed (no "held by: <row>" line naming a holder).
cd /home/dardev/Desktop/projects/wt-pacs
while :; do
  git fetch -q origin claude/work-ledger 2>/dev/null
  h=$(git show origin/claude/work-ledger:docs/queue/HOST-LOCK.md | grep -m1 '^held by:')
  echo "$(date -u +%H:%M:%S) $h"
  case "$h" in *"held by: —"*|*"held by: -"*|*"held by: nobody"*|*"held by: none"*|*"held by:") echo FREE; exit 0;; esac
  echo "$h" | grep -qi 'free' && { echo FREE; exit 0; }
  sleep 45
done
