#!/bin/bash
# PHONE-ROUND-2-READY-FIX's cloud checks of round-2.md's changed lines: the holder (real systemd-inhibit, then stand-ins), m1, m2.
S=$1; REPO=$2
hold() { GSI=(); command -v gnome-session-inhibit >/dev/null && GSI=(gnome-session-inhibit --inhibit suspend:idle --reason "phone round 2")
systemd-inhibit --list --no-pager | grep -q wt-pacs-round2 || setsid -f "${GSI[@]}" systemd-inhibit --what=sleep:idle:handle-lid-switch \
  --who=wt-pacs-round2 --why="phone round 2" sleep 5h < /dev/null > target/round2/awake.log 2>&1; }
echo "== the holder, this container's systemd-inhibit ($(systemd-inhibit --version | head -1)), gnome-session-inhibit: $(command -v gnome-session-inhibit || echo absent)"
rm -rf $S/c1 && mkdir -p $S/c1/target/round2 && cd $S/c1
hold; sleep 2; echo "check:"; systemd-inhibit --list --no-pager | grep wt-pacs-round2; gnome-session-inhibit --list 2>/dev/null | grep 'phone round 2'
echo "awake.log: $(cat target/round2/awake.log)"; echo "holders: $(pgrep -fc '^sleep 5h')"
echo "== the holder, stand-ins on PATH ($S/stubs)"
export PATH=$S/stubs:$PATH
hold; sleep 1; hold; sleep 1; hold; sleep 1
echo "after three runs, sleep 5h processes: $(pgrep -fc '^sleep 5h')"; gnome-session-inhibit --list | grep 'phone round 2'
pkill -f -- '--who=wt-pacs-round2'; sleep 1; echo "after step 6's stop, processes left: $(pgrep -fc 'sleep 5h|inhibit --')"
hold; sleep 1; echo "§If it stops, gone then taken again: sleep 5h processes: $(pgrep -fc '^sleep 5h')"; pkill -f -- '--who=wt-pacs-round2'; sleep 1
echo "== m1: a beacon with an earlier attempt's software row"
rm -rf $S/c2 && mkdir -p $S/c2/target/round2d && cd $S/c2
printf '%s\n' '{"kind":"memory","renderer":"software","step":0}' '{"kind":"verdict","ok":true}' > target/round2d/beacon.jsonl
N=$(cat target/round2d/beacon.jsonl 2>/dev/null | wc -l)
( sleep 3; python3 -c 'import json; print(json.dumps({"kind": "memory", "renderer": "gpu", "step": 0}, separators=(",", ":")))' >> target/round2d/beacon.jsonl ) &
until tail -n +$((N + 1)) target/round2d/beacon.jsonl 2>/dev/null | grep -q '"renderer"'; do sleep 1; done
tail -n +$((N + 1)) target/round2d/beacon.jsonl | grep -m1 -o '"renderer":"[a-z]*"'
echo "== m2: a scratch clone of claude/phone-run-2"
rm -rf $S/c3 && git clone -q --branch claude/phone-run-2 "$REPO" $S/c3 && cd $S/c3 && git config user.name t && git config user.email t@t
step5() { PHONE_CODE=$(python3 -c 'import json; print(json.load(open("target/round2/plan.json"))["commit"])')
git diff --quiet "$PHONE_CODE" HEAD -- . ':!docs' || git checkout -q --detach "$PHONE_CODE"
git log -1 --format='RUN_CODE %H' -- . ':!docs'; echo "on: $(git rev-parse --abbrev-ref HEAD) $(git rev-parse --short HEAD)"; }
mkdir -p target/round2 && echo "{\"commit\": \"$(git rev-parse HEAD)\"}" > target/round2/plan.json; echo "the phone's plan at $(git rev-parse --short HEAD)"
mkdir -p docs/phone-rows/raw/x && echo row > docs/phone-rows/raw/x/r && git add docs && git commit -qm rows; echo "-- a docs commit came:"; step5
echo "// x" >> lab/devices/round_read.py && git commit -qam code; echo "-- a code commit came:"; step5
git checkout -q claude/phone-run-2; echo "-- step 6's first line: on $(git rev-parse --abbrev-ref HEAD)"
