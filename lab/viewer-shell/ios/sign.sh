#!/usr/bin/env bash
# The shell signed for a phone by the owner's Personal Team, all of it found on the Mac at run time, nothing kept here.
#   lab/viewer-shell/ios/sign.sh APP BUNDLE    a profile for BUNDLE made once by Xcode (docs/app/evidence/iphone-cell.md §By hand)
set -euo pipefail
APP=$1 BUNDLE=$2
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
profile=""
for p in ~/Library/Developer/Xcode/UserData/Provisioning\ Profiles/*.mobileprovision ~/Library/MobileDevice/Provisioning\ Profiles/*.mobileprovision; do
  [[ -f $p ]] || continue
  security cms -D -i "$p" >"$work/p.plist" 2>/dev/null || continue
  id=$(/usr/libexec/PlistBuddy -c 'Print :Entitlements:application-identifier' "$work/p.plist" 2>/dev/null || true)
  if [[ ${id#*.} == "$BUNDLE" ]]; then profile=$p; break; fi
done
[[ -n $profile ]] || { echo "no provisioning profile for $BUNDLE: make one with Xcode (iphone-cell.md §By hand, step 3)" >&2; exit 1; }
/usr/libexec/PlistBuddy -x -c 'Print :Entitlements' "$work/p.plist" >"$work/entitlements.plist"
identity=${IDENTITY:-$(security find-identity -v -p codesigning | awk -F'"' '/Apple Development/ {print $2; exit}')}
[[ -n $identity ]] || { echo "no Apple Development identity in the keychain: sign in to Xcode with an Apple Account" >&2; exit 1; }
cp "$profile" "$APP/embedded.mobileprovision"
codesign --force --sign "$identity" --entitlements "$work/entitlements.plist" "$APP"
echo "signed $BUNDLE with the profile $(basename "$profile")"
