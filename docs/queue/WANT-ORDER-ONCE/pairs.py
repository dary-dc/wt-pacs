import json, sys, importlib.util
spec = importlib.util.spec_from_file_location("t", "lab/waste-client/table.py"); t = importlib.util.module_from_spec(spec); spec.loader.exec_module(t)
for arm in ("parent", "change"):
    for line in open(f"/tmp/wo/rows-{arm}.jsonl"):
        r = json.loads(line)
        busy, inc = t.cpu(r, "view-worker.js", {"client/view/controller.js|wantOrder"})
        print(arm, r["label"], "wantOrder", t.calls(r, "client/view/controller.js", "wantOrder"), "viewBusy", busy, "wantOrderInc", inc)
