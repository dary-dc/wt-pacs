import sys, subprocess, json, filecmp, pathlib
sys.path.insert(0, '/home/user/fresh/ingest/coded-frames')
import lossy_test as L
S = pathlib.Path(sys.argv[1]); build = '/home/user/fresh/ingest/.build'
for bits in (8, 10):
    d = S / f"set{bits}"
    if not d.exists(): L.write_set(d, L.source(bits), bits)
runs = [("lossy8-g8", 8, ["--lossy","8","8","--exact-series","p"]), ("lossy10-g8", 10, ["--lossy","8","8","--exact-series","p"]),
        ("lossy8-g1", 8, ["--lossy","8","1","--exact-series","p"]), ("lossless8", 8, ["--codec","av1"]), ("lossless8-420", 8, ["--codec","av1","--grey8","420"]),
        ("htj2k8", 8, ["--codec","htj2k"])]
for name, bits, args in runs:
    outs = {}
    for tree in ("base", "tip"):
        root = S.parent / "base" if tree == "base" else pathlib.Path('/home/user/fresh')
        out = S / f"{name}.{tree}"
        subprocess.run(['/home/user/venv/bin/python', root / "lab/av1/tools/ingest_coded.py", build, S / f"set{bits}", out, "--jobs", "2", *args], check=True, capture_output=True)
        outs[tree] = out
    files = sorted(p.name for p in outs["base"].iterdir())
    assert files == sorted(p.name for p in outs["tip"].iterdir()), name
    diff = [f for f in files if f != "metadata.json" and not filecmp.cmp(outs["base"]/f, outs["tip"]/f, shallow=False)]
    mb, mt = (json.loads((outs[t]/"metadata.json").read_text()) for t in ("base","tip"))
    keys = sorted(set(mt) ^ set(mb)) ; changed = sorted(k for k in set(mb)&set(mt) if mb[k] != mt[k])
    print(f"{name}: {len(files)-1} payload/digest files, differing {len(diff)} {diff[:3]}; metadata keys added/removed {keys}, changed {changed}")
