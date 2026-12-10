#!/usr/bin/env bash
# Cell L's helper: notifies the owner at each lock ("wait") and at each wake with the keyguard up ("unlock now"); logs each change.
A=/home/dardev/opt/platform-tools/adb; prev=""
while true; do
  w=$(timeout 5 $A shell dumpsys power 2>/dev/null | grep -m1 -o 'mWakefulness=[A-Za-z]*' | cut -d= -f2)
  k=$(timeout 5 $A shell dumpsys window 2>/dev/null | grep -m1 -o 'isKeyguardShowing=[a-z]*' | cut -d= -f2)
  s="$w/$k"
  if [ "$s" != "$prev" ]; then
    echo "$(date -u +%T.%3N) $s"
    case "$s" in
      Dozing/*|Asleep/*) notify-send -u normal "Cell L" "Locked by the driver: wait, don't touch the phone." ;;
      Awake/true) notify-send -u critical "Cell L" "UNLOCK NOW (PIN or fingerprint)." ;;
    esac
    prev=$s
  fi
  sleep 1
done
