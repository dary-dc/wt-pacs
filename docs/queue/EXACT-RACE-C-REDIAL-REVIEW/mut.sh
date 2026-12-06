cd /home/user/er
S=/tmp/claude-0/-home-user-wt-pacs/f45c2288-27e0-5cdb-86b6-414b6d318c04/scratchpad
LOSS="--rate-kbit 18000 --delay-ms 23 --queue-ms 20 --loss 1"
restore() { cp $S/one-session.orig.ts lab/exact-race/one-session.ts; cp $S/main.orig.rs lab/exact-race/src/main.rs; }
load() { # name, extra args...
  local n=$1; shift
  timeout 1200 node lab/exact-levers/run.mjs /home/user/er-out dbts_b1-q8-g1 --arms Cpause --rounds 1 --out $S/$n.jsonl "$@" > $S/$n.log 2>&1
  echo "$n EXIT $? rows $(wc -l < $S/$n.jsonl 2>/dev/null || echo 0)"
}
restore; lab/exact-race/build.sh >/dev/null 2>&1
load base-loss --link "$LOSS"
for m in A B C; do
  restore
  if [ $m = C ]; then cp $S/mutC.rs lab/exact-race/src/main.rs; else cp $S/mut$m.ts lab/exact-race/one-session.ts; fi
  lab/exact-race/build.sh >/dev/null 2>&1 || echo "build $m failed"
  load mut$m-loop --freeze 4000
  load mut$m-loss --link "$LOSS"
done
restore; lab/exact-race/build.sh >/dev/null 2>&1; git status --short lab
echo ALL-DONE
