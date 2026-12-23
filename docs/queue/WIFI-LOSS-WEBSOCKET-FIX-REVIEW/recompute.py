import json, sys, re, collections, pathlib
d = pathlib.Path(sys.argv[1])
rows = [json.loads(l) for l in open(d/"rows.jsonl")]
plan = [json.loads(l) for l in open(d/"plan.jsonl")]
print("plan==rows order:", [(p["round"],p["arm"],p["scenario"]) for p in plan] == [(r["round"],r["arm"],r["scenario"]) for r in rows])
tally = collections.defaultdict(lambda: [0,0])
for i, r in enumerate(rows, 1):
    log = (d/f"compose-{i}.log").read_text()
    n101 = len(re.findall(r'" 101 ', log)); ntf = log.count("dev-transport.json"); nreset = log.count("Connection reset without closing handshake")
    print(i, r["round"], r["arm"][:3], r["scenario"], "ws", r["websocket_sessions"], "101s", n101, "transport.json", ntf, "reset", nreset,
          "recv/exact", r["counts"]["received"], r["counts"]["exact"], "filled", r["counts"]["filled"], "err", r["counts"]["error"],
          "fails", [k for k,v in r["checks"].items() if not v], "wsjs", log.count("ws-session"))
    for k, v in r["checks"].items():
        t = tally[(r["arm"], r["scenario"], k)]; t[0] += v; t[1] += 1
for k, (a, b) in sorted(tally.items()): print(*k, f"{a}/{b}")
