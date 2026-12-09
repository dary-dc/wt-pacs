#!/bin/bash
# usage: replay.sh <script> <listfile>; prints OK/MISS per line, with position/size
cd /home/user/wt-pacs
s=$1
while IFS='|' read h d m; do echo "$h|$d|${m%%:*}"; done < "$2" | xargs -d "\n" -P6 -I{} bash -c '
IFS="|" read h d m <<< "{}"; r=${m%%:*}
out=$(python3 -I '"$s"' "$h^" "$d" 2>/dev/null); rc=$?
n=$(printf "%s\n" "$out" | grep -c " $r |"); pos=$(printf "%s\n" "$out" | grep -n " $r |" | head -1 | cut -d: -f1); size=$(printf "%s\n" "$out" | grep -c "|")
st=$(printf "%s\n" "$out" | grep " $r |" | head -1 | awk "{print \$2}")
if [ "$n" -gt 0 ]; then echo "OK $d $r $st cand#$pos/$size rc=$rc"; else echo "MISS $d $r rc=$rc size=$size"; fi'
