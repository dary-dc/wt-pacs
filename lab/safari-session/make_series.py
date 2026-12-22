"""The fixture: 40 frames of FRAME_KIB KiB (1024 unless set), frame i SHAKE-256 of `safari-session/<i>`, with their SHA-256 for the page."""
import hashlib
import json
import os
import sys
from pathlib import Path

FRAMES, SIZE = 40, int(os.environ.get("FRAME_KIB", "1024")) << 10

run = Path(sys.argv[1])
(run / "frames").mkdir(parents=True, exist_ok=True)
hashes = []
for i in range(FRAMES):
    data = hashlib.shake_256(f"safari-session/{i}".encode()).digest(SIZE)
    (run / "frames" / f"{i:03}.htj2k").write_bytes(data)
    hashes.append(hashlib.sha256(data).hexdigest())
(run / "metadata.json").write_text(json.dumps({"frameCount": FRAMES, "seriesLabel": "safari-session"}))
(run / "hashes.json").write_text(json.dumps(hashes))
print(f"make_series: {FRAMES} frames of {SIZE} B in {run}")
