"""Same bytes, base vs tip: the lossy AV1 view's series ingested by each tree, decoded by each tree's JS and native client.
usage: same.py OUTDIR   (venv python; /tmp/rv/{base,tip}, /tmp/rv/ibuild{,-base})"""
import hashlib, json, random, struct, subprocess, sys, shutil
from pathlib import Path
import numpy as np

R = Path("/tmp/rv"); OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
TREES = {"base": (R / "base", R / "ibuild-base"), "tip": (R / "tip", R / "ibuild")}
N, H, W = 16, 48, 64
rng_order = random.Random(20261222)
log = open(OUT / "rows.jsonl", "w")
def row(**k):
    log.write(json.dumps(k) + "\n"); log.flush()

def source(bits, signed):
    y, x = np.mgrid[:H, :W]
    rng = np.random.default_rng(bits + 100 * signed)
    top = (1 << bits) - 1
    fr = [np.clip(top * (0.5 + 0.3 * np.sin((x + 2 * i) / 7) * np.cos(y / 9)) + rng.normal(0, top / 400, (H, W)), 0, top) for i in range(N)]
    if signed:
        fr = [f - (1 << (bits - 1)) for f in fr]
        dt = "<i2" if bits > 8 else "i1"
    else:
        dt = "<u2" if bits > 8 else "u1"
    return [f.astype(dt) for f in fr], dt

def write_set(path, bits, signed):
    frames, dt = source(bits, signed)
    path.mkdir(parents=True, exist_ok=True)
    for i, px in enumerate(frames):
        raw = np.ascontiguousarray(px).tobytes()
        (path / f"{i:03d}.raw").write_bytes(raw)
        (path / f"{i:03d}.sha256").write_text(hashlib.sha256(raw).hexdigest() + "\n")
    meta = dict(frameCount=N, width=W, height=H, channels=1, bitsStored=bits, signed=signed,
                min=int(min(f.min() for f in frames)), max=int(max(f.max() for f in frames)), framesSha256="f00d")
    (path / "metadata.json").write_text(json.dumps(meta))

series = {}  # name -> (dir with NNN.av1 + metadata.json, G)
# 1. the lossy view as each tree's ingest writes it
SETS = [(8, False), (10, False), (12, False), (16, False), (8, True), (10, True), (5, False)]
for bits, signed in SETS:
    sname = f"{'s' if signed else 'u'}{bits}"
    write_set(OUT / "src" / sname, bits, signed)
    for q, g in [(8, 1), (8, 8), (24, 4)]:
        trees = list(TREES); rng_order.shuffle(trees)
        made = {}
        for t in trees:
            tree, build = TREES[t]
            out = OUT / "ingest" / t / f"{sname}-q{q}g{g}"
            if out.exists(): shutil.rmtree(out)
            r = subprocess.run([sys.executable, tree / "lab/av1/tools/ingest_coded.py", build, OUT / "src" / sname, out, "--lossy", str(q), str(g),
                                "--exact-series", "paired", "--jobs", "2"], capture_output=True, text=True)
            if r.returncode:
                made[t] = "refused: " + r.stderr.strip().splitlines()[-1][:160]
            else:
                made[t] = hashlib.sha256(b"".join((out / f"{i:03d}.av1").read_bytes() for i in range(N)) + (out / "metadata.json").read_bytes()).hexdigest()[:16]
                series[f"ingest-{t}-{sname}-q{q}g{g}"] = (out, g)
        row(kind="ingest", set=sname, q=q, g=g, order=trees, base=made["base"], tip=made["tip"], same=made["base"] == made["tip"])

# 2. committed lossy-view payloads
def payload_of(unit, bits=8):
    return struct.pack("<BBBBBBBBIII", 1, bits, bits, 0, 0, 0, 0, 0, 0, 1, len(unit)) + unit
for t in TREES:
    tree = TREES[t][0]
    dc = tree / "client/contract/av1/payloads/depth-cut"
    series[f"depthcut-{t}"] = (dc, json.loads((dc / "metadata.json").read_text())["lossy"]["g"])
    for rep in ("plain", "optimized"):
        for g in ("g8", "g9", "g10"):
            d = OUT / "committed" / t / f"{rep}-{g}"; d.mkdir(parents=True, exist_ok=True)
            shutil.copy(tree / f"client/contract/av1/payloads/{rep}/{g}.av1", d / "000.av1")
            (d / "metadata.json").write_text(json.dumps({"codec": "av1", "lossy": {"q": 8, "g": 1, "depth": 10}, "frameCount": 1}))
            series[f"{rep}-{g}-{t}"] = (d, 1)
d = OUT / "committed" / "tip" / "g8x20"; d.mkdir(parents=True, exist_ok=True)
for i in range(20):
    (d / f"{i:03d}.av1").write_bytes(payload_of((TREES["tip"][0] / f"client/contract/av1/g8x20/{i:03d}.av1").read_bytes()))
(d / "metadata.json").write_text(json.dumps({"codec": "av1", "lossy": {"q": 8, "g": 8, "depth": 8}, "frameCount": 20}))
series["g8x20-tip"] = (d, 8)

# 3. decode every series through each tree's JS and native client, trees in a seeded order per series
lst = OUT / "series.list"; nlst = OUT / "native.list"
with open(lst, "w") as f, open(nlst, "w") as nf:
    for name, (d, g) in series.items():
        files = sorted(str(p) for p in d.glob("*.av1"))
        f.write(f"{name} {g} {' '.join(files)}\n")
        nf.write(f"{name} {d / 'metadata.json'} {' '.join(files)}\n")
js = {}
for t in rng_order.sample(list(TREES), 2):
    r = subprocess.run(["node", R / "tool/js_decode.mjs", TREES[t][0], lst], capture_output=True, text=True, check=True)
    js[t] = {(o["name"], o["i"]): o for o in map(json.loads, r.stdout.split("\n")[:-1])}
nat = {}
for t in rng_order.sample(list(TREES), 2):
    od = OUT / "native" / t
    if od.exists(): shutil.rmtree(od)
    exe = sorted((R / f"tgt-{t}/debug/deps").glob("native_client-*"), key=lambda p: p.stat().st_mtime)
    exe = [p for p in exe if p.is_file() and not p.suffix][-1]
    subprocess.run([exe, "same_bytes_dump", "--test-threads=1"], env={"SAMEBYTES": str(nlst), "SAMEBYTES_OUT": str(od), "PATH": "/usr/bin:/bin"}, check=True, capture_output=True)
    nat[t] = {}
    for p in od.iterdir():
        nm, i, kind = p.name.rsplit(".", 2) if p.name.count(".") >= 2 else (p.name, "", "")
        nat[t][(nm, i)] = ("err: " + p.read_text()[:120]) if kind in ("err",) else hashlib.sha256(p.read_bytes()).hexdigest()[:16]
for name in series:
    for (n, i), o in sorted((k, v) for k, v in js["tip"].items() if k[0] == name):
        b = js["base"][(n, i)]
        strip = lambda o: {k: v for k, v in o.items() if k not in ("route",)}
        row(kind="js", series=name, i=i, base=b.get("sha") or b.get("err"), tip=o.get("sha") or o.get("err"), same=strip(b) == strip(o))
    keys = sorted({k for t in nat for k in nat[t] if k[0] == name})
    for k in keys:
        row(kind="native", series=name, i=k[1], base=nat["base"].get(k), tip=nat["tip"].get(k), same=nat["base"].get(k) == nat["tip"].get(k))
