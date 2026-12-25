# A4's Chrome and web view loads as decoders-in-app-shell.md §The commands, Chrome Beta for Chrome, the adb wrapper on
. /home/dardev/phone-sitting-2026-12-25/env.sh; export CHROME=com.chrome.beta ANDROID_SERIAL=$SERIAL; [ "$(which adb)" = $S/bin/adb ] || { echo "the wrapper is not in front"; exit 1; }
cd $S/tree; bash $S/battery.sh a4-start
APK=kit/viewer-shell-dbts_a1.apk OUT=phone/bench lab/viewer-shell/android/bench.sh $S/static/bench > $OUT/a4.log 2>&1; echo "run exit=$?" | tee -a $OUT/a4.log
$ADB shell settings put global stay_on_while_plugged_in 7; bash $S/battery.sh a4-end
python3 -I lab/viewer-shell/android/bench_read.py phone/bench | tee phone/bench/read.txt
