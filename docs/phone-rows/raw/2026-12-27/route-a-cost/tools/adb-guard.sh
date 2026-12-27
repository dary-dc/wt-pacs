#!/usr/bin/env bash
# adb for A3: refuses every command naming the owner's Chrome, and takes the DevTools forward to CHROME's own socket (two Chromes
# run at once: the first started holds the plain name, the other's ends in its pid), checked by the package it answers with.
R=${ADB_REAL:-$HOME/opt/platform-tools/adb}
if [[ "$*" == *com.android.chrome* ]]; then echo "GUARD: refused, names the owner's Chrome: $*" | tee -a ${GUARD_LOG:-$HOME/phone-sitting-2026-12-26/guard.log} >&2; exit 97; fi
# Data is cleared, and apps stopped or removed, only for the lab's own apps and Chrome Beta.
ACT='(pm clear|force-stop|uninstall) +([^ ;]+)'
if [[ "$*" =~ $ACT ]]; then case ${BASH_REMATCH[2]} in net.wtpacs.*|com.chrome.beta) ;; *) echo "GUARD: refused: $*" | tee -a "${GUARD_LOG:-$HOME/phone-sitting-2026-12-26/guard.log}" >&2; exit 97 ;; esac; fi
if [[ "$*" == *"localabstract:chrome_devtools_remote" ]]; then
  [[ $CHROME == com.chrome.beta ]] || { echo "GUARD: CHROME is not com.chrome.beta" >&2; exit 97; }
  T=$(grep -oE "tcp:[0-9]+" <<<"$*" | head -1); H=${T#tcp:}
  for _ in $(seq 40); do
    pid=$($R shell pidof $CHROME | tr -d '\r' | awk '{print $1}')
    for s in ${pid:+chrome_devtools_remote_$pid} chrome_devtools_remote; do
      $R shell cat /proc/net/unix | tr -d '\r' | grep -q "@$s\$" || continue
      # The plain name is tried only when the owner's Chrome does not run, so its tabs are never asked for.
      [[ $s == chrome_devtools_remote && -n $($R shell pidof com.android.chrome | tr -d '\r') ]] && continue
      $R forward $T localabstract:$s >/dev/null
      if curl -s -m 3 http://127.0.0.1:$H/json/version | grep -q "\"Android-Package\": *\"$CHROME\""; then exit 0; fi
      $R forward --remove $T
    done; sleep 0.5
  done
  echo "GUARD: no DevTools socket of $CHROME" | tee -a ${GUARD_LOG:-$HOME/phone-sitting-2026-12-26/guard.log} >&2; exit 97
fi
exec $R "$@"
