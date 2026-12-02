#!/usr/bin/env bash
# The two mutants the PR names, each against an_ask_finishes_ahead_of_the_fill_queued_before_it; the tree restored after.
set -u
cd /home/user/review
f=server/src/transport/link.rs
orig='let priority = if ask { take_ask_priority(\&mut self.asks) } else { take_priority(\&mut self.fills) };'
for m in fill-rank swapped none; do
  git checkout -q -- "$f"
  case $m in
    fill-rank) sed -i "s/$orig/let priority = { let _ = ask; take_priority(\&mut self.fills) };/" "$f" ;;
    swapped) sed -i "s/$orig/let priority = if ask { take_priority(\&mut self.fills) } else { take_ask_priority(\&mut self.asks) };/" "$f" ;;
  esac
  echo "== mutant $m: $(git diff --stat -- "$f" | tail -1)"
  for i in 1 2 3; do
    cargo test -q -p series-server --lib an_ask_finishes_ahead 2>&1 | grep -E 'test result|panicked' | head -2
  done
done
git checkout -q -- "$f"
