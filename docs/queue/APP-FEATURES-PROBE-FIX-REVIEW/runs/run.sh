#!/usr/bin/env bash
# run.sh TAG : one desktop round of the features probe against the tree in $S/wt
set -u
S=$SCRATCH
F=$S/wt/lab/devices/features-probe; O=$S/out-$1
rm -rf $O; mkdir -p $O; cd $S/wt
$F/certs.sh $O/certs && $F/page.sh $O/page && : > $O/rows.jsonl
python3 -I $F/serve.py $O/page $O/certs/leaf.pem $O/certs/leaf.key 8443 $O/rows.jsonl > $O/serve.log 2>&1 & p1=$!
$S/venv/bin/python $F/wt_server.py $O/certs/leaf.pem $O/certs/leaf.key 8444 > $O/wt.log 2>&1 & p2=$!
sleep 2
ROUNDS=1 SETTLE_S=3 timeout 600 $F/desktop.sh $SCRATCH/chrome.sh $O "${HASH_OVERRIDE:-$(cat $O/certs/hash.txt)}"
kill $p1 $p2
python3 -I $F/verdict.py $O/rows.jsonl | grep -i "n12\|n6\|isolated"
