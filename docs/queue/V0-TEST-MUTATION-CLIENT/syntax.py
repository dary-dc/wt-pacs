import json, subprocess, sys, glob
specs = {m["id"]: m for f in sys.argv[1:] for m in json.load(open(f))}
for m in specs.values():
    p = m["file"]; src = open(p).read()
    if src.count(m["old"]) != 1: continue
    open(p, "w").write(src.replace(m["old"], m["new"]))
    try:
        r = subprocess.run(["node", "--check", p], capture_output=True)
        if r.returncode: print("SYNTAX", m["id"])
    finally:
        open(p, "w").write(src)
print("checked", len(specs))
