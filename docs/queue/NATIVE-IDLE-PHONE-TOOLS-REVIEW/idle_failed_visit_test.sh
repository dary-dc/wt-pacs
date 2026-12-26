#!/usr/bin/env bash
# idle.sh against a stub adb, a server already running given by SERVER_URL: no emulator, phone or server.
#   bash lab/compose-app/android/idle_test.sh
set -uo pipefail
HERE="${HERE:?set HERE to a checkout of lab/compose-app/android}"
T="$(mktemp -d)" && trap 'rm -rf "$T"' EXIT
fails=0
check() { if eval "$2"; then echo "ok   $1"; else echo "FAIL $1"; fails=$((fails + 1)); fi; }

mkdir -p "$T/bin" "$T/apks" && touch "$T/apks/a.apk" "$T/apks/b.apk"
echo '{"frameCount": 4}' >"$T/meta.json"
cat >"$T/bin/adb" <<'ADB'
#!/usr/bin/env bash
echo "$*" >>"$CALLS"
case "$*" in
  "install "*) [[ -z ${FAIL_INSTALL:-} ]] ;;
  "shell am start"*) [[ -z ${FAIL_START:-} ]] ;;
  "shell dumpsys batterystats") [[ -z ${FAIL_READ:-} ]] || exit 1; printf 'Statistics since last charge:\r\n  Mobile network: 1KB received\r\n  u0a245:\r\n    Wi-Fi network: 2KB received\r\n' ;;
  "shell pm list packages -U net.wtpacs.composeapp") echo "package:net.wtpacs.composeapp uid:10245" ;;
  "shell dumpsys batterystats") printf 'Statistics since last charge:\r\n  Mobile network: 1KB received\r\n  u0a245:\r\n    Wi-Fi network: 2KB received\r\n' ;;
  "shell run-as "*" test -e files/"*) echo yes ;;
  "exec-out run-as "*" cat files/idle.json") echo '{"native": [], "steps": [{"name": "next", "waitMs": 12.3, "polledMs": 40.1}], "errors": []}' ;;
esac
ADB
chmod +x "$T/bin/adb"

run() { env PATH="$T/bin:$PATH" CALLS="$T/calls" OUT="$T/out" "$@" bash "$HERE/idle.sh" "$T/none.sbnd" "$T/meta.json" "$T/apks" "a b" >"$T/log" 2>&1; }

: >"$T/calls"
run SERVER_URL=https://lab.example:4433/ SERVER_CERT=ab12
check "a visit's run ends 0 against a server given by its address" "[[ $? == 0 ]]"
check "visit.json names the given server and certificate" \
  "python3 -c 'import json,sys; v=json.load(open(sys.argv[1])); sys.exit(v[\"url\"] != \"https://lab.example:4433/\" or v[\"cert\"] != \"ab12\")' $T/out/visit.json"
check "no server started, no certificate made" "[[ ! -e $T/out/host ]]"
calls="$(grep -E 'battery|am start' "$T/calls" | tr '\n' '|')"
visit="shell dumpsys battery unplug|shell dumpsys batterystats --reset|shell am start -W -n net.wtpacs.composeapp/.MainActivity --es visit idle|shell dumpsys batterystats|shell dumpsys battery reset|"
check "each visit unplugged, reset, started, read, then the charger given back" "[[ '$calls' == '$visit$visit'shell\ dumpsys\ battery\ reset\| ]]"
check "the row carries the event's wait, the poll's, and the app's radio lines" \
  "grep -q '\"waitMs\": 12.3, .*\"polledMs\": 40.1, .*\"app\": \\[\"Wi-Fi network: 2KB received\"\\]' $T/out/idle.jsonl"

rm -rf "$T/out" && : >"$T/calls"
run SERVER_URL=https://lab.example:4433/ SERVER_CERT=ab12 FAIL_INSTALL=1
check "a visit whose install fails ends the run non-zero" "[[ $? != 0 ]]"
check "and the charger is still given back" "[[ \"\$(tail -1 $T/calls)\" == 'shell dumpsys battery reset' ]]"

rm -rf "$T/out" && : >"$T/calls"
run SERVER_URL=https://lab.example:4433/
check "a server's address without its certificate is refused before any visit" "[[ $? != 0 ]] && ! grep -q 'am start' $T/calls"


for f in FAIL_START FAIL_READ; do
rm -rf "$T/out" && : >"$T/calls"
run SERVER_URL=https://lab.example:4433/ SERVER_CERT=ab12 $f=1
check "$f: run non-zero" "[[ $? != 0 ]]"
check "$f: after the unplug the charger given back last" "grep -q 'battery unplug' $T/calls && [[ \"\$(tail -1 $T/calls)\" == 'shell dumpsys battery reset' ]]"
done
exit $((fails > 0))
