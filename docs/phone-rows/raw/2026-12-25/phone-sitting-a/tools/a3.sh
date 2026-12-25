# A3 as client-cost-emulated.md §On a phone writes it at 273c00677, one series a call: a3.sh SERIES ROUNDS
. /home/dardev/phone-sitting-2026-12-25/env.sh; . $S/addr.private; export ADDR CHROME=com.chrome.beta ANDROID_SERIAL=$SERIAL
cd $S/a3 || exit 1; s=$1; LOG=$OUT/a3-second-$s.log; COST=$S/a3/phone/cost-$s
[ -e "$COST" ] && { echo "$COST exists: move it aside first"; exit 1; }
bash $S/battery.sh a3-second-$s-start
KEPT_APK=kit/kept-$s.apk ROUNDS=$2 OUT=phone/cost-$s lab/app-client-cost/run.sh ../kept ../compose kit/$s.sbnd kit/$s.metadata.json kit/compose.apk > $LOG 2>&1 &
RUN=$!
bash $S/a3_relay.sh "$COST" $RUN > $OUT/a3-relay-$s.txt &
WATCH=$!
wait $RUN; echo "run exit=$?" | tee -a $LOG
wait $WATCH; cat $OUT/a3-relay-$s.txt
bash $S/battery.sh a3-second-$s-end
(cd ../compose && node lab/compose-app/verdict.mjs "$COST/compose" android) > phone/cost-$s/compose-verdict.jsonl
python3 -I lab/app-client-cost/costs.py phone/cost-$s > phone/cost-$s/rows.jsonl 2> phone/cost-$s/verdict.json; cat phone/cost-$s/verdict.json
