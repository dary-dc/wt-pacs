"""The reader fix's mutants: each edit of lab/devices/energy.py must fail a claim of energy_test.py. Run from the repository root."""
import subprocess, sys
from pathlib import Path
f = Path("lab/devices/energy.py"); orig = f.read_text()
M = {
 "disagreement ignored (the counter's verdict taken)": ('return current if counter == current else "undecided: the readings disagree"', 'return counter'),
 "the 20 s rule removed from the verdict": ("    if dropped:\n        return current\n", ""),
 "the sampler back to 1 s after each read": ("device.wait(t0 + math.floor(device.now() - t0) + 1 - device.now())", "device.wait(1)"),
 "a rising counter not voided": ('elif any(b["counterUah"] > a["counterUah"]', 'elif False and any(b["counterUah"] > a["counterUah"]'),
 "adb's latency not reported": ('"readLatencyS": {"median": statistics.median(latency), "max": max(latency)},', ''),
 "the pair's verdict not printed": ('print(f"verdict {k}: {v[\'verdict\']}"', 'None and print(f"verdict {k}: {v[\'verdict\']}"'),
}
try:
  for name, (a, b) in M.items():
    assert orig.count(a) == 1, name
    f.write_text(orig.replace(a, b))
    out = subprocess.run([sys.executable, "lab/devices/energy_test.py"], capture_output=True, text=True).stdout
    fails = [l for l in out.splitlines() if l.startswith("FAIL")]
    print(("killed" if fails else "SURVIVED") + f": {name}" + "".join(f"\n    {l}" for l in fails))
finally:
  f.write_text(orig)
