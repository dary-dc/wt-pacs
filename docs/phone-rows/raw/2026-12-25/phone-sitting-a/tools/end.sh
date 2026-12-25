# the sitting's apps out, every setting back as read, radios by svc, forwards and reverses removed; says RESTORED or not
. /home/dardev/phone-sitting-2026-12-25/env.sh; [ -n "$SERIAL" ] || exit 1
[ -s $OUT/settings-before.txt ] || { echo "nothing saved"; exit 1; }
for p in net.wtpacs.viewershell net.wtpacs.composeapp net.wtpacs.appshellprobe net.wtpacs.appshellprobe.cleartextdefault; do
  $ADB shell pm list packages </dev/null | tr -d '\r' | grep -qx "package:$p" && $ADB uninstall $p </dev/null; done
bad=0
while IFS='=' read -r k v; do set -- $k; [ -n "$2" ] || continue
  case $2 in
    wifi_on) $ADB shell svc wifi $([ "$v" = 0 ] && echo disable || echo enable) </dev/null;;
    mobile_data) $ADB shell svc data $([ "$v" = 0 ] && echo disable || echo enable) </dev/null;;
    *) if [ "$v" = null ]; then $ADB shell settings delete $1 $2 </dev/null >/dev/null; else $ADB shell settings put $1 $2 $v </dev/null; fi;;
  esac; done < $OUT/settings-before.txt
sleep 3
while IFS='=' read -r k v; do now=$($ADB shell settings get $k </dev/null | tr -d '\r'); echo "$k was=$v now=$now"; [ "$v" = "$now" ] || bad=1; done < $OUT/settings-before.txt | tee $OUT/settings-after.txt
$ADB forward --remove-all; $ADB reverse --remove-all; bash $S/battery.sh end
awk '{split($3,a,"=");split($4,b,"="); if(a[2]!=b[2]) f=1} END{exit f}' $OUT/settings-after.txt && echo RESTORED || { echo "NOT RESTORED"; exit 1; }
