#!/bin/bash
cd "$(git rev-parse --show-toplevel)"
for arm in $(python3 -I -c "import random; print(*random.Random(20261227).sample(['fix'] * 4 + ['parent'] * 4, 8))"); do
  dir=.; [[ $arm == parent ]] && dir=$PARENT_TREE
  echo "== $arm"
  (cd $dir && NODE_PATH=$(npm root -g) node client/paint/check.mjs bench --rounds 10 2>&1 | grep -v "^page")
done
