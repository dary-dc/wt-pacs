#!/usr/bin/env bash
# The emulator's own Chrome made ready for visits.py: first-run screens skipped, DevTools forwarded to 9222, mobile data
# not kept up beside Wi-Fi, and the page's certificate trusted by the first route that loads PROBE_URL: the SPKI flag,
# else a user CA. Prints the route. docs/client/evidence/release-on-an-android-emulator.md §Fixtures
#
#   SPKI=<base64 sha256 of the leaf's key> CA=<ca.pem> PROBE_URL=https://10.0.2.2/ lab/release-on-android/emulator_chrome.sh <out-dir>
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
OUT="$(mkdir -p "$1" && cd "$1" && pwd)"
CHROME=com.android.chrome
adb root > /dev/null && adb wait-for-device
adb shell settings put global mobile_data_always_on 0
echo "mobile_data_always_on $(adb shell settings get global mobile_data_always_on | tr -d '\r')" | tee "$OUT/device.txt"
adb shell getprop ro.build.fingerprint | tee -a "$OUT/device.txt"
adb shell dumpsys package $CHROME | grep -E 'versionName' | sort -u | tee -a "$OUT/device.txt"
adb shell cat /proc/meminfo | head -1 | tee -a "$OUT/device.txt"

start() {
  adb shell am force-stop $CHROME
  adb shell am set-debug-app --persistent $CHROME
  adb shell pm grant $CHROME android.permission.POST_NOTIFICATIONS  # else its prompt blocks DevTools' new tab
  adb shell am start -W -n "$CHROME/com.google.android.apps.chrome.Main" -d about:blank > /dev/null
  python3 -I "$HERE/../phone/devtools.py" --adb adb --port 9222 --package $CHROME forward
  for _ in $(seq 60); do curl -sf http://127.0.0.1:9222/json/version > "$OUT/devtools-version.json" && return; sleep 1; done
  return 1
}

loads() {
  python3 - "$PROBE_URL" <<'EOF'
import sys, time
sys.path.insert(0, "lab/phone")
import devtools
url = sys.argv[1]
for t in devtools.tabs(9222):
    devtools.urllib.request.urlopen(f"http://127.0.0.1:9222/json/close/{t['id']}", timeout=10).read()
tab = devtools.open_tab(9222, url, "adb")
page = devtools.Page(tab["webSocketDebuggerUrl"])
for _ in range(60):
    try:
        got = devtools.evaluate(page, "[location.href, document.title, !!document.getElementById('slice')]")
    except RuntimeError:
        got = None
    if got and got[2]:
        print(f"loaded {got[0]} '{got[1]}'")
        sys.exit(0)
    time.sleep(0.5)
print(f"not loaded: {got}")
sys.exit(1)
EOF
}

FLAGS="_ --disable-fre --no-default-browser-check --no-first-run --ignore-certificate-errors-spki-list=$SPKI"
adb shell "echo '$FLAGS' > /data/local/tmp/chrome-command-line"
start
if loads | tee -a "$OUT/route.txt"; then
  echo "route: the SPKI flag" | tee -a "$OUT/route.txt"
  exit 0
fi
name="$(openssl x509 -in "$CA" -noout -subject_hash_old).0"
adb push "$CA" "/data/local/tmp/$name" > /dev/null
adb shell "mkdir -p /data/misc/user/0/cacerts-added && cp /data/local/tmp/$name /data/misc/user/0/cacerts-added/$name \
  && chown system:system /data/misc/user/0/cacerts-added /data/misc/user/0/cacerts-added/$name \
  && chmod 644 /data/misc/user/0/cacerts-added/$name"
start
if loads | tee -a "$OUT/route.txt"; then
  echo "route: a user CA, the SPKI flag beside it" | tee -a "$OUT/route.txt"
  exit 0
fi
echo "route: none loads $PROBE_URL" | tee -a "$OUT/route.txt"
exit 1
