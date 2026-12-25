# A5 as viewer-in-app-shell.md §The fallback form writes it at 4eab079c3: no rule, then the silent port; no sudo
. /home/dardev/phone-sitting-2026-12-25/env.sh; . $S/addr.private; export ANDROID_SERIAL=$SERIAL SERVER_HOST=$ADDR APK=kit/viewer-shell-fallback-dbts_a1.apk
cd $S/a5; bash $S/battery.sh a5-start
for d in 0:udp-passing port:udp; do OUT=phone/${d#*:} DROP=${d%:*} lab/viewer-shell/android/udp_dropped.sh kit/dbts_a1.sbnd kit/dbts_a1.metadata.json phone 2>&1; echo "arm DROP=${d%:*} exit=$?"; done > $OUT/a5.log; bash $S/battery.sh a5-end; tail -30 $OUT/a5.log | cut -c1-260
