# A4's rerun: six loads, one bench.sh call each, started at equal temperature: a4r.sh [MAX in tenths, 350]
. /home/dardev/phone-sitting-2026-12-25/env.sh; export CHROME=com.chrome.beta ANDROID_SERIAL=$SERIAL; [ "$(which adb)" = $S/bin/adb ] || { echo "the wrapper is not in front"; exit 1; }
MAX=${1:-350}; ARMS=(chrome webview webview chrome chrome webview); B=$S/tree/phone/bench-rerun-$MAX; mkdir -p $B; cd $S/tree
temp(){ $ADB shell dumpsys battery | tr -d '\r' | awk '/^  temperature:/{print $2}'; }
valid(){ python3 -I -c 'import json,sys
r=json.load(open(sys.argv[1])); b=r["bench"]; sys.exit(0 if len(b["rows"])==34 and not b.get("failure") else 1)' $1 2>/dev/null; }
for k in 1 2 3 4 5 6; do arm=${ARMS[$((k-1))]}; d=$B/$k; mkdir -p $d
  # a pair's second load (2, 4, 6) starts within 0.5 C of its first
  hi=$MAX; lo=0; if (( k % 2 == 0 )); then lo=$((first-5)); hi=$((first+5)); (( hi > MAX )) && hi=$MAX; fi
  $ADB shell input keyevent KEYCODE_HOME; t0=$SECONDS
  while t=$(temp); ! { [ -n "$t" ] && [ "$t" -le $hi ] && [ "$t" -ge $lo ]; }; do
    (( SECONDS - t0 > 1200 )) && { echo "STOP load $k: ${t:-no phone} after 20 min, wanted $lo to $hi"; exit 3; }; sleep 10; done
  (( k % 2 )) && first=$t; echo "load $k $arm starts at $t, waited $((SECONDS-t0)) s"
  ORDER=$arm DEADLINE=900 OUT=$d lab/viewer-shell/android/bench.sh $S/static/bench > $d/run.log 2>&1 & run=$!
  l0=$SECONDS; late=
  while kill -0 $run 2>/dev/null; do sleep 2
    if (( SECONDS - l0 > 240 )) && [ -z "$late" ]; then late=1; echo "SLOW load $k: past 240 s, reading its tab apart"
      n=$(grep -o "load-1-[0-9]*" $d/bench-host.log | head -1); timeout 60 python3 -I lab/viewer-shell/android/bench.py $S/tree 9223 $n 30 > $d/late.json
      valid $d/late.json && { pkill -P $run -f 'android/bench[.]py'; echo "load $k read late from its tab"; }; fi
  done; wait $run; rc=$?
  valid $d/1-$arm.json || { valid $d/late.json && cp $d/late.json $d/1-$arm.json; }
  $ADB shell settings put global stay_on_while_plugged_in 7
  valid $d/1-$arm.json && echo "load $k $arm VALID exit=$rc $((SECONDS-l0)) s, ends at $(temp)" || { echo "STOP load $k $arm NOT VALID exit=$rc: $(tail -1 $d/run.log | cut -c1-160)"; exit 4; }
done; echo "ALL SIX DONE"
