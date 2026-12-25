# settings read once, then stay-on set, the screen's timeout raised and mobile data off (sitting A is Wi-Fi), each read back
. /home/dardev/phone-sitting-2026-12-25/env.sh; [ -n "$SERIAL" ] || exit 1
[ -s $OUT/settings-before.txt ] && { echo "already saved"; cat $OUT/settings-before.txt; exit 1; }
get(){ $ADB shell settings get $1 $2 | tr -d '\r'; }
for k in "global mobile_data_always_on" "global stay_on_while_plugged_in" "global wifi_on" "global mobile_data" "global low_power" "global hide_error_dialogs" "system screen_off_timeout"; do
  echo "$k=$(get $k)"; done > $OUT/settings-before.txt
cat $OUT/settings-before.txt; bash $S/battery.sh start
$ADB shell settings put global stay_on_while_plugged_in 7; $ADB shell settings put system screen_off_timeout 2147483647; $ADB shell svc data disable
sleep 2; echo "now: stay_on=$(get global stay_on_while_plugged_in) timeout=$(get system screen_off_timeout) mobile_data=$(get global mobile_data) wifi=$(get global wifi_on)"
echo "linger=$($ADB shell getprop persist.netmon.linger | tr -d '\r')" | tee $OUT/linger.txt
