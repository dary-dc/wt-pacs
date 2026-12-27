"""Where to touch, for the visits: `android|ios TEXT [--box]` reads an accessibility dump on stdin and prints the centre
(or the box) of the element showing TEXT; `rows` reads the painter's rows on stdin and prints its centre."""
import json
import re
import sys
import xml.etree.ElementTree as ET

kind, args = sys.argv[1], sys.argv[2:]
box = "--box" in args
text = next((a for a in args if not a.startswith("--")), "")
data = sys.stdin.read()


def say(x0, y0, x1, y1):
    print(*(map(round, (x0, y0, x1, y1)) if box else map(round, ((x0 + x1) / 2, (y0 + y1) / 2))))


if kind == "android":
    for node in ET.fromstring(data[data.index("<"):]).iter("node"):
        if text in (node.get("text"), node.get("content-desc")):
            say(*map(int, re.findall(r"\d+", node.get("bounds"))))
            break
    else:
        sys.exit(f"no element shows {text!r}")
elif kind == "ios":
    for e in json.loads(data):
        if text in (e.get("AXLabel"), e.get("AXValue")):
            f = e["frame"]
            say(f["x"], f["y"], f["x"] + f["width"], f["y"] + f["height"])
            break
    else:
        sys.exit(f"no element shows {text!r}")
else:
    rows = [json.loads(line) for line in data.splitlines() if line.strip()]
    d = next(r["detail"] for r in reversed(rows) if isinstance(r["detail"], dict) and "screenX" in r["detail"])
    w, h = d.get("screenWidth", d.get("width")), d.get("screenHeight", d.get("height"))
    print(round(d["screenX"] + w / 2), round(d["screenY"] + h / 2))
