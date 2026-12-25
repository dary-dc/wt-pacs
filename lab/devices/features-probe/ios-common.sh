# Sourced by ios-paint-steps.sh: the iOS shell probe's build, a simulator per runtime, one load and its row.
# Expects HERE, OUT, BUILD (with page/ and certs/), NET and BUNDLE set.
SHELL_PROBE="$HERE/../ios-shell-probe"

build_app() {
  app="$BUILD/Probe.app"
  mkdir -p "$app"
  python3 -I - "$app/Info.plist" "$BUNDLE" <<'PY'
import plistlib, sys
path, bundle = sys.argv[1:]
plistlib.dump({"CFBundleIdentifier": bundle, "CFBundleExecutable": "Probe", "CFBundleName": "Probe",
               "CFBundlePackageType": "APPL", "CFBundleShortVersionString": "1.0", "CFBundleVersion": "1",
               "CFBundleSupportedPlatforms": ["iPhoneSimulator"], "MinimumOSVersion": "17.0", "UIDeviceFamily": [1],
               "LSRequiresIPhoneOS": True, "UILaunchScreen": {},
               "UIApplicationSceneManifest": {"UIApplicationSupportsMultipleScenes": False, "UISceneConfigurations": {
                   "UIWindowSceneSessionRoleApplication": [{"UISceneDelegateClassName": "SceneDelegate"}]}}}, open(path, "wb"))
PY
  xcrun --sdk iphonesimulator swiftc -O -parse-as-library -target "$(uname -m)-apple-ios17.0-simulator" \
    "$SHELL_PROBE/Probe.swift" -o "$app/Probe"
  cp -R "$BUILD/page" "$app/page"
  cp "$BUILD/certs/ca.der" "$app/"
  codesign --force --sign - "$app"
}

# Prints the booted device's id, the app installed and, unless TRUST is bare, the run's CA trusted.
boot_device() {
  local runtime=$1 trust=${2:-ca} d
  d=$(xcrun simctl create "features-$runtime-$trust" "iPhone 16" "com.apple.CoreSimulator.SimRuntime.$runtime")
  {
    xcrun simctl boot "$d"
    xcrun simctl bootstatus "$d" -b >/dev/null
    [[ $trust == bare ]] || xcrun simctl keychain "$d" add-root-cert "$BUILD/certs/ca.pem"
    xcrun simctl install "$d" "$BUILD/Probe.app"
  } >&2
  echo "$d"
}

launch() {
  local device=$1 route=$2 url=$3
  if [[ $route == safari ]]; then
    xcrun simctl terminate "$device" com.apple.mobilesafari 2>/dev/null || true
    for _ in 1 2 3; do xcrun simctl openurl "$device" "$url" && break; sleep 10; done || true
  else
    rm -f "$(xcrun simctl get_app_container "$device" "$BUNDLE" data)/Documents/result.json"
    for _ in 1 2 3; do
      xcrun simctl launch --terminate-running-process "$device" "$BUNDLE" --url "$url" \
        --fullscreen "$([[ $route == I-app-fullscreen ]] && echo 1 || echo 0)" \
        --lockdown "$([[ $route == *-lockdown ]] && echo 1 || echo 0)" >/dev/null && break
      sleep 10
    done || true
  fi
}

# A row the page could not post reaches out/native.jsonl through the app's own report, when it wrote one.
wait_row() {
  local device=$1 route=$2 token=$3 phase=$4 native
  for _ in $(seq "${WAIT_S:-240}"); do
    if python3 -I "$HERE/has_row.py" "${ROWS:-$OUT/rows.jsonl}" "$token" "$phase"; then echo row; return; fi
    if [[ $route != safari ]]; then
      native="$(xcrun simctl get_app_container "$device" "$BUNDLE" data)/Documents/result.json"
      if [[ -s $native ]] && grep -q "$token" "$native"; then
        sleep 5
        python3 -I "$HERE/has_row.py" "${ROWS:-$OUT/rows.jsonl}" "$token" "$phase" && { echo row; return; }
        (cat "$native"; echo) >>"$OUT/native.jsonl"; echo native; return
      fi
    fi
    sleep 1
  done
  xcrun simctl io "$device" screenshot "$OUT/$token-$phase-timeout.png" >/dev/null 2>&1 || true
  echo timeout
}

seeded_order() {
  python3 -I -c 'import random, sys; c = sys.argv[2:]; random.Random(int(sys.argv[1])).shuffle(c); print(*c)' "$@"
}
