# usage: python3 run.py SPEC.json OUT.jsonl  -- SPEC: [{id,file,test,old,new}]; literal replace, must match once
import json, subprocess, sys, time
spec = json.load(open(sys.argv[1])); out = open(sys.argv[2], "a")
for m in spec:
    p = m["file"]; src = open(p).read()
    n = src.count(m["old"])
    if n != 1:
        r = {"id": m["id"], "result": f"not applied ({n} matches)"}
    else:
        open(p, "w").write(src.replace(m["old"], m["new"]))
        t = time.time()
        try:
            cmd = ["bash", m["test"]] if m["test"].endswith(".sh") else ["node", m["test"]] if m["test"].startswith("lab/") else ["node", "--test", m["test"]]
            rc = subprocess.run(cmd, capture_output=True, timeout=240).returncode
            res = "survived" if rc == 0 else "killed"
        except subprocess.TimeoutExpired:
            res = "killed (timeout)"
        finally:
            open(p, "w").write(src)
        r = {"id": m["id"], "file": p, "test": m["test"], "result": res, "s": round(time.time() - t, 1)}
    print(json.dumps(r), flush=True); out.write(json.dumps(r) + "\n"); out.flush()
