#!/bin/bash
# usage: one.sh <script> <hash|date|subject>; prints OK/MISS, the row's listed state, rc, and the list's hash
IFS='|' read h d s <<<"$2"; r=${s%%:*}
o=$(cd /home/user/wl && TZ=UTC python3 -I $(dirname "$0")/$1.py "$h^" "$d" 2>&1); rc=$?
sum=$(md5sum <<<"$o" | cut -c1-8); n=$(grep -c ' | not before' <<<"$o")
if grep -q " $r |" <<<"$o"; then st=$(grep " $r |" <<<"$o" | head -1 | awk '{print $2}'); echo "OK $d $r $st rc=$rc n=$n list=$sum"; else echo "MISS $d $r rc=$rc n=$n list=$sum"; fi
