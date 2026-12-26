#!/usr/bin/env bash
# The UDID of an available iPhone on the newest iOS runtime the runner has.
set -euo pipefail
xcrun simctl list devices available -j | python3 -c '
import json, re, sys
devices = json.load(sys.stdin)["devices"]
ios = sorted((k for k in devices if ".iOS-" in k and any(d["name"].startswith("iPhone") for d in devices[k])),
             key=lambda k: [int(n) for n in re.findall(r"\d+", k.split("iOS-")[1])])
print(next(d["udid"] for d in devices[ios[-1]] if d["name"].startswith("iPhone")))'
