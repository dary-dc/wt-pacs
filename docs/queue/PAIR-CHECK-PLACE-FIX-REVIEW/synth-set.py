import hashlib, json, sys
from pathlib import Path
d = Path(sys.argv[1])
for i in range(16):
    b = bytes(((x * 2 + y + i * 9) ^ (x // 8 * 16)) & 255 for y in range(128) for x in range(128))
    (d / f"{i:03d}.raw").write_bytes(b)
    (d / f"{i:03d}.sha256").write_text(hashlib.sha256(b).hexdigest() + "\n")
(d / "metadata.json").write_text(json.dumps({"frameCount": 16, "width": 128, "height": 128, "channels": 1, "bitsStored": 8,
  "signed": False, "min": 0, "max": 255, "photometric": "MONOCHROME2", "modality": "US"}, indent=1))
