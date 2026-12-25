# speaks only on trouble or at the end: a3_watch.sh SERIES
S=/home/dardev/phone-sitting-2026-12-25; C=$S/a3/phone/cost-$1; L=$S/out/a3-second-$1.log; R=$S/out/a3-relay-$1.txt; n=0; quiet=$(date +%s); told=
while :; do
  c=$(ls $C/[0-9]*-*/visit.json 2>/dev/null | wc -l); [ $c -gt $n ] && { n=$c; quiet=$(date +%s); }
  bad=$({ python3 -I $S/a3_seen.py $C | grep -E "UNREADABLE|timeout|error|keys|'inexact': [1-9]|'unchecked': [1-9]"; grep 'NO RELAY' $R; } 2>/dev/null)
  [ -n "$bad" ] && [ "$bad" != "$told" ] && { echo "TROUBLE: $bad"; told=$bad; }
  grep -q '^run exit=' $L 2>/dev/null && { echo "$1: $n visits, $(grep '^run exit=' $L)"; exit; }
  [ $(( $(date +%s)-quiet )) -gt 480 ] && { echo "SILENT 8 min after $n visits"; quiet=$(date +%s); }
  sleep 5; done
