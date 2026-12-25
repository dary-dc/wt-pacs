# A3 as client-cost-emulated.md §On a phone writes it, one series a call: a3.sh SERIES ROUNDS
. /home/dardev/phone-sitting-2026-12-25/env.sh; . $S/addr.private; export ADDR CHROME=com.chrome.beta ANDROID_SERIAL=$SERIAL
cd $S/tree; s=$1; bash $S/battery.sh a3-$s-start
KEPT_APK=kit/kept-$s.apk ROUNDS=$2 OUT=phone/cost-$s lab/app-client-cost/run.sh ../kept ../compose kit/$s.sbnd kit/$s.metadata.json kit/compose.apk > $OUT/a3-$s.log 2>&1; echo "run exit=$?" | tee -a $OUT/a3-$s.log
bash $S/battery.sh a3-$s-end
(cd ../compose && node lab/compose-app/verdict.mjs "$S/tree/phone/cost-$s/compose" android) > phone/cost-$s/compose-verdict.jsonl
python3 -I lab/app-client-cost/costs.py phone/cost-$s > phone/cost-$s/rows.jsonl 2> phone/cost-$s/verdict.json; cat phone/cost-$s/verdict.json
