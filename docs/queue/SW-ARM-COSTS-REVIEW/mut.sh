#!/usr/bin/env bash
# usage: mut.sh FILE OLD NEW LABEL ; applies a literal replacement, runs both reader tests, restores
f=$1; old=$2; new=$3; label=$4
cp "$f" /tmp/claude-0/mut.bak
python3 - "$f" "$old" "$new" <<'P'
import sys; f,o,n=sys.argv[1:]; s=open(f).read(); assert s.count(o)==1,(o,s.count(o)); open(f,'w').write(s.replace(o,n))
P
if python3 lab/devices/hwclip_test.py >/dev/null 2>&1 && python3 lab/element/phone_play_test.py >/dev/null 2>&1; then echo "SURVIVED: $label"; else echo "killed: $label"; fi
cp /tmp/claude-0/mut.bak "$f"
