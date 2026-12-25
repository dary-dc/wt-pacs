"""SERVER T1's time side recomputed from lab/far-jump/rows/arms.jsonl at 9c7399ff8: sessions whose server->client datagrams overflowed the relay 1 000+ times, by arm, void counted and not.
    python3 t1b.py <release-v0 tree>"""
import json, re, sys, collections
rows = [json.loads(l) for l in open(sys.argv[1] + "/lab/far-jump/rows/arms.jsonl") if l.strip()]
c = collections.defaultdict(lambda: [0, 0, 0, 0])
for r in rows:
    o = int(re.search(r"server->client sent \d+ lost \d+ overflowed (\d+)", r["udp"]).group(1))
    k = c[r["label"]]; k[0] += 1; k[1] += o >= 1000; k[2] += (o >= 1000) and not r.get("void"); k[3] = max(k[3], o)
for lab, (n, over, overKept, most) in sorted(c.items()):
    print(lab, "sessions", n, "overflowing 1000+", over, "of them not void", overKept, "most", most)
