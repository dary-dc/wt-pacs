"""The callback app's start lines, saved by `logcat -d -v epoch`, as phone_net.py's rows: app_start_rows.py TXT > JSONL"""
import json, sys
sys.path.insert(0, sys.argv[2])
import phone_net
for l in open(sys.argv[1]):
    if "NetworkCallbacks: {" in l: print(json.dumps(phone_net.logcat_row(l.rstrip("\n"))))
