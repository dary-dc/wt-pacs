"""Names called in the product's files whose MDN first version is past WebView 120 or iOS 26: python3 -I scan.py data.json FILE..."""
import json
import re
import sys

data = json.load(open(sys.argv[1]))
src = re.sub(r"//[^\n]*", "", "".join(open(f).read() for f in sys.argv[2:]))


def version(support, engine):
    entry = support.get(engine)
    entry = entry[0] if isinstance(entry, list) else entry or {}
    v = entry.get("version_added")
    if v in (None, False):
        return 9999.0, v
    if v is True:
        return 0.0, v
    m = re.match(r"≤?(\d+)(?:\.(\d+))?", str(v))
    return float(f"{m.group(1)}.{m.group(2) or 0}"), v


keys = {}


def walk(node, path):
    for k, v in node.items():
        if k == "__compat":
            keys.setdefault(path[-1].replace("_static", ""), []).append((".".join(path), v["support"]))
        elif isinstance(v, dict):
            walk(v, path + [k])


for top in ("api", "javascript"):
    walk(data[top], [top])
names = set(re.findall(r"\.([A-Za-z_]\w*)\s*\(", src)) | {b for _, b in re.findall(r"\b([A-Z]\w+)\.([a-z]\w*)", src)}
names |= set(re.findall(r"new ([A-Z]\w+)", src))
for name in sorted(names):
    for path, support in keys.get(name, []):
        (a, va), (i, vi) = version(support, "webview_android"), version(support, "webview_ios")
        if 120 < a < 9999 or 26 < i < 9999:
            print(f"{name}\t{path}\t{va}\t{vi}")
