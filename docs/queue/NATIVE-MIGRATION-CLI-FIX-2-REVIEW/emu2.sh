#!/usr/bin/env bash
# From lab/: the fix's emulated mutants, B2 undone on the shaped no-switch run, and W2/W4/W5 named.
set -u
S=/tmp/claude-0/-home-user-wt-pacs/b21d7986-a68b-5b1a-9d14-4e24b42e6e11/scratchpad
Q=/tmp/wt-ledger/docs/queue
python3 $Q/NATIVE-MIGRATION-CLI-FIX-2/cellmut.py
cp $Q/NATIVE-MIGRATION-CLI-FIX-REVIEW/noswitch.sh switch-client/noswitch.sh
f=switch-client/src/run.rs; cp $f $S/run.rs.orig
sed -i 's/Net::Read { at } => self.quiet_since = self.quiet_since.max(at),/Net::Read { .. } => {}/' $f
grep -c 'Net::Read { .. } => {}' $f
cargo build -q -p switch-client 2>/dev/null
timeout 300 switch-client/noswitch.sh $S/ns-Y1 --mode migrate --trigger stall --ask pace --pace-ms 937 --frames 0-5 >/dev/null 2>&1
echo "Y1 (B2 undone) on the shaped no-switch pace-937 run: $(awk -F'\t' '$2=="change"{c++} $2=="move"{m++} $2=="end"{e=$5} END{print "change rows="c+0", moves="m+0", "e}' $S/ns-Y1/rows.tsv)"
cp $S/run.rs.orig $f; rm switch-client/noswitch.sh
cargo build -q -p switch-client 2>/dev/null
python3 $Q/NATIVE-MIGRATION-CLI-FIX-2-REVIEW/mut3.py "W2 a change does not restart the silence" "W4 an ask after an idle spell keeps the old quiet" "W5 the silence fires with nothing owed"
git -C .. status --short
