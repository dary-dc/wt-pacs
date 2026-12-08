#!/usr/bin/env bash
# During a timed cell: one line when the adb link, the screen's wakefulness, Chrome in front, or the battery's 0.1 °C step changes.
A=/home/dardev/opt/platform-tools/adb; prev=""
while true; do
  link=$(timeout 8 $A get-state 2>/dev/null || echo lost)
  if [ "$link" = device ]; then
    wake=$(timeout 8 $A shell dumpsys power 2>/dev/null | grep -m1 -o 'mWakefulness=[A-Za-z]*')
    top=$(timeout 8 $A shell dumpsys activity activities 2>/dev/null | grep -m1 -o 'topResumedActivity=.*' | grep -o 'com\.[a-z.]*' | head -1)
    t=$(timeout 8 $A shell dumpsys battery 2>/dev/null | awk '/temperature/{print $2/10; exit}')
    usb=$(timeout 8 $A shell dumpsys battery 2>/dev/null | awk '/USB powered/{print $3; exit}')
    s="link=$link $wake top=$top usb=$usb"; tt=${t%.*}
  else s="link=$link"; tt=""; fi
  key="$s ${tt}"
  [ "$key" != "$prev" ] && { echo "$(date -u +%T) $s temp=$t"; prev=$key; }
  sleep 10
done
