"""Review check: energy.py's real-clock sampler against a stubbed adb whose each call takes LATENCY s.
Counts samples a block and whether `read` voids blocks under its 80 % floor. No phone; the stub returns a fixed sysfs reading."""
import sys, io, contextlib, json, tempfile, time
from pathlib import Path
sys.path.insert(0, sys.argv[1]); import energy
lat, secs = float(sys.argv[2]), float(sys.argv[3])
class Stub(energy.Phone):
    def shell(self, cmd):
        time.sleep(lat); self.n = getattr(self, "n", 0) + 1
        return f"{3_000_000 - self.n * 50} -250000 3900000 300 Discharging"
with tempfile.TemporaryDirectory() as d:
    with contextlib.redirect_stdout(io.StringIO()):
        energy.run(Stub(), Path(d), {"a": "x", "b": "y"}, 1, secs, 1, 1)
        r = energy.read(Path(d), 50)
    for b in r["blocks"]:
        print(f"latency {lat} s, block {secs:.0f} s: {b.get('n', b.get('void'))} samples, floor {0.8 * secs:.0f}, void: {b.get('void', 'no')}")
