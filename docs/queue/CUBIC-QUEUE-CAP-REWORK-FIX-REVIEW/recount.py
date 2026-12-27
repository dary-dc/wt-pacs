"""The review's own recount of §7's drain reads, binned at the receiver's 10 packets, and the reads before each let-go."""
import collections, json, re, sys

FIELD = re.compile(r'(\w+)=("[^"]*"|\S+)')
BINS = [(0, 8), (8, 10), (10, 16), (16, 32), (32, 1e9)]
rows_dir = sys.argv[1]

reads = collections.defaultdict(list)  # link -> [(packets, least, read, verdict)]
letgos = collections.defaultdict(list)  # link -> [[(packets, ratio), ...the two reads]]
voids = collections.Counter()
for f in ("viewer", "long"):
    for row in map(json.loads, open(f"{rows_dir}/rows-{f}-2026-12-27.jsonl")):
        link = row.get("link") or row["cell"]
        if row.get("void"):
            voids[link] += 1
        seq = []
        for line in row["drain"]:
            kv = dict(FIELD.findall(line))
            least, rate, read = float(kv["least_ms"]), float(kv["rate_mbit_s"]), float(kv["read_least_ms"])
            pk = rate * 1e6 / 8 * least / 1e3 / 1452
            seq.append((pk, least, read, kv["verdict"].strip('"')))
        reads[link] += seq
        for i, s in enumerate(seq):
            if s[3] == "let-go":
                letgos[link].append([(p, rd / le) for p, le, rd, _ in seq[max(0, i - 1):i + 1]])

print("voids", dict(voids))
for link in sorted(reads):
    out = []
    for lo, hi in BINS:
        b = [r for r in reads[link] if lo <= r[0] < hi]
        m = [r[2] - r[1] for r in b if r[2] > 1.25 * r[1]]
        out.append(f"[{lo},{hi if hi < 1e9 else 'inf'}) {len(m)}/{len(b)}" + (f" {min(m):.1f}-{max(m):.1f}ms" if m else ""))
    print(link, " | ".join(out))
print("let-gos: n, with a read <=1.45x, of those the <=1.45x read on >=10 pk, both reads on >=10 pk")
for link in sorted(letgos):
    L = letgos[link]
    ex = [g for g in L if any(r <= 1.45 for _, r in g)]
    ex10 = [g for g in ex if all(p >= 10 for p, r in g if r <= 1.45)]
    both10 = [g for g in L if all(p >= 10 for p, _ in g)]
    print(link, len(L), len(ex), len(ex10), len(both10), "pairs", [len(g) for g in L].count(2))
print("misses under 10 packets: excess / least, sorted")
for link in ("K1", "R1D"):
    print(link, sorted(round((r[2] - r[1]) / r[1], 2) for r in reads[link] if r[0] < 10 and r[2] > 1.25 * r[1]))
