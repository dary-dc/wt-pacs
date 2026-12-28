"""batterystats' radio and network lines, the device's and those under one app's uid heading; nothing else of the dump
is kept, since it names every other app on the phone.
  adb shell dumpsys batterystats | radio.py UID > radio.json"""
import json
import re
import sys

RADIO_LINE = re.compile(r"(Time on battery|Screen on|Mobile radio active|Mobile network|Wi-?Fi network|Wifi (Rx|Tx|Idle)|"
                        r"Cellular (Rx|Tx|Idle))\b", re.I)
UID_HEADING = re.compile(r"(u\d+a\d+|\d+):$")


def heading(uid):
    """Android's printed form of an app's uid: 10245 is u0a245."""
    return f"u0a{uid - 10000}" if uid >= 10000 else str(uid)


def radio(dump, uid):
    device, app, under = [], [], None
    for line in map(str.strip, dump.splitlines()):
        if UID_HEADING.fullmatch(line):
            under = line[:-1]
        elif RADIO_LINE.match(line):
            if under is None:
                device.append(line)
            elif under == heading(uid):
                app.append(line)
    return {"uid": uid, "heading": heading(uid), "device": device, "app": app}


if __name__ == "__main__":
    print(json.dumps(radio(sys.stdin.read(), int(sys.argv[1]))))
