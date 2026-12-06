cd /home/user/er
S=/tmp/claude-0/-home-user-wt-pacs/f45c2288-27e0-5cdb-86b6-414b6d318c04/scratchpad
LOSS="--rate-kbit 18000 --delay-ms 23 --queue-ms 20 --loss 1"
restore() { cp $S/one-session.orig.ts lab/exact-race/one-session.ts; cp $S/main.orig.rs lab/exact-race/src/main.rs; }
load() { local n=$1; shift; rm -f $S/$n.jsonl $S/$n.relay.log
  timeout 1500 node lab/exact-levers/run.mjs /home/user/er-out dbts_b1-q8-g1 --arms Cpause --rounds 1 --out $S/$n.jsonl --relay-log $S/$n.relay.log "$@" > $S/$n.log 2>&1
  echo "$n EXIT $? rows $(wc -l < $S/$n.jsonl 2>/dev/null || echo 0)"; }
restore; lab/exact-race/build.sh >/dev/null 2>&1
load base-rest40 --rest 40000
load mutA-loss2 --link "$LOSS"
restore; cp $S/mutC.rs lab/exact-race/src/main.rs; lab/exact-race/build.sh >/dev/null 2>&1 || echo buildC
load mutC-rest40 --rest 40000
restore; cp $S/mutAB.ts lab/exact-race/one-session.ts; lab/exact-race/build.sh >/dev/null 2>&1 || echo buildAB
load mutAB-loss --link "$LOSS"
restore; lab/exact-race/build.sh >/dev/null 2>&1; git status --short lab; echo ALL-DONE
