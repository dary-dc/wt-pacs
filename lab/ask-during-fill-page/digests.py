"""The series' metadata with each frame's xxh3-64 over its samples as the decoder hands them on (docs/FIXTURES.md §Frame digests).
   digests.py ROOT FRAMES OUT_JSON"""
import json, subprocess, sys, tempfile, os, xxhash
root, n, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
ds = []
for i in range(n):
    p = tempfile.mktemp(suffix=".pgm")
    subprocess.run(["python3", f"{root}/lab/scripts/gen_frame_pnm.py", p, "1024", "1024", "1", "65535", str(i), str(n), "field"], check=True)
    b = open(p, "rb").read()
    # PGM's samples are big-endian; the digest's, little-endian.
    parts = b.split(b"\n", 3)
    data = parts[3]
    assert len(data) == 1024 * 1024 * 2, len(data)
    le = bytearray(data); le[0::2], le[1::2] = data[1::2], data[0::2]
    ds.append(xxhash.xxh3_64_hexdigest(bytes(le)))
    os.remove(p); os.path.exists(p + ".sha256") and os.remove(p + ".sha256")
m = {"frameCount": n, "codec": "htj2k", "photometric": "MONOCHROME2", "modality": "OT",
     "window": {"center": [32768], "width": [65536], "function": "LINEAR"},
     "digests": {"algorithm": "xxh3-64", "frames": ds}}
json.dump(m, open(out, "w"))
